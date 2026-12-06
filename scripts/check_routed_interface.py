#!/usr/bin/env python3
"""Run six pinned Tiny Tapeout interface checks; not the complete precheck.

Needs the precheck's Python dependencies (gdstk, klayout, numpy<2, PyYAML).
Uses the existing tt checkout without modifying it or its report directory.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import yaml

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--gds", type=Path, required=True)
ap.add_argument("--lef", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
from project import pdk_root

os.environ.setdefault("PDK", "gf180mcuD")
os.environ.setdefault("PDK_ROOT", str(pdk_root()))
assert os.environ["PDK"] == "gf180mcuD", "This interface checker targets PDK=gf180mcuD"
sys.path.insert(0, str((ROOT / "tt/precheck").resolve()))
import precheck as p

out = a.out.resolve()
out.mkdir(parents=True, exist_ok=False)
gds, lef = str(a.gds.resolve()), str(a.lef.resolve())
template = str(ROOT / "tt/tech/gf180mcuD/def/analog/tt_analog_1x2.def")
info = yaml.safe_load((ROOT / "info.yaml").read_text())
p.REPORTS_PATH = str(out)
checks = {
    "pins": lambda: p.pin_check(gds, lef, template, "tt_um_tdc", False, "gf180mcuD"),
    "boundary": lambda: p.boundary_check(gds, template, "gf180mcuD"),
    "power_pins": lambda: p.power_pin_check(
        str(ROOT / "src/tapeout_interface.v"), lef, False
    ),
    "layers": lambda: p.layer_check(gds, "gf180mcuD"),
    "cell_names": lambda: p.cell_name_check(gds),
    "analog_pins": lambda: p.analog_pin_check(
        gds, "gf180mcuD", True, False, info["project"]["analog_pins"], info["pinout"]
    ),
}
result = {}
for name, run in checks.items():
    try:
        run()
        result[name] = {"status": "PASS"}
    except Exception as e:
        result[name] = dict(
            status="FAILED", error=str(e), traceback=traceback.format_exc()
        )
    print(name, result[name], flush=True)
files = [
    Path(gds),
    Path(lef),
    Path(template),
    ROOT / "info.yaml",
    ROOT / "src/tapeout_interface.v",
]
files += list((ROOT / "tt/precheck").glob("*.py"))
record = dict(
    status="PASS" if all(x["status"] == "PASS" for x in result.values()) else "FAILED",
    scope="Six local Tiny Tapeout interface checks; not the complete shuttle precheck",
    checks=result,
    files={str(f): hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
)
(out / "verification.json").write_text(json.dumps(record, indent=2) + "\n")
assert record["status"] == "PASS", result
