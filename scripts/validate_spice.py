#!/usr/bin/env python3
"""Assertions on real ngspice results; no behavioral replacement of devices."""

if __name__ == "__main__":
    raise SystemExit("Historical workflow retained for provenance. Use make help and docs/workflow.md for the authoritative Verilog workflow.")

import argparse
import json
from pathlib import Path
import re
import subprocess
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/sim'


def run(name, deck):
    (OUT/f'{name}.spice').write_text(deck)
    proc=subprocess.run(['ngspice','-b','-o',f'{name}.log',f'{name}.spice'],
                        cwd=OUT,capture_output=True,text=True)
    log=(OUT/f'{name}.log').read_text()
    assert proc.returncode==0, log[-2000:]
    assert not re.search(r'(?im)(^error|fatal|timestep too small|simulation\(s\) aborted|measure.*failed)',log), log[-2000:]
    return log


def control_free(name):
    text=(OUT/f'{name}.spice').read_text()
    text=re.sub(r'(?ims)^\.control\b.*?^\.endc[^\n]*','',text)
    return re.sub(r'(?im)^\.(?:tran|dc|op|save|meas|end)\b[^\n]*','',text)


def measures(log):
    return {k.lower():float(v) for k,v in re.findall(r'(?im)^([a-z][a-z0-9_]*)\s*=\s*([-+\d.eE]+)',log)}


def bit(voltage):
    assert voltage<0.66 or voltage>2.64, f'Ambiguous voltage {voltage}'
    return int(voltage>1.65)


def stages():
    deck=control_free('tdc_stages')+'\n.tran 5p 40n 0 5p\n'
    for bus,n in [('mcode',4),('fcode',4),('count',4)]:
        for i in range(n):
            t=39 if bus=='count' else 20
            deck+=f'.meas tran {bus}{i} FIND v({bus}[{i}]) AT={t}n\n'
            if bus=='count':deck+=f'.meas tran reset{i} FIND v(count[{i}]) AT=11n\n'
    for node in ('m_bubble','f_bubble','m_overflow','f_overflow'):
        deck+=f'.meas tran {node} FIND v({node}) AT=20n\n'
    r=measures(run('stage_assertions',deck+'.end\n'))
    for bus,n,expected in [('mcode',4,6),('fcode',4,2),('count',4,1),('reset',4,0)]:
        actual=sum(bit(r[f'{bus}{i}'])<<i for i in range(n))
        assert actual==expected,(bus,actual,expected)
    assert all(bit(r[n])==0 for n in ('m_bubble','f_bubble','m_overflow','f_overflow'))
    print('PASS: stage transistor simulation: medium=6, fine=2, reset=0, counter=1, flags clear')
    return r


def dc():
    deck=control_free('inv_test')+'''\n.control
set wr_singlescale
set wr_vecnames
dc Vin 0 3.3 0.01
wrdata inverter_dc.txt v(Vout)
quit
.endc
.end
'''
    run('inverter_dc',deck)
    data=np.loadtxt(OUT/'inverter_dc.txt',skiprows=1)
    assert data[0,1]>3.2 and data[-1,1]<0.1
    assert np.max(np.diff(data[:,1]))<1e-4
    crossing=float(data[np.argmin(np.abs(data[:,1]-1.65)),0])
    assert 0.5<crossing<2.8
    print(f'PASS: inverter DC sweep; Vout crosses 1.65 V at Vin={crossing:.2f} V')
    return dict(crossing_v=crossing,points=len(data))


def nmos_dc():
    deck=control_free('dc_sweep')+'''\n.control
set wr_singlescale
set wr_vecnames
alter Vds 3.3
dc Vgs 0 3.3 0.01
wrdata nmos_dc.txt -i(Vds)
quit
.endc
.end
'''
    run('nmos_dc',deck)
    data=np.loadtxt(OUT/'nmos_dc.txt',skiprows=1)
    assert abs(data[0,1])<1e-8 and data[-1,1]>1e-6
    assert np.min(np.diff(data[:,1]))>-1e-12
    print(f'PASS: NFET DC sweep; Id(3.3 V)={data[-1,1]*1e6:.2f} uA')
    return dict(off_current_a=float(data[0,1]),on_current_a=float(data[-1,1]),points=len(data))


def operating_point():
    nodes=[f'{bus}[{i}]' for bus in ('uo','uio_out','uio_oe') for i in range(8)]
    deck=control_free('tdc')+'\n.control\nop\n'
    for node in nodes:deck+=f'print v("{node}")\n'
    deck+='quit\n.endc\n.end\n'
    log=run('system_op',deck)
    r={k.lower():float(v) for k,v in re.findall(r'(?im)^v\(([^)]+)\)\s*=\s*([-+\d.eE]+)',log)}
    for node in nodes:
        expected=int(node in ['uio_oe[0]','uio_oe[1]','uio_oe[2]'])
        assert bit(r[node])==expected,(node,r[node],expected)
    print('PASS: complete mapped GF180 transistor hierarchy, reset operating point and output enables')
    return r


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--op',action='store_true');args=ap.parse_args()
    if args.op:result={'system_op':operating_point()};name='system_op_results'
    else:result={'stages':stages(),'inverter':dc(),'nfet':nmos_dc()};name='spice_assertions'
    (OUT/f'{name}.json').write_text(json.dumps(result,indent=2)+'\n')
