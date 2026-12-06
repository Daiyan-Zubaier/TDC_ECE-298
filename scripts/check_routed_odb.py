#!/usr/bin/env python3
"""Audit final fixed placement and actual physical supply connectivity."""

import argparse
import hashlib
import json
from pathlib import Path
import odb

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--state", type=Path, required=True)
ap.add_argument("--plan", type=Path, default=Path("layout/placement/placement.json"))
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
state = json.loads(a.state.read_text())
db = odb.dbDatabase.create()
odb.read_db(db, state["odb"])
block = db.getChip().getBlock()
dbu = block.getDbUnitsPerMicron()
plan = json.loads(a.plan.read_text())
released_status = []
for cell in plan["cells"]:
    inst = block.findInst(cell["instance"])
    assert inst and inst.getMaster().getName() == cell["master"], cell
    # Antenna repair releases the STOP launch cell's FIRM flag while adding
    # its diode. Actual coordinates/orientation must nevertheless be identical.
    if inst.getPlacementStatus() not in ("FIRM", "LOCKED"):
        assert (
            cell["instance"] == "stop_endpoint/launch_ff"
            and inst.getPlacementStatus() == "PLACED"
        ), cell
        released_status.append(cell["instance"])
    assert inst.getOrient() == cell["orientation"], cell
    x, y = inst.getLocation()
    assert (
        abs(x / dbu - cell["x_um"]) < 1e-6 and abs(y / dbu - cell["y_um"]) < 1e-6
    ), cell
power_pins = 0
for inst in block.getInsts():
    for term in inst.getITerms():
        sig = str(term.getSigType())
        if sig in ("POWER", "GROUND"):
            net = term.getNet()
            expected = "VPWR" if sig == "POWER" else "VGND"
            assert net and net.getName() == expected, (
                inst.getName(),
                term.getMTerm().getName(),
            )
            power_pins += 1
for name, sig in (("VPWR", "POWER"), ("VGND", "GROUND")):
    net = block.findNet(name)
    assert net and str(net.getSigType()) == sig and len(net.getBTerms()) > 0
    assert len(net.getSWires()) > 0, name
unrouted = []
for net in block.getNets():
    if str(net.getSigType()) in ("POWER", "GROUND"):
        continue
    if len(net.getITerms()) + len(net.getBTerms()) > 1 and net.getWire() is None:
        unrouted.append(net.getName())
assert not unrouted, unrouted
record = dict(
    status="PASS",
    fixed_cells=len(plan["cells"]),
    fixed_coordinates_and_types="unchanged",
    placement_status_released_by_antenna_repair=released_status,
    supply_pins_checked=power_pins,
    unrouted_multi_terminal_signal_nets=unrouted,
    odb_sha256=hashlib.sha256(Path(state["odb"]).read_bytes()).hexdigest(),
)
a.out.parent.mkdir(parents=True, exist_ok=True)
a.out.write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps(record, indent=2))
