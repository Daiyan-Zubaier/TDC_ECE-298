#!/usr/bin/env python3
"""Fix the current measurement cells before GPL; run inside OpenROAD Python."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

import odb

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--state", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
args = ap.parse_args()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=False)
state = json.loads(args.state.read_text())
db = odb.dbDatabase.create()
odb.read_db(db, state["odb"])
block = db.getChip().getBlock()
units = block.getDbUnitsPerMicron()
insts = {i.getName(): i for i in block.getInsts()}


def box(inst):
    b = inst.getBBox()
    return b.xMin(), b.yMin(), b.xMax(), b.yMax()


def overlaps(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


fixed = [i for i in insts.values() if i.isFixed()]
fixed_boxes = [box(i) for i in fixed]
rows = list(block.getRows())
plan = []


def place(name, target_x, target_y):
    inst = insts[name]
    w, h = inst.getMaster().getWidth(), inst.getMaster().getHeight()
    y = round(target_y * units)
    candidates = []
    row_obstacles = [b for b in fixed_boxes if y < b[3] and y+h > b[1]]
    for row in rows:
        origin = row.getOrigin()
        if origin[1] != y:
            continue
        site = row.getSite()
        pitch = site.getWidth()
        assert site.getHeight() == h
        for n in range(row.getSiteCount()):
            x = origin[0] + n * pitch
            if x + w > origin[0] + row.getSiteCount() * pitch:
                break
            rect = (x, y, x+w, y+h)
            if not any(overlaps(rect, obstacle) for obstacle in row_obstacles):
                candidates.append((abs(x / units - target_x), x, row.getOrient()))
    assert candidates, (name, target_x, target_y)
    _, x, orient = min(candidates)
    inst.setOrient(orient)
    inst.setLocation(x, y)
    inst.setPlacementStatus("FIRM")
    fixed.append(inst)
    fixed_boxes.append(box(inst))
    plan.append(dict(instance=name, master=inst.getMaster().getName(),
                     x_um=x/units, y_um=y/units, orientation=orient,
                     target_x_um=target_x))


# Reuse the branch's repeated columns/three-row idea, adapted to two medium
# delays per tap and the current staggered tap grid (19.60um common pitch).
for stage in range(16):
    x = 24.64 + 19.60 * stage
    for role, y in (("medium_a", 137.20), ("medium_b", 141.12), ("medium_sample", 145.04)):
        place(f"stop_endpoint/medium/banks\\[{stage}\\].{role}", x, y)

# The macro cuts the row at x=80.08, shifting the existing tap pattern.
# These columns fit that segment's 19.60um common free intervals.
for stage in range(9):
    x = 82.32 + 19.60 * stage
    for role, y in (("fast_cell", 250.88), ("compare", 254.80), ("slow_cell", 258.72)):
        place(f"demo_vernier/stages\\[{stage}\\].{role}", x, y)

# Launch stays by tap 0; the shared capture driver and coarse captures sit
# near the centre of the medium line to reduce the longest capture branch.
for name, x, y in [
    ("stop_endpoint/launch_ff", 24.64, 129.36),
    ("stop_endpoint/capture_ff", 164.64, 152.88),
    ("boundary_start", 145.60, 164.64),
    ("boundary_stop", 169.12, 160.72),
    ("boundary_demo_launch", 8.96, 250.88),
    ("boundary_demo", 82.32, 243.04),
]:
    place(name, x, y)
for bit in range(4):
    place(f"stop_endpoint/coarse_latches\\[{bit}\\].sample", 141.68 + 19.60 * bit, 168.56)

assert len(plan) == 85
for i, first in enumerate(fixed):
    for j in range(i+1, len(fixed)):
        assert not overlaps(fixed_boxes[i], fixed_boxes[j]), (first.getName(), fixed[j].getName())
expected = {n for n in insts if n.startswith(("stop_endpoint/", "demo_vernier/", "boundary_"))}
assert expected == {r["instance"] for r in plan}
with (out / "fixed_cells.csv").open("w") as stream:
    writer = csv.DictWriter(stream, fieldnames=["instance", "x_um", "y_um", "orientation"], extrasaction="ignore")
    writer.writeheader()
    writer.writerows(plan)
report = dict(cells=plan, protected_cells=len(plan), overlap_check="PASS",
              source_state=str(args.state.resolve()), source_odb_sha256=hashlib.sha256(Path(state["odb"]).read_bytes()).hexdigest(),
              reuse="Three-row repeated-stage pattern from origin/medium-line-layout; no old GDS imported")
(out / "placement.json").write_text(json.dumps(report, indent=2)+"\n")
odb.write_db(db, str(out / "tt_um_daiyan_elisa_tdc.odb"))
odb.write_def(block, str(out / "tt_um_daiyan_elisa_tdc.def"))
state.update(odb=str(out / "tt_um_daiyan_elisa_tdc.odb"), **{"def":str(out / "tt_um_daiyan_elisa_tdc.def")})
(out / "state.json").write_text(json.dumps(state, indent=2)+"\n")
print(f"PASS: fixed {len(plan)} critical cells with no fixed-cell/tap/macro overlap: {out}")
