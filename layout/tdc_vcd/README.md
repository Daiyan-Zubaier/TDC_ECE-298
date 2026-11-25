# Routed VCTRL macro

The completed **40 × 40 µm** layout is in [final/](final/). Open that revision in a **new Magic session**:

```sh
make vctrl-open
# Equivalent:
./tools/layout --workdir layout/tdc_vcd/final magic tdc_vcd.mag
```

Verification: **0 full Magic DRC markers, 0 KLayout markers across 63 reports including antenna, matching transistor and RC-connectivity LVS, and 20 electrical comparisons with valid settled output levels**. At TT/3.3 V/25 °C and VCTRL=2.8 V, extracted delay is 1.500132 ns with 5 fF and 1.506432 ns with the schematic Vernier/status loads. Halving the maximum timestep changes those delays by 0.327 ps and 0.335 ps. See the [measured table](final/electrical.md).

Your previously open `work/tdc_vcd.mag` still contains the original editing state. It was preserved, including a backup at `work/original/tdc_vcd.mag`. Loading an identically named cell in an existing Magic session can reuse the old in-memory cell; the new-session command above avoids that ambiguity.

## Why the original layout had DRC errors

The saved layout produced **seven Magic markers**:

| Rule | Markers | Cause and correction |
|---|---:|---|
| V1.4, Metal2 enclosure of Via1 | 6 | Metal2 stopped at the edges of the two Via1 shapes. Each new via has a real Metal2 landing with enclosure on all sides. |
| M1.2a, Metal1 spacing < 0.23 µm | 1 | The enlarged landing at the second delay input approached adjacent cell metal. The new 0.26 µm Via1 cuts and fitting Metal1 landings stay within the real pins. |

The original 0.4 µm via shapes were too large for those small pin landing areas. The delay output's Metal1 stripe is only 0.37 µm wide. Its new landing is 0.36 µm wide with 0.05 µm side enclosure and 0.07 µm end enclosure around a 0.26 µm cut. The input landings are 0.4 × 0.4 µm.

The original layout also lacked complete signal/supply routing and top-level ports. DRC alone cannot detect all missing connections; transistor-level LVS checks those.

## What was routed

[route.tcl](route.tcl) is the complete placement and routing source. This is explicit custom routing with Magic commands; no automatic router was used for the macro.

| Instance | Origin (µm) | Supply |
|---|---|---|
| delay_1, dlya_1 | (5, 5) | VCTRL |
| delay_2, dlya_1 | (11.16, 5) | VCTRL |
| restore_level, buf_4 | (21, 5) | VPWR |
| tap_vctrl, filltie | (3.88, 5) | VCTRL |
| tap_core, filltie | (28.84, 5) | VPWR |

All five placements preserve your saved coordinates and orientation. The delay wells end at x=17.75 µm; the core well starts at x=20.57 µm, leaving **2.82 µm**. The foundry's different-potential outside-DNWELL rule for these 5 V devices is 1.7 µm. No common deep N-well was added. [GF180 N-well rules](https://gf180mcu-pdk.readthedocs.io/en/latest/physical_verification/design_manual/drm_07_05.html)

Signals use Metal2 with Via1 connections to the cells' Metal1 pins. The delays share their existing VCTRL rail and tap; the buffer has its own VPWR rail and tap. Ground uses a continuous Metal1 rail across the gap. VCTRL and VPWR use separate 1 µm Metal2 supply trunks with paired vias. VPWR/VGND connect through Via2 to the Metal3 boundary stripes. VCTRL remains an analog supply pin, separate from the core power grid.

The five boundary ports retain the original reservation locations: I and Z at y=10–11 µm, VCTRL at y=28–29 µm, VPWR at y=38–39 µm, VGND at y=1–2 µm. The real LEF includes the routed geometry, complete Metal1/Metal2 obstructions, and three small metal access extensions beside the exposed pins. OpenROAD reads the resulting macro as 40 × 40 µm with five terminals.

![Actual routed GDS, with Metal2 in cyan and Metal3 in gold](final/preview.png)

## Exact commands and checks

The final bundle was generated from the repository root with:

```sh
python3 scripts/build_vctrl_macro.py --out layout/tdc_vcd/final --jobs 4
```

To repeat all checks without overwriting the finished layout:

```sh
make vctrl-macro VCTRL_OUT=build/vctrl_check_v2 JOBS=4
```

Use a fresh output directory each time. [final/commands.json](final/commands.json) records every executed tool argument and the exact Tcl input. [final/verification.json](final/verification.json) binds the checks to input/output hashes and records electrical measurements.

The routing step is equivalent to the following, in a new directory:

```sh
mkdir -p build/vctrl_route_only
./tools/layout --workdir build/vctrl_route_only magic -dnull -noconsole <<'TCL'
source ../../layout/tdc_vcd/route.tcl
quit -noprompt
TCL
```

Inside Magic, the script uses `box values ...um`, `getcell`, `identify`, `paint metal1`, `paint metal2`, `paint metal3`, `paint via1`, `paint via2`, `label`, and `port make/class/use`. For example, the first input landing is made by `via1_at 6.25 6.41`, whose helper paints both metal enclosures before painting the via. It then runs:

```tcl
drc style drc(full)
drc check
drc catchup
drc list count total
gds write tdc_vcd.gds
lef write tdc_vcd.lef -hide
```

The full builder additionally:

1. Checks GDS against the original library polygons, measures well spacing, completes LEF access rectangles, checks all metal is represented in the LEF, and reads the LEF with OpenROAD.
2. Imports the **exported GDS** into fresh Magic and runs full Magic DRC again.
3. Runs [extract.tcl](extract.tcl), then Netgen against `synth/tdc_vcd.spice` plus pinned library SPICE. There are 28 MOS devices, reduced by Netgen's parallel-device merging to 20 equivalent devices, with 14 nets.
4. Extracts RC on **all 14 nets**, including supplies and ground: 28 MOS devices, 173 resistors and 140 capacitors. A second LVS collapses only extracted wire resistors and omits capacitors to check that RC processing retained the topology.
5. Runs the pinned KLayout variant-D deck with FEOL, BEOL, connectivity, off-grid and antenna checks enabled. It counts actual `.lyrdb` markers. Full-chip density remains an integration check.
6. Runs prelayout/extracted comparisons at TT/3.3 V/25 °C, FF/3.6 V/−40 °C and SS/3.0 V/125 °C; VCTRL=2.0, 2.8 and 3.0 V; both 5 fF and schematic Vernier/status/encoder loads. Nominal cases also repeat with 2.5 ps rather than 5 ps maximum timestep. Both supply currents and integrated charges are measured.

The independent DRC invocation is:

```sh
export PDK_ROOT="${PDK_ROOT:-$HOME/.local/share/tdc-tools/pdk}"
./tools/layout python3 "$PDK_ROOT/gf180mcuD/libs.tech/klayout/tech/drc/run_drc.py" \
  --path="$PWD/layout/tdc_vcd/final/tdc_vcd.gds" --variant=D \
  --topcell=tdc_vcd --mp=4 --antenna --run_dir="$PWD/build/vctrl_drc_recheck"
```

Magic 8.3.623 crashed during resistance extraction when the flattened macro retained inherited child labels. The extraction script uses `flatten -nolabels` on a copy, restores only the five real boundary ports, and checks connectivity with LVS. This removes the reproducible crash without changing geometry. The editable hierarchy and original library masters remain intact.

## Integration scope

[macro.json](macro.json) selects the real GDS/LEF and interface-only Liberty for subsequent layout runs. The root-level `tdc_vcd.lef` and `tdc_vcd.lib` remain historical reservation inputs. The complete parent block has now been routed with this macro; see [the routed block and its checks](../routed/README.md). The existing `build/layout/latest` checkpoint is retained as history; open `layout/routed/final/` for the completed route.

The Liberty interface still has placeholder capacitances/limits and **no characterized analog timing arcs**. The macro comparisons above use extracted macro RC with ideal external supplies; their loaded case uses schematic surrounding cells. The separate routed-block simulations include extracted surrounding signal wires. Density, pad/switch impedance, system calibration and final reliability review remain separate work. A low VCTRL can increase static core current in the existing restoring buffer; consult the measured currents before choosing its operating range.
