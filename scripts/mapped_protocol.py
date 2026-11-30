#!/usr/bin/env python3
"""Explicit FUNCTIONAL-ONLY VCTRL replacement, never used by SPICE."""
import re
from project import ROOT, manifest

manifest()
s = (ROOT / "synth/tt_um_daiyan_elisa_tdc_syn.v").read_text()
s, n = re.subn(r"(?ms)^module tdc_vcd\b.*?^endmodule\s*", "", s)
assert n == 1
out = ROOT / "build/tests"
out.mkdir(parents=True, exist_ok=True)
(out / "mapped_protocol.v").write_text(
    "// FUNCTIONAL PROTOCOL VIEW: test/tdc_vcd_model.v replaces voltage delay.\n" + s
)
