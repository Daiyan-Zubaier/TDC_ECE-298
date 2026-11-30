#!/usr/bin/env python3
"""Characterize the complete physical endpoint, including fanout and capture."""

if __name__ == "__main__":
    raise SystemExit("Historical workflow retained for provenance. Use make help and docs/workflow.md for the authoritative Verilog workflow.")

from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
import re
from spice_common import ROOT, OUT, models, simulate


def run_case(args):
    corner, vdd, temp, phase = args
    m = json.loads((ROOT/'build/synth/tdc_frontend.json').read_text())['modules']['tdc_frontend']
    ports = []
    for p,d in m['ports'].items():
        ports += [p if len(d['bits']) == 1 else f'{p}_{i}' for i in range(len(d['bits']))]
    deck = f'Full endpoint {corner} phase {phase} ns\n' + models(corner)
    deck += f'.include {ROOT}/synth/tdc_frontend.spice\n.global VDD VSS\nVDD VDD 0 {vdd}\nVSS VSS 0 0\n'
    deck += f'Vevent event_in 0 PULSE(0 {vdd} {20-phase:.5f}n 20p 20p 200n 400n)\n'
    deck += f'Vaccept accept_event 0 {vdd}\nVarm arm_n 0 PWL(0 0 1n 0 1.02n {vdd})\n'
    deck += f'Vclk clk 0 PULSE(0 {vdd} 20n 20p 20p 10n 20n)\n'
    # Count is stable around reference rising edges and updates at falling edges.
    for i in range(4):
        points = [(0,0)]
        for count in range(1,6):
            time = 10 + count*20
            points += [(time, ((count-1)>>i&1)*vdd), (time+.02, (count>>i&1)*vdd)]
        deck += f'Vc{i} coarse_{i} 0 PWL('+' '.join(f'{t}n {v}' for t,v in points)+')\n'
    deck += 'Xdut '+' '.join(ports)+' VDD VSS tdc_frontend\n'
    deck += f'.temp {temp}\n.option measdgt=9\n.tran 20p 115n 0 20p\n'
    outputs = ['launched','captured']+[f'coarse_sample_{i}' for i in range(4)]+[f'medium_taps_{i}' for i in range(16)]
    deck += '.save '+' '.join('v('+n+')' for n in outputs)+'\n'
    for n in outputs:
        deck += f'.meas tran out_{n} FIND v({n}) AT=110n\n'
    for n in ['launched','captured']:
        deck += f'.meas tran time_{n} WHEN v({n})={vdd/2} RISE=1\n'
    deck += '.end\n'
    name = f'cm_endpoint_{corner}_{phase:.3f}'.replace('.','p')
    values = simulate(name, deck)
    def bits(prefix,n):
        vs = [values[f'out_{prefix}_{i}'] for i in range(n)]
        assert all(v < .2*vdd or v > .8*vdd for v in vs), (name,prefix,vs)
        return [int(v > .5*vdd) for v in vs]
    medium = bits('medium_taps',16)
    coarse = sum(b<<i for i,b in enumerate(bits('coarse_sample',4)))
    region = sum(medium)
    invalid = medium != sorted(medium,reverse=True) or region == 16
    coefficient=json.loads((OUT/'cm_coefficients.json').read_text())[corner]['medium_ps']
    result = dict(corner=corner,phase_ns=phase,coarse=coarse,medium=medium,
                  region=region,invalid=invalid,
                  launch_ns=values['time_launched']*1e9,capture_ns=values['time_captured']*1e9,
                  calibrated_phase_ps=(region+.5)*coefficient,
                  reference_phase_ps=phase*1000+coarse*20000)
    (OUT/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ('medium','fine')},flush=True)
    return result


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--boundaries',action='store_true');args=ap.parse_args()
    if args.boundaries:
        # Capture may defer by one reference cycle near launch setup/hold.
        # Check fast-corner phase coverage and the slow-corner deferral boundary.
        jobs=[('ff',3.6,-40,p) for p in (0,.4,.6)]
        jobs += [('ss',3.0,125,p) for p in (0,.8,1.6)]
    else:
        jobs = [('typical',3.3,25,p) for p in (0,.3,1,4,8,12,16,19)]
        jobs += [('ff',3.6,-40,p) for p in (1,10,19)]
        jobs += [('ss',3.0,125,p) for p in (1,10,19)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(run_case,jobs))
    filename='cm_endpoint_boundaries.json' if args.boundaries else 'cm_endpoint_sweeps.json'
    (OUT/filename).write_text(json.dumps(results,indent=2)+'\n')
    assert not any(r['invalid'] for r in results), 'Invalid endpoint code; inspect endpoint_sweeps.json'
    print(f'PASS: {len(results)} physical endpoint points')

if __name__ == '__main__': main()
