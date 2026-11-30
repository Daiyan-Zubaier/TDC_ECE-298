# What each schematic and test file checks

> Historical/reference document retained from the inspected revision. Use [workflow.md](workflow.md), [components.md](components.md) and [validation.md](validation.md) for the current shared-circuit workflow and evidence. See [legacy.md](legacy.md) for reproduction of these older figures.

The current chip produces a raw `CCCCMMMM` byte: a four-bit interval count and one STOP medium code. Internal fine-demo mode produces `0000FFFF`. Calibration and time conversion belong to the external computer. The component exercises below help inspect individual circuits; the integrated protocol tests check this current interface.

## Why the VCD bench reported open and undriven nets

In `tdc_vcd_test.sch`, the four sources and output capacitor were originally SPICE statements inside a `code_shown` block. ngspice included them in the circuit, but Xschem's schematic electrical checker could not see their connections. It therefore reported `I` as undriven and `VPWR`, `VGND`, `VCTRL` and `Z` as open. The saved symbol pin positions and attached labels were aligned; those messages did not establish that moving the graphics broke a wire.

The bench now uses visible voltage-source and capacitor symbols with the same connections and values. The code block contains only the model include and analysis commands. Xschem netlists it without the reported messages. Before/after transient checks compare the first rising-edge delay and the output voltage before, during and after the pulse.

Changing a label's text orientation does not change its net name. Moving an actual symbol pin or moving a symbol away from its attached wire can change connectivity, so inspect the pin attachment and generated netlist after such edits. A source written only in SPICE text is a separate case: its connection exists in the simulator but is invisible to schematic electrical checking. Some other benches still use text-defined devices or loads; inspect their generated circuit before interpreting a warning as a missing electrical connection.

## Simulation benches in `schem/`

“Automatic” means a script asserts an expected result and fails on a mismatch. A `.meas` statement by itself only reports a number; it does not decide whether the circuit passed.

| File | Stimulus and purpose | What is actually checked |
|---|---|---|
| [tdc_vcd_test.sch](../schem/tdc_vcd_test.sch) | Isolates the supply-controlled delay generator. VPWR=3.3 V, VCTRL=2.8 V, input rises at 5 ns, 5 fF output load, 45 ns transient. | Standalone waveform inspection of delayed, restored output `Z`. The normal suite netlists it and extracts its generator hierarchy; there is no persistent delay assertion for this standalone bench. The visible-source repair was separately checked against the previous transient. |
| [tdc_vcd.sch](../schem/tdc_vcd.sch) | **Circuit block**, not a testbench: two `dlya_1` cells powered by VCTRL followed by a `buf_4` powered by VPWR. | No stimulus or assertions of its own. It is exercised by the standalone bench and loaded demo below. |
| [tdc_demo.sch](../schem/tdc_demo.sch) | Drives the generator and nine-stage Vernier together, including a launch buffer and a representative status load. TT, 3.3 V, 25 °C, VCTRL=2.8 V. | **Automatic, `make sim-demo`:** first-edge delay between 930 and 960 ps; settled physical comparator order `000000111`, giving fine bin 6. This is the loaded internal demo, not an external fine STOP measurement. |
| [tdc_stages.sch](../schem/tdc_stages.sch) | Independent four-bit counter, medium chain/encoder and fine chain/encoder. Medium stimulus separation is 7 ns; fine separation is 0.4 ns. | **Automatic, `make sim-stages`:** medium=6, fine=2, bubble/overflow flags clear, counter reset=0 and later count=1. The three exercises are independent; they do not perform a whole-chip transaction. |
| [tdc.sch](../schem/tdc.sch) | Complete mapped chip hierarchy. Includes a 50 MHz clock, clock-aligned accepted START and asynchronous STOP, plus an optional 4.5 µs transient. | **Automatic, `make sim-op`:** reset operating point has data/status low and output-enable mask `0x07`. The full transient is an optional experiment, not an asserted whole-chip transistor transaction. RTL/mapped/placed cocotb provides transaction checks. |
| [medium_delay_line_test.sch](../schem/medium_delay_line_test.sch) | Standalone teaching medium line; START at 5 ns, STOP at 12 ns, 5 fF loads on the 16 outputs. | Measures all 16 output voltages at 39 ns. It does not automatically assert a code. The stage bench checks an encoded example separately. Its cell count/loading differs from the actual STOP endpoint. |
| [fine_delay_line_test.sch](../schem/fine_delay_line_test.sch) | Standalone Vernier line; START at 5 ns, STOP at 5.4 ns, 5 fF loads on the nine outputs. | Measures all nine output voltages at 39 ns. It does not automatically assert a code. The stage bench checks an encoded example separately. |
| [pdk_delay_cell_test.sch](../schem/pdk_delay_cell_test.sch) | Compares the `dlya`, `dlyb`, `dlyc` and `dlyd` families at drive strengths 1, 2 and 4, using the same input pulse and 1 fF load at 3.3 V/25 °C. | Reports rising/falling propagation delays at half-supply for 12 cells. This is a component characterization exercise, with no automatic delay bounds or full PVT sweep. |
| [inv_test.sch](../schem/inv_test.sch) | Transistor inverter DC transfer sweep and an optional transient. | **Automatic, `make sim-stages`:** output reaches both rails, falls monotonically with input, and crosses half-supply within the expected voltage interval. The scripted sweep uses 10 mV steps. This is a DC check, not a propagation-delay assertion. |
| [dc_sweep.sch](../schem/dc_sweep.sch) | NFET drain-current versus gate/drain-voltage exercise. The schematic offers a nested VGS/VDS sweep. | **Automatic, `make sim-stages`:** fixes VDS=3.3 V, sweeps VGS in 10 mV steps, and asserts small off current, nonzero on current and monotonic current. This is not a TDC power or pad-current measurement. |

The independent counter in `tdc_stages.sch` has synchronous reset and counts rising edges. The chip's interval counter uses falling edges and the controller's arm/reset signal. Also, the isolated VCD bench has a 5 fF load and uses ngspice's default 27 °C; do not expect its delay to equal the approximately 943 ps loaded demo result at 25 °C.

## Remaining circuit definitions and symbol files

These files define circuits or their interfaces; opening one does not run a test. `.sym` files specify graphics, pins and netlisting rules. A primitive symbol refers to an included model; a hierarchical symbol opens a corresponding `.sch` circuit.

| File | Role |
|---|---|
| [medium_delay_line.sch](../schem/medium_delay_line.sch) | Sixteen-tap teaching medium chain with sampled outputs. The actual chip STOP endpoint is implemented in [tdc_frontend.v](../src/tdc_frontend.v), with two delay cells per sampled region. |
| [fine_delay_line.sch](../schem/fine_delay_line.sch) | Nine slow/fast Vernier stages and their flip-flops. The first physical comparator is named `D8`; demo labeling maps it to `q[0]`. |
| [inv_vtc.sch](../schem/inv_vtc.sch) | Transistor inverter used by `inv_test.sch`. |
| [tdc_core.sym](../schem/tdc_core.sym) | Interface to the synthesized `tt_um_daiyan_tdc` SPICE hierarchy, including UI, UO, UIO and UA buses. |
| [tdc_vcd.sym](../schem/tdc_vcd.sym) | Hierarchical interface for `tdc_vcd.sch`: input `I`, control supply `VCTRL`, output `Z`, core supply `VPWR` and ground `VGND`. |
| [medium_delay_line.sym](../schem/medium_delay_line.sym) | Hierarchical interface for the teaching medium chain. |
| [fine_delay_line.sym](../schem/fine_delay_line.sym) | Hierarchical interface for the Vernier chain. |
| [inv_vtc.sym](../schem/inv_vtc.sym) | Hierarchical interface for the transistor inverter. |
| [counter.sym](../schem/counter.sym) | Interface to the mapped standalone four-bit counter used in the stage exercise. |
| [medium_encoder.sym](../schem/medium_encoder.sym) | Interface to the mapped teaching thermometer encoder, including overflow/bubble outputs. |
| [fine_encoder.sym](../schem/fine_encoder.sym) | Interface to the mapped teaching fine encoder, including overflow/bubble outputs. |
| [pdk_delay_cell.sym](../schem/pdk_delay_cell.sym) | Primitive GF180 `dlyc_1` delay cell with implicit supply connections. |
| [slow_delay_cell.sym](../schem/slow_delay_cell.sym) | Primitive GF180 `dlya_4` cell for the slow Vernier path. |
| [fast_delay_cell.sym](../schem/fast_delay_cell.sym) | Primitive GF180 `dlya_1` cell for the fast Vernier path. |
| [pdk_dff.sym](../schem/pdk_dff.sym) | Primitive GF180 sampling flip-flop. |
| [pdk_supply_cell.sym](../schem/pdk_supply_cell.sym) | Generic primitive cell wrapper with explicit VDD/VSS pins; used for the adjustable supply and restoring buffer in `tdc_vcd.sch`. Its `model` attribute selects the cell. |
| [xschemrc](../schem/xschemrc) | Configures symbol/model paths and the output directory, and writes PDK/digital/system include files under `build/sim`. No circuit assertions. |

## Digital tests and models in `test/`

| File | What it checks or supplies |
|---|---|
| [test.py](../test/test.py) | Cocotb assertions for `CCCCMMMM`/`0000FFFF`, status/enable pins, ignored inputs, mode changes, invalid patterns, final valid coarse count, rollover rejection, held START, missing STOP, reset, disable and retention of the previous result on error. Runs against RTL, mapped or placed netlists. |
| [tb.v](../test/tb.v) | Simulation wrapper, chip I/O and internal-demo delay/enable controls; records the FST waveform. The assertions are in `test.py`. |
| [tb_controller.v](../test/tb_controller.v) | Direct controller checks: 260 supplied endpoint transactions covering all valid coarse/medium combinations, invalid patterns and out-of-range captures, plus timeout/disable behavior. Does not simulate physical delay cells. |
| [tb_encoders.v](../test/tb_encoders.v) | Exhausts all 65,536 medium patterns and all 512 fine patterns, checking encoder codes/flags and the current raw decoder. |
| [gf180_timing_models.v](../test/gf180_timing_models.v) | Representative behavioral timing for timing-sensitive GF180 cells. Supports protocol simulation; it is not extracted timing or transistor simulation. |
| [tdc_vcd_model.v](../test/tdc_vcd_model.v) | Behavioral delay-generator surrogate controlled by the bench. It does not solve UA0's analog voltage. |
| [Makefile](../test/Makefile) | Selects the RTL/mapped/placed source lists and invokes Icarus/cocotb. |
| [requirements.txt](../test/requirements.txt) | Python test dependency specification. |
| [README.md](../test/README.md) | Test commands, coverage and model limitations. |
| `results_rtl.xml`, `results_mapped.xml`, `results_placed.xml` | Generated pass/fail records from the corresponding cocotb run; these are results, not test definitions. |

## Which commands verify which layer

| Command / script | Scope |
|---|---|
| `make netlist` / [netlist.py](../scripts/netlist.py) | Synthesizes dependencies and netlists all nine top-level schematic benches. Checks generated deck structure and missing pin placeholders. Xschem can return success even when it emits electrical-check messages; inspect `build/sim/*_netlist.log` too. Netlisting alone is not a functional simulation. |
| `make unit` / [test_units.sh](../scripts/test_units.sh) | Runs the controller and encoder/raw-decoder unit assertions. |
| `make test`, `make test-mapped`, `make test-placed` | Runs integrated digital protocol assertions. The placed test is functional, without SDF or extracted parasitics. |
| `make sim-stages`, `make sim-op` / [validate_spice.py](../scripts/validate_spice.py) | Asserts stage/DC results or the complete mapped-core reset operating point, respectively. |
| `make sim-demo` / [validate_demo_schematic.py](../scripts/validate_demo_schematic.py) | Asserts the loaded generator/Vernier example described above. |
| `make demo-sweep` / [characterize_two_mode.py](../scripts/characterize_two_mode.py) | Characterizes the loaded medium scale and internal generator/Vernier over selected process, voltage and temperature points. Checks supply-dependent delay behavior and valid fine-code coverage. |
| `make endpoint-sweep boundary-sweep` / [frontend_characterize.py](../scripts/frontend_characterize.py) | Simulates the actual exported STOP endpoint with its four coarse and 16 medium bits, including capture-boundary samples. This is the relevant physical endpoint evidence for the current chip. |
| `make replay` / [replay_endpoints.py](../scripts/replay_endpoints.py) | Combines sampled endpoint records with constructed whole periods and applies host-side calibration. Checks the 120 resulting host conversions and range rejection; it does not run on-chip arithmetic. |
| [check_physical.py](../scripts/check_physical.py), [layout_audit.py](../scripts/layout_audit.py) | Audit preserved cell types/connections, the UA0 supply-island boundary and placement-estimated timing. They do not establish routed DRC/LVS or extracted timing closure. |
| `make waveform-data` / [presentation_data.py](../scripts/presentation_data.py) | Runs small schematic simulations and records waveforms/data hashes for the illustrated guide. |
| `make walkthrough` | Refreshes small-bench waveforms, Xschem screenshots and the report. This is not a replacement for `make validate`. |
| `make report` / [report.py](../scripts/report.py), [documentation.py](../scripts/documentation.py) | Summarizes saved results and regenerates figures, HTML and the review ZIP. It does not rerun verification. |

`make validate` includes RTL and mapped digital tests, stage/DC assertions, core reset OP and the loaded demo assertion. Placed simulation and characterization sweeps are separate commands. See [validation.md](validation.md) for current results and physical limits, and [simulation_walkthrough.md](simulation_walkthrough.md) for the illustrated circuit explanations.
