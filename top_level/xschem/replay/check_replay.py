#!/usr/bin/env python3
"""Run tb_SD_TOP_replay.sch headless and check the FIR outputs bit for bit.

1. make_replay.py (bitstream -> replay_q.spice + golden data)
2. xschem netlists the schematic (the same netlist the GUI simulates)
3. ngspice runs it in batch mode (the .control block writes replay_fir.txt and the raw file)
4. every FIR output (rising edge of dsp_firv) is converted back to an integer and compared with
   the bit-exact golden data; FIR overrun must stay 0
5. the settled FIR outputs are fitted with a sine at the input frequency (bin 13 of 4096 bits)
   to show the amplitude seen by the decimator (about 0.3 V expected for a 300 mV pk input)
Prints REPLAY PASS / REPLAY FAIL. This replays a transistor-level bitstream; it does not
simulate the modulator. Status: SIMULATED_NOT_FINAL_PASS.
Run inside the container from anywhere:  python3 check_replay.py [--bitstream ... --tag ...]
"""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCH = ROOT / "top_level/xschem/tb_SD_TOP_replay.sch"
FULL, VREF_D = 512000, 0.6
FS, NB, BIN = 4e6, 4096, 13


def main():
    sys.path.insert(0, str(HERE))
    import make_replay
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bitstream", default=str(make_replay.DEFAULT_BS))
    ap.add_argument("--tag", default="f12_tt")
    a = ap.parse_args()
    _, gold = make_replay.build(a.bitstream, a.tag)

    work = HERE / "sim_out"
    work.mkdir(exist_ok=True)
    r = subprocess.run(["xschem", "-n", "-s", "-q", "-x", "-o", str(work), str(SCH)],
                       cwd=ROOT, capture_output=True, text=True, timeout=300)
    net = work / "tb_SD_TOP_replay.spice"
    if not net.exists():
        sys.exit("xschem did not write the netlist:\n" + r.stdout[-2000:] + r.stderr[-2000:])
    r = subprocess.run(["ngspice", "-b", net.name], cwd=work, capture_output=True, text=True)
    log = r.stdout + r.stderr
    (work / "ngspice_batch.log").write_text(log)
    out = work / "replay_fir.txt"
    if not out.exists():
        sys.exit("ngspice wrote no replay_fir.txt, see sim_out/ngspice_batch.log:\n" + log[-2000:])

    d = np.loadtxt(out)                              # wrdata: t v(dsp_firv) t v(fir_a) t v(dsp_ovr)
    t, fv, fa, ovr = d[:, 0], d[:, 1], d[:, 3], d[:, 5]
    rise = np.where((fv[1:] > 0.5) & (fv[:-1] <= 0.5))[0] + 1
    vals, times = [], []
    for i in rise:
        j = np.searchsorted(t, t[i] + 100e-9)        # value is stable during the strobe
        vals.append(int(round(fa[j] / VREF_D * FULL)))
        times.append(t[i])
    n = min(len(vals), len(gold))
    errs = [(k, vals[k], gold[k]) for k in range(n) if vals[k] != gold[k]]
    ok = len(vals) == len(gold) and not errs and ovr.max() < 0.5
    print(f"FIR outputs {len(vals)} (golden {len(gold)}), mismatches {len(errs)}, overrun max {ovr.max():.2f} V")
    for e in errs[:5]:
        print("  output %d: cosim %d golden %d" % e)

    # sine fit on the settled outputs (skip the first 21: input start + CIC and 21-tap FIR fill)
    y = np.array(vals[21:], float) / FULL * VREF_D
    tt = np.array(times[21:])
    w = 2 * np.pi * BIN / NB * FS
    A = np.column_stack([np.sin(w * tt), np.cos(w * tt), np.ones_like(tt)])
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    amp = float(np.hypot(c[0], c[1]))
    res = y - A @ c
    print(f"sine fit on {y.size} settled outputs at {BIN / NB * FS / 1e3:.4f} kHz: amplitude {amp * 1e3:.1f} mV "
          f"(input 300 mV pk), offset {c[2] * 1e3:+.2f} mV, residual rms {res.std() * 1e3:.2f} mV")
    print("REPLAY PASS" if ok else "REPLAY FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
