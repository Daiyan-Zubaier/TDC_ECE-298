#!/usr/bin/env python3
"""Place protected measurement cells before GPL; run in OpenROAD Python.

Coordinates below are in micrometres. The fine line starts above the VCTRL
macro and runs right-to-left. Rows are exact; X targets snap to free sites.
The resulting placement.json is also the input to refine_fine_placement.py.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import odb

# Medium line and coarse capture placement: retain the existing arrangement.
MEDIUM_FIRST_X = 24.64
MEDIUM_PITCH = 19.60
MEDIUM_ROWS = {"medium_a": 137.20, "medium_b": 141.12, "medium_sample": 145.04}
COARSE_FIRST_X = 141.68
COARSE_Y = 168.56

# Macro lower-left corner is in layout/tdc_vcd/placement.cfg.
# Keep this check aligned with that file: these targets assume (260, 40), N.
MACRO_ORIGIN = (260.0, 40.0)
MACRO_ORIENTATION = "R0"  # OpenDB spelling of DEF orientation N

# Compact thirteen-stage Vernier, with stage 0 near the macro's right-hand output.
# Alternate 17/18 site steps (0.56 um sites); preserve the folded row pattern.
# Stages 9-12 extend the fast chain further left along the same rows; the
# pitch/offset formula stays on the 0.56 um site grid, so no new constants.
FINE_STAGES = 13
FINE_FIRST_X = 300.16
FINE_PAIR_PITCH = 19.60
FINE_ODD_OFFSET = 9.52
FINE_FAST_Y = 117.60
FINE_COMPARE_ROWS = (121.52, 113.68)  # even, odd stages
FINE_SLOW_ROWS = (125.44, 98.00)
FINE_MAX_X_SHIFT = 10.08  # Fail rather than silently scatter timing cells.

BOUNDARY_TARGETS = (
    ("stop_endpoint/launch_ff", 24.64, 129.36),
    ("stop_endpoint/capture_ff", 164.64, 152.88),
    ("boundary_start", 145.60, 164.64),
    ("boundary_stop", 169.12, 160.72),
    ("boundary_demo_launch", 241.92, 58.80),
    ("boundary_demo", 310.24, 94.08),
)


def box(instance):
    bounds = instance.getBBox()
    return bounds.xMin(), bounds.yMin(), bounds.xMax(), bounds.yMax()


def overlaps(first, second):
    return (
        first[0] < second[2]
        and first[2] > second[0]
        and first[1] < second[3]
        and first[3] > second[1]
    )


def check_fixed_overlaps(block):
    fixed = [instance for instance in block.getInsts() if instance.isFixed()]
    for index, first in enumerate(fixed):
        for second in fixed[index + 1 :]:
            assert not overlaps(box(first), box(second)), (
                "Fixed-cell overlap",
                first.getName(),
                second.getName(),
            )


def legal_row(block, instance, x, y):
    """Return the row for an exact DBU location, rejecting off-grid placement."""
    width = instance.getMaster().getWidth()
    height = instance.getMaster().getHeight()
    for row in block.getRows():
        origin_x, origin_y = row.getOrigin()
        site = row.getSite()
        pitch = site.getWidth()
        if (
            origin_y == y
            and height == site.getHeight()
            and origin_x <= x
            and x + width <= origin_x + pitch * row.getSiteCount()
            and (x - origin_x) % pitch == 0
        ):
            return row
    raise AssertionError(("Not a legal site", instance.getName(), x, y))


def fine_targets():
    """Yield stage/role targets in physical chain order, starting at stage 0."""
    for stage in range(FINE_STAGES):
        x = (
            FINE_FIRST_X
            - FINE_PAIR_PITCH * (stage // 2)
            - FINE_ODD_OFFSET * (stage % 2)
        )
        rows = (
            ("fast_cell", FINE_FAST_Y),
            ("compare", FINE_COMPARE_ROWS[stage % 2]),
            ("slow_cell", FINE_SLOW_ROWS[stage % 2]),
        )
        for role, y in rows:
            yield f"demo_vernier/stages\\[{stage}\\].{role}", x, y


def save_state(db, block, state, out):
    odb_path = out / "tt_um_tdc.odb"
    def_path = out / "tt_um_tdc.def"
    odb.write_db(db, str(odb_path))
    odb.write_def(block, str(def_path))
    state.update(odb=str(odb_path), **{"def": str(def_path)})
    (out / "state.json").write_text(json.dumps(state, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    state = json.loads(args.state.read_text())
    db = odb.dbDatabase.create()
    odb.read_db(db, state["odb"])
    block = db.getChip().getBlock()
    units = block.getDbUnitsPerMicron()
    instances = {instance.getName(): instance for instance in block.getInsts()}
    macro = instances["stimulus"]
    assert tuple(macro.getLocation()) == tuple(
        round(v * units) for v in MACRO_ORIGIN
    ), ("Macro position differs from the fine-line plan", macro.getLocation())
    assert macro.getOrient() == MACRO_ORIENTATION, macro.getOrient()
    obstacles = [box(instance) for instance in instances.values() if instance.isFixed()]
    plan = []

    def place(name, target_x, target_y, max_x_shift=None):
        """Choose the nearest free site on the requested row; never move taps."""
        instance = instances[name]
        width = instance.getMaster().getWidth()
        height = instance.getMaster().getHeight()
        y = round(target_y * units)
        row_obstacles = [
            bounds for bounds in obstacles if y < bounds[3] and y + height > bounds[1]
        ]
        candidates = []
        for row in block.getRows():
            origin_x, origin_y = row.getOrigin()
            site = row.getSite()
            if origin_y != y or site.getHeight() != height:
                continue
            pitch = site.getWidth()
            for index in range(row.getSiteCount()):
                x = origin_x + index * pitch
                if x + width > origin_x + pitch * row.getSiteCount():
                    break
                distance = abs(x / units - target_x)
                if max_x_shift is not None and distance > max_x_shift + 1e-6:
                    continue
                if not any(
                    overlaps((x, y, x + width, y + height), bound)
                    for bound in row_obstacles
                ):
                    candidates.append((distance, x, row.getOrient()))
        assert candidates, (
            "No free site near target",
            name,
            target_x,
            target_y,
            max_x_shift,
        )
        _, x, orientation = min(candidates)
        instance.setOrient(orientation)
        instance.setLocation(x, y)
        instance.setPlacementStatus("FIRM")
        obstacles.append(box(instance))
        plan.append(
            dict(
                instance=name,
                master=instance.getMaster().getName(),
                x_um=x / units,
                y_um=y / units,
                orientation=orientation,
                target_x_um=target_x,
                target_y_um=target_y,
            )
        )

    for stage in range(16):
        for role, y in MEDIUM_ROWS.items():
            place(
                f"stop_endpoint/medium/banks\\[{stage}\\].{role}",
                MEDIUM_FIRST_X + MEDIUM_PITCH * stage,
                y,
            )
    for name, x, y in fine_targets():
        # Keep the fast-chain spacing exact. Only the other rows may shift
        # around existing taps; their final locations are recorded in the plan.
        max_shift = 0.001 if name.endswith(".fast_cell") else FINE_MAX_X_SHIFT
        place(name, x, y, max_shift)
    for name, x, y in BOUNDARY_TARGETS:
        place(
            name, x, y, FINE_MAX_X_SHIFT if name.startswith("boundary_demo") else None
        )
    for bit in range(4):
        place(
            f"stop_endpoint/coarse_latches\\[{bit}\\].sample",
            COARSE_FIRST_X + MEDIUM_PITCH * bit,
            COARSE_Y,
        )

    expected_count = 16 * len(MEDIUM_ROWS) + FINE_STAGES * 3 + len(BOUNDARY_TARGETS) + 4
    assert len(plan) == expected_count, (len(plan), expected_count)
    expected = {
        name
        for name in instances
        if name.startswith(("stop_endpoint/", "demo_vernier/", "boundary_"))
    }
    assert expected == {entry["instance"] for entry in plan}
    check_fixed_overlaps(block)
    with (out / "fixed_cells.csv").open("w") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["instance", "x_um", "y_um", "orientation"],
            extrasaction="ignore",
        )
        writer.writeheader()
        writer.writerows(plan)
    report = dict(
        cells=plan,
        protected_cells=len(plan),
        overlap_check="PASS",
        macro_origin_um=MACRO_ORIGIN,
        fine_direction="right-to-left",
        well_taps="unchanged",
        source_state=str(args.state.resolve()),
        source_odb_sha256=hashlib.sha256(Path(state["odb"]).read_bytes()).hexdigest(),
    )
    (out / "placement.json").write_text(json.dumps(report, indent=2) + "\n")
    save_state(db, block, state, out)
    print(f"PASS: {len(plan)} protected cells placed without fixed-cell overlap: {out}")


if __name__ == "__main__":
    main()
