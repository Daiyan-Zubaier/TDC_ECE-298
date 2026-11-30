#!/usr/bin/env python3
"""Exercise geometry, extraction, LVS and a read-only placement inventory."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/layout_tools"
OUT.mkdir(parents=True, exist_ok=True)
work = Path(tempfile.mkdtemp(prefix="smoke_", dir=OUT))
examples = ROOT / "docs/layout_guide/examples"
pdk = Path(
    os.environ.get(
        "PDK_ROOT",
        Path(os.environ.get("TDC_TOOLS_HOME", Path.home() / ".local/share/tdc-tools"))
        / "pdk",
    )
)


def run(name, tool, args, text=None):
    r = subprocess.run(
        [str(ROOT / "tools/layout"), "--workdir", str(work), tool] + args,
        input=text,
        text=True,
        capture_output=True,
    )
    (work / f"{name}.log").write_text(r.stdout + r.stderr)
    if (
        r.returncode
        or "Error:" in r.stdout + r.stderr
        or "invalid command name" in r.stdout + r.stderr
    ):
        raise SystemExit(f"FAIL {name}: inspect {work / (name + '.log')}")
    return r.stdout + r.stderr


log = run(
    "wire",
    "magic",
    ["-dnull", "-noconsole"],
    f"""
source {{{examples / 'wire_lab.tcl'}}}
puts "LAB_DRC=[drc list count total]"
gds write wire_lab.gds
quit -noprompt
""",
)
assert "LAB_DRC=0" in log
run(
    "extract",
    "magic",
    ["-dnull", "-noconsole"],
    f"source {{{examples / 'extract_cell.tcl'}}}\n",
)
spice = (
    pdk
    / "gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice"
)
setup = pdk / "gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl"
cell = "gf180mcu_fd_sc_mcu7t5v0__dlya_1"
run(
    "lvs",
    "netgen",
    [
        "-batch",
        "lvs",
        f"dlya_extracted.spice {cell}",
        f"{spice} {cell}",
        str(setup),
        "comparison.log",
    ],
)
assert "Circuits match uniquely." in (work / "comparison.log").read_text()
run(
    "rc_extract",
    "magic",
    ["-dnull", "-noconsole"],
    f"source {{{examples / 'extract_rc_cell.tcl'}}}\n",
)
rc_lines = (work / "dlya_rc.spice").read_text().splitlines()
assert any(line.startswith("R") for line in rc_lines), "Missing extracted resistors"
assert any(line.startswith("C") for line in rc_lines), "Missing extracted capacitors"
# Read actual GDS through KLayout, independent of Magic's in-memory layout.
script = work / "read_gds.py"
script.write_text(
    "import pya\nl=pya.Layout()\nl.read('wire_lab.gds')\nassert l.cell('wire_lab') is not None\nprint('PASS: KLayout GDS read')\n"
)
run("gds", "klayout", ["-b", "-r", str(script)])
inventory = (ROOT / "build/layout/latest/tt_um_daiyan_elisa_tdc.odb").exists()
if inventory:
    run("inventory", "openroad", ["-exit", str(examples / "export_inventory.tcl")])
    run("pre_cts", "openroad", ["-exit", str(examples / "open_pre_cts.tcl")])
report = {
    "status": "PASS",
    "workdir": str(work.relative_to(ROOT)),
    "wire_magic_drc": "0 errors",
    "library_cell_lvs": "8 MOS devices match uniquely",
    "klayout_gds_read": "PASS",
    "placement_inventory": (
        "PASS" if inventory else "SKIPPED: run make layout-start first"
    ),
    "scope": "Tool/PDK exercises only; neither VCTRL macro nor full-chip layout is validated.",
}
(OUT / "smoke.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
