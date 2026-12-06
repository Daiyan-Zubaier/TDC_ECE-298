#!/usr/bin/env python3
"""Compare a flat Magic RC netlist with its prelayout component at the same load."""

import argparse
import json
import math
from pathlib import Path
import re
import subprocess

from benches import Bench, fine, medium, prepare_models, pulse, vcd
from project import ROOT, SC, digest, executable, manifest, pdk_root


def statements(text):
    """Join SPICE continuation lines before reading ports or devices."""
    result = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("*"):
            continue
        if line.startswith("+"):
            if not result:
                raise ValueError("Continuation without a preceding statement")
            result[-1] += " " + line[1:].strip()
        else:
            result.append(line)
    return result


def inspect_candidate(text, top):
    """Accept one flat RC circuit with explicit GF180 transistor instances."""
    ports = None
    active = False
    counts = {"transistors": 0, "resistors": 0, "capacitors": 0}
    for line in statements(text):
        words = line.split()
        command = words[0].lower()
        if command == ".subckt":
            if ports is not None or len(words) < 3 or words[1].lower() != top.lower():
                raise ValueError("Expected exactly one .subckt with the requested name")
            ports = words[2:]
            if len(set(p.lower() for p in ports)) != len(ports):
                raise ValueError("Duplicate extracted port names")
            if any("=" in p for p in ports):
                raise ValueError("Parameterized subcircuits are not supported")
            active = True
        elif command == ".ends":
            if not active or (len(words) > 1 and words[1].lower() != top.lower()):
                raise ValueError("Unmatched .ends")
            active = False
        elif not active:
            raise ValueError(f"Statement outside the extracted subcircuit: {line}")
        elif command.startswith("x"):
            if len(words) < 6 or words[5].lower() not in ("nfet_05v0", "pfet_05v0"):
                raise ValueError(
                    "Use a flat Magic netlist with nfet_05v0/pfet_05v0 devices"
                )
            counts["transistors"] += 1
        elif command.startswith("r"):
            counts["resistors"] += 1
        elif command.startswith("c"):
            counts["capacitors"] += 1
        else:
            raise ValueError(f"Unsupported extracted statement: {line}")
    if ports is None or active or not all(counts.values()):
        raise ValueError("Expected a closed .subckt containing transistors, R and C")
    return ports, counts


def ordered_nodes(ports, canonical_nets, aliases):
    """Map by port name, then emit nodes in the extracted header's order."""
    canonical = {p.lower(): node for p, node in canonical_nets.items()}
    mapping = {p.lower(): q.lower() for p, q in aliases.items()}
    if set(mapping) - set(canonical):
        raise ValueError("Port-map keys must be canonical ports of this component")
    extracted = {}
    for name, node in canonical.items():
        target = mapping.get(name, name)
        if target in extracted:
            raise ValueError("Two canonical ports map to the same extracted port")
        extracted[target] = node
    actual = {p.lower() for p in ports}
    if actual != set(extracted):
        raise ValueError(
            f"Port mismatch: missing={sorted(set(extracted) - actual)}, "
            f"unexpected={sorted(actual - set(extracted))}. Supply --port-map if renamed."
        )
    return [extracted[p.lower()] for p in ports]


def component(args):
    if args.kind == "delay-cell":
        b = Bench("comparison", "Single delay-cell exercise", 100, args.step_ns)
        b.corner, b.vdd, b.temp = args.corner, args.vdd, args.temp
        b.lines = [pulse("launch", 5, 60, 200, args.vdd), "Cload delayed 0 5f"]
        b.graphs = [("Signals", ["v(launch)", "v(delayed)", "i(VDD)"])]
        b.measures = [
            f".meas tran delay TRIG v(launch) VAL={args.vdd/2} RISE=1 "
            f"TARG v(delayed) VAL={args.vdd/2} RISE=1"
        ]
        b.sample("high", "delayed", 50)
        b.sample("low", "delayed", 90)
        module = SC + "__dlya_1"
        nets = dict(I="launch", Z="delayed", VDD="VDD", VNW="VDD", VPW="VSS", VSS="VSS")
        library = pdk_root() / f"gf180mcuD/libs.ref/{SC}/spice/{SC}.spice"
        header = next(
            line.split()[2:]
            for line in statements(library.read_text())
            if line.lower().startswith(f".subckt {module} ")
        )
        b.instances = [("Xdut", module, nets)]
        return b, module, header
    make, module = {
        "vcd": (vcd, "tdc_vcd"),
        "medium": (medium, "tdc_medium"),
        "fine": (fine, "tdc_vernier"),
    }[args.kind]
    kwargs = dict(corner=args.corner, vdd=args.vdd, temp=args.temp, name="comparison")
    kwargs.update(
        dict(bias=args.vctrl) if args.kind == "vcd" else dict(interval=args.interval_ns)
    )
    if args.kind == "vcd":
        kwargs["loaded"] = args.loaded
    b = make(**kwargs)
    b.step = args.step_ns
    # Extraction renames internal nodes. This comparison observes ports only.
    internal = re.compile(r"v\([^)]*\.", re.I)
    b.graphs = [
        (title, [v for v in vectors if not internal.search(v)])
        for title, vectors in b.graphs
    ]
    b.measures = [line for line in b.measures if not internal.search(line)]
    if args.kind == "vcd":
        for rail in ("VDD", "VCTRL"):
            for state, start, stop in (("high", 35, 55), ("low", 80, 95)):
                b.measures.append(
                    f".meas tran {rail.lower()}_{state}_current AVG i({rail}) FROM={start}n TO={stop}n"
                )
            b.measures.append(
                f".meas tran {rail.lower()}_charge INTEG i({rail}) FROM=0n TO=100n"
            )
    return b, module, manifest()["modules"][module]["ports"]


def measurements(log, requested):
    errors = r"(?im)(^\s*error|fatal|timestep too small|simulation\(s\) aborted|measure.*failed|unknown subckt|unknown model|no such vector)"
    if re.search(errors, log):
        raise ValueError("ngspice reported an error; inspect simulation.log")
    values = {
        k.lower(): float(v)
        for k, v in re.findall(r"(?im)^([a-z][a-z0-9_]*)\s*=\s*([-+\d.eE]+)", log)
    }
    if set(requested) - values.keys():
        raise ValueError(
            f"Missing measurements: {sorted(set(requested) - values.keys())}"
        )
    if not all(math.isfinite(values[k]) for k in requested):
        raise ValueError("Non-finite measurement")
    return {key: values[key] for key in requested}


def run_variant(
    directory, b, module, baseline_ports, candidate_ports, top, aliases, candidate
):
    prepare_models(directory, b.corner)
    lines = [f"{b.title} | {directory.name} component comparison", b.body()]
    if candidate is not None:
        (directory / "candidate.spice").write_text(candidate)
        lines.append('.include "candidate.spice"')
    for name, current, nets in b.instances:
        if current == module:
            ports = candidate_ports if candidate is not None else baseline_ports
            nodes = ordered_nodes(ports, nets, aliases if candidate is not None else {})
            selected = top if candidate is not None else module
        else:
            nodes = [nets[p] for p in manifest()["modules"][current]["ports"]]
            selected = current
        lines.append(" ".join([name, *nodes, selected]))
    path = directory / "bench.spice"
    path.write_text("\n".join(lines) + "\n" + b.simulation() + ".end\n")
    proc = subprocess.run(
        [executable("ngspice"), "-b", "-o", "simulation.log", "bench.spice"],
        cwd=directory,
        capture_output=True,
        text=True,
    )
    (directory / "console.log").write_text(proc.stdout + proc.stderr)
    if proc.returncode:
        raise ValueError(f"ngspice exited {proc.returncode}; inspect {directory}")
    requested = re.findall(r"(?im)^\.meas\s+tran\s+(\S+)", path.read_text())
    values = measurements((directory / "simulation.log").read_text(), requested)
    for suffix in ("raw", "dat"):
        artifact = directory / f"comparison.{suffix}"
        if not artifact.is_file() or artifact.stat().st_size == 0:
            raise ValueError(f"Missing waveform output: {artifact}")
    return values


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("kind", choices=("delay-cell", "vcd", "medium", "fine"))
    ap.add_argument("--netlist", type=Path, required=True)
    ap.add_argument("--subckt", required=True)
    ap.add_argument(
        "--out", type=Path, required=True, help="New directory inside build/extracted"
    )
    ap.add_argument(
        "--port-map", type=Path, help="JSON: canonical port -> extracted port"
    )
    ap.add_argument("--corner", choices=("typical", "ff", "ss"), default="typical")
    ap.add_argument("--vdd", type=float, default=3.3)
    ap.add_argument("--temp", type=float, default=25)
    ap.add_argument("--vctrl", type=float, default=2.8)
    ap.add_argument(
        "--loaded",
        action="store_true",
        help="VCD only: drive the schematic Vernier/status/encoder loads instead of 5 fF",
    )
    ap.add_argument("--interval-ns", type=float, default=0.4)
    ap.add_argument("--step-ns", type=float, default=0.005)
    args = ap.parse_args()
    if args.loaded and args.kind != "vcd":
        ap.error("--loaded is supported only for vcd")
    for key in ("vdd", "vctrl", "interval_ns", "step_ns"):
        if not math.isfinite(getattr(args, key)) or getattr(args, key) <= 0:
            ap.error(f"{key} must be finite and positive")
    if not math.isfinite(args.temp):
        ap.error("temp must be finite")
    directory = args.out.resolve()
    if (
        not directory.is_relative_to(ROOT / "build/extracted")
        or directory == ROOT / "build/extracted"
    ):
        ap.error("--out must name a new directory under build/extracted/")
    candidate = args.netlist.read_text()
    ports, counts = inspect_candidate(candidate, args.subckt)
    library = pdk_root() / f"gf180mcuD/libs.ref/{SC}/spice/{SC}.spice"
    existing = {n.lower() for n in manifest()["modules"]}
    existing.update(
        line.split()[1].lower()
        for line in statements(library.read_text())
        if line.lower().startswith(".subckt ")
    )
    if args.subckt.lower() in existing:
        ap.error(
            "Give the flattened extraction a distinct name, such as tdc_medium_pex"
        )
    aliases = json.loads(args.port_map.read_text()) if args.port_map else {}
    b, module, baseline_ports = component(args)
    nets = next(nets for _, name, nets in b.instances if name == module)
    ordered_nodes(ports, nets, aliases)
    directory.mkdir(parents=True, exist_ok=False)
    record = {
        "status": "RUNNING",
        "scope": "Port-level component comparison; no DRC/LVS, extraction-accuracy or system signoff",
        "kind": args.kind,
        "load": (
            "schematic Vernier/status/encoder" if args.loaded else "component default"
        ),
        "conditions": dict(
            corner=args.corner,
            vdd=args.vdd,
            temperature_c=args.temp,
            vctrl=args.vctrl,
            interval_ns=args.interval_ns,
            max_step_ns=args.step_ns,
        ),
        "candidate_path": str(args.netlist.resolve()),
        "candidate_sha256": digest(args.netlist),
        "candidate_subckt": args.subckt,
        "candidate_ports": ports,
        "port_map": aliases,
        "candidate_entries": counts,
        "prelayout_sources": manifest()["sources"],
        "prelayout_artifacts": manifest()["artifacts"],
        "pdk_library": manifest()["pdk"],
        "runner_sha256": digest(__file__),
        "bench_generator_sha256": digest(ROOT / "scripts/benches.py"),
        "ngspice_version": subprocess.check_output(
            [executable("ngspice"), "--version"], text=True
        ),
        "ngspice_sha256": digest(executable("ngspice")),
        "pdk_models": {
            str(p.relative_to(pdk_root())): digest(p)
            for p in sorted((pdk_root() / "gf180mcuD/libs.tech/ngspice").rglob("*"))
            if p.is_file()
        },
    }
    report = directory / "comparison.json"
    try:
        results = {}
        for name, netlist in (("prelayout", None), ("extracted", candidate)):
            results[name] = run_variant(
                directory / name,
                b,
                module,
                baseline_ports,
                ports,
                args.subckt,
                aliases,
                netlist,
            )
        record["measurements"] = results
        record["extracted_minus_prelayout"] = {
            key: results["extracted"][key] - value
            for key, value in results["prelayout"].items()
        }
        record["status"] = "SIMULATED"
        record["outputs"] = {
            str(p.relative_to(directory)): digest(p)
            for p in sorted(directory.rglob("*"))
            if p.is_file()
        }
    except Exception as exc:
        record.update(status="FAILED", error=str(exc))
        raise
    finally:
        report.write_text(json.dumps(record, indent=2) + "\n")
    print(
        f"SIMULATED: {report}; inspect measurements and waveforms before accepting the layout."
    )


if __name__ == "__main__":
    main()
