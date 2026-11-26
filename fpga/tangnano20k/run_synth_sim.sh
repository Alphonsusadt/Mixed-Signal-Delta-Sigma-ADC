#!/bin/bash
# Synthesize fpga_top with yosys (synth_gowin) and run the testbench on the gate-level netlist.
#
# Primitive models: the Gowin vendor simulation library for GW2A (prim_sim.v from the Gowin IDE,
# IDE/simlib/gw2a/prim_sim.v). It is NOT part of this repository; copy it to build/prim_sim.v
# or set GOWIN_SIMLIB. The yosys Gowin library is not used here: its SP (block RAM) and
# MULT18X18 (DSP) are empty blackboxes, so a netlist simulated with it gives X/Z.
# Run after run_sim.sh (needs data/*.mem).
set -e
cd "$(dirname "$0")"
ROOT=../..
SIMLIB=${GOWIN_SIMLIB:-build/prim_sim.v}
# -nodsp: the multiplier is built from LUTs. With the GW2A DSP (MULT18X18) gowin_pack of the
# OSS CAD Suite used here fails (KeyError IRBY_IREG0BL_0). Same options for simulation and board.
SYNTH_OPTS="-nodsp"
[ -f "$SIMLIB" ] || { echo "Gowin prim_sim.v not found ($SIMLIB)"; exit 1; }
mkdir -p build
for cfg in 0 1; do
  yosys -q -l build/yosys_inj$cfg.log -p "
    read_verilog -I $ROOT/blocks/08_Digital_FIR/rtl rtl/fpga_top.v $ROOT/blocks/07_Digital_CIC/rtl/cic3.v $ROOT/blocks/08_Digital_FIR/rtl/fir_comp.v;
    chparam -set HB_W 8 -set INJECT_ERR $cfg fpga_top;
    synth_gowin -top fpga_top $SYNTH_OPTS;
    rename fpga_top fpga_top_inj$cfg;
    write_verilog -noattr build/netlist_inj$cfg.v"
done
# same testbench; internal FIR signals do not survive synthesis, so on the netlist only the
# LEDs are checked (the RTL run already compares every output)
sed -e 's/fpga_top #(.HB_W(8))                 dut/fpga_top_inj0 dut/' \
    -e 's/fpga_top #(.HB_W(8), .INJECT_ERR(1)) mut/fpga_top_inj1 mut/' \
    -e 's/if (dut\.fir_v) begin/if (1'"'"'b0) begin/' -e 's/dut\.fir_d/21'"'"'d0/g' \
    -e 's/if (n != NOUT || errs != 0 || /if (/' tb/tb_fpga_top.v > build/tb_gate.v
iverilog -g2012 -o build/tb_gate.vvp build/tb_gate.v build/netlist_inj0.v build/netlist_inj1.v "$SIMLIB"
vvp -n build/tb_gate.vvp | tee build/sim_gate.log
grep -q "TB PASS" build/sim_gate.log
# board netlist (INJECT_ERR = 0, HB_W default), same yosys and options; P&R: build_pnr.bat (Windows)
yosys -q -l build/yosys_board.log -p "
    read_verilog -I $ROOT/blocks/08_Digital_FIR/rtl rtl/fpga_top.v $ROOT/blocks/07_Digital_CIC/rtl/cic3.v $ROOT/blocks/08_Digital_FIR/rtl/fir_comp.v;
    synth_gowin -top fpga_top $SYNTH_OPTS -json build/fpga_top.json"
grep -A40 "Printing statistics" build/yosys_inj0.log | grep -E "^ +[0-9]+ +(LUT|DFF|ALU|MULT|SP|pROM|MUX|IBUF|OBUF)" | sort -u
