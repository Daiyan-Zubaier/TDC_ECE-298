#!/usr/bin/env python3
"""Route and verify the VCTRL macro in a NEW directory; never overwrite a layout."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import threading
import xml.etree.ElementTree as ET

from project import ROOT, SC, digest, pdk_root
from simulate_extracted import inspect_candidate, statements


def rc_connectivity(text):
    """Short only extracted wire resistors for an independent PEX topology LVS."""
    ports, counts = inspect_candidate(text, "tdc_vcd_pex")
    assert counts["transistors"] == 28
    parent = {}

    def root(node):
        parent.setdefault(node, node)
        if parent[node] != node:
            parent[node] = root(parent[node])
        return parent[node]

    lines = [line.split() for line in statements(text)]
    for words in lines:
        if words[0].startswith("R"):
            parent[root(words[1])] = root(words[2])
    aliases = {root(port): port for port in ports}
    assert len(aliases) == len(ports), "PEX shorted exported ports"
    output = [
        "* Wire R collapsed and C omitted ONLY for connectivity LVS.",
        ".subckt tdc_vcd_rc_connectivity " + " ".join(ports),
    ]
    for words in lines:
        if words[0].startswith("X"):
            words[1:5] = [aliases.get(root(n), root(n)) for n in words[1:5]]
            output.append(" ".join(words))
    output.append(".ends tdc_vcd_rc_connectivity")
    return "\n".join(output) + "\n", counts


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=Path("layout/tdc_vcd/final"))
    ap.add_argument("--jobs", type=int, default=2)
    args = ap.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to(ROOT) or out == ROOT or args.jobs < 1:
        ap.error(
            "--out must be a new directory within this checkout; --jobs must be positive"
        )
    out.mkdir(parents=True, exist_ok=False)
    pdk = pdk_root() / "gf180mcuD"
    source = ROOT / "layout/tdc_vcd"
    commands = []
    lock = threading.Lock()

    def run(name, command, cwd=out, stdin=None):
        with lock:
            commands.append(
                dict(
                    name=name,
                    cwd=str(cwd.relative_to(ROOT)),
                    command=command,
                    stdin=stdin,
                )
            )
            (out / "commands.json").write_text(json.dumps(commands, indent=2) + "\n")
        print(f"Running {name}", flush=True)
        result = subprocess.run(
            command, cwd=ROOT, input=stdin, text=True, capture_output=True
        )
        log = result.stdout + result.stderr
        (out / f"{name}.log").write_text(log)
        if result.returncode or "BUILD_ERROR:" in log:
            raise RuntimeError(
                f"{name} failed ({result.returncode}): {out / (name + '.log')}"
            )
        return log

    def layout(tool, *argv, cwd=out):
        return [
            str(ROOT / "tools/layout"),
            "--workdir",
            str(cwd),
            tool,
            *map(str, argv),
        ]

    def magic(name, body, cwd=out):
        tcl = (
            "if {[catch {\n"
            + body
            + '\n} message]} {puts stderr "BUILD_ERROR: $message"}\nquit -noprompt\n'
        )
        (cwd / f"{name}.tcl").write_text(tcl)
        return run(name, layout("magic", "-dnull", "-noconsole", cwd=cwd), cwd, tcl)

    report = dict(
        status="RUNNING", scope="Isolated routed macro; not full-chip tapeout signoff"
    )
    try:
        for tool, option in (
            ("magic", "--version"),
            ("klayout", "-v"),
            ("openroad", "-version"),
        ):
            report[tool] = run(f"version_{tool}", layout(tool, option)).strip()
        log = magic("route", f"source {{{source / 'route.tcl'}}}")
        assert "MACRO_DRC_COUNT=0" in log
        run(
            "geometry",
            layout("python3", source / "check_geometry.py", out, "--finish-lef"),
        )
        report["geometry"] = json.loads((out / "geometry.json").read_text())
        # Preserve an explicitly uncharacterized flow interface; no invented arcs.
        lib = (source / "tdc_vcd.lib").read_text()
        lib = lib.replace(
            "PLACEMENT ABSTRACT ONLY. No analog timing characterization in this file",
            "ROUTED MACRO INTERFACE ONLY. Capacitances and limits are placeholders; no characterized timing arcs",
        )
        lib = lib.replace("tdc_vcd_reservation", "tdc_vcd_interface")
        (out / "tdc_vcd.lib").write_text(lib)
        techlef = pdk / f"libs.ref/{SC}/techlef/{SC}__nom.tlef"
        check_lef = f"""read_lef {{{techlef}}}
read_lef {{{out / 'tdc_vcd.lef'}}}
set master [[ord::get_db] findMaster tdc_vcd]
set size [expr {{40 * [[[ord::get_db] getTech] getDbUnitsPerMicron]}}]
if {{$master eq "NULL" || [$master getWidth] != $size || [$master getHeight] != $size}} {{error "Wrong macro outline"}}
if {{[llength [$master getMTerms]] != 5}} {{error "Wrong macro ports"}}
puts "OPENROAD_LEF_PASS"
"""
        (out / "check_lef.tcl").write_text(check_lef)
        assert "OPENROAD_LEF_PASS" in run(
            "openroad_lef", layout("openroad", "-exit", out / "check_lef.tcl")
        )

        extraction = out / "extraction"
        extraction.mkdir()
        log = magic(
            "extract",
            f"set gds_file {{{out / 'tdc_vcd.gds'}}}\nsource {{{source / 'extract.tcl'}}}",
            extraction,
        )
        assert (
            "GDS_DRC_COUNT=0" in log
            and "Nets extracted: 14" in log
            and "MACRO_EXTRACTION_COMPLETE" in log
        )
        reference = extraction / "reference.spice"
        reference.write_text(
            (pdk / f"libs.ref/{SC}/spice/{SC}.spice").read_text()
            + "\n"
            + (ROOT / "synth/tdc_vcd.spice").read_text()
        )
        setup = pdk / "libs.tech/netgen/gf180mcuD_setup.tcl"
        collapsed, report["pex_entries"] = rc_connectivity(
            (extraction / "tdc_vcd_pex.spice").read_text()
        )
        (extraction / "tdc_vcd_rc_connectivity.spice").write_text(collapsed)
        for name, top in (
            ("lvs", "tdc_vcd_lvs"),
            ("rc_connectivity", "tdc_vcd_rc_connectivity"),
        ):
            run(
                name,
                layout(
                    "netgen",
                    "-batch",
                    "lvs",
                    f"{extraction / (top + '.spice')} {top}",
                    f"{reference} tdc_vcd",
                    setup,
                    out / f"{name}_comparison.log",
                ),
            )
            assert (
                "Circuits match uniquely."
                in (out / f"{name}_comparison.log").read_text()
            )
        report["lvs"] = report["rc_connectivity_lvs"] = "Circuits match uniquely"
        report["magic_drc"] = dict(editable=0, imported_gds=0, style="drc(full)")

        run(
            "klayout_drc",
            layout(
                "python3",
                pdk / "libs.tech/klayout/tech/drc/run_drc.py",
                f"--path={out / 'tdc_vcd.gds'}",
                "--variant=D",
                "--topcell=tdc_vcd",
                f"--mp={args.jobs}",
                "--antenna",
                f"--run_dir={out / 'drc'}",
            ),
        )
        databases = list((out / "drc").glob("*.lyrdb"))
        assert databases, "Missing independent DRC reports"
        markers = sum(
            len(ET.parse(p).getroot().findall("./items/item")) for p in databases
        )
        assert markers == 0, f"{markers} DRC markers"
        report["klayout_drc"] = dict(
            markers=markers,
            databases=len(databases),
            variant="D",
            antenna=True,
            density=False,
        )

        # Each comparison uses a fresh directory and the same extracted circuit.
        simroot = (
            ROOT / "build/extracted" / ("vctrl_" + digest(out / "tdc_vcd.gds")[:12])
        )
        simroot.mkdir(parents=True, exist_ok=False)
        cases = [
            (corner, vdd, temp, bias, loaded, 0.005)
            for corner, vdd, temp in (
                ("typical", 3.3, 25),
                ("ff", 3.6, -40),
                ("ss", 3.0, 125),
            )
            for bias in (2.0, 2.8, 3.0)
            for loaded in (False, True)
        ]
        cases += [("typical", 3.3, 25, 2.8, loaded, 0.0025) for loaded in (False, True)]

        def simulate(case):
            corner, vdd, temp, bias, loaded, step = case
            name = f"{corner}_{bias:g}_{'loaded' if loaded else '5ff'}_{step:g}"
            target = simroot / name
            command = [
                str(ROOT / "tools/run"),
                "python3",
                "scripts/simulate_extracted.py",
                "vcd",
                "--netlist",
                str((extraction / "tdc_vcd_pex.spice").relative_to(ROOT)),
                "--subckt",
                "tdc_vcd_pex",
                "--out",
                str(target.relative_to(ROOT)),
                "--corner",
                corner,
                "--vdd",
                str(vdd),
                "--temp",
                str(temp),
                "--vctrl",
                str(bias),
                "--step-ns",
                str(step),
            ]
            if loaded:
                command.append("--loaded")
            run("sim_" + name, command)
            result = json.loads((target / "comparison.json").read_text())
            m = result["measurements"]["extracted"]
            assert (
                m["high"] > 0.9 * vdd and abs(m["low"]) < 0.1 * vdd and m["delay"] > 0
            )
            return dict(
                name=name,
                conditions=result["conditions"],
                load=result["load"],
                measurements=result["measurements"],
                directory=str(target.relative_to(ROOT)),
            )

        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            report["simulations"] = list(pool.map(simulate, cases))
        for loaded in (False, True):
            load = "loaded" if loaded else "5ff"
            nominal = next(
                r
                for r in report["simulations"]
                if r["name"] == f"typical_2.8_{load}_0.005"
            )
            half = next(
                r
                for r in report["simulations"]
                if r["name"] == f"typical_2.8_{load}_0.0025"
            )
            delta = abs(
                nominal["measurements"]["extracted"]["delay"]
                - half["measurements"]["extracted"]["delay"]
            )
            assert delta < 1e-12, f"Nominal timestep shift exceeds 1ps: {delta}"
        report["status"] = "PASS"
    except BaseException as error:
        report.update(status="FAILED", error=str(error))
        raise
    finally:
        report["inputs"] = {
            str(p.relative_to(ROOT)): digest(p)
            for p in (
                source / "route.tcl",
                source / "extract.tcl",
                source / "check_geometry.py",
                ROOT / "scripts/build_vctrl_macro.py",
                ROOT / "scripts/simulate_extracted.py",
                ROOT / "src/tdc_vcd.v",
                ROOT / "synth/tdc_vcd.spice",
            )
        }
        report["artifacts"] = {
            str(p.relative_to(out)): digest(p)
            for p in out.rglob("*")
            if p.is_file() and p.name != "verification.json"
        }
        (out / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"PASS: {out / 'verification.json'}", flush=True)


if __name__ == "__main__":
    main()
