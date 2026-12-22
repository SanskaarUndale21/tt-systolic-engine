# Verifies the same RTL at larger array sizes: make N=4 (default), make N=3
SIM ?= icarus
TOPLEVEL_LANG ?= verilog
N ?= 4
SRC_DIR = $(PWD)/../../src
VERILOG_SOURCES = $(SRC_DIR)/systolic_core.v $(SRC_DIR)/pe.v
COCOTB_TOPLEVEL = systolic_core
TOPLEVEL = systolic_core
COMPILE_ARGS += -Psystolic_core.N=$(N)
COCOTB_TEST_MODULES = test_scaling
MODULE = test_scaling
export ARRAY_N = $(N)
export PYTHONPATH := $(PWD)/..:$(PYTHONPATH)
include $(shell cocotb-config --makefiles)/Makefile.sim
