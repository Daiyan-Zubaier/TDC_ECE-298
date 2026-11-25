"""Render the real GDS; run with QT_QPA_PLATFORM=offscreen tools/layout python3."""
from pathlib import Path
import sys

import klayout.db as db
import klayout.lay as lay

directory = Path(sys.argv[1])
view = lay.LayoutView()
view.load_layout(str(directory / "tdc_vcd.gds"), 0)
view.clear_layers()
for source, name, color, pattern in [
    ("21/0", "Nwell", 0xB06FEA, 1),
    ("22/0", "Active", 0x55AF7B, 0),
    ("30/0", "Poly", 0xC76E56, 0),
    ("33/0", "Contact", 0xFFFFFF, 0),
    ("34/0", "Metal1", 0x718BA4, 3),
    ("36/0", "Metal2", 0x4EBFCE, 0),
    ("42/0", "Metal3", 0xE7B355, 0),
    ("35/0", "Via1", 0xFFFFFF, 0),
    ("38/0", "Via2", 0xFFFFFF, 0),
    ("36/10", "M2 ports", 0xFFFFFF, 1),
    ("42/10", "M3 ports", 0xFFFFFF, 1),
]:
    properties = lay.LayerProperties()
    properties.source = source + "@1"
    properties.name = name
    properties.fill_color = properties.frame_color = color
    properties.dither_pattern = pattern
    view.insert_layer(view.end_layers(), properties)
view.max_hier()
view.zoom_box(db.DBox(-1, -1, 41, 41))
view.save_image(str(directory / "preview.png"), 1200, 1200)
view.zoom_box(db.DBox(2.5, 3.7, 31, 10.2))
view.save_image(str(directory / "cells.png"), 1600, 450)
