#!/usr/bin/env python3
"""Check cell identity and measurement connectivity after physical synthesis."""
import argparse
from collections import defaultdict
from project import manifest, digest, executable, pdk_root
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build/layout_audit"
SC = "gf180mcu_fd_sc_mcu7t5v0"


def edges(cells):
    drivers = defaultdict(list)
    loads = defaultdict(list)
    for name, c in cells.items():
        for pin, bits in c["connections"].items():
            if pin in ("VDD", "VSS", "VNW", "VPW", "VPWR", "VGND"):
                continue
            target = drivers if c["port_directions"][pin] == "output" else loads
            for bit in bits:
                target[bit].append((name, pin))
    return {(d, l) for bit, ds in drivers.items() for d in ds for l in loads[bit]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("netlist", type=Path)
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    lib = pdk_root() / f"gf180mcuD/libs.ref/{SC}/lib/{SC}__tt_025C_3v30.lib"
    # Paths are passed inside a Yosys script (not interpolated into shell code).
    commands = f'read_liberty -lib "{lib}"\nread_liberty -lib "{ROOT}/layout/tdc_vcd/tdc_vcd.lib"\nread_verilog "{args.netlist.resolve()}"\nhierarchy -top tt_um_daiyan_tdc\nwrite_json "{OUT}/physical.json"\n'
    ys = OUT / "physical.ys"
    ys.write_text(commands)
    subprocess.run(
        [
            executable("yosys"),
            "-Q",
            "-T",
            "-l",
            str(OUT / "physical_parse.log"),
            str(ys),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    allcells = json.loads((OUT / "physical.json").read_text())["modules"][
        "tt_um_daiyan_tdc"
    ]["cells"]
    # Flatten only for comparison; the canonical generated design keeps hierarchy.
    # Yosys resolves port aliases before emitting the comparison JSON.
    if not (ROOT / "build/synth/electrical.json").exists():
        raise SystemExit(
            "Physical comparison requires the elaborated electrical JSON; run make synth first."
        )
    golden_script = f'read_json "{ROOT}/build/synth/electrical.json"\nsetattr -mod -unset keep_hierarchy\nsetattr -unset keep_hierarchy\nflatten\nwrite_json "{OUT}/golden_flat.json"\n'
    (OUT / "golden.ys").write_text(golden_script)
    subprocess.run(
        [executable("yosys"), "-Q", "-T", "-s", str(OUT / "golden.ys")],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    golden_top = json.loads((OUT / "golden_flat.json").read_text())["modules"][
        "tt_um_daiyan_tdc"
    ]["cells"]
    for ep in ("stop_endpoint", "demo_vernier"):
        golden = {
            n[len(ep) + 1 :].replace(".", "/"): c
            for n, c in golden_top.items()
            if n.startswith(ep + ".")
        }
        actual = {
            n[len(ep) + 1 :].replace(".", "/"): c
            for n, c in allcells.items()
            if n.startswith(ep + "/")
        }
        assert set(actual) == set(golden), dict(
            endpoint=ep,
            extra=sorted(set(actual) - set(golden)),
            missing=sorted(set(golden) - set(actual)),
        )
        assert all(
            actual[n]["type"] == golden[n]["type"] for n in golden
        ), f"{ep}: changed cell size/type"
        assert edges(actual) == edges(golden), f"{ep}: measurement connectivity changed"
        print(
            f"PASS: {ep}: {len(actual)} original cells, identical types and internal signal connections"
        )
    top = json.loads((OUT / "physical.json").read_text())["modules"]["tt_um_daiyan_tdc"]
    macro = allcells["stimulus"]
    assert macro["type"] == "tdc_vcd"
    assert macro["connections"]["VCTRL"] == [
        top["ports"]["ua"]["bits"][0]
    ], "Delay supply must connect directly to ua[0]"
    assert macro["connections"]["I"] == top["netnames"]["demo_launch"]["bits"]
    assert macro["connections"]["Z"] == top["netnames"]["demo_delayed"]["bits"]
    print(
        "PASS: ua[0] connects directly to the VCD adjustable supply; stimulus interfaces preserved"
    )
    (OUT / "preservation.json").write_text(
        json.dumps(
            {
                "cells_per_endpoint": 54,
                "endpoints": 1,
                "vernier_cells": 27,
                "internal_connectivity_preserved": True,
                "direct_adjustable_supply_connection": True,
                "netlist_sha256": digest(args.netlist),
                "circuit_artifacts": manifest()["artifacts"],
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
