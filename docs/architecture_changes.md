# Original architecture versus the raw four-bit converter

> Historical/reference document retained from the inspected revision. Use [workflow.md](workflow.md), [components.md](components.md) and [validation.md](validation.md) for the current shared-circuit workflow and evidence. See [legacy.md](legacy.md) for reproduction of these older figures.

Updated November 18, 2026. The current design prioritizes conversion circuitry and layout space. It accepts a **clock-aligned START**, captures one asynchronous STOP, and exposes **`CCCCMMMM`** directly. The external computer performs calibration and time reconstruction. A separate internal Vernier demo uses the same low nibble as **`0000FFFF`**.

## Which original design is being compared?

There were several stages of development. The original proposal specified a complete coarse/medium/fine interval measurement, while the initial schematics exercised those stages independently. A later banked implementation implemented two endpoint timestamps with many parallel fine banks. The immediate eight-bit predecessor removed those banks and retained coarse-medium measurement plus a separate internal fine demo. The latest change removes the time-processing logic and START endpoint from that predecessor.

The measured area savings below compare the **immediate predecessor with the current design** using the same 1×2 footprint. They are not a measured comparison against the original proposal, which was a target specification.

## Architecture comparison

| Feature | Original three-stage proposal | Immediate eight-bit predecessor | Current raw four-bit design |
|---|---|---|---|
| START | Arbitrary asynchronous rising edge | Arbitrary asynchronous rising edge | Request sampled on a reference rising edge; that edge is the time origin |
| STOP | Asynchronous rising edge | Asynchronous rising edge | Asynchronous rising edge after START |
| Coarse counter | 8 bits, 50 MHz | 8 bits, falling-edge free-running counter | 4 bits, zero before START, increments on falling edges |
| Endpoint records | START and STOP coarse/medium/fine timestamps | Two coarse/medium timestamps | One STOP coarse/medium record |
| Fine stage | Measure each endpoint's residual interval | One internal-only Vernier demo | Same internal-only demo; does not refine external STOP |
| Time processing | Endpoint subtraction, carry/borrow and normalization | Coarse subtraction, medium scaling, offset, division and decimal formatting | Raw thermometer encoding and capture only; time processing on host |
| Calibration | Characterize timing bins; optional dual DLL extension | 48-bit serial scale/offset frame | No on-chip calibration registers or serial interface |
| Output | 16-bit C/M/F result over two byte reads | 16-bit formatted result over two byte reads | One byte: `CCCCMMMM`, or `0000FFFF` in demo mode |
| Input selectors | SEL on UI2 | SEL on UI2; calibration on UI3–5; MODE on UI6 | UI2–5 unused; UI6 retains transaction MODE |
| Nominal counter period | 5.12 µs | 5.12 µs | 320 ns (16 reference periods) |
| Supported upper boundary | To be characterized; 5.12 µs was a target | Arithmetic estimate below 4.80 µs | STOP capture at reference edge 15 or earlier (300 ns); edge 16 rejected |
| Resolution | Approximately 200 ps fine-stage target | External medium bins about 2.20 ns nominal; 200 ps was a display grid | Raw medium bins; same approximate nominal scale, externally calibrated; no 200 ps formatting |
| Analog implementation | Custom fine cells and optional dual DLL proposed | Existing PDK Vernier cells and adjustable-supply generator | Same PDK fine demo and generator; no DLL |
| Physical scope | Initial tile objective, unverified | 1×2 analog footprint | Same 1×2 footprint, substantially more free placement area |

## What was removed in the latest change

The START endpoint previously used 58 physical cells: event/capture flip-flops, eight coarse sample bits, 32 delay cells and 16 medium sample bits. Removing it eliminates a complete timing-sensitive chain. Reducing the remaining STOP endpoint's coarse samples from eight to four removes another four cells; it now has **54 cells**.

The top-level coarse counter is four bits. The controller no longer subtracts timestamps or invokes `tdc_math`. The multiplier/accumulator, divider, decimal formatter, arithmetic watchdog and CALCULATE state are gone. `tdc_calibration` and its serial shift/register interface are also gone. The result register shrinks to eight bits, and there is no high/low byte mux.

The controller still provides handshakes, a registered arm/reset level, a missing/late-STOP watchdog, bubble/saturation checks, 16 settling clocks and 16 clearing clocks. A held-high START cannot retrigger automatically. These controls keep the raw result stable and identify invalid conversions.

The earlier removal of **16 fine banks per endpoint** was a separate change. The banked version had 858 physical cells per endpoint before digital processing; the immediate predecessor already had only 58 per endpoint. The latest 81% synthesis reduction must not be attributed to removing those fine banks a second time.

## Why START must now be clock-aligned

The predecessor reconstructed arbitrary START and STOP phases from two captures:

```text
old_interval_ps = ((Ct - Cs) mod 256) * reference_period_ps
                + (Ms - Mt) * medium_ps + offset_ps
```

The current chip has no START phase measurement. START is driven before a reference rising edge, and that sampled edge defines zero time. STOP's medium code measures its residual delay until reference capture, so the host subtracts that residual:

```text
C = (raw_byte >> 4) & 0xF
M = raw_byte & 0xF
interval_ps = C * reference_period_ps - M * medium_ps + offset_ps
```

For example, `0x35` means C=3 and M=5. With an illustrative 20,000 ps clock period, 2,195 ps medium bin and zero offset, the estimate is **49,025 ps**. This is a decoding example, not an accuracy specification. A measured lookup table may replace the linear medium term.

An asynchronous START pulse is no longer measured from its original edge. It must meet the reference-clock setup/hold requirement. Preserving arbitrary START timing would require measuring its phase again or exporting additional information.

## Fine mode and pin compatibility

MODE remains on `ui[6]`; it is selected before a shot and held for that transaction. MODE=1 sends the internally generated interval through the nine-comparator Vernier chain. Its raw bin F=0–8 replaces M on `uo[3:0]`, and `uo[7:4]` is zero. External STOP is ignored in that mode. Fine mode does not measure the residual of the external coarse-medium conversion.

START, STOP, DONE, BUSY, ERROR and VCTRL retain their pin positions. UI2 (old SEL) and UI3–5 (old calibration clock/data/latch) are ignored. Only `uio[2:0]` are enabled outputs. Host software must stop sending calibration frames and stop combining two byte reads.

## Measured layout benefit

| Comparable metric | Eight-bit predecessor | Current four-bit design | Reduction |
|---|---:|---:|---:|
| Mapped leaf instances | 2,053 | 396 | 80.7% |
| Placement/CTS instances | 3,384 | 1,336 | 60.5% |
| Placement instance area | 79,380.3 µm² | 19,809.2 µm² | 75.0% |
| Physical endpoint cells | 2 × 58 = 116 | 1 × 54 = 54 | 62 cells |

Mapped totals count the three-cell supply island as one macro and exclude physical filler/tap/clock insertion. Placement totals include physical cells and the 40×40 µm reservation, so the two count categories should not be mixed. Reported current utilization is **18.35%**. The footprint remains **346.64 × 325.36 µm**.

Source evidence is in the [current validation record](../reports/validation.json) and [compact architecture baseline](../reports/data/architecture_baseline.json). The baseline retains the predecessor measurements and hashes of the original evidence. Obsolete source snapshots, physical runs and full report bundles have been removed. The original proposal remains recoverable from Git: `git show ef71b289098186724f9b9f66cc67748d708fda35:docs/proposal.md`.

## Tradeoffs and remaining work

The reduction in area comes with a shorter interval span and a synchronous START requirement. At 50 MHz, the last valid STOP capture edge is at 300 ns; leave margin for the actual input aperture. The counter has a 320 ns repetition period, but that does not make a 320 ns interval valid. Calibration and interpretation now belong to the host, including fine-bin calibration.

RTL, mapped and placed functional tests pass, as do the reported stage/demo/reset and endpoint transistor checks. Placement-estimated setup and hold slack are positive at TT/FF/SS. One fanout violation remains at each corner and nine slew violations remain at SS. Custom analog layout, routing, extraction, measurement-quality characterization and DRC/LVS are still required. See [validation.md](validation.md) for the full evidence and limits.
