#!/usr/bin/env python3
"""Short routed fine-capture diagnostic; does not check a completed transaction."""
import argparse
import json
from pathlib import Path
import re
import numpy as np
from benches import system
from project import digest, manifest, pdk_root
import simulate

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument('--circuit', type=Path, required=True)
ap.add_argument('--out', type=Path, required=True)
ap.add_argument('--bias', type=float, default=2.8)
ap.add_argument('--step', type=float, default=0.025)
a = ap.parse_args()
a.out.mkdir(parents=True, exist_ok=False)
simulate.OUT = a.out.resolve()
b = system(mode=1, bias=a.bias, name='capture', start_shift=-200)
b.stop, b.step = 500, 0.1
b.lines = [line.replace('657.4n', '457.4n') for line in b.lines]
# Complete the real 16-cycle reset/clear sequence before START. A separate,
# unloaded testbench source creates time breakpoints around the measurement;
# it has no connection to the DUT. Assert actual saved timestep spacing below.
assert 0 < a.step <= 0.1
guard = [f'{390+i*a.step:.10g}n {i % 2}' for i in range(round(100/a.step)+1)]
b.lines.append('Vstep_guard step_guard 0 PWL(0 0 ' + ' '.join(guard) + ')')
b.measures, b.checks = [], []
b.bitcheck('reset_data', [f'uo_out_{i}' for i in range(8)], 30, 0)
b.bitcheck('before_launch', ['xdut.start_launched'], 380, 0)
b.bitcheck('after_launch', ['xdut.start_launched'], 450, 1)
b.bitcheck('busy', ['uio_out_0','uio_out_1'], 450, 2)
for i in range(9):
    b.sample(f'comparison_{i}', f'xdut.demo_fine_{i}', 480)
export = json.loads(a.circuit.with_name('export.json').read_text())
observations = {'v(xdut.'+alias.lower()+')':'v(xdut.'+node.lower()+')'
                for alias,node in export['probe_nodes'].items()}
b.metadata = dict(kind='system_capture', vctrl=a.bias, accepted_start_ns=410,
                  integration='gear2', matrix_solver='KLU', observation_nodes=observations,
                  fine_window_ns=[390,490], fine_step_ns=a.step,
                  scope='Capture only after real reset clearing; no completed DONE transaction')
ports = manifest()['modules']['tt_um_daiyan_elisa_tdc']['ports']
nets = b.instances[0][2]
deck = ('Routed capture diagnostic, early launch, no complete transaction\n'
        + '.option klu noinit method=gear maxord=2\n.include pdk_models.spice\n'
        + f'.lib "{pdk_root()}/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" diode_{b.corner}\n'
        + a.circuit.read_text() + '\n' + b.body(include=False)
        + 'Xdut ' + ' '.join(nets[p] for p in ports) + ' tt_um_daiyan_elisa_tdc_routed\n'
        + b.simulation() + '.end\n')
deck = re.sub(r'v\([^)]+\)', lambda m:observations.get(m[0].lower(),m[0]),deck,flags=re.I)
b.deck = lambda:deck
result = simulate.run(b)
times = np.loadtxt(a.out/'capture/capture.dat',skiprows=1,usecols=0)
inside = times[(times>=400e-9)&(times<=480e-9)]
assert len(inside)>1 and np.max(np.diff(inside)) <= a.step*1e-9*1.00001
result.update(classification='Routed transistor capture diagnostic; not a complete transaction',
              routed_circuit_sha256=digest(a.circuit), diagnostic_source_sha256=digest(Path(__file__)),
              observed_measurement_max_step_ns=float(np.max(np.diff(inside))*1e9))
(a.out/'capture/result.json').write_text(json.dumps(result,indent=2)+'\n')
