# Preserved reference and historical material

The hand-drawn schematics in `schem/` are retained with reference-only labels. Their wiring, devices and original educational layout remain intact. They do not generate any authoritative TDC circuit. The live Xschem pages are in `schem/testbenches/`, and their symbols in `schem/generated/`.

The old medium drawing is a **different topology/loading** from the system chain: one delay cell per tap and `dffq_4` capture cells. Its medium=6 result at 7 ns is historical teaching evidence; the shared system chain gives a different code. The old `src/counter.v` likewise counts rising edges and has synchronous reset. Those circuits must not be used to claim validation or calibration of the current system.

`reports/validation.json`, `reports/data/`, `reports/walkthrough/` and `reports/tdc_simulation_report.zip` preserve the previous saved report, dated November 18, 2026. Their source hashes identify their original scope. They are not overwritten with claims about this refactor. The current report is created by `make plots` in `reports/current/`. Previous placed/area/timing results are historical until the current hierarchy has been physically rebuilt and audited.

Older report helpers remain in `scripts/` to preserve the original work. Direct entry points that could overwrite circuits or regenerate obsolete schematics/reports now explain that they are retired. In particular, schematic extraction can no longer overwrite the authoritative VCTRL netlist. `synth/legacy/` holds the previous standalone mapped views; only files listed in the current `synth/manifest.json` are authoritative generated artifacts.

To reproduce a historical figure, use an isolated checkout of its original source revision and its documented tool/PDK setup. For the inspected report and teaching graphs, that starting point is `0155ac6`; its README/environment guide provides the old command sequence. Do not mix that revision's generated files with the current electrical library. Archived snapshots are preserved as evidence, not silently updated or presented as fresh simulations.
