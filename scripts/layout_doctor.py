#!/usr/bin/env python3
"""Check the actual layout tools and PDK; save the report in build/layout_tools."""
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "build/layout_tools"
out.mkdir(parents=True, exist_ok=True)
report = {}
for tool, args in {
    "magic": ["--version"],
    "klayout": ["-v"],
    "openroad": ["-version"],
    "netgen": ["-batch", "exit"],
}.items():
    r = subprocess.run(
        [str(ROOT / "tools/layout"), tool] + args, capture_output=True, text=True
    )
    report[tool] = {
        "returncode": r.returncode,
        "version_output": (r.stdout + r.stderr).strip(),
    }
    print(
        f'{tool}: {"PASS" if r.returncode == 0 else "FAIL"} {report[tool]["version_output"].splitlines()[0]}'
    )
report["display"] = os.environ.get("DISPLAY")
report["scope"] = (
    "Executable/version checks only; run make layout-smoke for PDK geometry, extraction and LVS exercises."
)
(out / "doctor.json").write_text(json.dumps(report, indent=2) + "\n")
if any(report[t]["returncode"] for t in ("magic", "klayout", "openroad", "netgen")):
    raise SystemExit(
        "Layout dependency check failed; see build/layout_tools/doctor.json"
    )
