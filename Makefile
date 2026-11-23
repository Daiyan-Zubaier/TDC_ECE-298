SHELL := /bin/bash
.DEFAULT_GOAL := help
TDC_TOOLS_HOME ?= $(HOME)/.local/share/tdc-tools
export TDC_TOOLS_HOME
export PATH := $(TDC_TOOLS_HOME)/venv/bin:$(PATH)
PYTHON ?= python3
export PYTHON
XSCHEM ?= xschem
RUN := ./tools/run
# prebuilt verifies source/artifact hashes and skips Yosys. Never a model fallback.
NETLISTS ?= rebuild
JOBS ?= 3
.PHONY: help setup doctor synth views netlist unit test test-mapped test-placed sim-components sim-system sim-system-extended characterize characterize-quick characterize-nominal characterize-ranges characterize-vctrl characterize-numerics sim-edge-cases preview plots validate clean xschem physical-check layout-start
help:
	@echo 'setup / doctor       Install user environment or report detected tools'
	@echo 'synth / netlist       Map Verilog, check preservation, generate SPICE/symbols/benches'
	@echo 'test / test-mapped    Exhaustive unit and functional protocol regressions'
	@echo 'sim-components       Counter, medium, fine, VCTRL, demo, encoders: transistor tests'
	@echo 'sim-system           Complete transistor transactions in BOTH modes'
	@echo 'sim-system-extended  Repeated shots, timeout and late/near-edge STOP (slow)'
	@echo 'sim-edge-cases       START across its sampling edge; STOP near rejection aperture'
	@echo 'characterize-nominal TT fine/medium dense grids for bracketed DNL/INL'
	@echo 'characterize-ranges  Slow-corner saturation range extension'
	@echo 'preview              Capture real Xschem graphs (optional Xvfb/Pillow)'
	@echo 'characterize[-quick] Measured transfer, PVT and VCTRL sweeps (slow)'
	@echo 'plots / report       Rebuild figures and evidence index from actual saved data'
	@echo 'validate             Synthesis, Xschem, RTL/mapped, component and system tests'
	@echo 'xschem               Open generated system bench; BENCH=fine, medium, demo, ...'
	@echo 'clean                Remove only reproducible workflow outputs; retain layout/history'
	@echo 'TDC_BACKEND=native|docker|auto; PDK_ROOT; YOSYS; NGSPICE; XSCHEM; JOBS=3'
	@echo 'NETLISTS=prebuilt uses checked generated circuits without Yosys.'
setup:
	./tools/setup.sh
doctor:
	$(RUN) $(PYTHON) scripts/doctor.py
synth:
ifeq ($(NETLISTS),prebuilt)
	$(RUN) $(PYTHON) -c 'import sys; sys.path.insert(0,"scripts"); from project import manifest; manifest(); print("PASS: prebuilt source/artifact hashes")'
else
	$(RUN) $(PYTHON) scripts/synthesize.py
endif
views: synth
	$(RUN) $(PYTHON) scripts/xschem_views.py
netlist: synth
	$(RUN) $(PYTHON) scripts/netlist.py
unit:
	$(RUN) bash scripts/test_units.sh
test: unit
	$(RUN) make -C test COCOTB_RESULTS_FILE=results_rtl.xml
test-mapped: synth
	$(RUN) $(PYTHON) scripts/mapped_protocol.py
	$(RUN) make -C test MAPPED=yes COCOTB_RESULTS_FILE=results_mapped.xml
PLACED_NETLIST ?= build/layout/latest/tt_um_daiyan_tdc.pnl.v
test-placed:
	@test -f '$(PLACED_NETLIST)' || { echo 'Missing placed netlist. Complete layout-start first.'; exit 1; }
	cp '$(PLACED_NETLIST)' test/gate_level_netlist.v
	$(RUN) make -C test GATES=yes COCOTB_RESULTS_FILE=results_placed.xml
sim-components: netlist
	$(RUN) $(PYTHON) scripts/simulate.py components --jobs $(JOBS)
sim-system: netlist
	$(RUN) $(PYTHON) scripts/simulate.py system --jobs $(JOBS)
sim-system-extended: synth
	$(RUN) $(PYTHON) scripts/simulate.py extended-system --jobs $(JOBS)
sim-edge-cases: synth
	$(RUN) $(PYTHON) scripts/simulate.py edge-cases --jobs $(JOBS)
characterize: synth
	$(RUN) $(PYTHON) scripts/characterize.py --jobs $(JOBS)
characterize-quick: synth
	$(RUN) $(PYTHON) scripts/characterize.py --quick --jobs $(JOBS)
characterize-numerics: synth
	$(RUN) $(PYTHON) scripts/characterize.py --numerics --jobs $(JOBS)
characterize-vctrl: synth
	$(RUN) $(PYTHON) scripts/characterize.py --vctrl-only --jobs $(JOBS)
characterize-ranges: synth
	$(RUN) $(PYTHON) scripts/characterize.py --range-check --jobs $(JOBS)
characterize-nominal: synth
	$(RUN) $(PYTHON) scripts/characterize.py --nominal-dense --jobs $(JOBS)
preview: views
	$(RUN) bash scripts/preview_xschem.sh
plots report:
	$(RUN) $(PYTHON) scripts/plots.py
validate: test test-mapped netlist
	$(RUN) $(PYTHON) scripts/simulate.py all --jobs $(JOBS)
	$(RUN) $(PYTHON) scripts/audit.py
	@echo 'PASS: checks listed above. This is prelayout evidence; see docs/validation.md.'
BENCH ?= system
xschem: netlist
	$(RUN) $(XSCHEM) --rcfile schem/xschemrc schem/testbenches/$(BENCH).sch
layout-start: synth
	./tools/layout-start
physical-check: synth
	$(RUN) $(PYTHON) scripts/check_physical.py '$(PLACED_NETLIST)'
clean:
	$(PYTHON) scripts/clean.py
# Compatibility names now use the shared authoritative circuits.
.PHONY: sim-stages sim-demo sim-op demo-sweep endpoint-sweep boundary-sweep replay waveform-data walkthrough legacy-report
sim-stages sim-demo: sim-components
sim-op: sim-system
demo-sweep: characterize-quick
endpoint-sweep boundary-sweep: characterize-quick
replay: plots
waveform-data walkthrough: sim-components plots
legacy-report:
	@echo 'Historical report retained in reports/walkthrough. See docs/legacy.md; use make plots for current evidence.'
