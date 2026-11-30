#!/usr/bin/env python3
"""Run the unchanged routed transaction suite at an explicit VCTRL bias.

Remaining arguments are passed to simulate_routed.py. This sets a testbench
supply voltage; it does not establish an allowed external pad voltage.
"""
import argparse
from functools import partial
import hashlib
import json
from pathlib import Path
import sys
import simulate_routed

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--bias', type=float, required=True)
a, remaining = ap.parse_known_args()
assert a.bias > 0
root = Path(__file__).resolve().parents[1]
sources = ['scripts/simulate_routed.py', 'scripts/simulate.py', 'scripts/benches.py',
           'scripts/export_routed_spice.py', 'scripts/simulate_routed_bias.py']
hashes = {p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in sources}
out = Path(remaining[remaining.index('--out')+1])
sys.argv = [sys.argv[0], *remaining]
simulate_routed.system = partial(simulate_routed.system, bias=a.bias)
try:
    simulate_routed.main()
finally:
    if out.exists():
        (out/'execution_sources.json').write_text(json.dumps(hashes,indent=2)+'\n')
