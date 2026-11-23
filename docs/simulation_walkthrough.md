# Reading the raw four-bit TDC and its simulations

> Historical/reference document retained from the inspected revision. Use [workflow.md](workflow.md), [components.md](components.md) and [validation.md](validation.md) for the current shared-circuit workflow and evidence. See [legacy.md](legacy.md) for reproduction of these older figures.

This guide describes the current **clock-aligned START, single STOP endpoint** revision. The output is `CCCCMMMM`, or `0000FFFF` for the internal fine demonstration. Calibration and time reconstruction run on an external computer. The [architecture comparison](architecture_changes.md) explains how this differs from the original three-stage proposal and the immediate eight-bit predecessor.

Use the [self-contained HTML](../reports/walkthrough/walkthrough.html) for presentation, or the [review ZIP](../reports/tdc_simulation_report.zip) to share the Markdown, figures and supporting data. [validation.md](validation.md) records the current checks and limitations. The [architecture comparison](architecture_changes.md) preserves the relevant historical context; obsolete reports and figures have been removed.

## 1. System integration and raw output

![Current raw four-bit system integration bench](../reports/walkthrough/01_top_xschem.png)

The block is the mapped GF180 transistor hierarchy generated from current RTL. The sources supply the reference clock, reset, enable, synchronous START, asynchronous STOP, mode and VCTRL. The example START becomes high at 600 ns and is accepted at the 610 ns rising reference edge; STOP is scheduled at 657.4 ns, giving a nominal 47.4 ns interval from the accepted edge. This schematic screenshot shows the test setup. A full-system transient transaction is not part of the reported validation.

Only STOP has a physical coarse-medium endpoint: two launch/capture flip-flops, four coarse sample bits, 32 delay cells and 16 thermometer samples. The four-bit interval counter increments on falling edges. The controller waits for capture, settles the samples, encodes the medium thermometer and latches one byte. There is no START timestamp, time arithmetic, serial calibration or high/low byte selection.

In external mode, the host interprets the byte using `T = C × Tclk − medium_delay[M] + offset`. The minus sign removes the residual time from STOP to reference capture. M is binary, not a decimal digit. A linear 2,195 ps/bin illustration maps `0x35` to 49,025 ps; silicon calibration may use a nonuniform lookup table instead.

The last accepted capture edge is 15 at 300 ns. Edge 16 is rejected before a wrapped count can be used. The nominal counter repetition period is 320 ns; a physical STOP near the last accepted edge needs setup/hold margin. See [info.md](info.md) for the complete operating sequence.

## 2. The adjustable-supply PDK circuit

![Two PDK delay cells and restoring buffer](../reports/walkthrough/03_vcd_xschem.png)

Two existing `dlya_1` cells use VCTRL from UA0 as their supply and well bias. A `buf_4` on the normal core rail restores the output level. VCTRL supplies switching current; it is not a high-impedance bias input. The comparators and both Vernier chains remain on core power.

This is a three-cell supply island. Its cells already have PDK layout views, but the separate-rail assembly, well isolation and extraction still need layout work. The external source, analog switch, pad resistance and parasitics are not included in the ideal-supply transistor benches.

## 3. The internal Vernier demonstration

![Standalone internal demonstration](../reports/walkthrough/04_demo_xschem.png)

![First stages of the physical fine line](../reports/walkthrough/02_fine_cells_xschem.png)

An accepted START splits into an immediate slow-chain edge and a delayed fast-chain edge. The fast edge starts later and gains on the slow edge. Each comparator samples fast-path D on a slow-path CLK edge. The circuit has nine slow `dlya_4` cells, nine fast `dlya_1` cells and nine comparators, 27 cells total.

The first physical comparator is q[0] in RTL and D8 in the original schematic. In physical propagation order, `000000111` means six leading zeros and raw fine bin 6. All zeros means no catch-up within nine stages; a one followed by zero is a bubble. Valid F is 0–8.

MODE=1 returns `0000FFFF`; F replaces M in the low nibble and the high nibble is zero. External STOP is ignored. This mode demonstrates an internally generated interval; it does not add a fine correction to external STOP measurements.

## 4. Control voltage, delay and fine code

![Loaded prelayout supply-controlled delay and Vernier code](../reports/walkthrough/05_bias_sweep.png)

The left plot shows delay from launch to restored output, measured at half the core supply. The logarithmic vertical axis accommodates the long delay at low VCTRL. The right plot shows the comparator code; 9 denotes overflow, not a valid output bin. Each marker comes from a transistor simulation, and lines only connect sampled points.

At TT, 3.3 V core and 25 °C, VCTRL=2.8 V gives approximately 943 ps and bin 6. FF uses 3.6 V/−40 °C and SS uses 3.0 V/125 °C. The 20-point dataset characterizes the unchanged generator and loaded fine chain; the updated core integration is checked separately. These conditions are simulation corners, not declarations of allowed external pin voltage.

![Transistor-level launch, comparisons and supply currents](../reports/walkthrough/06_demo_waveforms.png)

The middle panel offsets the actual comparator voltages vertically. Read the settled values; initial storage is not a measurement. The bottom panel separates core current from control-supply current. The [simulation supplement](simulation_supplement.md) shows the same type of data inside Xschem and explains peak versus static current.

## 5. STOP endpoint and external calibration

![Medium spacing and host-conversion error](../reports/walkthrough/07_cm_resolution.png)

The medium scale comes from loaded prelayout characterization: about 1.294 ns at FF, 2.195 ns at TT and 4.210 ns at SS. These are approximate linear scales, not equal-bin or accuracy guarantees. The right panel plots errors when the external conversion formula is applied to sampled endpoint data. There is no 200 ps decimal quantization in the current output.

![All current physical STOP endpoint snapshots](../reports/walkthrough/14_endpoint_snapshots.png)

Each row is one of 20 physical endpoint phase/PVT samples. Blue is one; light is zero. The local coarse value in this bench is a capture-deferral indicator, not the complete system interval count. Near the capture boundary, the endpoint may record on the following reference cycle. Host reconstruction must combine that coarse edge with the medium residual.

![Host-side reconstruction and capture-boundary acceptance](../reports/walkthrough/15_range_replay.png)

These 120 replays insert whole reference periods around sampled STOP records and apply host conversion. The left plot compares constructed interval and host estimate for valid records. The right plot shows acceptance near the final capture edge. A deferred capture can be rejected even when the original STOP time was just below 300 ns. The dashed line marks the fifteenth reference edge, not a guaranteed physical interval cutoff.

Maximum absolute errors in this sparse linear reconstruction are approximately **1.00 ns FF, 1.80 ns TT and 3.16 ns SS**. They are sampled errors, not a bound over every phase or a silicon accuracy claim. Code-density, jitter, metastability and extracted-route effects remain to be characterized.

## 6. Placement and the space saved

![Current raw four-bit placement and clock-tree checkpoint](../reports/placement.png)

This is the current 346.64 × 325.36 µm placement/CTS checkpoint. It shows the single STOP endpoint, standalone Vernier chain, digital/physical cells and 40×40 µm supply-island reservation. The reservation is not completed analog GDS, and the plot is not a routed chip.

Synthesis decreased from **2,053 to 396 mapped leaf instances**. Reported placed instance area decreased from **79,380.3 to 19,809.2 µm²**, with **18.35% utilization**. Mapped and placed counts use different definitions; [architecture_changes.md](architecture_changes.md) explains the comparison.

Setup/hold slack is positive at all three audited corners. One fanout violation remains at each corner and nine slew violations remain at SS. Those violations, custom analog layout, routing, extraction and DRC/LVS are still open.

## 7. What the validation does and does not establish

RTL, mapped and placed functional tests check synchronous START, raw output fields, stable readout, held START, ignored extra edges/unused inputs, mode changes, timeout, wrap rejection, reset and disable. Their delay cells are explicit behavioral surrogates; they do not predict analog accuracy.

Transistor tests check the independent components, loaded internal demo, 20 STOP endpoint points and the whole-core reset operating point. The reset check validates one DC state. No full-chip transistor conversion transient, routed PEX result, measured silicon performance or final DRC/LVS signoff is claimed.

[simulation_supplement.md](simulation_supplement.md) supplies the waveform, DC and reset figures, a data-source map and reproduction commands. [diagram_prompt.md](diagram_prompt.md) provides current facts for new diagrams. `make report` rebuilds this presentation from saved evidence; it does not rerun hardware verification.
