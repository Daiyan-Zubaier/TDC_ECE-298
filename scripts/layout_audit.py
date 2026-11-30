#!/usr/bin/env python3
"""Run TT/FF/SS STA on a placed checkpoint with the full measurement clocks."""
import argparse
import json
import re
from project import executable, pdk_root, digest
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser()
ap.add_argument("state", type=Path)
args = ap.parse_args()
state = args.state.resolve()
out = ROOT / "build/layout_audit"
out.mkdir(parents=True, exist_ok=True)
base = json.loads((ROOT / "src/config_merged.json").read_text())
inputs = [
    state,
    state.parent / "tt_um_daiyan_elisa_tdc.odb",
    ROOT / "src/config_merged.json",
    ROOT / "src/tdc.sdc",
    ROOT / "src/tdc_base.sdc",
    ROOT / "src/tdc_pnr.sdc",
    ROOT / "scripts/check_snapshot_paths.tcl",
]


def hashes(paths):
    return {os.path.relpath(p, ROOT): digest(p) for p in paths}


input_hashes = hashes(inputs)
results = {}
snapshot_results = {}
for corner in ["nom_tt_025C_3v30", "nom_ff_n40C_3v60", "nom_ss_125C_3v00"]:
    config = {
        **base,
        "meta": {"flow": ["OpenROAD.STAMidPNR"]},
        "PNR_SDC_FILE": "dir::tdc.sdc",
        "STA_EXTRA_CORNER_TCL_FILE": str(ROOT / "scripts/check_snapshot_paths.tcl"),
        "STA_CORNERS": [corner],
        "DEFAULT_CORNER": corner,
    }
    path = out / f"{corner}.json"
    path.write_text(json.dumps(config, indent=2) + "\n")
    tag = (
        state.parent.parent.name
        + "_audit_"
        + corner
        + os.environ.get("TDC_AUDIT_SUFFIX", "")
    )
    with (out / f"{tag}.log").open("w") as log:
        subprocess.run(
            [
                executable("librelane"),
                "--docker-no-tty",
                "--dockerized",
                "--manual-pdk",
                "--pdk",
                "gf180mcuD",
                "--pdk-root",
                str(pdk_root()),
                "--design-dir",
                str(ROOT / "src"),
                "--run-tag",
                tag,
                "--with-initial-state",
                str(state),
                "-j",
                "2",
                str(path),
            ],
            cwd=ROOT,
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )
    states = list((ROOT / "src/runs" / tag).glob("*-openroad-stamidpnr/state_out.json"))
    state_path = max(states, key=lambda p: p.stat().st_mtime)
    snapshot_text = (state_path.parent / "snapshot_paths.rpt").read_text()
    captures = re.findall(
        r"SNAPSHOT_PATH (.+) paths=(\d+) max_slack_ns=([-+\d.eE]+) min_slack_ns=([-+\d.eE]+)",
        snapshot_text,
    )
    assert (
        len(captures) == 29 and "missing=0 violations=0" in snapshot_text
    ), snapshot_text
    snapshot_results[corner] = {
        name: dict(
            paths=int(n), max_slack_ns=float(maximum), min_slack_ns=float(minimum)
        )
        for name, n, maximum, minimum in captures
    }
    result = json.loads(state_path.read_text())
    metrics = result["metrics"]
    results[corner] = {
        k: v
        for k, v in metrics.items()
        if (
            corner in k
            and any(s in k for s in ["__ws__", "violation", "unconstrained"])
        )
    }
    print(corner, results[corner], flush=True)
(out / "timing.json").write_text(json.dumps(results, indent=2) + "\n")

(out / "snapshot_paths.json").write_text(json.dumps(snapshot_results, indent=2) + "\n")
assert hashes(inputs) == input_hashes, "Physical inputs changed during the audit"
(out / "provenance.json").write_text(
    json.dumps(
        {
            "inputs": input_hashes,
            "outputs": hashes([out / "timing.json", out / "snapshot_paths.json"]),
        },
        indent=2,
    )
    + "\n"
)
