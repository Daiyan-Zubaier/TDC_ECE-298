# Historical report snapshot

These original files are preserved from the inspected November 18 revision. They are not new validation of the refactor. Run `make plots` for `reports/current/`; see `docs/legacy.md`.

# Current TDC reports

These active artifacts describe the raw four-bit converter with clock-aligned START, one STOP endpoint and external calibration.

- [Self-contained HTML report](walkthrough/walkthrough.html): current figures, architecture comparison and validation.
- [Review ZIP](tdc_simulation_report.zip): documentation, figures, compact data and review sources; extract before opening Markdown.
- [Validation record](validation.json): current saved test/placement evidence and source hashes.
- [Data index](data/README.md): current endpoint/host-replay data and the retained unchanged demo characterization.
- [Figure manifest](walkthrough/figures.json) and [provenance](walkthrough/provenance.json): hashes and scope.
- [Architecture baseline](data/architecture_baseline.json): compact predecessor metrics supporting the before/after comparison.

Run `make report` from the repository root to rebuild from saved evidence, or `make walkthrough` to refresh small-bench waveforms and screenshots first. Neither command reruns the full digital/placement verification suite. [environment.md](../docs/environment.md) gives the complete reproduction sequence.
