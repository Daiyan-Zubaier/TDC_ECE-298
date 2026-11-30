#!/usr/bin/env python3
"""Render the current illustrated documentation from saved verification evidence."""

if __name__ == "__main__":
    raise SystemExit("Historical workflow retained for provenance. Use make help and docs/workflow.md for the authoritative Verilog workflow.")

from pathlib import Path
import base64
import hashlib
import json
import os
import re
import subprocess
import zipfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Patch, Rectangle
from markdown_it import MarkdownIt
import numpy as np
from presentation_figures import extra_figures

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'reports'
W = OUT/'walkthrough'
CHAR = ROOT/'build/characterization'
COLORS = {'ff': '#3379a1', 'typical': '#218069', 'ss': '#bd643e'}


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(fig, name):
    fig.savefig(W/name, dpi=170, bbox_inches='tight')
    plt.close(fig)


def placement(record):
    checkpoint = ROOT/record['placement']['checkpoint']
    text = (checkpoint/'tt_um_daiyan_elisa_tdc.def').read_text()
    units = int(re.search(r'UNITS DISTANCE MICRONS (\d+)', text)[1])
    pdk = Path(os.environ.get('PDK_ROOT', str(Path.home()/'.local/share/tdc-tools/pdk')))/'gf180mcuD'
    lef = (pdk/'libs.ref/gf180mcu_fd_sc_mcu7t5v0/lef/gf180mcu_fd_sc_mcu7t5v0.lef').read_text()
    lef += (ROOT/'layout/tdc_vcd/tdc_vcd.lef').read_text()
    sizes = {n: (float(w), float(h)) for n, w, h in re.findall(r'MACRO (\S+).*?SIZE ([\d.]+) BY ([\d.]+)', lef, re.S)}
    components = re.search(r'COMPONENTS \d+ ;(.*?)END COMPONENTS', text, re.S)[1]
    colors = {'Digital / physical cells': '#c6ccd2', 'STOP endpoint': '#bd643e', 'Vernier chain': '#7d519b', 'Supply-island reservation': '#218069'}
    groups = {key: [] for key in colors}
    for name, cell, x, y in re.findall(r'- (\S+) (\S+)[^;]*?\+ (?:PLACED|FIXED) \( (\d+) (\d+) \)', components):
        if cell not in sizes:
            continue
        group = next((group for prefix, group in [('stop_endpoint/', 'STOP endpoint'), ('demo_vernier/', 'Vernier chain'), ('stimulus', 'Supply-island reservation')] if name.startswith(prefix)), 'Digital / physical cells')
        groups[group].append(Rectangle((int(x)/units, int(y)/units), *sizes[cell]))
    assert len(groups['STOP endpoint']) == 54 and len(groups['Vernier chain']) == 27
    fig, ax = plt.subplots(figsize=(8, 7), layout='constrained')
    for group, color in colors.items():
        ax.add_collection(PatchCollection(groups[group], facecolor=color, edgecolor='white', linewidth=.15))
    ax.text(50, 260, 'VCD\nreservation', ha='center', va='center', fontsize=8, color='white')
    ax.set(xlim=(0, 346.64), ylim=(0, 325.36), xlabel='µm', ylabel='µm', aspect='equal',
           title=f"Raw four-bit TDC · actual placement / CTS\n{record['placement']['instances']:,} instances · {record['placement']['utilization_percent']:.2f}% utilization · unrouted")
    ax.legend(handles=[Patch(color=c, label=g) for g, c in colors.items()], loc='upper center', bbox_to_anchor=(.5, -.10), ncol=2, frameon=False)
    fig.savefig(OUT/'placement.png', dpi=170, bbox_inches='tight')
    plt.close(fig)


def measurement_figures():
    coefficients = read(CHAR/'cm_coefficients.json')
    demo = read(CHAR/'internal_demo.json')
    replay = read(CHAR/'raw_replay.json')
    endpoints = read(CHAR/'cm_endpoint_sweeps.json') + read(CHAR/'cm_endpoint_boundaries.json')
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
    for corner, color in COLORS.items():
        points = sorted((p for p in demo if p['corner'] == corner), key=lambda p: p['control_v'])
        axes[0].semilogy([p['control_v'] for p in points], [p['delay_ps'] for p in points], 'o-', color=color, label=corner)
        axes[1].plot([p['control_v'] for p in points], [p['code'] for p in points], 'o-', color=color, label=corner)
    axes[0].set(xlabel='VCTRL (V)', ylabel='Loaded rising-edge delay (ps)', title='Two delay cells + restoring buffer')
    axes[0].legend(frameon=False)
    axes[1].set(xlabel='VCTRL (V)', ylabel='Raw fine code', yticks=range(10), title='0–8 valid; 9 indicates overflow')
    axes[1].axhspan(8.5, 9.5, color='#c94b4422')
    fig.suptitle('Unchanged internal demo · 20 prelayout transistor samples · ideal control supply')
    save(fig, '05_bias_sweep.png')
    data = np.loadtxt(CHAR/'demo_typical_2p80.dat', skiprows=1)
    time = data[:, 0]*1e9
    fig, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=True, layout='constrained')
    axes[0].plot(time, data[:, 1], label='Launch → slow line')
    axes[0].plot(time, data[:, 2], label='Delayed → fast line')
    axes[0].set(ylabel='Voltage (V)', title='TT, 3.3 V, 25 °C, VCTRL=2.8 V: approximately 943 ps')
    axes[0].legend(frameon=False)
    for i in range(9):
        axes[1].plot(time, i+data[:, 3+i]/3.3*.7, color=plt.cm.viridis(i/9))
    axes[1].set(yticks=np.arange(9)+.35, yticklabels=[f'q[{i}]' for i in range(9)], ylabel='Offset traces', title='Settled physical order 000000111 → fine bin 6')
    axes[2].plot(time, -data[:, 12]*1e6, label='Core supply current')
    axes[2].plot(time, -data[:, 13]*1e6, label='VCTRL supply current')
    axes[2].set(xlabel='Time (ns)', ylabel='Current (µA)', xlim=(4.5, 11))
    axes[2].legend(frameon=False)
    save(fig, '06_demo_waveforms.png')
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout='constrained')
    for i, (corner, color) in enumerate(COLORS.items()):
        scale = coefficients[corner]['medium_ps']/1000
        axes[0].bar(i, scale, color=color)
        axes[0].text(i, scale+.06, f'{scale:.3f} ns', ha='center')
        errors = [p['error_ps']/1000 for p in replay if p['corner'] == corner and not p['invalid']]
        axes[1].scatter([i]*len(errors), errors, s=12, alpha=.25, color=color)
    axes[0].set(xticks=range(3), xticklabels=['FF', 'TT', 'SS'], ylim=(0, 4.8), ylabel='Linear medium scale (ns)', title='Two delay cells per sampled region')
    axes[1].set(xticks=range(3), xticklabels=['FF', 'TT', 'SS'], ylabel='Host estimate − constructed interval (ns)', title=f'{len(replay)} host-side raw endpoint replays')
    axes[1].axhline(0, color='#555', lw=.7)
    fig.suptitle('External calibration · sparse prelayout samples · no on-chip time arithmetic')
    save(fig, '07_cm_resolution.png')
    return extra_figures(endpoints, replay, demo)


def configuration_audit():
    baseline = subprocess.check_output(['git', 'show', 'HEAD:src/config.json'], cwd=ROOT, text=True)
    current = (ROOT/'src/config.json').read_text()
    old, new = json.loads(baseline), json.loads(current)
    old.pop('//', None)
    new.pop('//', None)
    changes = {k: {'original': old.get(k), 'current': new.get(k)} for k in sorted(old.keys() | new.keys()) if old.get(k) != new.get(k)}
    marker = '!!! DO NOT CHANGE ANYTHING BELOW THIS POINT !!!'
    assert marker in current and marker in baseline
    protected_equal = current.split(marker, 1)[1] == baseline.split(marker, 1)[1]
    assert protected_equal, 'Template-protected configuration section changed'
    data = dict(comparison='Current source settings versus repository HEAD template', changes=changes,
                protected_section_unchanged=protected_equal, source_sha256=digest(ROOT/'src/config.json'))
    (OUT/'data/configuration_audit.json').write_text(json.dumps(data, indent=2)+'\n')


def build_documentation(record):
    W.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    placement(record)
    presentation = measurement_figures()
    configuration_audit()
    documents = ('simulation_walkthrough.md', 'simulation_supplement.md', 'schematic_checks.md', 'architecture_changes.md', 'validation.md')
    guide = '\n\n'.join((ROOT/'docs'/name).read_text() for name in documents)
    figures = []
    for link in dict.fromkeys(re.findall(r'!\[[^\]]*\]\(([^)]+)\)', guide)):
        path = (ROOT/'docs'/link).resolve()
        kind = ('Actual Xschem schematic/waveform screenshot' if 'xschem' in path.name else
                'Placement/CTS DEF visualization; unrouted' if path.name == 'placement.png' else
                'Plot of saved transistor/endpoint/host-conversion data; scope in caption')
        figures.append(dict(path=str(path.relative_to(ROOT)), sha256=digest(path), kind=kind))
    (W/'figures.json').write_text(json.dumps(dict(architecture=record['architecture'], figure_count=len(figures), figures=figures), indent=2)+'\n')
    inputs = {str(p.relative_to(ROOT)): digest(p) for p in (OUT/'data').glob('*.json')}
    provenance = dict(architecture=record['architecture'], checkpoint=record['placement']['checkpoint'],
                      source_sha256=record['source_sha256'], document_sha256={name: digest(ROOT/'docs'/name) for name in documents},
                      data_sha256=inputs, presentation=presentation,
                      note='Report generation reuses existing verification. Source hashes are report-time hashes, not a claim that all checks were rerun. The unchanged internal-demo sweep is retained; endpoint data and raw host replay are for the four-bit revision.')
    (W/'provenance.json').write_text(json.dumps(provenance, indent=2)+'\n')
    rendered = MarkdownIt('commonmark', {'html': False}).enable('table').render(guide)
    def embed(match):
        path = (ROOT/'docs'/match[1]).resolve()
        return 'src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'"'
    rendered = re.sub(r'src="([^\"]+\.png)"', embed, rendered)
    def rebase(match):
        target = match[1]
        if re.match(r'(?:[a-z]+:|#|/)', target):
            return match[0]
        return 'href="'+os.path.relpath(ROOT/'docs'/target, W)+'"'
    rendered = re.sub(r'href="([^\"]+)"', rebase, rendered)
    style = 'body{max-width:1100px;margin:40px auto;padding:0 22px;font:17px/1.6 system-ui;color:#20303c;background:#fafcfd}h1,h2{line-height:1.2}h1{margin-top:60px}h2{margin-top:40px}img{max-width:100%;height:auto}table{border-collapse:collapse;display:block;overflow:auto}td,th{padding:8px;border:1px solid #ccd4dc}pre{white-space:pre-wrap;background:#eaf0f4;padding:18px}a{color:#17668a}'
    (W/'walkthrough.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>GF180 raw four-bit TDC — current architecture and validation</title><style>'+style+'</style></head><body>'+rendered+'</body></html>')
    bundle = {p for folder in ('docs', 'reports') for p in (ROOT/folder).rglob('*') if p.is_file() and p.suffix != '.zip'}
    for folder in ('src', 'schem', 'scripts', 'test', 'tools', 'layout/tdc_vcd'):
        bundle.update(p for p in (ROOT/folder).iterdir() if p.is_file() and (p.suffix in ('.v', '.sdc', '.py', '.sh', '.sch', '.sym', '.md', '.lef', '.lib', '.cfg') or p.name in ('Makefile', 'config.json', 'xschemrc', 'Dockerfile', 'setup.sh', 'run', 'layout-start', 'requirements.txt', 'spiceinit')))
    bundle.update(ROOT/name for name in ('README.md', 'Makefile', 'info.yaml'))
    with zipfile.ZipFile(OUT/'tdc_simulation_report.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(bundle):
            if '__pycache__' not in path.parts and path.name != 'gate_level_netlist.v':
                archive.write(path, path.relative_to(ROOT))
    print(f'Rebuilt {len(figures)} current figures/screenshots, self-contained HTML and review ZIP.')
