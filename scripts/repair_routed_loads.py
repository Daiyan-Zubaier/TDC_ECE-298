#!/usr/bin/env python3
"""Apply reviewed, logic-equivalent drive-strength ECOs before legalization.

Run with tools/layout openroad -python -exit. Never changes a delay/capture cell
or connectivity. The shared arm_n net is protected from automatic buffering;
its ordinary digital driver still needs sufficient strength at the SS corner.
"""
import argparse
import json
from pathlib import Path
import odb

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--state', type=Path, required=True)
ap.add_argument('--out', type=Path, required=True)
args = ap.parse_args()
args.out.mkdir(parents=True, exist_ok=False)
state = json.loads(args.state.read_text())
db = odb.dbDatabase.create()
odb.read_db(db, state['odb'])
block = db.getChip().getBlock()
changes = []
for name, old, new in (
    ('controller/_183_', 'and3_1', 'and3_4'),
    ('fanout10', 'buf_1', 'buf_4'),
    ('controller/fanout4', 'buf_1', 'buf_4'),
    ('_11_', 'nor2_1', 'nor2_2'),
    ('controller/stop_decoder/encoder/_170_', 'oai211_1', 'oai211_2'),
):
    inst = block.findInst(name)
    prefix = 'gf180mcu_fd_sc_mcu7t5v0__'
    assert inst and inst.getMaster().getName() == prefix + old, name
    before = {t.getMTerm().getName(): t.getNet().getName() if t.getNet() else None for t in inst.getITerms()}
    assert inst.swapMaster(db.findMaster(prefix + new)), name
    after = {t.getMTerm().getName(): t.getNet().getName() if t.getNet() else None for t in inst.getITerms()}
    assert before == after, (name, 'ECO changed connectivity')
    changes.append(dict(instance=name, before=old, after=new, connections=after))
out = args.out.resolve()
odb.write_db(db, str(out / 'tt_um_daiyan_elisa_tdc.odb'))
odb.write_def(block, str(out / 'tt_um_daiyan_elisa_tdc.def'))
state.update(odb=str(out / 'tt_um_daiyan_elisa_tdc.odb'), **{'def': str(out / 'tt_um_daiyan_elisa_tdc.def')})
(out / 'state.json').write_text(json.dumps(state, indent=2)+'\n')
(out / 'drive_eco.json').write_text(json.dumps(changes, indent=2)+'\n')
print(f'PASS: {len(changes)} drive-strength changes; all pin connections preserved. Legalize before routing.')
