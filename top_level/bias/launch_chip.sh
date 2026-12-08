#!/bin/bash
# Step 5 performance check with flow chip: the deck circuit is the Xschem netlist of
# top_level/xschem/SD_TOP_CHIP.sch (all bias from IREF incl. CMFB_OUT, real VCM / sense / protection
# resistors), at TT and FS 125 C 1.98 V, input bins 11, 13, 17 (compare with step 4 s4_* and f13).
# After a shutdown: bash ../closed_loop/tools/seg/resume_all.sh $(pwd)/sim_out/seg
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
COMMON="--phi-source block6 --b6-bias iref --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --amp-mv 300 --osr 80 --model --save-min"
TT="--corner tt --temp 27 --vdd 1.8 --vbz 1.8"
FS="--corner fs --temp 125 --vdd 1.98 --vbz 1.98"
mk() { name=$1; flow=$2; shift 2; [ -f $ROOT/$name/job.json ] || python3 $SEG/segrun.py --new $ROOT/$name --flow $flow --seg-us 100 -- $COMMON "$@"; }
for b in 11 13 17; do
  mk c5_tt_bin$b    chip $TT --bin $b
  mk c5_fs125_bin$b chip $FS --bin $b
done
bash $SEG/resume_all.sh $ROOT
