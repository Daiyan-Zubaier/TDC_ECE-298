# Raw four-bit TDC operating guide

The chip converts a clock-aligned START and asynchronous STOP into one raw byte. MODE=0 returns **`CCCCMMMM`**. MODE=1 runs the internal supply-controlled Vernier demonstration and returns **`0000FFFF`**. Time conversion and calibration run on an external computer.

## Pins

| Port | Signal / behavior |
|---|---|
| `clk` | 50 MHz reference; 20 ns period |
| `rst_n` | Active-low reset; internal release is synchronized |
| `ena` | Harness enable; disabling aborts and clears data/status/output enables |
| `ui[0]` | START, sampled on a rising `clk` edge |
| `ui[1]` | Asynchronous STOP; ignored in fine-demo mode |
| `ui[2:5]`, `ui[7]` | Unused; drive low |
| `ui[6]` | MODE: 0 external coarse-medium, 1 internal Vernier demo |
| `uo[7:4]` | Raw coarse count C in external mode; zero in fine mode |
| `uo[3:0]` | Raw medium code M, or raw fine bin F |
| `uio[0]` | DONE |
| `uio[1]` | BUSY |
| `uio[2]` | ERROR |
| `uio[7:3]` | Unused inputs; output enables are zero |
| `ua[0]` | VCTRL: adjustable supply for two PDK delay cells |
| `ua[7:1]` | Unused by the core |

These are logical project ports, not board connector pin numbers. The enabled UIO mask is `0x07`. No SEL pin or serial calibration interface remains. The declared analog pin count is one, on a 1×2 tile allocation.

## Measurement sequence

1. Apply the reference clock and reset. Keep START and STOP low. After releasing reset/enabling the design, wait at least 22 reference clocks.
2. Select MODE while idle. After a mode change, keep START/STOP low and allow at least 22 clocks before triggering. Hold VCTRL stable during a fine-demo shot.
3. Drive START high before the intended rising clock edge, meeting setup/hold. The **sampled reference edge is time zero**. START is not an asynchronous interval input.
4. In external mode, drive STOP high after START. It launches the medium line and is captured at a subsequent rising reference edge. Repeated edges do not replace the captured record.
5. Wait for DONE=1 and BUSY=0. Check ERROR before reading `uo[7:0]` once. On error, the byte is the previous successful result and must not be interpreted as the failed shot.
6. Sample START low before issuing the next request. Holding START high across completion does not automatically retrigger.

Mode is held through a transaction. Normal completion/re-arm takes under 0.8 µs after STOP capture at 50 MHz; missing STOP also produces a completed error within roughly 0.8 µs of START. Reset or `ena=0` clears the byte and status.

## External mode: decoding and range

C is a binary count from 1 to 15. M is a binary thermometer count from 0 to 15; neither nibble is decimal. Medium saturation (all 16 taps high), a bubble, or an elapsed-time timeout sets ERROR. The host may use:

```python
C = (raw_byte >> 4) & 0xF
M = raw_byte & 0xF
interval_ps = C * reference_period_ps - M * medium_ps + offset_ps
```

The minus sign removes STOP-to-capture delay. A measured `medium_delay[M]` lookup table is preferable when bins are nonuniform. Example only: `0x35` with a 20,000 ps period, 2,195 ps medium bin and zero offset gives 49,025 ps.

```sh
python3 scripts/decode_raw.py 0x35 --medium-ps 2195 --offset-ps 0
```

The four-bit counter has a **320 ns repetition period** at 50 MHz. A valid STOP must capture by reference edge 15, at **300 ns after accepted START**. Capture at edge 16 or later is rejected, including an event at the watchdog boundary. A STOP near edge 15 may defer to edge 16, so leave physical setup/hold margin. The upper capture boundary is not an analog accuracy guarantee.

Nominal medium spacing is about 2.20 ns in prelayout characterization; it varies with PVT and layout. There is no 200 ps output grid or on-chip correction.

## Internal fine demo

The accepted START launches a slow-chain edge and a delayed fast-chain edge. The adjustable-supply generator produces the delay; external STOP is ignored. F=0–8 is the number of leading zeros in the physical nine-comparator sequence. All zeros is overflow; a reverse transition is a bubble. `0x06` means raw fine bin 6, not six picoseconds or a calibrated interval.

VCTRL supplies switching current; it is not a high-impedance bias. Both Vernier chains and the restoring buffer remain on the core supply. The experiment uses ideal supply sources in prelayout simulation. Confirm GF26c pad/switch/current/voltage limits before hardware operation.

See [architecture.md](architecture.md) for circuitry, [architecture_changes.md](architecture_changes.md) for the design history, and [validation.md](validation.md) for evidence and remaining layout work.

## Reproducing this implementation

See [workflow.md](workflow.md) for authoritative Verilog sources, generated SPICE/Xschem views and all test commands. [components.md](components.md) distinguishes the original teaching drawings from the system circuitry. Current evidence is listed in [validation.md](validation.md); historical plots are retained separately.
