#!/usr/bin/env python3
"""Block 6 (NONOV) test decks with different bias generators, for tools/mc_block6.py and pvt_block6.py.

Base deck: blocks/06_Clock_gen/sim/out/netlist/tb_6D_realload_vbn0p70.spice (ideal VBNSRC/VBPSRC).
The two ideal sources are replaced by one of:
  res      the present generator: RB1 (1.247933 MOhm, tc1/tc2 of xhigh_po) into nfet diode
           W0.5 L1, nfet mirror W0.5 L1, pfet diode W1 L1 (as run_closed_loop_f1 --b6-bias res)
  res16    same, every generator device m=K mult=K and R/K: same current density, so the same
           nominal VBN/VBP, but the mismatch of the generator is averaged over K units
  biasgen  the real BIASGEN v3 (biasgen.spice) fed by an ideal IREF of 1 uA: Block 6 branch of
           28 pfet units (IREF/4 each) into the 8-unit diode, the OTA bias outputs unloaded
  iref16   no resistor: a constant current K*I0 (from the IREF mirror of the bias generator,
           ideal here) into the same K-unit nfet diode, mirrored into the K-unit pfet diode
I0 = 0.885 uA is the TT current of the resistor generator, so all variants give VBN = 0.70 V at TT.
Writes <out>/tb6_<variant>.spice. Status: SIMULATED_NOT_FINAL_PASS (test decks only).
"""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "blocks/06_Clock_gen/sim/out/netlist/tb_6D_realload_vbn0p70.spice"
R0, I0 = 1.247933e6, 0.885e-6
PN = "nf=1 ad=0.145 as=0.145 pd=1.58 ps=1.58 nrd=0.58 nrs=0.58 sa=0 sb=0 sd=0"
PP = "nf=1 ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.29 nrs=0.29 sa=0 sb=0 sd=0"


def body(variant, k):
    if variant == "res":
        k, ref = 1, f"RB1 VDD VBN {R0:.6e} tc1=-1.47e-3 tc2=2.7e-6"
    elif variant == "res16":
        ref = f"RB1 VDD VBN {R0 / k:.6e} tc1=-1.47e-3 tc2=2.7e-6"
    elif variant == "biasgen":
        return ["* Block 6 bias from BIASGEN v3 (vbn_b6/vbp_b6 branch, 28 x IREF/4 into 8 units), b6_bias_decks.py",
                f".include {ROOT / 'top_level/bias/biasgen.spice'}",
                "IREF VDD nref 1e-6",
                "XBG VDD nref vbias_g vcms_g vcs_g VBN VBP 0 BIASGEN"]
    elif variant.startswith("iref"):
        k = int(variant[4:]); ref = f"IB1 VDD VBN {k * I0:.6e}"
    else:
        raise SystemExit(f"unknown variant {variant}")
    return [f"* Block 6 bias, variant {variant} (K = {k}), b6_bias_decks.py",
            ref,
            f"XBN1 VBN VBN 0 0 sky130_fd_pr__nfet_01v8 L=1 W=0.5 {PN} m={k} mult={k}",
            f"XBN2 VBP VBN 0 0 sky130_fd_pr__nfet_01v8 L=1 W=0.5 {PN} m={k} mult={k}",
            f"XBP1 VBP VBP VDD VDD sky130_fd_pr__pfet_01v8 L=1 W=1 {PP} m={k} mult={k}"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "sim_out" / "b6"))
    ap.add_argument("--k", type=int, default=16)
    ap.add_argument("variants", nargs="*", default=["res", "res16", "iref16"])
    a = ap.parse_args()
    lines = BASE.read_text().splitlines()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for v in a.variants:
        new, n = [], 0
        for l in lines:
            if re.match(r"^\s*vbnsrc\s", l, re.I):
                n += 1
                continue
            if re.match(r"^\s*vbpsrc\s", l, re.I):
                n += 1
                new += body(v, a.k)
                continue
            new.append(l)
        if n != 2:
            raise SystemExit("VBNSRC/VBPSRC not found exactly once each")
        p = out / f"tb6_{v}.spice"
        p.write_text("\n".join(new) + "\n")
        print("wrote", p)


if __name__ == "__main__":
    main()
