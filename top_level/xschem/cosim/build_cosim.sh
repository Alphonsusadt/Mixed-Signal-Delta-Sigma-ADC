#!/bin/bash
# Build cic_fir.so (Blocks 7 + 8 for ngspice d_cosim) and the subcircuit cic_fir_cosim.spice.
# Run inside IIC-OSIC-TOOLS from this directory. Then run verify_cosim.py.
set -e
cd "$(dirname "$0")"
B=../../../blocks
bash build_cosim_so.sh cic_fir cic_fir_cosim.v $B/07_Digital_CIC/rtl/cic3.v $B/08_Digital_FIR/rtl/fir_comp.v \
     -I$B/08_Digital_FIR/rtl --top-module cic_fir_cosim -Wno-fatal
python3 gen_cosim_subckt.py "$(pwd)/cic_fir.so"
