#!/usr/bin/env python3
"""Install user-local launchers; reuse or obtain the existing pinned tool image."""
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
data = Path(os.environ.get("TDC_TOOLS_HOME", Path.home() / ".local/share/tdc-tools"))
image = os.environ.get("LIBRELANE_IMAGE", "ghcr.io/librelane/librelane:3.0.14")
backend = os.environ.get("TDC_LAYOUT_BACKEND", "auto")
if backend != "native":
    if (
        not shutil.which("docker")
        or subprocess.run(
            ["docker", "info"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        ).returncode
    ):
        raise SystemExit(
            "Docker is unavailable to this account. See docs/layout_guide/01_tools.md for the native VM route; no sudo is attempted."
        )
    if subprocess.run(
        ["docker", "image", "inspect", image],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ).returncode:
        subprocess.run(["docker", "pull", image], check=True)
    print(f"Using installed layout image: {image}")
python = data / "venv/bin/python"
subprocess.run(
    [
        str(python) if python.exists() else sys.executable,
        "-m",
        "pip",
        "install",
        "--target",
        str(data / "layout-python"),
        "-r",
        str(ROOT / "tools/layout-requirements.txt"),
    ],
    check=True,
)
bindir = Path(os.environ.get("TDC_LAYOUT_BIN", Path.home() / ".local/bin"))
bindir.mkdir(parents=True, exist_ok=True)
for tool in ("layout", "magic", "klayout", "netgen", "openroad"):
    path = bindir / f"tdc-{tool}"
    text = "#!/bin/sh\n# TDC layout launcher\nexec " + shlex.quote(
        str(ROOT / "tools/layout")
    )
    text += (" " + tool if tool != "layout" else "") + ' "$@"\n'
    if path.exists() and "# TDC layout launcher" not in path.read_text():
        raise SystemExit(f"Refusing to overwrite unrelated file {path}")
    path.write_text(text)
    path.chmod(0o755)
    print(f"Installed {path}")
subprocess.run(["python3", str(ROOT / "scripts/layout_doctor.py")], check=True)
print(
    'Launchers ready. Use ./tools/layout directly, or add "$HOME/.local/bin" to PATH.'
)
