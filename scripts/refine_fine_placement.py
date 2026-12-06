#!/usr/bin/env python3
"""Restore and verify the planned fine-line placement after CTS/drive repair.

The folded coordinates are chosen once by plan_measurement_cells.py, before
GPL. Reuse that plan instead of maintaining a second set of coordinates here.
Only Vernier cells may move. Existing well taps and the medium line stay put;
detailed placement must run afterward to legalize movable digital cells.
"""

import argparse
import copy
import hashlib
import json
from pathlib import Path

import odb
from plan_measurement_cells import (
    check_fixed_overlaps,
    legal_row,
    save_state,
    FINE_STAGES,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    state = json.loads(args.state.read_text())
    plan = json.loads(args.plan.read_text())
    original_plan = copy.deepcopy(plan)
    db = odb.dbDatabase.create()
    odb.read_db(db, state["odb"])
    block = db.getChip().getBlock()
    units = block.getDbUnitsPerMicron()
    instances = {instance.getName(): instance for instance in block.getInsts()}

    # Record every other cell, including well taps, to catch accidental changes.
    unchanged = {
        name: (
            instance.getMaster().getName(),
            tuple(instance.getLocation()),
            instance.getOrient(),
        )
        for name, instance in instances.items()
        if not name.startswith("demo_vernier/")
    }
    fine_cells = [
        entry
        for entry in plan["cells"]
        if entry["instance"].startswith("demo_vernier/")
    ]
    assert (
        len(fine_cells) == FINE_STAGES * 3
    ), "Expected thirteen stages with three cells each"
    for entry in fine_cells:
        instance = instances[entry["instance"]]
        assert instance.getMaster().getName() == entry["master"], entry["instance"]
        x, y = (round(entry[axis] * units) for axis in ("x_um", "y_um"))
        row = legal_row(block, instance, x, y)
        assert row.getOrient() == entry["orientation"], entry["instance"]
        instance.setPlacementStatus("PLACED")
        instance.setOrient(entry["orientation"])
        instance.setLocation(x, y)
        instance.setPlacementStatus("FIRM")

    check_fixed_overlaps(block)
    assert plan == original_plan, "Refinement must reuse the approved placement plan"
    for name, before in unchanged.items():
        instance = instances[name]
        after = (
            instance.getMaster().getName(),
            tuple(instance.getLocation()),
            instance.getOrient(),
        )
        assert before == after, ("Unexpected change outside Vernier", name)

    plan.update(
        refinement="Restore the folded fine-line coordinates from the initial plan",
        relocated_taps=[],
        source_state=str(args.state.resolve()),
        source_odb_sha256=hashlib.sha256(Path(state["odb"]).read_bytes()).hexdigest(),
    )
    (out / "placement.json").write_text(json.dumps(plan, indent=2) + "\n")
    save_state(db, block, state, out)
    print(
        f"PASS: {len(fine_cells)} fine cells restored to legal planned sites; other cells and well taps unchanged"
    )


if __name__ == "__main__":
    main()
