#!/usr/bin/env python3
"""Tracking bias per corner (ideal sources, same method as the f7 corner study).

Diode-connected replicas of M3 (VBIAS), M11 (VCMS) and M13 (VCS) are swept with ngspice at each
corner; the voltage that gives the TT/27 C/1.8 V nominal current is taken. VBZ = VDD.
Writes results/pvt_lvt/bias_track.json. Status: SIMULATED_NOT_FINAL_PASS (ideal bias, not a generator)."""
import subprocess, os, sys, json
import numpy as np
LIB = "/foss/pdks/sky130A/libs.tech/combined/sky130.lib.spice"
NOM = dict(vbias=0.58, vcms=0.60354572, vcs=0.925908120449107)

def sweep(corner, temp, vdd, tag):
    d = f"/tmp/bt_{tag}"; os.makedirs(d, exist_ok=True)
    deck = f"""* replica sweep
.lib {LIB} {corner}
.option scale=1e-6
.temp {temp}
VB nb 0 0.5
XN3 nb nb 0 0 sky130_fd_pr__nfet_01v8 L=2 W=8 nf=1 mult=1
VC nc 0 0.5
XN11 nc nc 0 0 sky130_fd_pr__nfet_01v8 L=1 W=80 nf=1 mult=1
VDDP vdd 0 {vdd}
VP np 0 0.9
XP13 np np vdd vdd sky130_fd_pr__pfet_01v8 L=1.2 W=480 nf=1 mult=1
.control
dc VB 0.2 1.2 0.0005
wrdata {d}/b.dat -i(VB)
dc VC 0.2 1.2 0.0005
wrdata {d}/c.dat -i(VC)
dc VP 0.0 {vdd} 0.0005
wrdata {d}/p.dat i(VP)
.endc
.end
"""
    open(f"{d}/d.spice", "w").write(deck)
    subprocess.run(["ngspice", "-b", f"{d}/d.spice"], capture_output=True)
    r = {}
    for k in "bcp":
        a = np.loadtxt(f"{d}/{k}.dat"); r[k] = (a[:, 0], a[:, 1])
    return r

def solve(v, i, target):
    o = np.argsort(i); return float(np.interp(target, i[o], v[o]))

tt = sweep("tt", 27, 1.8, "tt")
inom = dict(b=np.interp(NOM["vbias"], *tt["b"]), c=np.interp(NOM["vcms"], *tt["c"]),
            p=np.interp(NOM["vcs"], *tt["p"]))
print("nominal currents (uA):", {k: round(v*1e6, 3) for k, v in inom.items()})
out = {}
for tag, corner, temp, vdd in [("tt_27_180","tt",27,1.8),("ss_m40_162","ss",-40,1.62),("ss_125_162","ss",125,1.62),
                               ("ff_m40_198","ff",-40,1.98),("ff_125_198","ff",125,1.98),("sf_125_198","sf",125,1.98),
                               ("fs_125_198","fs",125,1.98),("fs_m40_162","fs",-40,1.62),("sf_m40_162","sf",-40,1.62)]:
    s = sweep(corner, temp, vdd, tag)
    out[tag] = dict(corner=corner, temp=temp, vdd=vdd, vbias=solve(*s["b"], inom["b"]),
                    vcms=solve(*s["c"], inom["c"]), vcs=solve(*s["p"], inom["p"]), vbz=vdd)
    print(tag, {k: (round(v, 7) if isinstance(v, float) else v) for k, v in out[tag].items()})
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "results", "pvt_lvt")
os.makedirs(OUT, exist_ok=True)
json.dump(out, open(os.path.join(OUT, "bias_track.json"), "w"), indent=1)
