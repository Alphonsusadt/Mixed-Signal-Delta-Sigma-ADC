#!/usr/bin/env python3
"""Bias generator, first SPICE version: one reference current -> mirrors -> diode replicas.

Idea (from the corner study, runs f7/f9): the loop works at all corners when each bias voltage
makes its replica transistor carry the TT nominal current ("tracking bias"). A circuit that
pushes those currents into diode-connected replicas produces exactly that tracking bias:

  IREF (harness, about constant over PVT) -> NMOS diode MN0
    MN1 sinks IREF from PMOS diode MP0 -> PMOS mirror:
      MP1 sources 1.546 uA  into nfet W8  L2   diode          -> VBIAS  (replica M3, full size)
      MP2 sources 3.204 uA  into nfet W8  L1   diode          -> VCMS   (replica M11 W80 L1 at 32.04 uA, scaled 1/10)
    MN2 sinks   0.3291 uA from pfet W48 L1.2 diode to VDD     -> VCS    (replica M13 W480 L1.2 at 3.291 uA, scaled 1/10)
  VBZ = VDD (no circuit).

Check per corner: the generated voltages are applied to FULL-SIZE replicas (as in the OTA) and
their current is compared with the TT nominal current; also compared with the ideal tracking
voltages in results/pvt_lvt/bias_track.json. IREF is ideal here (harness value not yet known).
Status: SIMULATED_NOT_FINAL_PASS (first sizing, no mismatch, ideal IREF).
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
LIB = "/foss/pdks/sky130A/libs.tech/combined/sky130.lib.spice"
TRACK = os.path.join(REPO, "top_level/closed_loop/results/pvt_lvt/bias_track.json")
INOM = dict(vbias=1.546e-6, vcms=32.04e-6, vcs=3.291e-6)
IREF = float(os.environ.get("IREF", "1e-6"))
LM = float(os.environ.get("LM", "4"))   # mirror channel length (um)
WN = float(os.environ.get("WN", "2"))   # NMOS mirror unit width (um)
WP = float(os.environ.get("WP", "4"))   # PMOS mirror unit width (um)
REP_M = int(os.environ.get("REP_M", "1"))  # VBIAS/VCS diode replicas: REP_M copies in parallel, current x REP_M


VCMS_W = float(os.environ.get("VCMS_W", "8"))   # width of the VCMS diode replica (original M11: W80 L1)
UNITS = dict(ref=4, vbias=6, vcms=None, vcs=13)  # unit current = IREF / UNITS["ref"]


def units():
    iu = IREF / UNITS["ref"]
    n_vcms = round(INOM["vcms"] * VCMS_W / 80 / iu)
    return iu, dict(vbias=UNITS["vbias"] * REP_M, vcms=n_vcms, vcs=UNITS["vcs"] * REP_M)


def deck(tag, corner, temp, vdd):
    """Ratios from identical unit transistors in parallel, as in the layout.
    m = N scales the current; mult = N is needed as well, because the SKY130 mismatch terms use
    sqrt(W*L*mult): with m alone all N copies share ONE random draw (sigma of a single unit)."""
    iu, n = units()
    nr = UNITS["ref"]
    return f"""* bias generator DC, {tag}
.lib {LIB} {corner}
.option scale=1e-6
.temp {temp}
VDD vdd 0 {vdd}
IREF vdd nref {IREF}
XMN0 nref nref 0 0 sky130_fd_pr__nfet_01v8 L={LM} W={WN} nf=1 m={nr} mult={nr}
XMN1 pg nref 0 0 sky130_fd_pr__nfet_01v8 L={LM} W={WN} nf=1 m={nr} mult={nr}
XMP0 pg pg vdd vdd sky130_fd_pr__pfet_01v8 L={LM} W={WP} nf=1 m={nr} mult={nr}
XMP1 vbias pg vdd vdd sky130_fd_pr__pfet_01v8 L={LM} W={WP} nf=1 m={n['vbias']} mult={n['vbias']}
XMP2 vcms pg vdd vdd sky130_fd_pr__pfet_01v8 L={LM} W={WP} nf=1 m={n['vcms']} mult={n['vcms']}
XMN2 vcs nref 0 0 sky130_fd_pr__nfet_01v8 L={LM} W={WN} nf=1 m={n['vcs']} mult={n['vcs']}
* diode replicas (VCS replica full size)
XR3 vbias vbias 0 0 sky130_fd_pr__nfet_01v8 L=2 W=8 nf=1 m={REP_M} mult={REP_M}
XR11 vcms vcms 0 0 sky130_fd_pr__nfet_01v8 L=1 W={VCMS_W:g} nf=1 mult=1
XR13 vcs vcs vdd vdd sky130_fd_pr__pfet_01v8 L=1.2 W=480 nf=1 m={REP_M} mult={REP_M}
* checkers: full-size replicas, gate at the generated voltage, drain = gate (diode condition)
EB b_d 0 vbias 0 1
EC c_d 0 vcms 0 1
ES s_d 0 vcs 0 1
VB b_d bm 0
VC c_d cm 0
VS s_d sm 0
XK3 bm vbias 0 0 sky130_fd_pr__nfet_01v8 L=2 W=8 nf=1 mult=1
XK11 cm vcms 0 0 sky130_fd_pr__nfet_01v8 L=1 W=80 nf=1 mult=1
XK13 sm vcs vdd vdd sky130_fd_pr__pfet_01v8 L=1.2 W=480 nf=1 mult=1
.control
op
echo RESULT {tag} $&v(vbias) $&v(vcms) $&v(vcs) $&i(VB) $&i(VC) $&i(VS) $&i(VDD)
.endc
.end
"""


def run(item):
    tag, c = item
    d = os.path.join(HERE, "sim_out")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"bg_{tag}.cir")
    open(f, "w").write(deck(tag, c["corner"], c["temp"], c["vdd"]))
    out = subprocess.run(["ngspice", "-b", f], capture_output=True, text=True, cwd=d).stdout
    for line in out.splitlines():
        if line.startswith("RESULT"):
            v = [float(x) for x in line.split()[2:]]
            return tag, dict(vbias=v[0], vcms=v[1], vcs=v[2], ib=abs(v[3]), ic=abs(v[4]), is_=abs(v[5]), idd=-v[6])
    return tag, None


def main():
    track = json.load(open(TRACK))
    with ThreadPoolExecutor(5) as ex:
        res = dict(ex.map(run, track.items()))
    iu, n = units()
    print(f"IREF = {IREF * 1e6:.2f} uA (ideal), unit {iu * 1e6:.3f} uA, units {n}, VCMS replica W{VCMS_W:g}, mirror L = {LM} um")
    print("currents set by the unit counts: " + ", ".join(f"{k} {n[k] * iu * 1e6:.3f} uA" for k in n))
    print("%-11s %8s %8s %8s | %7s %7s %7s | %6s %6s %6s | %6s" %
          ("corner", "VBIAS", "VCMS", "VCS", "dVb mV", "dVc mV", "dVs mV", "I3 %", "I11 %", "I13 %", "Idd uA"))
    worst = 0.0
    for tag, r in res.items():
        if r is None:
            print(tag, "FAILED"); worst = 99; continue
        t = track[tag]
        e = [100 * (r["ib"] / INOM["vbias"] - 1), 100 * (r["ic"] / INOM["vcms"] - 1), 100 * (r["is_"] / INOM["vcs"] - 1)]
        worst = max(worst, *[abs(x) for x in e])
        print("%-11s %8.4f %8.4f %8.4f | %7.1f %7.1f %7.1f | %6.1f %6.1f %6.1f | %6.2f" %
              (tag, r["vbias"], r["vcms"], r["vcs"], 1e3 * (r["vbias"] - t["vbias"]), 1e3 * (r["vcms"] - t["vcms"]),
               1e3 * (r["vcs"] - t["vcs"]), e[0], e[1], e[2], r["idd"] * 1e6))
    print(f"worst current error in full-size replicas: {worst:.1f} %  (target <= 5 %)")
    json.dump(dict(status="SIMULATED_NOT_FINAL_PASS", iref=IREF, results=res),
              open(os.path.join(HERE, "sim_out", f"biasgen_dc_iref{IREF * 1e6:g}u_w{VCMS_W:g}.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
