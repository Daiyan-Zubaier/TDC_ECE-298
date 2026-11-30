"""Check both power-port layouts and retain rejection of invalid geometry."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

try:
    import klayout.db as kdb
except ImportError:
    kdb = None

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(kdb is None, 'Requires KLayout Python; run with tools/layout python3')
class FinishTopLef(unittest.TestCase):
    def run_case(self, internal=False, cover=True, boundary=True):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        out = Path(temp.name)
        layout = kdb.Layout()
        layout.dbu = 0.001
        top = layout.create_cell('tt_um_tdc')
        layer = layout.layer(46, 0)
        ports = {'VPWR': [(1, 0, 2, 100)] if boundary else [],
                 'VGND': [(8, 0, 9, 100)]}
        if internal:
            ports['VPWR'].append((4, 20, 5, 80))
        text = 'MACRO tt_um_tdc\n  SIZE 10 BY 100 ;\n'
        for pin, rects in ports.items():
            text += f'  PIN {pin}\n'
            for rect in rects:
                text += '    PORT\n      LAYER Metal4 ;\n        RECT '
                text += ' '.join(map(str, rect)) + ' ;\n    END\n'
                if cover:
                    top.shapes(layer).insert(kdb.Box(*[round(v/layout.dbu) for v in rect]))
            text += f'  END {pin}\n'
        text += '  OBS\n    LAYER Metal1 ;\n    RECT 0 0 1 1 ;\n  END\nEND tt_um_tdc\n'
        (out/'source.lef').write_text(text)
        layout.write(str(out/'source.gds'))
        result = subprocess.run([sys.executable, str(ROOT/'scripts/finish_top_lef.py'),
                                 '--gds', str(out/'source.gds'), '--lef', str(out/'source.lef'),
                                 '--out', str(out/'final.lef')], capture_output=True, text=True)
        return out, result

    def test_boundary_only_is_unchanged(self):
        out, result = self.run_case()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((out/'source.lef').read_bytes(), (out/'final.lef').read_bytes())
        self.assertEqual(json.loads((out/'final.lef_check.json').read_text())['reclassified_as_obstruction'], [])

    def test_internal_port_becomes_obstruction(self):
        out, result = self.run_case(internal=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        record = json.loads((out/'final.lef_check.json').read_text())
        self.assertEqual(len(record['reclassified_as_obstruction']), 1)
        pins, obs = (out/'final.lef').read_text().split('  OBS\n')
        self.assertNotIn('RECT 4 20 5 80', pins)
        self.assertIn('RECT 4.000 20.000 5.000 80.000', obs)

    def test_missing_gds_coverage_is_rejected(self):
        out, result = self.run_case(cover=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('No GDS coverage', result.stderr)
        self.assertFalse((out/'final.lef').exists())

    def test_missing_boundary_power_port_is_rejected(self):
        out, result = self.run_case(internal=True, boundary=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((out/'final.lef').exists())


if __name__ == '__main__':
    unittest.main()
