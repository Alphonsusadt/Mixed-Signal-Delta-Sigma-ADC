#!/usr/bin/env python3
"""DC check of the CMFB_OUT reference currents (icm1, icm2) that BIASGEN v4 delivers, at the 8 PVT corners.

Circuit: the closed-loop deck of flow chip (tools/seg/segrun.py), i.e. the Xschem netlist of
top_level/xschem/SD_TOP_CHIP.sch with its test bench (IREF 1 uA into pin iref, env IREF).
Changes for this check only: a 0 V source in series with each of icm1 / icm2 at the BIASGEN instance
(current meter), and the transient .control block replaced by an operating point (t = 0: reset on).
Reported per corner: icm1 / icm2 (target 10 uA = 10 x IREF), v(icm1/2) (gate of the CMFB_OUT diode XNB),
headroom of the PMOS mirror outputs MP4 / MP5 (|vds| - |vdsat|), the integrator output common mode
(target VCM) and v(iref).
Usage (inside IIC-OSIC-TOOLS, bash -ic):  python3 top_level/bias/cmout_dc.py
Writes top_level/bias/sim_out/cmout_dc/<corner>/ (deck, log) and sim_out/cmout_dc/summary.json.
Status: SIMULATED_NOT_FINAL_PASS.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(HERE)
OUT = os.path.join(HERE, "sim_out", "cmout_dc")
sys.path.insert(0, os.path.join(TL, "closed_loop", "tools", "seg"))
import segrun  # noqa: E402

CORNERS = [("tt", 27, 1.8), ("fs", -40, 1.62), ("ss", -40, 1.62), ("ss", 125, 1.62), ("ff", -40, 1.98),
           ("ff", 125, 1.98), ("sf", 125, 1.98), ("fs", 125, 1.98)]
DRV = ["--phi-source", "block6", "--b6-bias", "iref", "--clk-source", "phi2b-chain", "--clk-chain", "2",
       "--cycles", "80", "--reset-us", "5", "--amp-mv", "300", "--bin", "13", "--osr", "80", "--save-min"]
MOS = "@m.xbg.xmp{k}.msky130_fd_pr__pfet_01v8[{p}]"
VECS = (["vam1#branch", "vam2#branch", "v(icm1)", "v(icm2)", "v(iref)", "v(vdd)", "v(vcm)", "v(o1_p)", "v(o1_n)",
         "v(o2_p)", "v(o2_n)"] + [MOS.format(k=k, p=p) for k in (4, 5) for p in ("vds", "vdsat")])


def op_deck(deck):
    lines = deck.splitlines()
    k = [i for i, ln in enumerate(lines) if ln.startswith("XBG ")]
    if len(k) != 1:
        raise RuntimeError("BIASGEN instance XBG not found once")
    t = lines[k[0]].split()
    if t[8:10] != ["icm1", "icm2"]:
        raise RuntimeError(f"unexpected XBG pins: {lines[k[0]]}")
    t[8:10] = ["icm1_am", "icm2_am"]
    lines[k[0]] = " ".join(t) + "\nVAM1 icm1_am icm1 0\nVAM2 icm2_am icm2 0"
    text = "\n".join(lines) + "\n"
    # the transient deck saves only a few node voltages; the operating point needs all of them
    text, n = re.subn(r"^\.save .*$", ".save all", text, flags=re.M)
    if n < 1:
        raise RuntimeError(".save line not found")
    ctl =".control\nop\n" + "".join(f"print {v}\n" for v in VECS) + ".endc\n"
    text, n = re.subn(r"^\.control\n.*?^\.endc\n", ctl, text, flags=re.M | re.S)
    if n != 1:
        raise RuntimeError(".control block not found once")
    return text


def parse(log):
    res = {}
    for v in VECS:
        m = re.search(r"^" + re.escape(v) + r"\s*=\s*([-+0-9.eE]+)", log, re.M | re.I)
        res[v] = float(m.group(1)) if m else None
    return res


def main():
    r = segrun.load_flow("chip")
    rows = {}
    for c, temp, vdd in CORNERS:
        name = f"{c}_{temp}c_{vdd:.2f}".replace("-", "m").replace(".", "v")
        cfg = r.make_parser().parse_args(DRV + ["--corner", c, f"--temp={temp}", "--vdd", str(vdd), "--vbz", str(vdd)])
        deck, _ = r.build_deck(cfg)
        d = os.path.join(OUT, name)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "deck.spice"), "w").write(op_deck(deck))
        p = subprocess.run(["ngspice", "-b", "deck.spice"], cwd=d, capture_output=True, text=True)
        log = p.stdout + p.stderr
        open(os.path.join(d, "ngspice.log"), "w").write(log)
        rows[name] = parse(log)
        x = rows[name]
        hr = [None if x[MOS.format(k=k, p="vds")] is None else
              abs(x[MOS.format(k=k, p="vds")]) - abs(x[MOS.format(k=k, p="vdsat")]) for k in (4, 5)]
        x["headroom_mp4"], x["headroom_mp5"] = hr
        f = (lambda v, s=1, fmt="{:.3f}": "n/a" if v is None else fmt.format(v * s))
        cm1 = None if x["v(o1_p)"] is None else (x["v(o1_p)"] + x["v(o1_n)"]) / 2
        cm2 = None if x["v(o2_p)"] is None else (x["v(o2_p)"] + x["v(o2_n)"]) / 2
        print(f"{name:16s} icm1 {f(x['vam1#branch'], 1e6)} uA  icm2 {f(x['vam2#branch'], 1e6)} uA  "
              f"v(icm) {f(x['v(icm1)'])}  headroom MP4/5 {f(hr[0])}/{f(hr[1])} V  "
              f"o1cm {f(cm1)} o2cm {f(cm2)} vcm {f(x['v(vcm)'])}  v(iref) {f(x['v(iref)'])}", flush=True)
    json.dump(rows, open(os.path.join(OUT, "summary.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
