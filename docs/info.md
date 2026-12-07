## How it works

This GF180 time-to-digital converter returns one raw byte on `uo[7:0]` per shot. At a 50 MHz reference clock, select external measurement with MODE (`ui[6]`) low or the internal Vernier experiment with MODE high. START is `ui[0]`, external STOP is `ui[1]`, and VCTRL is `ua[0]`. DONE, BUSY and ERROR appear on `uio[0]`, `uio[1]` and `uio[2]`, respectively.

**External measurement.** The rising clock edge that samples START defines time zero. A rising STOP launches a transition into a tapped delay line. A subsequent rising clock edge captures both the coarse count and the line's progress. In the result `CCCCMMMM`, C counts 20 ns periods to capture and M measures the remaining time from STOP to capture. The host reconstructs the interval as `C × clock_period − medium_delay[M] + offset`. For example, `0x35` gives 49,025 ps with an illustrative spacing of 2,195 ps per medium code and zero offset. Use measured bin delays for calibration.

C ranges from 1 to 15. Capture must occur by edge 15, or 300 ns after the accepted START at 50 MHz. A STOP close to a rising edge may capture one cycle later. A very early STOP can arrive before the input is armed. The minimum usable separation depends on physical timing.

**Internal Vernier experiment.** START launches a slow edge and a delayed fast edge. Thirteen comparators record where the fast edge catches up. A valid result is `0000FFFF` with F from 0 to 12. A later catch-up gives a larger F. External STOP is ignored. VCTRL supplies switching current to the delay generator. With an ideal source in nominal routed simulation, 2.8 V returned bin 11 and 3.1 V returned bin 10. Board operation requires the GF26c pad and analog-switch voltage and current ratings.

## How to test

1. Supply the 50 MHz reference, enable the project and assert reset low. Hold START and STOP low. Select MODE, release reset and allow at least 22 clock cycles before the first START. Allow the same settling time after an idle mode change. Keep unused digital inputs low.
2. With BUSY low, assert START before the intended rising edge and meet setup and hold. In external mode, apply one rising STOP after that edge. In fine mode, hold VCTRL steady throughout the shot.
3. Wait for the new transaction to finish with DONE high and BUSY low. Read the byte only when ERROR is low. A missing or late STOP, a saturated delay line or an invalid tap pattern sets ERROR and preserves the previous successful byte.
4. Sample START low before requesting another shot. Holding it high does not retrigger. Reset or disabling the project clears data and status.

For a protocol check in nominal routed simulation, a 47.4 ns external interval returned `0x35`. A subsequent missing STOP should complete with DONE and ERROR high and retain `0x35`. Checking the retained byte together with both flags distinguishes a timeout from a second successful conversion.
