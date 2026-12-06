# Routed TDC post-layout sweeps

Netlist `build/routed_tdc/vernier13_spice/circuit.spice` (sha256 9e67f63a9d07…), 13 routed Vernier stages (benches.py: 13). VCTRL scaling: ratio.

Points: 13; status {'COMPLETE': 13}; failures by category none.

## Fine-mode VCTRL sweep

| VCTRL (V) | Fine bits | Code | State | Raw | D/B/E | Launch→delayed (ns) | Failures |
|---:|---|---:|---|---|---|---:|---|
| 2.40 | 0000000000000 | 13 | no_catch_up | 0x00 | 101 | 1.916 | none |
| 2.50 | 0000000000001 | 12 | in_range | 0x0C | 100 | 1.810 | none |
| 2.60 | 0000000000001 | 12 | in_range | 0x0C | 100 | 1.719 | none |
| 2.70 | 0000000000011 | 11 | in_range | 0x0B | 100 | 1.640 | none |
| 2.80 | 0000000000011 | 11 | in_range | 0x0B | 100 | 1.571 | none |
| 2.90 | 0000000000011 | 11 | in_range | 0x0B | 100 | 1.511 | none |
| 3.00 | 0000000000111 | 10 | in_range | 0x0A | 100 | 1.457 | none |
| 3.10 | 0000000000111 | 10 | in_range | 0x0A | 100 | 1.409 | none |
| 3.20 | 0000000000111 | 10 | in_range | 0x0A | 100 | 1.366 | none |
| 3.30 | 0000000001111 | 9 | in_range | 0x09 | 100 | 1.327 | none |
| 3.40 | 0000000001111 | 9 | in_range | 0x09 | 100 | 1.292 | none |
| 3.50 | 0000000001111 | 9 | in_range | 0x09 | 100 | 1.261 | none |
| 3.60 | 0000000001111 | 9 | in_range | 0x09 | 100 | 1.232 | none |

In-range fine codes for VCTRL 2.50, 2.60, 2.70, 2.80, 2.90, 3.00, 3.10, 3.20, 3.30, 3.40, 3.50, 3.60 V; outside that window the Vernier saturates.

