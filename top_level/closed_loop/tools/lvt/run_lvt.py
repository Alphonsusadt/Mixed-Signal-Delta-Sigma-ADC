#!/usr/bin/env python3
"""Closed-loop run with a low-Vt PMOS input pair in both OTAs.

Builds build/spice_lvt/ from spice/: identical copies, except that the input pair XM1/XM2 of
stage1_core.spice and stage2_core.spice uses sky130_fd_pr__pfet_01v8_lvt instead of
sky130_fd_pr__pfet_01v8 (same W=240, L=0.6, nothing else changed). Exactly 4 lines must change,
otherwise the script stops. Then calls run_closed_loop_f1.py with all arguments passed through.

Example (FS, -40 C, 1.62 V, tracking bias from results/pvt_lvt/bias_track.json):
  python3 tools/lvt/run_lvt.py --run --name f9_lvt_fs_m40c_1v62_n4096 --corner fs --temp=-40 --vdd 1.62 \
      --vbias1 0.6569057 --vbias2 0.6569057 --vcs1 0.6405129 --vcs2 0.6405129 \
      --vcms1 0.6747523 --vcms2 0.6747523 --vbz 1.62 \
      --phi-source block6 --b6-bias res --clk-source phi2b-chain --clk-chain 2 \
      --cycles 4112 --reset-us 5 --amp-mv 300 --bin 13 --osr 80 --model --save-min

The f9 decks in results/ were run from an identical copy under top_level/xschem/sim_out/ (not in git);
their .include paths point there.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(CL, "spice")
DST = os.path.join(CL, "build", "spice_lvt")
PAT = re.compile(r"^(XM[12] .*)sky130_fd_pr__pfet_01v8( .*)$")


def build():
    os.makedirs(DST, exist_ok=True)
    changed = 0
    for name in sorted(os.listdir(SRC)):
        if not name.endswith(".spice"):
            continue
        lines = open(os.path.join(SRC, name)).read().split("\n")
        if name in ("stage1_core.spice", "stage2_core.spice"):
            for i, ln in enumerate(lines):
                m = PAT.match(ln)
                if m:
                    lines[i] = m.group(1) + "sky130_fd_pr__pfet_01v8_lvt" + m.group(2)
                    changed += 1
        open(os.path.join(DST, name), "w", newline="\n").write("\n".join(lines))
    if changed != 4:
        sys.exit(f"expected 4 changed lines (XM1/XM2 in two stages), got {changed}")
    return DST


def main():
    sys.path.insert(0, CL)
    import run_closed_loop_f1 as r
    r.SPICE_DIR = build()
    sys.argv = ["run_closed_loop_f1.py"] + sys.argv[1:]
    r.main()


if __name__ == "__main__":
    main()
