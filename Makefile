SHELL := /bin/bash
TDC_TOOLS_HOME ?= $(HOME)/.local/share/tdc-tools
export PDK_ROOT ?= $(TDC_TOOLS_HOME)/pdk
export PATH := $(TDC_TOOLS_HOME)/venv/bin:$(PATH)

.PHONY: setup synth netlist test test-mapped test-placed unit sim-stages sim-op characterize endpoint-sweep boundary-sweep replay validate xschem layout-start
setup:
	./tools/setup.sh
synth:
	./tools/run python3 scripts/synthesize.py
netlist: synth
	./tools/run python3 scripts/netlist.py
unit:
	./tools/run bash scripts/test_units.sh
test: unit
	./tools/run make -C test COCOTB_RESULTS_FILE=results_rtl.xml
test-mapped: synth
	./tools/run make -C test MAPPED=yes COCOTB_RESULTS_FILE=results_mapped.xml
PLACED_NETLIST ?= build/layout/latest/tt_um_daiyan_tdc.pnl.v
test-placed:
	cp "$(PLACED_NETLIST)" test/gate_level_netlist.v
	./tools/run make -C test GATES=yes COCOTB_RESULTS_FILE=results_placed.xml
sim-stages: netlist
	./tools/run python3 scripts/validate_spice.py
sim-op: netlist
	./tools/run python3 scripts/validate_spice.py --op
characterize: demo-sweep
endpoint-sweep: synth
	./tools/run python3 scripts/frontend_characterize.py
boundary-sweep: synth
	./tools/run python3 scripts/frontend_characterize.py --boundaries
replay:
	./tools/run python3 scripts/replay_endpoints.py
validate: test test-mapped sim-stages sim-op sim-demo
	@echo 'PASS: two-mode digital protocol, mapped cells, stage/demo SPICE and top reset OP. See docs/validation.md for physical limits.'
xschem:
	./tools/run xschem --rcfile /work/schem/xschemrc /work/schem/tdc.sch
layout-start:
	./tools/layout-start
.PHONY: report
report:
	python3 scripts/report.py

.PHONY: demo-sweep waveform-data walkthrough
# Current architecture PVT sweep; original stage sweeps remain useful cell exercises.
demo-sweep: netlist
	./tools/run python3 scripts/characterize_two_mode.py
waveform-data: netlist
	./tools/run python3 scripts/presentation_data.py
walkthrough: waveform-data
	env -u DISPLAY ./tools/run bash scripts/capture_schematics.sh
	python3 scripts/report.py

.PHONY: sim-demo
sim-demo: netlist
	./tools/run python3 scripts/validate_demo_schematic.py
