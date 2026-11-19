# GF180 raw four-bit TDC and internal Vernier demo

A conversion-only TDC for a **1×2 GF180 analog tile**, using a 50 MHz reference. START is clock-aligned; STOP is asynchronous. One medium endpoint and a four-bit interval counter produce **`CCCCMMMM`** directly on the output pins. Internal fine-demo mode puts the raw fine bin in the same low nibble: **`0000FFFF`**. Calibration and time conversion run on an external computer.

The latest change removes the arithmetic engine, serial calibration block, START endpoint and byte-selection logic. Mapped instances fell **2,053 → 396 (80.7%)**, and placed instance area fell **79,380.3 → 19,809.2 µm² (75.0%)**. Reported placement utilization is **18.35%**. These comparisons use the immediate eight-bit predecessor, not the original proposal's unimplemented targets.

At 50 MHz, valid STOP captures must occur by the **300 ns reference edge**, with input-aperture margin. The four-bit counter's repetition period is 320 ns; capture at edge 16 is rejected. There is no 200 ps external-resolution claim.

## Documentation

| Document | Purpose |
|---|---|
| [Operating guide](docs/info.md) | Pinout, shot sequence, range and host decoding |
| [Architecture](docs/architecture.md) | Counter, single endpoint, fine demo and controller |
| [Original versus current architecture](docs/architecture_changes.md) | Design evolution, tradeoffs, removed circuitry and area comparison |
| [Revised proposal](docs/proposal.md) | Current scope, achieved checks and remaining deliverables |
| [Illustrated simulation guide](docs/simulation_walkthrough.md) | Current schematics, plots and evidence explanations |
| [Validation](docs/validation.md) | Results, timing, area and limitations |
| [Layout](docs/layout.md) | Current placement and supply-island work |
| [Configuration](docs/configuration.md) | Preservation settings and timing constraints |
| [Environment](docs/environment.md) | Tool versions and reproducible commands |
| [Tests](test/README.md) | Digital/analog test coverage and model limits |
| [Schematic and test file guide](docs/schematic_checks.md) | Each circuit, symbol and test file; automated assertions versus waveform measurements |
| [Diagram prompt](docs/diagram_prompt.md) | Current facts for presentation diagrams |

The [self-contained HTML report](reports/walkthrough/walkthrough.html) embeds current figures. The [review ZIP](reports/tdc_simulation_report.zip) contains documentation, data, figures and review sources. The [architecture comparison](docs/architecture_changes.md) and [compact baseline](reports/data/architecture_baseline.json) retain the relevant before/after facts without obsolete source copies or report bundles.

```sh
make setup          # pinned local tools and GF180 PDK
make validate       # RTL/mapped protocol, stage/demo SPICE, core reset OP
make demo-sweep      # loaded internal demo across PVT/control voltage
make endpoint-sweep boundary-sweep replay  # STOP endpoint + host conversion
make layout-start   # refresh placement/CTS and preservation/timing audit
make test-placed
make walkthrough    # fresh small-bench waveforms/screenshots, report and ZIP
make report         # rebuild documentation artifacts from existing evidence
make xschem         # open schem/tdc.sch
python3 scripts/decode_raw.py 0x35 --medium-ps 2195
```

`schem/tdc.sch` is the current system integration bench. `schem/tdc_demo.sch` shows the internal fine demo. `schem/tdc_vcd.sch` contains the two adjustable-supply delay cells and restoring buffer. `schem/tdc_stages.sch` is an independent component exercise.

RTL/mapped/placed protocol and the reported transistor checks pass. Placement-estimated setup/hold slack is positive at TT/FF/SS; one fanout violation per corner and nine SS slew violations remain. The supply island still needs custom layout and extraction; whole-chip routing, extracted timing and DRC/LVS are unfinished.
