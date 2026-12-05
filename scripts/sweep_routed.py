#!/usr/bin/env python3
"""Post-layout sweeps on the routed TDC: PVT corners, STOP phase, capture aperture, VCTRL.

Built on simulate_routed.py: the same routed deck (extracted interconnect RC,
transistor cells, VCTRL device/RC PEX) driven by the same benches.system()
stimulus. Unlike simulate_routed.py nothing is asserted. Every point is
simulated, decoded with three-valued logic (0/1/X) and recorded; deviations
from the expected protocol become entries in that point's `failures` list and
the run continues.

Sweeps
  pvt       TT 3.3 V/25 C, FF 3.6 V/-40 C, SS 3.0 V/125 C; external, fine and
            timeout shots. Logic stimuli are rescaled to the corner VDD; VCTRL
            is scaled by VDD/3.3 unless --vctrl-scaling fixed.
  phase     Coarse/medium mode, STOP swept across one 20 ns reference period.
  aperture  Coarse/medium mode, STOP within +/-500 ps of a capture clock edge:
            slipped captures, ERROR flags, mid-rail (metastable) levels and
            capture flip-flop clock-to-Q.
  vctrl     Fine mode, VCTRL 2.4 to 3.6 V, to find where the Vernier saturates.

Points that already finished with an identical deck are re-analysed, not
re-simulated, so an interrupted run can simply be restarted.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import fnmatch
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
import traceback

import numpy as np

from benches import FINE_STAGES, conditions, prepare_models, system
from project import ROOT, digest, executable, pdk_root

NOMINAL_VDD = 3.3
CORNERS = {  # sweep label: (PDK model corner, VDD, temperature in C)
    'tt': ('typical', 3.3, 25),
    'ff': ('ff', 3.6, -40),
    'ss': ('ss', 3.0, 125),
}
PERIOD = 20.0  # ns; benches.system clock rises at 10 + 20k ns
START = 610.0  # ns; START edge accepted by benches.system
LOW, HIGH = 0.2, 0.8  # fractions of VDD; same logic thresholds as simulate.logic
ERRORS = (r'(?im)(^error|fatal|timestep too small|simulation\(s\) aborted|measure.*failed'
          r'|unknown subckt|unknown model|no such vector)')
VOLTAGE_3V3 = re.compile(r'(?<![\w.])3\.3(?![\w.])')


def rel(path):
    path = Path(path).resolve()
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


# ---------------------------------------------------------------- points

def sweep_points(a):
    pts = []

    def add(sweep, label, corner='tt', **kw):
        kw.setdefault('timeout', False)
        pts.append(dict(sweep=sweep, name=f'{sweep}_{label}', corner=corner, **kw))

    for c in CORNERS:
        add('pvt', f'{c}_external', c, case='external', mode=0, interval=a.interval,
            vctrl_nominal=a.coarse_vctrl)
        add('pvt', f'{c}_fine', c, case='fine', mode=1, interval=a.interval,
            vctrl_nominal=a.fine_vctrl)
        add('pvt', f'{c}_timeout', c, case='timeout', mode=0, interval=a.interval,
            vctrl_nominal=a.coarse_vctrl, timeout=True)
    # Mid-step samples so no phase point lands exactly on a clock edge.
    for k in range(round(PERIOD / a.phase_step)):
        interval = round(a.phase_start + (k + 0.5) * a.phase_step, 6)
        add('phase', f'{interval:07.3f}ns'.replace('.', 'p'), mode=0, interval=interval,
            vctrl_nominal=a.coarse_vctrl)
    n = round(a.aperture_span / a.aperture_step)
    for k in range(-n, n + 1):
        offset = round(k * a.aperture_step, 6)
        label = ('m' if offset < 0 else 'p') + f'{abs(round(offset * 1000)):03d}ps'
        add('aperture', label, mode=0, interval=round(a.aperture_center + offset, 6),
            offset_ps=round(offset * 1000, 3), vctrl_nominal=a.coarse_vctrl)
    for k in range(round((a.vctrl_max - a.vctrl_min) / a.vctrl_step) + 1):
        v = round(a.vctrl_min + k * a.vctrl_step, 6)
        add('vctrl', f'{v:.2f}V'.replace('.', 'p'), mode=1, interval=a.interval,
            vctrl_nominal=v)
    for p in pts:
        model, vdd, temp = CORNERS[p['corner']]
        p.update(model=model, vdd=vdd, temp_c=temp)
        scale = vdd / NOMINAL_VDD if a.vctrl_scaling == 'ratio' else 1.0
        p['vctrl'] = round(p['vctrl_nominal'] * scale, 6)
    return pts


# ---------------------------------------------------------------- netlist / deck

def load_netlist(circuit, export):
    text = circuit.read_text()
    joined = re.sub(r'\n\+', ' ', text)
    header = re.search(r'(?im)^\.subckt\s+tt_um_tdc_routed\s+([^\n]+)', joined)
    if not header:
        raise SystemExit(f'{circuit}: no .subckt tt_um_tdc_routed')
    probes = json.loads(export.read_text())['probe_nodes']
    observe = {f'v(xdut.{k.lower()})': f'v(xdut.{v.lower()})' for k, v in probes.items()}
    fine = sum(bool(re.fullmatch(r'demo_fine_\d+', k)) for k in probes)
    return dict(text=text, ports=header[1].split(), observe=observe, fine_stages=fine,
                circuit_sha256=digest(circuit), export_sha256=digest(export),
                circuit=rel(circuit), export=rel(export))


def build(p, net):
    """benches.system() at this point's conditions, rendered as a routed deck."""
    b = system(mode=p['mode'], interval=p['interval'], bias=p['vctrl'], name=p['name'],
               timeout=p['timeout'])
    conditions(b, p['model'], p['vdd'], p['temp_c'])
    scaled = []
    for line in b.lines:
        # Every logic stimulus is written as 0/3.3 V; VCTRL is set explicitly.
        scaled.append(line if line.startswith('Vctrl ') else
                      VOLTAGE_3V3.sub(f"{p['vdd']:g}", line))
    b.lines = scaled
    b.graphs.append(('Capture diagnostics',
                     ['v(xdut.stop_captured_raw)', 'v(xdut.xcontroller.stop_bad)']
                     + [f'v(xdut.stop_coarse_{i})' for i in range(4)]))
    # Keep only internal vectors the routed netlist actually exposes (a bench
    # written for more Vernier stages than were routed would otherwise abort).
    dropped = []

    def keep(v):
        inside = re.fullmatch(r'v\(xdut\.(.+)\)', v, flags=re.IGNORECASE)
        ok = not inside or v.lower() in net['observe']
        if not ok:
            dropped.append(v)
        return ok
    b.graphs = [(title, [v for v in vectors if keep(v)]) for title, vectors in b.graphs]
    nets = b.instances[0][2]
    pins = [nets[port] for port in net['ports']]
    deck = ('Full routed TDC sweep: interconnect RC + transistor cells + VCTRL PEX\n'
            '.option klu noinit method=gear maxord=2\n'
            '.include pdk_models.spice\n'
            f'.lib "{pdk_root()}/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" diode_{b.corner}\n'
            + net['text'] + '\n' + b.body(include=False)
            + 'Xdut ' + ' '.join(pins) + ' tt_um_tdc_routed\n'
            + b.simulation() + '.end\n')
    deck = re.sub(r'v\([^)]+\)', lambda m: net['observe'].get(m[0].lower(), m[0]), deck,
                  flags=re.IGNORECASE)
    return b, deck, sorted(set(dropped))


# ---------------------------------------------------------------- waveform helpers

def level(v, vdd):
    if v is None or not np.isfinite(v) or LOW * vdd <= v <= HIGH * vdd:
        return 'X'
    return '1' if v > vdd / 2 else '0'


def word(levels):
    return None if 'X' in levels else sum(int(c) << i for i, c in enumerate(levels))


def crossing(t, y, threshold, after=0.0, rising=True):
    above = y >= threshold if rising else y <= threshold
    idx = np.nonzero(~above[:-1] & above[1:] & (t[1:] >= after))[0]
    if not len(idx):
        return None
    i = idx[0]
    return float(t[i] + (threshold - y[i]) * (t[i + 1] - t[i]) / (y[i + 1] - y[i]))


def rising_edges(t, y, threshold):
    i = np.nonzero((y[:-1] < threshold) & (y[1:] >= threshold))[0]
    return list(t[i] + (threshold - y[i]) * (t[i + 1] - t[i]) / (y[i + 1] - y[i]))


class Table:
    def __init__(self, path, observe):
        with path.open() as f:
            self.columns = f.readline().lower().split()
        self.data = np.loadtxt(path, skiprows=1)
        self.t = self.data[:, 0] * 1e9  # ns
        self.observe = observe

    def series(self, vector):
        name = self.observe.get(vector.lower(), vector.lower())
        return self.data[:, self.columns.index(name)] if name in self.columns else None

    def at(self, vector, ns):
        y = self.series(vector)
        return None if y is None else float(np.interp(ns, self.t, y))

    def cross(self, vector, threshold, after=0.0, rising=True):
        y = self.series(vector)
        return None if y is None else crossing(self.t, y, threshold, after, rising)


# ---------------------------------------------------------------- analysis

def analyze(p, b, deck, values, table, fine_n, a):
    vdd = p['vdd']
    failures, notes = [], []

    def fail(category, message):
        failures.append(dict(category=category, message=message))

    checks = []
    for check in b.checks:
        levels = ''.join(level(values.get(f"{check['name']}_{i}"), vdd)
                         for i in range(check['width']))
        actual = word(levels)
        checks.append(dict(check, levels=levels, actual=actual, ok=actual == check['expected']))
        if actual != check['expected']:
            fail('protocol', f"{check['name']}: expected {check['expected']}, got levels {levels[::-1]} (MSB first)")

    shot = {}
    raw_lv = ''.join(level(values.get(f'raw0_{i}'), vdd) for i in range(8))
    status_lv = ''.join(level(values.get(f'status0_{i}'), vdd) for i in range(3))
    held_lv = ''.join(level(values.get(f'held0_{i}'), vdd) for i in range(8))
    raw, flags, held = word(raw_lv), word(status_lv), word(held_lv)
    shot.update(raw=raw, raw_hex=None if raw is None else f'0x{raw:02X}', flags=flags,
                raw_levels_msb_first=raw_lv[::-1], status_levels_msb_first=status_lv[::-1],
                held_levels_msb_first=held_lv[::-1],
                done=status_lv[0], busy=status_lv[1], error=status_lv[2])
    metastable = [f'uo_out_{i}@raw' for i, c in enumerate(raw_lv) if c == 'X']
    metastable += [f'uio_out_{i}@status' for i, c in enumerate(status_lv) if c == 'X']
    metastable += [f'uo_out_{i}@held' for i, c in enumerate(held_lv) if c == 'X']

    sample_ns = float(re.search(r'(?im)^\.meas tran raw0_0 FIND v\(uo_out_0\) AT=([\d.]+)n', deck)[1])
    shot['sample_ns'] = sample_ns
    origin = START
    before = level(table.at('v(xdut.start_launched)', origin - 30), vdd)
    active = ''.join(level(table.at(v, origin + 40), vdd)
                     for v in ('v(uio_out_0)', 'v(uio_out_1)', 'v(xdut.start_launched)'))
    shot.update(rearmed=before == '0', handshake=active)
    if before != '0':
        fail('protocol', f'start_launched not low before START (level {before})')
    if active != '011':
        fail('protocol', f'no fresh launch / BUSY handshake at START+40 ns: DONE,BUSY,launched = {active}')
    if status_lv[:2] != '10':
        fail('protocol', f'DONE/BUSY at sample = {status_lv[0]}/{status_lv[1]} (expected 1/0)')
    if raw is None or held is None or raw_lv != held_lv:
        fail('unstable_result', f'raw {raw_lv[::-1]} at {sample_ns:g} ns vs {held_lv[::-1]} 50 ns later')

    error = status_lv[2]
    expect_error = None
    if p['mode'] == 0:
        bits_lv = ''.join(level(table.at(f'v(xdut.stop_medium_{i})', sample_ns), vdd) for i in range(16))
        shot['medium_levels'] = bits_lv
        unclocked = error == '1'  # rejected shots may never clock the medium snapshot
        if 'X' not in bits_lv:
            bits = [int(c) for c in bits_lv]
            shot['medium_snapshot_code'] = sum(bits) % 16
            shot['medium_bubble'] = bits != sorted(bits, reverse=True)
            shot['medium_overflow'] = sum(bits) == 16
        elif not unclocked:
            metastable += [f'stop_medium_{i}' for i, c in enumerate(bits_lv) if c == 'X']
        expect_error = p['timeout'] or p['interval'] >= 300
        if raw is not None:
            shot.update(coarse=raw >> 4, medium_code=raw & 15)
        if not p['timeout']:
            shot['expected_coarse'] = int(p['interval'] // PERIOD) + 1
    else:
        bits_lv = ''.join(level(table.at(f'v(xdut.demo_fine_{i})', sample_ns), vdd) for i in range(fine_n))
        shot['fine_levels'] = bits_lv
        metastable += [f'demo_fine_{i}' for i, c in enumerate(bits_lv) if c == 'X']
        if 'X' not in bits_lv:
            bits = [int(c) for c in bits_lv]
            code = fine_n - sum(bits)
            bubble = bits != sorted(bits)
            state = ('bubble' if bubble else 'no_catch_up' if code == fine_n
                     else 'caught_at_first_tap' if code == 0 else 'in_range')
            shot.update(fine_code=code, fine_bubble=bubble, fine_state=state)
            expect_error = bubble or code == fine_n
            if state != 'in_range':
                if p['sweep'] == 'vctrl':
                    notes.append(f'Vernier {state} (code {code} of {fine_n})')
                else:
                    fail('fine_saturated', f'Vernier {state}: code {code} of {fine_n}, bits {bits_lv}')
    shot['metastable_nodes'] = metastable
    if metastable:
        fail('metastable', 'mid-rail levels (between 20% and 80% VDD): ' + ', '.join(metastable))

    shot['expected_error'] = expect_error
    if expect_error is not None and error != 'X' and bool(int(error)) != bool(expect_error):
        fail('error_flag', f"ERROR={error}, expected {int(bool(expect_error))}")
    if error == '1' and raw not in (None, 0):
        fail('protocol', f'error shot changed the held result to {shot["raw_hex"]} (expected 0x00)')
    if error == '0' and raw is not None:
        if p['mode'] == 1 and shot.get('fine_code') is not None and raw != shot['fine_code']:
            fail('encoding', f"raw {raw} != fine snapshot code {shot['fine_code']}")
        if p['mode'] == 0:
            if shot.get('medium_snapshot_code') is not None and raw & 15 != shot['medium_snapshot_code']:
                fail('encoding', f"medium field {raw & 15} != snapshot code {shot['medium_snapshot_code']}")
            if shot.get('medium_bubble'):
                fail('encoding', f'medium snapshot bubble {bits_lv}')
            if 'expected_coarse' in shot:
                shot['coarse_slip'] = shot['coarse'] - shot['expected_coarse']
                if shot['coarse_slip']:
                    fail('slipped_capture', f"coarse {shot['coarse']} vs {shot['expected_coarse']} "
                         f"for STOP {p['interval']:g} ns after START ({shot['coarse_slip']:+d} cycle)")

    # Timing taken from the saved waveforms.
    half = vdd / 2
    timing = {}
    if p['mode'] == 0 and not p['timeout']:
        t_stop = table.cross('v(ui_in_1)', half, after=START - 20)
        t_launch = t_stop and table.cross('v(xdut.stop_launched)', half, after=t_stop - 1)
        node = 'v(xdut.stop_captured_raw)' if table.series('v(xdut.stop_captured_raw)') is not None \
            else 'v(xdut.stop_captured)'
        t_cap = t_launch and table.cross(node, half, after=t_launch - 1)
        timing.update(stop_ns=t_stop, launched_ns=t_launch, captured_ns=t_cap, captured_node=node)
        if t_cap:
            edges = [e for e in rising_edges(table.t, table.series('v(clk)'), half) if e <= t_cap]
            if edges:
                edge = edges[-1]
                lo = table.cross(node, LOW * vdd, after=edge)
                hi = table.cross(node, HIGH * vdd, after=edge)
                timing.update(
                    capture_edge_ns=edge,
                    capture_cycle=round((edge - START) / PERIOD),
                    stop_to_edge_ns=edge - t_stop,
                    launched_to_edge_ns=edge - t_launch,
                    clk_to_q_ns=t_cap - edge,
                    captured_transition_ns=(hi - lo) if lo is not None and hi is not None else None)
    elif p['mode'] == 1:
        t_l = table.cross('v(xdut.demo_launch)', half, after=START - 20)
        t_d = t_l and table.cross('v(xdut.demo_delayed)', half, after=t_l - 5)
        timing.update(demo_launch_ns=t_l, demo_delayed_ns=t_d,
                      vernier_input_offset_ns=(t_d - t_l) if t_l and t_d else None)
    shot['timing'] = timing
    return checks, shot, failures, notes


# ---------------------------------------------------------------- one point

def run_point(p, net, a):
    directory = a.out / p['sweep'] / p['name']
    directory.mkdir(parents=True, exist_ok=True)
    result_path = directory / 'result.json'
    started = time.monotonic()
    record = dict(name=p['name'], sweep=p['sweep'], point=p, status='RUNNING',
                  circuit=net['circuit'], circuit_sha256=net['circuit_sha256'],
                  export=net['export'], export_sha256=net['export_sha256'])
    try:
        b, deck, dropped = build(p, net)
        sha = hashlib.sha256(deck.encode()).hexdigest()
        logpath, dat = directory / f'{b.name}.log', directory / f'{b.name}.dat'
        previous = json.loads(result_path.read_text()) if result_path.exists() else {}
        reuse = (not a.rerun and previous.get('deck_sha256') == sha
                 and previous.get('status') == 'COMPLETE' and logpath.exists() and dat.exists())
        record.update(deck_sha256=sha, dropped_vectors=dropped, max_step_ns=b.step,
                      stimulus=[line for line in b.lines if not line.startswith('Vzero_')],
                      cached_simulation=reuse)
        if not reuse:
            prepare_models(directory, b.corner)
            (directory / f'{b.name}.spice').write_text(deck)
            result_path.write_text(json.dumps(record, indent=2) + '\n')
            print(f"START {p['name']}", flush=True)
            with (directory / 'console.log').open('w') as console:
                rc = subprocess.run([executable('ngspice'), '-b', '-o', str(logpath),
                                     str(directory / f'{b.name}.spice')],
                                    cwd=directory, stdout=console, stderr=subprocess.STDOUT).returncode
            record['ngspice_returncode'] = rc
            record['sim_elapsed_s'] = time.monotonic() - started
        else:
            record['ngspice_returncode'] = previous.get('ngspice_returncode', 0)
            record['sim_elapsed_s'] = previous.get('sim_elapsed_s')
        log = logpath.read_text() if logpath.exists() else ''
        problem = re.search(ERRORS, log)
        if record['ngspice_returncode'] or problem or not dat.exists():
            record.update(status='SIM_ERROR', failures=[dict(
                category='sim_error',
                message=f"ngspice rc={record['ngspice_returncode']}"
                        + (f", log matched {problem[0]!r}" if problem else '')
                        + ('' if dat.exists() else ', no waveform table'))],
                log_tail=log[-1500:])
        else:
            values = {k.lower(): float(v) for k, v in
                      re.findall(r'(?im)^([a-z][a-z0-9_]*)\s*=\s*([-+\d.eE]+)', log)}
            requested = re.findall(r'(?im)^\.meas\s+tran\s+(\S+)', deck)
            missing = sorted(set(requested) - set(values))
            checks, shot, failures, notes = analyze(p, b, deck, values,
                                                    Table(dat, net['observe']), net['fine_stages'], a)
            if missing:
                failures.insert(0, dict(category='sim_error',
                                        message=f'missing measurements: {", ".join(missing)}'))
            record.update(status='COMPLETE', measurements=values, checks=checks, shot=shot,
                          failures=failures, notes=notes)
            for suffix in ('raw', 'dat', 'log'):
                f = directory / f'{b.name}.{suffix}'
                if f.exists():
                    record[suffix] = dict(path=rel(f), sha256=digest(f))
    except Exception as e:  # record, never abort the sweep
        record.update(status='SCRIPT_ERROR', failures=[dict(category='script_error', message=repr(e))],
                      traceback=traceback.format_exc())
    record['elapsed_s'] = time.monotonic() - started
    result_path.write_text(json.dumps(record, indent=2) + '\n')
    s = record.get('shot', {})
    print(f"{record['status']}: {p['name']} ({record['elapsed_s']:.0f} s) raw={s.get('raw_hex')} "
          f"DONE/BUSY/ERROR={s.get('done')}{s.get('busy')}{s.get('error')} "
          f"failures={[f['category'] for f in record.get('failures', [])]}", flush=True)
    return record


# ---------------------------------------------------------------- summary

def fmt(v, spec='.3f'):
    return '—' if v is None else format(v, spec)


def summarize(records, net, a):
    summary = dict(circuit=net['circuit'], circuit_sha256=net['circuit_sha256'],
                   netlist_fine_stages=net['fine_stages'], bench_fine_stages=FINE_STAGES,
                   vctrl_scaling=a.vctrl_scaling, points=len(records),
                   status_counts={}, failure_counts={}, failures=[], sweeps={})
    for r in records:
        summary['status_counts'][r['status']] = summary['status_counts'].get(r['status'], 0) + 1

    # Coarse + medium consistency: (interval - 20*coarse) should fall linearly
    # with the medium code; an uncompensated slip leaves a ~20 ns residual.
    timed = [r for r in records if r['sweep'] in ('phase', 'aperture') and r['status'] == 'COMPLETE'
             and r['shot'].get('error') == '0' and r['shot'].get('coarse') is not None]
    fit = None
    if len({r['shot']['medium_code'] for r in timed}) >= 2:
        x = np.array([r['shot']['medium_code'] for r in timed], float)
        y = np.array([r['point']['interval'] - PERIOD * r['shot']['coarse'] for r in timed])
        (c0, slope), *_ = np.linalg.lstsq(np.c_[np.ones_like(x), x], y, rcond=None)
        lsb = -slope
        fit = dict(offset_ns=c0, medium_lsb_ns=lsb, points=len(timed))
        for r, res in zip(timed, y - (c0 + slope * x)):
            r['shot']['time_residual_ns'] = float(res)
            if lsb > 0 and abs(res) > lsb:
                r['failures'].append(dict(category='inconsistent_time', message=(
                    f'coarse/medium result is {res:+.2f} ns from the fitted line '
                    f'(medium LSB {lsb:.2f} ns)')))
    summary['coarse_medium_fit'] = fit

    # Capture flip-flop resolution: clock-to-Q well above the typical value
    # means the edge resolved slowly (metastability).
    q = [r['shot']['timing'].get('clk_to_q_ns') for r in records if r['sweep'] in ('phase', 'aperture')
         and r['status'] == 'COMPLETE' and r['shot']['timing'].get('clk_to_q_ns') is not None]
    typical_q = float(np.median(q)) if q else None
    summary['capture_clk_to_q_median_ns'] = typical_q
    for r in records:
        t = r.get('shot', {}).get('timing', {})
        if typical_q is not None and t.get('clk_to_q_ns') is not None and r['sweep'] in ('phase', 'aperture'):
            t['clk_to_q_excess_ns'] = t['clk_to_q_ns'] - typical_q
            if t['clk_to_q_excess_ns'] > a.metastable_excess_ns:
                r['failures'].append(dict(category='metastable', message=(
                    f"capture flop clock-to-Q {t['clk_to_q_ns']:.3f} ns, "
                    f"{t['clk_to_q_excess_ns'] * 1000:.0f} ps above the {typical_q:.3f} ns median")))

    for r in records:
        for f in r.get('failures', []):
            summary['failure_counts'][f['category']] = summary['failure_counts'].get(f['category'], 0) + 1
            summary['failures'].append(dict(point=r['name'], **f))

    md = ['# Routed TDC post-layout sweeps', '',
          f"Netlist `{net['circuit']}` (sha256 {net['circuit_sha256'][:12]}…), "
          f"{net['fine_stages']} routed Vernier stages (benches.py: {FINE_STAGES}). "
          f"VCTRL scaling: {a.vctrl_scaling}.", '',
          f"Points: {len(records)}; status {summary['status_counts']}; "
          f"failures by category {summary['failure_counts'] or 'none'}.", '']
    if net['fine_stages'] != FINE_STAGES:
        md += [f"**Warning:** the routed netlist has {net['fine_stages']} Vernier stages but the "
               f"current RTL/benches use {FINE_STAGES}; fine-mode results describe the routed layout.", '']

    def rows(sweep):
        return [r for r in records if r['sweep'] == sweep]

    def fails(r):
        return '; '.join(f['category'] for f in r.get('failures', [])) or 'none'

    if rows('pvt'):
        md += ['## PVT corners', '', '| Point | VDD | T (°C) | VCTRL | Raw | D/B/E | Code | Failures |',
               '|---|---:|---:|---:|---|---|---|---|']
        for r in rows('pvt'):
            p, s = r['point'], r.get('shot', {})
            code = s.get('fine_code', s.get('medium_code'))
            md.append(f"| {r['name']} | {p['vdd']:g} | {p['temp_c']:g} | {p['vctrl']:.3f} | "
                      f"{s.get('raw_hex', '—')} | {s.get('done', '?')}{s.get('busy', '?')}{s.get('error', '?')} | "
                      f"{'—' if code is None else code} | {fails(r)} |")
        md.append('')
    for sweep, title in (('phase', 'STOP phase across one reference period'),
                         ('aperture', 'STOP around the capture edge')):
        if not rows(sweep):
            continue
        md += [f'## {title}', '',
               '| Point | Interval (ns) | Coarse (exp) | Medium | D/B/E | STOP→edge (ns) | clk→Q (ns) | Residual (ns) | Failures |',
               '|---|---:|---|---:|---|---:|---:|---:|---|']
        for r in rows(sweep):
            p, s = r['point'], r.get('shot', {})
            t = s.get('timing', {})
            md.append(f"| {r['name']} | {p['interval']:.3f} | {s.get('coarse', '—')} ({s.get('expected_coarse', '—')}) | "
                      f"{s.get('medium_code', '—')} | {s.get('done', '?')}{s.get('busy', '?')}{s.get('error', '?')} | "
                      f"{fmt(t.get('stop_to_edge_ns'))} | {fmt(t.get('clk_to_q_ns'))} | "
                      f"{fmt(s.get('time_residual_ns'), '+.2f')} | {fails(r)} |")
        md.append('')
    if fit:
        md += [f"Coarse/medium fit over {fit['points']} valid phase/aperture points: medium LSB "
               f"{fit['medium_lsb_ns']:.3f} ns, offset {fit['offset_ns']:.3f} ns. Typical capture clock-to-Q "
               f"{fmt(typical_q)} ns; points more than {a.metastable_excess_ns * 1000:.0f} ps above it are flagged.", '']
    if rows('vctrl'):
        md += ['## Fine-mode VCTRL sweep', '',
               '| VCTRL (V) | Fine bits | Code | State | Raw | D/B/E | Launch→delayed (ns) | Failures |',
               '|---:|---|---:|---|---|---|---:|---|']
        for r in rows('vctrl'):
            s = r.get('shot', {})
            md.append(f"| {r['point']['vctrl']:.2f} | {s.get('fine_levels', '—')} | {s.get('fine_code', '—')} | "
                      f"{s.get('fine_state', '—')} | {s.get('raw_hex', '—')} | "
                      f"{s.get('done', '?')}{s.get('busy', '?')}{s.get('error', '?')} | "
                      f"{fmt(s.get('timing', {}).get('vernier_input_offset_ns'))} | {fails(r)} |")
        in_range = [r['point']['vctrl'] for r in rows('vctrl') if r.get('shot', {}).get('fine_state') == 'in_range']
        summary['sweeps']['vctrl'] = dict(in_range_vctrl=in_range)
        md += ['', ('In-range fine codes for VCTRL ' + ', '.join(f'{v:.2f}' for v in in_range) + ' V; '
                    'outside that window the Vernier saturates.') if in_range else
               'No VCTRL point gave an in-range fine code.', '']
    if summary['failures']:
        md += ['## Failures', '', '| Point | Category | Detail |', '|---|---|---|']
        md += [f"| {f['point']} | {f['category']} | {f['message']} |" for f in summary['failures']]
        md.append('')
    return summary, '\n'.join(md)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--circuit', type=Path, default=ROOT / 'layout/routed/final/tt_um_tdc_routed_rc.spice')
    ap.add_argument('--export', type=Path,
                    help='probe-node map (default: export.json beside the circuit, else routed_spice_inputs.json)')
    ap.add_argument('--out', type=Path, default=ROOT / 'build/routed_sweeps')
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--sweeps', nargs='+', choices=('pvt', 'phase', 'aperture', 'vctrl'),
                    default=['pvt', 'phase', 'aperture', 'vctrl'])
    ap.add_argument('--points', nargs='+', metavar='GLOB', help='run only matching point names')
    ap.add_argument('--list', action='store_true', help='print the points and exit')
    ap.add_argument('--rerun', action='store_true', help='re-simulate points that already finished')
    ap.add_argument('--interval', type=float, default=47.4, help='STOP after START for pvt/vctrl points (ns)')
    ap.add_argument('--coarse-vctrl', type=float, default=2.8, help='VCTRL for coarse/medium shots at 3.3 V')
    ap.add_argument('--fine-vctrl', type=float, default=3.1, help='VCTRL for pvt fine shots at 3.3 V')
    ap.add_argument('--vctrl-scaling', choices=('ratio', 'fixed'), default='ratio',
                    help='ratio: VCTRL x VDD/3.3 at each corner; fixed: same VCTRL at every corner')
    ap.add_argument('--phase-start', type=float, default=40.0)
    ap.add_argument('--phase-step', type=float, default=1.0)
    ap.add_argument('--aperture-center', type=float, default=60.0,
                    help='STOP interval that lands exactly on a clock rising edge (ns)')
    ap.add_argument('--aperture-span', type=float, default=0.5)
    ap.add_argument('--aperture-step', type=float, default=0.05)
    ap.add_argument('--vctrl-min', type=float, default=2.4)
    ap.add_argument('--vctrl-max', type=float, default=3.6)
    ap.add_argument('--vctrl-step', type=float, default=0.1)
    ap.add_argument('--metastable-excess-ns', type=float, default=0.2,
                    help='flag capture clock-to-Q this far above the median')
    a = ap.parse_args()
    a.out = a.out.resolve()
    export = a.export or next((p for p in (a.circuit.with_name('export.json'),
                                           a.circuit.with_name('routed_spice_inputs.json')) if p.exists()), None)
    if export is None:
        raise SystemExit('No probe-node map: pass --export')
    net = load_netlist(a.circuit, export)

    pts = [p for p in sweep_points(a) if p['sweep'] in a.sweeps]
    if a.points:
        pts = [p for p in pts if any(fnmatch.fnmatch(p['name'], g) for g in a.points)]
    if a.list:
        for p in pts:
            print(f"{p['name']:28s} {p['model']:8s} {p['vdd']:g} V {p['temp_c']:4g} C mode={p['mode']} "
                  f"interval={p['interval']:g} vctrl={p['vctrl']:.3f}{' timeout' if p['timeout'] else ''}")
        print(f'{len(pts)} points')
        return
    if net['fine_stages'] != FINE_STAGES:
        print(f"WARNING: routed netlist has {net['fine_stages']} Vernier stages; benches.py has {FINE_STAGES}.",
              flush=True)
    a.out.mkdir(parents=True, exist_ok=True)
    # Fine-mode points take ~3x longer; start them first to balance the pool.
    queue = sorted(pts, key=lambda p: -p['mode'])
    print(f'{len(queue)} points, {a.jobs} jobs -> {rel(a.out)}', flush=True)
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        done = {r['name']: r for r in pool.map(lambda p: run_point(p, net, a), queue)}
    records = [done[p['name']] for p in pts]
    summary, md = summarize(records, net, a)
    (a.out / 'results.json').write_text(json.dumps(records, indent=2) + '\n')
    (a.out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    (a.out / 'summary.md').write_text(md + '\n')
    print('\n' + md, flush=True)


if __name__ == '__main__':
    main()
