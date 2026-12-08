#!/usr/bin/env python3
"""Supply current of the whole block (task 7, spec table), flow chip, 8 PVT corners.

Circuit: the closed-loop deck of flow chip (Xschem netlist of top_level/xschem/SD_TOP_CHIP.sch), clock
running, 300 mV tone at bin 13, 5 us reset then 80 clock cycles. The VDD source of the test bench feeds
the whole block; the test-bench IREF source (1 uA) is also connected to vdd and is subtracted.
Reported: average and peak I(VDD) over the last 10 us (40 cycles, loop running), and the charge per
clock period. Not included: the VREFP/VREFN currents (DAC charge, VCM divider 6 uA) and the input source.
Usage (inside IIC-OSIC-TOOLS, bash -ic):  python3 top_level/bias/supply_cur.py
Writes top_level/bias/sim_out/supply_cur/<corner>/ and summary.json. Status: SIMULATED_NOT_FINAL_PASS.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TL = os.path.dirname(HERE)
OUT = os.path.join(HERE, "sim_out", "supply_cur")
sys.path.insert(0, os.path.join(TL, "closed_loop", "tools", "seg"))
import segrun  # noqa: E402

CORNERS = [("tt", 27, 1.8), ("fs", -40, 1.62), ("ss", -40, 1.62), ("ss", 125, 1.62), ("ff", -40, 1.98),
           ("ff", 125, 1.98), ("sf", 125, 1.98), ("fs", 125, 1.98)]
DRV = ["--phi-source", "block6", "--b6-bias", "iref", "--clk-source", "phi2b-chain", "--clk-chain", "2",
       "--cycles", "80", "--reset-us", "5", "--amp-mv", "300", "--bin", "13", "--osr", "80", "--save-min"]
IREF = 1e-6


def tr_deck(deck):
    m = re.findall(r"^tran (\S+) (\S+) 0 (\S+)$", deck, re.M)
    if len(m) != 1:
        raise RuntimeError("tran line not found once")
    tstop = float(m[0][1])
    t0 = tstop - 10e-6
    text, n = re.subn(r"^\.save .*$", ".save v(q) vdd#branch", deck, flags=re.M)
    if n != 1:
        raise RuntimeError(".save line not found once")
    ctl = (".control\n" f"tran {m[0][0]} {m[0][1]} 0 {m[0][2]}\n"
           f"meas tran iavg avg vdd#branch from={t0:.9g} to={tstop:.9g}\n"
           f"meas tran imin min vdd#branch from={t0:.9g} to={tstop:.9g}\n"
           "echo SUPPLY_DONE\n.endc\n")
    text, n = re.subn(r"^\.control\n.*?^\.endc\n", ctl, text, flags=re.M | re.S)
    if n != 1:
        raise RuntimeError(".control block not found once")
    return text


def main():
    r = segrun.load_flow("chip")
    rows = {}
    for c, temp, vdd in CORNERS:
        name = f"{c}_{temp}c_{vdd:.2f}".replace("-", "m").replace(".", "v")
        cfg = r.make_parser().parse_args(DRV + ["--corner", c, f"--temp={temp}", "--vdd", str(vdd), "--vbz", str(vdd)])
        deck, _ = r.build_deck(cfg)
        d = os.path.join(OUT, name)
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "deck.spice"), "w").write(tr_deck(deck))
        p = subprocess.run(["ngspice", "-b", "deck.spice"], cwd=d, capture_output=True, text=True)
        log = p.stdout + p.stderr
        open(os.path.join(d, "ngspice.log"), "w").write(log)
        g = lambda k: (lambda m: float(m.group(1)) if m else None)(re.search(rf"^{k}\s*=\s*([-+0-9.eE]+)", log, re.M))
        iavg, imin = g("iavg"), g("imin")
        ok = "SUPPLY_DONE" in log and iavg is not None and not re.search(r"aborted|Timestep too small", log)
        # a source delivering current has a negative branch current in ngspice
        blk = None if iavg is None else -iavg - IREF
        rows[name] = dict(ok=ok, vdd=vdd, i_avg_ua=None if blk is None else blk * 1e6,
                          i_peak_ua=None if imin is None else -imin * 1e6,
                          p_avg_uw=None if blk is None else blk * vdd * 1e6)
        x = rows[name]
        print(f"{name:16s} ok {ok}  I_avg {x['i_avg_ua'] or float('nan'):8.1f} uA  I_peak {x['i_peak_ua'] or float('nan'):8.1f} uA"
              f"  P {x['p_avg_uw'] or float('nan'):7.1f} uW", flush=True)
    json.dump(rows, open(os.path.join(OUT, "summary.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
