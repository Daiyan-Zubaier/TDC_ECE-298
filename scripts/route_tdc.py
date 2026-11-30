#!/usr/bin/env python3
"""Reproduce the constrained top-level route in a fresh run directory.

Every command and subprocess log is retained. Does not overwrite user layout,
submit GDS, or replace the separate routed electrical/geometry verification.
"""
import argparse
from datetime import datetime
import hashlib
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
    ap.add_argument('--resume-from-cts', metavar='TAG',
                    help='Reuse TAG_cts and its saved placement/config in a fresh --tag run')
    ap.add_argument('--finish-only', action='store_true',
                    help='Finish LEF/audits for the completed routed stage of --tag; do not reroute')
    a = ap.parse_args()
    if a.finish_only and a.resume_from_cts:
        ap.error('--finish-only cannot be combined with --resume-from-cts')
    if not a.tag.replace('_', '').isalnum() or a.jobs < 1:
        ap.error('Use a tag containing letters, digits and underscores, and positive --jobs')
    if a.resume_from_cts:
        if not a.resume_from_cts.replace('_', '').isalnum() or a.resume_from_cts == a.tag:
            ap.error('--resume-from-cts must name a different existing run tag')
        previous = ROOT / 'build/routed_tdc' / a.resume_from_cts
        cts = ROOT / 'src/runs' / (a.resume_from_cts + '_cts')
        checkpoints = list(cts.glob('*-openroad-resizertimingpostcts/state_out.json'))
        if (len(checkpoints) != 1 or not (previous/'config.json').is_file()
                or not (previous/'placement/placement.json').is_file()):
            ap.error('Resume requires a completed CTS checkpoint, saved config and placement plan')
    out = ROOT / 'build/routed_tdc' / a.tag
    if a.finish_only:
        routed = ROOT/'src/runs'/(a.tag + '_routed')
        if not out.is_dir() or not (out/'fine_refined/placement.json').is_file():
            ap.error('--finish-only requires the existing run and its fine placement plan')
        if len(list(routed.glob('*-misc-reportmanufacturability/state_out.json'))) != 1:
            ap.error('--finish-only requires a completed routed checkpoint')
    else:
        if out.exists():
            ap.error(f'Run directory already exists: {out}. Use a fresh --tag, --resume-from-cts, or --finish-only.')
        out.mkdir(parents=True, exist_ok=False)
    data = Path(os.environ.get('TDC_TOOLS_HOME', Path.home()/'.local/share/tdc-tools'))
    librelane = shutil.which('librelane') or str(data/'venv/bin/librelane')
    commands = (json.loads((out/'commands.json').read_text())
                if a.finish_only and (out/'commands.json').is_file() else [])
    def run(name, command):
        commands.append(dict(name=name, cwd=str(ROOT), command=list(map(str, command))))
        (out/'commands.json').write_text(json.dumps(commands, indent=2)+'\n')
        log_path = out/(name+'.log')
        attempt = 1
        while log_path.exists():
            log_path = out/f'{name}.retry{attempt}.log'
            attempt += 1
        print(f'Running {name}; log: {log_path}', flush=True)
        with log_path.open('w') as log:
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
    if not a.finish_only:
        if a.resume_from_cts:
            config_path = out/'config.json'
            shutil.copy2(previous/'config.json', config_path)
            (out/'placement').mkdir()
            shutil.copy2(previous/'placement/placement.json', out/'placement/placement.json')
            (out/'resume.json').write_text(json.dumps(dict(
                source_tag=a.resume_from_cts, cts_state=str(checkpoints[0]),
                placement=str(previous/'placement/placement.json'),
                config=str(previous/'config.json')), indent=2)+'\n')
            print(f'Resuming from CTS: {checkpoints[0]}', flush=True)
        else:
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
    final_lef = out/'views/lef/tt_um_tdc.interface.lef'
    if a.finish_only and final_lef.exists():
        # Reuse only an output verified against these exact route artifacts.
        check = json.loads(final_lef.with_suffix('.lef_check.json').read_text())
        assert check['status'] == 'PASS'
        for key, path in (('gds_sha256', delivery['gds']),
                          ('source_lef_sha256', delivery['lef']),
                          ('final_lef_sha256', final_lef)):
            assert check[key] == hashlib.sha256(Path(path).read_bytes()).hexdigest(), (
                'Existing finished LEF is stale; preserve it before regenerating', path)
        print(f'Reusing verified LEF: {final_lef}', flush=True)
    else:
        run('finish_lef', [ROOT/'tools/layout', 'python3', 'scripts/finish_top_lef.py',
                           '--gds', delivery['gds'], '--lef', delivery['lef'], '--out', final_lef])
    delivery['lef'] = str(final_lef)
    (out/'delivery_state.json').write_text(json.dumps(delivery, indent=2)+'\n')
    run('odb_audit', [ROOT/'tools/layout', 'openroad', '-python', '-exit', 'scripts/check_routed_odb.py',
                     '--state', final_state, '--plan', out/'fine_refined/placement.json', '--out', out/'odb_audit.json'])
    metrics = json.loads(final_state.read_text())['metrics']
    failures = {}
    for key in ('magic__drc_error__count', 'design__lvs_error__count', 'route__antenna_violation__count',
                'design__max_slew_violation__count', 'design__max_cap_violation__count'):
        if metrics[key] != 0:
            failures[key] = metrics[key]
    for key in ('timing__setup__ws', 'timing__hold__ws'):
        if metrics[key] < 0:
            failures[key] = metrics[key]
    (out/'result.json').write_text(json.dumps(dict(
        status='FAILED_CHECKS' if failures else 'ROUTED',
        state=str(out/'delivery_state.json'), failures=failures,
        scope='Route/STA/Magic/LVS checks; independently check KLayout and routed electrical behavior'),
        indent=2)+'\n')
    if failures:
        raise SystemExit(f'Route completed but checks failed: {failures}. See {out / "result.json"}')
    print(f'Routed state: {out / "delivery_state.json"}', flush=True)


if __name__ == '__main__':
    main()
