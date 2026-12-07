#!/usr/bin/env python3
"""Mismatch-only Monte Carlo for the Vernier (fine) and medium delay lines.

Reuses the canonical transistor benches in benches.py (same DUT, stimulus and
measurements as `make sim-components`). Each run gets its own ngspice seed and a
copy of the PDK's design.ngspice with sw_stat_mismatch=1 (sw_stat_global stays
0), so neighbouring transistors differ but the process corner is fixed.

Before any statistics are reported, three checks must pass:
  1. the nominal run (mismatch off) succeeds;
  2. re-running the first seed gives identical results (seed is honoured);
  3. different seeds give different stage delays (mismatch reaches the cells).
If any check fails the script stops instead of printing misleading numbers.

Run inside the project tools, e.g.
    ./tools/run python3 scripts/monte_carlo.py --runs 5      # smoke test
    ./tools/run python3 scripts/monte_carlo.py --runs 100    # full run
    ./tools/run python3 scripts/monte_carlo.py --bench both --corner fs --dummy-load
Results: build/montecarlo/[dummy_loaded/]<bench>_<corner>/
--dummy-load adds a matching next-cell input to each terminal node in the
simulation netlist. The existing tap/comparator and the stage count are preserved.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import json
import math
import os
import re
import subprocess
import sys
import time

from project import ROOT, SC, executable, pdk_root
from benches import fine, medium, prepare_models, FINE_STAGES

OUT = ROOT / "build/montecarlo"
ERRORS = r"(?im)(^error|fatal|timestep too small|simulation\(s\) aborted|measure.*failed|unknown subckt|unknown model|no such vector)"
CORNERS = {
    "typical": (3.3, 25),
    "ff": (3.6, -40),
    "ss": (3.0, 125),
    "fs": (3.3, 25),
    "sf": (3.3, 25),
}
INPUT_EDGE = 5e-9 + 10e-12  # pulse() starts at 5 ns with a 20 ps ramp: VDD/2 at 5.01 ns
MEDIUM_TAPS = 32
MEDIUM_BINS = 16


# --------------------------------------------------------------------------- models
def mismatch_design_file(directory):
    """Copy design.ngspice with mismatch on and global variation off."""
    source = pdk_root() / "gf180mcuD/libs.tech/ngspice/design.ngspice"
    lines = source.read_text().splitlines(keepends=True)
    found = {"sw_stat_mismatch": 0, "sw_stat_global": 0}
    for i, line in enumerate(lines):
        if line.lstrip().startswith("*"):
            continue  # comment table also mentions the switches
        for name, value in (("sw_stat_mismatch", "1"), ("sw_stat_global", "0")):
            new, n = re.subn(rf"(\b{name}\s*=\s*)[^\s]+", rf"\g<1>{value}", line)
            if n:
                found[name] += n
                line = new
        lines[i] = line
    if found != {"sw_stat_mismatch": 1, "sw_stat_global": 1}:
        raise SystemExit(
            f"Unexpected design.ngspice layout in {source}: switch definitions found {found}. "
            "Not guessing; inspect the file."
        )
    path = directory / "design_mismatch.ngspice"
    path.write_text("".join(lines))
    return path


def prepare(directory, corner, mismatch):
    prepare_models(directory, corner)  # includes Dayab's PDK/netlist consistency check
    if mismatch:
        models = directory / "pdk_models.spice"
        text = models.read_text()
        original = f'"{pdk_root() / "gf180mcuD/libs.tech/ngspice/design.ngspice"}"'
        if text.count(original) != 1:
            raise SystemExit(f"Could not locate design.ngspice include in {models}")
        models.write_text(text.replace(original, f'"{mismatch_design_file(directory)}"'))


def load_terminal_stage(directory, kind):
    """Add the missing next-cell input load inside a simulation-local DUT."""
    if kind == "fine":
        module = "tdc_vernier"
        loads = [(f"slow_{FINE_STAGES - 1}", "dlya_4"), (f"fast_{FINE_STAGES - 1}", "dlya_1")]
    else:
        module = "tdc_medium"
        loads = [(f"taps_{MEDIUM_TAPS - 1}", "dlyc_1")]
    original = ROOT / "synth" / f"{module}.spice"
    local = directory / f"{module}_loaded.spice"
    body = original.read_text()
    end = f".ends {module}"
    assert body.count(end) == 1
    devices = []
    for node, cell in loads:
        # The existing comparator remains connected. Only the next delay gate is missing.
        assert re.search(rf"^X\S+ \S+ {node} VPWR VPWR VGND VGND {SC}__{cell}$", body, re.M)
        devices.append(f"Xload_{node} {node} dummy_{node} VPWR VPWR VGND VGND {SC}__{cell}")
    local.write_text(body.replace(end, "\n".join([*devices, end])))
    includes = directory / "circuit_models.spice"
    text = includes.read_text()
    assert text.count(str(original)) == 1
    includes.write_text(text.replace(str(original), local.name))


def device_report():
    """Which transistor models the DUT cells use, and whether each has a mismatch hook."""
    cells = {"dlya_1", "dlya_4", "dlyc_1", "dffq_1"}
    library = (pdk_root() / f"gf180mcuD/libs.ref/{SC}/spice/{SC}.spice").read_text()
    used = set()
    for cell in cells:
        m = re.search(rf"(?ims)^\.subckt\s+{SC}__{cell}\b(.*?)^\.ends", library)
        if not m:
            continue
        for line in m.group(1).splitlines():
            tok = line.split()
            if tok and tok[0][0].upper() in "MX":
                names = [t for t in tok[1:] if "=" not in t]
                if names:
                    used.add(names[-1].lower())
    model_text = (pdk_root() / "gf180mcuD/libs.tech/ngspice/sm141064.ngspice").read_text()
    report = {}
    for dev in sorted(used):
        blocks = re.findall(rf"(?ims)^\.subckt\s+{re.escape(dev)}\b.*?^\.ends", model_text)
        report[dev] = (
            "mismatch hook present"
            if any("sw_stat_mismatch" in b for b in blocks)
            else "NO subckt with sw_stat_mismatch found"
        )
    return report


# --------------------------------------------------------------------------- runs
def make_bench(kind, corner, name, interval):
    vdd, temp = CORNERS[corner]
    if kind == "fine":
        return fine(interval if interval is not None else 0.4, corner, vdd, temp, name)
    return medium(interval if interval is not None else 7, corner, vdd, temp, name)


def deck_for(bench, seed):
    deck = bench.deck().replace("\nrun\n", "\nset num_threads=1\nrun\n")
    # Keep only measurements: drop waveform dumps (hundreds of runs would fill the disk).
    deck = re.sub(r"(?m)^write \S+\.raw\n", "", deck)
    deck = re.sub(r"(?m)^set wr_singlescale\nset wr_vecnames\nwrdata [^\n]*\n", "", deck)
    title, rest = deck.split("\n", 1)
    if seed is not None:
        rest = f".option seed={seed}\n" + rest
    return title + "\n" + rest


def simulate(kind, corner, label, seed, interval, dummy_load, folder):
    name = f"{kind}_{label}"
    directory = folder / "runs" / label
    directory.mkdir(parents=True, exist_ok=True)
    bench = make_bench(kind, corner, name, interval)
    prepare(directory, corner, mismatch=seed is not None)
    if dummy_load:
        load_terminal_stage(directory, kind)
    deck = deck_for(bench, seed)
    deck_path, log_path = directory / f"{name}.spice", directory / f"{name}.log"
    deck_path.write_text(deck)
    started = time.monotonic()
    with (directory / "console.log").open("w") as console:
        proc = subprocess.run(
            [executable("ngspice"), "-b", "-o", str(log_path), str(deck_path)],
            cwd=directory, stdout=console, stderr=subprocess.STDOUT,
            env={**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"},
        )
    log = log_path.read_text() if log_path.exists() else ""
    record = {"label": label, "seed": seed, "elapsed_s": round(time.monotonic() - started, 1)}
    if proc.returncode or re.search(ERRORS, log):
        record.update(status="FAIL", reason=f"ngspice error (see {log_path})")
        return record
    values = {k.lower(): float(v) for k, v in
              re.findall(r"(?im)^([a-z][a-z0-9_]*)\s*=\s*([-+\d.eE]+)", log)}
    wanted = (
        [f"slow{i}" for i in range(FINE_STAGES)] + [f"fast{i}" for i in range(FINE_STAGES)]
        if kind == "fine" else [f"tap{i}" for i in range(MEDIUM_TAPS)]
    )
    missing = [w for w in wanted if w not in values]
    if missing:
        record.update(status="FAIL", reason=f"edge never crossed VDD/2: {missing[:4]}")
        return record
    interval_s = bench.metadata["interval_ns"] * 1e-9
    if kind == "fine":
        slow = [values[f"slow{i}"] for i in range(FINE_STAGES)]
        fast = [values[f"fast{i}"] - interval_s for i in range(FINE_STAGES)]
        record.update(status="PASS", slow=slow, fast=fast)
    else:
        record.update(status="PASS", taps=[values[f"tap{i}"] for i in range(MEDIUM_TAPS)])
    return record


# --------------------------------------------------------------------------- analysis
def stage_delays(times):
    edges = [INPUT_EDGE] + list(times)
    return [b - a for a, b in zip(edges, edges[1:])]


def thresholds(kind, r):
    """Bin edges in seconds: the input interval at which each output bit flips."""
    if kind == "fine":
        # fine[j] = 1 when the fast edge reaches stage j before the slow one.
        return [s - f for s, f in zip(r["slow"], r["fast"])]
    # therm[b] samples taps[2b+1]; it is 1 when that tap rose before capture.
    return [r["taps"][2 * b + 1] - INPUT_EDGE for b in range(MEDIUM_BINS)]


def linearity(edges):
    n = len(edges) - 1
    lsb = (edges[-1] - edges[0]) / n  # endpoint-fit LSB of this chip
    widths = [b - a for a, b in zip(edges, edges[1:])]
    dnl = [w / lsb - 1 for w in widths]
    inl = [(e - edges[0]) / lsb - k for k, e in enumerate(edges)]
    return lsb, widths, dnl, inl


def stats(xs):
    n = len(xs)
    mean = sum(xs) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in xs) / (n - 1)) if n > 1 else 0.0
    s = sorted(xs)
    pct = lambda p: s[min(n - 1, max(0, round(p / 100 * (n - 1))))]
    return {"mean": mean, "sigma": sd, "min": s[0], "max": s[-1], "p5": pct(5), "p95": pct(95)}


def same(a, b, kind):
    keys = ("slow", "fast") if kind == "fine" else ("taps",)
    return all(abs(x - y) <= 1e-15 for k in keys for x, y in zip(a[k], b[k]))


def analyse(kind, corner, nominal, runs, repeat, devices, args, folder):
    passed = [r for r in runs if r["status"] == "PASS"]
    failed = [r for r in runs if r["status"] != "PASS"]
    summary = {
        "bench": kind, "corner": corner, "vdd": CORNERS[corner][0], "temp_c": CORNERS[corner][1],
        "terminal_dummy_load": args.dummy_load, "interval_ns": make_bench(kind, corner, "info", args.interval).metadata["interval_ns"],
        "variation": "local mismatch only (sw_stat_mismatch=1, sw_stat_global=0)",
        "netlist": "transistor-level prelayout (same benches as make sim-components); no routing parasitics",
        "runs_requested": len(runs), "runs_passed": len(passed),
        "failed_runs": [{"seed": r["seed"], "reason": r["reason"]} for r in failed],
        "transistor_models": devices,
    }
    checks = {
        "nominal_ok": nominal["status"] == "PASS",
        "seed_repeatable": repeat["status"] == "PASS" and runs[0]["status"] == "PASS" and same(runs[0], repeat, kind),
        "mismatch_active": len(passed) >= 2 and not all(same(passed[0], r, kind) for r in passed[1:]),
    }
    summary["sanity_checks"] = checks

    def write():
        (folder / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    if not checks["nominal_ok"]:
        summary["verdict"] = "ABORTED: nominal (mismatch-off) run failed; fix the bench first."
        write()
        return summary
    if len(passed) < 2:
        summary["verdict"] = f"ABORTED: only {len(passed)} of {len(runs)} seeded runs passed; see failed_runs."
        write()
        return summary
    if not checks["mismatch_active"]:
        summary["verdict"] = ("ABORTED: every seed gave identical delays, so mismatch is not reaching "
                              "the cells. See transistor_models. No statistics reported.")
        write()
        return summary
    if not checks["seed_repeatable"]:
        summary["verdict"] = "ABORTED: repeated seed did not reproduce its stage delays."
        write()
        return summary

    # per-stage delays
    if kind == "fine":
        per_stage = {
            "slow_cell_delay": [[stage_delays(r["slow"])[j] for r in passed] for j in range(FINE_STAGES)],
            "fast_cell_delay": [[stage_delays(r["fast"])[j] for r in passed] for j in range(FINE_STAGES)],
        }
        per_stage["vernier_step"] = [[s - f for s, f in zip(a, b)] for a, b in
                                     zip(per_stage["slow_cell_delay"], per_stage["fast_cell_delay"])]
        nom_steps = [s - f for s, f in zip(stage_delays(nominal["slow"]), stage_delays(nominal["fast"]))]
        nominal_view = {"vernier_step_s": nom_steps}
    else:
        per_stage = {"cell_delay": [[stage_delays(r["taps"])[j] for r in passed] for j in range(MEDIUM_TAPS)]}
        nominal_view = {"cell_delay_s": stage_delays(nominal["taps"])}
    summary["nominal"] = nominal_view
    summary["per_stage"] = {k: [stats(v) for v in vals] for k, vals in per_stage.items()}

    nom_lsb, _, nom_dnl, nom_inl = linearity(thresholds(kind, nominal))
    summary["nominal"].update(lsb_s=nom_lsb, dnl_lsb=nom_dnl, inl_lsb=nom_inl)
    lsbs, max_dnl, max_inl, dnl_cols = [], [], [], None
    rows = []
    nonmono = 0
    for r in passed:
        edges = thresholds(kind, r)
        lsb, widths, dnl, inl = linearity(edges)
        nonmono += any(width <= 0 for width in widths)
        lsbs.append(lsb)
        max_dnl.append(max(abs(x) for x in dnl))
        max_inl.append(max(abs(x) for x in inl))
        dnl_cols = dnl_cols or [[] for _ in dnl]
        for j, x in enumerate(dnl):
            dnl_cols[j].append(x)
        rows.append([r["seed"], lsb] + edges + dnl + inl)
    summary["linearity"] = {
        "lsb_s": stats(lsbs),
        "max_abs_dnl_lsb": stats(max_dnl),
        "max_abs_inl_lsb": stats(max_inl),
        "dnl_by_bin_lsb": [stats(c) for c in dnl_cols],
        "chips_with_missing_or_reversed_bins": nonmono,
        "definition": "endpoint fit per chip: LSB=(last edge-first edge)/(N-1); DNL=width/LSB-1; INL=(edge-first)/LSB-index",
    }
    summary["limitations"] = [
        "Bin edges come from delay-cell arrival times; flip-flop setup-time mismatch is not included.",
        "Prelayout netlist: routing parasitics are not included.",
        f"One corner ({corner}); global process variation is off by design (that is what corners cover).",
    ]
    hi = summary["linearity"]["max_abs_dnl_lsb"]
    summary["verdict"] = (
        f"{len(passed)}/{len(runs)} chips simulated. Worst |DNL| per chip: mean {hi['mean']:.3f} LSB, "
        f"95th percentile {hi['p95']:.3f} LSB, max {hi['max']:.3f} LSB. "
        f"{nonmono} chip(s) with a missing/reversed bin (nonpositive width)."
    )
    n_edges = len(thresholds(kind, passed[0]))
    with (folder / "runs.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["seed", "lsb_s"] + [f"edge{k}_s" for k in range(n_edges)]
                   + [f"dnl{k}" for k in range(n_edges - 1)] + [f"inl{k}" for k in range(n_edges)])
        w.writerows(rows)
    try:
        plot(kind, corner, folder, per_stage, dnl_cols, max_dnl, summary)
    finally:
        write()
    return summary


def plot(kind, corner, folder, per_stage, dnl_cols, max_dnl, summary):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as e:  # plotting is optional; numbers are already saved
        summary["plot"] = f"skipped: {e}"
        return
    key = "vernier_step" if kind == "fine" else "cell_delay"
    data = [[x * 1e12 for x in col] for col in per_stage[key]]
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    ax[0].boxplot(data, showfliers=True)
    ax[0].set_xticks(range(1, len(data) + 1), [str(i) for i in range(len(data))], fontsize=7)
    ax[0].set_xlabel("stage"); ax[0].set_ylabel("ps")
    ax[0].set_title("Vernier step (slow − fast) per stage" if kind == "fine" else "Medium cell delay per stage")
    ax[1].boxplot(dnl_cols, showfliers=True)
    ax[1].set_xticks(range(1, len(dnl_cols) + 1), [str(i + 1) for i in range(len(dnl_cols))], fontsize=7)
    ax[1].axhline(0, color="gray", lw=0.8)
    ax[1].set_xlabel("bin"); ax[1].set_ylabel("DNL (LSB)"); ax[1].set_title("DNL per bin across chips")
    ax[2].hist(max_dnl, bins=20)
    ax[2].set_xlabel("worst |DNL| on the chip (LSB)"); ax[2].set_ylabel("chips")
    ax[2].set_title("Worst-bin DNL distribution")
    fig.suptitle(f"{kind} line, {corner} corner, mismatch Monte Carlo ({summary['runs_passed']} chips)")
    fig.tight_layout()
    fig.savefig(folder / "montecarlo.png", dpi=140)
    plt.close(fig)


# --------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", type=int, default=100, help="number of mismatch seeds (default 100)")
    ap.add_argument("--bench", choices=["fine", "medium", "both"], default="both")
    ap.add_argument("--corner", choices=sorted(CORNERS), default="typical")
    ap.add_argument("--seed-start", type=int, default=1)
    ap.add_argument("--interval", type=float, default=None,
                    help="START->STOP stimulus in ns (default: bench default; does not affect stage delays)")
    ap.add_argument("--jobs", type=int, default=int(os.getenv("TDC_JOBS", "3")))
    ap.add_argument("--dummy-load", action="store_true", help="terminate each delay line with a matching delay-cell input in the simulation")
    args = ap.parse_args()
    output = OUT / "dummy_loaded" if args.dummy_load else OUT
    if args.jobs < 1:
        ap.error("--jobs must be positive")
    if args.runs < 2:
        ap.error("--runs must be at least 2 (needed to see any variation)")

    devices = device_report()
    print("Transistor models used by the delay/flop cells:")
    for dev, status in devices.items():
        print(f"  {dev}: {status}")

    kinds = ["fine", "medium"] if args.bench == "both" else [args.bench]
    seeds = list(range(args.seed_start, args.seed_start + args.runs))
    for kind in kinds:
        folder = output / f"{kind}_{args.corner}"
        print(f"\n=== {kind} line, {args.corner}: nominal + {len(seeds)} seeds + 1 repeat ===")
        nominal = simulate(kind, args.corner, "nominal", None, args.interval, args.dummy_load, folder)
        if nominal["status"] != "PASS":
            sys.exit(f"Nominal {kind} run failed: {nominal['reason']}. Not starting Monte Carlo.")
        print(f"  nominal OK ({nominal['elapsed_s']} s)")
        jobs = [(f"seed{s:04d}", s) for s in seeds] + [("repeat", seeds[0])]
        results = {}
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            futures = {pool.submit(simulate, kind, args.corner, lab, s, args.interval, args.dummy_load, folder): lab for lab, s in jobs}
            for done, fut in enumerate(as_completed(futures), 1):
                r = fut.result()
                results[futures[fut]] = r
                print(f"  [{done}/{len(jobs)}] {r['label']}: {r['status']} ({r['elapsed_s']} s)"
                      + (f" - {r['reason']}" if r["status"] != "PASS" else ""), flush=True)
        runs = [results[lab] for lab, _ in jobs[:-1]]
        summary = analyse(kind, args.corner, nominal, runs, results["repeat"], devices, args, folder)
        print(f"\nSanity checks: {summary['sanity_checks']}")
        print(summary["verdict"])
        print(f"Results: {folder}")
        if summary["verdict"].startswith("ABORTED"):
            sys.exit(1)


if __name__ == "__main__":
    main()
