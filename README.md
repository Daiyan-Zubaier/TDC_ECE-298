# GF180 time-to-digital converter

This Tiny Tapeout design measures the interval from a clock-aligned START to an asynchronous STOP. It also includes a separate, 13-stage Vernier experiment driven by an on-chip delay generator. Both modes return one raw byte. The design uses a 50 MHz clock, a 1×2 tile allocation and one analog pin on GF180MCU D.

- [Datasheet](docs/info.md) — pins, measurement sequence, result decoding and operating limits.
- [Design and verification report](docs/design.md) — architecture decisions, layout revisions, measured waveforms, capture limits and mismatch results.
- [Original proposal](docs/proposal.md) — the course targets as submitted in `0b32d7d`.

## Build and verify

Run the commands below from the repository root.

- **Docker** — `make setup` installs the pinned GF180 PDK, Python environment and EDA tool images. For physical design, use `make layout-tools` and check the installation with `make layout-smoke`.
- **Native** — Export `TDC_BACKEND=native` and run `make setup` to install the Python dependencies. RTL tests need Icarus and vvp. For mapped tests or transistor simulations, point `PDK_ROOT` at the directory containing `gf180mcuD/`. Electrical simulation uses ngspice, netlisting uses Xschem, and rebuilding mapped circuits uses Yosys.

```sh
make doctor                              # show tools and PDK location
make test                                # encoder, controller and RTL protocol tests
make test-mapped NETLISTS=prebuilt        # check saved netlist hashes, then test mapped logic
make sim-components sim-system NETLISTS=prebuilt
make characterize-quick NETLISTS=prebuilt
make plots                               # plot saved simulation data
python3 scripts/decode_raw.py 0x35 --medium-ps 2195
```

Edit the Verilog in `src/` and run `make synth netlist` to regenerate the mapped circuits and Xschem benches. Use `make xschem BENCH=fine` to inspect a bench and `make help` for additional characterization and layout commands.

The Tiny Tapeout docs workflow builds the submission datasheet from `docs/info.md` on each push. [Workflow](.github/workflows/docs.yaml)

## Layout and results

- The current 13-stage physical deliverables are the [GDS](gds/tt_um_tdc.gds) and [LEF](lef/tt_um_tdc.lef). Use `make layout-final-open` to inspect the GDS in KLayout. The saved route recorded zero Magic DRC, LVS and antenna errors, with worst setup slack of +1.555 ns and hold slack of +0.195 ns. To repeat routing, run `make layout-route NETLISTS=prebuilt ROUTE_TAG=my_route` and inspect `build/routed_tdc/my_route/views/metrics.json`.
- The routed corner sweep returned `0x35` for the nominal external shot and `0x0A` for the nominal fine shot at VCTRL = 3.1 V. Eight near-edge STOP points captured one cycle later than expected. The VCTRL sweep returned valid fine codes at the sampled points from 2.5 to 3.6 V. These are simulated operating points. Pad limits, calibrated silicon accuracy and power integrity require separate verification. [Corner, phase and aperture results](results/vernier13/sweeps/summary.md) · [VCTRL results](results/vernier13/sweeps/vctrl_summary.md)
- For prelayout mismatch, run `./tools/run python3 scripts/monte_carlo.py --bench both --corner ff --dummy-load --runs 32`. Results are written under `build/montecarlo/`. The saved study covers 32 seeds each for the fine and medium lines at FF, SS, FS and SF. [Monte Carlo data and reproduction commands](results/vernier13/monte_carlo/README.md)
- The nine-stage route has its own floorplan, OpenROAD database and verification records. Those measurements apply to that earlier layout. [Nine-stage route archive](layout/routed/README.md)
