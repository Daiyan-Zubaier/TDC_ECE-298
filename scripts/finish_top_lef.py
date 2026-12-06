#!/usr/bin/env python3
"""Expose boundary power straps, retaining internal straps as LEF obstructions.

Magic may export an internal macro-region strap as another top-level PORT.
Tiny Tapeout requires each exported power strap to span almost the full height.
This changes only the abstract's access classification, never GDS geometry.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import klayout.db as kdb

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--gds", type=Path, required=True)
ap.add_argument("--lef", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
assert not a.out.exists(), a.out
text = a.lef.read_text()
width, height = map(float, re.search(r"SIZE ([\d.]+) BY ([\d.]+)", text).groups())
layout = kdb.Layout()
layout.read(str(a.gds))
top = layout.cell("tt_um_tdc")
metal = kdb.Region(top.begin_shapes_rec(layout.layer(46, 0)))
removed = []
for pin in ("VPWR", "VGND"):
    match = re.search(r"  PIN " + pin + r"\n.*?  END " + pin + r"\n", text, re.S)
    assert match
    block = match[0]
    retained = 0
    for port in re.findall(r"    PORT\n.*?    END\n", block, re.S):
        layers = re.findall(r"LAYER (\w+) ;", port)
        rects = re.findall(r"RECT ([\d.]+) ([\d.]+) ([\d.]+) ([\d.]+) ;", port)
        assert layers == ["Metal4"] and len(rects) == 1
        x1, y1, x2, y2 = map(float, rects[0])
        box = kdb.Box(*[round(v / layout.dbu) for v in (x1, y1, x2, y2)])
        assert (kdb.Region(box) - metal).is_empty(), (pin, port, "No GDS coverage")
        if y1 > 10 or height - y2 > 10:
            block = block.replace(port, "")
            removed.append(dict(pin=pin, layer="Metal4", rect_um=[x1, y1, x2, y2]))
        else:
            retained += 1
    assert retained >= 1, pin
    text = text[: match.start()] + block + text[match.end() :]
# Some macro positions produce only full-height power ports. In that case
# the source LEF already has the right access classification: keep it intact.
# The GDS coverage and retained-port checks above still apply to both cases.
if removed:
    obstructions = re.search(r"  OBS\n.*?    END\n", text, re.S)
    if not obstructions:
        obstructions = re.search(r"  OBS\n.*?  END\n", text, re.S)
    assert obstructions
    extra = "      LAYER Metal4 ;\n" + "".join(
        "        RECT " + " ".join(f"{v:.3f}" for v in p["rect_um"]) + " ;\n"
        for p in removed
    )
    insert_at = obstructions.end() - len(obstructions[0].splitlines(keepends=True)[-1])
    text = text[:insert_at] + extra + text[insert_at:]
a.out.parent.mkdir(parents=True, exist_ok=True)
a.out.write_text(text)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
a.out.with_suffix(".lef_check.json").write_text(
    json.dumps(
        dict(
            status="PASS",
            reclassified_as_obstruction=removed,
            gds_unchanged=True,
            gds_sha256=sha(a.gds),
            source_lef_sha256=sha(a.lef),
            final_lef_sha256=sha(a.out),
        ),
        indent=2,
    )
    + "\n"
)
print(
    f"PASS: {len(removed)} internal power ports reclassified; boundary power pins retained and covered by GDS"
)
