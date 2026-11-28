#!/usr/bin/env python3
"""Closed-loop run with the real bias generator (biasgen.spice) instead of the ideal bias sources.

Same driver and netlists as the f9 runs (run_closed_loop_f1.py through tools/lvt/run_lvt.py,
low-Vt input pair). After the deck is built, the six ideal sources VBIAS1/2, VCS1/2, VCMS1/2 are
replaced by one BIASGEN instance fed by an ideal IREF, its outputs tied to both stages, with a
decoupling capacitor on each bias line. VBZ stays = VDD.
The --vbias*/--vcs*/--vcms* arguments are therefore ignored.

Block 6 bias:
  --b6-bias iref  the B6IREF block of the driver (ideal current into the 8-unit diode) is removed
                  and vbn_b6/vbp_b6 come from the Block 6 branch of BIASGEN v3 (biasgen.spice)
  otherwise       BIASGEN v2 (biasgen_v2.spice, no Block 6 branch) as in the f12 runs, and the
                  driver's own Block 6 bias (res / ideal) stays
Decoupling: ideal capacitors CDEC (f11/f12), or, when MIM_DECAP is set (flow biasgen_mimdec of
tools/seg/segrun.py, or env MIM_DECAP=1), MIM units of 0.5 pF (sky130_fd_pr__cap_mim_m3_1,
W = L = 15.65 um as tools/mim/run_mim.py) with the top plate on the bias line and the bottom
plate on gnd (vdd for vcs), plus the ideal bottom-plate parasitic CBP_FRAC to ground.
Extra arguments: IREF env (default 1e-6), CDEC env (bias decoupling, default 2p).
All other arguments are passed to run_closed_loop_f1.py unchanged.
Status: SIMULATED_NOT_FINAL_PASS.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.join(os.path.dirname(HERE), "closed_loop")
sys.path.insert(0, os.path.join(CL, "tools", "lvt"))
sys.path.insert(0, CL)
import run_lvt                      # noqa: E402
import run_closed_loop_f1 as r      # noqa: E402

IREF = os.environ.get("IREF", "1e-6")
CDEC = os.environ.get("CDEC", "2p")
MIM_DECAP = os.environ.get("MIM_DECAP", "0") == "1"
CBP_FRAC = float(os.environ.get("CBP_FRAC", "0.02"))
MIM, U_BIG, C_BIG = "sky130_fd_pr__cap_mim_m3_1", 15.65, 0.5e-12
NAMES = ("VBIAS1", "VBIAS2", "VCS1", "VCS2", "VCMS1", "VCMS2")
B6IREF = re.compile(r"^\* B6IREF begin.*?^\* B6IREF end\n", re.M | re.S)

_orig_build = r.build_deck


def _val(s):
    m = re.fullmatch(r"([0-9.eE+-]+)([fpnu]?)", s.strip())
    return float(m.group(1)) * {"": 1, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6}[m.group(2)]


def decap(name, top, bot):
    if not MIM_DECAP:
        return f"{name} {top} {bot} {CDEC}\n"
    n = round(_val(CDEC) / C_BIG)
    if n < 1 or abs(n * C_BIG - _val(CDEC)) > 1e-15:
        raise RuntimeError(f"CDEC {CDEC} is not a multiple of 0.5 pF")
    line = f"X{name} {top} {bot} {MIM} W={U_BIG} L={U_BIG} MF={n} m={n}\n"
    if bot != "0":                          # bottom plate on gnd: its parasitic is shorted
        line += f"CBP_{name} {bot} 0 {CBP_FRAC * n * C_BIG:.4g}\n"
    return line


def build_deck(cfg):
    text, names = _orig_build(cfg)          # run_closed_loop_f1.build_deck returns (deck, names)
    for n in NAMES:
        pat = re.compile(rf"^{n} \S+ 0 \S+\n", re.M)
        if len(pat.findall(text)) != 1:
            raise RuntimeError(f"ideal source {n} not found exactly once")
        text = pat.sub("", text)
    nb6 = len(B6IREF.findall(text))
    if nb6 > 1:
        raise RuntimeError("B6IREF block found more than once")
    if nb6:
        text = B6IREF.sub("* Block 6 bias vbn_b6/vbp_b6 from BIASGEN v3 (see bias generator block)\n", text)
        inc, inst = "biasgen.spice", "XBG vdd nref vbias_g vcms_g vcs_g vbn_b6 vbp_b6 0 BIASGEN"
    else:
        inc, inst = "biasgen_v2.spice", "XBG vdd nref vbias_g vcms_g vcs_g 0 BIASGEN_V2"
    block = (f"* ---- bias generator (replaces the ideal VBIAS/VCS/VCMS sources) ----\n"
             f".include {os.path.join(HERE, inc)}\n"
             f"IREF vdd nref {IREF}\n{inst}\n"
             "VTB1 vbias1 vbias_g 0\nVTB2 vbias2 vbias_g 0\nVTS1 vcs1 vcs_g 0\n"
             "VTS2 vcs2 vcs_g 0\nVTM1 vcms1 vcms_g 0\nVTM2 vcms2 vcms_g 0\n"
             + decap("CDB", "vbias_g", "0") + decap("CDS", "vcs_g", "vdd") + decap("CDM", "vcms_g", "0"))
    anchor = "VBZL vbz_l 0"
    if text.count(anchor) != 1:
        raise RuntimeError("VBZL anchor not found")
    text = text.replace(anchor, block + anchor)
    return text, names


def main():
    r.SPICE_DIR = run_lvt.build()
    r.build_deck = build_deck
    sys.argv = ["run_closed_loop_f1.py"] + sys.argv[1:]
    r.main()


if __name__ == "__main__":
    main()
