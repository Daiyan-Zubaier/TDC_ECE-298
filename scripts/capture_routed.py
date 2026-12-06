#!/usr/bin/env python3
"""Short routed fine-capture diagnostic; does not check a completed transaction."""

import argparse
import json
from pathlib import Path
import re
import numpy as np
from benches import system, FINE_STAGES
from project import digest, manifest, pdk_root
import simulate

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--circuit", type=Path, required=True)
parser.add_argument("--out", type=Path, required=True)
parser.add_argument("--bias", type=float, default=2.8)
parser.add_argument("--step", type=float, default=0.025)
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=False)
simulate.OUT = args.out.resolve()
bench = system(mode=1, bias=args.bias, name="capture", start_shift=-200)
bench.stop, bench.step = 500, 0.1
bench.lines = [line.replace("657.4n", "457.4n") for line in bench.lines]
# Complete the real 16-cycle reset/clear sequence before START. A separate,
# unloaded testbench source creates time breakpoints around the measurement;
# it has no connection to the DUT. Assert actual saved timestep spacing below.
assert 0 < args.step <= 0.1
guard = [f"{390+i*args.step:.10g}n {i % 2}" for i in range(round(100 / args.step) + 1)]
bench.lines.append("Vstep_guard step_guard 0 PWL(0 0 " + " ".join(guard) + ")")
bench.measures, bench.checks = [], []
bench.bitcheck("reset_data", [f"uo_out_{i}" for i in range(8)], 30, 0)
bench.bitcheck("before_launch", ["xdut.start_launched"], 380, 0)
bench.bitcheck("after_launch", ["xdut.start_launched"], 450, 1)
bench.bitcheck("busy", ["uio_out_0", "uio_out_1"], 450, 2)
for i in range(FINE_STAGES):
    bench.sample(f"comparison_{i}", f"xdut.demo_fine_{i}", 480)
export = json.loads(args.circuit.with_name("export.json").read_text())
observations = {
    "v(xdut." + alias.lower() + ")": "v(xdut." + node.lower() + ")"
    for alias, node in export["probe_nodes"].items()
}
bench.metadata = dict(
    kind="system_capture",
    vctrl=args.bias,
    accepted_start_ns=410,
    integration="gear2",
    matrix_solver="KLU",
    observation_nodes=observations,
    fine_window_ns=[390, 490],
    fine_step_ns=args.step,
    scope="Capture only after real reset clearing; no completed DONE transaction",
)
ports = manifest()["modules"]["tt_um_tdc"]["ports"]
nets = bench.instances[0][2]
deck = (
    "Routed capture diagnostic, early launch, no complete transaction\n"
    + ".option klu noinit method=gear maxord=2\n.include pdk_models.spice\n"
    + f'.lib "{pdk_root()}/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" diode_{bench.corner}\n'
    + args.circuit.read_text()
    + "\n"
    + bench.body(include=False)
    + "Xdut "
    + " ".join(nets[p] for p in ports)
    + " tt_um_tdc_routed\n"
    + bench.simulation()
    + ".end\n"
)
deck = re.sub(
    r"v\([^)]+\)", lambda m: observations.get(m[0].lower(), m[0]), deck, flags=re.I
)
bench.deck = lambda: deck
result = simulate.run(bench)
times = np.loadtxt(args.out / "capture/capture.dat", skiprows=1, usecols=0)
inside = times[(times >= 400e-9) & (times <= 480e-9)]
assert len(inside) > 1 and np.max(np.diff(inside)) <= args.step * 1e-9 * 1.00001
result.update(
    classification="Routed transistor capture diagnostic; not a complete transaction",
    routed_circuit_sha256=digest(args.circuit),
    diagnostic_source_sha256=digest(Path(__file__)),
    observed_measurement_max_step_ns=float(np.max(np.diff(inside)) * 1e9),
)
(args.out / "capture/result.json").write_text(json.dumps(result, indent=2) + "\n")
