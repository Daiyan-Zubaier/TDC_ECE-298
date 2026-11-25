# Current and historical evidence

Run `make plots` to generate `current/README.md`, figures and their numerical data from the shared Verilog-derived electrical circuits. `make evidence` checks the required regression evidence and writes [refactor_validation.json](refactor_validation.json); it exits with an error and marks the snapshot partial if required results are missing. The snapshot records source/circuit hashes and remaining limitations; it is not physical signoff. See [validation.md](../docs/validation.md) for the exact simulation commands and evidence classes.

The following original November 18 artifacts are retained as **historical snapshots**. Their component implementations, placement counts and results must not be substituted for the refactored design's evidence:

- [HTML report](walkthrough/walkthrough.html) and [review ZIP](tdc_simulation_report.zip).
- [Validation record](validation.json) and [data index](data/README.md).
- [Figure manifest](walkthrough/figures.json) and [provenance](walkthrough/provenance.json).
- [Architecture baseline](data/architecture_baseline.json).

`make report` now aliases the current plotting workflow. `make walkthrough` runs the current component benches and plots; it does not overwrite the historical report. See [legacy.md](../docs/legacy.md) for the retained material.
