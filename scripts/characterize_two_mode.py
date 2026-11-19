#!/usr/bin/env python3
"""Transistor evidence for the current coarse-medium and internal Vernier design."""
from concurrent.futures import ThreadPoolExecutor
import json,re
import numpy as np
from spice_common import ROOT,OUT,SC,CORNERS,models,simulate

def extract_vcd():
    s=(ROOT/'build/sim/tdc_vcd_test.spice').read_text()
    s=re.search(r'(?ims)^\.subckt tdc_vcd .*?^\.ends[^\n]*',s)[0]+'\n'
    p=ROOT/'synth/tdc_vcd.spice'
    if not p.exists() or p.read_text()!=s:p.write_text(s)

def medium(c):
    corner,vdd,temp=c
    deck=f'Coarse-medium region delay {corner}\n'+models(corner)
    deck+=f'VDD VDD 0 {vdd}\nVSS VSS 0 0\n.temp {temp}\nVin m0 0 PULSE(0 {vdd} 2n 20p 20p 150n 300n)\n'
    for i in range(1,33):
        deck+=f'Xm{i} m{i-1} m{i} VDD VDD VSS VSS {SC}__dlyc_1\n'
        if not i%2:deck+=f'Xs{i} m{i} VSS q{i} VDD VDD VSS VSS {SC}__dffq_1\n'
    deck+='.tran 20p 100n 0 20p\n'
    for i in (4,28,32):deck+=f'.meas tran t{i} WHEN v(m{i})={vdd/2} RISE=1\n'
    r=simulate('cm_loading_'+corner,deck+'.end\n')
    return corner,dict(medium_ps=(r['t28']-r['t4'])/12*1e12,chain_ns=(r['t32']-2e-9)*1e9)

def demo(args):
    corner,vdd,temp,bias=args
    deck=f'Loaded PDK supply-controlled internal Vernier {corner} {bias} V\n'+models(corner)
    deck+=f'.include {ROOT}/synth/tdc_vcd.spice\n.include {ROOT}/synth/tdc_vernier.spice\n'
    deck+=f'VDD VDD 0 {vdd}\nVSS VSS 0 0\n.temp {temp}\nVin input 0 PULSE(0 {vdd} 5n 20p 20p 75n 150n)\nVCTRL vctrl 0 {bias}\n'
    deck+=f'Xdriver input launch VDD VDD VSS VSS {SC}__buf_4\n'
    deck+='Xdelay launch vctrl delayed VDD VSS tdc_vcd\n'
    deck+=f'Xstatus delayed status VDD VDD VSS VSS {SC}__buf_4\n'
    m=json.loads((ROOT/'build/synth/tdc_vernier.json').read_text())['modules']['tdc_vernier']
    nodes=[]
    for p,d in m['ports'].items():nodes += [dict(slow_in='launch',fast_in='delayed').get(p,p if len(d['bits'])==1 else f'{p}_{i}') for i in range(len(d['bits']))]
    deck+='Xvernier '+' '.join(nodes)+' VDD VSS tdc_vernier\n'
    deck+='.option measdgt=9\n.tran 5p 110n 0 10p\n'
    for n in ['launch','delayed']:
        deck+=f'.meas tran edge_{n} WHEN v({n})={vdd/2} RISE=1\n'
    for i in range(9):deck+=f'.meas tran q{i} FIND v(fine_{i}) AT=70n\n'
    deck+='.meas tran bias_dc FIND i(VCTRL) AT=70n\n.meas tran supply_idle FIND i(VDD) AT=100n\n.meas tran supply_peak MIN i(VDD) FROM=4n TO=70n\n.meas tran ctrl_draw_peak MIN i(VCTRL) FROM=4n TO=70n\n.meas tran bias_peak MAX i(VCTRL) FROM=4n TO=70n\n'
    name=f'demo_{corner}_{bias:.2f}'.replace('.','p')
    # Save representative physical waveforms, including both propagation paths.
    deck+='.control\nrun\nset wr_singlescale\nset wr_vecnames\n'
    deck+=f'wrdata {name}.dat v(launch) v(delayed) '+ ' '.join(f'v(fine_{i})' for i in range(9))+' i(VDD) i(VCTRL)\n.endc\n.end\n'
    r=simulate(name,deck)
    q=[int(r[f'q{i}']>vdd/2) for i in range(9)]
    settled=all(r[f'q{i}']<.2*vdd or r[f'q{i}']>.8*vdd for i in range(9))
    result=dict(corner=corner,vdd=vdd,temp=temp,control_v=bias,delay_ps=(r['edge_delayed']-r['edge_launch'])*1e12,
                bits=q,code=9-sum(q),invalid=(q!=sorted(q) or not any(q) or not settled),
                control_dc_a=r['bias_dc'],supply_idle_a=-r['supply_idle'],supply_peak_a=-r['supply_peak'],control_return_peak_a=r['bias_peak'],control_draw_peak_a=-r['ctrl_draw_peak'])
    print(result,flush=True)
    return result

def main():
    extract_vcd()
    with ThreadPoolExecutor(max_workers=3) as p:
        coeff=dict(p.map(medium,CORNERS))
        (OUT/'cm_coefficients.json').write_text(json.dumps(coeff,indent=2)+'\n')
        print(coeff,flush=True)
        results=list(p.map(demo,[(c,v,t,b) for c,v,t in CORNERS for b in sorted(set((2.,2.2,2.4,2.6,2.8,3.,v)))]))
    for r in results:
        name=f"demo_{r['corner']}_{r['control_v']:.2f}".replace('.','p')
        data=np.loadtxt(OUT/(name+'.dat'),skiprows=1)
        r['output_high_v']=float(np.interp(70e-9,data[:,0],data[:,2]))
        r['output_low_v']=float(np.interp(100e-9,data[:,0],data[:,2]))
        r['core_current_output_high_a']=float(-np.interp(70e-9,data[:,0],data[:,12]))
        assert r['output_high_v']>.9*r['vdd'] and r['output_low_v']<.1*r['vdd'],r
    (OUT/'internal_demo.json').write_text(json.dumps(results,indent=2)+'\n')
    for c,_,_ in CORNERS:
        rs=sorted({r['control_v']:r for r in results if r['corner']==c}.values(),key=lambda r:r['control_v'])
        assert all(a['delay_ps']>b['delay_ps'] for a,b in zip(rs,rs[1:])),c
        assert len({r['code'] for r in rs if not r['invalid']})>=3,c
    print('PASS: monotonic voltage control and at least three valid bins at each PVT corner')
if __name__=='__main__':main()
