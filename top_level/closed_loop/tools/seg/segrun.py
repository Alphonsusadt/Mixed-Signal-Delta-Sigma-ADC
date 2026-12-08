#!/usr/bin/env python3
"""Segmented, resumable closed-loop run: a long transient split into short segments.

Why: a 4112-cycle run takes 5-14 hours; a shutdown, Docker crash or Windows update loses all of
it, because ngspice writes results only at the end. Here every segment is a separate ngspice run
that ends with the waveform of that segment and the state of every node (wrnodev). The next
segment starts from that state (.ic + uic). If anything stops the run, at most the segment in
progress is lost: `segrun.py --resume <jobdir>` continues from the last finished segment.

How a segment deck is made from the normal deck (run_closed_loop_f1.build_deck):
  - segment boundaries are multiples of the clock period, so PULSE sources keep their timing
    (their delay is still shifted modulo the period, to be safe);
  - PWL sources are re-based to the segment start (reset is a constant after 5 us);
  - SIN sources keep their phase: delay or phase offset of 360 * f * (t0 - td) degrees;
  - from the second segment on: .include of the previous segment's node voltages, tran ... uic.
At the end the segments are stitched (time offset added) and analyzed with the same analyze()
of run_closed_loop_f1.py, so SNDR and metrics are computed exactly as in a normal run.

Usage (inside IIC-OSIC-TOOLS):
  segrun.py --new <jobdir> --flow {base,lvt,biasgen,mim,biasgen_mim,biasgen_mimdec,biasgen_step4,biasgen_step5,chip} --seg-us 100 -- <run_closed_loop_f1 args>
  segrun.py --resume <jobdir>          (also used to start a new job after --new)
  segrun.py --status <jobdir>
The driver arguments are those of a normal run without --run/--check (e.g. --corner fs ...).
Status: SIMULATED_NOT_FINAL_PASS; segmentation validated against a continuous run (see README).
"""
import argparse
import json
import math
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(os.path.dirname(CL))


def load_flow(flow):
    sys.path.insert(0, CL)
    import run_closed_loop_f1 as r
    if flow in ("lvt", "biasgen"):
        sys.path.insert(0, os.path.join(CL, "tools", "lvt"))
        import run_lvt
        r.SPICE_DIR = run_lvt.build()
    if flow in ("mim", "biasgen_mim", "biasgen_mimdec", "biasgen_step4"):   # LVT pair + MIM capacitors
        sys.path.insert(0, os.path.join(CL, "tools", "mim"))
        import run_mim
        r.SPICE_DIR = run_mim.build()
    if flow in ("biasgen", "biasgen_mim", "biasgen_mimdec", "biasgen_step4", "biasgen_step5"):
        sys.path.insert(0, os.path.join(REPO, "top_level", "bias"))
        import run_loop_biasgen as b
        b.MIM_DECAP = b.MIM_DECAP or flow in ("biasgen_mimdec", "biasgen_step4", "biasgen_step5")
        if flow in ("biasgen_step4", "biasgen_step5"):  # + on-chip VCM divider and input protection
            b.VCM_DIV = b.PROT = True
        if flow == "biasgen_step5":     # + BIASGEN v4 feeds CMFB_OUT, real resistors (own build dirs)
            sys.path.insert(0, os.path.join(CL, "tools", "mim"))
            import run_mim
            import run_lvt
            run_lvt.DST = os.path.join(CL, "build", "step5_lvt")
            run_mim.DST = os.path.join(CL, "build", "step5_mim")
            b.STEP5 = True
            r.SPICE_DIR = b.step5_build(run_mim.build())
        r.build_deck = b.build_deck
    if flow == "chip":                  # circuit = Xschem netlist of SD_TOP_CHIP (tools/chip/run_chip.py)
        sys.path.insert(0, os.path.join(CL, "tools", "chip"))
        import run_chip
        run_chip.install(r)
    return r


# ---------------------------------------------------------------- source re-basing
def _num(s):
    return float(re.sub(r"[a-zA-Z]+$", lambda m: {"f": "e-15", "p": "e-12", "n": "e-9", "u": "e-6",
                                                  "m": "e-3", "k": "e3", "meg": "e6"}.get(m.group(0).lower(), ""), s))


def rebase_line(line, t0):
    """Shift one independent source line so that its waveform at local time t equals the
    original at t0 + t. Lines without PULSE/PWL/SIN are returned unchanged."""
    m = re.match(r"^([VI]\S*\s+\S+\s+\S+\s+)(PULSE|PWL|SIN)\((.*)\)\s*$", line, re.I)
    if not m:
        return line
    head, kind, body = m.group(1), m.group(2).upper(), m.group(3).split()
    v = [_num(x) for x in body]
    if kind == "PULSE":
        v1, v2, td, tr, tf, pw, per = (v + [0] * 7)[:7]
        td2 = (td - t0) % per if per > 0 else max(td - t0, 0.0)
        return f"{head}PULSE({v1:.12g} {v2:.12g} {td2:.12g} {tr:.12g} {tf:.12g} {pw:.12g} {per:.12g})"
    if kind == "PWL":
        pts = list(zip(v[0::2], v[1::2]))
        ts = [p[0] for p in pts]
        val0 = float(np.interp(t0, ts, [p[1] for p in pts]))
        new = [(0.0, val0)] + [(t - t0, y) for t, y in pts if t > t0]
        if len(new) == 1:
            return f"{head}{val0:.12g}"
        return f"{head}PWL(" + " ".join(f"{t:.12g} {y:.12g}" for t, y in new) + ")"
    if kind == "SIN":
        vo, va, f, td, theta, ph = (v + [0, 0, 0, 0, 0, 0])[:6]
        if theta != 0:
            raise ValueError("damped SIN not supported")
        if t0 < td:
            return f"{head}SIN({vo:.12g} {va:.12g} {f:.12g} {td - t0:.12g} 0 {ph:.12g})"
        ph2 = (ph + 360.0 * f * (t0 - td)) % 360.0
        return f"{head}SIN({vo:.12g} {va:.12g} {f:.12g} 0 0 {ph2:.12g})"
    return line


def segment_deck(base, t0, t1, k, state_in):
    lines = base.split("\n")
    out, in_ctl, vecs, tstep, tmax = [], False, None, "1n", "100p"
    for ln in lines:
        s = ln.strip()
        if s.lower() == ".control":
            in_ctl = True
            continue
        if in_ctl:
            if s.lower() == ".endc":
                in_ctl = False
            m = re.match(r"tran\s+(\S+)\s+\S+\s+\S+\s+(\S+)", s, re.I)
            if m:
                tstep, tmax = m.group(1), m.group(2)
            if s.lower().startswith("wrdata"):
                vecs = s.split(None, 2)[2]
            continue
        if s.lower() == ".end":
            continue
        out.append(rebase_line(ln, t0) if k > 0 else ln)
    if vecs is None:
        raise RuntimeError("no wrdata line in the base deck")
    uic = ""
    if k > 0:
        out.append(f".include {state_in}")
        uic = " uic"
    out += [".control", "set wr_singlescale", "set wr_vecnames", "set numdgt=10",
            f"tran {tstep} {t1 - t0:.12g} 0 {tmax}{uic}", "linearize",
            f"wrdata waveform.dat {vecs}", "wrnodev state_end.ic", "echo SEGMENT_DONE",
            ".endc", ".end", ""]
    return "\n".join(out)


# ---------------------------------------------------------------- job handling
def save_job(jobdir, job):
    tmp = os.path.join(jobdir, "job.json.tmp")
    json.dump(job, open(tmp, "w"), indent=1)
    os.replace(tmp, os.path.join(jobdir, "job.json"))


def new_job(jobdir, flow, seg_us, drv_args):
    r = load_flow(flow)
    cfg = r.make_parser().parse_args(drv_args)
    deck, _ = r.build_deck(cfg)
    T, t_rst, tstop = r.timing(cfg)
    kick = float(os.environ.get("SEG_TB_KICK", "0"))
    if kick:
        # Test bench only (comparison runs): during reset both integrator outputs are exactly equal, so
        # every comparator decision there is decided by numerical noise (~1e-11 V) and two equal
        # circuits written in a different order leave reset with different latch states. A small
        # current into o2_p during reset makes those decisions deterministic; it is off after reset.
        if deck.count(".nodeset") != 1:
            raise RuntimeError("SEG_TB_KICK: .nodeset anchor not found once")
        deck = deck.replace(".nodeset", f"IKICK 0 o2_p PWL(0 {kick:g} {t_rst:.12g} {kick:g} "
                                        f"{t_rst + 1e-9:.12g} 0)\n.nodeset")
    vsin = os.environ.get("SEG_TB_VDD_SIN", "")
    if vsin:
        # Test bench only (supply rejection): a sine ripple "amp_V,freq_Hz" on VDD, starting with the input
        # tone (same delay), so a coherent ripple bin shows as a spur in the bitstream spectrum.
        amp, freq = (float(x) for x in vsin.split(","))
        m = re.findall(r"^VDD vdd 0 ([-+0-9.eE]+)\s*$", deck, re.M)
        td = re.findall(r"^VINP inp 0 SIN\(\S+ \S+ \S+ (\S+)\)", deck, re.M)
        if len(m) != 1 or len(td) != 1:
            raise RuntimeError("SEG_TB_VDD_SIN: VDD or VINP line not found once")
        deck = re.sub(r"^VDD vdd 0 .*$", f"VDD vdd 0 SIN({m[0]} {amp:g} {freq:.9e} {td[0]})", deck, flags=re.M)
    L = max(1, round(seg_us * 1e-6 / T)) * T
    bounds = [0.0]
    while bounds[-1] + 1.5 * L < tstop - 1e-12:      # a short remainder joins the last segment
        bounds.append(bounds[-1] + L)
    bounds.append(tstop)
    if len(bounds) > 2 and bounds[1] <= t_rst + 2 * T:
        bounds.pop(1)                                  # first segment must include the reset
    os.makedirs(jobdir, exist_ok=True)
    open(os.path.join(jobdir, "deck_base.spice"), "w").write(deck)
    job = dict(flow=flow, drv_args=drv_args, period=T, t_rst=t_rst, tstop=tstop, bounds=bounds,
               done=[], status="NEW")
    save_job(jobdir, job)
    print(f"job {jobdir}: {len(bounds) - 1} segments of about {L * 1e6:.1f} us, tstop {tstop * 1e6:.2f} us")


def apath(p):
    # one leading slash only: "//foss/..." (Git Bash path guard) is a valid POSIX path, but ngspice reads
    # "//" as the start of a comment, so a .include of it is empty
    return "/" + os.path.abspath(p).lstrip("/")


def lock(jobdir):
    p = os.path.join(jobdir, "lock")
    if os.path.exists(p):
        # A pid alone is not enough: after a container restart pids start again from 1 and the
        # old pid may now belong to another process. Running = that pid is segrun on this job.
        try:
            pid = int(open(p).read().strip())
            cmd = open(f"/proc/{pid}/cmdline", "rb").read().decode(errors="replace").split("\0")
            dirs = {apath(c) for c in cmd if c}
            if pid != os.getpid() and any("segrun" in c for c in cmd) and apath(jobdir) in dirs:
                sys.exit(f"job already running (pid {pid})")
        except (ValueError, OSError):
            pass
    open(p, "w").write(str(os.getpid()))
    return p


def resume(jobdir):
    job = json.load(open(os.path.join(jobdir, "job.json")))
    if job["status"] == "DONE":
        print("already done"); return
    lk = lock(jobdir)
    try:
        base = open(os.path.join(jobdir, "deck_base.spice")).read()
        b = job["bounds"]
        for k in range(len(b) - 1):
            if k in job["done"]:
                continue
            d = os.path.join(jobdir, f"seg{k:03d}")
            os.makedirs(d, exist_ok=True)
            for f in ("waveform.dat", "state_end.ic", "ngspice.log"):
                if os.path.exists(os.path.join(d, f)):
                    os.remove(os.path.join(d, f))
            state_in = os.path.join(jobdir, f"seg{k - 1:03d}", "state_end.ic") if k else None
            open(os.path.join(d, "deck.spice"), "w").write(segment_deck(base, b[k], b[k + 1], k, state_in))
            job["status"] = f"RUNNING seg {k}/{len(b) - 2}"
            save_job(jobdir, job)
            subprocess.run(["ngspice", "-b", "-o", "ngspice.log", "deck.spice"], cwd=d)
            log = open(os.path.join(d, "ngspice.log"), errors="replace").read()
            # ngspice continues the .control block after an aborted tran (it still writes
            # waveform.dat, state_end.ic and SEGMENT_DONE), so the abort must be checked too
            aborted = re.search(r"simulation\(s\) aborted|Timestep too small", log)
            ok = (not aborted and "SEGMENT_DONE" in log and os.path.exists(os.path.join(d, "waveform.dat"))
                  and os.path.exists(os.path.join(d, "state_end.ic")))
            if not ok:
                job["status"] = f"FAILED seg {k}"
                save_job(jobdir, job)
                sys.exit(f"segment {k} failed, see {d}/ngspice.log")
            job["done"].append(k)
            save_job(jobdir, job)
            print(f"segment {k} done ({b[k] * 1e6:.1f}-{b[k + 1] * 1e6:.1f} us)", flush=True)
        finish(jobdir, job)
    finally:
        os.remove(lk)


def finish(jobdir, job):
    r = load_flow(job["flow"])
    cfg = r.make_parser().parse_args(job["drv_args"])
    ts, cols = [], {}
    for k in range(len(job["bounds"]) - 1):
        t, c = r.read_wrdata(os.path.join(jobdir, f"seg{k:03d}", "waveform.dat"))
        s = slice(1, None) if k else slice(None)          # t = 0 of a segment = end of the previous
        ts.append(t[s] + job["bounds"][k])
        for n, a in c.items():
            cols.setdefault(n, []).append(a[s])
    t = np.concatenate(ts)
    cols = {n: np.concatenate(v) for n, v in cols.items()}
    res, _ = r.analyze(t, cols, cfg, jobdir)
    json.dump(res, open(os.path.join(jobdir, "metrics.json"), "w"), indent=2)
    job["status"] = "DONE"
    save_job(jobdir, job)
    print(json.dumps({k: res[k] for k in res if k in ("sndr_db", "enob", "transitions_per_100", "n_bits")}))


def main():
    argv = sys.argv[1:]
    drv = []
    if "--" in argv:
        i = argv.index("--")
        argv, drv = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--new")
    ap.add_argument("--resume")
    ap.add_argument("--status")
    ap.add_argument("--flow", default="lvt", choices=["base", "lvt", "biasgen", "mim", "biasgen_mim", "biasgen_mimdec", "biasgen_step4",
                                                "biasgen_step5", "chip"])
    ap.add_argument("--seg-us", type=float, default=100.0)
    a = ap.parse_args(argv)
    if a.new:
        new_job(apath(a.new), a.flow, a.seg_us, drv)
    elif a.resume:
        resume(apath(a.resume))
    elif a.status:
        j = json.load(open(os.path.join(a.status, "job.json")))
        print(j["status"], f"{len(j['done'])}/{len(j['bounds']) - 1} segments done")
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
