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
.PHONY: help setup doctor synth views netlist unit test test-mapped test-placed \
	sim-components sim-system sim-system-extended sim-fine-sweep sim-edge-cases \
	characterize characterize-quick characterize-nominal characterize-ranges \
	characterize-vctrl characterize-numerics preview plots report evidence validate \
	xschem clean layout-start layout-route layout-final-open vctrl-macro vctrl-open \
	physical-check layout-audit power-check layout-tools layout-doctor layout-smoke \
	layout-magic layout-klayout layout-openroad
help:
	@echo 'Setup'
	@echo '  setup / doctor        Install the user environment or report detected tools'
	@echo '  layout-tools          Install the GF180 layout launchers; layout-doctor / layout-smoke check them'
	@echo 'Circuits'
	@echo '  synth                 Map Verilog and check preservation (NETLISTS=prebuilt checks saved hashes only)'
	@echo '  views / netlist       Generate Xschem symbols/benches; netlist also checks SPICE pin order'
	@echo '  xschem                Open a generated bench: BENCH=system, fine, medium, demo, ...'
	@echo 'Digital tests'
	@echo '  unit                  Encoder/controller testbenches and Python export tests'
	@echo '  test / test-mapped    RTL / mapped-netlist cocotb protocol tests (timing surrogates)'
	@echo '  test-placed           Protocol test of PLACED_NETLIST with timing surrogates'
	@echo 'Transistor simulations'
	@echo '  sim-components        Counter, medium, fine, VCTRL, demo and encoder benches'
	@echo '  sim-system            Complete transactions in both modes'
	@echo '  sim-system-extended   Repeated shots, timeout and late/near-edge STOP (slow)'
	@echo '  sim-fine-sweep        Full MODE 1 at five additional VCTRL values'
	@echo '  sim-edge-cases        START across its sampling edge; STOP near the rejection aperture'
	@echo '  characterize[-quick]  Transfer, PVT and VCTRL sweeps (slow)'
	@echo '  characterize-nominal  Dense TT fine/medium grids for bracketed DNL/INL'
	@echo '  characterize-ranges   Slow-corner saturation range extension'
	@echo '  characterize-vctrl    VCTRL delay/current sweeps; characterize-numerics halves the step'
	@echo 'Reports'
	@echo '  plots / report        Rebuild reports/current figures from saved simulation data'
	@echo '  preview               Capture Xschem waveform screenshots (needs Xvfb and Pillow)'
	@echo '  evidence              Write a checked prelayout snapshot; fails if any listed check is missing'
	@echo '  validate              Unit, RTL, mapped, netlist, transistor and audit checks'
	@echo 'Layout'
	@echo '  layout-start          Preliminary placement/CTS with the selected VCTRL macro'
	@echo '  layout-route          Fixed measurement placement, CTS and full route (ROUTE_TAG=name)'
	@echo '  layout-final-open     Open gds/tt_um_tdc.gds in KLayout'
	@echo '  vctrl-macro / vctrl-open   Rebuild/check the VCTRL macro in VCTRL_OUT / open it in Magic'
	@echo '  layout-audit          Three-corner STA and every capture-to-result timing path'
	@echo '  physical-check        Protected cell types, connectivity and boundary buffers'
	@echo '  power-check           ODB supply-pin connections; not routing/LVS signoff'
	@echo '  layout-magic / layout-klayout / layout-openroad   Open the GF180 editors or the layout-start checkpoint'
	@echo 'Other'
	@echo '  clean                 Remove reproducible simulation/synthesis scratch; keeps synth/, reports/ and layout runs'
	@echo 'Variables: TDC_BACKEND=native|docker|auto, PDK_ROOT, YOSYS, NGSPICE, XSCHEM, JOBS=$(JOBS), NETLISTS=rebuild|prebuilt'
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
RTL_RESULTS ?= results_rtl.xml
test: unit
	$(RUN) make -C test COCOTB_RESULTS_FILE=$(RTL_RESULTS)
test-mapped: synth
	$(RUN) $(PYTHON) scripts/mapped_protocol.py
	$(RUN) make -C test MAPPED=yes COCOTB_RESULTS_FILE=results_mapped.xml
PLACED_NETLIST ?= build/layout/latest/tt_um_tdc.pnl.v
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
sim-fine-sweep: synth
	$(RUN) $(PYTHON) scripts/simulate.py fine-sweep --jobs $(JOBS)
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
evidence: plots
	$(RUN) $(PYTHON) scripts/evidence.py --require-complete
plots report:
	$(RUN) $(PYTHON) scripts/plots.py
validate: test test-mapped netlist
	$(RUN) $(PYTHON) scripts/simulate.py all --jobs $(JOBS)
	$(RUN) $(PYTHON) scripts/audit.py
	@echo 'PASS: checks listed above. Prelayout verification complete.'
BENCH ?= system
xschem: netlist
	$(RUN) $(XSCHEM) --rcfile schem/xschemrc schem/testbenches/$(BENCH).sch
layout-start: synth
	./tools/layout-start
layout-route: synth
	$(PYTHON) scripts/route_tdc.py --jobs $(JOBS) $(if $(ROUTE_TAG),--tag $(ROUTE_TAG))
layout-final-open:
	./tools/layout klayout gds/tt_um_tdc.gds
VCTRL_OUT ?= build/vctrl_macro_check
vctrl-macro:
	$(PYTHON) scripts/build_vctrl_macro.py --out $(VCTRL_OUT) --jobs $(JOBS)
vctrl-open:
	./tools/layout --workdir layout/tdc_vcd/final magic tdc_vcd.mag
physical-check: synth
	$(RUN) $(PYTHON) scripts/check_physical.py '$(PLACED_NETLIST)'
LAYOUT_STATE ?= build/layout/latest/state_out.json
layout-audit:
	TDC_AUDIT_SUFFIX=_review_$$(date +%Y%m%d_%H%M%S) $(PYTHON) scripts/layout_audit.py $(LAYOUT_STATE)
power-check:
	./tools/power-check
clean:
	$(PYTHON) scripts/clean.py
layout-tools:
	$(PYTHON) scripts/setup_layout_tools.py
layout-doctor:
	$(PYTHON) scripts/layout_doctor.py
layout-smoke:
	$(PYTHON) scripts/layout_smoke.py
	$(PYTHON) test/test_layout_preparation.py
	./tools/layout python3 -m unittest discover -s test -p test_finish_top_lef.py
layout-magic:
	./tools/layout magic
layout-klayout:
	./tools/layout klayout
layout-openroad:
	./tools/layout openroad -gui scripts/layout/open_checkpoint.tcl
