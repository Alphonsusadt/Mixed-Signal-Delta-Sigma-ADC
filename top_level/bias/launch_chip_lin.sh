#!/bin/bash
# After check #4 (2026-12-07): FS 125 C bin 7 showed HD3 -73.5 dBc (bin 21, in band). Is it corner specific?
# Flow chip, 300 mV: TT at bins 5, 7 (HD3 in band) and 9, 15, 19 (TT multi-bin mean, like FS 125 at 8 bins);
# FS 125 C 1.98 V at bin 5 (HD2..HD5 in band). Same deck as c5_*; diagnostic, run before the freeze.
# After a shutdown: bash ../closed_loop/tools/seg/resume_all.sh $(pwd)/sim_out/seg
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
COMMON="--phi-source block6 --b6-bias iref --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --amp-mv 300 --osr 80 --model --save-min"
TT="--corner tt --temp 27 --vdd 1.8 --vbz 1.8"
FS="--corner fs --temp 125 --vdd 1.98 --vbz 1.98"
mk() { name=$1; shift; [ -f $ROOT/$name/job.json ] || python3 $SEG/segrun.py --new $ROOT/$name --flow chip --seg-us 100 -- $COMMON "$@"; }
for b in 5 7 9 15 19; do
  mk c5_tt_bin$b $TT --bin $b
done
mk c5_fs125_bin5 $FS --bin 5
bash $SEG/resume_all.sh $ROOT
