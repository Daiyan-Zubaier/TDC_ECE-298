#!/usr/bin/env python3
"""Render real routed GDS layers and measurement-region closeups in KLayout.

The closeup windows match the archived nine-stage layout in layout/routed/final.
"""

import argparse
import klayout.db as db
import klayout.lay as lay
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("gds", type=Path)
parser.add_argument("out", type=Path)
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=True)
view = lay.LayoutView()
view.load_layout(str(args.gds), 0)
view.clear_layers()
view.set_config("background-color", "#10151d")
for layer, name, color, pattern in [
    ("21/0", "Nwell", 0x60476D, 1),
    ("22/0", "Active", 0x31785C, 0),
    ("30/0", "Poly", 0xA0574A, 0),
    ("34/0", "Metal1", 0x455362, 3),
    ("36/0", "Metal2", 0x3CBCD2, 0),
    ("42/0", "Metal3", 0xD9A54F, 0),
    ("46/0", "Metal4", 0xB579DF, 0),
    ("35/0", "Via1", 0xA6B6BE, 0),
    ("38/0", "Via2", 0xE6EAF0, 0),
    ("40/0", "Via3", 0xE6EAF0, 0),
]:
    properties = lay.LayerProperties()
    properties.source = layer + "@1"
    properties.name = name
    properties.fill_color = properties.frame_color = color
    properties.dither_pattern = pattern
    view.insert_layer(view.end_layers(), properties)
view.max_hier()
for name, box, width, height in [
    ("preview", (-3, -3, 349.64, 328.36), 1400, 1320),
    ("medium", (20, 125, 339, 176), 1900, 450),
    ("fine_vctrl", (5, 220, 196, 285), 1900, 680),
]:
    view.zoom_box(db.DBox(*box))
    view.save_image(str(args.out / (name + ".png")), width, height)
