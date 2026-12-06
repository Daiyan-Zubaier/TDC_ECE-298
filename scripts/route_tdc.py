#!/usr/bin/env python3
"""Reproduce the constrained top-level route in a fresh run directory.

Every command and subprocess log is retained. Does not overwrite user layout,
submit GDS, or replace the separate routed electrical/geometry verification.
"""

import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from project import ROOT, pdk_root


def openroad_script(script, *arguments):
    return [ROOT / "tools/layout", "openroad", "-python", "-exit", script, *arguments]


def run_directory(tag, stage):
    return ROOT / "src/runs" / f"{tag}_{stage}"


def state_at(directory, suffix):
    states = list(directory.glob("*-" + suffix + "/state_out.json"))
    assert len(states) == 1, states
    return states[0]


def parse_run_options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tag", default="tdc_route_" + datetime.now().strftime("%Y%m%d_%H%M%S")
    )
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument(
        "--resume-from-cts",
        metavar="TAG",
        help="Reuse TAG_cts and its saved placement/config in a fresh --tag run",
    )
    parser.add_argument(
        "--finish-only",
        action="store_true",
        help="Finish LEF/audits for the completed routed stage of --tag; do not reroute",
    )
    args = parser.parse_args()
    if args.finish_only and args.resume_from_cts:
        parser.error("--finish-only cannot be combined with --resume-from-cts")
    if not args.tag.replace("_", "").isalnum() or args.jobs < 1:
        parser.error(
            "Use a tag containing letters, digits and underscores, and positive --jobs"
        )
    if args.resume_from_cts:
        if (
            not args.resume_from_cts.replace("_", "").isalnum()
            or args.resume_from_cts == args.tag
        ):
            parser.error("--resume-from-cts must name a different existing run tag")
        previous = ROOT / "build/routed_tdc" / args.resume_from_cts
        cts = run_directory(args.resume_from_cts, "cts")
        checkpoints = list(cts.glob("*-openroad-resizertimingpostcts/state_out.json"))
        if (
            len(checkpoints) != 1
            or not (previous / "config.json").is_file()
            or not (previous / "placement/placement.json").is_file()
        ):
            parser.error(
                "Resume requires a completed CTS checkpoint, saved config and placement plan"
            )
    out = ROOT / "build/routed_tdc" / args.tag
    if args.finish_only:
        routed = run_directory(args.tag, "routed")
        if not out.is_dir() or not (out / "fine_refined/placement.json").is_file():
            parser.error(
                "--finish-only requires the existing run and its fine placement plan"
            )
        if len(list(routed.glob("*-misc-reportmanufacturability/state_out.json"))) != 1:
            parser.error("--finish-only requires a completed routed checkpoint")
    else:
        if out.exists():
            parser.error(
                f"Run directory already exists: {out}. Use a fresh --tag, --resume-from-cts, or --finish-only."
            )
        out.mkdir(parents=True, exist_ok=False)
    return args, out


def reuse_cts(out, source_tag):
    previous = ROOT / "build/routed_tdc" / source_tag
    cts = run_directory(source_tag, "cts")
    cts_state = state_at(cts, "openroad-resizertimingpostcts")
    shutil.copy2(previous / "config.json", out / "config.json")
    (out / "placement").mkdir()
    shutil.copy2(
        previous / "placement/placement.json", out / "placement/placement.json"
    )
    (out / "resume.json").write_text(
        json.dumps(
            dict(
                source_tag=source_tag,
                cts_state=str(cts_state),
                placement=str(previous / "placement/placement.json"),
                config=str(previous / "config.json"),
            ),
            indent=2,
        )
        + "\n"
    )
    print(f"Resuming from CTS: {cts_state}", flush=True)
    return cts


def place_through_cts(out, run, flow):
    run("prepare", ["python3", "scripts/prepare_analog_layout.py"])
    base = ROOT / "src/config_merged.json"
    overrides = json.loads(
        (ROOT / "layout/placement/flow_overrides.json").read_text()
    )
    config = json.loads(base.read_text())
    config.update(overrides)
    config_path = out / "config.json"
    config_path.write_text(json.dumps(config, indent=2) + "\n")
    floorplan = flow("floorplan", base, "--to", "Odb.AddRoutingObstructions")
    run(
        "plan",
        openroad_script(
            "scripts/plan_measurement_cells.py",
            "--state",
            state_at(floorplan, "odb-addroutingobstructions"),
            "--out",
            out / "placement",
        ),
    )
    placed = flow(
        "placed",
        base,
        "--with-initial-state",
        out / "placement/state.json",
        "--from",
        "OpenROAD.GlobalPlacementSkipIO",
        "--to",
        "OpenROAD.STAMidPNR",
    )
    cts = flow(
        "cts",
        config_path,
        "--with-initial-state",
        state_at(placed, "openroad-stamidpnr"),
        "--from",
        "OpenROAD.RepairDesignPostGPL",
        "--to",
        "OpenROAD.ResizerTimingPostCTS",
    )
    return cts


def route_from_cts(out, cts, run, flow):
    run(
        "drive_eco",
        openroad_script(
            "scripts/repair_routed_loads.py",
            "--state",
            state_at(cts, "openroad-resizertimingpostcts"),
            "--out",
            out / "drive_eco",
        ),
    )
    run(
        "refine_fine",
        openroad_script(
            "scripts/refine_fine_placement.py",
            "--state",
            out / "drive_eco/state.json",
            "--plan",
            out / "placement/placement.json",
            "--out",
            out / "fine_refined",
        ),
    )
    return flow(
        "routed",
        out / "config.json",
        "--with-initial-state",
        out / "fine_refined/state.json",
        "--from",
        "OpenROAD.DetailedPlacement",
        "--skip",
        "OpenROAD.CTS",
        "--skip",
        "OpenROAD.ResizerTimingPostCTS",
        "--save-views-to",
        out / "views",
    )


def finish_route(out, routed, run, finish_only):
    final_state = state_at(routed, "misc-reportmanufacturability")
    delivery = json.loads(final_state.read_text())
    final_lef = out / "views/lef/tt_um_tdc.interface.lef"
    if finish_only and final_lef.exists():
        # Reuse only an output verified against these exact route artifacts.
        check = json.loads(final_lef.with_suffix(".lef_check.json").read_text())
        assert check["status"] == "PASS"
        for key, path in (
            ("gds_sha256", delivery["gds"]),
            ("source_lef_sha256", delivery["lef"]),
            ("final_lef_sha256", final_lef),
        ):
            assert check[key] == hashlib.sha256(Path(path).read_bytes()).hexdigest(), (
                "Existing finished LEF is stale; preserve it before regenerating",
                path,
            )
        print(f"Reusing verified LEF: {final_lef}", flush=True)
    else:
        run(
            "finish_lef",
            [
                ROOT / "tools/layout",
                "python3",
                "scripts/finish_top_lef.py",
                "--gds",
                delivery["gds"],
                "--lef",
                delivery["lef"],
                "--out",
                final_lef,
            ],
        )
    delivery["lef"] = str(final_lef)
    (out / "delivery_state.json").write_text(json.dumps(delivery, indent=2) + "\n")
    run(
        "odb_audit",
        openroad_script(
            "scripts/check_routed_odb.py",
            "--state",
            final_state,
            "--plan",
            out / "fine_refined/placement.json",
            "--out",
            out / "odb_audit.json",
        ),
    )
    metrics = delivery["metrics"]
    failures = {}
    for key in (
        "magic__drc_error__count",
        "design__lvs_error__count",
        "route__antenna_violation__count",
        "design__max_slew_violation__count",
        "design__max_cap_violation__count",
    ):
        if metrics[key] != 0:
            failures[key] = metrics[key]
    for key in ("timing__setup__ws", "timing__hold__ws"):
        if metrics[key] < 0:
            failures[key] = metrics[key]
    (out / "result.json").write_text(
        json.dumps(
            dict(
                status="FAILED_CHECKS" if failures else "ROUTED",
                state=str(out / "delivery_state.json"),
                failures=failures,
                scope="Route/STA/Magic/LVS checks; independently check KLayout and routed electrical behavior",
            ),
            indent=2,
        )
        + "\n"
    )
    if failures:
        raise SystemExit(
            f'Route completed but checks failed: {failures}. See {out / "result.json"}'
        )
    print(f'Routed state: {out / "delivery_state.json"}', flush=True)


def main():
    args, out = parse_run_options()
    data = Path(
        os.environ.get("TDC_TOOLS_HOME", Path.home() / ".local/share/tdc-tools")
    )
    librelane = shutil.which("librelane") or str(data / "venv/bin/librelane")
    commands = (
        json.loads((out / "commands.json").read_text())
        if args.finish_only and (out / "commands.json").is_file()
        else []
    )

    def run(name, command):
        commands.append(dict(name=name, cwd=str(ROOT), command=list(map(str, command))))
        (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        log_path = out / (name + ".log")
        attempt = 1
        while log_path.exists():
            log_path = out / f"{name}.retry{attempt}.log"
            attempt += 1
        print(f"Running {name}; log: {log_path}", flush=True)
        with log_path.open("w") as log:
            subprocess.run(
                list(map(str, command)),
                cwd=ROOT,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
            )

    def flow(name, config, *options):
        tag = args.tag + "_" + name
        run(
            name,
            [
                librelane,
                "--docker-no-tty",
                "--dockerized",
                "--manual-pdk",
                "--pdk",
                "gf180mcuD",
                "--pdk-root",
                pdk_root(),
                "--design-dir",
                ROOT / "src",
                "--run-tag",
                tag,
                "--condensed",
                "-j",
                args.jobs,
                *options,
                config,
            ],
        )
        return ROOT / "src/runs" / tag

    if args.finish_only:
        routed = run_directory(args.tag, "routed")
    else:
        if args.resume_from_cts:
            cts = reuse_cts(out, args.resume_from_cts)
        else:
            cts = place_through_cts(out, run, flow)
        routed = route_from_cts(out, cts, run, flow)
    finish_route(out, routed, run, args.finish_only)


if __name__ == "__main__":
    main()
