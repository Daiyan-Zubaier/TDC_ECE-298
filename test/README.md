# Verification layers

Run from the repository root. `make test` requires Icarus, cocotb and Python; no PDK is needed for RTL protocol tests. `make test-mapped` also uses the foundry functional cell library. Both use deliberately identified timing surrogates and a controllable VCTRL delay model. **Neither is transistor-level timing evidence.**

```sh
make unit
make test
make test-mapped NETLISTS=prebuilt
make sim-components NETLISTS=prebuilt
make sim-system NETLISTS=prebuilt
make sim-system-extended NETLISTS=prebuilt
make characterize-quick NETLISTS=prebuilt
make plots
```

`tb_encoders.v` exhaustively checks all 65,536 medium patterns, the shared system validity wrapper, and all 512 fine patterns. `tb_controller.v` checks 260 raw transactions, all valid coarse/medium field values, bubbles, saturation, counter-wrap/late capture, timeout and disable. `test_export.py` checks electrical port ordering, capture D/CLK interchange detection, net-ID-independent preservation, VCTRL rail separation, undefined-net rejection and host-calibration arithmetic.

Cocotb `test.py` runs the complete interface with clock-aligned START, asynchronous STOP, 30 nominal interval/phase points, upper range/timeout boundaries, extra edges, held START, previous-result retention, reset/disable, both modes, changing MODE/STOP during a fine shot, saturated and missing fine events, and subsequent external measurements. Its START-sampling test shows that a pulse between rising edges is missed and that requests arriving at different phases have the sampled reference edge as their origin. This is functional sampling evidence, not a metastability/aperture simulation.

`test/tdc_vcd_model.v` is an explicit **protocol-only** surrogate. The RTL source list substitutes it for structural `tdc_vcd.v`. For mapped tests, `scripts/mapped_protocol.py` removes only that module body from the generated gate hierarchy and places the result in `build/tests/mapped_protocol.v`; the same surrogate is then compiled. SPICE never includes either functional view. `gf180_timing_models.v` supplies representative delays for five timing cell types; other mapped cells use foundry functional Verilog.

Actual electrical tests live in `scripts/benches.py` and generated `schem/testbenches/`. `scripts/simulate.py` runs ngspice on the real PDK transistor hierarchy, checks result voltages/flags and writes exact decks, logs, raw files, numerical tables and provenance. Component encoder invalid patterns are electrical stimuli, not behavioral substitutes for the encoder. Full-core modes run through actual synthesized control/counter/encoder logic and the three-cell VCTRL implementation.

Extended full-core decks cover repeated measurements, missing STOP, late STOP, a near-limit STOP, and a six-shot mode-switching sequence including VCTRL saturation/error retention and recovery. Near-edge tests characterize the observed circuit; ideal behavioral edge timing is not an analog acceptance guarantee. `docs/validation.md` records which extended cases actually ran and their results.

Use `make test-placed PLACED_NETLIST=<current powered netlist>` for a functional check of a placement checkpoint. This still uses timing surrogates and does not establish extracted delay. Rebuild/test a checkpoint after any netlist/hierarchy changes. Per-run XML files are separate for RTL, mapped and placed views. The GitHub test job uses the same `TDC_BACKEND=native make test` entry point; it runs functional tests only and does not certify electrical accuracy.

Tool configuration and school-VM setup are in [environment.md](../docs/environment.md). Circuit behavior, signal naming and Xschem usage are in [components.md](../docs/components.md) and [workflow.md](../docs/workflow.md).
