#!/usr/bin/env python3
"""Report figures from saved ngspice tables only; historical figures stay separate."""
import csv
import json
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from project import ROOT, manifest, digest
from calibration_report import generate as calibration_figures
from benches import FINE_STAGES
from simulate import VERIFICATION_SOURCES

OUT = ROOT / "reports/current"
DATA = OUT / "data"
FIG = OUT / "figures"
SAVED = []
COLORS = {"typical": "#287271", "ff": "#3666a4", "ss": "#b7652a"}


def save(fig, name, records):
    SAVED.append(name + ".png")
    fig.savefig(FIG / (name + ".png"), dpi=180, bbox_inches="tight")
    fig.savefig(FIG / (name + ".svg"), bbox_inches="tight")
    plt.close(fig)
    (DATA / (name + ".json")).write_text(json.dumps(records, indent=2) + "\n")


def table(name, rows):
    if not rows:
        return
    keys = list(rows[0])
    with (DATA / (name + ".csv")).open("w") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)


def traces(r):
    p = ROOT / r["dat"]["path"]
    assert digest(p) == r["dat"]["sha256"], p
    names = p.read_text().splitlines()[0].lower().split()
    values = np.loadtxt(p, skiprows=1)
    d = dict(zip(names, values.T))
    np.savez_compressed(DATA / (r["name"] + "_waveforms.npz"), **d)
    return d


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(exist_ok=True)
    m = manifest()
    results = []
    stale = []
    for p in sorted((ROOT / "build/simulations").glob(" */result.json")):
        r = json.loads(p.read_text())
        if (
            r["circuits"] != m["artifacts"]
            or r.get("verification_sources") != VERIFICATION_SOURCES
        ):
            stale.append(r["name"])
            continue
        if (
            r["status"] == "PASS"
            and not r["metadata"].get("diagnostic")
            and r["name"] not in ("vcd_gear_check", "system_klu")
        ):
            results.append(r)
    if not results:
        raise SystemExit(
            "No current transistor results. Run make sim-components / sim-system / characterize-quick first."
        )
    electrical_environment = {
        k: results[0][k] for k in ("pdk_models", "simulator_sha256")
    }
    assert all(
        {k: r[k] for k in electrical_environment} == electrical_environment
        for r in results
    ), "Mixed PDK-model or simulator versions; do not combine them into one characterization"
    (DATA / "measurements.json").write_text(json.dumps(results, indent=2) + "\n")
    defaults = {
        r["name"]: r
        for r in results
        if r["name"]
        in (
            "coarse_counter",
            "medium",
            "fine",
            "vcd",
            "demo",
            "system",
            "system_fine",
            "system_sequence",
        )
    }
    for name, r in defaults.items():
        d = traces(r)
        t = d["time"] * 1e9
        if name in ("fine", "demo"):
            fig, axs = plt.subplots(3, 1, figsize=(11, 9), layout="constrained")
            inp = ("slow_in", "fast_in") if name == "fine" else ("launch", "delayed")
            for n in inp:
                axs[0].plot(t, d[f"v({n})"], label=n)
            for i in range(FINE_STAGES):
                axs[1].plot(t, d[f"v(xdut.slow_{i})"], label=f"slow {i}", lw=0.9)
                axs[1].plot(t, d[f"v(xdut.fast_{i})"], ls="--", lw=0.9)
                axs[2].plot(t, d[f"v(fine_{i})"] + 4 * i, label=f"Q{i}", lw=1)
            axs[0].legend()
            axs[1].legend(ncol=3, fontsize=8)
            axs[2].legend(ncol=3, fontsize=8)
            for ax in axs:
                ax.set(xlabel="Time (ns)", ylabel="Voltage (V)", xlim=(4.8, 12))
                ax.grid(alpha=0.15)
            axs[1].set_title("Slow solid / fast dashed: actual loaded node waveforms")
            axs[2].set_ylabel("Comparator voltage + 4 × index (V)")
        elif name == "medium":
            fig, axs = plt.subplots(2, 1, figsize=(11, 7), layout="constrained")
            for i in range(16):
                axs[0].plot(t, d[f"v(xdut.taps_{2*i+1})"], label=f"tap {i}", lw=0.8)
            for i in range(16):
                axs[1].plot(t, d[f"v(therm_{i})"] + 4 * i, lw=0.8)
            axs[0].legend(ncol=4, fontsize=8)
            axs[0].set(ylabel="Loaded tap voltage (V)", xlim=(4, 45))
            axs[1].set(ylabel="Snapshot voltage + 4 × index (V)", xlim=(4, 25))
            for ax in axs:
                ax.set_xlabel("Time (ns)")
        elif name == "system_sequence":
            fig, axs = plt.subplots(4, 1, figsize=(11, 10), layout="constrained")
            time_us = t / 1000
            for i, (n, label) in enumerate(
                [("ui_in_0", "START"), ("ui_in_1", "STOP"), ("ui_in_6", "MODE")]
            ):
                axs[0].plot(time_us, d[f"v({n})"] + 4 * i, label=label)
            for i, label in enumerate(("DONE", "BUSY", "ERROR")):
                axs[1].plot(time_us, d[f"v(uio_out_{i})"] + 4 * i, label=label)
            word = sum(
                (d[f"v(uo_out_{i})"] > r["vdd"] / 2).astype(int) << i for i in range(8)
            )
            axs[2].plot(time_us, word, drawstyle="steps-post")
            for i, shot in enumerate(r["shots"]):
                axs[2].annotate(
                    f'0x{shot["raw"]:02X}' + (" ERROR" if shot["flags"] & 4 else ""),
                    ((1500 + 1800 * i) / 1000, shot["raw"]),
                    xytext=(0, 12),
                    textcoords="offset points",
                    ha="center",
                    fontsize=8,
                )
            axs[3].plot(time_us, d["v(ua_0)"])
            for ax in axs[:2]:
                ax.set_ylabel("Voltage + 4 × row (V)")
                ax.legend(ncol=3, loc="upper left")
            axs[2].set(ylabel="Raw byte (decimal)", ylim=(-10, 160))
            axs[2].set_title("Thresholded output bits; result is meaningful after DONE")
            axs[3].set_ylabel("VCTRL (V)")
            for ax in axs:
                ax.set_xlabel("Time (µs)")
                ax.grid(alpha=0.15)
        elif name in ("system", "system_fine"):
            fig, axs = plt.subplots(3, 1, figsize=(11, 8), layout="constrained")
            for n in ("clk", "ui_in_0", "ui_in_1"):
                axs[0].plot(t, d[f"v({n})"], label=n)
            for i, n in enumerate(("DONE", "BUSY", "ERROR")):
                axs[1].plot(t, d[f"v(uio_out_{i})"], label=n)
            for i in range(8):
                axs[2].plot(t, d[f"v(uo_out_{i})"] + 4 * i, label=f"bit {i}")
            for ax in axs:
                ax.legend(ncol=4)
                ax.set(xlabel="Time (ns)", ylabel="Voltage (V)")
            axs[2].set_ylabel("Output voltage + 4 × bit (V)")
        elif name == "vcd":
            fig, axs = plt.subplots(2, 1, figsize=(10, 6), layout="constrained")
            for n in ("launch", "delayed", "vctrl"):
                axs[0].plot(t, d[f"v({n})"], label=n)
            for n in ("vdd", "vctrl"):
                axs[1].plot(t, -d[f"i({n})"] * 1e6, label=n)
            axs[0].set_ylabel("Voltage (V)")
            axs[1].set_ylabel("Source draw (µA; signed)")
            for ax in axs:
                ax.set_xlabel("Time (ns)")
                ax.legend()
        else:
            fig, axs = plt.subplots(2, 1, figsize=(11, 6), layout="constrained")
            for n in ("clk", "arm_n", "enable"):
                axs[0].plot(t, d[f"v({n})"], label=n)
            code = sum(
                (d[f"v(count_{i})"] > r["vdd"] / 2).astype(int) << i for i in range(4)
            )
            axs[1].plot(t, code, drawstyle="steps-post")
            axs[0].legend()
            axs[1].set(ylabel="Raw 4-bit count", xlabel="Time (ns)")
            axs[0].set(ylabel="Voltage (V)", xlabel="Time (ns)")
        title = (
            f"{name}: transistor-level prelayout · TT · 3.3 V · 25 °C"
            f' · max step {r["max_step_ns"] * 1000:g} ps'
        )
        if name == "system_sequence":
            title += (
                "\nProtocol sequence; fine codes are not precision characterization"
            )
        fig.suptitle(title)
        save(fig, name + "_transient", r)
    # Stage edge times and differential propagation, not inferred resolution.
    for kind, n in [("fine", FINE_STAGES), ("medium", 32)]:
        r = defaults.get(kind)
        if not r:
            continue
        v = r["measurements"]
        fig, axs = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
        if kind == "fine":
            slow = np.array([v[f"slow{i}"] for i in range(n)]) * 1e12
            fast = np.array([v[f"fast{i}"] for i in range(n)]) * 1e12
            axs[0].plot(range(1, n + 1), slow, "o-", label="Slow edge")
            axs[0].plot(range(1, n + 1), fast, "s-", label="Fast edge")
            axs[0].legend()
            ds = np.diff(np.r_[5010, slow])
            df = np.diff(np.r_[5410, fast])
            axs[1].plot(range(1, n + 1), ds - df, "o")
            axs[1].set_ylabel("Slow − fast cell delay (ps)")
        else:
            arrival = np.array([v[f"tap{i}"] for i in range(n)]) * 1e12
            axs[0].plot(range(1, n + 1), arrival, "o-")
            axs[1].plot(range(1, 17), np.diff(np.r_[5010, arrival[1::2]]), "o")
            axs[1].set_ylabel("Loaded two-cell spacing (ps)")
        axs[0].set_ylabel("Measured 50% arrival time (ps)")
        for ax in axs:
            ax.set_xlabel("Stage index (one-based)")
            ax.grid(alpha=0.2)
        fig.suptitle(
            f"{kind}: transistor-level prelayout · TT / 3.3 V / 25 °C · original terminal loading"
        )
        save(fig, kind + "_propagation", r)
    all_bins = {}
    for kind in ("fine", "medium"):
        rs = [
            r
            for r in results
            if r["metadata"].get("kind") == kind
            and "pvt_" not in r["name"]
            and r["name"] != kind
        ]
        if not rs:
            continue
        fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
        rows = []
        bins = {}
        for corner, color in COLORS.items():
            points = sorted(
                [r for r in rs if r["corner"] == corner],
                key=lambda r: r["metadata"]["interval_ns"],
            )
            if not points:
                continue
            x = [r["metadata"]["interval_ns"] for r in points]
            y = [r["code"] for r in points]
            ax.scatter(
                [xx for xx, r in zip(x, points) if not r["invalid"]],
                [yy for yy, r in zip(y, points) if not r["invalid"]],
                color=color,
                s=20,
                label=f'{corner}: {points[0]["vdd"]} V / {points[0]["temperature_c"]} °C',
            )
            ax.scatter(
                [xx for xx, r in zip(x, points) if r["invalid"]],
                [yy for yy, r in zip(y, points) if r["invalid"]],
                color=color,
                s=30,
                marker="x",
            )
            for r in points:
                rows.append(
                    {
                        "corner": corner,
                        "interval_ns": r["metadata"]["interval_ns"],
                        "code": r["code"],
                        "invalid": r["invalid"],
                    }
                )
            # Report brackets only if each transition was observed without bubbles.
            thresholds = []
            for code in range(1, 10 if kind == "fine" else 17):
                below = [
                    r["metadata"]["interval_ns"]
                    for r in points
                    if (r["code"] if kind == "fine" or not r["overflow"] else 16) < code
                    and not r["bubble"]
                ]
                above = [
                    r["metadata"]["interval_ns"]
                    for r in points
                    if (r["code"] if kind == "fine" or not r["overflow"] else 16)
                    >= code
                    and not r["bubble"]
                ]
                if below and above:
                    thresholds.append(
                        {
                            "transition_to": code,
                            "lower_ns": max(below),
                            "upper_ns": min(above),
                        }
                    )
            bins[corner] = thresholds
        ax.set(
            xlabel="Applied input interval (ns)",
            ylabel="Raw output code",
            title=f"{kind}: measured samples; x marks invalid / saturated output",
        )
        ax.legend(fontsize=8)
        ax.grid(alpha=0.2)
        fig.suptitle("Transistor-level prelayout · no fitted or interpolated samples")
        save(fig, kind + "_transfer", rows)
        table(kind + "_transfer", rows)
        all_bins[kind] = bins
        (DATA / (kind + "_bin_brackets.json")).write_text(
            json.dumps(bins, indent=2) + "\n"
        )
        fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
        complete = False
        for corner, edges in bins.items():
            widths = []
            for a, b in zip(edges, edges[1:]):
                if b["transition_to"] != a["transition_to"] + 1:
                    continue
                low = max(0, b["lower_ns"] - a["upper_ns"])
                high = b["upper_ns"] - a["lower_ns"]
                widths.append((a["transition_to"], (low + high) / 2, (high - low) / 2))
            if widths:
                x, y, e = zip(*widths)
                ax.errorbar(
                    x,
                    np.array(y) * 1000,
                    yerr=np.array(e) * 1000,
                    fmt="o",
                    capsize=3,
                    label=f"{corner}: "
                    + next(
                        f'{r["vdd"]} V / {r["temperature_c"]} °C'
                        for r in rs
                        if r["corner"] == corner
                    ),
                )
                complete = True
        if complete:
            ax.set(
                xlabel="Interior raw code bin",
                ylabel="Bin-width bracket (ps)",
                title="Midpoint markers summarize bounds, not additional simulation samples",
            )
            ax.legend()
            fig.suptitle("Transistor-level prelayout · measured transition bounds")
            save(fig, kind + "_bin_widths", bins)
        else:
            plt.close(fig)
        # DNL/INL only when all interior edges exist and the bracket is fine enough.
        for corner, edges in bins.items():
            if len(edges) != (9 if kind == "fine" else 16):
                continue
            lo = np.array([e["lower_ns"] for e in edges])
            hi = np.array([e["upper_ns"] for e in edges])
            mid = (lo + hi) / 2
            lsb = (mid[-1] - mid[0]) / (len(mid) - 1)
            if lsb <= 0 or np.max(hi - lo) > lsb / 4:
                continue
            widths = np.diff(mid)
            dnls = widths / lsb - 1
            inls = (mid - (mid[0] + np.arange(len(mid)) * lsb)) / lsb
            fig, axs = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
            axs[0].errorbar(
                range(1, len(mid)),
                dnls,
                yerr=((hi[1:] - lo[1:]) + (hi[:-1] - lo[:-1])) / (2 * lsb),
                fmt="o",
            )
            axs[0].set(xlabel="Interior bin", ylabel="DNL (interior mean LSB)")
            axs[1].errorbar(
                range(1, len(mid) + 1), inls, yerr=(hi - lo) / (2 * lsb), fmt="o"
            )
            axs[1].set(xlabel="Boundary", ylabel="INL (interior mean LSB)")
            fig.suptitle(
                f"{kind} {corner}: "
                + next(
                    f'{r["vdd"]} V / {r["temperature_c"]} °C'
                    for r in rs
                    if r["corner"] == corner
                )
                + "\nTransistor prelayout · bracket estimates · clipped end bins excluded"
            )
            save(
                fig,
                f"{kind}_{corner}_dnl_inl",
                {
                    "edges": edges,
                    "reference_lsb_ns": lsb,
                    "dnl": dnls.tolist(),
                    "inl": inls.tolist(),
                    "uncertainty_note": "Error bars reflect sample brackets with fitted reference held fixed; not process/mismatch uncertainty.",
                },
            )
    rs = [
        r
        for r in results
        if r["metadata"].get("kind") in ("vcd", "demo")
        and r["name"] not in ("vcd", "demo")
        and "pvt_" not in r["name"]
    ]
    if rs:
        fig, axs = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")
        rows = []
        for c, color in COLORS.items():
            for kind, marker in [("vcd", "o"), ("demo", "s")]:
                group = sorted(
                    [
                        r
                        for r in rs
                        if r["corner"] == c and r["metadata"]["kind"] == kind
                    ],
                    key=lambda r: r["metadata"]["vctrl"],
                )
                if not group:
                    continue
                x = [r["metadata"]["vctrl"] for r in group]
                label = (
                    f'{c} {kind} / {group[0]["vdd"]} V / {group[0]["temperature_c"]} °C'
                )
                for ax, key, scale in [
                    (axs[0, 0], "delay", 1e12),
                    (axs[0, 1], "rise", 1e12),
                ]:
                    ax.scatter(
                        x,
                        [r["measurements"][key] * scale for r in group],
                        marker=marker,
                        color=color,
                        label=label,
                    )
                axs[1, 0].scatter(
                    x,
                    [
                        r["core_energy_j"] * 1e12 + r["control_energy_j"] * 1e12
                        for r in group
                    ],
                    marker=marker,
                    color=color,
                    label=label,
                )
                axs[1, 1].scatter(
                    x,
                    [r["control_peak_draw_a"] * 1e6 for r in group],
                    marker=marker,
                    color=color,
                    label=label,
                )
                for r in group:
                    rows.append(
                        dict(
                            corner=c,
                            kind=kind,
                            vctrl=r["metadata"]["vctrl"],
                            delay_ps=r["measurements"]["delay"] * 1e12,
                            rise_ps=r["measurements"]["rise"] * 1e12,
                            fall_ps=r["measurements"]["fall"] * 1e12,
                            high_v=r["measurements"]["high"],
                            low_v=r["measurements"]["low"],
                            core_energy_j=r["core_energy_j"],
                            control_energy_j=r["control_energy_j"],
                            core_high_a=r["core_high_a"],
                        )
                    )
        for ax, label in zip(
            axs.flat,
            [
                "Delay (ps)",
                "10–90% rise time (ps)",
                "Total signed source energy, 4–90 ns (pJ)",
                "Peak control supply draw (µA)",
            ],
        ):
            ax.set(xlabel="VCTRL supply (V)", ylabel=label)
            ax.legend(fontsize=7)
            ax.grid(alpha=0.2)
        fig.suptitle(
            "Transistor-level prelayout · 5 fF standalone / loaded Vernier · ideal supplies"
        )
        save(fig, "vctrl_characterization", rows)
        table("vctrl_characterization", rows)
    # External calibration replay is explicitly separate from transistor transactions.
    rows = []
    for r in results:
        if (
            r["metadata"].get("kind") != "medium"
            or r["invalid"]
            or "pvt_" in r["name"]
            or "tap27" not in r["measurements"]
        ):
            continue
        v = r["measurements"]
        lsb = (v["tap27"] - v["tap3"]) / 12 * 1e9
        phase = r["metadata"]["interval_ns"]
        if not 0 <= phase < 20:
            continue
        for coarse in (1, 3, 8, 15):
            estimate = coarse * 20 - (r["code"] + 0.5) * lsb
            rows.append(
                {
                    "corner": r["corner"],
                    "coarse": coarse,
                    "medium": r["code"],
                    "true_ns": coarse * 20 - phase,
                    "estimate_ns": estimate,
                    "error_ns": estimate - (coarse * 20 - phase),
                    "lsb_ns": lsb,
                }
            )
    if rows:
        fig, axs = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
        for c, color in COLORS.items():
            group = [r for r in rows if r["corner"] == c]
            axs[0].scatter(
                [r["true_ns"] for r in group],
                [r["estimate_ns"] for r in group],
                s=15,
                color=color,
                label=c,
            )
            axs[1].scatter(
                [r["true_ns"] for r in group],
                [r["error_ns"] * 1000 for r in group],
                s=15,
                color=color,
                label=c,
            )
        axs[0].set(xlabel="Constructed interval (ns)", ylabel="Host estimate (ns)")
        axs[1].set(
            xlabel="Constructed interval (ns)", ylabel="Reconstruction error (ps)"
        )
        for ax in axs:
            ax.legend()
            ax.grid(alpha=0.2)
        fig.suptitle(
            "HOST REPLAY of component samples · midpoint linear calibration · excludes endpoint launch/capture offsets"
        )
        save(fig, "host_reconstruction", rows)
        table("host_reconstruction", rows)
    pvt = [r for r in results if "pvt_" in r["name"]]
    if pvt:
        fig, axs = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
        for ax, kind in zip(axs, ("medium", "fine", "demo")):
            group = [r for r in pvt if r["metadata"]["kind"] == kind]
            labels = [
                f'{r["corner"]}\n{r["vdd"]} V\n{r["temperature_c"]} °C' for r in group
            ]
            if kind == "medium":
                y = [
                    (r["measurements"]["tap27"] - r["measurements"]["tap3"]) / 12 * 1e12
                    for r in group
                ]
                ylabel = "Loaded spacing (ps)"
            elif kind == "fine":
                y = [
                    (
                        (r["measurements"]["slow7"] - r["measurements"]["slow1"])
                        - (r["measurements"]["fast7"] - r["measurements"]["fast1"])
                    )
                    / 6
                    * 1e12
                    for r in group
                ]
                ylabel = "Differential stage delay (ps)"
            else:
                y = [r["measurements"]["delay"] * 1e12 for r in group]
                ylabel = "VCTRL=2.8 V delay (ps)"
            ax.scatter(range(len(y)), y)
            ax.set(xticks=range(len(y)), xticklabels=labels, ylabel=ylabel, title=kind)
            ax.tick_params(axis="x", labelsize=7)
        fig.suptitle(
            "Independent process / supply / temperature points · transistor-level prelayout"
        )
        save(fig, "independent_pvt", pvt)
    system_fine_rows = []
    for r in results:
        if r["metadata"].get("kind") != "system":
            continue
        if r["max_step_ns"] > 0.025:
            # Mixed-mode protocol traces retain their actual codes, but the
            # 100 ps grid is too coarse for fine transfer characterization.
            continue
        sequence = r["metadata"].get("sequence", [r["metadata"]] * len(r["shots"]))
        for i, (condition, output) in enumerate(zip(sequence, r["shots"])):
            if condition["mode"] and "snapshot_code" in output:
                system_fine_rows.append(
                    dict(
                        case=f'{r["name"]}:{i}',
                        vctrl=condition["vctrl"],
                        captured_code=output["snapshot_code"],
                        raw_byte=output["raw"],
                        flags=output["flags"],
                    )
                )
    if system_fine_rows:
        fig, axs = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
        for error, marker, label in [(False, "o", "Accepted"), (True, "x", "ERROR")]:
            group = [r for r in system_fine_rows if bool(r["flags"] & 4) == error]
            axs[0].scatter(
                [r["vctrl"] for r in group],
                [r["captured_code"] for r in group],
                marker=marker,
                label=label,
            )
        valid = [r for r in system_fine_rows if r["flags"] == 1]
        axs[1].scatter([r["vctrl"] for r in valid], [r["raw_byte"] for r in valid])
        axs[0].set_ylabel("Code from thirteen captured comparisons")
        axs[1].set_ylabel("Accepted raw 0000FFFF byte")
        axs[0].legend()
        for ax in axs:
            ax.set_xlabel("VCTRL supply (V)")
            ax.grid(alpha=0.2)
        fig.suptitle(
            "Full-system transistor prelayout · TT / 3.3 V / 25 °C · 25 ps max step\n"
            "ERROR retains the previous byte; all bytes/statuses are preserved in the data table"
        )
        save(fig, "system_fine_vctrl", system_fine_rows)
        table("system_fine_vctrl", system_fine_rows)
    calibration_figures(results, all_bins, save, table)
    status = {}
    for name in ("rtl", "mapped", "placed"):
        p = ROOT / f"test/results_{name}.xml"
        if not p.exists():
            status[name] = "NOT RUN"
            continue
        tree = ET.parse(p)
        status[name] = (
            "PASS"
            if tree.findall(".//testcase")
            and not (tree.findall(".//failure") or tree.findall(".//error"))
            else "FAIL"
        )
    figures = sorted(SAVED)
    record = {
        "classification": "current prelayout workflow",
        "digital": status,
        "transistor_results": len(results),
        "transistor_names": [r["name"] for r in results],
        "stale_results_excluded": stale,
        "source_manifest": m["sources"],
        "electrical_environment": electrical_environment,
        "figures": figures,
        "physical": "NOT VALIDATED: no current routed/extracted/DRC/LVS evidence",
    }
    (OUT / "summary.json").write_text(json.dumps(record, indent=2) + "\n")
    lines = [
        "# Current generated evidence",
        "",
        f'{len(results)} current transistor simulations. RTL: {status["rtl"]}; mapped functional: {status["mapped"]}.',
        "",
        "Plots labeled HOST REPLAY or HOST CALCULATION are calculations on saved electrical samples. Other electrical plots are prelayout GF180 transistor results. Digital protocol tests use an explicit voltage-delay surrogate. Current placement/CTS is preliminary; there is no routed/extracted/DRC/LVS signoff.",
        "",
        "Numerical measurements and plotted waveform arrays are in `data/`; complete decks/logs/raw files remain in `build/simulations/`. Bin markers summarize measured bounds; quick grids may be insufficient for DNL/INL.",
        "",
    ]
    for f in figures:
        lines += [f"![{f}](figures/{f})", ""]
    (OUT / "README.md").write_text("\n".join(lines))
    print(
        f"Wrote {len(figures)} reproducible figures and numerical data to reports/current; {len(results)} current transistor records."
    )


if __name__ == "__main__":
    main()
