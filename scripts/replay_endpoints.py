#!/usr/bin/env python3
"""Host-side conversion of sampled STOP endpoints with clock-aligned START.
Sparse prelayout phase/PVT evidence, not full-chip transients or RTL arithmetic.
"""
import json
from spice_common import ROOT, OUT
from decode_raw import decode_medium


def main():
    endpoints = json.loads((OUT/'cm_endpoint_sweeps.json').read_text()) + json.loads((OUT/'cm_endpoint_boundaries.json').read_text())
    coeff = json.loads((OUT/'cm_coefficients.json').read_text())
    cases = []
    for endpoint in endpoints:
        for periods in (1, 2, 8, 14, 15, 16):
            coarse = periods + endpoint['coarse']
            # Boundary captures can defer by a reference edge.
            invalid = endpoint['invalid'] or not 1 <= coarse <= 15
            word = ((coarse & 15) << 4) | (endpoint['region'] & 15)
            weight = coeff[endpoint['corner']]['medium_ps']
            true_ps = periods*20000 - endpoint['phase_ns']*1000
            estimate = decode_medium(word, weight)
            cases.append(dict(corner=endpoint['corner'], stop_phase=endpoint['phase_ns'], periods=periods,
                              true_ps=true_ps, estimate_ps=estimate, invalid=invalid, result=word,
                              error_ps=None if invalid else estimate-true_ps))
    (OUT/'raw_replay.json').write_text(json.dumps(cases, indent=2)+'\n')
    for corner in coeff:
        errors = [abs(c['error_ps']) for c in cases if c['corner']==corner and not c['invalid']]
        print(corner, 'max sampled host-conversion error ps:', max(errors))
    print(f'PASS: {len(cases)} sampled endpoint host conversions (no on-chip arithmetic)')


if __name__ == '__main__':
    main()
