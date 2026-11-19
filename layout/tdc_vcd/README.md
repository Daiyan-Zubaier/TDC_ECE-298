# Analog layout reservation

These LEF/Liberty files reserve 40 × 40 µm for the three-cell supply-controlled delay in `schem/tdc_vcd.sch`. They contain no completed island geometry or characterized timing arcs. There is deliberately no GDS. The placement checkpoint is a starting point for custom layout, not a tapeout artifact. Replace these abstracts with an extracted, DRC/LVS-clean macro after layout; characterize its loaded delay and leakage again.

The current parent is the raw four-bit converter with one STOP endpoint and one standalone Vernier chain. VCTRL is UA0, a supply connection for the two delay cells; the restoring buffer uses core power. The raw output interface does not change this island's I/VCTRL/Z/power connections.

See [layout.md](../../docs/layout.md) for the current placement and integration work, [architecture.md](../../docs/architecture.md) for the signal path, and [validation.md](../../docs/validation.md) for evidence. Regenerate the reservation with `scripts/prepare_analog_layout.py` through `make layout-start`; final macro geometry and extracted timing still need to replace it.
