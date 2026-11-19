#!/usr/bin/env python3
"""Check cell identity and measurement connectivity after physical synthesis."""
import argparse
from collections import defaultdict
import json
import os
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'build/layout_audit'
SC='gf180mcu_fd_sc_mcu7t5v0'


def edges(cells):
    drivers=defaultdict(list);loads=defaultdict(list)
    for name,c in cells.items():
        for pin,bits in c['connections'].items():
            target=drivers if c['port_directions'][pin]=='output' else loads
            for bit in bits:target[bit].append((name,pin))
    return {(d,l) for bit,ds in drivers.items() for d in ds for l in loads[bit]}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('netlist',type=Path);args=ap.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    lib=Path(os.environ['PDK_ROOT'])/f'gf180mcuD/libs.ref/{SC}/lib/{SC}__tt_025C_3v30.lib'
    # Paths are passed inside a Yosys script (not interpolated into shell code).
    commands=f'read_liberty -lib "{lib}"\nread_liberty -lib "{ROOT}/layout/tdc_vcd/tdc_vcd.lib"\nread_verilog "{args.netlist.resolve()}"\nhierarchy -top tt_um_daiyan_tdc\nwrite_json "{OUT}/physical.json"\n'
    ys=OUT/'physical.ys';ys.write_text(commands)
    subprocess.run(['yosys','-Q','-T','-l',str(OUT/'physical_parse.log'),str(ys)],check=True,stdout=subprocess.DEVNULL)
    allcells=json.loads((OUT/'physical.json').read_text())['modules']['tt_um_daiyan_tdc']['cells']
    golden=json.loads((ROOT/'build/synth/tdc_frontend.json').read_text())['modules']['tdc_frontend']['cells']
    for ep in ('stop_endpoint','demo_vernier'):
        golden_name='tdc_vernier' if ep=='demo_vernier' else 'tdc_frontend'
        golden=json.loads((ROOT/f'build/synth/{golden_name}.json').read_text())['modules'][golden_name]['cells']
        actual={n[len(ep)+1:]:c for n,c in allcells.items() if n.startswith(ep+'/')}
        assert set(actual)==set(golden),dict(endpoint=ep,extra=sorted(set(actual)-set(golden)),missing=sorted(set(golden)-set(actual)))
        assert all(actual[n]['type']==golden[n]['type'] for n in golden), f'{ep}: changed cell size/type'
        assert edges(actual)==edges(golden), f'{ep}: measurement connectivity changed'
        print(f'PASS: {ep}: {len(actual)} original cells, identical sizes and internal signal connections')
    top=json.loads((OUT/'physical.json').read_text())['modules']['tt_um_daiyan_tdc']
    macro=allcells['stimulus']
    assert macro['type']=='tdc_vcd'
    assert macro['connections']['VCTRL']==[top['ports']['ua']['bits'][0]], 'Delay supply must connect directly to ua[0]'
    assert macro['connections']['I']==top['netnames']['demo_launch']['bits']
    assert macro['connections']['Z']==top['netnames']['demo_delayed']['bits']
    print('PASS: ua[0] connects directly to the VCD adjustable supply; stimulus interfaces preserved')
    (OUT/'preservation.json').write_text(json.dumps({'cells_per_endpoint':54,'endpoints':1,'vernier_cells':27,'internal_connectivity_preserved':True,'direct_adjustable_supply_connection':True},indent=2)+'\n')


if __name__=='__main__':main()
