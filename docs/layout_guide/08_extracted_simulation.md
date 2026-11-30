# 8. Extract a block and compare its timing

Do this after the library-cell exercise in chapter 2. You will import its saved GDS, produce separate LVS and RC netlists, and run the original and extracted circuits with identical stimuli and loading. This is a complete small example of the process you will use on a real TDC block.

## 8.1 Prepare one fresh extraction directory

From the repository root:

```sh
make synth
mkdir -p build/extracted
mkdir build/extracted/library_rc_v1
./tools/layout --workdir build/extracted/library_rc_v1 magic
```

`make synth` refreshes the prelayout reference and its hashes after RTL edits, including comment changes. It does not create layout. The second `mkdir` deliberately fails if that revision already exists: choose `library_rc_v2` for another attempt and use that name consistently below.

In the Magic console:

```tcl
source ../../../docs/layout_guide/examples/extract_block.tcl
tdc_extract_block ../../../layout/practice/library_cell/dlya_inspection.gds gf180mcu_fd_sc_mcu7t5v0__dlya_1
quit -noprompt
```

The GDS comes from chapter 2, not from a LEF outline. The helper reads it and flattens **copies** into two separate extraction tops. It leaves the original GDS and editable layout alone. Keep the console diagnostics with your extraction record; for a batch run, use the command file/log method in section 8.5.

Expected files in `build/extracted/library_rc_v1/`:

| File | Use |
|---|---|
| `gf180mcu_fd_sc_mcu7t5v0__dlya_1_lvs.spice` | Connectivity/device comparison |
| `gf180mcu_fd_sc_mcu7t5v0__dlya_1_pex.spice` | Transistors plus extracted resistance/capacitance |
| `.ext`, `.res.ext`, `.sim`, `.nodes` files | Extraction diagnostics/intermediates |

Open both SPICE files in a text editor. Read their `.subckt` headers. For this cell the six ports are `I Z VDD VNW VPW VSS`. The RC file must contain transistor instances and `R`/`C` entries. The library cell has eight transistor instances. Empty cells, absent ports, unresolved child geometry or only an `X` call to an undefined standard cell mean the extraction is not ready to simulate.

## 8.2 Check the imported geometry against the reference

Back in the repository-root terminal:

```sh
export PDK_ROOT="${PDK_ROOT:-$HOME/.local/share/tdc-tools/pdk}"
./tools/layout --workdir build/extracted/library_rc_v1 netgen -batch lvs \
  "gf180mcu_fd_sc_mcu7t5v0__dlya_1_lvs.spice gf180mcu_fd_sc_mcu7t5v0__dlya_1_lvs" \
  "$PDK_ROOT/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice gf180mcu_fd_sc_mcu7t5v0__dlya_1" \
  "$PDK_ROOT/gf180mcuD/libs.tech/netgen/gf180mcuD_setup.tcl" comparison.log
```

Read `comparison.log`: the tested example has eight devices and nine nets on each side and reports `Circuits match uniquely`. The process device names are the comparison leaves; the delay cell itself must not be treated as an empty black box. This is a connectivity/device check, not an RC accuracy measurement.

## 8.3 Simulate original and extracted circuits

```sh
./tools/run python3 scripts/simulate_extracted.py delay-cell \
  --netlist build/extracted/library_rc_v1/gf180mcu_fd_sc_mcu7t5v0__dlya_1_pex.spice \
  --subckt gf180mcu_fd_sc_mcu7t5v0__dlya_1_pex \
  --step-ns 0.005 \
  --out build/extracted/library_compare_v1
```

This uses the repository's ngspice environment and GF180 models. Both circuits see 3.3 V, 25 °C, the same input pulse and a 5 fF output load. VDD/VNW share the supply; VSS/VPW share ground. The runner reads the extracted port names and orders the instance connections to match the actual header.

It creates:

```text
build/extracted/library_compare_v1/
  comparison.json
  prelayout/bench.spice
  prelayout/simulation.log
  prelayout/comparison.raw
  prelayout/comparison.dat
  extracted/candidate.spice
  extracted/bench.spice
  extracted/simulation.log
  extracted/comparison.raw
  extracted/comparison.dat
```

`comparison.json` records the conditions, measurements, extracted-minus-prelayout differences, input/output hashes and simulator/model identity. The outcome is called `SIMULATED`, not a physical-design pass. Missing measurements or simulator errors produce a failure even when ngspice exits with status zero. Existing output directories are never reused.

Print the delay comparison in picoseconds:

```sh
python3 - <<'PY'
import json
from pathlib import Path
r = json.loads(Path('build/extracted/library_compare_v1/comparison.json').read_text())
print(r['status'])
for name, values in r['measurements'].items():
    print(name, 'delay_ps=', values['delay'] * 1e12,
          'high_V=', values['high'], 'low_V=', values['low'])
PY
```

Read the first row of `comparison.dat` for column names; the first column is time in seconds. Open the raw file in your waveform viewer, or plot the table with Python. Compare both the rising edge and settled output levels. A numerical delay is meaningless if the output never reaches a valid level.

The tested library-cell exercise shows a timing difference between original and RC circuits. Do not use its delay as the TDC bin width: its load, supply, extraction settings and physical context are those of this exercise.

## 8.4 Check timestep sensitivity

Repeat the same command with `--step-ns 0.0025` and a new output name such as `build/extracted/library_compare_halfstep_v1`. Compare the delay and waveform shape against the 5 ps run. The maximum timestep is in nanoseconds: `0.005` means 5 ps.

If halving the step changes your conclusion, reduce it again and investigate the waveform/solver diagnostics. A numerical difference that is small for a coarse path can still matter for a fine bin. Record the tolerance you need for your measurement, rather than treating a successful solver exit as convergence.

## 8.5 Apply extraction to a real completed block

For a completed `tdc_vcd.gds`, create a new directory and a command file. Run this from the repository root, after exporting and checking the macro in chapters 3 and 6:

```sh
mkdir build/extracted/vcd_rc_v1
cat > build/extracted/vcd_rc_v1/commands.tcl <<'TCL'
source ../../../docs/layout_guide/examples/extract_block.tcl
tdc_extract_block ../../../layout/tdc_vcd/final/tdc_vcd.gds tdc_vcd
quit -noprompt
TCL
./tools/layout --workdir build/extracted/vcd_rc_v1 magic -dnull -noconsole \
  < build/extracted/vcd_rc_v1/commands.tcl \
  > build/extracted/vcd_rc_v1/extraction.log 2>&1
```

The helper writes `tdc_vcd_lvs.spice` and `tdc_vcd_pex.spice`. Inspect `extraction.log`; Magic may finish despite warnings or command errors. Check the generated headers and device counts before simulation. Use the separate LVS circuit in chapter 6's comparison, changing its extracted top name to `tdc_vcd_lvs`.

For a `.mag` source, pass that file instead. It must be named after the top cell, and all of its child cells must be available through the same search paths as your editor session. Final verification should also repeat extraction from the exported, merged GDS.

The helper targets Magic 8.3.623. Newer versions changed the resistance-extraction controls; in particular, the official reference says `extresist tolerance` has no effect starting with 8.3.653. Check the installed version before adapting this recipe. [Magic resistance extraction](https://www.opencircuitdesign.com/magic/commandref/extresist.html)

## 8.6 Run a TDC component comparison

These commands require your actual completed extracted blocks. They are not substitutes for building those blocks.

```sh
./tools/run python3 scripts/simulate_extracted.py vcd \
  --netlist build/extracted/vcd_rc_v1/tdc_vcd_pex.spice \
  --subckt tdc_vcd_pex --vctrl 2.8 \
  --out build/extracted/vcd_compare_v1

./tools/run python3 scripts/simulate_extracted.py medium \
  --netlist build/extracted/medium_rc_v1/tdc_medium_pex.spice \
  --subckt tdc_medium_pex --interval-ns 7 \
  --out build/extracted/medium_compare_v1

./tools/run python3 scripts/simulate_extracted.py fine \
  --netlist build/extracted/fine_rc_v1/tdc_vernier_pex.spice \
  --subckt tdc_vernier_pex --interval-ns 0.4 \
  --out build/extracted/fine_compare_v1
```

The runner supports **flat transistor-level Magic RC netlists** containing one named subcircuit, `nfet_05v0`/`pfet_05v0` device instances, resistors and capacitors. It rejects includes, unresolved standard-cell children, duplicate definitions and missing RC entries. Use a distinct extraction top name such as `tdc_medium_pex`; do not overwrite or rename the generated reference in `synth/`.

| Kind | Required canonical ports | Stimulus/load and observations |
|---|---|---|
| `delay-cell` | `I Z VDD VNW VPW VSS` | Input pulse, 5 fF load, propagation delay and settled levels |
| `vcd` | `I VCTRL Z VPWR VGND` | Original driver, 5 fF load, both source currents, delay, rise/fall and levels |
| `medium` | `launch capture therm_0` through `therm_15`, `VPWR VGND` | Launch/capture interval, original encoder load, captured taps/code/flags |
| `fine` | `slow_in fast_in fine_0` through `fine_8`, `VPWR VGND` | Slow/fast interval, original encoder load, captured taps/code/flags |

Internal node names often change after extraction. This runner intentionally observes external ports; it does not claim to measure each internal stage's delay. For that, identify the corresponding extracted nodes and extend a copied bench. It also does not include the entire top-level routing, real pad/source impedance, extracted encoder loads, or the VCTRL-loaded-by-Vernier case. Add those explicitly for final system characterization.

### Port names that differ

Port order is handled automatically; port meaning is not guessed. Supply `--port-map layout/placement/medium_ports.json` when labels differ. The JSON maps canonical names to extracted names. For the **old branch's** medium labels, the first physical tap was `D15`, so the mapping begins:

```json
{
  "launch": "VSTART",
  "capture": "VSTOP",
  "therm_0": "D15",
  "therm_1": "D14",
  "VPWR": "VDD",
  "VGND": "VSS"
}
```

This is an abbreviated illustration: include all 16 tap aliases when using those labels. A port mapping cannot repair the old branch's one-delay-per-tap topology; update and LVS-check its circuit first. Preserve body ports and supply domains. If extraction merges ports, investigate the geometry/labels rather than dropping required ports to make the runner accept the file.

## 8.7 Sweep, then return to the layout

Use a new output directory for each interval, voltage, corner or timestep. The options are `--corner typical|ff|ss`, `--vdd`, `--temp`, `--vctrl`, `--interval-ns`, and `--step-ns`. The existing project corner points are typical/3.3 V/25 °C, ff/3.6 V/−40 °C, and ss/3.0 V/125 °C; choose those values explicitly together.

For medium/fine, convert sampled tap voltages into bits only when each has settled near a rail. Derive the code using the same physical order as the encoder; record bubbles, saturation and ambiguous voltages. Sweep the input interval to bracket each code transition, then refine the step near transitions. Store the last/first interval around each transition, not a falsely exact edge inferred from a coarse grid. Compare bin widths before and after routing, then regenerate calibration from the extracted results.

If an internal-stage route causes an outlier, revise that route, export a new GDS revision and repeat LVS/extraction/simulation. Keep the old comparison as evidence of why you changed it. For final system tests, follow section 6.5: the component runner is a starting point, not an automatic full-chip replacement.
