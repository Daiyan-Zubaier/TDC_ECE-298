#!/usr/bin/env python3
"""Reproduce the constrained top-level route in a fresh run directory.

Every command and subprocess log is retained. Does not overwrite user layout,
submit GDS, or replace the separate routed electrical/geometry verification.
"""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess

from project import ROOT, pdk_root


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tag', default='tdc_route_' + datetime.now().strftime('%Y%m%d_%H%M%S'))
    ap.add_argument('--jobs', type=int, default=4)
    a = ap.parse_args()
    if not a.tag.replace('_', '').isalnum() or a.jobs < 1:
        ap.error('Use a tag containing letters, digits and underscores, and positive --jobs')
    out = ROOT / 'build/routed_tdc' / a.tag
    out.mkdir(parents=True, exist_ok=False)
    data = Path(os.environ.get('TDC_TOOLS_HOME', Path.home()/'.local/share/tdc-tools'))
    librelane = shutil.which('librelane') or str(data/'venv/bin/librelane')
    commands = []
    def run(name, command):
        commands.append(dict(name=name, cwd=str(ROOT), command=list(map(str, command))))
        (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        print(f'Running {name}; log: {out/name}.log', flush=True)
        with (out/(name+'.log')).open('w') as log:
            subprocess.run(list(map(str, command)), cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
    def flow(name, config, *options):
        tag = a.tag + '_' + name
        run(name, [librelane, '--docker-no-tty', '--dockerized', '--manual-pdk', '--pdk', 'gf180mcuD',
                   '--pdk-root', pdk_root(), '--design-dir', ROOT/'src', '--run-tag', tag,
                   '--condensed', '-j', a.jobs, *options, config])
        return ROOT/'src/runs'/tag
    def state_at(directory, suffix):
        states = list(directory.glob('*-' + suffix + '/state_out.json'))
        assert len(states) == 1, states
        return states[0]
    run('prepare', ['python3', 'scripts/prepare_analog_layout.py'])
    base = ROOT/'src/config_merged.json'
    overrides = json.loads((ROOT/'layout/placement/flow_overrides.json').read_text())
    config = json.loads(base.read_text())
    config.update(overrides)
    config_path = out/'config.json'
    config_path.write_text(json.dumps(config, indent=2)+'\n')
    floorplan = flow('floorplan', base, '--to', 'Odb.AddRoutingObstructions')
    run('plan', [ROOT/'tools/layout', 'openroad', '-python', '-exit', 'scripts/plan_measurement_cells.py',
                 '--state', state_at(floorplan, 'odb-addroutingobstructions'), '--out', out/'placement'])
    placed = flow('placed', base, '--with-initial-state', out/'placement/state.json',
                  '--from', 'OpenROAD.GlobalPlacementSkipIO', '--to', 'OpenROAD.STAMidPNR')
    cts = flow('cts', config_path, '--with-initial-state', state_at(placed, 'openroad-stamidpnr'),
               '--from', 'OpenROAD.RepairDesignPostGPL', '--to', 'OpenROAD.ResizerTimingPostCTS')
    run('drive_eco', [ROOT/'tools/layout', 'openroad', '-python', '-exit', 'scripts/repair_routed_loads.py',
                      '--state', state_at(cts, 'openroad-resizertimingpostcts'), '--out', out/'drive_eco'])
    run('refine_fine', [ROOT/'tools/layout', 'openroad', '-python', '-exit', 'scripts/refine_fine_placement.py',
                        '--state', out/'drive_eco/state.json', '--plan', out/'placement/placement.json',
                        '--out', out/'fine_refined'])
    routed = flow('routed', config_path, '--with-initial-state', out/'fine_refined/state.json',
                  '--from', 'OpenROAD.DetailedPlacement', '--skip', 'OpenROAD.CTS',
                  '--skip', 'OpenROAD.ResizerTimingPostCTS', '--save-views-to', out/'views')
    final_state = state_at(routed, 'misc-reportmanufacturability')
    delivery = json.loads(final_state.read_text())
    final_lef = out/'views/lef/tt_um_daiyan_elisa_tdc.interface.lef'
    run('finish_lef', [ROOT/'tools/layout', 'python3', 'scripts/finish_top_lef.py',
                       '--gds', delivery['gds'], '--lef', delivery['lef'], '--out', final_lef])
    delivery['lef'] = str(final_lef)
    (out/'delivery_state.json').write_text(json.dumps(delivery, indent=2)+'\n')
    run('odb_audit', [ROOT/'tools/layout', 'openroad', '-python', '-exit', 'scripts/check_routed_odb.py',
                     '--state', final_state, '--plan', out/'fine_refined/placement.json', '--out', out/'odb_audit.json'])
    metrics = json.loads(final_state.read_text())['metrics']
    for key in ('magic__drc_error__count', 'design__lvs_error__count', 'route__antenna_violation__count',
                'design__max_slew_violation__count', 'design__max_cap_violation__count'):
        assert metrics[key] == 0, (key, metrics[key])
    for key in ('timing__setup__ws', 'timing__hold__ws'):
        assert metrics[key] >= 0, (key, metrics[key])
    (out/'result.json').write_text(json.dumps(dict(status='ROUTED', state=str(out/'delivery_state.json'),
        scope='Route/STA/Magic/LVS complete; independently check KLayout and routed electrical behavior'), indent=2)+'\n')
    print(f'Routed state: {out / "delivery_state.json"}', flush=True)


if __name__ == '__main__':
    main()
