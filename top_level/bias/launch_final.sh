#!/bin/bash
# Run #3 (PLAN_REVIEW_28DES.md): final 8 PVT corners of the FROZEN deck, flow chip, 300 mV, input bin 13.
# Launch only after the freeze commit (Fri 2026-12-11): the job copies the Xschem netlist of
# top_level/xschem/SD_TOP_CHIP.sch at creation time, so the schematic must be the frozen one.
# Usage: bash launch_final.sh [tag]   (tag default "fin"; jobs <tag>_<corner>_bin13)
# After a shutdown: bash ../closed_loop/tools/seg/resume_all.sh $(pwd)/sim_out/seg
set -e
cd "$(dirname "$0")"
TAG=${1:-fin}
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
COMMON="--phi-source block6 --b6-bias iref --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --amp-mv 300 --osr 80 --model --save-min --bin 13"
mk() { name=$1; c=$2; t=$3; v=$4; [ -f $ROOT/$name/job.json ] || \
  python3 $SEG/segrun.py --new $ROOT/$name --flow chip --seg-us 100 -- $COMMON --corner $c --temp=$t --vdd $v --vbz $v; }
mk ${TAG}_tt27_bin13    tt  27  1.80
mk ${TAG}_fsm40_bin13   fs  -40 1.62
mk ${TAG}_ssm40_bin13   ss  -40 1.62
mk ${TAG}_ss125_bin13   ss  125 1.62
mk ${TAG}_ffm40_bin13   ff  -40 1.98
mk ${TAG}_ff125_bin13   ff  125 1.98
mk ${TAG}_sf125_bin13   sf  125 1.98
mk ${TAG}_fs125_bin13   fs  125 1.98
bash $SEG/resume_all.sh $ROOT
