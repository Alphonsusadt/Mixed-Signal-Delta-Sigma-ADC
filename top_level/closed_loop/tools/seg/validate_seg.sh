#!/bin/bash
# Validation: the same short run (TT, LVT pair, 60 cycles) continuous vs segmented (3 segments).
set -e
cd "$(dirname "$0")"
OUT=$(pwd)/validate_out; rm -rf $OUT; mkdir -p $OUT
ARGS="--corner tt --temp 27 --vdd 1.8 --phi-source block6 --b6-bias res --clk-source phi2b-chain --clk-chain 2 --cycles 60 --reset-us 5 --amp-mv 300 --bin 13 --osr 80 --save-min"
export HOME=/foss/designs/Portfolio_Mixed_repo/top_level/xschem/sim_out/home_t2
python3 ../lvt/run_lvt.py --run --name cont --outroot $OUT $ARGS > $OUT/cont.log 2>&1 &
python3 segrun.py --new $OUT/seg --flow lvt --seg-us 5 -- $ARGS
python3 segrun.py --resume $OUT/seg > $OUT/seg.log 2>&1
wait
python3 - <<'PY'
import os, sys, numpy as np
sys.path.insert(0, "../.."); import run_closed_loop_f1 as r
out = "validate_out"
tc, cc = r.read_wrdata(os.path.join(out, "cont", "waveform.dat"))
import json; job = json.load(open(os.path.join(out, "seg", "job.json"))); b = job["bounds"]
print("segment bounds (us):", [round(x * 1e6, 3) for x in b])
T = 250e-9; t_read = [20e-9 + k * T + 60e-9 for k in range(1, int(b[-1] / T))]
qs = []
for k in range(len(b) - 1):
    t, c = r.read_wrdata(os.path.join(out, "seg", f"seg{k:03d}", "waveform.dat"))
    t = t + b[k]
    for n in ("o1_p", "o2_p", "q"):
        for tb in (b[k], b[k + 1]):
            pass
    sel = [x for x in t_read if b[k] < x <= b[k + 1]]
    qs += list(np.interp(sel, t, c["q"]) > 0.9)
    if k:
        i = np.searchsorted(tc, b[k])
        print(f"at boundary {b[k]*1e6:.2f} us: o1_p cont {cc['o1_p'][i]:.6f} seg {c['o1_p'][0]:.6f} | o2_p cont {cc['o2_p'][i]:.6f} seg {c['o2_p'][0]:.6f}")
qc = list(np.interp(t_read, tc, cc["q"]) > 0.9)
n = min(len(qc), len(qs)); same = sum(a == b_ for a, b_ in zip(qc[:n], qs[:n]))
first_diff = next((i for i in range(n) if qc[i] != qs[i]), None)
print(f"bits compared {n}, identical {same}, first difference at bit {first_diff}")
for k in (0, 1):
    pass
PY
