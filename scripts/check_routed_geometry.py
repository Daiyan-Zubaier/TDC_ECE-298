#!/usr/bin/env python3
"""Compare both streamouts and prove all library/macro polygons unchanged."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import klayout.db as kdb

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--magic", type=Path, required=True)
ap.add_argument("--klayout", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()


def read(path):
    layout = kdb.Layout()
    layout.read(str(path))
    return layout


def layers(layout):
    return {
        (layout.get_info(i).layer, layout.get_info(i).datatype): i
        for i in layout.layer_indexes()
    }


def differences(first, cell1, second, cell2):
    assert first.dbu == second.dbu
    aa, bb = layers(first), layers(second)
    result = []
    for layer in sorted(aa.keys() | bb.keys()):
        x = (
            kdb.Region(cell1.begin_shapes_rec(aa[layer]))
            if layer in aa
            else kdb.Region()
        )
        y = (
            kdb.Region(cell2.begin_shapes_rec(bb[layer]))
            if layer in bb
            else kdb.Region()
        )
        diff = x ^ y
        if not diff.is_empty():
            result.append(
                dict(
                    layer=list(layer),
                    polygons=diff.size(),
                    area_um2=diff.area() * first.dbu**2,
                )
            )
    return result


magic, klayout = read(a.magic), read(a.klayout)
vendor = read(
    Path(os.environ["PDK_ROOT"])
    / "gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/gds/gf180mcu_fd_sc_mcu7t5v0.gds"
)
macro = read(Path(__file__).resolve().parents[1] / "layout/tdc_vcd/final/tdc_vcd.gds")
top = magic.cell("tt_um_tdc")
xor = differences(magic, top, klayout, klayout.cell("tt_um_tdc"))
changed = {}
checked = []
for cell in magic.each_cell():
    if cell == top:
        continue
    reference = macro if cell.name == "tdc_vcd" else vendor
    original = reference.cell(cell.name)
    assert original is not None, ("Unknown cell", cell.name)
    diff = differences(magic, cell, reference, original)
    if diff:
        changed[cell.name] = diff
    checked.append(cell.name)
record = dict(
    status="PASS" if not xor and not changed else "FAILED",
    streamout_polygon_xor=xor,
    changed_library_or_macro_cells=changed,
    checked_cells=checked,
    input_sha256={
        name: hashlib.sha256(path.read_bytes()).hexdigest()
        for name, path in [("magic", a.magic), ("klayout", a.klayout)]
    },
)
a.out.write_text(json.dumps(record, indent=2) + "\n")
assert not xor and not changed, record
print(f"PASS: streamout polygons identical; {len(checked)} master cells unchanged")
