#!/bin/bash
# Closed loop with the real bias generator at the PVT corners of runs f9 (same arguments except bias).
# Run inside IIC-OSIC-TOOLS. Output: sim_out/loop/f11_bg_<corner>_n4096 (not in git).
set -e
cd "$(dirname "$0")"
P=/foss/designs/Portfolio_Mixed_repo/top_level/xschem/sim_out
export HOME=$P/home_t2
OUT=$(pwd)/sim_out/loop; mkdir -p $OUT
COMMON="--run --outroot $OUT --phi-source block6 --b6-bias res --clk-source phi2b-chain --clk-chain 2 --cycles 4112 --reset-us 5 --amp-mv 300 --bin 13 --osr 80 --model --save-min"
run() { name=$1; shift; setsid nohup python3 run_loop_biasgen.py $COMMON --name $name "$@" > $OUT/$name.log 2>&1 < /dev/null & }
run f11_bg_tt_27c_1v80   --corner tt --temp 27     --vdd 1.8  --vbz 1.8
run f11_bg_fs_m40c_1v62  --corner fs --temp=-40   --vdd 1.62 --vbz 1.62
run f11_bg_ss_m40c_1v62  --corner ss --temp=-40   --vdd 1.62 --vbz 1.62
run f11_bg_ss_125c_1v62  --corner ss --temp 125   --vdd 1.62 --vbz 1.62
run f11_bg_ff_125c_1v98  --corner ff --temp 125   --vdd 1.98 --vbz 1.98
run f11_bg_sf_125c_1v98  --corner sf --temp 125   --vdd 1.98 --vbz 1.98
run f11_bg_fs_125c_1v98  --corner fs --temp 125   --vdd 1.98 --vbz 1.98
sleep 3; echo launched
