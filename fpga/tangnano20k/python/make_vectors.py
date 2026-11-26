#!/usr/bin/env python3
"""Test vectors for the FPGA stage-1 demo (fpga_top.v): ROM bitstream and golden CIC+FIR output.

Source: the transistor-level bitstream of closed-loop run f6 (SPICE), first 4096 bits.
Golden: the bit-exact models of Block 7 (cic_ref.cic_bitexact) and Block 8 (same MAC order and
rounding as fir_comp.v), both started from reset, exactly as the RTL chain runs after reset.
The FIR coefficients are read from blocks/08_Digital_FIR/rtl/fir_coefs.vh, the file the RTL
includes, so the golden data cannot use different coefficients from the hardware.

Writes data/bitstream.mem (one 0/1 per line), data/golden.mem (21-bit hex per line),
data/golden.txt (decimal) and prints a summary.
Status: SIMULATED_NOT_FINAL_PASS (vectors only; hardware result is reported separately).
"""
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "blocks/07_Digital_CIC/python"))
from cic_ref import cic_bitexact  # noqa: E402

BS = ROOT / "top_level/closed_loop/results/closed_loop/f6_sine300_b6res_n4096/bitstream.txt"
VH = ROOT / "blocks/08_Digital_FIR/rtl/fir_coefs.vh"
NBITS, R, NCIC, W_CIC = 4096, 80, 3, 20
F, W_OUT = 16, 21


def read_coefs(path):
    q = {}
    for line in path.read_text().splitlines():
        m = re.match(r"\s*(\d+): coef = (-?)\d+'sd(\d+);", line)
        if m:
            q[int(m.group(1))] = (-1 if m.group(2) else 1) * int(m.group(3))
    return [q[k] for k in range(len(q))]


def fir_bitexact(x, q, f_bits):
    hist = [0] * len(q)
    out = []
    for v in x:
        hist = [int(v)] + hist[:-1]
        acc = sum(int(c) * h for c, h in zip(q, hist))
        out.append((acc + (1 << (f_bits - 1))) >> f_bits)
    return out


def main():
    bits = (np.loadtxt(BS)[:NBITS] > 0).astype(int)
    if bits.size != NBITS:
        sys.exit(f"need {NBITS} bits, got {bits.size}")
    q = read_coefs(VH)
    cic = cic_bitexact(bits, NCIC, R, W_CIC)
    y = fir_bitexact(cic, q, F)
    lim = 1 << (W_OUT - 1)
    if max(abs(v) for v in y) >= lim:
        sys.exit("golden output does not fit W_OUT bits")
    data = HERE.parent / "data"
    data.mkdir(exist_ok=True)
    (data / "bitstream.mem").write_text("\n".join(str(b) for b in bits) + "\n")
    (data / "golden.mem").write_text("\n".join(f"{v & ((1 << W_OUT) - 1):06x}" for v in y) + "\n")
    (data / "golden.txt").write_text("\n".join(str(v) for v in y) + "\n")
    print(f"{NBITS} bits from {BS.relative_to(ROOT)}, ones density {bits.mean():.4f}")
    print(f"{len(q)} FIR taps from {VH.relative_to(ROOT)}, sum {sum(q)} (= 2^{F}: {sum(q) == 1 << F})")
    print(f"{len(cic)} CIC outputs, {len(y)} FIR outputs, range {min(y)} .. {max(y)} (full scale {R ** NCIC})")
    print(f"written: {data / 'bitstream.mem'}, {data / 'golden.mem'}")


if __name__ == "__main__":
    main()
