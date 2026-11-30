"""Catch silent port swaps and unsuitable inputs in the extracted runner."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from simulate_extracted import inspect_candidate, measurements, ordered_nodes


class ExtractedInputTests(unittest.TestCase):
    circuit = """* Small parser fixture, not a physical extraction.
.subckt sample Z I
+ VPWR VGND
X0 Z I VGND VGND nfet_05v0 w=1u l=0.6u
R0 I internal 5
C0 internal VGND 1f
.ends sample
"""

    def test_port_order_and_aliases(self):
        ports, counts = inspect_candidate(self.circuit, "sample")
        self.assertEqual(counts, dict(transistors=1, resistors=1, capacitors=1))
        nodes = ordered_nodes(ports, dict(launch="in", delayed="out", VPWR="vdd", VGND="0"),
                              dict(launch="I", delayed="Z"))
        self.assertEqual(nodes, ["out", "in", "vdd", "0"])

    def test_missing_or_collapsed_ports_fail(self):
        with self.assertRaises(ValueError):
            ordered_nodes(["I", "Z"], dict(I="in", Z="out", VDD="vdd"), {})
        with self.assertRaises(ValueError):
            ordered_nodes(["I"], dict(I="in", Z="out"), dict(Z="I"))

    def test_wrong_top_and_non_rc_inputs_fail(self):
        for candidate, top in ((self.circuit, "other"),
                               (self.circuit.replace("R0 I internal 5\n", ""), "sample"),
                               (self.circuit + self.circuit, "sample"),
                               (self.circuit.replace("nfet_05v0", "unresolved_cell"), "sample"),
                               (self.circuit.replace(".ends sample", ".include other.spice\n.ends sample"), "sample")):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                inspect_candidate(candidate, top)

    def test_ngspice_zero_exit_is_not_enough(self):
        with self.assertRaises(ValueError):
            measurements("delay = 1e-9\nError: bad device", ["delay"])
        with self.assertRaises(ValueError):
            measurements("simulation finished", ["delay"])
        self.assertEqual(measurements("delay = 1.25e-9", ["delay"]), dict(delay=1.25e-9))


if __name__ == "__main__":
    unittest.main()
