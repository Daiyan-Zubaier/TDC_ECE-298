#!/usr/bin/env python3
"""One mapping run, explicit electrical supplies, checked structural preservation.
The PDK SPICE headers, never guessed Verilog positional order, define SPICE pins.
"""
import json
import re
import subprocess
from pathlib import Path
from project import ROOT, SC, TOP, digest, executable, pdk_root, sources

BUILD = ROOT / "build/synth"
OUT = ROOT / "synth"
PG = ("VPWR", "VGND")
SENSITIVE = {"tdc_frontend": 7, "tdc_medium": 48, "tdc_vernier": 39, "tdc_vcd": 3}


def safe(name):
    return re.sub(r"[^a-zA-Z0-9_]", "_", name)


def bitnames(name, port):
    bits = port["bits"]
    if len(bits) == 1:
        return [name]
    offset = port.get("offset", 0)
    indices = range(offset, offset + len(bits))
    if port.get("upto", 0):
        indices = reversed(list(indices))
    return [f"{name}_{i}" for i in indices]


def port_names(module):
    return [
        n for p, d in module["ports"].items() if p not in PG for n in bitnames(p, d)
    ] + list(PG)


def signature(module):
    # A bit's complete set of endpoints makes this independent of Yosys net IDs.
    endpoints = {}
    for p, d in module["ports"].items():
        for i, b in enumerate(d["bits"]):
            endpoints.setdefault(b, []).append(("port", p, i))
    for n, c in module["cells"].items():
        for p, bits in c["connections"].items():
            for i, b in enumerate(bits):
                endpoints.setdefault(b, []).append((n, p, i))
    return {
        "types": {n: c["type"] for n, c in module["cells"].items()},
        "nets": sorted(sorted(v) for v in endpoints.values()),
        "constants": {
            str(b): sorted(v) for b, v in endpoints.items() if isinstance(b, str)
        },
    }


def add_supplies(modules, physical):
    for m in physical.values():
        nextbit = (
            max(
                [
                    b
                    for n in m["netnames"].values()
                    for b in n["bits"]
                    if isinstance(b, int)
                ]
                + [1]
            )
            + 1
        )
        for p in PG:
            if p not in m["ports"]:
                m["ports"][p] = {"direction": "inout", "bits": [nextbit]}
                m["netnames"][p] = {"hide_name": 0, "bits": [nextbit], "attributes": {}}
                nextbit += 1
        for c in m["cells"].values():
            for p in modules[c["type"]]["ports"]:
                if (
                    p in ("VDD", "VNW", "VPWR", "VSS", "VPW", "VGND")
                    and p not in c["connections"]
                ):
                    rail = "VPWR" if p in ("VDD", "VNW", "VPWR") else "VGND"
                    c["connections"][p] = m["ports"][rail]["bits"]
                    c["port_directions"][p] = "inout"


def export(name, module, pinorders):
    nets = {"0": "VGND", "1": "VPWR"}
    lines = [
        "* GENERATED from authoritative Verilog; make synth. Do not edit.",
        ".subckt " + name + " " + " ".join(port_names(module)),
    ]
    used = set(nets.values())
    aliases = []
    for p, d in module["ports"].items():
        for n, b in zip(bitnames(p, d), d["bits"]):
            if b in nets and nets[b] != n:
                aliases.append(f"Vwire_{n} {n} {nets[b]} 0")
            else:
                nets[b] = n
            used.add(n.lower())
    # Prefer source wire names, exporting a manifest for aliases and hierarchy.
    for n, d in sorted(
        module["netnames"].items(),
        key=lambda kv: (kv[1]["hide_name"], len(kv[0]), kv[0]),
    ):
        for label, b in zip(bitnames(n, d), d["bits"]):
            if b not in nets and isinstance(b, int):
                candidate = safe(label)
                if candidate.lower() in used:
                    candidate += f"_net{b}"
                used.add(candidate.lower())
                nets[b] = candidate

    def node(b):
        if b in ("x", "z"):
            raise ValueError(f"{name}: undefined bit cannot be an electrical node")
        return nets.get(b, f"n{b}")

    lines += aliases  # Only zero-volt wire aliases; no ideal logic sources.
    instances = {}
    for inst, c in sorted(module["cells"].items()):
        pins = {}
        for p, bits in c["connections"].items():
            desc = {"bits": bits}
            for label, b in zip(bitnames(p, desc), bits):
                pins[label] = node(b)
        expected = pinorders[c["type"]]
        if set(pins) != set(expected):
            raise ValueError(f"{name}/{inst}: port mismatch: {set(pins)^set(expected)}")
        ident = "X" + safe(inst)
        if ident.lower() in {i.lower() for i in instances}:
            raise ValueError(f"SPICE instance name collision: {inst}")
        instances[ident] = {"source": inst, "type": c["type"], "pins": pins}
        lines.append(
            ident + " " + " ".join(pins[p] for p in expected) + " " + c["type"]
        )
    lines.append(".ends " + name + "\n")
    (OUT / f"{name}.spice").write_text("\n".join(lines))
    return {
        "ports": port_names(module),
        "directions": {
            n: d["direction"]
            for p, d in module["ports"].items()
            for n in bitnames(p, d)
        },
        "nodes": {
            n: [node(b) for b in d["bits"]]
            for n, d in module["netnames"].items()
            if not d["hide_name"]
        },
        "instances": instances,
    }


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    lib = pdk_root() / f"gf180mcuD/libs.ref/{SC}"
    liberty = lib / f"lib/{SC}__tt_025C_3v30.lib"
    pdk_spice = lib / f"spice/{SC}.spice"
    cellverilog = lib / f"verilog/{SC}.v"
    yosys = executable("yosys")
    inputs = sources()

    def run(name, script):
        path = BUILD / f"{name}.ys"
        path.write_text(script)
        with (BUILD / f"{name}.log").open("w") as log:
            result = subprocess.run(
                [yosys, "-Q", "-T", "-s", str(path)],
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        if result.returncode:
            raise SystemExit(
                f"Yosys failed: {BUILD/name}.log\n"
                + (BUILD / f"{name}.log").read_text()[-2500:]
            )

    # Derive black-box interfaces from Liberty directions and actual SPICE
    # headers. Foundry functional Verilog contains UDP syntax Yosys cannot read.
    run(
        "library", f'read_liberty -lib "{liberty}"\nwrite_json "{BUILD}/library.json"\n'
    )
    library = json.loads((BUILD / "library.json").read_text())["modules"]
    orders = {
        m[1]: m[2].split()
        for m in re.finditer(
            r"(?im)^\.subckt\s+(\S+)\s+([^\n]+)", pdk_spice.read_text()
        )
    }
    stubs = []
    for n, m in sorted(library.items()):
        ports = []
        for pin in orders[n]:
            direction = (
                "inout"
                if pin in ("VDD", "VNW", "VPW", "VSS")
                else m["ports"][pin]["direction"]
            )
            ports.append(direction + " wire " + pin)
        stubs.append(
            "(* blackbox *) module " + n + " (" + ", ".join(ports) + "); endmodule"
        )
    (BUILD / "cells.v").write_text("\n".join(stubs) + "\n")
    run(
        "map",
        f"""read_liberty -lib "{liberty}"
read_verilog -lib "{BUILD}/cells.v"
read_verilog -sv -D USE_POWER_PINS {' '.join(chr(34)+str(p)+chr(34) for p in inputs)}
hierarchy -check -top {TOP}
proc
write_json "{BUILD}/elaborated.json"
synth -noabc -flatten -top {TOP}
dfflibmap -liberty "{liberty}"
abc -liberty "{liberty}"
clean
delete t:$scopeinfo
check -assert
write_json "{BUILD}/mapped.json"
stat -liberty "{liberty}"
""",
    )
    design = json.loads((BUILD / "mapped.json").read_text())
    modules = design["modules"]
    before = json.loads((BUILD / "elaborated.json").read_text())["modules"]
    physical = {
        n: m
        for n, m in modules.items()
        if not int(m.get("attributes", {}).get("blackbox", "0"), 2)
    }
    for n, count in SENSITIVE.items():
        assert len(physical[n]["cells"]) == count, (n, "cell count")
        assert signature(before[n]) == signature(physical[n]), (
            n,
            "type/pin/connectivity changed",
        )
        assert all(
            int(c["attributes"].get("keep", "0"), 2) or c["type"] == "tdc_medium"
            for c in physical[n]["cells"].values()
        ), n
    top = physical[TOP]
    for n in (
        "boundary_start",
        "boundary_stop",
        "boundary_demo",
        "boundary_demo_launch",
    ):
        assert top["cells"][n]["type"] == SC + "__buf_4"
    for inst, inn, outn in [
        ("boundary_start", "start_launched_raw", "start_launched"),
        ("boundary_stop", "stop_captured_raw", "stop_captured"),
        ("boundary_demo_launch", "demo_request", "demo_launch"),
        ("boundary_demo", "demo_delayed", "demo_captured"),
    ]:
        c = top["cells"][inst]["connections"]
        assert (
            c["I"] == top["netnames"][inn]["bits"]
            and c["Z"] == top["netnames"][outn]["bits"]
        ), inst
        assert (
            c["VDD"] == c["VNW"] == top["ports"]["VPWR"]["bits"]
            and c["VSS"] == c["VPW"] == top["ports"]["VGND"]["bits"]
        ), inst
    assert top["cells"]["stimulus"]["connections"]["VCTRL"] == [
        top["ports"]["ua"]["bits"][0]
    ]
    for n in ("coarse", "stop_coarse"):
        assert len(top["netnames"][n]["bits"]) == 4
    assert sum(c["type"] == "tdc_frontend" for c in top["cells"].values()) == 1
    assert sum(c["type"] == "tdc_vernier" for c in top["cells"].values()) == 1
    # The same module used as a component is used by the system, including encoders.
    add_supplies(modules, physical)
    pinorders = {
        m[1]: m[2].split()
        for m in re.finditer(
            r"(?im)^\.subckt\s+(\S+)\s+([^\n]+)", pdk_spice.read_text()
        )
    }
    pinorders.update({n: port_names(m) for n, m in physical.items()})
    metadata = {n: export(n, m, pinorders) for n, m in sorted(physical.items())}
    for inst in ("delay_1", "delay_2"):
        pins = metadata["tdc_vcd"]["instances"]["X" + inst]["pins"]
        assert (
            pins["VDD"] == pins["VNW"] == "VCTRL"
            and pins["VSS"] == pins["VPW"] == "VGND"
        )
    (BUILD / "electrical.json").write_text(json.dumps(design))
    run(
        "export",
        f"""read_json "{BUILD}/electrical.json"
check -assert
write_verilog -noattr -noexpr "{OUT}/{TOP}_syn.v"
""",
    )
    # A generated interface for custom macro placement; never a simulation circuit.
    stub = "(* blackbox *) module tdc_vcd (\n"
    stub += "\n".join(
        f'    {d["direction"]} wire {p}'
        + ("," if i < len(physical["tdc_vcd"]["ports"]) - 1 else "")
        for i, (p, d) in enumerate(physical["tdc_vcd"]["ports"].items())
    )
    stub += "\n);\nendmodule\n"
    (OUT / "tdc_vcd_blackbox.v").write_text(
        "// GENERATED placement view only; no electrical behavior.\n" + stub
    )
    # Every library module is included exactly once. PDK models belong to benches.
    (OUT / "tdc_bundle.spice").write_text(
        "* GENERATED include closure; PDK models are supplied by each testbench.\n"
        + "".join(f".include {n}.spice\n" for n in sorted(physical))
    )
    files = [OUT / f"{n}.spice" for n in physical] + [
        OUT / "tdc_bundle.spice",
        OUT / f"{TOP}_syn.v",
        OUT / "tdc_vcd_blackbox.v",
    ]
    record = {
        "schema": 1,
        "top": TOP,
        "tool": subprocess.check_output([yosys, "-V"], text=True).strip(),
        "sources": {
            str(p.relative_to(ROOT)): digest(p)
            for p in inputs
            + [
                ROOT / "info.yaml",
                Path(__file__).resolve(),
                ROOT / "scripts/project.py",
            ]
        },
        "pdk": {
            str(p.relative_to(lib)): digest(p)
            for p in (liberty, pdk_spice, cellverilog)
        },
        "artifacts": {str(p.relative_to(ROOT)): digest(p) for p in files},
        "modules": metadata,
        "preservation": {
            n: len(m["cells"]) for n, m in physical.items() if n in SENSITIVE
        },
        "electrical_scope": "prelayout standard-cell transistors, explicit supplies; no pad or routing parasitics",
    }
    (OUT / "manifest.json").write_text(
        json.dumps(record, indent=2, sort_keys=True) + "\n"
    )
    # Keep individual mapped views for component inspection without duplicate definitions.
    for n in physical:
        (BUILD / f"{n}.json").write_text(json.dumps({"modules": {n: physical[n]}}))
    (BUILD / f"{TOP}.json").write_text(json.dumps(design))
    print(
        "PASS: preserved cell types AND all pin connections in frontend, medium, Vernier and VCTRL; four fixed boundary buffers."
    )
    print("Generated one shared electrical library:", ", ".join(sorted(physical)))


if __name__ == "__main__":
    main()
