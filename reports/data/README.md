# Historical report snapshot

These original files are preserved from the inspected November 18 revision. They are not new validation of the refactor. Run `make plots` for `reports/current/`; see `docs/legacy.md`.

# Report data index

The current architecture is the raw four-bit converter with clock-aligned START. `make report` copies saved evidence into this directory and records its hashes in [provenance.json](../walkthrough/provenance.json). It does not rerun hardware tests.

| File | Scope |
|---|---|
| [cm_endpoint_sweeps.json](cm_endpoint_sweeps.json) | 14 phase/PVT samples of the four-bit STOP endpoint |
| [cm_endpoint_boundaries.json](cm_endpoint_boundaries.json) | Six additional boundary samples, including deferred capture |
| [raw_replay.json](raw_replay.json) | 120 host-side raw conversions; no RTL arithmetic |
| [cm_coefficients.json](cm_coefficients.json) | Retained loaded medium-scale estimates, not uniform-bin guarantees |
| [internal_demo.json](internal_demo.json) | Retained 20-point characterization of the unchanged supply generator and loaded Vernier chain |
| [demo_schematic_results.json](demo_schematic_results.json) | Rechecked nominal demo schematic result |
| [spice_assertions.json](spice_assertions.json) | Four-bit independent counter, encoder and device checks |
| [system_op_results.json](system_op_results.json) | Current mapped-core reset operating point |
| [presentation_waveforms.json](presentation_waveforms.json) | Fresh small-bench deck and raw hashes for the screenshots |
| [configuration_audit.json](configuration_audit.json) | Current configuration versus the repository template, including the unchanged protected section |
| [architecture_baseline.json](architecture_baseline.json) | Compact original specifications and predecessor metrics, used only for comparison |

Obsolete arithmetic-replay data and report archives have been removed. The active replay dataset is the 120-case raw host conversion. [validation.json](../validation.json) is the current top-level record; [validation.md](../../docs/validation.md) explains the checks and limitations.
