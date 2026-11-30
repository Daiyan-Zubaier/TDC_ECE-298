#!/usr/bin/env python3
"""Fold the Vernier placement to shorten its weak fast-chain interconnect.

Run after the reviewed digital drive ECO, before detailed placement/routing.
Cell types, connectivity and medium placement are unchanged. Four existing
well taps move to legal gaps; their spacing does not exceed the original pitch.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import odb

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--state', type=Path, required=True)
ap.add_argument('--plan', type=Path, required=True)
ap.add_argument('--out', type=Path, required=True)
a = ap.parse_args()
a.out.mkdir(parents=True, exist_ok=False)
state = json.loads(a.state.read_text())
plan = json.loads(a.plan.read_text())
original_plan = copy.deepcopy(plan)
db = odb.dbDatabase.create()
odb.read_db(db, state['odb'])
block = db.getChip().getBlock()
units = block.getDbUnitsPerMicron()
rows = list(block.getRows())
insts = {i.getName(): i for i in block.getInsts()}

def box(i):
    b = i.getBBox()
    return b.xMin(), b.yMin(), b.xMax(), b.yMax()

def overlaps(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]

def legal_row(i, x, y):
    w, h = i.getMaster().getWidth(), i.getMaster().getHeight()
    for row in rows:
        rx, ry = row.getOrigin()
        pitch = row.getSite().getWidth()
        if ry == y and h == row.getSite().getHeight() and x >= rx and x+w <= rx+pitch*row.getSiteCount() and (x-rx) % pitch == 0:
            return row
    raise AssertionError(('Not a legal site', i.getName(), x/units, y/units))

taps = []
for y, old_x, new_x in [(246.96,99.68,108.64), (246.96,138.88,147.84),
                         (231.28,99.68,101.92), (231.28,138.88,141.12)]:
    found = [i for i in insts.values() if i.isFixed() and i.getLocation() == (round(old_x*units), round(y*units))]
    # OpenDB builds may expose the coordinate pair as a list.
    if not found:
        found = [i for i in insts.values() if i.isFixed() and list(i.getLocation()) == [round(old_x*units), round(y*units)]]
    assert len(found) == 1, (y, old_x, [i.getName() for i in found])
    i = found[0]
    assert i.getMaster().getName().endswith('__filltie'), i.getMaster().getName()
    x, yy = round(new_x*units), round(y*units)
    legal_row(i, x, yy)
    status = i.getPlacementStatus()
    i.setPlacementStatus('PLACED')
    i.setLocation(x, yy)
    i.setPlacementStatus(status)
    taps.append(dict(instance=i.getName(), master=i.getMaster().getName(), y_um=y, old_x_um=old_x, x_um=new_x))

for stage in range(9):
    # Half of the old pitch is 17.5 sites, so alternate 17/18-site gaps.
    x = 82.32 + 19.60*(stage//2) + 9.52*(stage % 2)
    for role, y in [('fast_cell',250.88),
                    ('compare',254.80 if stage % 2 == 0 else 246.96),
                    ('slow_cell',258.72 if stage % 2 == 0 else 231.28)]:
        name = f'demo_vernier/stages\\[{stage}\\].{role}'
        i = insts[name]
        xx, yy = round(x*units), round(y*units)
        row = legal_row(i, xx, yy)
        i.setPlacementStatus('PLACED')
        i.setOrient(row.getOrient())
        i.setLocation(xx, yy)
        i.setPlacementStatus('FIRM')
        entry = next(c for c in plan['cells'] if c['instance'] == name)
        entry.update(x_um=xx/units, y_um=yy/units, orientation=i.getOrient(), target_x_um=x)

fixed = [i for i in insts.values() if i.isFixed()]
for n, first in enumerate(fixed):
    for second in fixed[n+1:]:
        assert not overlaps(box(first), box(second)), (first.getName(), second.getName())
for y in (231.28,246.96):
    xs = sorted(i.getLocation()[0]/units for i in fixed
                if i.getMaster().getName().endswith(('__filltie','__endcap'))
                and i.getLocation()[1] == round(y*units) and i.getLocation()[0]/units >= 80.08)
    assert max(b-a for a,b in zip(xs,xs[1:])) <= 39.20 + 1e-6, (y,xs)
for before, after in zip(original_plan['cells'],plan['cells']):
    assert before['instance'] == after['instance'] and before['master'] == after['master']
    if not before['instance'].startswith('demo_vernier/'):
        assert before == after
plan.update(refinement='9.52/10.08 um fast-chain pitch; alternating comparator/slow rows',
            relocated_taps=taps, source_state=str(a.state.resolve()),
            source_odb_sha256=hashlib.sha256(Path(state['odb']).read_bytes()).hexdigest())
(a.out/'placement.json').write_text(json.dumps(plan,indent=2)+'\n')
odb_path = (a.out/'tt_um_daiyan_elisa_tdc.odb').resolve()
def_path = (a.out/'tt_um_daiyan_elisa_tdc.def').resolve()
odb.write_db(db,str(odb_path))
odb.write_def(block,str(def_path))
state.update(odb=str(odb_path), **{'def':str(def_path)})
(a.out/'state.json').write_text(json.dumps(state,indent=2)+'\n')
print('PASS: folded fine placement is site-legal, with no fixed-cell overlaps and preserved tap spacing')
