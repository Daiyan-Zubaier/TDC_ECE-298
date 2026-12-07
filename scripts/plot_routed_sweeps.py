"""Render the routed measurements used in docs/design.md from the saved results."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results/vernier13"
OUT = ROOT / "docs/figures/routed"
TEAL = "#116e70"
BLUE = "#3158a5"
RED = "#a03c23"


def read(name):
    return json.loads((RESULTS / name).read_text())


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=165, bbox_inches="tight")
    plt.close(fig)


def external(points):
    phase = sorted((r for r in points if r["sweep"] == "phase"), key=lambda r: r["point"]["interval"])
    aperture = sorted((r for r in points if r["sweep"] == "aperture"), key=lambda r: r["point"]["offset_ps"])
    fig, axes = plt.subplots(3, 1, figsize=(8.2, 8.4), layout="constrained")
    x = [r["point"]["interval"] for r in phase]
    axes[0].plot(x, [r["shot"]["medium_code"] for r in phase], "o-", color=TEAL)
    axes[0].set(xlabel="START to STOP (ns)", ylabel="Medium code M", title="STOP phase over one reference period")
    x = [r["point"]["offset_ps"] for r in aperture]
    axes[1].plot(x, [r["shot"]["expected_coarse"] for r in aperture], "s--", color=BLUE, label="Expected edge")
    axes[1].scatter(x, [r["shot"]["coarse"] for r in aperture], facecolors="none", edgecolors=RED, s=65, label="Captured edge")
    axes[1].set(xlabel="STOP offset from the 60 ns boundary (ps)", ylabel="Coarse count C", yticks=[3, 4], title="Capture near the rising edge")
    axes[1].legend(ncol=2)
    for slipped, color, label in [(False, TEAL, "Expected cycle"), (True, RED, "One cycle late")]:
        rows = [r for r in aperture if bool(r["shot"]["coarse_slip"]) == slipped]
        axes[2].scatter([r["point"]["offset_ps"] for r in rows], [r["shot"]["time_residual_ns"] for r in rows], color=color, label=label)
    axes[2].axhline(0, color="0.5", linewidth=0.8)
    axes[2].set(xlabel="STOP offset from the 60 ns boundary (ps)", ylabel="Residual (ns)", title="Applied interval minus fitted reconstruction")
    axes[2].legend(ncol=2)
    save(fig, "phase-and-aperture.png")


def fine():
    points = sorted(read("sweeps/vctrl_results.json"), key=lambda r: r["point"]["vctrl"])
    stage_data = read("design_evidence/pex_stage_timing.json")
    fig, axes = plt.subplots(2, 1, figsize=(8.2, 6.6), layout="constrained")
    for key, color in [("2v8", TEAL), ("3v1", BLUE)]:
        r = stage_data[key]
        axes[0].plot(range(len(r["separation_ps"])), r["separation_ps"], "o-", color=color, label=f'{r["vctrl"]:.1f} V')
    axes[0].axhline(0, color="0.4", linewidth=1)
    axes[0].set(xticks=range(13), xlabel="Comparator index", ylabel="Fast minus slow arrival (ps)", title="First negative separation marks catch-up")
    axes[0].legend()
    for invalid, color, label in [(False, TEAL, "Valid output bin"), (True, RED, "All zeros / overflow")]:
        rows = [r for r in points if bool(r["shot"]["flags"] & 4) == invalid]
        axes[1].scatter([r["point"]["vctrl"] for r in rows], [r["shot"]["fine_code"] for r in rows], color=color, label=label)
    axes[1].set(yticks=range(9,14), xlabel="Simulated VCTRL (V)", ylabel="Decoded tap count", title="Thirteen routed voltage points at typical process, 3.3 V, 25 °C")
    axes[1].legend()
    save(fig, "vernier-crossover.png")


if __name__ == "__main__":
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.18})
    external(read("sweeps/results.json"))
    fine()
