#!/usr/bin/env python3
"""Netlist the integration and component benches with the repository xschemrc."""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BENCHES = ('tdc', 'tdc_stages', 'medium_delay_line_test',
           'fine_delay_line_test', 'tdc_vcd_test', 'tdc_demo', 'inv_test', 'dc_sweep', 'pdk_delay_cell_test')


def main():
    out = ROOT/'build/sim'
    out.mkdir(parents=True, exist_ok=True)
    for name in BENCHES:
        proc = subprocess.run(['xschem', '-n', '-q', '-x', '--rcfile',
                               str(ROOT/'schem/xschemrc'), str(ROOT/f'schem/{name}.sch')],
                              cwd=ROOT, capture_output=True, text=True)
        (out/f'{name}_netlist.log').write_text(proc.stdout+proc.stderr)
        proc.check_returncode()
        deck = (out/f'{name}.spice').read_text()
        assert '?' not in deck and 'UNCONNECTED' not in deck, name
        assert len(re.findall(r'(?im)^\.end\s*$', deck)) == 1, f'{name}: duplicate .end'
        assert not re.search(r'(?ims)^\.end\s*\n.*^\.subckt', deck), f'{name}: premature .end'
        print(f'PASS: {name} netlisted')
    from characterize_two_mode import extract_vcd
    extract_vcd()


if __name__ == '__main__': main()
