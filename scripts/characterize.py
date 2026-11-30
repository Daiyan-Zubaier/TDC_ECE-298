#!/usr/bin/env python3
"""Measured transfer grids, PVT, and supply-island energy; no inferred fake samples."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from project import ROOT
from benches import medium, fine, vcd, system, FINE_STAGES
from simulate import run
from numerics import evaluate as numerical_checks

CORNERS = [("typical", 3.3, 25), ("ff", 3.6, -40), ("ss", 3.0, 125)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument(
        "--range-check",
        action="store_true",
        help="SS saturation extension beyond the initial quick grid",
    )
    ap.add_argument(
        "--nominal-dense",
        action="store_true",
        help="Dense TT-only fine/medium bin grids",
    )
    ap.add_argument("--jobs", type=int, default=int(os.getenv("TDC_JOBS", "3")))
    ap.add_argument(
        "--vctrl-only",
        action="store_true",
        help="VCTRL current/delay grid and loaded PVT cases",
    )
    ap.add_argument(
        "--numerics", action="store_true", help="Gear2 VCTRL timestep halving checks"
    )
    args = ap.parse_args()
    jobs = []
    for c, v, t in CORNERS:
        for kind, factory, step, maximum in [
            ("fine", fine, 0.1 if args.quick else 0.025, 4.0 if c == "ss" else 2.4),
            ("medium", medium, 2.5 if args.quick else 0.5, 90 if c == "ss" else 65),
        ]:
            for i in range(round(maximum / step) + 1):
                interval = i * step
                name = f"{kind}_{c}_{interval:.3f}".replace(".", "p")
                jobs.append(factory(interval, c, v, t, name))
        for bias in sorted(set([2.0, 2.2, 2.4, 2.6, 2.8, 3.0, v])):
            for loaded in (False, True):
                name = f'{"demo" if loaded else "vcd"}_{c}_{bias:.2f}'.replace(".", "p")
                jobs.append(vcd(bias, c, v, t, loaded, name))
    # Independent sweeps distinguish voltage, temperature and process effects.
    independent = (
        [("typical", v, 25) for v in (3.0, 3.6)]
        + [("typical", 3.3, t) for t in (-40, 125)]
        + [(c, 3.3, 25) for c in ("ff", "ss")]
    )
    for c, v, t in independent:
        tag = f"{c}_{v}_{t}".replace(".", "p").replace("-", "m")
        jobs += [
            fine(0.4, c, v, t, "fine_pvt_" + tag),
            medium(7, c, v, t, "medium_pvt_" + tag),
            vcd(2.8, c, v, t, True, "demo_pvt_" + tag),
        ]
    if args.vctrl_only:
        jobs = [b for b in jobs if b.metadata["kind"] in ("vcd", "demo")]
    if args.range_check:
        jobs = [
            fine(i * 0.1, "ss", 3.0, 125, f"fine_ss_{i*.1:.3f}".replace(".", "p"))
            for i in range(25, 41)
        ]
        jobs += [
            medium(i * 2.5, "ss", 3.0, 125, f"medium_ss_{i*2.5:.3f}".replace(".", "p"))
            for i in range(27, 37)
        ]
    if args.nominal_dense:
        jobs = [fine(i * 0.025, name=f"fine_typical_dense_{i:03d}") for i in range(97)]
        jobs += [
            medium(i * 0.5, name=f"medium_typical_dense_{i:03d}") for i in range(81)
        ]
        # Dense transfer tests end after the captured outputs settle. The full
        # propagation/fall waveforms are measured separately by component/PVT
        # tests; no need to repeat a 110 ns waveform for every transfer point.
        for b in jobs:
            if b.metadata["kind"] == "fine":
                b.stop = 27  # all comparisons sampled at 25 ns; keep 5 ps step
            else:
                sample = 20 + b.metadata["interval_ns"]
                b.stop = sample + 2
                b.measures = [
                    line for line in b.measures if not line.startswith(".meas tran tap")
                ]
                import re

                b.measures = [
                    re.sub(r"AT=[0-9.]+n", f"AT={sample:g}n", line)
                    for line in b.measures
                ]
            b.metadata["scope"] = (
                "settled transfer capture; propagation is measured separately"
            )

    if args.numerics:
        jobs = [vcd(name="vcd_step_check"), vcd(loaded=True, name="demo_step_check")]
        for b in jobs:
            b.step = 0.0025
            b.metadata["diagnostic"] = True
        core = system(mode=1, name="system_fine_step_check")
        core.step = 0.05
        core.metadata["diagnostic"] = True
        jobs.append(core)
        capture = system(mode=1, name="system_fine_capture_step_check")
        capture.step = 0.0125
        capture.stop = 750
        capture.metadata.update(
            kind="system_capture",
            diagnostic=True,
            scope="Actual full-core capture at 12.5 ps maximum step; ends before controller completion.",
        )
        capture.measures = [
            line
            for line in capture.measures
            if not any((" " + p) in line for p in ("raw0_", "status0_", "held0_"))
        ]
        for i in range(FINE_STAGES):
            capture.sample(f"comparison_{i}", f"xdut.demo_fine_{i}", 740)
        jobs.append(capture)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(run, jobs))
    out = ROOT / "build/characterization"
    out.mkdir(exist_ok=True)
    record = {
        "classification": "transistor-level prelayout",
        "sampling": "quick" if args.quick else "dense",
        "results": results,
        "limitations": [
            "Ideal supplies and stimuli; no routing/pad parasitics or mismatch Monte Carlo.",
            "Grid transitions bracket bin edges; plots show measured samples only.",
            "Energy integrates total signed source draw, including static current, over 4–90 ns.",
        ],
    }
    (
        out
        / (
            "numerics.json"
            if args.numerics
            else (
                "vctrl.json"
                if args.vctrl_only
                else (
                    "nominal_dense.json"
                    if args.nominal_dense
                    else (
                        "range_check.json"
                        if args.range_check
                        else "characterization.json"
                    )
                )
            )
        )
    ).write_text(json.dumps(record, indent=2) + "\n")
    if args.numerics:
        compared = {r["name"]: r for r in results}
        for name in ("vcd", "demo", "system_fine"):
            path = ROOT / f"build/simulations/{name}/result.json"
            if path.exists():
                base = json.loads(path.read_text())
                if (
                    base["circuits"] == results[0]["circuits"]
                    and base["pdk_models"] == results[0]["pdk_models"]
                ):
                    compared[name] = base
        checks = numerical_checks(compared)
        (out / "numerical_checks.json").write_text(json.dumps(checks, indent=2) + "\n")
        print(json.dumps(checks, indent=2))
        if any(c["status"] != "PASS" for c in checks.values()):
            raise SystemExit(
                "Numerical comparison failed or baseline is missing. Run current sim-components/sim-system first; inspect numerical_checks.json."
            )
    print(
        f"PASS: {len(results)} transistor characterization points, retaining all raw data."
    )


if __name__ == "__main__":
    main()
