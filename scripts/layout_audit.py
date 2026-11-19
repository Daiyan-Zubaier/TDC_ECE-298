#!/usr/bin/env python3
"""Run TT/FF/SS STA on a placed checkpoint with the full measurement clocks."""
import argparse
import json
import os
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('state',type=Path);args=ap.parse_args()
state=args.state.resolve()
out=ROOT/'build/layout_audit';out.mkdir(parents=True,exist_ok=True)
base=json.loads((ROOT/'src/config_merged.json').read_text())
results={}
for corner in ['nom_tt_025C_3v30','nom_ff_n40C_3v60','nom_ss_125C_3v00']:
    config={**base,'meta':{'flow':['OpenROAD.STAMidPNR']},
            'PNR_SDC_FILE':'dir::tdc.sdc','STA_CORNERS':[corner],'DEFAULT_CORNER':corner}
    path=out/f'{corner}.json';path.write_text(json.dumps(config,indent=2)+'\n')
    tag=state.parent.parent.name+'_audit_'+corner+os.environ.get('TDC_AUDIT_SUFFIX','')
    with (out/f'{tag}.log').open('w') as log:
        subprocess.run(['librelane','--docker-no-tty','--dockerized','--manual-pdk',
                        '--pdk','gf180mcuD','--pdk-root',os.environ['PDK_ROOT'],
                        '--design-dir',str(ROOT/'src'),'--run-tag',tag,
                        '--with-initial-state',str(state),'-j','2',str(path)],
                       cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
    states=list((ROOT/'src/runs'/tag).glob('*-openroad-stamidpnr/state_out.json'))
    result=json.loads(max(states,key=lambda p:p.stat().st_mtime).read_text())
    metrics=result['metrics']
    results[corner]={k:v for k,v in metrics.items() if (corner in k and any(s in k for s in ['__ws__','violation','unconstrained']))}
    print(corner,results[corner],flush=True)
(out/'timing.json').write_text(json.dumps(results,indent=2)+'\n')
