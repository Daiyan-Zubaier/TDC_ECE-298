# Reproducible environment

Run `make doctor` to report the selected executables, Python packages and GF180MCU D PDK location. The tested container provides Yosys 0.33, ngspice 42, Xschem 3.4.4, Icarus 12.0, cocotb 2.1.0, NumPy 1.26.4 and Matplotlib 3.6.3. `synth/manifest.json` records exact synthesis/PDK hashes; each electrical result records simulator information. The Docker image uses Ubuntu packages, so rebuilding the image later is not guaranteed bit-identical; the artifact hashes expose differences.

## Existing Docker workflow

```sh
make setup
make doctor
make validate
```

`tools/setup.sh` retains the pinned open_pdks revision `54435919abffb937387ec956209f9cf5fd2dfbee`, Tiny Tapeout support revision `9d13ff3e3e6202090740110438c6a10c1d62ca0f`, and LibreLane 3.0.14. Docker must already be usable by the account. Setup does not run sudo on the host. It builds `tdc-tools:local`, installs Python into a user venv, and obtains the PDK through Ciel. The layout flow remains separately available with `make layout-start` after the supply island is understood.

`TDC_BACKEND=auto` uses the existing project Docker image when accessible, otherwise native tools. `TDC_BACKEND=docker` and `TDC_BACKEND=native` explicitly select a backend. The container uses internal `/work` and `/pdk` mounts; these are launcher mappings, not hardcoded host installation paths.

## Linux school VM without sudo or Docker

```sh
export TDC_BACKEND=native
export TDC_TOOLS_HOME="$HOME/.local/share/tdc-tools"
export PDK_ROOT="$HOME/pdks"             # contains gf180mcuD/
make setup                              # user venv and Python packages only
export PATH="$HOME/.local/bin:$PATH"
make doctor
make test
make sim-components NETLISTS=prebuilt
```

Use already installed lab EDA tools when available. Explicit overrides are `YOSYS=/path/to/yosys`, `NGSPICE=/path/to/ngspice`, `XSCHEM=/path/to/xschem`, and `IVERILOG=/path/to/iverilog`; Icarus and vvp should share their installation bin directory for cocotb (`ICARUS_BIN_DIR`). The unit runner also accepts `VVP`. Python can be selected with `PYTHON`. `PDK_ROOT` is detected from the environment, the user tool-data directory, `/usr/share/pdk`, or `/opt/pdk`; it must contain the D variant and matching transistor/standard-cell libraries.

[YosysHQ OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build) provides user-extractable Linux builds including Yosys and Icarus. Extract a selected release under your home directory and source its environment file; record the release used. Install ngspice/Xschem in a user prefix if the VM lacks them: their normal source configure flows accept `--prefix="$HOME/.local"`. Building requires existing compiler and development headers; if those are unavailable, use lab modules or administrator-provided binaries rather than attempting privileged installation. The [ngspice Linux instructions](https://ngspice.sourceforge.io/ngspice-tutorial.html) describe source installation. For Xschem, consult its bundled INSTALL documentation for the selected release and Tcl/Tk/X11 requirements.

The PDK is not bundled with the repository. A school-provided `gf180mcuD` installation is sufficient. To install locally, install the pinned `ciel==2.6.1` in a user venv and use the `ciel enable --pdk gf180mcu --pdk-root "$PDK_ROOT" <revision>` command shown in `tools/setup.sh`. This requires disk space and network access, but not sudo.

`NETLISTS=prebuilt` checks source and generated-file hashes before skipping Yosys. Simulation additionally checks the installed standard-cell Liberty, SPICE and Verilog against the manifest; a different PDK requires resynthesis. It still needs the real PDK and ngspice for transistor simulation, and Xschem for `make netlist`/GUI validation. No inaccurate model is silently substituted. To run electrical sweeps without Xschem, `make characterize-quick NETLISTS=prebuilt` directly builds equivalent decks from `scripts/benches.py`; Python plotting needs no EDA tools after data exist.

## Python and GUI

`tools/requirements.txt` pins the native Python dependencies (Matplotlib 3.9.4 has Python 3.12 wheels; the container uses its distribution Matplotlib 3.6.3). Use Python 3.10–3.12 for those pins; Python 3.12 was used in the container. A separate native Python 3.12 venv was installed and tested with these pins; native Icarus protocol tests also passed. Native Yosys/ngspice/Xschem were unavailable on the development host, so the complete electrical flow was tested in Docker. The project does not install into system Python. Tcl/Tk and X11 are required for the GUI; headless netlisting uses `xschem -n -q -x` and does not require a display. GUI commands forward an existing DISPLAY/X11 socket in container mode.

Use `make xschem BENCH=fine` from this checkout, especially when working in a Git worktree. Old global symlinks to `tools/desktop` in another checkout can launch the wrong branch. `tools/run` derives its project root from its own location. Avoid concurrent synthesis or netlisting writers in one checkout; independent simulations use distinct per-case output directories.

`make clean` deliberately keeps all physical/layout runs and historical evidence. Missing executables/models produce errors with the relevant configuration variable; no automatic package installs occur during testing.
