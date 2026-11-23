# Diagram brief for the current raw four-bit TDC

> Historical/reference document retained from the inspected revision. Use [workflow.md](workflow.md), [components.md](components.md) and [validation.md](validation.md) for the current shared-circuit workflow and evidence. See [legacy.md](legacy.md) for reproduction of these older figures.

Use this brief for engineering presentations of the implementation as of November 18, 2026. Prefer editable SVG or Mermaid for diagrams. Use actual data and standard plotting tools for measured charts. Label conceptual timing sketches as illustrations. [architecture_changes.md](architecture_changes.md) contains the historical comparison.

## Overall architecture

Draw a 50 MHz reference driving a sampled START request and a four-bit interval counter. START is clock-aligned; its accepted rising clock edge defines time zero. The counter is zero before START and increments on falling edges. Draw **one STOP endpoint only**: asynchronous STOP launch flip-flop, reference capture flip-flop, four coarse sample flip-flops, 32 `dlyc_1` cells and 16 thermometer sample flip-flops (54 cells total).

Show the STOP samples feeding a medium encoder and the shared controller, then one eight-bit result register. External readout is `CCCCMMMM`: C on UO7–4, M on UO3–0. Outside the chip, show the computer applying `T = C × Tclk − medium_delay[M] + offset`. Do not add a START endpoint, timestamp subtractor, multiplier/divider, calibration registers or a byte-select mux.

The controller retains bubble/saturation checking, timeout, a registered arm signal, 16 settling clocks and 16 clearing clocks. Errors preserve the previous successful result. START must be sampled low before another request; holding it high does not retrigger.

## Timing and range

Draw accepted START at reference edge 0. At each rising capture edge, C denotes elapsed reference periods. STOP occurs before a capture edge; M measures STOP-to-capture residual delay, hence the minus sign in host reconstruction. The last supported capture edge is 15 at 300 ns. Edge 16 at 320 ns is rejected. The nominal counter repetition period is 320 ns; because it increments on falling edges, its actual rollover transition occurs between capture edges 15 and 16. Leave an unlabeled input-aperture margin near the final accepted edge; no exact analog minimum/maximum interval is guaranteed.

A useful byte illustration is `0x35`: C=3, M=5. With illustrative 2,195 ps bins and zero offset, the host computes 49,025 ps. Binary nibble widths do not imply uniform bins or decimal digits. Nominal medium spacing is approximately 2.20 ns, not 200 ps.

## Internal fine demo

MODE=1 routes the accepted START launch into two branches: a nine-stage slow Vernier chain, and an adjustable-supply generator followed by a nine-stage fast chain. Each comparator uses slow on CLK and fast on D. The delayed edge also feeds the completion handshake. External STOP is ignored.

The chain contains nine `dlya_4` slow cells, nine `dlya_1` fast cells and nine `dffq_1` comparators, 27 cells total. The first physical comparator is q[0] (D8 in the original schematic). In physical order, `000000111` gives raw fine bin 6. Valid bins are 0–8; all zeros is overflow; a one followed by zero is invalid. The output is `0000FFFF`, reusing UO3–0. This fine stage does not refine the external STOP measurement.

## Adjustable-supply circuit

Draw two `gf180mcu_fd_sc_mcu7t5v0__dlya_1` cells in series with VDD/VNW on VCTRL (UA0), VSS/VPW on ground. Their output enters a `buf_4` powered from the normal core rail. Keep the generator supply/wells separate from the core. Both Vernier chains and comparators use core power. VCTRL is a current-carrying supply, held stable for a shot. No current-starved custom inverter or DLL is implemented.

For a measured transfer plot, use `reports/data/internal_demo.json`. Label the core voltage and temperature for each corner. At TT, 3.3 V, 25 °C, VCTRL=2.8 V gives about 943 ps and raw bin 6. These are loaded prelayout transistor results with an ideal supply, not extracted/silicon data or pad-current ratings. Use all recorded values rather than inventing interpolation points.

## Interface and floorplan

UI0 START, UI1 STOP, UI6 MODE, UA0 VCTRL; UI2–5 and UI7 unused. UO7–0 holds the single raw byte. UIO0 DONE, UIO1 BUSY, UIO2 ERROR; only those three UIO outputs are enabled. Allow 22 clocks after reset/enable or an idle mode change.

The footprint is 346.64 × 325.36 µm, 1×2 analog. Place one medium chain, one Vernier pair, digital control and a 40×40 µm supply-island reservation at (30,240) µm. A conceptual floorplan must say CONCEPT; the actual placement plot is `reports/placement.png`. The current checkpoint has 1,336 instances, 19,809.2 µm² reported instance area and 18.35% utilization. Its 396 mapped leaf instances compare with 2,053 in the immediate predecessor. Distinguish synthesis totals from physical totals.

The chip is not routed or signed off. The supply island has no completed GDS. Remaining issues include one fanout violation per timing corner, nine slew violations at SS, extraction and DRC/LVS. Confirm actual shuttle allocation and pad electrical limits separately.
