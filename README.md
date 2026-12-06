![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg) ![](../../workflows/test/badge.svg) ![](../../workflows/fpga/badge.svg)

# GF180 raw TDC and internal Vernier demonstration

This project preserves the four-bit coarse counter, synchronous START / asynchronous STOP, thirteen-stage fine Vernier, adjustable-supply delay generator, and eight-bit raw interface. MODE=0 returns `CCCCMMMM`; MODE=1 returns `0000FFFF`. DONE, BUSY and ERROR are UIO0–2. Calibration stays on the host. The intended Tiny Tapeout allocation is **1×2 tiles and one analog pin**, VCTRL on UA0, with a 50 MHz reference and the GF180MCU D 7-track standard-cell library.

**Verilog in `src/` is the electrical source of truth.** Component and system transistor benches use the same generated definitions in `synth/`. Hand-drawn schematics are preserved as reference material. The fine demonstration is independent of the external coarse-medium measurement.

**Layout:** [labeled floorplan](layout/routed/floorplan.png), [routed metal view](layout/routed/final/preview.png), and [deliverables / verification](layout/routed/README.md). Open the packaged layout with `make layout-final-open`.

```sh
make doctor                         # report tools and PDK detection
make setup                          # existing Docker flow; native option below
make synth netlist                  # map, audit, generate SPICE and Xschem views
make test test-mapped                # functional protocol / exhaustive digital tests
make sim-components                 # actual GF180 transistor component tests
make sim-system                     # complete transistor transactions, both modes
make characterize-quick             # sampled transfer / PVT / VCTRL characterization
make plots                          # report figures + underlying numerical data
make xschem BENCH=demo              # embedded graphs, click LOAD WAVES after simulation
```

On a school VM, use `TDC_BACKEND=native` with user-installed tools and `PDK_ROOT`. `NETLISTS=prebuilt` skips Yosys after checking that the saved generated circuits match their sources. There is no behavioral-model fallback for electrical simulations. See [environment setup](docs/environment.md).

| Start here | Contents |
|---|---|
| [Workflow and repository map](docs/workflow.md) | Source files, generated outputs, exact commands, Xschem integration |
| [Component guide](docs/components.md) | Circuit topology, polarity, loading, test coverage |
| [Architecture](docs/architecture.md) / [pinout and operation](docs/info.md) | Modes, START timing, raw output, calibration |
| [Verification and current results](docs/validation.md) | Executed checks, evidence classes, limitations |
| [Physical requirements](docs/layout.md) / [constraints](docs/configuration.md) | Supply isolation, placement, extraction and signoff tasks |
| [Beginner layout guide](docs/layout_guide/README.md) | Install/open Magic and the layout tools; step-by-step practice, VCTRL island, placement, routing and verification |
| [Audit and discrepancies](docs/refactor_audit.md) | Original mismatches, changes, remaining concerns |
| [Historical material](docs/legacy.md) | Original drawings and previous reports, clearly separated |

`make help` lists every target. The full verification commands and limitations are in [validation.md](docs/validation.md); `make evidence` saves a compact checked snapshot in `reports/refactor_validation.json`. Current reproducible figures are generated into `reports/current/`; each has source measurements beside it. Original `reports/walkthrough/`, its ZIP and `reports/validation.json` remain historical evidence and are not current physical validation. The top-level block now has [completed routing and local physical verification](layout/routed/README.md), including DRC/LVS and extracted digital timing. Analog calibration, pad/power analysis and shuttle signoff remain.

## Optional VS Code dev container

The original Tiny Tapeout `.devcontainer/` setup is available through VS Code's
**Dev Containers: Reopen in Container** command. It provides the template's RTL
simulation and editor tools. Its LibreLane 2.4.2 setup is retained from the
template; the project's physical flow uses LibreLane 3.0.14 through `tools/`.
For the full TDC toolchain and PDK setup, follow [environment setup](docs/environment.md).

## Tiny Tapeout resources

- [Tiny Tapeout](https://tinytapeout.com) and [FAQ](https://tinytapeout.com/faq/)
- [Enable GitHub Pages for workflow results](https://tinytapeout.com/faq/#my-github-action-is-failing-on-the-pages-part)
- [Digital design lessons](https://tinytapeout.com/digital_design/) and [semiconductor lessons](https://tinytapeout.com/siliwiz/)
- [Community](https://tinytapeout.com/discord)
- [Local hardening guide](https://www.tinytapeout.com/guides/local-hardening/)
- [Shuttle submission](https://app.tinytapeout.com/)
