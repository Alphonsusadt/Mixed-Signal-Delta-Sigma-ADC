#!/usr/bin/env python3
"""Closed-loop run with the real bias generator (biasgen.spice) instead of the ideal bias sources.

Same driver and netlists as the f9 runs (run_closed_loop_f1.py through tools/lvt/run_lvt.py,
low-Vt input pair). After the deck is built, the six ideal sources VBIAS1/2, VCS1/2, VCMS1/2 are
replaced by one BIASGEN instance fed by an ideal IREF, its outputs tied to both stages, with a
decoupling capacitor on each bias line (ideal for now, MIM later). VBZ stays = VDD.
The --vbias*/--vcs*/--vcms* arguments are therefore ignored. Extra arguments:
  IREF env (default 1e-6), CDEC env (bias decoupling, default 2p).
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
NAMES = ("VBIAS1", "VBIAS2", "VCS1", "VCS2", "VCMS1", "VCMS2")

_orig_build = r.build_deck


def build_deck(cfg):
    text, names = _orig_build(cfg)          # run_closed_loop_f1.build_deck returns (deck, names)
    for n in NAMES:
        pat = re.compile(rf"^{n} \S+ 0 \S+\n", re.M)
        if len(pat.findall(text)) != 1:
            raise RuntimeError(f"ideal source {n} not found exactly once")
        text = pat.sub("", text)
    block = f"""* ---- bias generator (replaces the ideal VBIAS/VCS/VCMS sources) ----
.include {os.path.join(HERE, 'biasgen.spice')}
IREF vdd nref {IREF}
XBG vdd nref vbias_g vcms_g vcs_g 0 BIASGEN
VTB1 vbias1 vbias_g 0
VTB2 vbias2 vbias_g 0
VTS1 vcs1 vcs_g 0
VTS2 vcs2 vcs_g 0
VTM1 vcms1 vcms_g 0
VTM2 vcms2 vcms_g 0
CDB vbias_g 0 {CDEC}
CDS vcs_g vdd {CDEC}
CDM vcms_g 0 {CDEC}
"""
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
