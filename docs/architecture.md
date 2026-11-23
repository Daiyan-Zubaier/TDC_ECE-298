# Raw four-bit TDC: clock-aligned START

Verilog is the authoritative implementation. See [workflow.md](workflow.md) and [components.md](components.md) for the shared generated circuits. The architecture below is preserved; numerical placement history at the end predates this refactor.

This revision targets a **1×2 GF180 analog tile**, a 50 MHz reference, and a **four-bit interval counter**. It removes the arithmetic engine, calibration registers/serial interface, byte-selection mux, START timestamp endpoint, and coarse timestamp subtraction. The [architecture comparison](architecture_changes.md) records the original proposal and immediate predecessor; the [compact baseline](../reports/data/architecture_baseline.json) preserves the before-change metrics.

## External conversion, MODE=0

START is synchronous: drive `ui[0]` high before a rising `clk` edge and meet setup/hold. The interval begins at that sampled rising edge, **not at an arbitrary asynchronous START transition**. START must be sampled low before another rising request can be accepted. A held-high START does not retrigger after DONE. STOP remains asynchronous and is accepted only after START.

The four-bit counter is zero before START and increments at subsequent falling clock edges. STOP launches the sole medium delay line and is captured on the following rising reference edge. That capture freezes four counter bits and 16 thermometer taps. The endpoint contains **54 standard cells**: two event/capture flip-flops, four coarse sample flip-flops, 32 delay cells and 16 medium sample flip-flops. The START endpoint is gone.

The output is one stable byte, **`CCCCMMMM`**:

- `uo[7:4]`: binary count C of reference periods from accepted START to STOP capture, 1–15.
- `uo[3:0]`: raw binary medium code M, 0–15, measuring STOP-to-capture delay.

The external computer reconstructs time, for example with a linear calibration:

```text
interval_ps = C * reference_period_ps - M * medium_ps + offset_ps
```

A calibrated lookup table for M can replace the linear term. The sign is negative because the medium line measures the time from STOP until its reference capture. No scale, offset, decimal formatting, multiplication, division or timestamp subtraction is performed on chip. `scripts/decode_raw.py` provides a host-side example; coefficients are supplied by the caller. The old 200 ps display grid no longer exists.

At 50 MHz the four-bit counter has a 320 ns repetition period. Its falling-edge rollover occurs between reference capture edges 15 and 16. Valid STOP captures must occur by the fifteenth rising edge after START (300 ns). A STOP close to that edge may be captured on the next edge and rejected; leave margin for the actual input aperture. A matched-handshake watchdog rejects capture at edge 16 or later, including a STOP concurrent with expiry, so wrapped values cannot masquerade as short intervals. Missing STOP also times out. This is a capture-edge limit, not a guarantee of measurement accuracy at a particular physical interval.

The controller retains bubble/saturation detection, 16 clocks of settling and 16 clocks of clearing. Its registered arm signal avoids asynchronous-reset glitches. Errors preserve the previous successful byte. Calibration belongs entirely to the host.

## Internal demo, MODE=1

START launches a held edge through a fixed drive buffer. This edge drives both the Vernier slow chain and the voltage-controlled delay generator. The delayed copy drives the Vernier fast chain and a fixed completion buffer. External STOP is ignored.

`src/tdc_vcd.v` uses **only existing PDK cells**: two `dlya_1` cells powered by `ua[0]` (VCTRL), followed by a `buf_4` powered by the normal core supply. The restoring buffer converts the reduced-supply output to the core logic voltage. The comparators, Vernier chains and digital interface remain on the normal supply. This replaces the earlier five-transistor current-starved proposal.

VCTRL is a **supply input**, not a high-impedance bias. It must provide switching current to two cells. Their VDD and VNW connect to VCTRL; their VSS and VPW connect to common ground. Keep this small supply island separate from the core rail and wells during layout. Hold the control voltage stable through each shot. The simulations use an ideal adjustable source; package/pad/switch resistance and available pin current remain to be verified.

One nine-comparator Vernier chain uses the original `fine_delay_line.sch` topology: nine `dlya_4` slow cells, nine `dlya_1` fast cells, and nine `dffq_1` comparators, **27 cells total**. RTL `fine[0]` is the first physical comparator, called D8 in the existing schematic. The decoder expects zeros followed by ones. Code equals the leading-zero count, from 0 to 8. All zeros means the delayed edge did not catch up within nine stages; a reverse transition is a bubble error.

The demo result is `0000FFFF`: raw code 0–8 in `uo[3:0]`, zero in `uo[7:4]`. The fine code occupies the same output nibble as the medium code in external mode. It is not an absolute calibrated time; use an external calibrated bin lookup table. An invalid thermometer or a missing delayed edge sets ERROR and preserves the previous result.

## Shared interface

| Pin | Meaning |
|---|---|
| `clk` | 50 MHz reference; START timing reference |
| `rst_n` | Active-low reset; release synchronized internally |
| `ui[0]` | Clock-aligned START / internal-demo trigger |
| `ui[1]` | Asynchronous STOP, external mode only |
| `ui[2:5]`, `ui[7]` | Unused (old SEL and serial calibration removed) |
| `ui[6]` | MODE: 0 coarse-medium, 1 internal Vernier demo |
| `ua[0]` | Adjustable supply for two delay cells |
| `uo[7:0]` | `CCCCMMMM` in external mode; `0000FFFF` in fine mode |
| `uio[0:2]` | DONE, BUSY, ERROR; other UIO pins remain inputs |

After reset/enable or an idle MODE change, keep START/STOP low for at least 22 reference clocks. Mode is held through a transaction. Assert START only while idle, with the desired mode already settled. Wait for DONE=1 and BUSY=0, then check ERROR before reading the byte. Normal completion/re-arm takes under 0.8 µs after STOP capture; missing STOP takes under 0.8 µs after START. `ena=0` aborts, clears data/status and disables output enables.

For the complete readout sequence, see [the operating guide](info.md).

## Physical integration

`info.yaml` declares Analog, 1×2, one analog pin and no second supply. The pinned Tiny Tapeout analog DEF is **346.64 × 325.36 µm**. `layout/tdc_vcd` reserves 40 × 40 µm for placement/routing of the PDK-cell supply island. Its LEF/Liberty files have no completed island geometry or analog timing arcs; they cannot serve as fabrication data.

The exact GF26c allocation and pad electrical limits remain unverified. Internal simulations use a 3.3 V nominal core, with FF 3.6 V/−40 °C and SS 3.0 V/125 °C corners. These simulation conditions are not a declaration of permitted external pin voltages. In lab planning, keep VCTRL within the powered core rails and verify the shuttle-specific limits before connecting hardware.

The historical pre-refactor placement had 1,336 instances and 19,809.2 µm² instance area. A new placement/CTS and three-corner constraint audit were run for the refactor; see [layout.md](layout.md) for the current 1,378-instance checkpoint and unresolved slew/fanout violations. Neither checkpoint establishes extracted analog accuracy or physical signoff.
