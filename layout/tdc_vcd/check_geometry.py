"""Run with tools/layout python3: check streamed geometry and its LEF abstract."""

import json
import os
from pathlib import Path
import re
import sys

import klayout.db as kdb

directory = Path(sys.argv[1])
layout = kdb.Layout()
layout.read(str(directory / "tdc_vcd.gds"))
vendor = kdb.Layout()
vendor.read(
    str(
        Path(os.environ["PDK_ROOT"])
        / "gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/gds/gf180mcu_fd_sc_mcu7t5v0.gds"
    )
)
assert layout.dbu == vendor.dbu
assert [c.name for c in layout.top_cells()] == ["tdc_vcd"]
top = layout.top_cell()
assert len(list(top.each_inst())) == 5
outline = kdb.Box(0, 0, round(40 / layout.dbu), round(40 / layout.dbu))
assert (kdb.Region(top.bbox()) - kdb.Region(outline)).is_empty()
checked = []
for cell in layout.each_cell():
    if cell == top:
        continue
    original = vendor.cell(cell.name)
    assert original is not None, cell.name
    for layer in layout.layer_indexes():
        info = layout.get_info(layer)
        reference_layer = vendor.find_layer(info)
        actual = kdb.Region(cell.begin_shapes_rec(layer))
        reference = (
            kdb.Region(original.begin_shapes_rec(reference_layer))
            if reference_layer is not None
            else kdb.Region()
        )
        assert (actual ^ reference).is_empty(), (cell.name, str(info))
    for layer in vendor.layer_indexes():
        if layout.find_layer(vendor.get_info(layer)) is None:
            assert kdb.Region(original.begin_shapes_rec(layer)).is_empty()
    checked.append(cell.name)

# Every exposed LEF rectangle must be covered by GDS metal; every GDS routing
# shape must be covered by either a pin or an obstruction in the abstract.
lef = (directory / "tdc_vcd.lef").read_text()
assert re.search(r"SIZE 40\.0+ BY 40\.0+ ;", lef)
layers = {"Metal1": (34, 0), "Metal2": (36, 0), "Metal3": (42, 0)}
coverage = {name: kdb.Region() for name in layers}
pins = {}
layer = pin = None
obstruction = False
for line in lef.splitlines():
    words = line.split()
    if not words:
        continue
    if words[0] == "PIN":
        pin = words[1]
        pins[pin] = []
    elif words[0] == "OBS":
        pin, obstruction = None, True
    elif words[0] == "LAYER":
        layer = words[1]
    elif words[0] == "RECT" and layer in layers:
        box = kdb.Box(*[round(float(v) / layout.dbu) for v in words[1:5]])
        coverage[layer].insert(box)
        if pin and not obstruction:
            real = kdb.Region(top.begin_shapes_rec(layout.layer(*layers[layer])))
            assert (kdb.Region(box) - real).is_empty(), (pin, line)
            pins[pin].append([layer, *[float(v) for v in words[1:5]]])
assert set(pins) == {"I", "VCTRL", "Z", "VPWR", "VGND"}
extensions = {}
if "--finish-lef" in sys.argv:
    # Magic -hide leaves a 0.3um clearance beside pin rectangles. Some metal
    # belonging to those pins lies inside that clearance. Expose those actual
    # metal rectangles as access extensions instead of leaving them unmodeled.
    for name, layer_info in layers.items():
        real = kdb.Region(top.begin_shapes_rec(layout.layer(*layer_info)))
        for polygon in (real - coverage[name]).each():
            assert polygon.is_box(), "Review nonrectangular access extension"
            owners = []
            for pin_name, shapes in pins.items():
                region = kdb.Region()
                for pin_layer, *coords in shapes:
                    if pin_layer == name:
                        region.insert(kdb.Box(*[round(v / layout.dbu) for v in coords]))
                if not (kdb.Region(polygon) & region.sized(1)).is_empty():
                    owners.append(pin_name)
            assert (
                len(owners) == 1
            ), "Uncovered metal must touch exactly one exported pin"
            pin_name = owners[0]
            box = polygon.bbox()
            coords = [
                v * layout.dbu for v in (box.left, box.bottom, box.right, box.top)
            ]
            pins[pin_name].append([name, *coords])
            extensions.setdefault(pin_name, []).append([name, *coords])
            coverage[name].insert(box)
    for pin_name, shapes in extensions.items():
        extra = "".join(
            f"      LAYER {layer} ;\n        RECT "
            + " ".join(f"{v:.3f}" for v in coords)
            + " ;\n"
            for layer, *coords in shapes
        )
        end = lef.index(f"  END {pin_name}\n")
        port_end = lef.rfind("    END\n", 0, end)
        assert port_end >= 0
        lef = lef[:port_end] + extra + lef[port_end:]
    (directory / "tdc_vcd.lef").write_text(lef)
for name, layer_info in layers.items():
    real = kdb.Region(top.begin_shapes_rec(layout.layer(*layer_info)))
    assert (real - coverage[name]).is_empty(), f"Uncovered {name} routing in LEF"

wells = kdb.Region(top.begin_shapes_rec(layout.layer(21, 0))).merged()
boxes = sorted([p.bbox() for p in wells.each()], key=lambda b: b.left)
assert len(boxes) == 2, "VCTRL and VPWR wells must remain separate"
gap = (boxes[1].left - boxes[0].right) * layout.dbu
assert gap >= 1.7
report = dict(
    status="PASS",
    outline_um=[40, 40],
    instances=5,
    vendor_polygon_equivalence=checked,
    well_gap_um=round(gap, 3),
    lef_geometry_coverage="PASS",
    pins=pins,
    access_extensions=extensions,
)
(directory / "geometry.json").write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report, indent=2))
