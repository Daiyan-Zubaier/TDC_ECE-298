"""Electrical conversion regressions: rails, aliases, port indices and capture pins."""

import copy
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import synthesize as s


class ExportTests(unittest.TestCase):
    def test_index_order(self):
        self.assertEqual(
            s.bitnames("q", {"bits": [2, 3, 4], "offset": 4}), ["q_4", "q_5", "q_6"]
        )
        self.assertEqual(
            s.bitnames("q", {"bits": [2, 3, 4], "offset": 4, "upto": 1}),
            ["q_6", "q_5", "q_4"],
        )

    def test_capture_swap_detected(self):
        m = {
            "ports": {
                "data": {"bits": [2]},
                "clock": {"bits": [3]},
                "q": {"bits": [4]},
            },
            "cells": {
                "ff": {"type": "dff", "connections": {"D": [2], "CLK": [3], "Q": [4]}}
            },
        }
        swap = copy.deepcopy(m)
        swap["cells"]["ff"]["connections"].update(D=[3], CLK=[2])
        self.assertNotEqual(s.signature(m), s.signature(swap))
        renumber = copy.deepcopy(m)
        for p in renumber["ports"].values():
            p["bits"] = [p["bits"][0] + 100]
        for p, bits in renumber["cells"]["ff"]["connections"].items():
            renumber["cells"]["ff"]["connections"][p] = [bits[0] + 100]
        self.assertEqual(s.signature(m), s.signature(renumber))

    def test_distinct_supply_and_pin_order(self):
        m = {
            "ports": {
                p: {"direction": "inout", "bits": [i]}
                for i, p in enumerate(["I", "Z", "VCTRL", "VPWR", "VGND"], 2)
            },
            "netnames": {},
            "cells": {
                "delay": {
                    "type": "delay",
                    "connections": {
                        "I": [2],
                        "Z": [3],
                        "VDD": [4],
                        "VNW": [4],
                        "VSS": [6],
                        "VPW": [6],
                    },
                }
            },
        }
        old = s.OUT
        try:
            with tempfile.TemporaryDirectory() as td:
                s.OUT = Path(td)
                s.export("island", m, {"delay": ["I", "Z", "VDD", "VNW", "VPW", "VSS"]})
                text = (s.OUT / "island.spice").read_text()
                self.assertIn("Xdelay I Z VCTRL VCTRL VGND VGND delay", text)
                bad = copy.deepcopy(m)
                bad["cells"]["delay"]["connections"]["I"] = ["x"]
                with self.assertRaises(ValueError):
                    s.export(
                        "bad", bad, {"delay": ["I", "Z", "VDD", "VNW", "VPW", "VSS"]}
                    )
        finally:
            s.OUT = old


class CalibrationTests(unittest.TestCase):
    def test_sign_and_lut_order(self):
        from decode_raw import decode_medium, decode_lut

        self.assertEqual(decode_medium(0x35, 2195), 49025)
        with self.assertRaises(ValueError):
            decode_medium(0x07, 2195)
        self.assertEqual(decode_lut(0x35, [i * 2000 for i in range(16)]), 50000)
        self.assertEqual(decode_lut(7, [i * 150 for i in range(13)], "fine"), 1050)
        with self.assertRaises(ValueError):
            decode_lut(0x17, [0] * 13, "fine")
        with self.assertRaises(ValueError):
            decode_lut(0x35, [0] * 15)
        with self.assertRaises(ValueError):
            decode_lut(0x35, [0] * 16, period_ps=float("nan"))
        with self.assertRaises(ValueError):
            decode_lut(0x35, [0] * 16, mode="invalid")


if __name__ == "__main__":
    unittest.main()
