# Reproducible environment for the raw four-bit TDC

`tools/setup.sh` installs a user-local Python environment, fetches the PDK and
Tiny Tapeout tools, and builds Xschem, ngspice, Yosys, Icarus, Verilator, KLayout,
Magic and Netgen into a container. Docker access is a prerequisite. No global
PDK paths or shell configuration are changed.

| Component | Pin / tested version |
|---|---|
| Ciel | 2.6.1 |
| GF180MCU D PDK | `54435919abffb937387ec956209f9cf5fd2dfbee` |
| Standard cells | `gf180mcu_fd_sc_mcu7t5v0`, 3.3 V nominal |
| LibreLane | 3.0.14; `ghcr.io/librelane/librelane:3.0.14` |
| TT support tools | `9d13ff3e3e6202090740110438c6a10c1d62ca0f` |
| Xschem / ngspice | Ubuntu 24.04 packages; tested 3.4.4 / 42 |
| Yosys / Icarus | Container packages; tested 0.33 / 12.0 |
| Cocotb | 2.1.0 |
| Magic source | `2c6d97b2f21003fa1778d5658eb02b32724399ab` |
| Netgen source | `d47b7f0ca64360fba13e2034f60134e466dd8f9a` |

PDK/source revisions are fixed; Ubuntu package revisions follow its archive,
so this is not a fully immutable environment lock. Record container digests at
tapeout freeze. See the [GF26c custom-GDS action](https://github.com/TinyTapeout/tt-gds-action/blob/ttgf26c/custom_gds/action.yml)
and [integration settings](https://github.com/TinyTapeout/tt-support-tools/blob/9d13ff3e3e6202090740110438c6a10c1d62ca0f/tech.py).

`tools/run` maps the repository to `/work`, PDK root to `/pdk` read-only, and
writes as the invoking user. `schem/xschemrc` creates model includes in
`build/sim`. Use `make xschem` to load this rc file. GUI access uses DISPLAY and
the X11 socket; all headless validation works without a display.

For normal `xschem` and `ngspice` commands in your host shell, install the
container launchers from the repository root:

```sh
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/tools/desktop" "$HOME/.local/bin/xschem"
ln -s "$PWD/tools/desktop" "$HOME/.local/bin/ngspice"
```

Ensure `~/.local/bin` is on PATH. These commands use the `tdc-tools:local`
Docker image, preserve the calling directory and file arguments, and load the
project Xschem configuration by default. For example, run
`xschem schem/tdc_stages.sch` from the repository root. Keep the repository in
place because the launchers link to it. On Windows, run these commands in WSL.

Interactive ngspice needs `xterm` inside the container; the Dockerfile installs
it with its fonts. If an older image opens Xschem but no simulation terminal,
rebuild with `docker build -t tdc-tools:local -f tools/Dockerfile .` and reopen
Xschem. In Xschem's **Simulation → Configure simulators and tools** dialog,
select **Ngspice** for an interactive window; **Ngspice batch** writes output
files instead.

Run ngspice from `build/sim` for relative includes. The startup file sets only
worker count. `.options klu` belongs inside a deck; the tested build showed no
useful endpoint speedup from KLU.

Tests use container Icarus. If switching from a host installation, clear its
incompatible compiled cache:

```sh
./tools/run make -C test clean
./tools/run make -C test MAPPED=yes clean
```

Cocotb timing surrogates are not foundry timing models: five sensitive cell types
use representative delays for protocol tests; other mapped cells use foundry
functional Verilog. SPICE uses actual PDK transistors. Neither test replaces
parasitic extraction, pad-path analysis or clock loading characterization.

## Generating the illustrated report

The host Python environment includes NumPy, Matplotlib, Pillow and markdown-it-py.
The root Makefile adds that environment to PATH and supplies PDK_ROOT. Use
`make report`, not the container wrapper, for report generation. Xschem and
ngspice still run inside the container.

Once current validation, STOP endpoint sweeps, host replay and placement evidence exist,
`make walkthrough` runs four small-bench SPICE simulations, loads the resulting
raw files in real Xschem windows under Xvfb, captures nine screenshots, and builds
the Markdown/HTML report and review ZIP. It requires no desktop session.
`make waveform-data` generates only those raw files; `make report` regenerates validation text, current plots, the self-contained HTML and review ZIP from saved evidence without rerunning hardware checks. `scripts/report.py` is the single report entry point. The report
checks its input assertions and fails if required evidence is missing.

The raw files and deck/raw hashes are in `build/walkthrough`. The generated
waveform-view `.sch` pages there contain graphs only; they are not replacement
circuit schematics. Current circuit sources remain in `schem/`. Presentation
data is copied to `reports/data`; figure classifications and image hashes are in
`reports/walkthrough/figures.json`. Obsolete bundles, banked screenshots and old replay outputs have been removed. `reports/data/architecture_baseline.json` retains the small comparison record. Active figures and captions describe the four-bit revision. [architecture_changes.md](architecture_changes.md) identifies the stages of development.

The shareable ZIP is a review bundle, not a standalone tool/PDK installation.
Extract it before viewing Markdown so relative image links resolve. The HTML
embeds all images and can be opened on its own; its links to supporting files
resolve within the repository or extracted bundle.

## Rebuilding the current evidence

```sh
make validate
make demo-sweep
make endpoint-sweep boundary-sweep replay
make layout-start
make test-placed
make walkthrough
```

The calibrated host conversion example is `python3 scripts/decode_raw.py 0x35 --medium-ps 2195`. Its coefficient is supplied externally; no serial calibration data is sent to the chip. The physical snapshot is one STOP endpoint with four coarse bits, not the former pair of eight-bit timestamps.

`make report` requires the saved layout/check results, PVT/endpoint/replay data and presentation raw files/screenshots. Run the sequence above to create them on a fresh checkout. Documentation/report code changes do not require rerunning RTL or layout when hardware sources and evidence are unchanged.

## Repository contents and generated outputs

`src/`, `schem/`, `test/`, `scripts/` and `tools/` contain the current implementation and its supported flow. `tools/setup.sh` plus `tools/run` replace the old template development container; the unsupported FPGA workflow has been removed. `scripts/spice_common.py` supplies shared ngspice helpers, and `scripts/report.py` is the report entry point.

`build/`, `src/runs/`, test simulator caches and generated local configurations are ignored build outputs. Keep `build/layout/latest` and its complete referenced run together: the state file references artifacts from earlier steps in that run. The current run and its three corner audits are retained; superseded runs, scratch simulations, bytecode caches and calibration/arithmetic experiments have been removed.

`synth/` contains current mapped views used by the transistor benches. `layout/tdc_vcd/` contains the active analog reservation. `reports/` contains the current review artifacts and a compact architecture-comparison baseline. Component counter/encoder RTL and their schematics remain because stage tests and report waveforms use them.
