# Archived nine-stage TDC route

This directory records the nine-stage `tdc_routed_v6` layout. For the current 13-stage GDS, LEF and measurements, see the [project README](../../README.md).

The digital controller, STOP/medium line, standalone Vernier and VCTRL macro are connected and routed. The footprint is 346.64 × 325.36 µm (the 1×2 analog template).

[Labeled floorplan (PNG)](floorplan.png) · [Vector floorplan (SVG)](floorplan.svg) · [Actual routed metal view](final/preview.png). The floorplan uses the final DEF coordinates and PDK LEF cell dimensions. Rebuild it with `TDC_BACKEND=native ./tools/run python3 scripts/render_floorplan.py` (requires Matplotlib and the installed GF180 PDK).

![Final TDC floorplan](floorplan.png)

The checked deliverables and reports are in [`final/`](final/), with the complete record in [`final/verification.json`](final/verification.json).

**Electrical result:** all five selected transistor transaction decks pass. External and repeated shots return `0x35`. Fine mode at **VCTRL=3.1 V** returns **`0x08`**, with identical bits at 25 ps and 12.5 ps maximum timesteps. Missing STOP correctly returns DONE + ERROR without changing the byte. The original 2.8 V fine point saturates and reports ERROR; its full result is retained separately. See [`final/electrical.md`](final/electrical.md). These are simulated operating points, not approved external pad-voltage limits.

This completes block routing. Dense extracted calibration, PVT/mismatch/aperture analysis, realistic pad/switch/source impedance, power-grid IR/EM and current shuttle precheck remain before fabrication. Nothing was submitted or published.

## What changed

- Integrated the real 40 × 40 µm VCTRL GDS/LEF. UA0 reaches its two delay-cell supplies; the restoring buffer uses core power.
- Fixed 85 measurement/boundary cells on legal sites. Medium stages use three rows and 19.60 µm columns. The Vernier fast chain uses alternating 9.52/10.08 µm gaps; comparator and slow cells occupy alternating rows. Four existing well taps move to legal gaps, retaining a maximum 39.20 µm tap pitch.
- Routed the complete block using OpenROAD, with only `clk` included in CTS. The event/capture/delay networks keep their original topology and cell strengths.
- Used an 8× clock root and a 0.16 pF CTS characterization ceiling. Applied five reviewed, logic-equivalent drive-strength changes to ordinary digital drivers to close slow-corner timing/slew. No measurement cell was resized.
- Added one antenna diode at STOP. Its transistor model is included in functional routed simulations.
- Replaced generic analog-port digital driver/load constraints with `src/tdc_base.sdc`. Enabled Magic's short-resistor export so the intentionally aliased ENA/output-enable ports retain their names for LVS.
- Corrected the top LEF: an internal ground strap is an obstruction, while the full-height supply straps remain exported power pins. The GDS is unchanged and all six local template/interface checks pass.

The branch available locally was **`origin/medium-line-layout`**, commit `0eaea0a153b6be5a72924f449c4c04b843b88a01`. Its repeated-column and three-row Vernier pattern informed the placement. Its medium GDS has one delay cell per tap; the current circuit has two. No incompatible old geometry was imported. [`../placement/branch_reuse.json`](../placement/branch_reuse.json) records the exact files inspected and their hashes.

The first complete route passed DRC/LVS and digital timing but saturated the fine demonstration at both 2.8 and 3.3 V. Extracted waveforms showed that wire loading slowed the weak fast chain while VCTRL extraction increased its launch delay. [`refine_fine_placement.py`](../../scripts/refine_fine_placement.py) shortens the fast-chain wires and folds the other rows around them. Cell types and signal connectivity remain unchanged. Fine operating voltage and raw-code calibration must therefore come from routed results, separately from the prelayout 2.8 V example.

## Commands used

The entire route can now be repeated in a fresh directory:

```sh
make layout-route NETLISTS=prebuilt JOBS=2 ROUTE_TAG=my_new_route
```

[`../../scripts/route_tdc.py`](../../scripts/route_tdc.py) records every subprocess argument in `build/routed_tdc/<tag>/commands.json`. It executes these stages:

1. Prepare the analog template and real macro views; run LibreLane through `Odb.AddRoutingObstructions` to create the floorplan/PDN.
2. Run [`plan_measurement_cells.py`](../../scripts/plan_measurement_cells.py) in OpenROAD Python to fix the 85 cells, checking row/site legality and overlap with taps/macro.
3. Run global placement, then digital repair and CTS through `OpenROAD.ResizerTimingPostCTS`.
4. Run [`repair_routed_loads.py`](../../scripts/repair_routed_loads.py), checking every changed cell's pin connections are identical.
5. Run [`refine_fine_placement.py`](../../scripts/refine_fine_placement.py), checking site legality, fixed-cell overlap, retained cell types and well-tap spacing.
6. Resume at `OpenROAD.DetailedPlacement`, preserving the existing clock tree and reviewed drive strengths, then finish routing/extraction/checks.
7. Run [`finish_top_lef.py`](../../scripts/finish_top_lef.py) to expose only boundary supply straps and verify their coverage by actual GDS metal.

The actual OpenROAD routing commands in the run logs were:

```tcl
configure_cts_characterization -max_cap 1.6e-13
clock_tree_synthesis \
    -buf_list {gf180mcu_fd_sc_mcu7t5v0__clkbuf_2 gf180mcu_fd_sc_mcu7t5v0__clkbuf_4 gf180mcu_fd_sc_mcu7t5v0__clkbuf_8} \
    -root_buf gf180mcu_fd_sc_mcu7t5v0__clkbuf_8 \
    -sink_clustering_enable -apply_ndr half
detailed_placement -max_displacement {500 100}
global_route -congestion_iterations 50 -verbose -allow_congestion
detailed_route -droute_end_iter 64 -or_seed 42 -verbose 1 -output_drc <report-path>
check_antennas
```

The flow supplies libraries, constraints, routing layers and the database before these commands. They are not a standalone script. Signal routing is limited to Metal2–Metal4. The VCTRL macro's own hand-authored routing commands remain in [`../tdc_vcd/route.tcl`](../tdc_vcd/route.tcl).

The selected route is `src/runs/tdc_routed_v6`. A clean rerun using `scripts/route_tdc.py --tag tdc_reproduce_v6 --jobs 2` reproduced its polygon geometry and timing results; GDS timestamps naturally differ.

To repeat the electrical checks, use fresh output directories:

```sh
./tools/layout openroad -python -exit scripts/export_routed_spice.py \
  --state src/runs/tdc_routed_v6/37-misc-reportmanufacturability/state_out.json \
  --spef src/runs/tdc_routed_v6/19-openroad-rcx/nom/tt_um_tdc.nom.spef \
  --library "$HOME/.local/share/tdc-tools/pdk/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/spice/gf180mcu_fd_sc_mcu7t5v0.spice" \
  --out build/routed_tdc/recheck_spice
./tools/run python3 scripts/simulate_routed.py \
  --circuit build/routed_tdc/recheck_spice/circuit.spice \
  --out build/routed_tdc/recheck_protocol --jobs 3 \
  --cases external repeat timeout fine
./tools/run python3 scripts/simulate_routed_bias.py --bias 3.1 \
  --circuit build/routed_tdc/recheck_spice/circuit.spice \
  --out build/routed_tdc/recheck_fine --jobs 2 --cases fine_half fine
python3 scripts/combine_routed_results.py \
  --protocol build/routed_tdc/recheck_protocol \
  --fine build/routed_tdc/recheck_fine --out build/routed_tdc/recheck_results
```

The five selected transaction decks use 3.1 V for fine mode and retain the original-bias fine transaction as a separate diagnostic. The collector requires successful per-case assertions, matching model/deck/waveform hashes, valid measurement snapshots, and identical fine/half-step results. Large raw waveform/table files were removed during repository cleanup; rerun the electrical checks above to regenerate them. The final bundle retains decks, logs, results, source hashes, nine-corner SDF and min/nom/max SPEF.

## Checks and their scope

- Magic full DRC: **0**. Independent KLayout GF180 D DRC: **63 clean databases**, including antenna, excluding density.
- Transistor LVS: **0 errors**. Magic/KLayout streamout polygons match; all **68** referenced library/macro cell geometries match their originals.
- All **85** final planned cell positions/orientations/types are unchanged by routing. All **12,462** ODB supply pins are connected correctly; no multi-terminal signal net lacks a route.
- The pinned Tiny Tapeout checks for pins, boundary, power ports, allowed layers, cell names and analog-pin use all pass. This is a local subset of the shuttle precheck, whose remaining checks still need the submission environment.
- Routed min/nom/max RC × TT/FF/SS timing: worst setup **+0.721990 ns**, worst hold **+0.189275 ns** at a 20 ns reference period. **0 slew and capacitance violations**. All 29 capture-to-result max/min path collections pass at every corner.
- The routed netlist passes both cocotb protocol tests. Those use explicitly identified timing surrogates; they are distinct from transistor simulation.
- [`export_routed_spice.py`](../../scripts/export_routed_spice.py) checks every **1,559 SPEF cell pin**, retains **1,676 wire resistors / 4,976 wire capacitors**, and instantiates the real mapped transistor cells plus the extracted VCTRL macro. It de-duplicates coupling capacitors and checks resistive connectivity of every routed net.
- [`simulate_routed.py`](../../scripts/simulate_routed.py) runs external, fine, repeated-shot, timeout and half-step fine transactions with the existing protocol/snapshot assertions. See the saved results for the measured raw codes; no schematic calibration value is presented as a routed resolution.

The shared capture output intentionally retains **21 sinks**, exceeding the generic fanout target of ten. The routed slew/cap checks pass. Buffering that network would change the measurement architecture; its aperture/skew remains an electrical-calibration concern.

Functional transistor simulations assume ideal top-level rails and vendor standard-cell internal models. Supply-only fillers cannot affect signal behavior under those ideal rails and are omitted, with counts recorded. Therefore their source-current plots are **not whole-block current estimates**. The VCTRL macro retains its device and wire RC. The STOP antenna diode is included. The simulations use ngspice's KLU solver and Gear2 integration and observe actual physical nodes directly. Exporter/solver regression evidence from the earlier reference circuit is retained separately from the current route's functional results.

## Open the finished layout

```sh
./tools/layout openroad -gui layout/routed/open.tcl
# Or inspect the streamed geometry:
./tools/layout klayout layout/routed/final/tt_um_tdc.gds
```

[`final/preview.png`](final/preview.png), [`final/medium.png`](final/medium.png) and [`final/fine_vctrl.png`](final/fine_vctrl.png) render the real GDS. Cyan is Metal2, gold Metal3, and purple Metal4. The old `build/layout/latest` placement checkpoint is retained; use the explicit final views above for this completed route.
