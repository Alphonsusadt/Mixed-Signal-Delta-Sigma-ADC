#!/bin/bash
# Check #4 follow-up: c5 FS 125 C 1.98 V gave 76.1 / 72.7 / 77.2 dB at bins 11 / 13 / 17 (mean 75.3,
# step 4 78.1). Is FS 125 really worse, or is it the spread of a 4096-point SNDR (sd ~1.8 dB)?
# Same flow chip deck at five more input bins (7, 9, 15, 19, 23) and bin 13 at 290 mV (other bitstream
# pattern, same circuit). A real circuit loss shows at every bin; a pattern effect does not.
# After a shutdown: bash ../closed_loop/tools/seg/resume_all.sh $(pwd)/sim_out/seg
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
COMMON="--phi-source block6 --b6-bias iref --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --osr 80 --model --save-min"
FS="--corner fs --temp 125 --vdd 1.98 --vbz 1.98"
mk() { name=$1; shift; [ -f $ROOT/$name/job.json ] || python3 $SEG/segrun.py --new $ROOT/$name --flow chip --seg-us 100 -- $COMMON $FS "$@"; }
for b in 7 9 15 19 23; do
  mk c5_fs125_bin$b --amp-mv 300 --bin $b
done
mk c5_fs125_bin13_a290 --amp-mv 290 --bin 13
bash $SEG/resume_all.sh $ROOT
