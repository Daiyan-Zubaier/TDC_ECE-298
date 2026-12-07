# Design and verification of the GF180 time-to-digital converter

The final chip answers two timing questions. In external mode it measures from a clock-aligned START to an asynchronous STOP. In fine mode it measures where one internally generated edge catches another. Both modes share a controller and an eight-bit result port. The fine result belongs to a separate experiment and cannot be appended to an external measurement. [Operating sequence and pinout](info.md) · [Top-level RTL](../src/project.v)

At 50 MHz, a 47.4 ns external shot produced **0x35** on the routed design. In that byte, 3 selects the third reference edge and 5 is the medium thermometer count. The internal experiment at 3.1 V produced **0x0A**, meaning the fast edge first won at comparator 10. At 2.4 V the same experiment reached the end of the line without a catch. These three outputs explain why the project exports a raw byte *and* an error flag.

| Question | Where to look |
| --- | --- |
| How did the proposed two-endpoint instrument become a single-STOP converter? | [Architecture history](#how-the-scope-changed) |
| How does a particular STOP become a byte, and what happens near an edge? | [External readout](#external-measurement-and-readout) · [Routed external measurements](#routed-external-measurements) |
| Why did the Vernier need four extra stages? | [Fine conversion](#fine-conversion-and-the-vctrl-supply) · [Voltage sweep and crossover](#where-the-fast-edge-catches-up) |
| What changed in layout, and which checks passed? | [Physical implementation](#physical-implementation) · [Route closure](#closing-the-thirteen-stage-route) |
| How much do process corners and mismatch change a bin? | [Transistor benches](#what-the-six-component-benches-measured) · [Mismatch and linearity](#local-mismatch-and-linearity) |
| Where are the original outputs? | [Transaction waveforms](#routed-transaction-waveforms) · [Historical figure collection](#historical-figure-collection) · [Data and reproduction](#data-and-reproduction) |

## How the scope changed

| Revision | Design choice and reason | Consequence |
| --- | --- | --- |
| Course proposal | Combine a 50 MHz coarse counter, a medium tapped line and fine Vernier interpolation. The counter supplies range, while the delay lines resolve fractions of a 20 ns period. Timestamping both asynchronous endpoints would preserve both phases for subtraction. | The eight-bit counter gave a nominal 5.12 µs wrap period. Approximately 200 ps resolution and a two-read, 16-bit result were targets. A dual delay-locked loop was a stretch goal, contingent on verifying the baseline. |
| Banked endpoints | Give each of 16 medium taps its own fine bank at each endpoint. This provided hardware at every possible medium region, where the fine stage needed two physical edges separated by the residue. | The implementation replicated 858 physical cells per endpoint before digital processing. The proposal had already identified area and verified residue transfer as conditions for keeping full interpolation. |
| Two-endpoint predecessor | Remove the replicated fine banks and retain a single internal Vernier experiment. Keep asynchronous START and STOP timestamps, an eight-bit counter, serial calibration, on-chip arithmetic and a two-byte readout. | Fine conversion could be tested independently. The chip still paid for two coarse/medium endpoints and the circuitry that scaled and formatted their difference. |
| Raw converter | Require a clock-aligned START, keep one STOP endpoint, reduce the counter to four bits, and return the raw fields in one read. Move scale, offset and bin calibration to the host. | On the same 1×2 footprint, the historical comparison went from 2,053 to 396 mapped leaf instances and from 79,380 to 19,809 µm² of placement instance area. These figures compare the preceding row with the **nine-stage raw revision**, before the later Vernier extension. |

The final trade was a shorter measurement span and a synchronous START in exchange for more space for the timing circuits. The 50 MHz reference survived every revision. The original 200 ps goal did not become a measured accuracy specification. [Original proposal and scope criteria](proposal.md) · [Historical architecture and area comparison](https://github.com/Daiyan-Zubaier/TDC_ECE-298/blob/185e1f5fd8b4a62110cfbd23d9d6d0b327c471c0/docs/architecture_changes.md)

### From two timestamps to one snapshot

![Original three-stage system and proposed two-byte interface](images/system_diagram.png)

The proposal's diagram puts a coarse counter, a medium line and a Vernier in one measurement path. If the START and STOP phases measured from their preceding reference edges are φₛ and φₜ, the proposed calculation is (Nₜ − Nₛ) × 20 ns + φₜ − φₛ. Even when the coarse difference is correct, either missing phase changes the result. The banked implementation paid for phase information twice. The raw architecture removes the first phase by defining START on a reference edge. It samples the *other end* of the STOP fraction, so its formula uses a subtraction.

| Reference periods and endpoint fractions | Tapped-line and Vernier principles |
| --- | --- |
| ![Reference periods and endpoint fractions](images/coarse.png) | ![Tapped-line and Vernier principles](images/time_delay_line.png) |

The left drawing shows the reference used to define the two fractions. On the right, a tapped line measures absolute propagation along one chain, while a Vernier measures the accumulated difference between two paths. The proposal credits the original delay-line illustration. [Figure source and proposal context](proposal.md)

![Full pre-routing placement of the banked architecture](figures/history/banked-placement.png)

| START bank detail | STOP bank detail |
| --- | --- |
| ![START bank detail](figures/history/banked-start.png) | ![STOP bank detail](figures/history/banked-stop.png) |

The blue and orange clusters belonged to separate endpoint banks on the 3×2 placement. Each side carried 16 fine banks. After the banks were removed, the next major area saving came from eliminating the entire START endpoint and formatted readout. Across the comparable 1×2 checkpoints, placement/CTS instance count fell from 3,384 to 1,336. That count includes physical cells that the 2,053-to-396 synthesis comparison excludes. [Historical area baseline](../results/design_history/architecture-baseline.json)

## External measurement and readout

**Define time zero at a rising clock edge.** Sampling START removes the need to measure its fractional phase. The coarse counter starts from zero and increments on falling edges, giving the count time to settle before rising-edge capture. A STOP-clocked flip-flop holds the event and launches the medium line. When the reference clock samples that held event, a common capture signal freezes the coarse bits and the line taps together. Passing STOP through a conventional synchronizer before launching the line would discard the phase the chip is trying to measure. [Coarse counter](../src/tdc_coarse_counter.v) · [STOP front end](../src/tdc_frontend.v)

**Measure the time remaining after STOP.** The proposal estimated tap delay from a nine-track library example at a specified slew and load. The implementation uses the GF180 seven-track library selected for the project, so its tap spacing had to be measured again. The medium line has 32 `dlyc_1` cells. A `dffq_1` samples after each pair, giving 16 observations with two cell delays between taps. The original teaching schematic used one delay cell per tap and different sampling loads. Characterizing the shared two-cell implementation makes the component measurements applicable to the system. A valid pattern has a run of high taps followed by low taps. The encoder counts the high taps, flags a reversed transition as a bubble, and rejects all 16 high because that count would wrap in four bits. [Medium line](../src/tdc_medium.v) · [Medium encoder](../src/therm_encoder.v) · [Schematic comparison](https://github.com/Daiyan-Zubaier/TDC_ECE-298/blob/185e1f5fd8b4a62110cfbd23d9d6d0b327c471c0/docs/refactor_audit.md)

**Return one raw byte and calibrate it off chip.** In `CCCCMMMM`, C includes the fraction of the last cycle *after* STOP. Subtracting the measured delay for M removes that fraction. A host lookup table can represent unequal bin widths and can be updated for a different device or operating condition. Removing the serial calibration registers, multiply/divide logic, decimal formatter and byte-select mux also eliminated a second read during which the host had to preserve the transaction. The routed phase/aperture data illustrate why calibration matters: a fit over 41 points gave 2.345 ns per medium code with a −0.306 ns offset. [Host decoder](../scripts/decode_raw.py) · [Routed fit and individual points](../results/vernier13/sweeps/summary.md)

**Reject ambiguous transactions.** The 320 ns counter wrap sets a hard boundary. The watchdog gives timeout priority at edge 16 so a late STOP cannot alias to a short interval. Start and capture indications have matched synchronization delays so the controller's age comparison tracks the shot. It waits 16 clocks for the captured data to settle and 16 clocks for clearing before rearming. MODE changes between shots, START must be sampled low to retrigger, and an error preserves the last successful byte. DONE, BUSY and ERROR let the host distinguish a fresh result, a repeat value and a failed shot. [Controller](../src/tdc_controller.v) · [Protocol tests](../test/test.py)

### A shot from the host's point of view

| Stage | What the circuit records | What the host can infer |
| --- | --- | --- |
| Arm | Reset release is synchronized. CLEAR lets the delay lines return to their initial state. Idle MODE is synchronized before arming. | Hold START and STOP low for the documented 22 clocks after reset or a mode change. |
| Launch | START must be sampled high after a sampled low. The falling-edge counter advances once per reference period. The first accepted rising STOP launches a transition into 32 delay cells. | The time origin is the sampled reference edge. A START pulse wholly between rising edges can disappear. |
| Capture | The reference samples the held STOP event. Its captured edge clocks four coarse bits and sixteen medium taps together. | C identifies the reference cycle of capture. More asserted medium taps mean more time elapsed *after STOP*. |
| Settle and clear | The controller synchronizes the held indications, waits for SETTLE, then clears and rearms. A valid result updates the byte. | Read after DONE with BUSY low. On ERROR, the byte retains the last accepted value, which may be nonzero. |

For the saved **47.5 ns phase-sweep point**, STOP crossed its threshold at 657.510 ns. The internal launch crossed at 658.383 ns, 0.873 ns later. The reference edge at 670.010 ns captured the event, and the capture flip-flop output crossed at 671.804 ns. From the pins, STOP preceded the reference by 12.500 ns. From the internal launch, the margin was 11.627 ns. The medium pattern in tap order was `1111100000000000`; status in ERROR/BUSY/DONE bit order was `001`. Counting the five ones and combining them with C = 3 yields `00110101`. This explicitly accounts for the flip-flop and launch latencies a pin-to-pin ideal model omits. [Voltages, threshold times and checks for this point](../results/vernier13/sweeps/phase/phase_047p500ns/result.json)

![Single-STOP coarse and medium capture timing](figures/transactions/coarse-medium-capture.png)

## Fine conversion and the VCTRL supply

**Create a repeatable interval on chip.** The accepted START launches an edge directly into the slow line and through a delay generator into the fast line. This keeps the Vernier observable without duplicating endpoint banks or implementing a medium-to-fine residue selector. Each stage uses a `dlya_4` on the slow path, a `dlya_1` on the fast path and a flip-flop that samples the fast edge on the slow edge. Their *loaded delay difference* determines how much of the initial gap closes per stage. Valid comparator bits progress from zeros to ones. The zero count fits in the existing low nibble, and an all-zero record reports failure to catch up. [Vernier circuit](../src/tdc_vernier.v) · [Fine encoder](../src/fine_encoder.v)

**Vary the launch delay with a separate supply.** Two library delay cells take power and well bias from UA0. A core-powered buffer restores the delayed signal before it enters the core-powered Vernier. This concentrates voltage-dependent behavior in three characterized library cells and a single analog pin. It also replaces the earlier custom current-starved delay-cell concept. A 40 × 40 µm hard macro keeps the VCTRL wells and routing separate from the core rail. Inside the macro, each supply has its own well tap. The manually routed layout keeps 2.82 µm between the two N-wells. DRC checks their geometry, transistor LVS checks which rail reaches each cell, and extracted delay tests check the restored output under load. VCTRL must deliver switching current. Its pad impedance, current capability and permitted board voltages still need qualification. [Supply connections](../src/tdc_vcd.v) · [Macro layout and well isolation](../layout/tdc_vcd/README.md) · [Extracted electrical checks](../layout/tdc_vcd/final/electrical.md)

**Keep the experiment open-loop.** The proposed dual DLL would have needed two distinct delay targets, controlled delay lines, feedback and lock detection. The baseline could already test catch-up by sweeping the launch separation on UA0. Keeping that control external made the operating curve measurable at each corner, at the cost of leaving voltage and temperature compensation to calibration. [Proposed DLL acceptance criteria](proposal.md) · [Implemented delay generator](../src/tdc_vcd.v)

**Extend the line only after checking the routed circuit.** The archived nine-stage route saturated at 2.8 V but returned bin 8 at 3.1 V. Moving the macro from (30, 240) to (260, 40) µm brought it nearer UA0. The nine-stage trial at the new location saturated at both voltages. Adding four stages gave the fast edge more distance to catch up while preserving the cell types, medium line and four-bit readout. At nominal core supply, the 13-stage route returned bin 11 at 2.8 V and bin 10 at 3.1 V. The 2.4 V sweep point still saturated. More stages extended the usable interval range. They did not establish a smaller per-stage delay difference. [Archived nine-stage transactions](../layout/routed/final/electrical.md) · [Relocation and extension](https://github.com/Daiyan-Zubaier/TDC_ECE-298/commit/07d4d0b) · [Thirteen-stage VCTRL sweep](../results/vernier13/sweeps/vctrl_summary.md)

### The supply-controlled macro under load

| Three-cell macro placement | Finished macro routing |
| --- | --- |
| ![Three-cell macro placement](../layout/tdc_vcd/final/cells.png) | ![Finished macro routing](../layout/tdc_vcd/final/preview.png) |

The two adjustable-supply delay cells share VCTRL and ground. The restoring buffer has its own core supply and well tie. At its input a reduced high level can draw current even after the output has settled. Delay, settled levels, peak current and time-integrated charge therefore answer different electrical questions. The boundary pins also have to be physically reachable. Six enclosure markers and one spacing marker on the early drawing led to via landings sized for the actual pins. The final macro retained its original cell positions. [Layout corrections and dimensions](../layout/tdc_vcd/README.md)

![Prelayout and extracted macro delays and high-state current for both loads](figures/transactions/vctrl-corner-comparison.png)

| Macro observation | Measured values | Design implication |
| --- | --- | --- |
| Nominal process, 2.8 V, 5 fF | 0.938 ns before layout and 1.500 ns after extraction | Comparing the same cell sequence and load reveals about 0.563 ns extra delay. That delay changes how far behind the fast edge starts. |
| Nominal process, 2.8 V, schematic Vernier load | 0.943 ns before layout and 1.506 ns after extraction | This second load includes the attached circuitry. The full routed chip has a different launch path and wire loading again. |
| Fast and slow corners, 2.0 V, Vernier load | Extracted delay spans 1.546–4.457 ns. High-state core current is 76.36 µA at FF and 1.89 µA at SS. | High current and long delay need separate corner checks. The current includes the bench driver and load. |
| Nominal half-step check | Reducing maximum step from 5 to 2.5 ps changes extracted delay by 0.327 ps at 5 fF and 0.335 ps under the Vernier load. | The extraction-induced shift is much larger than the observed timestep sensitivity at these points. |

The 20 saved macro comparisons cover three control voltages, three process corners and two loads, plus two half-step repeats. The plotted current uses a logarithmic axis. All points use ideal supplies at the macro boundary. [Full numerical table](../layout/tdc_vcd/final/electrical.md)

## Physical implementation

- **Fix the cells whose delays carry information.** Synthesis and timing repair can preserve a logic function while changing its propagation delay. The design keeps the measurement hierarchy and boundary buffers, excludes the delay cells from general-purpose mapping, and checks cell types and pin connections after mapping. The floorplan fixes 97 instances across the STOP, Vernier and boundary circuits. Three repeated rows keep each medium-cell pair near its sampler. The Vernier starts near the macro output and folds the slow cells and comparators around the fast row. Alternating 9.52 and 10.08 µm steps keep the weaker fast path compact on the placement grid. [Synthesis checks](../scripts/synthesize.py) · [Placement plan](../scripts/plan_measurement_cells.py) · [Routed database checks](../scripts/check_routed_odb.py)
- **Build a clock tree for the reference clock.** Balancing STOP, launch, capture or comparator edges as ordinary clocks would change the measurement. The placement constraints keep them out of clock-tree synthesis. Timing analysis separately checks bounded paths from all 33 held snapshot bits to the eight result bits and ERROR. Reviewed digital drive-strength changes address slow-corner loads while preserving the measurement cells. Aperture at a comparator or STOP input requires transistor-level analysis. [Placement constraints](../src/tdc_pnr.sdc) · [Timing constraints](../src/tdc.sdc) · [Snapshot checks](../scripts/check_snapshot_paths.tcl) · [Digital drive repairs](../scripts/repair_routed_loads.py)
- **Integrate the macro and qualify the top-level views.** The 1×2 GF180 analog template provides a 346.64 × 325.36 µm block with one analog pin. OpenROAD uses the macro's LEF for placement and routing, the GDS supplies its geometry, and extracted SPICE supplies its electrical model. The top-level LEF exposes the boundary supply straps and marks internal metal as obstructions so an integrating router sees the intended power access. The final 13-stage route recorded zero Magic DRC, LVS and antenna errors, with worst setup and hold slack of +1.555 ns and +0.195 ns. The package under `layout/routed/final/` records an earlier nine-stage route. [Macro view selection](../layout/tdc_vcd/macro.json) · [LEF checks](../scripts/finish_top_lef.py) · [Current GDS](../gds/tt_um_tdc.gds) · [Current LEF](../lef/tt_um_tdc.lef)

### Closing the thirteen-stage route

![Final thirteen-stage top-level routed layout](figures/layout/vernier13_v6.png)

The top-level GDS and LEF in the repository correspond to `vernier13_v6`. The medium line keeps a 19.60 µm repeated column pitch on three rows. Stage zero of the fine line starts at x = 300.16 µm above the VCTRL macro. The odd-stage offset is 9.52 µm within a 19.60 µm pair pitch, giving the complementary 10.08 µm gap. Fixing all 39 fine cells preserves short connections to the weak fast chain. The final database audit found the intended coordinates and masters for all 97 fixed cells, checked 12,794 supply pins and found zero unrouted multi-terminal signal nets. Antenna repair released the placement status of the STOP launch flip-flop, whose coordinates and cell type still matched the plan. [Database audit](../results/vernier13/design_evidence/odb_audit.json)

| Routed attempt | Remaining flow failures | Interpretation |
| --- | --- | --- |
| Relocated nine-stage v2 → v3 | 12 slew violations → zero recorded failures | The v3 route closed digital checks but still saturated in both tested fine shots. |
| Thirteen-stage v3 → v4 → v5 | 6 → 11 → 4 slew violations | Extending the line changed placement and loading. Successive digital repairs did not improve every route monotonically. |
| Thirteen-stage v6 | Zero recorded flow failures | The final record includes nine reviewed digital drive-strength changes. The measurement stages kept their designated cells. |

| Relocated nine-stage v2 | Relocated nine-stage v3 |
| --- | --- |
| ![Relocated nine-stage v2](figures/layout/bottom_right_v2.png) | ![Relocated nine-stage v3](figures/layout/bottom_right_v3.png) |

| Thirteen-stage v3 | Thirteen-stage v4 |
| --- | --- |
| ![Thirteen-stage v3](figures/layout/vernier13_v3.png) | ![Thirteen-stage v4](figures/layout/vernier13_v4.png) |

![Thirteen-stage v5 before final slew closure](figures/layout/vernier13_v5.png)

The intermediate renders show how little a top-level picture says about electrical closure. The route summaries identify which attempt failed. The final repair record lists each changed driver and its connected pins, including an AND gate strengthened from `and3_1` to `and3_4` on the arm path and a buffer strengthened from `buf_1` to `buf_4` on a fanout branch. [Route attempts](../results/vernier13/design_evidence/route-iterations.json) · [Drive-strength changes](../results/vernier13/design_evidence/drive_eco.json)

| Extracted wire RC | TT setup / hold (ns) | FF setup / hold (ns) | SS setup / hold (ns) |
| --- | ---: | ---: | ---: |
| Minimum | 5.8094 / 0.5433 | 7.4957 / 0.1946 | 1.7447 / 1.3880 |
| Nominal | 5.7637 / 0.5470 | 7.4679 / 0.1962 | 1.6585 / 1.3938 |
| Maximum | 5.7091 / 0.5488 | 7.4347 / 0.1981 | 1.5552 / 1.3971 |

At the 20 ns constraint the worst setup case was maximum RC at slow process, 3.0 V and 125 °C. The worst hold case was minimum RC at fast process, 3.6 V and −40 °C. Each of the nine cases reported zero setup, hold, max-capacitance and max-slew violations. The snapshot audit separately checks the four coarse, sixteen medium and thirteen fine capture bits. Those are digital path checks. The STOP comparison close to the reference edge is an intentional asynchronous measurement and needs the transient sweep below. [Original STA output](../results/vernier13/design_evidence/sta.rpt) · [Machine-readable route metrics](../results/vernier13/design_evidence/metrics.json)

The analog model used for the full-block sweeps contains **527 SPEF nets, 1,766 wire resistors and 5,032 wire capacitors** plus transistor-level standard cells and the extracted VCTRL macro. Supply-only fillers were omitted under the ideal-rail assumption. The local Tiny Tapeout precheck report lists passes for pin labels, boundary, power pins, allowed layers, DRC, antenna, analog pins and Verilog syntax, among its 13 checks. That checklist carries no submission or fabrication receipt. [Export inventory](../results/vernier13/design_evidence/export.json) · [Local precheck output](../results/vernier13/design_evidence/local-precheck.md)

## What the verification choices establish

| Decision | Reason and evidence |
| --- | --- |
| Generate electrical benches from the same Verilog-derived circuits as the full design. | A standalone schematic can have different tap spacing, loading or supply connections. The manifest records cell connectivity, port order and artifact hashes. Encoder unit tests exhaust the 16-bit medium and 13-bit fine patterns. RTL and mapped simulations exercise the transaction protocol. Transistor benches then check the physical signal levels and delays. [Electrical library](../synth/README.md) · [Test coverage](../test/README.md) |
| Use routed signal RC and the extracted VCTRL macro, then repeat fine shots at half the timestep. | Wiring changes the relative arrival of the two edges. A large solver step can also move the apparent crossover. The 25 ps and 12.5 ps runs agreed on the captured bits at 2.8 and 3.1 V. The model uses ideal top-level rails and vendor cell models. [Routed model exporter](../scripts/export_routed_spice.py) · [Transaction and timestep checks](../scripts/simulate_routed.py) |
| Sweep STOP phase, capture boundary, VCTRL and process/voltage/temperature. | A single successful transaction can conceal a missed capture or a saturated line. Eight STOP points 400 to 50 ps before the tested clock boundary captured one cycle later than expected. The protocol can therefore return DONE without ERROR even when the capture slips. [Per-point corner and aperture results](../results/vernier13/sweeps/summary.md) |
| Test local mismatch separately from process corners and terminal loading. | The physical last stage lacks the input load of a following stage. A prelayout simulation variant adds a matching dummy input at each line end to study mismatch with more uniform loading. Across FF, SS, FS and SF the study used 32 seeds per line per corner, repeated the first seed, and checked that different seeds changed the delays. These arrival-time statistics omit comparator aperture and routed parasitics. [Monte Carlo method and data](../results/vernier13/monte_carlo/README.md) |

The routed sweeps establish operating points and identify boundary behavior. Calibrated silicon resolution, shot-to-shot jitter, pad and switch behavior under load, and power-grid IR/EM remain open. The raw interface preserves the quantities a later hardware calibration needs.

## What the six component benches measured

The prelayout component runs used the Verilog-derived thirteen-stage circuit library at TT, 3.3 V and 25 °C. Each PASS means that bench's assertions passed. The scope ranges from four counter outputs to 13 comparator voltages, so it matters which bench produced a number. [Measurements, checks, stimulus and model hashes for all six benches](../results/vernier13/design_evidence/components.json)

| Bench | Stimulus or observation | Measured output |
| --- | --- | --- |
| Counter | Reset, enable, falling edges and intervening rising edges | Four outputs reset to zero, advanced at the falling edge and held across the rising edge. |
| Medium | Capture a 7 ns input interval | Tap order begins `1110`; M = 3 with bubble and overflow clear. The second delay-cell output crossed at 7.188 ns absolute bench time, and the last at 40.041 ns. |
| Fine | Launch the fast input 400 ps after the slow input | First comparator saw the fast edge 243.5 ps late. At comparator 12 it was about 1.591 ns early. The settled bits were two zeros then eleven ones, giving F = 2. |
| Delay generator | VCTRL = 2.8 V, 5 fF output load | 0.938 ns propagation, 100.2 ps rise, 69.5 ps fall. The settled high was 3.3 V. |
| Loaded internal demo | Same VCTRL driving the schematic Vernier and status load | 0.943 ns propagation and bin 6. The routed whole chip at the same control voltage returned bin 11. |
| Encoders | Representative legal and invalid electrical patterns | Measured output voltages passed the code and status checks. Separate digital tests exhaust all 65,536 medium and 8,192 fine input patterns. |

| Falling-edge counter and reset | Medium taps and captured word |
| --- | --- |
| ![Falling-edge counter and reset](figures/components/coarse_counter_transient.png) | ![Medium taps and captured word](figures/components/medium_transient.png) |

Read the counter at stable times on either side of the edge. In the medium plot, the line continues to propagate after capture, while the sampled thermometer word stays fixed. Counting high voltages at the end of the transient instead of at the capture flops would give a different result.

| Fine-line node voltages and comparator bits | Loaded delay generator and internal conversion |
| --- | --- |
| ![Fine-line node voltages and comparator bits](figures/components/fine_transient.png) | ![Loaded delay generator and internal conversion](figures/components/demo_transient.png) |

The fast input starts later. Following the slow and fast node voltages at matching indices identifies the crossover. A comparator contributes a one only when its fast data has arrived in time for the slow clock. The loaded demo replaces the ideal 400 ps input offset with the actual generator delay, moving the crossover farther down the same chain.

| Propagation across the fine stages | Propagation across the medium taps |
| --- | --- |
| ![Propagation across the fine stages](figures/components/fine_propagation.png) | ![Propagation across the medium taps](figures/components/medium_propagation.png) |

The fine bench measures about 153 ps of slow-minus-fast propagation per stage averaged across stage-to-stage arrivals. In the medium line the two-cell sample spacing is about 2.19 ns at typical process. The former describes a difference of two delays in a fine experiment. The latter sets the scale for an external STOP measurement. Substituting one for the other would give a large error even if the byte were read correctly.

| Delay-generator transient and supply current | Host reconstruction from a component sample |
| --- | --- |
| ![Delay-generator transient and supply current](figures/components/vcd_transient.png) | ![Host reconstruction from a component sample](figures/components/host_reconstruction.png) |

The isolated VCTRL source delivered about 84 µA peak during the 2.8 V transition and about 0.200 pJ integrated over the 4–90 ns bench window. On the right, software reuses the same 7 ns medium sample at four coarse counts. For C = 3 and M = 3, the midpoint model gives 52.331 ns for a constructed 53 ns interval. The same −0.669 ns error repeats when whole periods are added. Those four estimates reuse one physical measurement. [Host replay rows](../results/vernier13/design_evidence/component_replay.csv)

## Routed external measurements

The routed sweep exercised nine corner transactions, 20 STOP phases and 21 capture-boundary points, for 50 completed simulations. A separate sweep measured 13 control voltages. All use the circuit whose SHA-256 begins `9e67f63a9d07`. The standard checks examine reset, output enables, BUSY, the held byte, post-shot rearming and the captured thermometer word. The analysis also asks whether capture occurred on the expected clock cycle. A transaction can satisfy the digital interface and still fail that timing check. [All 50 result records](../results/vernier13/sweeps/results.json) · [All 13 VCTRL records](../results/vernier13/sweeps/vctrl_results.json)

| Process, core and temperature | External byte for 47.4 ns | Internal fine byte | Missing STOP | VCTRL for external / fine runs |
| --- | --- | --- | --- | --- |
| TT, 3.3 V, 25 °C | 0x35 (C3 / M5) | 0x0A | 0x00 held, DONE + ERROR | 2.800 / 3.100 V |
| FF, 3.6 V, −40 °C | 0x39 (C3 / M9) | 0x09 | 0x00 held, DONE + ERROR | 3.055 / 3.382 V |
| SS, 3.0 V, 125 °C | 0x33 (C3 / M3) | 0x0A | 0x00 held, DONE + ERROR | 2.545 / 2.818 V |

The coarse count is 3 at all three corners. The same residual time fills nine medium taps at FF and three at SS. This is a direct reason to calibrate the delay line as well as the reference period. The corner sweep scaled VCTRL with core supply. The fine rows therefore combine process, voltage, temperature and control-voltage changes. They cannot isolate a process-only coefficient.

![Routed STOP phase, near-edge capture and reconstructed residual](figures/routed/phase-and-aperture.png)

### The transition from cycle 3 to cycle 4

At STOP intervals of 40.5 through 59.5 ns, sampled in 1 ns steps, C stayed at 3 while M fell from 8 to 0. The line had progressively less time to propagate before the same capture edge. The separate boundary sweep used 50 ps steps around 60 ns. At −450 ps the capture still used cycle 3. At −400 ps it moved to cycle 4. Eight points from −400 through −50 ps slipped by one cycle, and the status pins nevertheless indicated valid digital completion.

| STOP after START | Expected / captured C | M | Byte | Applied minus fitted time |
| ---: | --- | ---: | --- | ---: |
| 59.500 ns | 3 / 3 | 0 | 0x30 | -0.194 ns |
| 59.550 ns | 3 / 3 | 0 | 0x30 | -0.144 ns |
| 59.600 ns | 3 / 4 | 9 | 0x49 | +1.010 ns |
| 59.900 ns | 3 / 4 | 8 | 0x48 | -1.035 ns |
| 59.950 ns | 3 / 4 | 8 | 0x48 | -0.985 ns |
| 60.000 ns | 4 / 4 | 8 | 0x48 | -0.935 ns |
| 60.500 ns | 4 / 4 | 8 | 0x48 | -0.435 ns |

At −400 ps, STOP crossed at 669.610 ns but the internal launch crossed at 670.480 ns, after the intended 670.010 ns clock edge. The following capture allowed the taps roughly another period to fill. C increased and M also increased, partially compensating when the host subtracted the medium estimate. This explains how an off-by-one capture can coexist with a roughly 1 ns fitted residual. The fit uses the same 41 points being evaluated, with a typical medium coefficient of 2.3449 ns and offset of −0.3056 ns. Residuals span −1.035 to +1.260 ns on that set. Independent calibration data, repeated noisy events and a pad model would be needed to turn this exercise into an accuracy claim. [Boundary-point signals](../results/vernier13/sweeps/aperture/aperture_m400ps/result.json) · [Fit and complete per-point table](../results/vernier13/sweeps/summary.md)

## Where the fast edge catches up

![Stage-by-stage arrival gap and fine response to simulated control voltage](figures/routed/vernier-crossover.png)

In the upper graph a positive value means the fast edge is still **late** at that comparator. At 2.8 V it starts 1,426 ps late at stage 0. By stage 10 the gap is only +32 ps. At stage 11 it is −108 ps, so eleven leading zeros give F = 11. At 3.1 V the macro contributes about 162 ps less delay and the crossover occurs one stage earlier. Both cases close about 141 ps of gap per stage on average. The individual stage differences vary with placement and load. [Slow and fast arrival times for every stage](../results/vernier13/design_evidence/pex_stage_timing.json)

| VCTRL at TT | Launch-to-delayed time | Settled tap word, stage 0 first | Fine result |
| --- | ---: | --- | --- |
| 2.40 V | 1.916 ns | `0000000000000` | 0x00 held, ERROR |
| 2.50 V | 1.810 ns | `0000000000001` | 0x0C valid |
| 2.60 V | 1.719 ns | `0000000000001` | 0x0C valid |
| 2.70 V | 1.640 ns | `0000000000011` | 0x0B valid |
| 2.80 V | 1.571 ns | `0000000000011` | 0x0B valid |
| 2.90 V | 1.511 ns | `0000000000011` | 0x0B valid |
| 3.00 V | 1.457 ns | `0000000000111` | 0x0A valid |
| 3.10 V | 1.409 ns | `0000000000111` | 0x0A valid |
| 3.20 V | 1.366 ns | `0000000000111` | 0x0A valid |
| 3.30 V | 1.327 ns | `0000000001111` | 0x09 valid |
| 3.40 V | 1.292 ns | `0000000001111` | 0x09 valid |
| 3.50 V | 1.261 ns | `0000000001111` | 0x09 valid |
| 3.60 V | 1.232 ns | `0000000001111` | 0x09 valid |

At 2.4 V the thirteen zeros decode internally to an overflow count of 13. The output register retains its previous byte. Displaying that held 0x00 as bin zero would reverse the physical interpretation. A separate nominal low-bias study narrows the observed transition: 2.475 V still saturated and 2.500 V returned bin 12. Those are adjacent tested biases for this stimulus and model. The observations establish neither the exact threshold between them nor a permitted range for an external supply. [Low-bias transaction outputs](../results/vernier13/design_evidence/low-bias-sweep.json)

## Routed transaction waveforms

These Xschem plots come from the relocated nine-stage `bottom_right_v3` and the thirteen-stage `vernier13_v6` transistor runs at TT, 3.3 V and 25 °C. The archived nine-stage `tdc_routed_v6` used a different macro location and produced bin 8 at 3.1 V. Comparing the three route names prevents that earlier success from being mistaken for a contradiction. In the tables below, raw bytes are hexadecimal and flags are the integer value of ERROR/BUSY/DONE. The source records include the circuit, deck and saved waveform hashes. [Six relocated nine-stage runs](../results/vernier13/design_evidence/bottom_right_v3-transactions.json) · [Seven thirteen-stage runs](../results/vernier13/design_evidence/vernier13_v6-transactions.json)

### External, repeat and timeout

| Test | Relocated nine-stage | Final thirteen-stage | What is checked |
| --- | --- | --- | --- |
| 47.4 ns external STOP | 0x35, flags 1 | 0x35, flags 1 | C = 3 and five medium taps high. |
| Two identical shots | 0x35 twice | 0x35 twice | Each shot separately asserted BUSY and rearmed. Equal bytes alone could mask an ignored second shot. |
| No STOP after reset | 0x00 held, flags 5 | 0x00 held, flags 5 | Watchdog completion and an invalid transaction. Zero is the previous reset value. |

| External STOP, nine stages | External STOP, thirteen stages |
| --- | --- |
| ![External STOP, nine stages](figures/transactions/9stage-external.png) | ![External STOP, thirteen stages](figures/transactions/13stage-external.png) |

| Repeated shot, nine stages | Repeated shot, thirteen stages |
| --- | --- |
| ![Repeated shot, nine stages](figures/transactions/9stage-repeat.png) | ![Repeated shot, thirteen stages](figures/transactions/13stage-repeat.png) |

| Missing STOP, nine stages | Missing STOP, thirteen stages |
| --- | --- |
| ![Missing STOP, nine stages](figures/transactions/9stage-timeout.png) | ![Missing STOP, thirteen stages](figures/transactions/13stage-timeout.png) |

### Internal fine and timestep checks

At both biases the relocated nine-stage circuit recorded nine zero bits, raised ERROR and held 0x00. The test runner called those simulations PASS because the controller correctly rejected saturation. The thirteen-stage route recorded eleven zeros and two ones at 2.8 V, and ten zeros and three ones at 3.1 V. Both raw words and the individual captured bits repeated at half the maximum integration step.

| Nine stages, 2.8 V, 25 ps | Thirteen stages, 2.8 V, 25 ps |
| --- | --- |
| ![Nine stages, 2.8 V, 25 ps](figures/transactions/9stage-fine-2v8-25ps.png) | ![Thirteen stages, 2.8 V, 25 ps](figures/transactions/13stage-fine-2v8-25ps.png) |

| Nine stages, 3.1 V, 25 ps | Thirteen stages, 3.1 V, 25 ps |
| --- | --- |
| ![Nine stages, 3.1 V, 25 ps](figures/transactions/9stage-fine-3v1-25ps.png) | ![Thirteen stages, 3.1 V, 25 ps](figures/transactions/13stage-fine-3v1-25ps.png) |

| Nine stages, 3.1 V, 12.5 ps | Thirteen stages, 3.1 V, 12.5 ps |
| --- | --- |
| ![Nine stages, 3.1 V, 12.5 ps](figures/transactions/9stage-fine-3v1-12p5ps.png) | ![Thirteen stages, 3.1 V, 12.5 ps](figures/transactions/13stage-fine-3v1-12p5ps.png) |

![Thirteen stages at 2.8 V and 12.5 ps maximum step. Only the thirteen-stage half-step run is available at this bias.](figures/transactions/13stage-fine-2v8-12p5ps.png)

Read each fine trace from top to bottom. The launch and restored delayed waveform establish the initial interval. The chain outputs show the eventual crossover. The output and status traces show whether the controller accepted the snapshot. This order matters because a plausible-looking delay-generator waveform can still end in all-zero comparator bits.

## Local mismatch and linearity

The Monte Carlo study tested fine and medium lines separately at FF, SS, FS and SF. Each group has 32 mismatch seeds, a mismatch-off nominal and a repeat of seed 1. All 256 seeded transients completed. The repeated-seed delays matched within 1 fs, while distinct seeds varied. These checks establish reproducible local transistor variation within each fixed process corner. The fine input spacing was 400 ps and the medium capture interval was 7 ns throughout.

![Mean interior widths and terminal-bin behavior by corner](../results/vernier13/monte_carlo/bin_widths.png)

For each seed, a fine threshold comes from slow arrival minus fast propagation time at one comparator. A medium threshold comes from every second delay-cell crossing. The width of an interior bin is the difference between adjacent thresholds. For a chip with N thresholds, the endpoint-fit LSB equals (last threshold − first threshold) / (N − 1). DNL equals width / LSB − 1. INL at threshold k equals (threshold k − first threshold) / LSB − k. Each chip has its own fitted LSB, so good normalized linearity can coexist with a large absolute shift in bin width across corners.

| Line / corner | Mean interior bin (ps) | Across-seed SD of mean (ps) | Last bin mean (ps) | Output code at fixed stimulus (count) | 95th percentile worst absolute DNL / INL (LSB) |
| --- | ---: | ---: | ---: | --- | --- |
| Fine / FF | 96.09 | 0.71 | 96.14 | 4 (32) | 0.058 / 0.105 |
| Fine / SS | 279.11 | 2.84 | 280.90 | 1 (32) | 0.077 / 0.106 |
| Fine / FS | 133.56 | 1.34 | 134.07 | 2 (15) / 3 (17) | 0.079 / 0.104 |
| Fine / SF | 184.19 | 1.47 | 185.15 | 2 (32) | 0.059 / 0.093 |
| Medium / FF | 1292.14 | 1.30 | 1291.18 | 5 (32) | 0.010 / 0.019 |
| Medium / SS | 4203.96 | 5.54 | 4203.73 | 1 (32) | 0.013 / 0.025 |
| Medium / FS | 2373.51 | 3.08 | 2372.93 | 2 (32) | 0.013 / 0.025 |
| Medium / SF | 2136.14 | 2.26 | 2135.52 | 3 (32) | 0.010 / 0.019 |

The mean fine width changes from 96.09 ps at FF to 279.11 ps at SS, about 2.9×. The medium width changes from 1.292 to 4.204 ns, about 3.3×. At FS, 15 seeds produced fine code 2 and 17 produced code 3 at the same 400 ps input, even though no seed was flagged. An accepted thermometer word therefore establishes ordering, not a unique code for every manufactured instance. No seeded run showed a nonpositive interior width in this dummy-loaded model.

| Fine line, FF | Medium line, FF |
| --- | --- |
| ![Fine line, FF](figures/mismatch/fine_ff.png) | ![Medium line, FF](figures/mismatch/medium_ff.png) |

| Fine line, SS | Medium line, SS |
| --- | --- |
| ![Fine line, SS](figures/mismatch/fine_ss.png) | ![Medium line, SS](figures/mismatch/medium_ss.png) |

| Fine line, FS | Medium line, FS |
| --- | --- |
| ![Fine line, FS](figures/mismatch/fine_fs.png) | ![Medium line, FS](figures/mismatch/medium_fs.png) |

| Fine line, SF | Medium line, SF |
| --- | --- |
| ![Fine line, SF](figures/mismatch/fine_sf.png) | ![Medium line, SF](figures/mismatch/medium_sf.png) |

Each panel contains stage statistics, an interior-bin DNL distribution, and the distribution of the worst absolute DNL per seed. Dummy cells load the terminal outputs while leaving the existing comparators attached. This controls an end-loading difference in the test circuit. The routed GDS uses its actual terminal loading. Neither flip-flop aperture nor routed wire RC is included in these Monte Carlo bin widths. [All seed codes](../results/vernier13/monte_carlo/seeds.csv) · [All stage measurements](../results/vernier13/monte_carlo/stages.csv) · [Thresholds](../results/vernier13/monte_carlo/edges.csv) · [Full linearity distributions](../results/vernier13/design_evidence/mismatch.json)

## Historical figure collection

These figures follow the nine-stage prototype from its Xschem benches to its routed layout. The comparator count, medium tap loading and placement changed during the project. Each group identifies the circuit under test so that a code in an early screenshot can be traced to the circuit that produced it. The 18 numbered figures and the placement overview match the SHA-256 values in the original figure manifest. The basenames are preserved. [Figure manifest](../results/design_history/walkthrough-figures.json) · [Early validation measurements](../results/design_history/early-validation.json)

### From the schematic to the sampled word

| Mapped top-level bench | Standalone internal experiment |
| --- | --- |
| ![Xschem top-level stimulus connected to the raw converter](figures/history/01_top_xschem.png) | ![Nine-stage on-chip launch and capture experiment in Xschem](figures/history/04_demo_xschem.png) |

The top-level bench applies reset, clock, mode, START, STOP and VCTRL at the block boundary. The standalone experiment exposes the two internal edges so their separation can be measured directly. This distinction matters when diagnosing a timeout. A component waveform can show a healthy launch even if the controller never accepts or rearms a shot.

| Vernier cells and sample connections | Supply-controlled generator and restoring buffer |
| --- | --- |
| ![Fast signal on D and slow signal on the clock input of each comparator](figures/history/02_fine_cells_xschem.png) | ![Two VCTRL-powered delay cells feeding a core-powered buffer](figures/history/03_vcd_xschem.png) |

The comparator receives the fast signal on D and the slow signal on CLK. Follow the signal from the physical input when reading a trace. D8 in the old drawing corresponds to the first physical comparator, q[0] in RTL. The generator's output buffer restores a full core-level edge before the fast chain begins.

| Bias sweep of the loaded generator | Typical launch, delayed edge, comparator voltages and currents |
| --- | --- |
| ![Generator delay and nine-stage code versus VCTRL](figures/history/05_bias_sweep.png) | ![Internal demonstration at typical process and VCTRL of 2.8 V](figures/history/06_demo_waveforms.png) |

At 3.3 V core and 25 °C, the restored edge trails launch by 943.26 ps with VCTRL at 2.8 V. The settled physical sequence is `000000111`, which encodes six. The 9 on the sweep plot marks end-of-line overflow. Reading it as a ninth valid bin would give a false impression of additional range. The current traces separate energy drawn from the control supply from current drawn by the core circuitry.

| Internal experiment in the waveform viewer | Independently driven medium and fine circuits |
| --- | --- |
| ![Xschem view of the delayed launch and nine comparator waveforms](figures/history/08_demo_waveforms_xschem.png) | ![Xschem view of the independent medium and fine stimuli](figures/history/09_stages_waveforms_xschem.png) |

| Independent stage transient and counter | Integration bench commands |
| --- | --- |
| ![Tap voltages, encoded outputs and four-bit counter in the teaching bench](figures/history/10_stage_transient.png) | ![Xschem control block for sampling and checking a single output byte](figures/history/18_sim_setup_xschem.png) |

In the teaching circuit, separate 7 ns medium and 0.4 ns fine stimuli returned 6 and 2, respectively. Its medium sampler followed each individual delay cell. The shared implementation samples after each **pair** and returns 3 for the 7 ns component test. The small counter drawn in the teaching transient also counts rising edges, whereas the chip's interval counter advances on falling edges. The two sample times in the integration commands check whether the raw byte holds steady between reads.

### DC behavior, supply current and host reconstruction

| Inverter voltage transfer | Individual NFET drain current |
| --- | --- |
| ![Inverter voltage transfer in Xschem](figures/history/11_inverter_dc_xschem.png) | ![NFET DC sweep in Xschem](figures/history/12_nfet_dc_xschem.png) |

| Voltage and current axes for the DC sweeps | Control-rail draw and restoring-buffer current |
| --- | --- |
| ![Inverter transfer curve and NFET current versus gate voltage](figures/history/13_dc_sweeps.png) | ![Peak draw, returned control current and settled core current](figures/history/16_supply_currents.png) |

The inverter crossed half the 3.3 V rail at about 1.67 V input. The device sweep gave approximately 143 µA at gate and drain voltages of 3.3 V. These DC checks established that the intended device models were loaded. The time-domain supply sweep answers a different question. Across its 20 operating points, the largest sampled VCTRL draw was about 220 µA. Negative excursions represent current returning to the ideal source. The core-powered restoring buffer can also draw static current when a low control voltage holds its input between the core rails. These quantities describe the simulated loads and source model.

| Effective medium spacing and reconstruction error | Twenty STOP endpoint snapshots |
| --- | --- |
| ![Per-corner medium scale and early reconstruction errors](figures/history/07_cm_resolution.png) | ![Twenty sampled endpoint thermometer patterns](figures/history/14_endpoint_snapshots.png) |

| Replaying the endpoint snapshots over the counter range | Whole-core reset operating point |
| --- | --- |
| ![Host reconstructions and acceptance near the last capture edge](figures/history/15_range_replay.png) | ![Output data, flags and output enables with the chip held in reset](figures/history/17_reset_operating_point.png) |

The early endpoint sweep gave medium scales of about 1.294, 2.195 and 4.210 ns per code at FF, TT and SS. The host then added integer reference periods to the sampled records to construct 120 intervals. Maximum absolute reconstruction errors on those intervals were approximately 1.00, 1.80 and 3.16 ns at the respective corners. The 20 physical snapshots supplied the fractional timing information for all 120 replay cases. In the reset plot, the data and status bits settle low and output enables 0–2 rise with the block enabled. That DC check establishes the idle outputs at one operating point. The later transaction waveforms show their transitions under load.

The subsequent shared-circuit, nine-stage prelayout regression recorded **442 transistor cases**, including 97 dense nominal fine points, 81 dense nominal medium points and 240 quick-characterization points. It used a 16-entry medium lookup table and a −350 ps offset for host reconstruction. The 47.4 ns sample trained the offset, so its zero error is expected. Separate 5.0 ns and 125.8 ns inputs reconstructed as 5.4 ns and 125.4 ns. A 299 ns input reconstructed as 298.525 ns. A 1 ns shot was missed in the nominal 100 ps-step run. Together these cases show why a successful interior calibration says little about the shortest or latest capturable interval. [Prelayout cases, thresholds, calibration and numerical checks](../results/design_history/prelayout-validation.json)

### From placement reservation to routed cells

| Placement and clock-tree overview | Preliminary OpenROAD placement |
| --- | --- |
| ![Single STOP endpoint and reserved control-supply island](figures/history/placement.png) | ![Preliminary placement of the delay paths in OpenROAD](figures/history/preliminary_placement.png) |

The early 1×2 placement reserved a 40 × 40 µm region for the analog supply island. A reserved rectangle shows where later work can fit. Only the finished macro provides the rail geometry, external pins and extraction needed for an electrical test. The routed archive also preserves the floorplan and metal views so the physical position of each timing structure can be compared with its placement.

| Nine-stage floorplan | Nine-stage routed top-level view |
| --- | --- |
| ![Floorplan from the nine-stage layout archive](../layout/routed/floorplan.png) | ![Finished routed nine-stage layout before macro relocation](../layout/routed/final/preview.png) |

| Routed medium path | Routed fine chain and VCTRL region |
| --- | --- |
| ![Medium tapped-line detail in the earlier routed layout](../layout/routed/final/medium.png) | ![Earlier routed generator and fine-line detail](../layout/routed/final/fine_vctrl.png) |

The nine-stage archive has the placement, routed extraction and electrical checks behind these views. [Nine-stage route archive](../layout/routed/README.md) · [Nine-stage electrical results](../layout/routed/final/electrical.md)

## Data and reproduction

Use the record corresponding to the question being asked. The mapped protocol tests exercise the digital control path, the extracted shots include routed interconnect, and the mismatch study varies devices in isolated, dummy-loaded lines. These experiments answer different questions even when they emit the same raw code.

| To inspect | Open | What to compare |
| --- | --- | --- |
| Digital behavior | [RTL and mapped test outcomes](../results/vernier13/design_evidence/digital-tests.json) · [Protocol stimuli](../test/test.py) | START sampling, output retention, mode selection, rearm and status. |
| Component outputs | [Bench measurements](../results/vernier13/design_evidence/components.json) · [Host replay rows](../results/vernier13/design_evidence/component_replay.csv) | Actual sampled voltages, bit order, thresholds and reconstructed time. |
| Full routed shots | [Thirteen-stage records](../results/vernier13/design_evidence/vernier13_v6-transactions.json) · [Relocated nine-stage records](../results/vernier13/design_evidence/bottom_right_v3-transactions.json) | Shot sequence, flags, pin crossings and saved simulation file identities. |
| Phase, aperture and corners | [Per-point results](../results/vernier13/sweeps/results.json) · [Sweep summary](../results/vernier13/sweeps/summary.json) | Applied interval, expected and captured edge, medium code, fit residual and failure category. |
| Voltage dependence | [Wide VCTRL sweep](../results/vernier13/sweeps/vctrl_results.json) · [Low-bias detail](../results/vernier13/design_evidence/low-bias-sweep.json) · [Stage arrival times](../results/vernier13/design_evidence/pex_stage_timing.json) | First accepted voltage on each grid and change of sign in fast-minus-slow arrival time. |
| Mismatch and linearity | [Seed-by-seed outputs](../results/vernier13/monte_carlo/seeds.csv) · [Per-stage data](../results/vernier13/monte_carlo/stages.csv) · [Transition thresholds](../results/vernier13/monte_carlo/edges.csv) | Within-seed bin widths, stage variation across seeds, seed codes and outlying bins. |
| Physical closure | [Route metrics](../results/vernier13/design_evidence/metrics.json) · [Timing paths](../results/vernier13/design_evidence/sta.rpt) · [Fixed-instance audit](../results/vernier13/design_evidence/odb_audit.json) · [Export record](../results/vernier13/design_evidence/export.json) | Final setup/hold margins, preservation of timing structures, and inputs used to build the electrical model. |

### Reproducing the measurements

From the repository root, the following commands exercise the current design and regenerate figures. The component plots read saved simulation data, and the two routed comparison plots read the packaged sweep results. Record the selected backend, PDK, process corner, temperature, core supply, VCTRL and maximum timestep before comparing a new electrical result with a table here.

```sh
make test
make test-mapped NETLISTS=prebuilt
make sim-components NETLISTS=prebuilt
make plots
./tools/run python3 scripts/plot_routed_sweeps.py
./tools/run python3 scripts/monte_carlo.py --bench both --corner ff --runs 32 --dummy-load
```

The archived wide sweep identifies its circuit by SHA-256, `9e67f63a9d07f028550edcd98cfa0f2114cc1cde93f9fdc46214965e96f9da97`. The electrical inventory records the routed database, SPEF interconnect, transistor cell library and extracted macro used to build the circuit. The sweep driver shows how each shot was decoded. [Electrical export inventory](../results/vernier13/design_evidence/export.json) · [Sweep driver at the measurement revision](https://github.com/Daiyan-Zubaier/TDC_ECE-298/blob/74f689c/scripts/sweep_routed.py)

The top-level layout and abstract in this checkout have the following SHA-256 values.

| Physical deliverable | SHA-256 |
| --- | --- |
| [GDS layout](../gds/tt_um_tdc.gds) | `9ebf4c2c5d6f97adb500852bdac2f83f987768204dc6491b8271314d56b4b1fb` |
| [LEF abstract](../lef/tt_um_tdc.lef) | `8366d36002ecbafbe13a3725f16d310ab55cf4ba297b35475ce492eeac9591bb` |

The root README covers tool setup, and the mismatch instructions give the commands for the other three corners. [Project usage](../README.md) · [Mismatch reproduction](../results/vernier13/monte_carlo/README.md)
