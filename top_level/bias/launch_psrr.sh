#!/bin/bash
# Task 7 (supply): rejection of supply ripple by the closed loop, flow chip, TT.
# 20 mV sine on VDD at the coherent bin 7 (6.836 kHz, in band), input tone 300 mV at bin 13.
# The spur at bin 7 in the bitstream, referred to the input, gives the loop PSRR at that frequency.
# Compare with c5_tt_bin13 (same run without ripple). After a shutdown: resume_all.sh as usual.
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
COMMON="--phi-source block6 --b6-bias iref --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --amp-mv 300 --osr 80 --model --save-min"
TT="--corner tt --temp 27 --vdd 1.8 --vbz 1.8"
F7=$(python3 -c "print(7 / (4096 * 250e-9))")
[ -f $ROOT/c5_tt_bin13_psrr20m/job.json ] || SEG_TB_VDD_SIN="0.02,$F7" python3 $SEG/segrun.py --new $ROOT/c5_tt_bin13_psrr20m --flow chip --seg-us 100 -- $COMMON $TT --bin 13
bash $SEG/resume_all.sh $ROOT
