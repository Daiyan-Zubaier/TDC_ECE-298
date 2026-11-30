# VCTRL electrical comparison

Actual GDS RC, ideal supplies. Loaded means schematic Vernier/status/encoder.

| Corner | VCTRL (V) | Load | Step (ps) | Prelayout delay (ns) | Extracted delay (ns) | Core high current (µA) |
|---|---:|---|---:|---:|---:|---:|
| typical | 2.0 | 5 fF | 5 | 1.572071 | 2.513823 | 19.013110 |
| typical | 2.0 | Vernier | 5 | 1.579357 | 2.521613 | 19.030130 |
| typical | 2.8 | 5 fF | 5 | 0.937613 | 1.500132 | 0.000279 |
| typical | 2.8 | Vernier | 5 | 0.943182 | 1.506432 | 0.018195 |
| typical | 3.0 | 5 fF | 5 | 0.865904 | 1.384343 | 0.000042 |
| typical | 3.0 | Vernier | 5 | 0.871379 | 1.390576 | 0.017988 |
| ff | 2.0 | 5 fF | 5 | 1.003526 | 1.539920 | 76.344010 |
| ff | 2.0 | Vernier | 5 | 1.009381 | 1.545897 | 76.357430 |
| ff | 2.8 | 5 fF | 5 | 0.612533 | 0.946856 | 1.017465 |
| ff | 2.8 | Vernier | 5 | 0.616504 | 0.951271 | 1.028771 |
| ff | 3.0 | 5 fF | 5 | 0.569271 | 0.879977 | 0.005115 |
| ff | 3.0 | Vernier | 5 | 0.573116 | 0.884315 | 0.016387 |
| ss | 2.0 | 5 fF | 5 | 2.683861 | 4.444486 | 1.872639 |
| ss | 2.0 | Vernier | 5 | 2.695486 | 4.457059 | 1.889623 |
| ss | 2.8 | 5 fF | 5 | 1.588223 | 2.619666 | 0.000056 |
| ss | 2.8 | Vernier | 5 | 1.597682 | 2.630464 | 0.016901 |
| ss | 3.0 | 5 fF | 5 | 1.460357 | 2.406356 | 0.000052 |
| ss | 3.0 | Vernier | 5 | 1.469702 | 2.417079 | 0.020021 |
| typical | 2.8 | 5 fF | 2.5 | 0.937107 | 1.499805 | 0.000279 |
| typical | 2.8 | Vernier | 2.5 | 0.942688 | 1.506097 | 0.018200 |

The core-current measurement includes the bench driver and, in loaded cases, the surrounding schematic circuit. Both supply currents and integrated charges are retained in verification.json. These results do not model the pad/analog switch or certify a safe external VCTRL range.
