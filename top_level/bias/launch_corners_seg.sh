#!/bin/bash
# Closed loop with the real bias generator at 8 PVT corners, as SEGMENTED resumable jobs
# (tools/seg/segrun.py, 100 us segments). Safe against shutdown: resume with
#   bash ../closed_loop/tools/seg/resume_all.sh $(pwd)/sim_out/seg
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
COMMON="--phi-source block6 --b6-bias res --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --amp-mv 300 --bin 13 --osr 80 --model --save-min"
mk() { name=$1; shift; [ -f $ROOT/$name/job.json ] || python3 $SEG/segrun.py --new $ROOT/$name --flow biasgen --seg-us 100 -- $COMMON "$@"; }
mk f11_bg_tt_27c_1v80   --corner tt --temp 27   --vdd 1.8  --vbz 1.8
mk f11_bg_fs_m40c_1v62  --corner fs --temp=-40 --vdd 1.62 --vbz 1.62
mk f11_bg_ss_m40c_1v62  --corner ss --temp=-40 --vdd 1.62 --vbz 1.62
mk f11_bg_ss_125c_1v62  --corner ss --temp 125 --vdd 1.62 --vbz 1.62
mk f11_bg_ff_m40c_1v98  --corner ff --temp=-40 --vdd 1.98 --vbz 1.98
mk f11_bg_ff_125c_1v98  --corner ff --temp 125 --vdd 1.98 --vbz 1.98
mk f11_bg_sf_125c_1v98  --corner sf --temp 125 --vdd 1.98 --vbz 1.98
mk f11_bg_fs_125c_1v98  --corner fs --temp 125 --vdd 1.98 --vbz 1.98
bash $SEG/resume_all.sh $ROOT
