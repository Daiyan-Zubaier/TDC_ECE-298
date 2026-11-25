# Routed transistor transactions

Nominal TT, 3.3 V core, 25 °C. These use vendor transistor cells, routed signal RC and VCTRL device/RC extraction with ideal top-level rails.

| Case | VCTRL (V) | Maximum step (ps) | Raw byte(s) | Flags |
|---|---:|---:|---|---|
| external | 2.8 | 100 | 0x35 | 1 |
| fine | 3.1 | 25 | 0x08 | 1 |
| repeat | 2.8 | 100 | 0x35, 0x35 | 1, 1 |
| timeout | 2.8 | 100 | 0x00 | 5 |
| fine_half | 3.1 | 12.5 | 0x08 | 1 |

Flags 1 means DONE with no error; flags 5 means DONE + ERROR, expected for the missing-STOP timeout. Every valid result matches the actual saved snapshot bits, and repeated shots show a fresh launch/BUSY handshake. Fine and half-step fine results agree.

These transactions do not establish delay-bin resolution, PVT/mismatch/aperture coverage, whole-block current, pad/switch limits or IR/EM. Supply-only fillers are omitted under the ideal-rail assumption. Raw waveform/table hashes and source/model hashes are retained in the JSON results.

The separate original-bias fine transaction at 2.8 V returned raw 0x00, flags 5, snapshot code 9. Its deck and results are retained under `simulations/original_bias_fine/`.
