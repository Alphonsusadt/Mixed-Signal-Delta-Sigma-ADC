#!/usr/bin/env python3
"""Task 11: write the chip-level Xschem schematics from the step-5 circuit (label-connected).

  top_level/xschem/BIASGEN.sch/.sym      bias generator v4 (= top_level/bias/biasgen_v4.spice:
                                         v3 + two 10 uA CMFB_OUT references), one IREF input
  top_level/xschem/SD_TOP_CHIP.sch/.sym  the modulator as delivered to the harness: two
                                         SD_STAGE_CHIP integrators, FB_SAMP_CHIP feedback samplers
                                         (swapped DAC inputs), StrongARM + buffers + SR latch,
                                         1-bit DAC, Block 6 NONOV + comparator clock inverters,
                                         BIASGEN + MIM decoupling, on-chip VCM divider, input
                                         protection (series poly resistor + off-MOS clamps)
Values and connections are those of the closed-loop deck of flow biasgen_step5
(top_level/bias/run_loop_biasgen.py, tools/seg/segrun.py); top_level/xschem/verify/ checks it.
Run inside IIC-OSIC-TOOLS:  python3 top_level/xschem/tools/gen_chip.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import schgen as g  # noqa: E402

XS = os.path.join(g.REPO, "top_level", "xschem")
L_RVCM = 8.647      # res_xhigh_po_0p35, 50 kOhm (run_loop_biasgen.xhp_len(50e3))
L_RPROT = 3.239     # res_high_po_1p41, 1 kOhm: (1000 - rcon 254.77) / 230.05 Ohm/um
BG_PINS_L = ["vdd", "nref"]
BG_PINS_R = ["vbias", "vcms", "vcs", "vbn_b6", "vbp_b6", "icm1", "icm2"]
BG_PINS_B = ["gnd"]


def biasgen():
    s = g.Sch()
    s.text("BIASGEN (v4): one reference current IREF into nref, mirrored by identical units "
           "(IREF/4, W4/W8 x L8) into diode replicas of the OTA bias devices", -200, -760, 0.45)
    s.text("vbias 6 uA (24 u) | vcms 16 uA (64 u) | vcs 13 uA (52 u) | Block 6 vbn/vbp 7 uA (28 u) | "
           "icm1, icm2 10 uA each (40 u) to CMFB_OUT of stage 1 / 2", -200, -720, 0.35)
    for i, p in enumerate(BG_PINS_L + BG_PINS_R + BG_PINS_B):
        s.pin("iopin", -600, -600 + 40 * i, p)
    m = s.mos
    # reference input and PMOS gate line pg
    m("nfet_01v8", "MN0", -200, -400, "nref", "nref", "gnd", "gnd", 4, 8, 4)
    m("nfet_01v8", "MN1", 0, -400, "pg", "nref", "gnd", "gnd", 4, 8, 4)
    m("pfet_01v8", "MP0", 200, -400, "pg", "pg", "vdd", "vdd", 8, 8, 4)
    m("nfet_01v8", "MN2", 400, -400, "vcs", "nref", "gnd", "gnd", 4, 8, 52)
    # PMOS mirror outputs
    m("pfet_01v8", "MP1", -200, -150, "vbias", "pg", "vdd", "vdd", 8, 8, 24)
    m("pfet_01v8", "MP2", 0, -150, "vcms", "pg", "vdd", "vdd", 8, 8, 64)
    m("pfet_01v8", "MP3", 200, -150, "vbn_b6", "pg", "vdd", "vdd", 8, 8, 28)
    m("pfet_01v8", "MP4", 400, -150, "icm1", "pg", "vdd", "vdd", 8, 8, 40)
    m("pfet_01v8", "MP5", 600, -150, "icm2", "pg", "vdd", "vdd", 8, 8, 40)
    # diode replicas
    m("nfet_01v8", "R3", -200, 100, "vbias", "vbias", "gnd", "gnd", 8, 2, 4)
    m("nfet_01v8", "R11", 0, 100, "vcms", "vcms", "gnd", "gnd", 40, 1, 1)
    m("pfet_01v8", "R13", 200, 100, "vcs", "vcs", "vdd", "vdd", 480, 1.2, 4)
    # Block 6 current-starved delay bias
    m("nfet_01v8", "B6N1", 400, 100, "vbn_b6", "vbn_b6", "gnd", "gnd", 0.5, 1, 8)
    m("nfet_01v8", "B6N2", 600, 100, "vbp_b6", "vbn_b6", "gnd", "gnd", 0.5, 1, 8)
    m("pfet_01v8", "B6P1", 800, 100, "vbp_b6", "vbp_b6", "vdd", "vdd", 1, 1, 8)
    s.save(os.path.join(XS, "BIASGEN.sch"))
    g.box_symbol(os.path.join(XS, "BIASGEN.sym"), "BIASGEN (v4)", BG_PINS_L, BG_PINS_R, bottom=BG_PINS_B)


TOP_L = ["inp", "inn", "vrefp", "vrefn", "iref", "clkm", "rst", "rstb"]
TOP_R = ["q", "qb"]
TOP_T = ["vdd"]
TOP_B = ["gnd"]


def top():
    s = g.Sch()
    s.text("SD_TOP_CHIP: 2nd-order 1-bit SC delta-sigma modulator, SKY130, as delivered to the harness", -800, -1500, 0.7)
    s.text("Pins: inp/inn analog inputs (pads), vrefp/vrefn DAC references (shared analog lines), iref bias "
           "reference current (sink into nref), clkm 4 MHz master clock, rst/rstb integrator reset, q/qb bitstream",
           -800, -1440, 0.4)
    s.text("No ideal element inside. Netlist checked against the closed-loop deck: top_level/xschem/verify/",
           -800, -1405, 0.4)
    for i, p in enumerate(TOP_L + TOP_R + TOP_T + TOP_B):
        s.pin("iopin", -1100, -1300 + 40 * i, p)
    st = "top_level/xschem/SD_STAGE_CHIP.sym"
    fb = "top_level/xschem/FB_SAMP_CHIP.sym"
    ph = ["phi1", "phi1b", "phi2", "phi2b"]
    # integrators
    s.text("Integrator 1", -300, -400, 0.55)
    s.inst(st, 0, 0, "name=X1", ["vin_p", "vin_n", "o1_p", "o1_n", "s1_p", "s1_n"] + ph +
           ["rst", "rstb", "vdd", "vcm", "vcms", "vbias", "vcs", "vdd", "vdd", "gnd", "icm1"])
    s.text("Integrator 2", 700, -400, 0.55)
    s.inst(st, 1000, 0, "name=X2", ["o1_p", "o1_n", "o2_p", "o2_n", "s2_p", "s2_n"] + ph +
           ["rst", "rstb", "vdd", "vcm", "vcms", "vbias", "vcs", "vdd", "vdd", "gnd", "icm2"])
    # DAC feedback samplers (swapped: dac_n into the + summing node)
    s.text("DAC feedback samplers (swapped branch)", -300, 450, 0.45)
    s.inst(fb, 0, 700, "name=XFB1", ["dac_n", "dac_p", "s1_p", "s1_n"] + ph + ["vcm", "vdd", "gnd"])
    s.inst(fb, 1000, 700, "name=XFB2", ["dac_n", "dac_p", "s2_p", "s2_n"] + ph + ["vcm", "vdd", "gnd"])
    # quantizer and DAC
    s.text("Block 3: StrongARM, buffers, SR latch; Block 4: 1-bit DAC", 1700, -400, 0.45)
    s.inst("blocks/03_StrongARM/xschem/StrongARM.sym", 1900, 0, "name=XCMP",
           ["vdd", "clk", "cmp_p", "cmp_n", "o2_p", "o2_n", "gnd"])
    s.inst("blocks/04_1Bit_DAC/xschem/BUF_B01.sym", 2300, -150, "name=XBP", ["vdd", "cmp_p", "p_buf", "gnd"])
    s.inst("blocks/04_1Bit_DAC/xschem/BUF_B01.sym", 2300, 150, "name=XBN", ["vdd", "cmp_n", "n_buf", "gnd"])
    s.inst("blocks/03_StrongARM/xschem/SR_Latch.sym", 2700, 0, "name=XSR", ["p_buf", "n_buf", "q", "qb", "gnd", "vdd"])
    s.inst("blocks/04_1Bit_DAC/xschem/DAC_1bit.sym", 3100, 0, "name=XDAC",
           ["vrefp", "vrefn", "q", "qb", "vdd", "gnd", "dac_p", "dac_n"])
    # Block 6 clock generator and comparator clock (phi2b through two inverters)
    s.text("Block 6: NONOV clock generator, comparator clock = phi2b through 2 inverters", 1700, -1000, 0.45)
    s.inst("blocks/06_Clock_gen/xschem/B6_NONOV.sym", 1900, -800, "name=XNONOV",
           ["clkm"] + ph + ["vdd", "vbp_b6", "gnd", "vbn_b6"])
    s.inst("blocks/06_Clock_gen/xschem/B6_INV.sym", 2400, -800, "name=XCI1", ["phi2b", "clkc1", "vdd", "gnd"])
    s.inst("blocks/06_Clock_gen/xschem/B6_INV.sym", 2700, -800, "name=XCI2", ["clkc1", "clk", "vdd", "gnd"])
    # bias generator + MIM decoupling (4 x 0.5 pF each; vcs decoupled to vdd)
    s.text("Bias generator (from IREF) and MIM decoupling", -300, -1100, 0.45)
    s.inst("top_level/xschem/BIASGEN.sym", 0, -800, "name=XBG",
           ["vdd", "iref", "vbias", "vcms", "vcs", "vbn_b6", "vbp_b6", "icm1", "icm2", "gnd"])
    s.mim("CDB", 400, -900, "vbias", "gnd", 4)
    s.mim("CDS", 550, -900, "vcs", "vdd", 4)
    s.cap("CBP_CDS", 700, -900, "vdd", "gnd", "4e-14")
    s.mim("CDM", 850, -900, "vcms", "gnd", 4)
    # on-chip VCM = (VREFP + VREFN) / 2
    s.text("On-chip VCM: 2 x 50 kOhm xhigh_po between VREFP and VREFN, 10 pF MIM", -1100, 1200, 0.45)
    s.res("res_xhigh_po_0p35", "RVCMA", -900, 1400, "vrefp", "vcm", "gnd", L_RVCM)
    s.res("res_xhigh_po_0p35", "RVCMB", -700, 1400, "vcm", "vrefn", "gnd", L_RVCM)
    s.mim("CVCM", -500, 1400, "vcm", "gnd", 20)
    # input protection
    s.text("Input protection: 1 kOhm high_po series resistor + off-MOS clamps to vdd / gnd", 0, 1200, 0.45)
    for i, (sd, pad) in enumerate((("p", "inp"), ("n", "inn"))):
        x = 100 + 700 * i
        vin = f"vin_{sd}"
        s.res("res_high_po_1p41", f"RPROT_{sd}", x, 1400, pad, vin, "gnd", L_RPROT)
        s.mos("nfet_01v8", f"MCN_{sd}", x + 200, 1400, vin, "gnd", "gnd", "gnd", 10, 0.5, 1)
        s.mos("pfet_01v8", f"MCP_{sd}", x + 400, 1400, vin, "vdd", "vdd", "vdd", 20, 0.5, 1)
    s.save(os.path.join(XS, "SD_TOP_CHIP.sch"))
    g.box_symbol(os.path.join(XS, "SD_TOP_CHIP.sym"), "SD_TOP_CHIP", TOP_L, TOP_R, TOP_T, TOP_B)


if __name__ == "__main__":
    biasgen()
    top()
    print("wrote BIASGEN.sch/.sym, SD_TOP_CHIP.sch/.sym")
