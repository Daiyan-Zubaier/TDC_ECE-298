# Routed TDC post-layout sweeps

Netlist `build/routed_tdc/vernier13_spice/circuit.spice` (sha256 9e67f63a9d07…), 13 routed Vernier stages (benches.py: 13). VCTRL scaling: ratio.

Points: 50; status {'COMPLETE': 50}; failures by category {'slipped_capture': 8}.

## PVT corners

| Point | VDD | T (°C) | VCTRL | Raw | D/B/E | Code | Failures |
|---|---:|---:|---:|---|---|---|---|
| pvt_tt_external | 3.3 | 25 | 2.800 | 0x35 | 100 | 5 | none |
| pvt_tt_fine | 3.3 | 25 | 3.100 | 0x0A | 100 | 10 | none |
| pvt_tt_timeout | 3.3 | 25 | 2.800 | 0x00 | 101 | 0 | none |
| pvt_ff_external | 3.6 | -40 | 3.055 | 0x39 | 100 | 9 | none |
| pvt_ff_fine | 3.6 | -40 | 3.382 | 0x09 | 100 | 9 | none |
| pvt_ff_timeout | 3.6 | -40 | 3.055 | 0x00 | 101 | 0 | none |
| pvt_ss_external | 3 | 125 | 2.545 | 0x33 | 100 | 3 | none |
| pvt_ss_fine | 3 | 125 | 2.818 | 0x0A | 100 | 10 | none |
| pvt_ss_timeout | 3 | 125 | 2.545 | 0x00 | 101 | 0 | none |

## STOP phase across one reference period

| Point | Interval (ns) | Coarse (exp) | Medium | D/B/E | STOP→edge (ns) | clk→Q (ns) | Residual (ns) | Failures |
|---|---:|---|---:|---|---:|---:|---:|---|
| phase_040p500ns | 40.500 | 3 (3) | 8 | 100 | 19.500 | 1.795 | -0.44 | none |
| phase_041p500ns | 41.500 | 3 (3) | 8 | 100 | 18.500 | 1.793 | +0.56 | none |
| phase_042p500ns | 42.500 | 3 (3) | 7 | 100 | 17.500 | 1.797 | -0.78 | none |
| phase_043p500ns | 43.500 | 3 (3) | 7 | 100 | 16.500 | 1.794 | +0.22 | none |
| phase_044p500ns | 44.500 | 3 (3) | 7 | 100 | 15.500 | 1.790 | +1.22 | none |
| phase_045p500ns | 45.500 | 3 (3) | 6 | 100 | 14.500 | 1.796 | -0.12 | none |
| phase_046p500ns | 46.500 | 3 (3) | 6 | 100 | 13.500 | 1.789 | +0.88 | none |
| phase_047p500ns | 47.500 | 3 (3) | 5 | 100 | 12.500 | 1.794 | -0.47 | none |
| phase_048p500ns | 48.500 | 3 (3) | 5 | 100 | 11.500 | 1.794 | +0.53 | none |
| phase_049p500ns | 49.500 | 3 (3) | 4 | 100 | 10.500 | 1.795 | -0.81 | none |
| phase_050p500ns | 50.500 | 3 (3) | 4 | 100 | 9.500 | 1.797 | +0.19 | none |
| phase_051p500ns | 51.500 | 3 (3) | 4 | 100 | 8.500 | 1.792 | +1.19 | none |
| phase_052p500ns | 52.500 | 3 (3) | 3 | 100 | 7.500 | 1.797 | -0.16 | none |
| phase_053p500ns | 53.500 | 3 (3) | 3 | 100 | 6.500 | 1.793 | +0.84 | none |
| phase_054p500ns | 54.500 | 3 (3) | 2 | 100 | 5.500 | 1.797 | -0.50 | none |
| phase_055p500ns | 55.500 | 3 (3) | 2 | 100 | 4.500 | 1.796 | +0.50 | none |
| phase_056p500ns | 56.500 | 3 (3) | 1 | 100 | 3.500 | 1.797 | -0.85 | none |
| phase_057p500ns | 57.500 | 3 (3) | 1 | 100 | 2.500 | 1.797 | +0.15 | none |
| phase_058p500ns | 58.500 | 3 (3) | 1 | 100 | 1.500 | 1.791 | +1.15 | none |
| phase_059p500ns | 59.500 | 3 (3) | 0 | 100 | 0.500 | 1.813 | -0.19 | none |

## STOP around the capture edge

| Point | Interval (ns) | Coarse (exp) | Medium | D/B/E | STOP→edge (ns) | clk→Q (ns) | Residual (ns) | Failures |
|---|---:|---|---:|---|---:|---:|---:|---|
| aperture_m500ps | 59.500 | 3 (3) | 0 | 100 | 0.500 | 1.813 | -0.19 | none |
| aperture_m450ps | 59.550 | 3 (3) | 0 | 100 | 0.450 | 1.847 | -0.14 | none |
| aperture_m400ps | 59.600 | 4 (3) | 9 | 100 | 20.400 | 1.792 | +1.01 | slipped_capture |
| aperture_m350ps | 59.650 | 4 (3) | 9 | 100 | 20.350 | 1.792 | +1.06 | slipped_capture |
| aperture_m300ps | 59.700 | 4 (3) | 9 | 100 | 20.300 | 1.793 | +1.11 | slipped_capture |
| aperture_m250ps | 59.750 | 4 (3) | 9 | 100 | 20.250 | 1.793 | +1.16 | slipped_capture |
| aperture_m200ps | 59.800 | 4 (3) | 9 | 100 | 20.200 | 1.793 | +1.21 | slipped_capture |
| aperture_m150ps | 59.850 | 4 (3) | 9 | 100 | 20.150 | 1.795 | +1.26 | slipped_capture |
| aperture_m100ps | 59.900 | 4 (3) | 8 | 100 | 20.100 | 1.796 | -1.04 | slipped_capture |
| aperture_m050ps | 59.950 | 4 (3) | 8 | 100 | 20.050 | 1.798 | -0.99 | slipped_capture |
| aperture_p000ps | 60.000 | 4 (4) | 8 | 100 | 20.000 | 1.800 | -0.94 | none |
| aperture_p050ps | 60.050 | 4 (4) | 8 | 100 | 19.950 | 1.798 | -0.89 | none |
| aperture_p100ps | 60.100 | 4 (4) | 8 | 100 | 19.900 | 1.801 | -0.84 | none |
| aperture_p150ps | 60.150 | 4 (4) | 8 | 100 | 19.850 | 1.801 | -0.79 | none |
| aperture_p200ps | 60.200 | 4 (4) | 8 | 100 | 19.800 | 1.801 | -0.74 | none |
| aperture_p250ps | 60.250 | 4 (4) | 8 | 100 | 19.750 | 1.801 | -0.69 | none |
| aperture_p300ps | 60.300 | 4 (4) | 8 | 100 | 19.700 | 1.801 | -0.64 | none |
| aperture_p350ps | 60.350 | 4 (4) | 8 | 100 | 19.650 | 1.801 | -0.59 | none |
| aperture_p400ps | 60.400 | 4 (4) | 8 | 100 | 19.600 | 1.801 | -0.54 | none |
| aperture_p450ps | 60.450 | 4 (4) | 8 | 100 | 19.550 | 1.801 | -0.49 | none |
| aperture_p500ps | 60.500 | 4 (4) | 8 | 100 | 19.500 | 1.801 | -0.44 | none |

Coarse/medium fit over 41 valid phase/aperture points: medium LSB 2.345 ns, offset -0.306 ns. Typical capture clock-to-Q 1.797 ns; points more than 200 ps above it are flagged.

## Failures

| Point | Category | Detail |
|---|---|---|
| aperture_m400ps | slipped_capture | coarse 4 vs 3 for STOP 59.6 ns after START (+1 cycle) |
| aperture_m350ps | slipped_capture | coarse 4 vs 3 for STOP 59.65 ns after START (+1 cycle) |
| aperture_m300ps | slipped_capture | coarse 4 vs 3 for STOP 59.7 ns after START (+1 cycle) |
| aperture_m250ps | slipped_capture | coarse 4 vs 3 for STOP 59.75 ns after START (+1 cycle) |
| aperture_m200ps | slipped_capture | coarse 4 vs 3 for STOP 59.8 ns after START (+1 cycle) |
| aperture_m150ps | slipped_capture | coarse 4 vs 3 for STOP 59.85 ns after START (+1 cycle) |
| aperture_m100ps | slipped_capture | coarse 4 vs 3 for STOP 59.9 ns after START (+1 cycle) |
| aperture_m050ps | slipped_capture | coarse 4 vs 3 for STOP 59.95 ns after START (+1 cycle) |

