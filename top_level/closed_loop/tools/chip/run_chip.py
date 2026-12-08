#!/usr/bin/env python3
"""Closed-loop deck whose circuit IS the Xschem netlist of top_level/xschem/SD_TOP_CHIP.sch (flow chip).

The modulator (everything inside the chip: integrators, feedback samplers, quantizer, DAC, Block 6,
bias generator, decoupling, VCM divider, input protection) is netlisted by Xschem and written
inline into the deck, so the simulated circuit is the schematic by construction and a job keeps
its own copy (later schematic edits do not change a running job).
Only the test bench comes from run_closed_loop_f1.build_deck: VDD, VREFP/VREFN (shared analog
lines), the master clock VCLKM, reset VRST/VRSTB, the differential input VINP/VINN (now on the pad
pins inp/inn), .nodeset/.save/.control. Added: IREF (env IREF, default 1 uA) into pin iref.
The chip ground pin gnd is the deck ground 0. All other lines of the f1 deck must be known
modulator lines (they are dropped); an unknown line stops the build.
Driver arguments as for run_closed_loop_f1.py; --phi-source block6 --clk-source phi2b-chain
--clk-chain 2 is the only configuration the chip has (checked).
Used by tools/seg/segrun.py --flow chip. Status: SIMULATED_NOT_FINAL_PASS.
"""
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(os.path.dirname(HERE))
REPO = os.path.dirname(os.path.dirname(CL))
SCH = os.path.join(REPO, "top_level", "xschem", "SD_TOP_CHIP.sch")
OUT = os.path.join(CL, "build", "chip")
IREF = os.environ.get("IREF", "1e-6")
XSCHEM = "/foss/tools/bin/xschem"
PINS = "inp inn vrefp vrefn iref clkm rst rstb q qb vdd gnd"

KEEP = re.compile(r"^(\.option|\.temp|\.lib|\.param|\.nodeset|\.save|\.end\b|VDD |VREFP |VREFN |VCLKM |VRST |VRSTB "
                  r"|VINP |VINN )")
DROP = re.compile(r"^(\.include|VCM |VBIAS[12] |VCS[12] |VCMS[12] |VBZ[LR] |IB6 |XBN[12] |XBP1 |XNONOV |XCI\d "
                  r"|X[12] |XFB[12] |XCMP |XBP |XBN |XSR |XDAC )")


def netlist():
    """Xschem netlist of SD_TOP_CHIP as a top level: (top-level instance lines, subckt definitions)."""
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "SD_TOP_CHIP.spice")
    if os.path.exists(path):
        os.remove(path)
    # xschem reads its rc files from $HOME/.xschem. The segmented runs set HOME to a folder that only
    # carries a 2-thread .spiceinit; xschem there netlisted MOSFETs without their nodes (2026-12-06).
    env = dict(os.environ, HOME=os.environ.get("XSCHEM_HOME", "/headless"))
    r = subprocess.run([XSCHEM, "-x", "-n", "-q", "-o", OUT, "-N", "SD_TOP_CHIP.spice", SCH], cwd=REPO,
                       capture_output=True, text=True, env=env)
    if not os.path.exists(path):
        raise RuntimeError(f"xschem did not write {path}:\n{r.stdout}{r.stderr}")
    text = open(path).read()
    joined = re.sub(r"\n\+", " ", text)
    bad = [ln for ln in joined.splitlines() if re.match(r"^XM\S*\s", ln)
           and not (len(ln.split()) > 5 and ln.split()[5].startswith("sky130_fd_pr__"))]
    if bad:
        raise RuntimeError(f"xschem netlist: MOSFET line without 4 nodes (wrong xschemrc?): {bad[0]}")
    k = text.find("\n.subckt ")
    top, subs = text[:k + 1], text[k + 1:]
    top_lines = []
    for ln in top.splitlines():
        if not ln.strip() or ln.startswith("*") or ln.lower().startswith((".end", ".global")):
            continue
        if ln.startswith("+"):
            top_lines[-1] += " " + ln[1:].strip()
            continue
        top_lines.append(ln)
    # chip ground pin -> deck ground 0 (top level only; inside subckts gnd/GND are pins)
    top_lines = [re.sub(r"(?<![\w.])gnd(?![\w.])", "0", ln) for ln in top_lines]
    subs = re.sub(r"^\.end\s*$", "", subs, flags=re.M)
    return top_lines, subs


def build_deck_from(orig_deck, cfg):
    if cfg.phi_source != "block6" or cfg.clk_source != "phi2b-chain" or cfg.clk_chain != 2:
        raise RuntimeError("flow chip: the chip has Block 6 phases and a 2-inverter comparator clock only")
    keep, in_ctrl = [], False
    for ln in orig_deck.splitlines():
        s = ln.strip()
        if s.lower() == ".control":
            in_ctrl = True
        if in_ctrl or not s or s.startswith("*") or KEEP.match(s):
            keep.append(ln)
        elif not DROP.match(s):
            raise RuntimeError(f"flow chip: unexpected deck line: {s}")
        if s.lower() == ".endc":
            in_ctrl = False
    text = "\n".join(keep) + "\n"
    text = re.sub(r"^VINP vin_p 0 ", "VINP inp 0 ", text, flags=re.M)
    text = re.sub(r"^VINN vin_n 0 ", "VINN inn 0 ", text, flags=re.M)
    for pat in (r"^VINP inp 0 ", r"^VINN inn 0 ", r"^VCLKM clkm 0 ", r"^VDD vdd 0 ", r"^VREFP vrefp 0 ",
                r"^VREFN vrefn 0 ", r"^VRST rst 0 ", r"^VRSTB rstb 0 "):
        if len(re.findall(pat, text, re.M)) != 1:
            raise RuntimeError(f"flow chip: test-bench source {pat} not found once")
    top_lines, subs = netlist()
    chip = (f"* ---- modulator: Xschem netlist of top_level/xschem/SD_TOP_CHIP.sch (pins {PINS}) ----\n"
            f"IREF vdd iref {IREF}\n" + "\n".join(top_lines) + "\n" + subs + "\n")
    anchor = ".nodeset"
    if text.count(anchor) != 1:
        raise RuntimeError("flow chip: .nodeset anchor not found")
    return text.replace(anchor, chip + anchor)


def install(r):
    """Make run_closed_loop_f1 module r build chip decks."""
    orig = r.build_deck

    def build_deck(cfg):
        deck, names = orig(cfg)
        return build_deck_from(deck, cfg), names
    r.build_deck = build_deck
    return r
