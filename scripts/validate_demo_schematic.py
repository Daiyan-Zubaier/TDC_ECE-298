#!/usr/bin/env python3
"""Check that the unchanged fine schematic agrees with the new demo topology."""

if __name__ == "__main__":
    raise SystemExit("Historical workflow retained for provenance. Use make help and docs/workflow.md for the authoritative Verilog workflow.")

from validate_spice import control_free,run,measures,bit,OUT
import json

def main():
    deck=control_free('tdc_demo')+'\n.tran 10p 85n 0 10p\n'
    for i in range(9):deck+=f'.meas tran q{i} FIND v(q[{i}]) AT=70n\n'
    deck+='.meas tran delay TRIG v(launch) VAL=1.65 RISE=1 TARG v(delayed) VAL=1.65 RISE=1\n'
    r=measures(run('demo_schematic_assertions',deck+'.end\n'))
    q=[bit(r[f'q{i}']) for i in range(9)]
    assert q==[0,0,0,0,0,0,1,1,1],q
    assert 930e-12<r['delay']<960e-12,r['delay']
    result=dict(delay_ps=r['delay']*1e12,physical_order_bits=q,code=6)
    (OUT/'demo_schematic_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS: supply-controlled Xschem bench plus original fine chain: code 6, delay',result['delay_ps'],'ps')
if __name__=='__main__':main()
