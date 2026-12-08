#!/usr/bin/env python3
"""Task 6: characterization of the stage-1 OTA (low-Vt input pair) at the PVT corners of f13.

DUT: subckt S1_OTA_CMFB from top_level/closed_loop/build/spice_mim/stage1_core.spice (the netlist the
closed loop runs: pfet_01v8_lvt input pair W240 L0.6, Miller capacitors as MIM), with its continuous
output CMFB S1_CMFB_OUT_V1 on the outputs, as inside STAGE1.
Bias: BIASGEN v3 (top_level/bias/biasgen.spice) fed by an ideal IREF of 1 uA, VBZ = VDD (as f13).
The switched-capacitor CMFB of the first stage (S1_CMFB) is replaced by its DC equilibrium, a
continuous source  vcmfb = vcs + (vo1_a + vo1_b)/2 - vcms  (C1 = C2 = C3 = C4, so the SC loop settles
where the tail gate equals vcs shifted by the first-stage CM error).
Load: CLOAD per output to ground (default 1 pF, about CL 200 fF + CF in series with CS + Cin).
Input CM 0.9 V (the integrator virtual ground is reset to VCM).

Deck A (DC servo through a 1 GH inductor on the positive input, 1 F to ground):
  op   -> input offset needed for Vout_diff = 0 (systematic offset), supply current
  ac   -> differential gain A(f) = -(Vout_p - Vout_n)/Vid (the OTA inverts from in_p to out_p),
          DC gain, unity-gain frequency, phase margin; also loop gain beta*A with beta = CF/(CF+CS+Cin)
Deck C (closed loop as the integrator, CS 1 pF, CF 2 pF, CL 200 fF): 0.6 V differential input
  step -> slew rate (max dVod/dt, worse of up/down) and settling time to 0.1 % of the 0.3 V output
  step (compare with the phase width, about 110 ns).
Deck B (servo removed, offset applied): dc sweep of Vid -> output swing = range of Vout_diff where
  the incremental gain is above half its maximum.
Writes top_level/ota/sim_out/<corner>/ and top_level/ota/results/ota_char.json, prints a table.
Run inside the container: python3 top_level/ota/ota_char.py   (env JOBS, CLOAD)
Status: SIMULATED_NOT_FINAL_PASS (pre-layout, continuous CMFB equivalent, nominal devices).
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CORE = os.path.join(ROOT, "top_level/closed_loop/build/spice_mim/stage1_core.spice")
BIASGEN = os.path.join(ROOT, "top_level/bias/biasgen.spice")
LIB = "/foss/pdks/sky130A/libs.tech/combined/sky130.lib.spice"
CLOAD = float(os.environ.get("CLOAD", "1e-12"))
BETA = 2.0 / (2.0 + 1.0 + 0.3)        # CF / (CF + CS + Cin); Cin of the W240 L0.6 pair about 0.3 pF
STEP = 0.1                            # differential input step for the slew test (V)
CORNERS = [("tt", 27, 1.8), ("fs", -40, 1.62), ("ss", -40, 1.62), ("ss", 125, 1.62),
           ("ff", -40, 1.98), ("ff", 125, 1.98), ("sf", 125, 1.98), ("fs", 125, 1.98)]


def name(c, t, v):
    return f"{c}_{'m' if t < 0 else ''}{abs(t)}c_{str(v).replace('.', 'v')}"


def common(c, t, v, cload=CLOAD):
    return f"""* OTA characterization (ota_char.py), corner {c} {t} C {v} V
.option scale=1e-6
.option reltol=1e-5 vntol=1e-8 abstol=1e-13
.temp {t}
.lib {LIB} {c}
.include {CORE}
.include {BIASGEN}
VDD vdd 0 {v}
VCM vcm 0 0.9
IREF vdd nref 1e-6
XBG vdd nref vbias vcms vcs vbn_b6 vbp_b6 0 BIASGEN
BCMFB vcmfb 0 v = v(vcs) + (v(vo1a) + v(vo1b)) / 2 - v(vcms)
XOTA vdd vcmfb vdd vdd inp inn vo1b vo1a outp outn vbias 0 S1_OTA_CMFB
XCMOUT vdd 0 outp outn vcm S1_CMFB_OUT_V1
CLP outp 0 {cload}
CLN outn 0 {cload}
"""


def deck_a(c, t, v):
    return common(c, t, v) + f"""VIN inn 0 DC 0.9 AC -0.5
BSV xs 0 v = 0.9 + (v(outp) - v(outn))
LSV xs x 1e9
CSV x 0 1
VIP inp x DC 0 AC 0.5
.control
op
let vos = v(x) - 0.9
let idd = -i(VDD)
print vos idd v(outp) v(outn) v(vo1a) v(vo1b) v(vcmfb) v(vbias) v(vcs) v(vcms)
echo "OP $&vos $&idd" > op.txt
ac dec 40 10 1e9
let a = -(v(outp) - v(outn))
wrdata ac.txt vdb(a) vp(a)
.endc
.end
"""


def deck_b(c, t, v, vos):
    return common(c, t, v) + f"""VIN inn 0 DC 0.9
VIP inp xb DC 0
VOS xb 0 {0.9 + vos:.9f}
.control
dc VIP -0.03 0.03 0.0001
let vod = v(outp) - v(outn)
wrdata dc.txt vod
.endc
.end
"""


def deck_c(c, t, v):
    """Closed loop as the integrator during phi2: CS = 1 pF from the step source, CF = 2 pF
    feedback, CL = 200 fF, differential input step 0.6 V (largest DAC step) -> output step 0.3 V."""
    return common(c, t, v, 200e-15) + f"""VSP srcp 0 PULSE(0.9 1.2 1u 0.2n 0.2n 2u 10u)
VSN srcn 0 PULSE(0.9 0.6 1u 0.2n 0.2n 2u 10u)
CSP srcp inp 1p
CSN srcn inn 1p
CFP inp outp 2p
CFN inn outn 2p
RBP inp vcm 1e9
RBN inn vcm 1e9
.control
tran 0.05n 4u
let vod = v(outp) - v(outn)
wrdata tran.txt vod
.endc
.end
"""


def run(deck, d, tag):
    open(os.path.join(d, f"{tag}.spice"), "w").write(deck)
    r = subprocess.run(["ngspice", "-b", f"{tag}.spice"], cwd=d, capture_output=True, text=True)
    log = r.stdout + r.stderr
    open(os.path.join(d, f"{tag}.log"), "w").write(log)
    if re.search(r"simulation\(s\) aborted|Timestep too small|singular matrix", log, re.I):
        raise RuntimeError(f"{d}/{tag}: simulation failed, see {tag}.log")


def wr(path):
    a = np.loadtxt(path)
    return a[:, 0], a[:, 1], (a[:, 3] if a.shape[1] > 3 else None)


def unity(f, m, ph):
    k = np.where(m < 0)[0]
    if not len(k) or k[0] == 0:
        return None, None
    k = k[0]
    fu = float(np.exp(np.interp(0, [m[k], m[k - 1]], np.log([f[k], f[k - 1]]))))
    p = float(np.interp(np.log(fu), np.log(f), ph))
    return round(fu / 1e6, 3), round(180 + p, 1)


def one(cor):
    c, t, v = cor
    n = name(c, t, v)
    d = os.path.join(HERE, "sim_out", n)
    os.makedirs(d, exist_ok=True)
    run(deck_a(c, t, v), d, "a")
    op = open(os.path.join(d, "op.txt")).read().split()
    vos, idd = float(op[1]), float(op[2])
    f, mag, ph = wr(os.path.join(d, "ac.txt"))
    ph = np.degrees(np.unwrap(ph))                       # ngspice vp() is in radians
    ph -= 360 * np.round(ph[0] / 360)                    # low-frequency phase near 0 deg
    res = dict(corner=c, temp=t, vdd=v, vos_mv=round(vos * 1e3, 3), idd_ua=round(idd * 1e6, 1),
               a0_db=round(float(mag[0]), 1))
    res["ugf_mhz"], res["pm_deg"] = unity(f, mag, ph)
    res["loop_ugf_mhz"], res["loop_pm_deg"] = unity(f, mag + 20 * np.log10(BETA), ph)
    run(deck_c(c, t, v), d, "c")
    tt_, vod, _ = wr(os.path.join(d, "tran.txt"))
    srs, sts = [], []
    for t0, t1 in ((1e-6, 3e-6), (3e-6, 4e-6)):          # input step up at 1 us, back at 3 us
        m = (tt_ >= t0) & (tt_ < t1)
        y, x = vod[m], tt_[m]
        y1 = y[-1]
        k = x > t0 + 2e-9                                     # skip the direct feedthrough of the edge
        srs.append(round(float(np.max(np.abs(np.gradient(y[k], x[k])))) / 1e6, 2))
        out = np.where(np.abs(y - y1) > 1e-3 * 0.3)[0]       # 0.1 % of the 0.3 V output step
        sts.append(round(float(x[out[-1]] - t0) * 1e9, 1) if len(out) else 0.0)
    res["cl_step_v"] = round(float(vod[np.argmin(abs(tt_ - 2.9e-6))] - vod[np.argmin(abs(tt_ - 0.9e-6))]), 4)
    res["sr_v_us"] = min(srs)
    res["settle_0p1pct_ns"] = max(sts)
    run(deck_b(c, t, v, vos), d, "b")
    x, y, _ = wr(os.path.join(d, "dc.txt"))
    g = np.abs(np.gradient(y, x))
    ok = g >= 0.5 * g.max()
    res["swing_diff_vpp"] = round(float(y[ok].max() - y[ok].min()), 3)
    return n, res


def main():
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex:
        out = dict(ex.map(one, CORNERS))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(dict(cload_f=CLOAD, beta=BETA, status="SIMULATED_NOT_FINAL_PASS", corners=out),
              open(os.path.join(HERE, "results", "ota_char.json"), "w"), indent=1)
    keys = ("a0_db", "ugf_mhz", "pm_deg", "loop_ugf_mhz", "loop_pm_deg", "sr_v_us", "settle_0p1pct_ns",
            "cl_step_v", "swing_diff_vpp", "idd_ua")
    print("%-16s" % "corner" + "".join("%13s" % k for k in keys))
    for n, r in out.items():
        print("%-16s" % n + "".join("%13s" % r[k] for k in keys))


if __name__ == "__main__":
    sys.exit(main())
