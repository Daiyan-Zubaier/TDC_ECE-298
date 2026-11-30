#!/usr/bin/env python3
"""Produce small-bench ngspice raw files for actual GUI waveform screenshots.
These are independent component/demo runs, never full-chip transient claims.
"""

if __name__ == "__main__":
    raise SystemExit("Historical workflow retained for provenance. Use make help and docs/workflow.md for the authoritative Verilog workflow.")

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json
from validate_spice import ROOT,control_free,run
OUT=ROOT/'build/walkthrough'

def transient(name,nodes,step,stop,maxstep):
    deck=control_free(name)+f'\n.tran {step} {stop} 0 {maxstep}\n'
    deck+='.save '+' '.join(nodes)+'\n.control\nset filetype=binary\nrun\n'
    deck+=f'write {OUT}/{name}.raw\nquit\n.endc\n.end\n'
    run('presentation_'+name,deck)
    return name,deck

def dc(name,command,nodes):
    deck=control_free(name)+'\n.control\nset filetype=binary\n'+command+'\n'
    deck+=f'write {OUT}/{name}.raw '+' '.join(nodes)+'\nquit\n.endc\n.end\n'
    run('presentation_'+name,deck)
    return name,deck

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    stages=['clk','rst_n','mstart','mstop','fstart','fstop']
    for bus,n in [('count',4),('md',16),('fd',9),('mcode',4),('fcode',4)]:stages += [f'{bus}[{i}]' for i in range(n)]
    stages+=['m_overflow','m_bubble','f_overflow','f_bubble']
    demo=[f'v({n})' for n in ['launch','delayed','vctrl']+[f'q[{i}]' for i in range(9)]]+['i(VDD)','i(VCTRL)']
    jobs=[lambda:transient('tdc_stages',[f'v({n})' for n in stages],'5p','40n','5p'),
          lambda:transient('tdc_demo',demo,'10p','85n','10p'),
          lambda:dc('inv_test','dc Vin 0 3.3 0.01',['v(Vin)','v(Vout)']),
          lambda:dc('dc_sweep','alter Vds 3.3\ndc Vgs 0 3.3 0.01',['v(Vgs)','i(Vds)'])]
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(lambda f:f(),jobs))
    manifest={name:{'deck_sha256':hashlib.sha256(deck.encode()).hexdigest(),
                    'raw':str((OUT/f'{name}.raw').relative_to(ROOT)),
                    'raw_sha256':hashlib.sha256((OUT/f'{name}.raw').read_bytes()).hexdigest()}
              for name,deck in results}
    (OUT/'presentation_data.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Generated four real ngspice waveform datasets for the presentation screenshots.')
if __name__=='__main__':main()
