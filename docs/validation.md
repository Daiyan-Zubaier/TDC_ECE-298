# Raw four-bit converter validation

This evidence applies to the clock-aligned START revision in [architecture.md](architecture.md). Calibration/time conversion are external. The [architecture comparison](architecture_changes.md) distinguishes the original proposal from the immediate eight-bit predecessor. The compact [architecture_baseline.json](../reports/data/architecture_baseline.json) retains the before-change measurements; obsolete source snapshots and reports have been removed. The active [illustrated guide](simulation_walkthrough.md), HTML and review ZIP describe this revision.

| Check | Result |
|---|---|
| RTL / mapped / placed functional protocol | PASS / PASS / PASS |
| Encoders | Exhaustive 65,536 medium inputs and all fine patterns; raw decoder also checked |
| Controller | 260 transactions: all raw field values, wrap/late STOP, bubbles, saturation, timeout, disable |
| Protocol | Clock-aligned START, held START, extra edges, unused SEL/calibration pins, fine mode, mode changes, reset |
| Stage and DC SPICE | Medium=6, fine=2, four-bit counter reset/count, inverter and NFET checks |
| Full-core reset OP | Data/status/output enables checked in mapped transistor hierarchy |
| Demo SPICE | Existing supply-controlled delay and loaded nine-comparator chain checked |
| STOP endpoint SPICE | 20 phase/PVT points with the four-bit endpoint |
| Host conversion | 120 sampled endpoint replays; no on-chip arithmetic |
| Physical preservation | One 54-cell endpoint and 27 Vernier cells retain types and internal connections |

Synthesis maps to **396 leaf instances versus 2,053 before (80.7% fewer)**, counting the three-cell analog generator as one macro in both totals. This is a like-for-like synthesis comparison; physical filler/tap/clock cells are not included.

The refreshed 346.64 × 325.36 µm placement/CTS checkpoint contains **1336 instances** and **19809.2 µm² instance area**, including physical cells and the 40×40 µm analog reservation. The preceding checkpoint reported 3,384 instances and 79,380.3 µm². Reported utilization is **18.35%**. Area savings are placement estimates, not a routing guarantee.

| Digital timing corner | Setup slack (ns) | Hold slack (ns) | Slew violations | Fanout violations |
|---|---:|---:|---:|---:|
| nom_tt_025C_3v30 | 5.9342 | 0.4975 | 0 | 1 |
| nom_ff_n40C_3v60 | 7.5728 | 0.1688 | 0 | 1 |
| nom_ss_125C_3v00 | 1.9801 | 1.2992 | 9 | 1 |

The four-bit count has a 320 ns repetition period; capture edge 16 is rejected. A valid STOP must capture by edge 15 (300 ns), allowing margin for physical setup/hold. The raw code has no decimal/200 ps formatting. Resolution and offset require external calibration.

The MODE exception follows inserted buffers and exempts only the protocol-qualified MODE input. Held snapshots retain the 100 ns transfer bound after 16 settling clocks. The START input is timed relative to the reference clock. The analog island has no timing arcs in its placement abstract.

These are prelayout/placement checks. Routing, extracted timing, analog matching, input-aperture/metastability characterization and DRC/LVS remain. Behavioral digital delays do not establish analog accuracy. See `reports/validation.json` for values, source hashes and the checkpoint path.
