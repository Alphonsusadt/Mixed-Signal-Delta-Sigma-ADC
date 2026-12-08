#!/bin/bash
# Bit-identity check, flow chip (deck = Xschem netlist of SD_TOP_CHIP) vs flow biasgen_step5, TT,
# 80 cycles, with the test-bench reset kick SEG_TB_KICK=1n into o2_p (see segrun.new_job): without it
# the comparator decisions during reset are decided by numerical noise (chip_tt vs s5v2_tt).
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/s5dbg
D="--phi-source block6 --b6-bias iref --clk-source phi2b-chain --clk-chain 2 --cycles 80 --reset-us 5 --amp-mv 300 --bin 13 --osr 80 --save-min --corner tt --temp 27 --vdd 1.8 --vbz 1.8"
export SEG_TB_KICK=1e-9
for f in chip biasgen_step5; do
  n=k_${f}_tt
  [ -f $ROOT/$n/job.json ] || python3 $SEG/segrun.py --new $ROOT/$n --flow $f --seg-us 100 -- $D
  nohup python3 $SEG/segrun.py --resume $ROOT/$n > $ROOT/$n.out 2>&1 &
done
