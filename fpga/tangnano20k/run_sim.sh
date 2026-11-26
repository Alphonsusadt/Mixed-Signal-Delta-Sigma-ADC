#!/bin/bash
# Regenerate the vectors and run the self-checking testbench of the FPGA stage-1 demo.
# Run from this directory (needs python3 with numpy, and Icarus Verilog).
set -e
cd "$(dirname "$0")"
ROOT=../..
python3 python/make_vectors.py
mkdir -p build
iverilog -g2012 -Wall -I $ROOT/blocks/08_Digital_FIR/rtl -o build/tb.vvp \
    tb/tb_fpga_top.v rtl/fpga_top.v \
    $ROOT/blocks/07_Digital_CIC/rtl/cic3.v $ROOT/blocks/08_Digital_FIR/rtl/fir_comp.v
vvp -n build/tb.vvp | tee build/sim.log
grep -q "TB PASS" build/sim.log
