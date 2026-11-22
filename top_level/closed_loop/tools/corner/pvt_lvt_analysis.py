#!/usr/bin/env python3
"""PVT runs with the low-Vt input pair (f9): per-corner spectrum metrics and expected single-run scatter.

For each f9 run: SNDR (same routine as the driver), in-band noise, HD2/HD3 (both OUT of band at
bin 13: bins 26 and 39, band edge bin 25), noise-shaping slope. Then the behavioral model, same
4096 points / bin / amplitude, over 200 input phases (ideal and with kT/C 1 pF), to show how much
a single 4096-point run scatters. Also f6 (standard PMOS pair, TT) for reference.
Writes results/pvt_lvt/analysis.json. Status: SIMULATED_NOT_FINAL_PASS.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, CL)
from sd_behavioral import simulate, sndr_from_bits  # noqa: E402

N, OSR, FB = 4096, 80, 13
RES = os.path.join(CL, "results", "closed_loop")
RUNS = [("TT f6 (std PMOS pair)", "f6_sine300_b6res_n4096"),
        ("TT/27/1.80", "f9_lvt_tt_27c_1v80_n4096"),
        ("SS/-40/1.62", "f9_lvt_ss_m40c_1v62_n4096"),
        ("SS/125/1.62", "f9_lvt_ss_125c_1v62_n4096"),
        ("FF/-40/1.98", "f9_lvt_ff_m40c_1v98_n4096"),
        ("FF/125/1.98", "f9_lvt_ff_125c_1v98_n4096"),
        ("SF/125/1.98", "f9_lvt_sf_125c_1v98_n4096"),
        ("FS/125/1.98", "f9_lvt_fs_125c_1v98_n4096"),
        ("FS/-40/1.62", "f9_lvt_fs_m40c_1v62_n4096")]


def spectrum(bits):
    x = np.asarray(bits, float)[:N]
    x = x - x.mean()
    w = np.hanning(N)
    return np.abs(np.fft.rfft(x * w)) ** 2 / (np.abs(np.fft.rfft(w))[0] ** 2 / 4)  # 0 dB = full-scale sine


def tone(p, k):
    return p[k - 3:k + 4].sum() / 1.5   # Hann ENBW 1.5


def analyze(bits):
    p = spectrum(bits)
    s = sndr_from_bits(np.asarray(bits, float)[:N], osr=OSR, fin_bin=FB)
    sig = tone(p, FB)
    harm = [h * FB for h in range(2, 31)]
    ks = np.array([k for k in range(40, 400) if all(abs(k - h) > 3 for h in harm)])
    slope = float(np.polyfit(np.log10(ks), 10 * np.log10(p[ks]), 1)[0])
    pnoise_dbfs = 10 * math.log10(s["pnoise"] / (np.abs(np.fft.rfft(np.hanning(N)))[0] ** 2 / 4) / 1.5)
    return dict(sndr_db=s["sndr_db"], inband_noise_dbfs=pnoise_dbfs, sig_dbfs=10 * math.log10(sig),
                hd2_dbc_out_of_band=10 * math.log10(tone(p, 2 * FB) / sig),
                hd3_dbc_out_of_band=10 * math.log10(tone(p, 3 * FB) / sig),
                ntf_slope_db_per_decade=slope)


def model_scatter(n=200):
    out = {}
    for tag, kw in (("ideal", {}), ("ktc_1pF", dict(cs1=1e-12, cd1=1e-12, cs2=1e-12, cd2=1e-12))):
        v, h3 = [], []
        for i in range(n):
            t = np.arange(N + 16)
            u = 0.3 * np.sin(2 * np.pi * FB * t / N + 2 * np.pi * i / n)
            b = simulate(u, vref_d=0.6, seed=i + 1, **kw)["bits"][16:16 + N]
            v.append(sndr_from_bits(b, osr=OSR, fin_bin=FB)["sndr_db"])
            p = spectrum(b)
            h3.append(10 * math.log10(tone(p, 3 * FB) / tone(p, FB)))
        v = np.array(v)
        out[tag] = dict(n=n, mean=float(v.mean()), std=float(v.std()), min=float(v.min()), max=float(v.max()),
                        p2_5=float(np.percentile(v, 2.5)), p97_5=float(np.percentile(v, 97.5)),
                        hd3_dbc_median=float(np.median(h3)))
    return out


def main():
    corners = {}
    print("%-22s %7s %9s %8s %8s %7s" % ("corner", "SNDR", "Nin dBFS", "HD2*", "HD3*", "slope"))
    for name, run in RUNS:
        bits = np.loadtxt(os.path.join(RES, run, "bitstream.txt"))
        a = analyze(bits)
        corners[name] = dict(run=run, **a)
        print("%-22s %7.2f %9.2f %8.1f %8.1f %7.1f" % (name, a["sndr_db"], a["inband_noise_dbfs"],
              a["hd2_dbc_out_of_band"], a["hd3_dbc_out_of_band"], a["ntf_slope_db_per_decade"]))
    print("* out of band at bin 13 (bins 26 and 39, band edge 25)")
    ms = model_scatter()
    for k, v in ms.items():
        print("model %-8s %d phases: mean %.2f std %.2f range %.2f-%.2f (2.5-97.5 %%: %.2f-%.2f), HD3 median %.1f dBc"
              % (k, v["n"], v["mean"], v["std"], v["min"], v["max"], v["p2_5"], v["p97_5"], v["hd3_dbc_median"]))
    f9 = np.array([c["sndr_db"] for n, c in corners.items() if not n.startswith("TT f6")])
    summary = dict(n=len(f9), mean=float(f9.mean()), std=float(f9.std()), min=float(f9.min()), max=float(f9.max()))
    print("f9 corners: n %d mean %.2f std %.2f range %.2f-%.2f" % (summary["n"], summary["mean"], summary["std"],
          summary["min"], summary["max"]))
    out = os.path.join(CL, "results", "pvt_lvt")
    os.makedirs(out, exist_ok=True)
    json.dump(dict(status="SIMULATED_NOT_FINAL_PASS",
                   conditions="low-Vt PMOS input pair in both OTAs, ideal tracking bias per corner, 300 mV (-6 dBFS), "
                              "bin 13, 4096 bits, OSR 80, one run per corner, no transient noise, pre-layout",
                   corners=corners, f9_summary=summary, model_scatter=ms,
                   note=("Corner-to-corner differences are within the single-run scatter of the ideal model. "
                         "Harmonics are out of band at bin 13, so these SNDR values are in effect SNR.")),
              open(os.path.join(out, "analysis.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
