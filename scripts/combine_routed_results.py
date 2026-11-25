#!/usr/bin/env python3
"""Collect five verified transaction decks with an explicit fine operating point.

This reads successful per-case results; it never changes a measured result or
replaces a failed assertion. The original-bias fine result remains a diagnostic.
"""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--protocol', type=Path, required=True)
ap.add_argument('--fine', type=Path, required=True)
ap.add_argument('--out', type=Path, required=True)
a = ap.parse_args()
sha = lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
sources = {}
for directory in (a.protocol,a.fine):
    for path, expected in json.loads((directory/'execution_sources.json').read_text()).items():
        assert path not in sources or sources[path] == expected, path
        assert sha(ROOT/path) == expected, path
        sources[path] = expected

def checked(directory, name):
    p = directory/name
    r = json.loads((p/'result.json').read_text())
    inputs = json.loads((p/'routed_inputs.json').read_text())
    assert r['status'] == inputs['status'] == 'PASS', (directory,name)
    assert r['routed_circuit_sha256'] == inputs['circuit_sha256']
    assert sha(p/(name+'.spice')) == r['deck_sha256']
    for suffix in ('raw','dat'):
        assert sha(p/(name+'.'+suffix)) == r[suffix]['sha256']
    return r

selected = [(a.protocol,'routed_external'),(a.fine,'routed_fine'),
            (a.protocol,'routed_repeat'),(a.protocol,'routed_timeout'),
            (a.fine,'routed_fine_half')]
results = [checked(directory,name) for directory,name in selected]
assert len({r['routed_circuit_sha256'] for r in results}) == 1
by_name = {r['name']:r for r in results}
for name in ('routed_external','routed_fine','routed_repeat','routed_fine_half'):
    assert all(s['flags'] == 1 and not s['snapshot_invalid'] for s in by_name[name]['shots']), name
fine, half = by_name['routed_fine'], by_name['routed_fine_half']
assert fine['metadata']['vctrl'] == half['metadata']['vctrl']
assert fine['max_step_ns'] == half['max_step_ns']*2
assert fine['shots'] == half['shots']
diagnostic = checked(a.protocol,'routed_fine')
assert diagnostic['routed_circuit_sha256'] == fine['routed_circuit_sha256']
a.out.mkdir(parents=True, exist_ok=False)
for directory,name in selected:
    (a.out/name).symlink_to((directory/name).resolve())
(a.out/'original_bias_fine').symlink_to((a.protocol/'routed_fine').resolve())
(a.out/'execution_sources.json').write_text(json.dumps(sources,indent=2)+'\n')
(a.out/'verification.json').write_text(json.dumps(dict(status='PASS',
    scope='Five independently verified complete transactions; fine bias selected explicitly',
    fine_bias_v=fine['metadata']['vctrl'], runs=results,
    original_bias_fine_diagnostic=diagnostic,
    selected_case_directories={name:str((directory/name).resolve()) for directory,name in selected},
    collector_sha256=sha(Path(__file__))),indent=2)+'\n')
print(f'PASS: five complete transactions, fine bias {fine["metadata"]["vctrl"]:g} V; original-bias diagnostic retained')
