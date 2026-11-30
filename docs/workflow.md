# Authoritative design and simulation workflow

The external architecture and pinout are unchanged. `info.yaml` declares Analog, 1×2, one analog pin, 50 MHz, and `tt_um_daiyan_tdc`. Source lists are checked by `scripts/audit.py`. The custom-GDS submission workflow stays manual and requires actual top-level GDS/LEF; placement abstracts are not fabrication data.

## Repository map

```text
src/                       authoritative behavioral and structural Verilog
  project.v                top-level interface and synchronous START launch
  tdc_coarse_counter.v     four-bit falling-edge counter, asynchronous arm/reset
  tdc_controller.v         mode, settle/clear sequencing, timeout and statuses
  therm_encoder.v          shared 16-bit medium popcount / validity
  fine_encoder.v           shared nine-bit fine encoder / validity
  tdc_decode.v             medium encoder validity wrapper
  tdc_frontend.v           STOP launch, reference capture, coarse snapshot
  tdc_medium.v             two cells per tap, 16 captures
  tdc_vernier.v            nine slow/fast/comparator stages
  tdc_vcd.v                two VCTRL-powered cells + core-powered restorer
  counter.v                historical rising-edge teaching counter (not in core)
  tapeout_interface.v      interface-only custom-GDS packaging stub
  config.json, *.sdc       physical-flow settings and constraints
synth/                     checked generated electrical definitions
  *_syn.v                  complete mapped hierarchy (tt_um_daiyan_tdc_syn.v)
  *.spice                  one definition per authoritative module
  tdc_bundle.spice          complete project include closure (no PDK models)
  tdc_vcd_blackbox.v        generated placement interface, never electrical model
  manifest.json            source/PDK/artifact hashes, pin and node mappings
  legacy/                  previous standalone mapped views (reference only)
schem/testbenches/         generated authoritative Xschem simulation pages
schem/generated/           generated primitive symbols with explicit supplies
schem/*.sch, *.sym         original teaching/reference drawings and symbols
scripts/                   build, electrical checks, sweeps, plotting, layout audits
scripts/legacy helpers     retained old report scripts; see legacy.md
test/                     RTL, mapped-functional tests and converter regressions
tools/                    native/container launchers, setup and Python versions
layout/tdc_vcd/            uncompleted physical reservation
build/                    decks, logs, raw data, mapped JSON, test results
reports/current/          reproducible current figures and numerical data
reports/data, walkthrough historical snapshots; not new validation
docs/                     architecture, instructions, evidence and limitations
```

The original `src/counter.v` is retained for historical teaching examples. It is deliberately not the system counter; authoritative counter tests instantiate `tdc_coarse_counter`. No custom transistor circuit is currently necessary for the specified design. A custom *layout* of the existing three-cell voltage-supply island remains necessary.

## Synthesis and conversion

`make synth` reads the source list from `info.yaml`, the nominal GF180 Liberty, and actual PDK SPICE subcircuit headers. The Python converter builds black-box standard-cell interfaces from Liberty directions and SPICE supply pins; it does not synthesize foundry UDP functional models.

Yosys elaborates the design with `USE_POWER_PINS`, records the structural connectivity, then runs `synth -noabc -flatten`, `dfflibmap`, ABC and `clean`. `keep_hierarchy` protects the medium chain, capture front end, Vernier, VCTRL, counter and shared encoders. Each explicit timing cell has `keep`. ABC maps behavioral logic, while the timing cells remain opaque instances. Before export, the flow compares complete cell types and pin-to-net relationships in timing modules against their elaborated source, rather than relying on counts alone. It also checks all four fixed boundary buffers and the four-bit coarse fields.

The frontend has six capture cells plus a 48-cell medium child (54 total). The fine chain has 27 cells; VCTRL has three. Factoring the medium child changes hierarchy, not loading or connectivity. The shared counter and encoder modules are mapped once and reused in component/system circuits. The same generated module cannot be overwritten by a separate synthesis of a different component view.

The exporter uses PDK SPICE pin order: for example `dffq_1` is `D CLK Q VDD VNW VPW VSS`. It retains explicitly connected rails, including `VCTRL` on the two delay-cell VDD/VNW pins, and supplies ordinary mapped logic from the parent core rails. Every generated module ends with explicit `VPWR VGND` ports. VSS and VPW share ground; VDD and VNW share the cell's intended supply. Undefined bits, missing pins and sanitized instance-name collisions fail the build.

Zero-volt `Vwire_*` elements connect genuine aliases or constant wires. They are shorts, not ideal models of logic. No behavioral voltage source substitutes for synthesized gates. External stimulus and supply voltage sources are ideal, as explicitly stated in each testbench. Actual gates use the PDK's MOS subcircuits.

The aggregate mapped Verilog contains each implementation once. `manifest.json` describes every electrical port, source wire alias and instance pin. Debug wires such as `taps_0`, `slow_0`, `fast_0`, `coarse_0` and `demo_launch` are preserved where available. Consult `modules.<module>.nodes` if a source wire has aliases.

## Xschem

`make netlist` generates `schem/generated/*.sym` and `schem/testbenches/*.sch`, prepares model includes, runs Xschem headlessly, then compares the emitted instance arguments with the SPICE manifest. Symbols are `type=primitive`: Xschem does not descend into a separately maintained implementation schematic. Pin boxes are emitted in exact subcircuit order, including scalar bus bits in least-significant-first order and explicit supply pins.

Every bench includes `pdk_models.spice` once and `circuit_models.spice` once. These local files contain resolved paths for the current installation and are never committed. Each project subcircuit is included once. This prevents duplicate definitions when several generated symbols appear together. The PDK supplies its transistor models and standard-cell definitions. Do not separately include the legacy circuits.

```sh
make xschem BENCH=coarse_counter
make xschem BENCH=medium
make xschem BENCH=fine
make xschem BENCH=vcd
make xschem BENCH=demo
make xschem BENCH=encoders
make xschem BENCH=system
make xschem BENCH=system_fine
```

In Xschem, netlist and run using the configured ngspice simulator, then click **LOAD WAVES**. Each page contains saved graph groups for its stimuli, internal propagation, captures, code/status and relevant supply currents. The loader reads `build/sim/<bench>.raw`. Command-line verification stores a separate copy under `build/simulations/<bench>/`; use Waves → Load to open that raw file instead. All nine fine comparators are saved. Full-system internal paths use `xdut.xstop_endpoint.xmedium.taps_<n>` and `xdut.xdemo_vernier.{slow,fast}_<n>`.

Generated pages can be edited experimentally, but `make netlist` regenerates them. Make lasting testbench changes in `scripts/benches.py` and graph/symbol changes in `scripts/xschem_views.py`. Hand-drawn originals remain intact with reference-only labels; editing them never changes synthesis.

## Reproduction and evidence

```sh
make synth netlist
make test test-mapped
make sim-components
make sim-system
make sim-system-extended       # slower: repeats, timeout, boundary, mode changes
make sim-edge-cases           # asynchronous START and near-aperture STOP
make characterize-quick       # sampled transfer, PVT and voltage control
make characterize-nominal     # 25 ps fine / 0.5 ns medium TT-only dense grid
make characterize-ranges      # explicit SS saturation extension
make characterize-vctrl       # repeat just the Gear2 supply-current/delay sweeps
make characterize             # denser grids for tighter bin bounds / DNL / INL
make plots
make preview                  # optional real Xschem screenshots; Xvfb/Pillow
make validate                 # core regression and config audit, not signoff
```

Use `NETLISTS=prebuilt` on any synthesis-dependent target to verify and reuse generated circuits without Yosys. Missing or stale sources/artifacts fail with instructions to regenerate. Use `JOBS=1` on a smaller VM. `make clean` removes only named reproducible simulation/test directories; it preserves source, generated delivery circuits, layout work and reports.

Each simulation retains the exact deck, ngspice log, binary raw file, text numerical table and `result.json`. Scripts check exit status, fatal/model/vector/measurement errors, missing measurements, logic voltage margins and expected behavior. A return code of zero alone is not a pass. `make plots` reads actual tables and measurements, checks circuit hashes and excludes stale records; it does not rerun hardware tests. Its PNG/SVG figures have numerical JSON/CSV data and waveform NPZ arrays in `reports/current/data/`.

The initial quick run used 0–2.4 ns fine and 0–65 ns medium ranges. Slow-corner saturation required extending those ranges to 4 ns and 90 ns. Current `characterize-quick` includes the extension; `characterize-ranges` reproduces just those additional 26 points. Dense nominal characterization uses 178 points and stops each transient after the final capture has settled; propagation/fall measurements remain in the separate component and PVT tests. Full dense three-corner characterization is available but is not implied by running the nominal target.

Quick transfer grids give **bracketed** transition locations, not exact bin boundaries. Bin-width error bars represent those brackets. DNL/INL is generated only when all required interior transitions exist and interval sampling is sufficiently fine; clipped end bins are excluded and the interior mean defines the reference LSB. Process mismatch/Monte Carlo and extracted parasitics remain separate work. Host reconstruction figures are labeled HOST REPLAY and exclude endpoint offsets unless measured separately.
