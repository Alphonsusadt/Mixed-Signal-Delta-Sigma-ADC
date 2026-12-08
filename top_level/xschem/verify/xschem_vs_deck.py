#!/usr/bin/env python3
"""Task 11: prove that the Xschem schematics are the circuit that the closed-loop deck simulates.

For each pair below, the schematic is netlisted by Xschem as a subcircuit (top_subckt) and compared
with the matching subcircuit of the deck netlists by netgen LVS (netlist against netlist, SKY130
setup file: device types, W/L/m/MF and connectivity; net and instance names may differ).
Subcircuits that exist only on one side (e.g. S1_TG_SC_LVT vs TG_SC_LVT) are flattened by netgen.
Deck side: top_level/closed_loop/build/spice_step5/ (flow biasgen_step5 of tools/seg/segrun.py:
LVT input pair, MIM capacitors, BIASGEN v4 reference for CMFB_OUT, xhigh_po resistors).
The build is refreshed here with segrun.load_flow("biasgen_step5") before the compare.
Per pair:
  subst  text substitutions in the Xschem netlist (parameters given by the parent instance, e.g.
         the Miller capacitor multiplier CC_MF = 100 that SD_STAGE gives to the OTA)
  ren    net renames inside the deck subckt (same node, other name, e.g. stage-2 suffixes)
  extra  deck-only pins: internal nodes that the deck brings out as ports for probing only
PASS needs a unique netgen match, no property error, and no pin difference except declared extras.

The second proof (same bitstream from the Xschem top-level testbench and the deck over a short
transient) is a separate run.

Usage (inside IIC-OSIC-TOOLS, bash -ic for the PATH):
    python3 top_level/xschem/verify/xschem_vs_deck.py [name ...]
Writes top_level/xschem/verify/out/<name>/ (netlists, netgen report) and prints PASS/FAIL per pair.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TL = os.path.join(REPO, "top_level")
STEP5 = os.path.join(TL, "closed_loop", "build", "spice_step5")
SETUP = "/foss/pdks/sky130A/libs.tech/netgen/sky130A_setup.tcl"
XSCHEM = "/foss/tools/bin/xschem"
NETGEN = "/foss/tools/bin/netgen"

_PROBE = ("vo1_a", "vo1_b", "vcmfb")
_S2 = {"vin2_p": "vin_p", "vin2_n": "vin_n", "out2_p": "out_p", "out2_n": "out_n", "sum2_p": "sum_p",
       "sum2_n": "sum_n", "vo1_2a": "vo1_a", "vo1_2b": "vo1_b", "vcmfb2": "vcmfb"}
PAIRS = {
    "ota": dict(sch="blocks/01_OTA/xschem/OTA_CMFB_LVT.sch", deck=f"{STEP5}/stage1_core.spice",
                cell="S1_OTA_CMFB", subst={"{CC_MF}": "100"}),
    "cmfb": dict(sch="blocks/02_CMFB/xschem/CMFB_MIM.sch", deck=f"{STEP5}/stage1_core.spice", cell="S1_CMFB"),
    "cmout": dict(sch="blocks/02_CMFB/xschem/CMFB_OUT_IREF.sch", deck=f"{STEP5}/stage1_core.spice",
                  cell="S1_CMFB_OUT_V1"),
    "stage1": dict(sch="top_level/xschem/SD_STAGE_CHIP.sch", deck=f"{STEP5}/stage1_core.spice", cell="STAGE1",
                   subst={"{CC_MF}": "100"}, extra=_PROBE),
    "stage2": dict(sch="top_level/xschem/SD_STAGE_CHIP.sch", deck=f"{STEP5}/stage2_core.spice", cell="STAGE2",
                   subst={"{CC_MF}": "100"}, ren=_S2, extra=_PROBE),
    "fbsamp": dict(sch="top_level/xschem/FB_SAMP_CHIP.sch", deck=f"{STEP5}/fb_sampler.spice",
                   cell="FB_SAMP_STRAIGHT", ren={"dac_p": "din_p", "dac_n": "din_n"}),
    "biasgen": dict(sch="top_level/xschem/BIASGEN.sch", deck=f"{TL}/bias/biasgen_v4.spice", cell="BIASGEN_V4"),
    "strongarm": dict(sch="blocks/03_StrongARM/xschem/StrongARM.sch", deck=f"{STEP5}/blocks_quantizer_dac.spice",
                      cell="StrongARM"),
    "buf": dict(sch="blocks/04_1Bit_DAC/xschem/BUF_B01.sch", deck=f"{STEP5}/blocks_quantizer_dac.spice",
                cell="BUF_B01"),
    "srlatch": dict(sch="blocks/03_StrongARM/xschem/SR_Latch.sch", deck=f"{STEP5}/blocks_quantizer_dac.spice",
                    cell="SR_Latch"),
    "dac": dict(sch="blocks/04_1Bit_DAC/xschem/DAC_1bit.sch", deck=f"{STEP5}/blocks_quantizer_dac.spice",
                cell="DAC_1bit"),
    "nonov": dict(sch="blocks/06_Clock_gen/xschem/B6_NONOV.sch", deck=f"{STEP5}/b6_nonov.spice", cell="B6_NONOV"),
    "inv": dict(sch="blocks/06_Clock_gen/xschem/B6_INV.sch", deck=f"{STEP5}/b6_nonov.spice", cell="B6_INV"),
    "top": dict(sch="top_level/xschem/SD_TOP_CHIP.sch", deck=None, cell="DECK_TOP"),
}


def refresh_step5():
    sys.path.insert(0, os.path.join(TL, "closed_loop", "tools", "seg"))
    import segrun
    refresh_step5.r = segrun.load_flow("biasgen_step5")



# ---- top level: SD_TOP_CHIP against the modulator part of the step-5 closed-loop deck
TOP_DRV = ["--phi-source", "block6", "--b6-bias", "iref", "--clk-source", "phi2b-chain", "--clk-chain", "2",
           "--cycles", "80", "--reset-us", "5", "--amp-mv", "300", "--bin", "13", "--osr", "80", "--save-min",
           "--corner", "tt", "--temp", "27", "--vdd", "1.8", "--vbz", "1.8"]
TOP_PINS = "inp inn vrefp vrefn iref clkm rst rstb q qb vdd"
# test-bench sources (outside the chip) and 0 V bias split sources / ideal VBZ supplies (merged below)
TB_SRC = re.compile(r"^(VDD|VREFP|VREFN|VCLKM|VRST|VRSTB|VINP|VINN|IREF|VT[BSM][12]|VBZ[LR]) ")
TOP_REN = {"vbias1": "vbias_g", "vbias2": "vbias_g", "vcs1": "vcs_g", "vcs2": "vcs_g", "vcms1": "vcms_g",
           "vcms2": "vcms_g", "vbz_l": "vdd", "vbz_r": "vdd", "vin_p_pad": "inp", "vin_n_pad": "inn",
           "nref": "iref"}


def deck_top(out):
    """Subckt DECK_TOP: every circuit line of the step-5 deck except the test bench, include files inlined."""
    r = refresh_step5.r
    deck, _ = r.build_deck(r.make_parser().parse_args(TOP_DRV))
    subs, inst = [], []
    for ln in deck.split(".nodeset")[0].splitlines():
        s = ln.strip()
        if not s or s.startswith("*") or s.lower().startswith((".option", ".temp", ".lib", ".param", ".end")):
            continue
        if s.lower().startswith(".include"):
            subs.append(open(s.split(None, 1)[1].strip().strip('"')).read())
            continue
        if TB_SRC.match(s):
            continue
        for a, b in TOP_REN.items():
            s = re.sub(r"(?<![\w.])" + re.escape(a) + r"(?![\w.])", b, s)
        inst.append(s)
    path = os.path.join(out, "deck_top.spice")
    # ngspice node 0 is global also inside subckts (STAGE1/STAGE2 use it); tell netgen the same
    open(path, "w").write(".global 0\n" + "\n".join(subs) + f"\n.subckt DECK_TOP {TOP_PINS}\n" + "\n".join(inst)
                          + "\n.ends\n")
    return path


def netlist_sch(sch, out, subst):
    name = os.path.splitext(os.path.basename(sch))[0]
    r = subprocess.run([XSCHEM, "-x", "-n", "-q", "--tcl", "set top_subckt 1", "-o", out, "-N",
                        name + ".spice", os.path.join(REPO, sch)], cwd=REPO, capture_output=True, text=True)
    path = os.path.join(out, name + ".spice")
    if not os.path.exists(path):
        raise RuntimeError(f"xschem did not write {path}:\n{r.stdout}{r.stderr}")
    text = open(path).read()
    # top_subckt writes the top .subckt line (with its + continuation lines) and .ends as comments
    text = re.sub(r"^\*\*(\.subckt[^\n]*\n)((?:\*\+[^\n]*\n)*)",
                  lambda m: m.group(1) + re.sub(r"^\*\+", "+", m.group(2), flags=re.M), text, flags=re.M)
    text = re.sub(r"^\*\*\.ends", ".ends", text, flags=re.M)
    for a, b in subst.items():
        text = text.replace(a, b)
    open(path, "w").write(text)
    return path, name


def deck_copy(deck, cell, ren, out):
    """Copy of the deck file with nets renamed inside subckt `cell` only."""
    text = open(deck).read()
    m = re.search(r"^\.subckt " + re.escape(cell) + r"\b.*?^\.ends\b[^\n]*\n", text, re.M | re.S)
    if not m:
        raise RuntimeError(f"subckt {cell} not found in {deck}")
    blk = m.group(0)
    for a, b in ren.items():
        blk = re.sub(r"(?<!\w)" + re.escape(a) + r"(?!\w)", b, blk)
    path = os.path.join(out, "deck_" + os.path.basename(deck))
    open(path, "w").write(text[:m.start()] + blk + text[m.end():])
    return path


def judge(rep, extra):
    """PASS only if netgen matched the circuits and every pin difference is a declared probe pin."""
    # the verdict of the requested cell is the LAST one in the report (earlier ones are subcells)
    verdicts = re.findall(r"^Netlists (match uniquely|do not match|match with symmetr\w*)", rep, re.M)
    if not verdicts or verdicts[-1] != "match uniquely" or "property errors" in rep.lower():
        return False, f"top verdict {verdicts[-1] if verdicts else 'none'} or property errors"
    if "Final result: Circuits match uniquely." in rep:
        return True, ""
    bad = []
    sec = rep.split("Subcircuit pins:")[-1].split("Cell pin lists")[0]
    for ln in sec.splitlines():
        if "|" not in ln or set(ln.strip()) <= set("-|= "):
            continue
        left, right = (x.strip() for x in ln.split("|", 1))
        if left.lower() == "gnd" and right in ("(no pin, node is 0)", "0 **Mismatch**"):
            continue                     # deck uses the global ground 0, schematic a GND pin
        if "**Mismatch**" in right or right.startswith("(no pin"):
            bad.append(ln.strip())
        elif left.startswith("(no pin") and right not in extra:
            bad.append(ln.strip())
    return (not bad), "; ".join(bad)


def compare(key):
    p = PAIRS[key]
    out = os.path.join(HERE, "out", key)
    os.makedirs(out, exist_ok=True)
    xs, xcell = netlist_sch(p["sch"], out, p.get("subst", {}))
    deck = deck_top(out) if key == "top" else deck_copy(p["deck"], p["cell"], p.get("ren", {}), out)
    rpt = os.path.join(out, "netgen.rpt")
    r = subprocess.run([NETGEN, "-batch", "lvs", f"{xs} {xcell}", f"{deck} {p['cell']}", SETUP, rpt],
                       cwd=out, capture_output=True, text=True)
    open(os.path.join(out, "netgen.log"), "w").write(r.stdout + r.stderr)
    ok, why = judge(open(rpt).read() if os.path.exists(rpt) else "", p.get("extra", ()))
    return ok, f"{p['sch']} vs {os.path.relpath(deck, REPO)}:{p['cell']}" + (f"  [{why}]" if why else "")


def main():
    refresh_step5()
    keys = sys.argv[1:] or list(PAIRS)
    bad = 0
    for k in keys:
        ok, what = compare(k)
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {k:8s} {what}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
