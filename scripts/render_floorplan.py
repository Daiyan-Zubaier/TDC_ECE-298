#!/usr/bin/env python3
"""Plot the packaged routed DEF using physical cell sizes from the PDK LEF."""

import argparse
import os
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--pdk-root",
    type=Path,
    default=Path(
        os.environ.get("PDK_ROOT", str(Path.home() / ".local/share/tdc-tools/pdk"))
    ),
)
args = parser.parse_args()
final = ROOT / "layout/routed/final"
lef = (
    args.pdk_root
    / "gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/lef/gf180mcu_fd_sc_mcu7t5v0.lef"
)
sizes = {}
for path in (lef, ROOT / "layout/tdc_vcd/final/tdc_vcd.lef"):
    for name, body in re.findall(
        r"MACRO\s+(\S+)(.*?)(?=\nEND\s+\1\s)", path.read_text(), re.S
    ):
        size = re.search(r"SIZE\s+([\d.]+)\s+BY\s+([\d.]+)", body)
        if size:
            sizes[name] = tuple(map(float, size.groups()))
source = (final / "tt_um_tdc.def").read_text()
units = int(re.search(r"UNITS DISTANCE MICRONS (\d+)", source)[1])
die = re.search(r"DIEAREA\s+\(\s*(\d+)\s+(\d+)\s*\)\s+\(\s*(\d+)\s+(\d+)\s*\)", source)
x0, y0, x1, y1 = [int(v) / units for v in die.groups()]
components = source.split("COMPONENTS ", 1)[1].split("END COMPONENTS", 1)[0]
cells = re.findall(
    r"- (\S+) (\S+).*?\+ (?:PLACED|FIXED) \( (\d+) (\d+) \) (\S+)\s*;", components, re.S
)
assert len(cells) == int(components.split(";", 1)[0])
colors = {
    "Digital logic": "#b5bfc9",
    "Medium delay / capture": "#008a87",
    "Fast chain": "#2673c5",
    "Slow chain": "#cb5348",
    "Fine comparators": "#d99a16",
    "Coarse / boundary": "#387048",
    "VCTRL macro": "#8052ad",
}
fig, ax = plt.subplots(figsize=(10, 10))
fig.patch.set_facecolor("#ffffff")
ax.set_facecolor("#f6f8fa")
for name, master, x, y, orient in cells:
    if master.split("__")[-1].startswith(("fill", "endcap")):
        continue
    category = "Digital logic"
    if "/medium/" in name:
        category = "Medium delay / capture"
    elif name.startswith("demo_vernier/"):
        category = (
            "Fast chain"
            if name.endswith("fast_cell")
            else "Slow chain" if name.endswith("slow_cell") else "Fine comparators"
        )
    elif name.startswith(("boundary_", "stop_endpoint/")):
        category = "Coarse / boundary"
    elif master == "tdc_vcd":
        category = "VCTRL macro"
    width, height = sizes[master]
    if orient in ("E", "W", "FE", "FW"):
        width, height = height, width
    ax.add_patch(
        Rectangle(
            (int(x) / units, int(y) / units),
            width,
            height,
            facecolor=colors[category],
            edgecolor="white",
            linewidth=0.2,
        )
    )
ax.add_patch(
    Rectangle(
        (x0, y0), x1 - x0, y1 - y0, fill=False, edgecolor="#243341", linewidth=1.5
    )
)
for label, point, text in [
    ("VCTRL island\n40 × 40 µm · UA0", (50, 260), (52, 301)),
    ("9-stage Vernier\nfast / slow / compare", (135, 253), (229, 285)),
    ("16 medium taps\n32 delays + 16 captures", (260, 143), (274, 110)),
    ("Coarse captures\nSTART / STOP boundary", (175, 168), (212, 204)),
]:
    ax.annotate(
        label,
        xy=point,
        xytext=text,
        ha="center",
        va="center",
        fontsize=10,
        color="#243341",
        bbox=dict(boxstyle="round,pad=.4", fc="white", ec="#d4dce3"),
        arrowprops=dict(arrowstyle="-", color="#536473", linewidth=1),
    )
ax.set(
    xlim=(x0 - 4, x1 + 4),
    ylim=(y0 - 4, y1 + 4),
    xlabel="X (µm)",
    ylabel="Y (µm)",
    aspect="equal",
)
ax.set_title(
    f"TDC layout floorplan\n{x1-x0:.2f} × {y1-y0:.2f} µm · GF180 · 1×2 analog tiles",
    fontsize=16,
    pad=16,
)
ax.legend(
    handles=[Patch(facecolor=c, label=n) for n, c in colors.items()],
    loc="upper center",
    bbox_to_anchor=(0.5, -0.09),
    ncol=3,
    frameon=False,
    fontsize=9,
)
fig.text(
    0.5,
    0.025,
    "Final routed DEF coordinates and LEF footprints; routing, fillers and taps omitted.",
    ha="center",
    fontsize=9,
    color="#536473",
)
fig.subplots_adjust(bottom=0.18, top=0.90)
out = ROOT / "layout/routed"
for suffix in ("png", "svg"):
    fig.savefig(out / f"floorplan.{suffix}", dpi=180)
print(f"Rendered {len(cells)} placed components: {out / 'floorplan.png'}")
