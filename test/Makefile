# Icarus override for native tools (cocotb expects iverilog and vvp together).
ifdef IVERILOG
ICARUS_BIN_DIR := $(dir $(IVERILOG))
endif
# Makefile
# See https://docs.cocotb.org/en/stable/quickstart.html for more info

# defaults
SIM ?= icarus
FST ?= -fst # Use more efficient FST format
TOPLEVEL_LANG ?= verilog
SRC_DIR = $(CURDIR)/../src
PROJECT_SOURCES = project.v tdc_controller.v tdc_decode.v tdc_frontend.v tdc_medium.v tdc_coarse_counter.v tdc_vernier.v therm_encoder.v fine_encoder.v
# Native and container Icarus versions cannot share compiled VVP bytecode.
TDC_ICARUS := $(if $(IVERILOG),$(IVERILOG),$(if $(ICARUS_BIN_DIR),$(ICARUS_BIN_DIR)/iverilog,iverilog))
TDC_SIM_ID := $(shell "$(TDC_ICARUS)" -V 2>/dev/null | head -n 1 | cksum | cut -d' ' -f1)


ifneq ($(GATES),yes)

# RTL simulation:
SIM_BUILD				= sim_build/rtl-$(TDC_SIM_ID)
VERILOG_SOURCES += $(addprefix $(SRC_DIR)/,$(PROJECT_SOURCES))
VERILOG_SOURCES += $(CURDIR)/gf180_timing_models.v

else

# Gate level simulation:
SIM_BUILD				= sim_build/gl-$(TDC_SIM_ID)
COMPILE_ARGS    += -DGL_TEST
COMPILE_ARGS    += -DFUNCTIONAL
COMPILE_ARGS    += -DUSE_POWER_PINS
COMPILE_ARGS    += -DSIM

VERILOG_SOURCES += $(PDK_ROOT)/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/verilog/primitives.v
VERILOG_SOURCES += $(PDK_ROOT)/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/verilog/gf180mcu_fd_sc_mcu7t5v0.v

# Measured-delay surrogates keep timing-sensitive cells meaningful in a
# functional gate simulation. This does not replace extracted SPICE or SDF.
COMPILE_ARGS += -DGF180MCU_FD_SC_MCU7T5V0__DLYA_4_V -DGF180MCU_FD_SC_MCU7T5V0__DLYA_1_V
COMPILE_ARGS += -DGF180MCU_FD_SC_MCU7T5V0__DLYC_1_V -DGF180MCU_FD_SC_MCU7T5V0__DFFQ_1_V
COMPILE_ARGS += -DGF180MCU_FD_SC_MCU7T5V0__DFFRNQ_4_V
VERILOG_SOURCES += $(CURDIR)/gf180_timing_models.v

# this gets copied in by the GDS action workflow
VERILOG_SOURCES += $(CURDIR)/gate_level_netlist.v

endif

ifeq ($(MAPPED),yes)
COMPILE_ARGS += -DGL_TEST -DUSE_POWER_PINS
SIM_BUILD = sim_build/mapped-$(TDC_SIM_ID)
VERILOG_SOURCES = $(CURDIR)/../build/tests/mapped_protocol.v
VERILOG_SOURCES += $(PDK_ROOT)/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/verilog/primitives.v
VERILOG_SOURCES += $(PDK_ROOT)/gf180mcuD/libs.ref/gf180mcu_fd_sc_mcu7t5v0/verilog/gf180mcu_fd_sc_mcu7t5v0.v
VERILOG_SOURCES += $(CURDIR)/gf180_timing_models.v
COMPILE_ARGS += -DFUNCTIONAL
COMPILE_ARGS += -DGF180MCU_FD_SC_MCU7T5V0__DLYA_4_V -DGF180MCU_FD_SC_MCU7T5V0__DLYA_1_V
COMPILE_ARGS += -DGF180MCU_FD_SC_MCU7T5V0__DLYC_1_V -DGF180MCU_FD_SC_MCU7T5V0__DFFQ_1_V
COMPILE_ARGS += -DGF180MCU_FD_SC_MCU7T5V0__DFFRNQ_4_V
endif

VERILOG_SOURCES += $(CURDIR)/tdc_vcd_model.v

# Allow sharing configuration between design and testbench via `include`:
COMPILE_ARGS 		+= -I$(SRC_DIR)

# Include the testbench sources:
VERILOG_SOURCES += $(CURDIR)/tb.v
TOPLEVEL = tb

# List test modules to run, separated by commas and without the .py suffix:
COCOTB_TEST_MODULES = test

# include cocotb's make rules to take care of the simulator setup
include $(shell cocotb-config --makefiles)/Makefile.sim
