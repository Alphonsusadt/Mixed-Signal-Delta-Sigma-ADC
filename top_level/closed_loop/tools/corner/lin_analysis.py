#!/usr/bin/env python3
"""Linearity (tone at bin 5, harmonics in band) and FF/125 rerun at bin 17: runs f10.

For every f10 run in results/closed_loop/: SNDR (same routine as the driver), SNR (harmonic bins
removed), HD2..HD4, THD, SFDR, all in the 0-25 kHz band. Reference: the ideal behavioral
model and the model with kT/C 1 pF, same amplitude and bin, 100 input phases each, so that
tones produced by the 1-bit loop itself are not mistaken for circuit distortion.
Writes results/pvt_lvt/lin_analysis.json. Status: SIMULATED_NOT_FINAL_PASS.
"""
import json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, CL)
from sd_behavioral import simulate, sndr_from_bits

N, OSR = 4096, 80
NB = N // (2 * OSR)          # 25: last in-band bin
H = 3                        # Hann: +-3 bins per tone (same as sndr_from_bits sig_half)
D = os.path.join(CL, "results", "closed_loop")
OUT = os.path.join(CL, "results", "pvt_lvt")
RUNS = [("f10_lvt_tt_b5_535mv_n4096", "TT", 535, 5), ("f10_lvt_tt_b5_300mv_n4096", "TT", 300, 5),
        ("f10_lvt_ff125_b5_535mv_n4096", "FF/125", 535, 5), ("f10_lvt_ff125_b5_300mv_n4096", "FF/125", 300, 5),
        ("f10_lvt_tt_b17_300mv_n4096", "TT", 300, 17), ("f10_lvt_ff125_b17_300mv_n4096", "FF/125", 300, 17)]


def metrics(bits, fb):
    x = np.asarray(bits, float)[:N]
    s = sndr_from_bits(x, osr=OSR, fin_bin=fb)
    x = x - x.mean()
    p = np.abs(np.fft.rfft(x * np.hanning(N))) ** 2
    win = lambda k: np.arange(max(k - H, 0), k + H + 1)
    sig = p[win(fb)].sum()
    band = np.arange(3, NB + 1)                     # same band as sndr_from_bits
    hd, used = {}, set(win(fb))
    # coherent tone + Hann: all tone energy sits in k-1..k+1, so harmonics use +-1 bin
    # (the signal keeps +-3 like sndr_from_bits; at bin 5 a +-3 harmonic window would overlap it)
    hwin = lambda k: np.arange(k - 1, k + 2)
    for h in (2, 3, 4, 5):
        k = h * fb
        if k + 1 <= NB:                             # whole harmonic window in band
            hd[h] = 10 * math.log10(p[hwin(k)].sum() / sig)
            used |= set(hwin(k))
    noise_bins = [k for k in band if k not in used]
    pn = p[noise_bins].sum() * len([k for k in band if k not in set(win(fb))]) / max(len(noise_bins), 1)
    snr = 10 * math.log10(sig / pn)
    thd = 10 * math.log10(sum(10 ** (v / 10) for v in hd.values())) if hd else None
    # SFDR: signal vs largest other in-band bin (single bin, Hann main lobe of signal excluded)
    other = [p[k] for k in band if abs(k - fb) > H]
    sfdr = 10 * math.log10(p[fb] / max(other))
    return dict(sndr_db=s["sndr_db"], snr_db=snr, thd_db=thd, sfdr_db=sfdr,
                **{f"hd{h}_dbc": v for h, v in hd.items()})


def model_ref(amp_mv, fb, n=100):
    out = {}
    for tag, kw in (("ideal", {}), ("ktc", dict(cs1=1e-12, cd1=1e-12, cs2=1e-12, cd2=1e-12))):
        rows = []
        for i in range(n):
            t = np.arange(N + 16)
            u = amp_mv * 1e-3 * np.sin(2 * np.pi * fb * t / N + 2 * np.pi * i / n)
            b = simulate(u, vref_d=0.6, seed=i + 1, **kw)["bits"][16:16 + N]
            rows.append(metrics(b, fb))
        keys = [k for k in rows[0] if rows[0][k] is not None]
        out[tag] = {k: dict(median=float(np.median([r[k] for r in rows])),
                            p5=float(np.percentile([r[k] for r in rows], 5)),
                            p95=float(np.percentile([r[k] for r in rows], 95))) for k in keys}
    return out


def main():
    res, refs = {}, {}
    for name, corner, amp, fb in RUNS:
        f = os.path.join(D, name, "bitstream.txt")
        key = (amp, fb)
        if key not in refs:
            refs[key] = model_ref(amp, fb)
        if not os.path.isfile(f):
            res[name] = dict(corner=corner, amp_mv=amp, bin=fb, pending=True)
            continue
        m = metrics(np.loadtxt(f), fb)
        res[name] = dict(corner=corner, amp_mv=amp, bin=fb, **m)
    cols = ["sndr_db", "snr_db", "thd_db", "hd2_dbc", "hd3_dbc", "hd4_dbc", "sfdr_db"]
    print("%-30s %-7s %5s %4s " % ("run", "corner", "mV", "bin") + " ".join("%8s" % c.replace("_db", "").replace("_dbc", "") for c in cols))
    for name, corner, amp, fb in RUNS:
        r = res[name]
        if r.get("pending"):
            print("%-30s %-7s %5d %4d  pending" % (name, corner, amp, fb)); continue
        print("%-30s %-7s %5d %4d " % (name, corner, amp, fb) +
              " ".join("%8.1f" % r[c] if r.get(c) is not None else "%8s" % "-" for c in cols))
    for (amp, fb), ref in refs.items():
        for tag in ("ideal", "ktc"):
            print("  model %-5s %3d mV bin %2d (median [p5,p95]): " % (tag, amp, fb) +
                  "  ".join("%s %.1f [%.1f,%.1f]" % (c.replace("_db", "").replace("_dbc", ""), ref[tag][c]["median"], ref[tag][c]["p5"], ref[tag][c]["p95"])
                            for c in cols if c in ref[tag]))
    json.dump(dict(status="SIMULATED_NOT_FINAL_PASS", runs=res,
                   model={f"{a}mv_bin{b}": v for (a, b), v in refs.items()}),
              open(os.path.join(OUT, "lin_analysis.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
