# Xschem views

`generated/*.sym` and `testbenches/*.sch` are generated from the authoritative electrical manifest and shared bench definitions. Run `make netlist`, then `make xschem BENCH=fine` (or `medium`, `vcd`, `demo`, `coarse_counter`, `encoders`, `system`, `system_fine`). The primitive symbols reference the same generated SPICE as the full system, with explicit supply and scalar bus pins. Use the embedded **LOAD WAVES** button after running the simulation.

The original drawings and symbols in this directory are preserved for education and architecture visualization. Their added banners identify them as **reference-only**; editing them does not affect synthesized circuits. They may have different loading or bus labels from the actual design. Make lasting changes in `src/`, `scripts/benches.py` or `scripts/xschem_views.py`. See [workflow](../docs/workflow.md) for saved-node names and dependency handling.
