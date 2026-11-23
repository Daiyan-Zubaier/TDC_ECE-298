"""Explicitly owned build directories only; never remove user layout or reports."""

from pathlib import Path
import shutil
from project import ROOT

for name in (
    "build/synth",
    "build/sim",
    "build/simulations",
    "build/characterization",
    "build/tests",
    "test/sim_build",
):
    p = ROOT / name
    if p.is_symlink():
        raise SystemExit(f"Refusing to follow build symlink: {p}")
    if p.exists():
        shutil.rmtree(p)
print(
    "Removed reproducible simulation/synthesis scratch data; synth/, reports/ and physical runs retained."
)
