# Dummy-loaded GF180 delay-line Monte Carlo

Each combination used 32 mismatch seeds (1–32), one mismatch-off baseline and one repeat of seed 1. All 256 seeded transients completed. Each group reproduced the repeated seed within 1 fs at the measured taps and showed variation across seeds.

| Line | Corner | VDD (V) | Temp (°C) | Mean interior width (ps) | Across-seed SD (ps) | Mean last bin (ps) | Decoded code (count) | Flagged shots |
|---|---|---:|---:|---:|---:|---:|---|---:|
| fine | FF | 3.6 | -40 | 96.09 | 0.71 | 96.14 | 4 (32) | 0 |
| fine | SS | 3.0 | 125 | 279.11 | 2.84 | 280.90 | 1 (32) | 0 |
| fine | FS | 3.3 | 25 | 133.56 | 1.34 | 134.07 | 2 (15) / 3 (17) | 0 |
| fine | SF | 3.3 | 25 | 184.19 | 1.47 | 185.15 | 2 (32) | 0 |
| medium | FF | 3.6 | -40 | 1292.14 | 1.30 | 1291.18 | 5 (32) | 0 |
| medium | SS | 3.0 | 125 | 4203.96 | 5.54 | 4203.73 | 1 (32) | 0 |
| medium | FS | 3.3 | 25 | 2373.51 | 3.08 | 2372.93 | 2 (32) | 0 |
| medium | SF | 3.3 | 25 | 2136.14 | 2.26 | 2135.52 | 3 (32) | 0 |

The fine stimulus spacing was 400 ps and the medium capture interval was 7 ns. The code counts and flags apply to those stimuli. Each bin width comes from successive tap arrival-time thresholds at half the supply voltage. Fine thresholds use the cumulative slow-minus-fast propagation delay. Medium thresholds use every second delay cell. The mean interior width is the first-to-last threshold span divided by the number of intervening bins. The SD describes variation of that per-seed mean. A flagged shot has an asserted overflow or bubble output.

The simulation DUT adds a GF180 dlya_4 input at slow_12, a dlya_1 input at fast_12, and a dlyc_1 input at taps_31 in the medium bench. The last capture flip-flop stays connected and each dummy output drives no further stage. The run verified these connections in every generated netlist. The dummy loads are specific to these pre-layout simulation decks.

The project FF and SS voltage/temperature pairs are used, with nominal voltage and temperature selected for FS and SF. The PDK applies local device mismatch at each fixed process corner with global random variation disabled. The arrival-time bins omit comparator aperture and routed parasitics. These runs characterize a pre-layout simulation variant.

## Data and reproduction

[Per-seed results](seeds.csv) · [Per-stage delays in picoseconds](stages.csv) · [Tap timing thresholds in picoseconds](edges.csv) · [Corner statistics](corners.csv) · [Bin-width figure](bin_widths.png)

~~~bash
for corner in ff ss fs sf; do
  ./tools/run python3 scripts/monte_carlo.py --bench both --corner "$corner" --dummy-load --runs 32
done
~~~
