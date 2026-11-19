# Testing the raw four-bit GF180 TDC

Run these commands from the repository root after `make setup`. The module is
`tt_um_daiyan_tdc`; the source list and testbench are already configured.

The [schematic and test file guide](../docs/schematic_checks.md) explains every
schematic/symbol and digital test file, including which benches assert results
and which only report measurements.

| Command | What runs | Evidence |
|---|---|---|
| `make unit` | Exhaustive original encoder inputs, 260 raw controller transactions, exhaustive raw decoder checks | `build/tests/*.log` |
| `make test` | Unit checks plus cocotb on RTL | `test/results_rtl.xml` |
| `make test-mapped` | Synthesis plus cocotb on mapped GF180 cells | `test/results_mapped.xml` |
| `make test-placed` | Copies the current placed netlist and runs cocotb | `test/results_placed.xml` |
| `make validate` | RTL/mapped tests, independent stage/DC SPICE, full-core reset OP, current demo schematic SPICE | Logs/data in `build/tests` and `build/sim` |

`make test-placed` needs `build/layout/latest/tt_um_daiyan_tdc.pnl.v` from a prior
`make layout-start`. A different checkpoint can be selected with
`make test-placed PLACED_NETLIST=path/to/netlist.v`. That is a placed functional
simulation, not an SDF-annotated or extracted timing test.

[test.py](test.py) checks external coarse-medium mode, internal-only Vernier
mode, single-byte readout, unused input pins, status outputs, mode changes, invalid inputs,
four-bit wrap rejection, held START, timeout, reset and disable behavior. [tb.v](tb.v) supplies the
interface and writes `test/tb.fst`, overwritten on the next run. Copy it first
if you want to preserve a particular run. It can be opened in an FST-capable
waveform viewer.

## What the digital models mean

[gf180_timing_models.v](gf180_timing_models.v) substitutes representative delays
for five timing-sensitive cell types. Other mapped cells use foundry functional
Verilog. [tdc_vcd_model.v](tdc_vcd_model.v) is an explicit behavioral surrogate
for the supply-controlled generator, driven by the bench's delay/enable
controls. Digital simulation does not solve the analog voltage on UA0.

These tests validate protocol and raw conversion. Voltage-dependent delay and
current are established separately by the transistor simulations:

```sh
make demo-sweep
make endpoint-sweep boundary-sweep
make replay
make walkthrough
```

`make replay` uses real sampled endpoint records with clock-aligned START and host-side calibration; it does not run RTL arithmetic or full-chip SPICE transients. See the
[illustrated report](../docs/simulation_walkthrough.md) and
[validation limits](../docs/validation.md) before quoting a result.

If switching between incompatible host/container Icarus installations, clear
its corresponding build cache with the container toolchain:

```sh
./tools/run make -C test clean
./tools/run make -C test MAPPED=yes clean
./tools/run make -C test GATES=yes clean
```

## Current interface expectations

START is driven before a reference rising edge; the sampled edge defines time zero. The output is one raw `CCCCMMMM` byte, or `0000FFFF` in internal fine mode. UI2–5 are ignored. C spans 1–15; capture at edge 16 is rejected. Tests cover the final valid coarse nibble, late/missing STOP, held START, extra edges, mode changes and prior-result preservation on errors.

The 260 controller cases cover every valid C/M field combination, invalid thermometer patterns and timeout/disable paths. `tb_encoders.v` exhausts all 65,536 medium patterns and checks the raw decoder alongside the component encoders. Cocotb then checks integrated protocol on RTL, mapped and placed implementations. These tests use functional/behavioral timing, not SDF.

`make replay` produces `build/characterization/raw_replay.json`: 120 host conversions from physical STOP samples. `make report` copies current data and regenerates figures/HTML/ZIP; it does not rerun tests. The preceding 680-case on-chip arithmetic replay is historical and excluded from the current test suite. See [architecture_changes.md](../docs/architecture_changes.md) for migration details.
