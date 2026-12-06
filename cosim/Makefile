# GF180-PLL full-chip co-simulation: post-layout pll_analog in ngspice with the
# pll_digital RTL running inside it (d_cosim). Lives in cosim/ at the repo root.
#
#   make -C cosim help
#   make -C cosim smoke        compile the RTL + 20 us check (bit order, CLK_OUT running)
#   make -C cosim runs         the 11 full runs (lock, corners, gains, reset, VDD step, spectrum)
#   make -C cosim mc           Monte Carlo: N_MC random chips at 3.0 V, 85 C
#   make -C cosim fft          2 runs of 300 us (OL_EN high, low): VOUT spectrum from 50 us after LOCK
#   make -C cosim all          smoke + runs + mc
#
# Outputs go to cosim/out/ (git-ignored). A finished stage is not rerun unless its inputs
# change; changing a knob does NOT rerun it: delete its folder under out/ first.

SHELL  := /bin/bash
ROOT   := $(abspath $(dir $(lastword $(MAKEFILE_LIST)))/..)

ifeq ($(wildcard $(ROOT)/src/pll_digital.v),)
$(error $(ROOT) is not the GF180-PLL repo root (no src/pll_digital.v). Unzip the kit at the root of your clone: unzip -o gf180_pll_cosim.zip -d <path to GF180-PLL>)
endif

KIT    := $(ROOT)/cosim
OUT    ?= $(KIT)/out
PYTHON ?= python3

PDK_ROOT    ?= /usr/local/share/pdk
PDK         ?= gf180mcuD
NGSPICE_LIB := $(PDK_ROOT)/$(PDK)/libs.tech/ngspice

# ---- knobs ----
# parallel ngspice runs
JOBS ?= $(shell nproc)
# Monte Carlo chips and conditions
N_MC ?= 50
MC_VDD ?= 3.0
MC_TEMP ?= 85
# poly resistor mismatch in the Monte Carlo, %*um (the PDK has none)
ARES ?= 1
# how pll_digital runs inside ngspice: verilator (ngspice vlnggen) or icarus (needs libvvp)
ENGINE ?= verilator
# order in which d_cosim connects vector bits; flip to lsb if the smoke check says so
BIT_ORDER ?= msb
# extra arguments for "ngspice vlnggen", e.g. VLNGGEN_ARGS="-- -Wno-fatal"
VLNGGEN_ARGS ?=

ANALOG_PEX  := $(ROOT)/analog/mag/pll_analog_pex.spice
DIGITAL_SRC := $(ROOT)/src/pll_digital.v $(filter-out $(ROOT)/src/pll_digital.v $(ROOT)/src/project.v,$(wildcard $(ROOT)/src/*.v))

ifeq ($(ENGINE),icarus)
DIGITAL := $(OUT)/build/pll_digital
else
DIGITAL := $(OUT)/build/pll_digital.so
endif
ARGS := --pex $(ANALOG_PEX) --pdk $(NGSPICE_LIB) --digital $(DIGITAL) --engine $(ENGINE) --bit-order $(BIT_ORDER)

# A failed stage leaves no summary.txt behind, so the next make reruns it
.DELETE_ON_ERROR:
SCRIPTS = $(KIT)/run_cosim.py $(KIT)/make_cosim_tb.py $(KIT)/cosim_post.py
SMOKE := $(OUT)/smoke/summary.txt
RUNS  := $(OUT)/runs/summary.txt
MC_TB := $(OUT)/mc_tb/cosim_mc.spice.tmpl
MC    := $(OUT)/mc/summary.txt

.PHONY: help all build smoke runs mc fft check-tools clean

help:
	@echo "  check-tools  ngspice, verilator/iverilog, numpy and the PDK present?"
	@echo "  build        compile pll_digital for ngspice ($(ENGINE))"
	@echo "  smoke        20 us run: CLK_OUT must run, VCTRL during reset must be ~0.98 V"
	@echo "  runs         11 runs: lock_tt, lock_tt_noprobe, ss_hot, ff_cold, gain_00/02/20/22, reset, supply_step, spectrum"
	@echo "  mc           $(N_MC) Monte Carlo chips at $(MC_VDD) V, $(MC_TEMP) C (process, mismatch, resistor mismatch)"
	@echo "  fft          2 runs of 300 us: VOUT spectrum from 50 us after LOCK, OL_EN high and low (plot: cosim/plot_fft.py)"
	@echo "  all          smoke + runs + mc"
	@echo "  clean        delete $(OUT)"
	@echo "Knobs: JOBS=$(JOBS) N_MC=$(N_MC) ENGINE=$(ENGINE) BIT_ORDER=$(BIT_ORDER) PDK_ROOT=$(PDK_ROOT)"

all: smoke runs mc

check-tools:
	@for t in ngspice $(if $(filter icarus,$(ENGINE)),iverilog,verilator) $(PYTHON); do \
	    command -v $$t >/dev/null && echo "ok      $$t" || echo "MISSING $$t"; done
	@$(PYTHON) -c "import numpy" 2>/dev/null && echo "ok      numpy" || echo "MISSING numpy"
	@test -f $(NGSPICE_LIB)/sm141064.ngspice && echo "ok      $(NGSPICE_LIB)" || echo "MISSING $(NGSPICE_LIB)/sm141064.ngspice"
	@ngspice --version 2>/dev/null | grep -m1 -i "ngspice-" | sed 's/^/        /' || true
	@echo "        (needs ngspice 42 or newer, built with XSPICE)"

build: $(DIGITAL)
ifeq ($(ENGINE),icarus)
$(DIGITAL): $(DIGITAL_SRC)
	mkdir -p $(dir $@)
	iverilog -g2012 -s pll_digital -o $@ $(DIGITAL_SRC)
else
$(DIGITAL): $(DIGITAL_SRC)
	mkdir -p $(dir $@)
	cd $(dir $@) && ngspice vlnggen $(VLNGGEN_ARGS) $(DIGITAL_SRC)
	@test -f $@ || { so=$$(ls -t $(dir $@)*.so 2>/dev/null | head -1); \
	    if [ -n "$$so" ]; then mv "$$so" $@; else echo "vlnggen produced no .so (is Verilator installed?)"; exit 1; fi; }
endif

smoke: $(SMOKE)
$(SMOKE): $(DIGITAL) $(ANALOG_PEX) $(SCRIPTS)
	$(PYTHON) $(KIT)/run_cosim.py $(ARGS) --only smoke -j 1 --check -o $(OUT)/smoke

runs: $(RUNS)
$(RUNS): $(SMOKE) $(SCRIPTS)
	$(PYTHON) $(KIT)/run_cosim.py $(ARGS) --only 2,3,4,5,6,7,8 -j $(JOBS) -o $(OUT)/runs

# Always reruns. Depends on the build only, so it does not make "runs" or "smoke" out of date.
fft: $(DIGITAL)
	$(PYTHON) $(KIT)/run_cosim.py $(ARGS) --only 9 -j 2 -o $(OUT)/fft

$(MC_TB): $(DIGITAL) $(ANALOG_PEX) $(KIT)/make_cosim_tb.py | $(SMOKE)
	mkdir -p $(dir $@)
	$(PYTHON) $(KIT)/make_cosim_tb.py $(ARGS) --mc --res-mismatch --vdd $(MC_VDD) --temp $(MC_TEMP) -o $@

mc: $(MC)
$(MC): $(MC_TB)
	$(PYTHON) $(KIT)/mc_run.py $(MC_TB) -n $(N_MC) -j $(JOBS) --ares $(ARES) --timeout 7200 \
	    --post "$(PYTHON) $(KIT)/cosim_post.py wave.txt" -o $(OUT)/mc

clean:
	rm -rf $(OUT)
