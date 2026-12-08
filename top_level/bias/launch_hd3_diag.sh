#!/bin/bash
# HD3 at FS 125 C (2026-12-08: HD3 -74.9 / -73.5 dBc at bins 5 / 7, TT -81 / -79): settling or swing?
#  - amplitude: FS 125 bin 5 at 200 mV (4 MHz, 4096-point FFT); weak nonlinearity -> HD3 falls ~2 dB per dB.
#  - clock: same FS 125 input position at 2 MHz vs 4 MHz with a 2048-point FFT (2064 cycles, bin 3, HD3 at bin 9
#    in band): if HD3 improves at 2 MHz the cause is settling. 2 MHz also shows the chip at a slower harness
#    clock (TT 2 MHz job). Master clock 50 % duty: --b6-clk-low-ns = period/2 - 1.
# Same deck as c5_* (flow chip). After a shutdown: bash ../closed_loop/tools/seg/resume_all.sh $(pwd)/sim_out/seg
set -e
cd "$(dirname "$0")"
SEG=../closed_loop/tools/seg
ROOT=$(pwd)/sim_out/seg; mkdir -p $ROOT
BASE="--phi-source block6 --b6-bias iref --clk-source phi2b-chain --clk-chain 2 --reset-us 5 --osr 80 --model --save-min"
TT="--corner tt --temp 27 --vdd 1.8 --vbz 1.8"
FS="--corner fs --temp 125 --vdd 1.98 --vbz 1.98"
mk() { name=$1; shift; [ -f $ROOT/$name/job.json ] || python3 $SEG/segrun.py --new $ROOT/$name --flow chip --seg-us 100 -- $BASE "$@"; }
mk c5_fs125_bin5_a200    $FS --cycles 4112 --amp-mv 200 --bin 5
mk c5_fs125_n2k_b3_4m    $FS --cycles 2064 --amp-mv 300 --bin 3
mk c5_fs125_n2k_b3_2m    $FS --cycles 2064 --amp-mv 300 --bin 3 --period-ns 500 --b6-clk-low-ns 249
mk c5_tt_n2k_b3_2m       $TT --cycles 2064 --amp-mv 300 --bin 3 --period-ns 500 --b6-clk-low-ns 249
bash $SEG/resume_all.sh $ROOT
