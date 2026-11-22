#!/usr/bin/env python3
"""SNDR versus input amplitude: transistor-level runs (f8 sweep + f6) against the behavioral model.

Reads results/closed_loop/f8_amp<A>mv_b6res_n4096/metrics.json and the f6 reference run
(300 mV), converts the differential peak amplitude to dBFS (full scale = VREFP - VREFN = 0.6 V),
and reports peak SNDR and dynamic range. Runs that have not finished are listed as pending.

DR definition used here: input level at peak SNDR minus the input level where SNDR = 0 dB,
the latter extrapolated with a slope-1 line through the transistor points with 5 < SNDR < 60 dB.

Writes docs/figures/amp_sweep.png and results/amp_sweep_summary.json.
Status: SIMULATED_NOT_FINAL_PASS (TT, 27 C, 1.8 V, pre-layout, no transient noise, 4096 bits per point).
"""
import glob
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(HERE)
sys.path.insert(0, CL)
from sd_behavioral import amplitude_sweep  # noqa: E402

RES = os.path.join(CL, "results", "closed_loop")
FS_V = 0.6
REF_RUN = ("f6_sine300_b6res_n4096", 300.0)


def to_dbfs(amp_mv):
    return 20 * math.log10(amp_mv / 1000.0 / FS_V)


def collect():
    runs = []
    for d in sorted(glob.glob(os.path.join(RES, "f8_amp*mv_b6res_n4096"))):
        m = re.search(r"f8_amp([0-9.]+)mv", os.path.basename(d))
        runs.append((os.path.basename(d), float(m.group(1))))
    runs.append(REF_RUN)
    rows, pending = [], []
    for name, amp in runs:
        f = os.path.join(RES, name, "metrics.json")
        if not os.path.isfile(f):
            pending.append(name)
            continue
        m = json.load(open(f))
        if "sndr_db" not in m:
            pending.append(name + " (no sndr_db)")
            continue
        rows.append(dict(run=name, amp_mv=amp, amp_dbfs=to_dbfs(amp), sndr_db=m["sndr_db"],
                         model_sndr_db=m.get("model_sndr_db"),
                         transitions_per_100=m.get("transitions_per_100")))
    rows.sort(key=lambda r: r["amp_dbfs"])
    return rows, pending


def dr_from(rows):
    if not rows:
        return None
    peak = max(rows, key=lambda r: r["sndr_db"])
    lin = [r for r in rows if 5 < r["sndr_db"] < 60]
    out = dict(peak_sndr_db=peak["sndr_db"], peak_at_dbfs=peak["amp_dbfs"], n_linear_points=len(lin))
    if lin:
        k = float(np.mean([r["sndr_db"] - r["amp_dbfs"] for r in lin]))
        out.update(a_zero_dbfs=-k, dr_db=peak["amp_dbfs"] + k)
    return out


def main():
    rows, pending = collect()
    grid = list(np.arange(-80, 0.1, 2.0))
    beh_ideal = amplitude_sweep({}, grid, n_samp=2 ** 15)
    beh_ktc = amplitude_sweep({}, grid, n_samp=2 ** 15, cs1=1e-12, cd1=1e-12, cs2=1e-12, cd2=1e-12)
    for b in (beh_ideal, beh_ktc):
        for r in b:
            if not np.isfinite(r["sndr_db"]):
                r["sndr_db"] = float("nan")
    summary = dict(status="SIMULATED_NOT_FINAL_PASS",
                   conditions="TT, 27 C, 1.8 V, pre-layout, Block 6 phases + resistor bias, no transient noise, 4096 bits, OSR 80",
                   transistor=rows, pending=pending, transistor_dr=dr_from(rows),
                   behavioral_ideal_dr=dr_from([r for r in beh_ideal if np.isfinite(r["sndr_db"])]),
                   behavioral_ktc_dr=dr_from([r for r in beh_ktc if np.isfinite(r["sndr_db"])]),
                   note=("transistor_dr is NOT a valid dynamic range: the transistor runs have no thermal "
                         "noise, so at -60/-40 dBFS the in-band error is deterministic loop pattern, not noise "
                         "(SNDR above the ideal model). 4096-point single runs scatter by several dB. "
                         "Use behavioral_ktc_dr for DR."))

    print("transistor points:")
    for r in rows:
        print(f"  {r['run']:32s} {r['amp_mv']:7.1f} mV {r['amp_dbfs']:7.2f} dBFS  SNDR {r['sndr_db']:6.2f} dB"
              f"  (model 4096 pt: {r['model_sndr_db']:.2f})" if r["model_sndr_db"] is not None else "")
    print("pending:", pending or "none")
    for k in ("transistor_dr", "behavioral_ideal_dr", "behavioral_ktc_dr"):
        print(k, json.dumps(summary[k]))

    os.makedirs(os.path.join(CL, "results"), exist_ok=True)
    with open(os.path.join(CL, "results", "amp_sweep_summary.json"), "w", newline="\n") as f:
        json.dump(summary, f, indent=2)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    ax.plot([r["amp_dbfs"] for r in beh_ideal], [r["sndr_db"] for r in beh_ideal], color="0.6",
            lw=1.2, label="behavioral, ideal (32k pt)")
    ax.plot([r["amp_dbfs"] for r in beh_ktc], [r["sndr_db"] for r in beh_ktc], color="tab:blue",
            lw=1.2, ls="--", label="behavioral, kT/C 1 pF (32k pt)")
    if rows:
        ax.plot([r["amp_dbfs"] for r in rows], [r["sndr_db"] for r in rows], "o-", color="tab:red",
                ms=6, label="transistor level (4096 pt)")
        d = summary["transistor_dr"]
        ax.set_title(f"Transistor level, TT: peak {d['peak_sndr_db']:.1f} dB at {d['peak_at_dbfs']:.0f} dBFS "
                     f"(one run per point); DR from behavioral kT/C model "
                     f"{summary['behavioral_ktc_dr']['dr_db']:.1f} dB", fontsize=9)
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("input amplitude (dBFS, full scale 0.6 V differential)")
    ax.set_ylabel("SNDR in 0-25 kHz (dB)")
    ax.set_xlim(-85, 2)
    ax.set_ylim(-10, 90)
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", fontsize=8)
    if pending:
        ax.text(0.99, 0.02, f"pending: {len(pending)} run(s)", transform=ax.transAxes, ha="right", fontsize=8)
    fig.tight_layout()
    out = os.path.join(CL, "docs", "figures", "amp_sweep.png")
    fig.savefig(out, dpi=130)
    print("wrote", out)


if __name__ == "__main__":
    main()
