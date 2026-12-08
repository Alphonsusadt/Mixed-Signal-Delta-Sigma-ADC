#!/bin/bash
# Step 4 check: f13 + on-chip VCM (divider VREFP-VREFN, 10 pF MIM) + input protection (1 kOhm + off-MOS
# clamps nfet W10 + pfet W20 L0.5, PROT_CLAMP=mos default; the PDK diode cells stopped the transient,
# see sim_out/seg_invalid_step4) = flow biasgen_step4, at TT and FS 125 C 1.98 V, input bins 11, 13, 17
# (a single 4096-point SNDR varies by about +-2 dB with the bitstream pattern, so 3 bins).
# f13 references at TT bins 11 and 17 (bin 13 and FS 125 bins exist: f13_full_*, f13d_*).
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
  mk s4_tt_bin$b    biasgen_step4 $TT --bin $b
  mk s4_fs125_bin$b biasgen_step4 $FS --bin $b
done
mk f13d_tt_bin11 biasgen_mimdec $TT --bin 11
mk f13d_tt_bin17 biasgen_mimdec $TT --bin 17
bash $SEG/resume_all.sh $ROOT
