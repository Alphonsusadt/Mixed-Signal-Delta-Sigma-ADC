#!/usr/bin/env python3
"""Closed-loop run with MIM capacitors (sky130_fd_pr__cap_mim_m3_1) instead of ideal capacitors.

Builds build/spice_mim/ from build/spice_lvt/ (low-Vt input pair, see tools/lvt/run_lvt.py) and
replaces the 18 ideal signal capacitors:
  CS  (1 pF, stage 1 and 2 input sampling)  -> 2 units of 0.5 pF, bottom plate on the input side
  CD  (1 pF, DAC sampling, fb_sampler)      -> 2 units, bottom plate on the DAC side
  CF  (2 pF, integrating)                   -> 4 units, bottom plate on the OTA output
  C1..C4 (0.1 pF, SC CMFB of both OTAs)     -> 1 small unit, bottom plate away from the CMFB node
CL (200 fF) stays ideal: it is a load model, not a physical capacitor.

MIM model (measured with an AC run, TT): 2.00 fF/um2 + 0.152 fF/um perimeter.
  unit 0.5 pF: W = L = 15.65 um;  0.1 pF: W = L = 6.92 um.
Terminal c0 = top plate (capm), c1 = bottom plate (met3, series resistance side).
The PDK model has no bottom-plate capacitance to substrate. It is added as an ideal capacitor,
CBP_FRAC of the capacitor value (default 0.02) from the bottom-plate node to ground; the Magic
tech file gives met3-substrate 10-16 aF/um2 + about 40 aF/um, i.e. about 1.4 % for one 0.5 pF unit.
To be replaced by extracted values after layout.
The --cd1/--cd2 arguments of the driver are therefore fixed at 1 pF (the script stops otherwise).

Usage: like run_lvt.py, all arguments are passed to run_closed_loop_f1.py.
Status: SIMULATED_NOT_FINAL_PASS.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(os.path.dirname(HERE))
DST = os.path.join(CL, "build", "spice_mim")
sys.path.insert(0, os.path.join(CL, "tools", "lvt"))
import run_lvt  # noqa: E402

MIM = "sky130_fd_pr__cap_mim_m3_1"
U_BIG, C_BIG = 15.65, 0.5e-12
U_SMALL, C_SMALL = 6.92, 0.1e-12
CBP_FRAC = float(os.environ.get("CBP_FRAC", "0.02"))

# (file, ideal line regex) -> (top node, bottom node, number of units, unit size, unit value)
# The regex groups are the two nodes in the order of the original line.
RULES = {
    "stage1_core.spice": [
        (r"^(CS[pn]) (a_[pn]) (b_[pn]) 1p$", "bt", 2, U_BIG, C_BIG),
        (r"^(CF[pn]) (sum_[pn]) (out_[pn]) 2p$", "tb", 4, U_BIG, C_BIG),
        (r"^(C1) (net1) (net2) 0\.1p$", "tb", 1, U_SMALL, C_SMALL),
        (r"^(C[23]) (CMFB) (Vo1_[PN]) 0\.1p$", "tb", 1, U_SMALL, C_SMALL),
        (r"^(C4) (net3) (net4) 0\.1p$", "tb", 1, U_SMALL, C_SMALL),
    ],
    "stage2_core.spice": [
        (r"^(CS[PN]) (a2_[pn]) (b2_[pn]) 1p$", "bt", 2, U_BIG, C_BIG),
        (r"^(CF[PN]) (sum2_[pn]) (out2_[pn]) 2p$", "tb", 4, U_BIG, C_BIG),
        (r"^(C1) (net1) (net2) 0\.1p$", "tb", 1, U_SMALL, C_SMALL),
        (r"^(C[23]) (CMFB) (Vo1_[PN]) 0\.1p$", "tb", 1, U_SMALL, C_SMALL),
        (r"^(C4) (net3) (net4) 0\.1p$", "tb", 1, U_SMALL, C_SMALL),
    ],
    "fb_sampler.spice": [
        (r"^(CD) (a) (b) \{CD[12]\}$", "bt", 2, U_BIG, C_BIG),
    ],
}
EXPECTED = 18


def mim_lines(name, n1, n2, order, n, u, cu, gnd):
    top, bot = (n1, n2) if order == "tb" else (n2, n1)
    return [f"X{name} {top} {bot} {MIM} W={u} L={u} MF={n} m={n}",
            f"CBP_{name} {bot} {gnd} {CBP_FRAC * n * cu:.4g}"]


def build():
    src = run_lvt.build()
    os.makedirs(DST, exist_ok=True)
    changed = 0
    for fname in sorted(os.listdir(src)):
        if not fname.endswith(".spice"):
            continue
        lines = open(os.path.join(src, fname)).read().split("\n")
        out, subckt_gnd = [], "0"
        for ln in lines:
            s = ln.strip()
            if s.lower().startswith(".subckt"):
                pins = s.split()[2:]
                subckt_gnd = "GND" if "GND" in pins else ("gnd" if "gnd" in pins else "0")
            hit = None
            for pat, order, n, u, cu in RULES.get(fname, []):
                m = re.match(pat, s)
                if m:
                    hit = (m, order, n, u, cu)
                    break
            if hit is None:
                out.append(ln)
                continue
            m, order, n, u, cu = hit
            out += mim_lines(m.group(1), m.group(2), m.group(3), order, n, u, cu, subckt_gnd)
            changed += 1
        open(os.path.join(DST, fname), "w", newline="\n").write("\n".join(out))
    if changed != EXPECTED:
        sys.exit(f"expected {EXPECTED} replaced capacitors, got {changed}")
    return DST


def check_cd(argv):
    for opt in ("--cd1", "--cd2"):
        if opt in argv and argv[argv.index(opt) + 1] != "1p":
            sys.exit(f"{opt} must be 1p with MIM capacitors (fixed 2 units)")


def main():
    check_cd(sys.argv[1:])
    sys.path.insert(0, CL)
    import run_closed_loop_f1 as r
    r.SPICE_DIR = build()
    sys.argv = ["run_closed_loop_f1.py"] + sys.argv[1:]
    r.main()


if __name__ == "__main__":
    main()
