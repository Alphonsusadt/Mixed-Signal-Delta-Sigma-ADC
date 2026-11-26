#!/usr/bin/env python3
"""Check the CIC_FIR_COSIM block in ngspice against the bit-exact golden data.

The f6 SPICE bitstream (4096 bits, fpga/tangnano20k/data/bitstream.mem) drives q as an ideal
PWL source, one bit per 250 ns, read on the rising edge of dclk at 80 ns + k * 250 ns (the
same instant as in the transistor-level testbench). Reset is released before the first edge,
as in fpga_top.v. Every FIR output (at the rising edge of fir_v) is converted back to an
integer and compared with fpga/tangnano20k/data/golden.txt (51 values, from the bit-exact
Python models of Blocks 7 and 8). Also checks that FIR overrun stays 0.
Prints COSIM PASS / COSIM FAIL. Status: SIMULATED_NOT_FINAL_PASS.
"""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DATA = os.path.join(ROOT, "fpga", "tangnano20k", "data")
T, T0 = 250e-9, 80e-9
FULL, VREF_D = 512000, 0.6


def main():
    bits = [int(x) for x in open(os.path.join(DATA, "bitstream.mem")).read().split()]
    gold = [int(x) for x in open(os.path.join(DATA, "golden.txt")).read().split()]
    work = os.path.join(HERE, "verify_out")
    os.makedirs(work, exist_ok=True)
    # q: each bit is applied 125 ns before its read edge and held one period
    pts = [(0.0, 1.8 if bits[0] else 0.0)]
    for k in range(1, len(bits)):
        t = T0 + k * T - 125e-9                     # change halfway between two read edges
        pts.append((t, pts[-1][1]))
        pts.append((t + 1e-10, 1.8 if bits[k] else 0.0))
    pwl = "VQ q 0 PWL(\n" + "\n".join(f"+ {t:.10e} {v}" for t, v in pts) + " )"
    tstop = T0 + (len(bits) + 40) * T
    deck = f"""* verify CIC_FIR_COSIM against the golden data
.include {os.path.join(HERE, 'cic_fir_cosim.spice')}
{pwl}
VDCLK dclk 0 PULSE(0 1.8 {T0 - 0.5e-9:.6e} 1n 1n 100n {T:.6e})
VRST rst 0 PWL(0 1.8 30n 1.8 31n 0)
X1 q dclk rst cic_a fir_a cic_v fir_v ovr CIC_FIR_COSIM
.control
tran 5n {tstop:.6e}
wrdata cosim_out.txt v(fir_v) v(fir_a) v(ovr) v(cic_a)
.endc
.end
"""
    with open(os.path.join(work, "verify.cir"), "w") as f:
        f.write(deck)
    r = subprocess.run(["ngspice", "-b", "verify.cir"], cwd=work, capture_output=True, text=True)
    if "ERROR" in r.stdout + r.stderr or "failed" in (r.stdout + r.stderr).lower():
        print(r.stdout[-2000:], r.stderr[-2000:])
    a = np.loadtxt(os.path.join(work, "cosim_out.txt"))
    t, fv, fa, ovr = a[:, 0], a[:, 1], a[:, 3], a[:, 5]
    rise = np.where((fv[1:] > 0.5) & (fv[:-1] <= 0.5))[0] + 1
    vals = []
    for i in rise:
        j = np.searchsorted(t, t[i] + 100e-9)       # value is stable during the strobe
        vals.append(int(round(fa[j] / VREF_D * FULL)))
    n = min(len(vals), len(gold))
    errs = [(k, vals[k], gold[k]) for k in range(n) if vals[k] != gold[k]]
    ok = len(vals) == len(gold) and not errs and ovr.max() < 0.5
    print(f"FIR outputs {len(vals)} (golden {len(gold)}), mismatches {len(errs)}, overrun max {ovr.max():.2f} V")
    for e in errs[:5]:
        print("  output %d: cosim %d golden %d" % e)
    print("COSIM PASS" if ok else "COSIM FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
