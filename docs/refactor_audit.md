# Workflow audit and implementation changes

The initial inspection covered the branch/worktree, every RTL module, synthesis/export code, generated SPICE and gate netlists, Xschem circuits/symbols/testbenches, digital tests, characterization/report scripts, existing result records, Tiny Tapeout configuration and physical constraints. No architecture change was requested or introduced.

The work resumed on `top-level-schems` at `0155ac6`. The original checkout had been switched to `delete` and contained unresolved add/add conflicts and other edits. To preserve those changes, the refactor uses a separate sibling worktree, `TDC_ECE-298-refactor`, on `top-level-schems`. No commit or push was made by this workflow refactor.

## Findings resolved

| Before | Implemented correction |
|---|---|
| VCTRL was a Verilog black box and extracted from a schematic into `synth/` | `src/tdc_vcd.v` explicitly instantiates both adjustable-supply cells and the core restorer; SPICE is generated from it |
| Teaching medium chain: one `dlyc_1` and `dffq_4` per tap; system: two `dlyc_1` and `dffq_1` | Factor the system chain into shared structural `tdc_medium`; preserve the old drawing as reference-only |
| Standalone rising-edge/synchronous-reset teaching counter differed from system | Shared behavioral `tdc_coarse_counter` preserves the system's four-bit falling-edge/arm-reset behavior |
| Medium decoder duplicated the encoder's population-count and validity logic | System wrapper uses the same preserved `therm_encoder` module as the component bench |
| Exporter hardwired every VDD/VNW pin to the core rail | Preserve explicit cell connections; fill only missing mapped-logic supplies; assert VCTRL and well connectivity |
| Counts alone checked some timing macros | Compare cell types and complete port/pin connectivity before and after optimization, plus fixed boundary buffers |
| Generated internal nodes were opaque numeric nets | Export stable source-derived names and a per-module node/instance manifest |
| Symbols descended into hand-drawn implementations | Generated primitive symbols reference shared SPICE directly; headless Xschem checks every instance argument |
| Docker was mandatory and synthesis always reran | Explicit native/backend configuration, user-local Python setup, checked prebuilt-netlist mode |
| System evidence was a reset OP plus functional protocol tests | Add actual complete-core transistor transaction decks/assertions, separately labeled from RTL and host replay |
| Sparse and older evidence could appear to be current | Separate `reports/current/` from historical reports; retain source, circuit, waveform and PDK hashes |
| `.save` could omit a vector used by `.meas` | Bench generation includes every measured voltage automatically; missing results fail verification |

The generated VCTRL macro has the same three cells and electrical connections as the inspected schematic. The medium hierarchy refactor likewise preserves the original **system** connectivity. The original drawings, teaching counter, historical synthesis snapshots and previous report figures remain available. The one-line escaped instance identifier `\medium` preserves the existing name while avoiding the Verilog `medium` strength keyword in Icarus.

A 7 ns interval now produces medium code 3 in the authoritative component circuit rather than the teaching bench's historical code 6. That is the expected consequence of simulating the system's two-cell tap spacing. The loaded nominal fine component produces code 2 for a 400 ps input separation. Component and system bias-to-code values can differ because input slew, launch circuitry and output loading are different; shared circuit definitions do not imply identical electrical boundary conditions.

## Electrical and architectural concerns retained

The synchronous START requirement remains essential. An asynchronous edge is not timestamped; a held request waits for a reference rising edge, a short pulse can be missed, and a near-edge transition can violate setup/hold. The functional regression demonstrates sampling behavior but does not model metastability.

STOP capture can defer near a reference edge. The last accepted capture is edge 15 (300 ns at 50 MHz); the nominal counter period of 320 ns is not the valid measurement range. Actual pad/input/aperture margins need electrical characterization. The watchdog and coarse capture must be checked together after layout; a metastable capture can invalidate the ideal matched-handshake reasoning.

VCTRL powers a well-isolated island. Reduced supply can create excessive static current in the core-powered restoring buffer even if its output reaches valid logic levels. The ideal sources used in simulations can both source and sink arbitrary current, masking pad/switch impedance and power-sequencing problems. No external current or voltage rating is inferred from these sweeps.

Final-stage loading is intentionally unchanged and nonuniform. Prelayout differential cell delays do not establish post-layout resolution. Correlated process corners do not replace mismatch Monte Carlo or metastability statistics. Mode 1 is an internal demonstration and does not refine MODE 0's external interval.

The existing 40×40 µm island LEF/Liberty is a reservation without GDS or characterized timing arcs. Placement/CTS was rerun for the refactored hierarchy and preservation checks pass; the current checkpoint still has nine SS slew violations and one fanout violation per timing corner. See [layout.md](layout.md) for current metrics. Neither this checkpoint nor historical placement is layout signoff.
