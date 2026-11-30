#!/usr/bin/env python3
"""Shared model paths and cached ngspice execution for current characterization."""
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/characterization"
PDK = Path(os.environ["PDK_ROOT"]) / "gf180mcuD"
SC = "gf180mcu_fd_sc_mcu7t5v0"
CORNERS = [("typical", 3.3, 25), ("ff", 3.6, -40), ("ss", 3.0, 125)]


def models(corner):
    return f'''.include "{PDK}/libs.tech/ngspice/design.ngspice"
.lib "{PDK}/libs.tech/ngspice/sm141064.ngspice" {corner}
.include "{PDK}/libs.ref/{SC}/spice/{SC}.spice"
'''


def simulate(name, deck):
    OUT.mkdir(parents=True, exist_ok=True)
    deck_path, log_path = OUT / f"{name}.spice", OUT / f"{name}.log"
    dependencies = [Path(p.strip('"')) for p in re.findall(r'(?im)^\.(?:include|lib)\s+(\S+)', deck)]
    cached = (deck_path.exists() and log_path.exists() and deck_path.read_text() == deck
              and all(p.exists() and p.stat().st_mtime < log_path.stat().st_mtime for p in dependencies)
              and 'Total analysis time' in log_path.read_text())
    returncode = 0
    if not cached:
        deck_path.write_text(deck)
        proc = subprocess.run(["ngspice", "-b", "-o", f"{name}.log", f"{name}.spice"],
                              cwd=OUT, capture_output=True, text=True)
        returncode = proc.returncode
    log = log_path.read_text()
    # ngspice can recover from failed gmin stepping via source stepping. That
    # diagnostic alone does not mean the subsequent transient failed.
    if returncode or re.search(r"(?im)(^error|fatal|timestep too small|simulation\(s\) aborted|measure.*failed)", log):
        raise RuntimeError(f"{name} failed; see {OUT / (name + '.log')}\n{log[-1500:]}")
    return {k.lower(): float(v) for k, v in re.findall(
        r"(?im)^([a-z][a-z0-9_]*)\s*=\s*([-+\d.eE]+)", log)}

