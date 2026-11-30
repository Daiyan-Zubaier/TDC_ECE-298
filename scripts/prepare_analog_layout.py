#!/usr/bin/env python3
"""Prepare 1x2 analog placement using a clearly marked VCD layout reservation.
No macro GDS is generated; these abstracts cannot be submitted for fabrication.
"""
from pathlib import Path
import json, re, yaml

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / "layout/tdc_vcd"
out.mkdir(parents=True, exist_ok=True)
# Layout source files belong to the user. Never regenerate over existing work.
macro_path = out / "macro.json"
macro = json.loads(macro_path.read_text()) if macro_path.exists() else None


def write_reservation(name, text):
    if macro is None and not (out / name).exists():
        (out / name).write_text(text)


def macro_file(key):
    if key not in macro:
        raise SystemExit(f"Missing {key} in {macro_path}")
    path = (ROOT / macro[key]).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file() or path.stat().st_size == 0:
        raise SystemExit(
            f"Macro {key} must be a nonempty file inside this checkout: {path}"
        )
    return "dir::../" + str(path.relative_to(ROOT))


lef = 'VERSION 5.8 ;\nBUSBITCHARS "[]" ;\nDIVIDERCHAR "/" ;\nMACRO tdc_vcd\n CLASS BLOCK ;\n ORIGIN 0 0 ;\n SIZE 40 BY 40 ;\n SYMMETRY X Y ;\n'
for n, x, y, d, use in [
    ("I", 0, 10, "INPUT", "SIGNAL"),
    ("VCTRL", 0, 28, "INOUT", "ANALOG"),
    ("Z", 39, 10, "OUTPUT", "SIGNAL"),
    ("VPWR", 2, 38, "INOUT", "POWER"),
    ("VGND", 2, 1, "INOUT", "GROUND"),
]:
    layer = "Metal3" if use in ("POWER", "GROUND") else "Metal2"
    x2 = 38 if use in ("POWER", "GROUND") else x + 1
    lef += f" PIN {n}\n  DIRECTION {d} ;\n  USE {use} ;\n  PORT\n   LAYER {layer} ;\n   RECT {x} {y} {x2} {y+1} ;\n  END\n END {n}\n"
lef += " OBS\n  LAYER Metal1 ;\n  RECT 0 0 40 40 ;\n  LAYER Metal2 ;\n  RECT 1.5 0 38.5 40 ;\n END\nEND tdc_vcd\nEND LIBRARY\n"
write_reservation("tdc_vcd.lef", lef)
write_reservation(
    "tdc_vcd.lib",
    """/* PLACEMENT ABSTRACT ONLY. No analog timing characterization in this file */
library(tdc_vcd_reservation) {
 delay_model : table_lookup;
 input_threshold_pct_rise : 50;
 input_threshold_pct_fall : 50;
 output_threshold_pct_rise : 50;
 output_threshold_pct_fall : 50;
 slew_lower_threshold_pct_rise : 20;
 slew_upper_threshold_pct_rise : 80;
 slew_lower_threshold_pct_fall : 20;
 slew_upper_threshold_pct_fall : 80;
 time_unit : "1ns";
 voltage_unit : "1V";
 current_unit : "1mA";
 capacitive_load_unit(1,pf);
 nom_process : 1;
 nom_temperature : 25;
 nom_voltage : 3.3;
 cell(tdc_vcd) {
  area : 1600;
  dont_touch : true;
  pg_pin(VPWR) { voltage_name : VPWR; pg_type : primary_power; }
  pg_pin(VGND) { voltage_name : VGND; pg_type : primary_ground; }
  pin(I) { direction : input; capacitance : 0.01; }
  pin(VCTRL) { direction : inout; capacitance : 0.01; }
  pin(Z) { direction : output; max_capacitance : 0.05; }
 }
}
""",
)
write_reservation(
    "README.md",
    """# Analog layout reservation

These LEF/Liberty files reserve 40 × 40 µm for the three-cell supply-controlled delay in `src/tdc_vcd.v`. They contain no completed island geometry or characterized timing arcs. There is deliberately no GDS. The placement checkpoint is a starting point for custom layout, not a tapeout artifact. Replace these abstracts with an extracted, DRC/LVS-clean macro after layout; characterize its loaded delay and leakage again.

The current parent is the raw four-bit converter with one STOP endpoint and one standalone Vernier chain. VCTRL is UA0, a supply connection for the two delay cells; the restoring buffer uses core power. The raw output interface does not change this island's I/VCTRL/Z/power connections.

See [layout.md](../../docs/layout.md) for the current placement and integration work, [architecture.md](../../docs/architecture.md) for the signal path, and [validation.md](../../docs/validation.md) for evidence. Regenerate the reservation with `scripts/prepare_analog_layout.py` through `make layout-start`; final macro geometry and extracted timing still need to replace it.
""",
)
# Use pinned Tiny Tapeout GF180 technology settings, overriding its digital DEF.
import sys

sys.path.insert(0, str(ROOT / "tt"))
from tech import GF180MCUDTech

info = yaml.safe_load((ROOT / "info.yaml").read_text())["project"]
config = json.loads((ROOT / "src/config.json").read_text())
config.update(GF180MCUDTech.librelane_config)
config.update(
    {
        "DESIGN_NAME": info["top_module"],
        "VERILOG_FILES": [
            "dir::" + f for f in info["source_files"] if f != "tdc_vcd.v"
        ],
        "DIE_AREA": "0 0 346.64 325.36",
        "FP_DEF_TEMPLATE": "dir::../tt/tech/gf180mcuD/def/analog/tt_analog_1x2.def",
        "VDD_PIN": "VPWR",
        "GND_PIN": "VGND",
        "RT_MAX_LAYER": "Metal4",
        "EXTRA_VERILOG_MODELS": ["dir::../synth/tdc_vcd_blackbox.v"],
        "EXTRA_LEFS": ["dir::../layout/tdc_vcd/tdc_vcd.lef"],
        "EXTRA_LIBS": ["dir::../layout/tdc_vcd/tdc_vcd.lib"],
        "MACRO_PLACEMENT_CFG": "dir::../layout/tdc_vcd/placement.cfg",
        "PDN_HORIZONTAL_LAYER": "Metal3",
        "PDN_MACRO_CONNECTIONS": ["stimulus VPWR VGND VPWR VGND"],
        "RUN_LINTER": True,
    }
)
write_reservation("placement.cfg", "stimulus 30 240 N\n")
if macro is not None:
    if macro.get("module") != "tdc_vcd":
        raise SystemExit("macro.json module must remain tdc_vcd")
    config.update(
        {
            "EXTRA_LEFS": [macro_file("lef")],
            "EXTRA_LIBS": [macro_file("lib")],
            "EXTRA_GDS": [macro_file("gds")],
            "EXTRA_SPICE_MODELS": [macro_file("spice")],
            "MACRO_PLACEMENT_CFG": macro_file("placement"),
        }
    )
    print(
        "Using user-supplied VCTRL macro files. Their presence is not DRC/LVS signoff."
    )
(ROOT / "src/config_merged.json").write_text(json.dumps(config, indent=2) + "\n")
print(
    "Prepared analog 1x2 footprint, 346.64 x 325.36 um; VCD is "
    + ("user-supplied." if macro else "an unlaid-out reservation.")
)
