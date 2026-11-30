"""Shared configuration; no tool or PDK installation is performed on import."""

from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
SC = "gf180mcu_fd_sc_mcu7t5v0"
TOP = "tt_um_daiyan_elisa_tdc"


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def executable(name):
    value = os.environ.get(name.upper(), name)
    found = shutil.which(value)
    if not found:
        raise SystemExit(
            f"Missing {name}: set {name.upper()}=/path/to/{name}, use TDC_BACKEND=docker, or see docs/environment.md."
        )
    return found


def pdk_root():
    candidates = [
        os.environ.get("PDK_ROOT"),
        str(
            Path(
                os.environ.get("TDC_TOOLS_HOME", Path.home() / ".local/share/tdc-tools")
            )
            / "pdk"
        ),
        "/usr/share/pdk",
        "/opt/pdk",
    ]
    for base in candidates:
        if (
            base
            and (Path(base) / "gf180mcuD/libs.tech/ngspice/design.ngspice").is_file()
        ):
            return Path(base).resolve()
    raise SystemExit(
        "GF180MCU D not found. Set PDK_ROOT to the directory containing gf180mcuD; see make setup / docs/environment.md. No substitute models are used."
    )


def sources():
    import yaml

    project = yaml.safe_load((ROOT / "info.yaml").read_text())["project"]
    assert project["top_module"] == TOP
    assert project["tiles"] == "1x2" and project["analog_pins"] == 1
    assert project["clock_hz"] == 50_000_000
    paths = [ROOT / "src" / name for name in project["source_files"]]
    assert len(paths) == len(set(paths)) and all(p.is_file() for p in paths)
    return paths


@lru_cache(maxsize=1)
def manifest():
    path = ROOT / "synth/manifest.json"
    if not path.is_file():
        raise SystemExit(
            "Generated manifest missing: run make synth with Yosys and the GF180 PDK."
        )
    result = json.loads(path.read_text())
    for name, expected in {**result["sources"], **result["artifacts"]}.items():
        if not (ROOT / name).is_file() or digest(ROOT / name) != expected:
            raise SystemExit(
                f"Stale or modified generated circuit: {name}. Run make synth; prebuilt mode never hides source/netlist mismatches."
            )
    return result
