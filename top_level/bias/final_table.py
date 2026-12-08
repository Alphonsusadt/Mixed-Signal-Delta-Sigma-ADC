#!/usr/bin/env python3
"""Result table of segmented closed-loop jobs (run #3 / #4 of PLAN_REVIEW_28DES.md, or any job set).

Usage: python3 final_table.py <job-glob> [...]   e.g.  final_table.py 'fin_*'  'c5_fs125_bin*'
Per job (sim_out/seg/<job>): SNDR / ENOB of the transistor-level bitstream (metrics.json), harmonics HD2..HD5 that
fall in band (bins 3..25), absolute in-band noise floor per bin (bins 3..25 minus signal +-3 and harmonics +-1),
SNR without in-band harmonics, integrator 1/2 output common mode and peak differential swing.
"model" = behavioral model (ideal) at the same bin, for reference only.
Means are printed per corner group when a group has more than one job. Status: SIMULATED_NOT_FINAL_PASS.
"""
import glob, json, math, os, sys
import numpy as np

SEG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sim_out", "seg")
N, BAND = 4096, 25

def row(job):
    d = os.path.join(SEG, job)
    m = json.load(open(os.path.join(d, "metrics.json")))
    a = json.load(open(os.path.join(d, "job.json")))["drv_args"]
    fb = int(a[a.index("--bin") + 1])
    corner = a[a.index("--corner") + 1]
    t = [x for x in a if x.startswith("--temp")]
    temp = t[0].split("=")[1] if "=" in t[0] else a[a.index("--temp") + 1]
    vdd = a[a.index("--vdd") + 1]
    amp = a[a.index("--amp-mv") + 1] if "--amp-mv" in a else "300"
    x = np.loadtxt(os.path.join(d, "bitstream.txt"))[-N:]
    x = x - x.mean()
    P = np.abs(np.fft.rfft(x * np.hanning(N))) ** 2
    ps = P[fb - 3:fb + 4].sum()
    harm = [h * fb for h in range(2, 6) if h * fb <= BAND]
    hd = {h: 10 * math.log10(P[h * fb - 1:h * fb + 2].sum() / ps) for h in range(2, 6) if h * fb <= BAND}
    nb = [k for k in range(3, BAND + 1) if abs(k - fb) > 3 and all(abs(k - h) > 1 for h in harm)]
    nall = len([k for k in range(3, BAND + 1) if abs(k - fb) > 3])
    floor = float(np.mean(P[nb]))
    grp = f"{corner} {float(temp):g}C {float(vdd):.2f}V" + ("" if amp == "300" else f" {amp}mV")
    return dict(job=job, group=grp, bin=fb, amp=amp,
                sndr=m["sndr_db"], enob=m["enob"], model=m.get("model_sndr_db", float("nan")),
                hd=hd, floor=10 * math.log10(floor), snr=10 * math.log10(ps / (floor * nall)),
                cm1=m["I1"]["cm_mean"], cm2=m["I2"]["cm_mean"],
                sw1=max(-m["I1"]["diff_min"], m["I1"]["diff_max"]), sw2=max(-m["I2"]["diff_min"], m["I2"]["diff_max"]))

def main(pats):
    jobs = sorted({os.path.basename(p) for pat in pats for p in glob.glob(os.path.join(SEG, pat))
                   if os.path.exists(os.path.join(p, "metrics.json"))})
    if not jobs:
        sys.exit("no finished job matches")
    rows = [row(j) for j in jobs]
    print(f"{'job':24s} {'corner':18s} {'bin':>3s} {'mV':>4s} {'SNDR':>6s} {'ENOB':>5s} {'model':>6s} {'SNR*':>6s} "
          f"{'floor':>6s} {'worst HD':>12s} {'cm1':>5s} {'cm2':>5s} {'sw1':>5s} {'sw2':>5s}")
    for r in rows:
        w = max(r["hd"].items(), key=lambda kv: kv[1]) if r["hd"] else None
        ws = f"HD{w[0]} {w[1]:6.1f}" if w else "-"
        print(f"{r['job']:24s} {r['group']:18s} {r['bin']:3d} {r['amp']:>4s} {r['sndr']:6.2f} {r['enob']:5.2f} "
              f"{r['model']:6.2f} {r['snr']:6.2f} {r['floor']:6.2f} {ws:>12s} {r['cm1']:5.3f} {r['cm2']:5.3f} "
              f"{r['sw1']:5.3f} {r['sw2']:5.3f}")
    groups = {}
    for r in rows:
        groups.setdefault(r["group"], []).append(r)
    multi = {g: v for g, v in groups.items() if len(v) > 1}
    if multi:
        print("\nper corner (mean over bins):")
        for g, v in multi.items():
            s = np.array([r["sndr"] for r in v])
            print(f"  {g:18s} n {len(v)}  SNDR mean {s.mean():6.2f}  min {s.min():6.2f}  max {s.max():6.2f}  "
                  f"ENOB {(s.mean() - 1.76) / 6.02:5.2f}")
    s = np.array([r["sndr"] for r in rows])
    print(f"\nall {len(rows)} jobs: SNDR min {s.min():.2f} ({rows[int(s.argmin())]['job']}), mean {s.mean():.2f}")

if __name__ == "__main__":
    main(sys.argv[1:] or ["fin_*"])
