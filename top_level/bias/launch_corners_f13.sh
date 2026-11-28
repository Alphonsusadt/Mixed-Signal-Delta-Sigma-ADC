#!/bin/bash
# f13: everything real at 8 PVT corners: MIM signal capacitors, bias generator v3 (biasgen.spice)
# including the Block 6 branch (--b6-bias iref: vbn_b6/vbp_b6 from 28 x IREF/4 into 8 units instead of
# the resistor generator) and MIM bias decoupling (flow biasgen_mimdec). Ideal left: IREF (harness),
# input source, master clock, supply. Segmented resumable jobs (100 us segments), 8 PVT corners.
# Other settings as f11/f12 (launch_corners_seg.sh, launch_corners_mim.sh).
# After a shutdown: bash ../closed_loop/tools/seg/resume_all.sh $(pwd)/sim_out/seg
# (D:\eda\designs\resume_sims.bat does this; it resumes every job below sim_out/seg).
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
COMMON="--phi-source block6 --b6-bias iref --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --amp-mv 300 --bin 13 --osr 80 --model --save-min"
mk() { name=$1; shift; [ -f $ROOT/$name/job.json ] || python3 $SEG/segrun.py --new $ROOT/$name --flow biasgen_mimdec --seg-us 100 -- $COMMON "$@"; }
mk f13_full_tt_27c_1v80   --corner tt --temp 27   --vdd 1.8  --vbz 1.8
mk f13_full_fs_m40c_1v62  --corner fs --temp=-40 --vdd 1.62 --vbz 1.62
mk f13_full_ss_m40c_1v62  --corner ss --temp=-40 --vdd 1.62 --vbz 1.62
mk f13_full_ss_125c_1v62  --corner ss --temp 125 --vdd 1.62 --vbz 1.62
mk f13_full_ff_m40c_1v98  --corner ff --temp=-40 --vdd 1.98 --vbz 1.98
mk f13_full_ff_125c_1v98  --corner ff --temp 125 --vdd 1.98 --vbz 1.98
mk f13_full_sf_125c_1v98  --corner sf --temp 125 --vdd 1.98 --vbz 1.98
mk f13_full_fs_125c_1v98  --corner fs --temp 125 --vdd 1.98 --vbz 1.98
bash $SEG/resume_all.sh $ROOT
