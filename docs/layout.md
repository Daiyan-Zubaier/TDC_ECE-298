# Physical implementation requirements

The intended allocation remains **1×2 GF180 analog tiles with one analog pin**. The pinned Tiny Tapeout analog DEF gives the project a 346.64×325.36 µm footprint. This does not verify shuttle-specific pad voltage/current limits or an allocation beyond the user's stated tile/pin count. The [Tiny Tapeout analog documentation](https://tinytapeout.com/specs/analog/) distinguishes analog-pin use and switch/pad constraints; do not apply SKY130-specific ratings to GF180.

No current routed/extracted/DRC/LVS-clean layout is supplied. The refactored hierarchy was rerun through placement and CTS, using the existing 40×40 µm island reservation. This preliminary checkpoint contains **1,378 instances, 20,138.5 µm² instance area and 18.6586% utilization**. The 54-cell endpoint and 27-cell Vernier retain their exact types and internal connections; UA0 still directly reaches VCTRL. Placed functional protocol tests pass with explicitly identified timing surrogates.

| Digital timing corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Fanout violations |
|---|---:|---:|---:|---:|
| TT, 3.3 V, 25 °C | 5.95614 | 0.52802 | 0 | 1 |
| FF, 3.6 V, −40 °C | 7.51316 | 0.18448 | 0 | 1 |
| SS, 3.0 V, 125 °C | 2.13658 | 1.37175 | 9 | 1 |

These values come from the explicit three-corner audit in `build/layout_audit/timing.json`. The flow checkpoint’s aggregated state can retain earlier values for corners not rerun in its last step; do not substitute those stale metrics for this audit. There are no reported capacitance violations in the audit. Positive digital slack does not establish analog timing accuracy. The SS slew and fanout violations remain unresolved. `build/layout/latest` identifies the current checkpoint; `build/layout_audit/preservation.json` records the checked netlist and circuit hashes. Historical 1,336-instance numbers remain in older reports and do not describe this run.

## Delay and capture structures

Keep all explicitly instantiated measurement cells at their exact types/strengths. The frontend contains two `dffrnq_4`, four coarse `dffq_1`, and a medium child containing 32 `dlyc_1` plus 16 `dffq_1`. The Vernier has nine each of `dlya_4`, `dlya_1`, `dffq_1`. Four top-level `buf_4` boundary drivers are fixed. `keep`, `keep_hierarchy`, the excluded delay-cell pattern and `RSZ_DONT_TOUCH_RX` preserve these through the intended synthesis/repair flow. Preservation must be rechecked after placement, CTS and routing; the settings alone are not evidence.

Place medium cells in physical propagation order with repeated short interconnect and consistent capture loading. Place slow and fast Vernier chains together, with comparable stage routes and comparator proximity. Route each comparison's D/CLK paths deliberately and minimize differential parasitics. Keep matching metal/via patterns where practical. The terminal stages retain lighter loading; characterize their actual bins. No automatic placement constraint currently guarantees that geometry. Manual floorplanning or placement scripts with reviewed cell coordinates remain required.

Only `clk` is a reference clock for CTS. The STOP event, held capture net and Vernier comparator clocks are measurement signals, not clocks to balance or repair for conventional timing closure. Do not insert clock buffers into them as an unreviewed optimization. Preserve the original capture fanout and separately assess its slew and aperture.

## Asynchronous constraints

`src/tdc_pnr.sdc` and `src/tdc.sdc` retain the reference-clock constraint and targeted asynchronous comparison exceptions. START keeps normal synchronous input timing. The held snapshot bound is 100 ns, with 16 controller settle clocks; it is a bundled-data timing requirement, not a resolution specification. The 29 source snapshot pins are four coarse, 16 medium and nine fine outputs. The constraints fail if those collections or the result/ERROR destinations are missing.

Exceptions to capture D pins do not remove the need for transistor-level aperture, recovery/removal, metastability and reset-release analysis. STOP and analog-path delays must not be interpreted as STA-validated timing arcs. MODE's qualified gate exception must continue to exclude only MODE, never START. After hierarchy changes, inspect resolved collections and timing reports; do not broaden false paths to silence errors.

## VCTRL island

The layout source is **`src/tdc_vcd.v`**, with the generated SPICE as its electrical reference. The two `dlya_1` cells connect both VDD and VNW to VCTRL. Their VSS/VPW connect to ground. The `buf_4` connects VDD/VNW to core VPWR and its VSS/VPW to ground. Do not connect VCTRL to the parent power grid or abut differently biased n-wells/standard-cell rails as though they were one supply. Review the actual cell GDS, tap structures, required well spacing, substrate paths and guard/isolation requirements with the GF180 rules.

`layout/tdc_vcd/` remains a **40×40 µm reservation**. Its LEF describes proposed access and obstruction geometry, and its Liberty intentionally lacks analog timing arcs. `make synth` generates `synth/tdc_vcd_blackbox.v` from the authoritative port list for this placement view. `prepare_analog_layout.py` references that generated view, excludes the structural VCD from digital macro synthesis, and retains the existing analog DEF/placement configuration. It does not produce real island GDS.

UA0 carries supply current to the island. Verify the shuttle pad, analog switch, routing resistance and acceptable source/sink current. Include them in extracted simulations. Study source impedance, droop, supply sequencing, possible current return, idle/high static consumption and local decoupling. The present restoring buffer is a standard buffer, not a characterized level shifter. A valid output voltage in an ideal-source transient does not prove acceptable power or reliability across VCTRL.

## Remaining flow

1. Finish and review manual island geometry/well isolation; generate real LEF/GDS.
2. Constrain/place the medium and slow/fast chains and capture cells; review tap loads and routes.
3. Run `make layout-start`, then `make physical-check PLACED_NETLIST=<current netlist>`. Audit resolved constraints and retained cell types/connectivity. Old placement paths from the previous hierarchy are not valid inputs.
4. Finish routing; repeat preservation checks and electrical slew/fanout/power review.
5. Extract parasitics for the island and complete measurement paths, including pad/switch loading. Regenerate calibration data and rerun component/system/aperture/PVT/mismatch tests against extracted circuits.
6. Complete macro and top-level DRC, LVS, antenna, power/connectivity checks, timing review and Tiny Tapeout precheck. The manual GitHub custom-GDS workflow must receive the real checked top-level artifacts.

Do not submit the reservation, interface stub or schematic-only netlist as a completed physical implementation.
