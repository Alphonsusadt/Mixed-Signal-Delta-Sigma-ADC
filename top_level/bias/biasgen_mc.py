#!/usr/bin/env python3
"""Monte Carlo (local mismatch) of the bias generator of biasgen_dc.py, TT, 27 C, 1.8 V.

Same method as the Block 3 Monte Carlo: corner tt_mm (mc_mm_switch = 1), one ngspice process per
seed (.option seed). The full-size checker replicas (standing for the OTA devices that receive
the bias voltages) get their own random mismatch too, so the spread is generator + receiving
device. IREF is ideal; its own tolerance adds on top (the currents scale with IREF).
Env: N (samples, default 200), VCMS_W (default 40), IREF (default 1e-6), WORKERS (default 8).
Status: SIMULATED_NOT_FINAL_PASS.
"""
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

os.environ.setdefault("VCMS_W", "40")
import biasgen_dc as bg  # noqa: E402

N = int(os.environ.get("N", "200"))
WORKERS = int(os.environ.get("WORKERS", "8"))
OUT = os.path.join(bg.HERE, "sim_out", "mc")


def run(seed):
    d = bg.deck(f"mc{seed}", "tt_mm", 27, 1.8)
    d = d.replace(".option scale=1e-6", f".option scale=1e-6\n.option seed={seed}", 1)
    f = os.path.join(OUT, f"mc_{seed}.cir")
    open(f, "w").write(d)
    out = subprocess.run(["ngspice", "-b", f], capture_output=True, text=True, cwd=OUT).stdout
    for line in out.splitlines():
        if line.startswith("RESULT"):
            v = [float(x) for x in line.split()[2:]]
            return dict(seed=seed, vbias=v[0], vcms=v[1], vcs=v[2],
                        e3=abs(v[3]) / bg.INOM["vbias"] - 1, e11=abs(v[4]) / bg.INOM["vcms"] - 1,
                        e13=abs(v[5]) / bg.INOM["vcs"] - 1)
    return None


def main():
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(WORKERS) as ex:
        rows = [r for r in ex.map(run, range(1001, 1001 + N)) if r]
    cfg = f"LM{bg.LM:g}_WN{bg.WN:g}_WP{bg.WP:g}_REP{bg.REP_M}"
    print(f"{len(rows)}/{N} samples, IREF {bg.IREF * 1e6:g} uA ideal, VCMS replica W{bg.VCMS_W:g}, mirror unit {cfg}")
    summ = {}
    for k, name in (("e3", "VBIAS -> I(M3)"), ("e11", "VCMS -> I(M11)"), ("e13", "VCS -> I(M13)")):
        x = 100 * np.array([r[k] for r in rows])
        summ[k] = dict(mean=float(x.mean()), std=float(x.std()), min=float(x.min()), max=float(x.max()))
        print(f"  {name:15s}: mean {x.mean():+5.1f} %  sigma {x.std():4.1f} %  3sigma band "
              f"{x.mean() - 3 * x.std():+5.1f} .. {x.mean() + 3 * x.std():+5.1f} %  (min {x.min():+5.1f}, max {x.max():+5.1f})")
    for k in ("vbias", "vcms", "vcs"):
        x = 1e3 * np.array([r[k] for r in rows])
        print(f"  {k:6s}: sigma {x.std():.1f} mV")
    json.dump(dict(status="SIMULATED_NOT_FINAL_PASS", n=len(rows), config=cfg, summary=summ, rows=rows),
              open(os.path.join(bg.HERE, "sim_out", f"biasgen_mc_{cfg}.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
