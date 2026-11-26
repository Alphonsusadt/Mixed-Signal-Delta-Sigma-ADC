#!/bin/bash
# f12: closed loop with the real bias generator AND MIM capacitors (flow biasgen_mim) at 8 PVT
# corners, as segmented resumable jobs (100 us segments). Same settings as f11 (launch_corners_seg.sh).
# After a shutdown: bash ../closed_loop/tools/seg/resume_all.sh $(pwd)/sim_out/seg
# (D:\eda\designs\resume_sims.bat does this; it resumes every job below sim_out/seg).
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
COMMON="--phi-source block6 --b6-bias res --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --amp-mv 300 --bin 13 --osr 80 --model --save-min"
mk() { name=$1; shift; [ -f $ROOT/$name/job.json ] || python3 $SEG/segrun.py --new $ROOT/$name --flow biasgen_mim --seg-us 100 -- $COMMON "$@"; }
mk f12_bgmim_tt_27c_1v80   --corner tt --temp 27   --vdd 1.8  --vbz 1.8
mk f12_bgmim_fs_m40c_1v62  --corner fs --temp=-40 --vdd 1.62 --vbz 1.62
mk f12_bgmim_ss_m40c_1v62  --corner ss --temp=-40 --vdd 1.62 --vbz 1.62
mk f12_bgmim_ss_125c_1v62  --corner ss --temp 125 --vdd 1.62 --vbz 1.62
mk f12_bgmim_ff_m40c_1v98  --corner ff --temp=-40 --vdd 1.98 --vbz 1.98
mk f12_bgmim_ff_125c_1v98  --corner ff --temp 125 --vdd 1.98 --vbz 1.98
mk f12_bgmim_sf_125c_1v98  --corner sf --temp 125 --vdd 1.98 --vbz 1.98
mk f12_bgmim_fs_125c_1v98  --corner fs --temp 125 --vdd 1.98 --vbz 1.98
bash $SEG/resume_all.sh $ROOT
