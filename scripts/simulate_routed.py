#!/usr/bin/env python3
"""Run full transistor transactions with routed wire RC and the extracted VCTRL.

The protocol assertions are shared with the schematic regression. This does
not replace dense post-layout calibration or power-grid IR/EM verification.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re

from benches import system
from project import ROOT, digest, manifest, pdk_root
import simulate


CASE_OPTIONS = {
    "external": {},
    "fine": {"mode": 1},
    "repeat": {"repeat": True},
    "timeout": {"timeout": True},
    "fine_half": {"mode": 1},
}


def routed_deck(bench, circuit, ports, observations):
    # Keep every original stimulus and protocol assertion. Only replace DUT.
    nets = bench.instances[0][2]
    deck = (
        "Full routed TDC: interconnect RC + transistor cells + VCTRL PEX\n"
        + ".option klu noinit method=gear maxord=2\n"
        + ".include pdk_models.spice\n"
        + f'.lib "{pdk_root()}/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" diode_{bench.corner}\n'
        + circuit
        + "\n"
        + bench.body(include=False)
        + "Xdut "
        + " ".join(nets[p] for p in ports)
        + " tt_um_tdc_routed\n"
        + bench.simulation()
        + ".end\n"
    )
    return re.sub(
        r"v\([^)]+\)",
        lambda m: observations.get(m[0].lower(), m[0]),
        deck,
        flags=re.IGNORECASE,
    )


def write_input_status(target, circuit_path, status):
    inputs = {
        "circuit_sha256": digest(circuit_path),
        "source": str(circuit_path),
        "status": status,
    }
    (target / "routed_inputs.json").write_text(json.dumps(inputs, indent=2) + "\n")


def argument_parser(description=__doc__, *, require_bias=False):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--circuit", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--bias",
        type=float,
        required=require_bias,
        help="Override the VCTRL testbench supply in volts for all selected cases",
    )
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument(
        "--cases",
        nargs="+",
        choices=CASE_OPTIONS,
        default=list(CASE_OPTIONS),
    )
    return parser


def run_suite(args, *, bias=None):
    circuit = args.circuit.read_text()
    export = json.loads(args.circuit.with_name("export.json").read_text())
    observations = {
        "v(xdut." + alias.lower() + ")": "v(xdut." + node.lower() + ")"
        for alias, node in export["probe_nodes"].items()
    }
    ports = manifest()["modules"]["tt_um_tdc"]["ports"]
    args.out.mkdir(parents=True, exist_ok=False)
    sources = [
        "scripts/simulate_routed.py",
        "scripts/simulate.py",
        "scripts/benches.py",
        "scripts/export_routed_spice.py",
        "scripts/simulate_routed_bias.py",
    ]
    hashes = {name: digest(ROOT / name) for name in sources}
    (args.out / "execution_sources.json").write_text(json.dumps(hashes, indent=2) + "\n")
    simulate.OUT = args.out.resolve()

    def run_case(name):
        options = CASE_OPTIONS[name].copy()
        if bias is not None:
            options["bias"] = bias
        bench = system(name=f"routed_{name}", **options)
        if name == "fine_half":
            bench.step /= 2
        bench.metadata["integration"] = "gear2"
        bench.metadata["matrix_solver"] = "KLU"
        bench.metadata["observation_nodes"] = observations
        deck = routed_deck(bench, circuit, ports, observations)
        bench.deck = lambda: deck
        # Save a pending record so an interrupted/failed run cannot look complete.
        target = args.out / bench.name
        target.mkdir()
        write_input_status(target, args.circuit, "RUNNING")
        simulate.run(bench)
        # The shared runner also writes its result. Correct its explicit scope
        # and add the routed-model identity before exposing this as evidence.
        path = target / "result.json"
        record = json.loads(path.read_text())
        record.update(
            classification="Transistor library cells with extracted routed interconnect RC and VCTRL device/RC PEX",
            routed_circuit_sha256=digest(args.circuit),
            limitations=[
                "Ideal top-level power grid",
                "Vendor standard-cell internal models",
                "Supply-only fillers omitted; currents are not whole-block currents",
                "Functional transactions, not dense delay-bin calibration",
            ],
        )
        path.write_text(json.dumps(record, indent=2) + "\n")
        write_input_status(target, args.circuit, "PASS")
        return record

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(run_case, args.cases))
    if "fine" in args.cases and "fine_half" in args.cases:
        fine = next(r for r in results if r["name"] == "routed_fine")
        half = next(r for r in results if r["name"] == "routed_fine_half")
        assert (
            fine["shots"] == half["shots"]
        ), "Fine result changed on halving the integration step"
    (args.out / "verification.json").write_text(
        json.dumps(dict(status="PASS", runs=results), indent=2) + "\n"
    )


def main(*, require_bias=False):
    parser = argument_parser(require_bias=require_bias)
    args = parser.parse_args()
    if args.bias is not None and not 0 < args.bias < float("inf"):
        parser.error("--bias must be finite and positive")
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    if len(args.cases) != len(set(args.cases)):
        parser.error("each case may only be selected once")
    run_suite(args, bias=args.bias)


if __name__ == "__main__":
    main()
