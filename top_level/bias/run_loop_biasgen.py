#!/usr/bin/env python3
"""Closed-loop run with the real bias generator (biasgen.spice) instead of the ideal bias sources.

Same driver and netlists as the f9 runs (run_closed_loop_f1.py through tools/lvt/run_lvt.py,
low-Vt input pair). After the deck is built, the six ideal sources VBIAS1/2, VCS1/2, VCMS1/2 are
replaced by one BIASGEN instance fed by an ideal IREF, its outputs tied to both stages, with a
decoupling capacitor on each bias line. VBZ stays = VDD.
The --vbias*/--vcs*/--vcms* arguments are therefore ignored.

Block 6 bias:
  --b6-bias iref  the B6IREF block of the driver (ideal current into the 8-unit diode) is removed
                  and vbn_b6/vbp_b6 come from the Block 6 branch of BIASGEN v3 (biasgen.spice)
  otherwise       BIASGEN v2 (biasgen_v2.spice, no Block 6 branch) as in the f12 runs, and the
                  driver's own Block 6 bias (res / ideal) stays
Decoupling: ideal capacitors CDEC (f11/f12), or, when MIM_DECAP is set (flow biasgen_mimdec of
tools/seg/segrun.py, or env MIM_DECAP=1), MIM units of 0.5 pF (sky130_fd_pr__cap_mim_m3_1,
W = L = 15.65 um as tools/mim/run_mim.py) with the top plate on the bias line and the bottom
plate on gnd (vdd for vcs), plus the ideal bottom-plate parasitic CBP_FRAC to ground.
Extra arguments: IREF env (default 1e-6), CDEC env (bias decoupling, default 2p).
All other arguments are passed to run_closed_loop_f1.py unchanged.
Status: SIMULATED_NOT_FINAL_PASS.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.join(os.path.dirname(HERE), "closed_loop")
sys.path.insert(0, os.path.join(CL, "tools", "lvt"))
sys.path.insert(0, CL)
import run_lvt                      # noqa: E402
import run_closed_loop_f1 as r      # noqa: E402

IREF = os.environ.get("IREF", "1e-6")
CDEC = os.environ.get("CDEC", "2p")
MIM_DECAP = os.environ.get("MIM_DECAP", "0") == "1"
CBP_FRAC = float(os.environ.get("CBP_FRAC", "0.02"))
MIM, U_BIG, C_BIG = "sky130_fd_pr__cap_mim_m3_1", 15.65, 0.5e-12
NAMES = ("VBIAS1", "VBIAS2", "VCS1", "VCS2", "VCMS1", "VCMS2")
B6IREF = re.compile(r"^\* B6IREF begin.*?^\* B6IREF end\n", re.M | re.S)

_orig_build = r.build_deck


def _val(s):
    m = re.fullmatch(r"([0-9.eE+-]+)([fpnu]?)", s.strip())
    return float(m.group(1)) * {"": 1, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6}[m.group(2)]


def decap(name, top, bot):
    if not MIM_DECAP:
        return f"{name} {top} {bot} {CDEC}\n"
    n = round(_val(CDEC) / C_BIG)
    if n < 1 or abs(n * C_BIG - _val(CDEC)) > 1e-15:
        raise RuntimeError(f"CDEC {CDEC} is not a multiple of 0.5 pF")
    line = f"X{name} {top} {bot} {MIM} W={U_BIG} L={U_BIG} MF={n} m={n}\n"
    if bot != "0":                          # bottom plate on gnd: its parasitic is shorted
        line += f"CBP_{name} {bot} 0 {CBP_FRAC * n * C_BIG:.4g}\n"
    return line


def build_deck(cfg):
    text, names = _orig_build(cfg)          # run_closed_loop_f1.build_deck returns (deck, names)
    for n in NAMES:
        pat = re.compile(rf"^{n} \S+ 0 \S+\n", re.M)
        if len(pat.findall(text)) != 1:
            raise RuntimeError(f"ideal source {n} not found exactly once")
        text = pat.sub("", text)
    nb6 = len(B6IREF.findall(text))
    if nb6 > 1:
        raise RuntimeError("B6IREF block found more than once")
    if STEP5 and not nb6:
        raise RuntimeError("step 5 needs --b6-bias iref")
    if nb6:
        text = B6IREF.sub("* Block 6 bias vbn_b6/vbp_b6 from BIASGEN v3 (see bias generator block)\n", text)
        inc, inst = "biasgen.spice", "XBG vdd nref vbias_g vcms_g vcs_g vbn_b6 vbp_b6 0 BIASGEN"
        if STEP5:                           # v4: + the two CMFB_OUT reference currents
            inc, inst = "biasgen_v4.spice", "XBG vdd nref vbias_g vcms_g vcs_g vbn_b6 vbp_b6 icm1 icm2 0 BIASGEN_V4"
            text = _sub_once(text, r"^(X1 .*) (STAGE1)$", r"\1 icm1 \2", expand=True)
            text = _sub_once(text, r"^(X2 .*) (STAGE2)$", r"\1 icm2 \2", expand=True)
    else:
        inc, inst = "biasgen_v2.spice", "XBG vdd nref vbias_g vcms_g vcs_g 0 BIASGEN_V2"
    block = (f"* ---- bias generator (replaces the ideal VBIAS/VCS/VCMS sources) ----\n"
             f".include {os.path.join(HERE, inc)}\n"
             f"IREF vdd nref {IREF}\n{inst}\n"
             "VTB1 vbias1 vbias_g 0\nVTB2 vbias2 vbias_g 0\nVTS1 vcs1 vcs_g 0\n"
             "VTS2 vcs2 vcs_g 0\nVTM1 vcms1 vcms_g 0\nVTM2 vcms2 vcms_g 0\n"
             + decap("CDB", "vbias_g", "0") + decap("CDS", "vcs_g", "vdd") + decap("CDM", "vcms_g", "0"))
    anchor = "VBZL vbz_l 0"
    if text.count(anchor) != 1:
        raise RuntimeError("VBZL anchor not found")
    text = text.replace(anchor, block + anchor)
    if VCM_DIV:
        text = _sub_once(text, r"^VCM vcm 0 \S+\n", vcm_block())
    if PROT:
        for side in ("p", "n"):
            pat = rf"^(VIN{side.upper()}) vin_{side} 0 (SIN\(.*\))\n"
            m = re.search(pat, text, re.M)
            if not m:
                raise RuntimeError(f"input source VIN{side.upper()} not found")
            text = _sub_once(text, pat, prot_block(side, m.group(1), m.group(2)))
    return text, names


# ---- step 4 (flow biasgen_step4): on-chip VCM and input overvoltage protection ----
# VCM = (VREFP + VREFN) / 2 from two equal resistors between the reference lines (VREFP/VREFN come
# in through the shared analog lines), decoupled by MIM units on vcm. The resistors are ideal with the
# tc of xhigh_po (equal tc, so the ratio and VCM do not move with temperature); to be replaced by
# sky130_fd_pr__res_xhigh_po units in the schematic.
# Input protection on INP/INN: series resistor RPROT from the pad node vin_*_pad to vin_*, clamp
# diodes vin_* -> vdd (pd2nw, p+ in nwell) and gnd -> vin_* (pw2nd, n+ in pwell), area 4 um2 each.
VCM_DIV = os.environ.get("VCM_DIV", "0") == "1"
PROT = os.environ.get("PROT", "0") == "1"
RVCM = float(os.environ.get("RVCM", "50e3"))
NVCM = int(os.environ.get("NVCM", "20"))           # MIM units of 0.5 pF on vcm (20 = 10 pF)
RPROT = float(os.environ.get("RPROT", "1e3"))
DAREA = float(os.environ.get("DAREA", "4"))


def _sub_once(text, pat, new, expand=False):
    p = re.compile(pat, re.M)
    if len(p.findall(text)) != 1:
        raise RuntimeError(f"pattern {pat!r} not found exactly once")
    return p.sub((lambda m: m.expand(new)) if expand else (lambda _m: new), text)


def vcm_block():
    if STEP5:          # real xhigh_po resistors (body on gnd), terminal order M P B as Xschem writes it
        res = (f"XRVCMA vcm vrefp 0 {XHP} L={xhp_len(RVCM):.3f} mult=1\n"
               f"XRVCMB vrefn vcm 0 {XHP} L={xhp_len(RVCM):.3f} mult=1\n")
    else:
        res = (f"RVCMA vrefp vcm {RVCM:.6e} tc1=-1.47e-3 tc2=2.7e-6\n"
               f"RVCMB vcm vrefn {RVCM:.6e} tc1=-1.47e-3 tc2=2.7e-6\n")
    return ("* ---- on-chip VCM: divider between VREFP and VREFN + MIM decoupling (step 4) ----\n"
            + res + f"XCVCM vcm 0 {MIM} W={U_BIG} L={U_BIG} MF={NVCM} m={NVCM}\n")


# PROT_CLAMP selects the clamp devices:
#   mos    (default) off MOSFETs: nfet drain on vin_*, gate = source = body = gnd, and pfet drain on
#          vin_*, gate = source = body = vdd. Their drain junctions are the clamp diodes (BSIM4
#          junction model), the channel adds a snap-back-free path. The PDK diode cells
#          (pw2nd/pd2nw) stopped the closed-loop transient ("Timestep too small" in Block 6) in
#          the first step-4 runs (2026-11-30, sim_out/seg_invalid_step4).
#   diode  pd2nw / pw2nd diode cells, area DAREA um2 (kept for reference)
#   none   series resistor only (control case)
PROT_CLAMP = os.environ.get("PROT_CLAMP", "mos")
CLAMP_WN, CLAMP_WP, CLAMP_L = 10, 20, 0.5


def _junc(w):                 # drain/source junction geometry (0.29 um diffusion, as the other devices)
    return f"ad={0.29 * w:g} as={0.29 * w:g} pd={2 * (w + 0.29):g} ps={2 * (w + 0.29):g}"


def _junc5(w):                # step 5: device line tail exactly as Xschem writes it for the clamps
    return (f"nf=1 ad={0.29 * w:g} as={0.29 * w:g} pd={2 * (w + 0.29):g} ps={2 * (w + 0.29):g} "
            f"nrd={0.29 / w:g} nrs={0.29 / w:g} sa=0 sb=0 sd=0 mult=1")


def prot_block(side, name, src):
    if STEP5:     # 1 kOhm res_high_po_1p41 (L from rcon 254.77 + 230.05 Ohm/um), clamps as in the schematic
        return (f"* ---- input overvoltage protection on IN{side.upper()} (step 5) ----\n"
                f"{name} vin_{side}_pad 0 {src}\n"
                f"XRPROT_{side} vin_{side} vin_{side}_pad 0 sky130_fd_pr__res_high_po_1p41 "
                f"L={(RPROT - 254.77) / 230.05:.3f} mult=1\n"
                f"XMCN_{side} vin_{side} 0 0 0 sky130_fd_pr__nfet_01v8 L={CLAMP_L} W={CLAMP_WN} {_junc5(CLAMP_WN)}\n"
                f"XMCP_{side} vin_{side} vdd vdd vdd sky130_fd_pr__pfet_01v8 L={CLAMP_L} W={CLAMP_WP} "
                f"{_junc5(CLAMP_WP)}\n")
    per = 4 * DAREA ** 0.5
    s = (f"* ---- input overvoltage protection on IN{side.upper()} (step 4, clamp {PROT_CLAMP}) ----\n"
         f"{name} vin_{side}_pad 0 {src}\n"
         f"RPROT_{side} vin_{side}_pad vin_{side} {RPROT:.6e}\n")
    if PROT_CLAMP == "diode":
        s += (f"XDPV_{side} vin_{side} vdd sky130_fd_pr__diode_pd2nw_05v5 area={DAREA:g} perim={per:g}\n"
              f"XDPG_{side} 0 vin_{side} sky130_fd_pr__diode_pw2nd_05v5 area={DAREA:g} perim={per:g}\n")
    elif PROT_CLAMP == "mos":
        s += (f"XMCN_{side} vin_{side} 0 0 0 sky130_fd_pr__nfet_01v8 L={CLAMP_L} W={CLAMP_WN} nf=1 {_junc(CLAMP_WN)} m=1 mult=1\n"
              f"XMCP_{side} vin_{side} vdd vdd vdd sky130_fd_pr__pfet_01v8 L={CLAMP_L} W={CLAMP_WP} nf=1 {_junc(CLAMP_WP)} m=1 mult=1\n")
    elif PROT_CLAMP != "none":
        raise RuntimeError(f"unknown PROT_CLAMP {PROT_CLAMP}")
    return s


# ---- step 5 (flow biasgen_step5): no ideal source or resistor left inside the modulator ----
# Every deck up to step 4 had, inside CMFB_OUT of both integrators, an ideal 10 uA source IREF_CM
# (vdd -> diode XNB) and two ideal 200 kOhm sense resistors RSP/RSN; the VCM divider used ideal
# resistors. Step 5:
#   - IREF_CM is removed; the diode node nbias becomes a new CMFB_OUT pin, brought out of STAGE1/2
#     as pin icm and fed by the 10 uA mirrors XMP4/XMP5 of BIASGEN v4 (biasgen_v4.spice);
#   - RSP/RSN and the VCM resistors become sky130_fd_pr__res_xhigh_po_0p35 (W 0.35 um, 2 kOhm/sq,
#     end resistance rcon of the PDK model), length from xhp_len(), body on gnd.
# Built in its own directories (build/step5_lvt, step5_mim, spice_step5), so runs of the older
# flows that re-read build/spice_mim at every segment are not touched.
STEP5 = os.environ.get("STEP5", "0") == "1"
XHP = "sky130_fd_pr__res_xhigh_po_0p35"
RSENSE = 200e3
_W_XHP = 0.35


def xhp_len(r_ohm):
    """Length (um) of one res_xhigh_po_0p35 for resistance r_ohm at nominal (rsheet 2000, rcon)."""
    rcon = -46.62 / _W_XHP ** 2 + 331.73 / _W_XHP + 20.576
    return (r_ohm - rcon) * _W_XHP / 2000.0


def _cmout(text):
    text = _sub_once(text, r"^(\.subckt S[12]_CMFB_OUT_\w+ VDD GND OUT_P OUT_N VCM)\b.*$", r"\1 nbias",
                     expand=True)
    text = _sub_once(text, r"^IREF_CM VDD nbias \S+\n", "")
    for s in ("P", "N"):
        text = _sub_once(text, rf"^RS{s} OUT_{s} sense \S+$",
                         f"XRS{s} sense OUT_{s} GND {XHP} L={xhp_len(RSENSE):.3f} mult=1")
    text = _sub_once(text, r"^(X\w+ vdd 0 \S+ \S+ vcm) (S[12]_CMFB_OUT_\w+)$", r"\1 icm \2", expand=True)
    text = _sub_once(text, r"^(\.subckt STAGE[12] .*)$", r"\1 icm", expand=True)
    return text


def step5_build(src):
    dst = os.path.join(CL, "build", "spice_step5")
    os.makedirs(dst, exist_ok=True)
    for fname in sorted(os.listdir(src)):
        if not fname.endswith(".spice"):
            continue
        text = open(os.path.join(src, fname)).read()
        if fname in ("stage1_core.spice", "stage2_core.spice"):
            text = _cmout(text)
        open(os.path.join(dst, fname), "w", newline="\n").write(text)
    return dst


def main():
    r.SPICE_DIR = run_lvt.build()
    r.build_deck = build_deck
    sys.argv = ["run_closed_loop_f1.py"] + sys.argv[1:]
    r.main()


if __name__ == "__main__":
    main()
