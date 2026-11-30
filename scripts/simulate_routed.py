#!/usr/bin/env python3
"""Run full transistor transactions with routed wire RC and the extracted VCTRL.

The protocol assertions are shared with the schematic regression. This does
not replace dense post-layout calibration or power-grid IR/EM verification.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re

from benches import system
from project import ROOT, digest, manifest, pdk_root
import simulate


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--circuit', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--cases', nargs='+', choices=('external', 'fine', 'repeat', 'timeout', 'fine_half'),
                    default=['external', 'fine', 'repeat', 'timeout', 'fine_half'])
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    simulate.OUT = a.out.resolve()
    circuit = a.circuit.read_text()
    export = json.loads(a.circuit.with_name('export.json').read_text())
    observations = {'v(xdut.' + alias.lower() + ')': 'v(xdut.' + node.lower() + ')'
                    for alias, node in export['probe_nodes'].items()}
    ports = manifest()['modules']['tt_um_daiyan_elisa_tdc']['ports']
    benches = {
        'external': lambda: system(name='routed_external'),
        'fine': lambda: system(mode=1, name='routed_fine'),
        'fine_half': lambda: system(mode=1, name='routed_fine_half'),
        'repeat': lambda: system(repeat=True, name='routed_repeat'),
        'timeout': lambda: system(timeout=True, name='routed_timeout'),
    }

    def run(name):
        b = benches[name]()
        if name == 'fine_half':
            b.step /= 2
        b.metadata['integration'] = 'gear2'
        b.metadata['matrix_solver'] = 'KLU'
        b.metadata['observation_nodes'] = observations
        # Keep every original stimulus and protocol assertion. Only replace DUT.
        nets = b.instances[0][2]
        deck = ('Full routed TDC: interconnect RC + transistor cells + VCTRL PEX\n'
                + '.option klu noinit method=gear maxord=2\n'
                + '.include pdk_models.spice\n'
                + f'.lib "{pdk_root()}/gf180mcuD/libs.tech/ngspice/sm141064.ngspice" diode_{b.corner}\n'
                + circuit + '\n' + b.body(include=False)
                + 'Xdut ' + ' '.join(nets[p] for p in ports) + ' tt_um_daiyan_elisa_tdc_routed\n'
                + b.simulation() + '.end\n')
        deck = re.sub(r'v\([^)]+\)', lambda m: observations.get(m[0].lower(), m[0]), deck,
                      flags=re.IGNORECASE)
        b.deck = lambda: deck
        # Save a pending record so an interrupted/failed run cannot look complete.
        target = a.out / b.name
        target.mkdir()
        (target / 'routed_inputs.json').write_text(json.dumps(dict(
            circuit_sha256=digest(a.circuit), source=str(a.circuit), status='RUNNING'), indent=2)+'\n')
        record = simulate.run(b)
        # The shared runner also writes its result. Correct its explicit scope
        # and add the routed-model identity before exposing this as evidence.
        path = target / 'result.json'
        record = json.loads(path.read_text())
        record.update(classification='Transistor library cells with extracted routed interconnect RC and VCTRL device/RC PEX',
                      routed_circuit_sha256=digest(a.circuit),
                      limitations=['Ideal top-level power grid', 'Vendor standard-cell internal models',
                                   'Supply-only fillers omitted; currents are not whole-block currents',
                                   'Functional transactions, not dense delay-bin calibration'])
        path.write_text(json.dumps(record, indent=2)+'\n')
        (target / 'routed_inputs.json').write_text(json.dumps(dict(
            circuit_sha256=digest(a.circuit), source=str(a.circuit), status='PASS'), indent=2)+'\n')
        return record

    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        results = list(pool.map(run, a.cases))
    if 'fine' in a.cases and 'fine_half' in a.cases:
        fine = next(r for r in results if r['name'] == 'routed_fine')
        half = next(r for r in results if r['name'] == 'routed_fine_half')
        assert fine['shots'] == half['shots'], 'Fine result changed on halving the integration step'
    (a.out / 'verification.json').write_text(json.dumps(dict(status='PASS', runs=results), indent=2)+'\n')


if __name__ == '__main__':
    main()
