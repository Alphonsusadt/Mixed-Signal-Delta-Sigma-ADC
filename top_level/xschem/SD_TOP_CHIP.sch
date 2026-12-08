v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
T {SD_TOP_CHIP: 2nd-order 1-bit SC delta-sigma modulator, SKY130, as delivered to the harness} -800 -1500 0 0 0.7 0.7 {}
T {Pins: inp/inn analog inputs (pads), vrefp/vrefn DAC references (shared analog lines), iref bias reference current (sink into nref), clkm 4 MHz master clock, rst/rstb integrator reset, q/qb bitstream} -800 -1440 0 0 0.4 0.4 {}
T {No ideal element inside. Netlist checked against the closed-loop deck: top_level/xschem/verify/} -800 -1405 0 0 0.4 0.4 {}
C {iopin.sym} -1100 -1300 0 0 {name=P1 lab=inp}
C {iopin.sym} -1100 -1260 0 0 {name=P2 lab=inn}
C {iopin.sym} -1100 -1220 0 0 {name=P3 lab=vrefp}
C {iopin.sym} -1100 -1180 0 0 {name=P4 lab=vrefn}
C {iopin.sym} -1100 -1140 0 0 {name=P5 lab=iref}
C {iopin.sym} -1100 -1100 0 0 {name=P6 lab=clkm}
C {iopin.sym} -1100 -1060 0 0 {name=P7 lab=rst}
C {iopin.sym} -1100 -1020 0 0 {name=P8 lab=rstb}
C {iopin.sym} -1100 -980 0 0 {name=P9 lab=q}
C {iopin.sym} -1100 -940 0 0 {name=P10 lab=qb}
C {iopin.sym} -1100 -900 0 0 {name=P11 lab=vdd}
C {iopin.sym} -1100 -860 0 0 {name=P12 lab=gnd}
T {Integrator 1} -300 -400 0 0 0.55 0.55 {}
C {top_level/xschem/SD_STAGE_CHIP.sym} 0 0 0 0 {name=X1}
N -250 -40 -270 -40 {lab=vin_p}
C {lab_pin.sym} -270 -40 0 0 {name=l13 lab=vin_p}
N -250 40 -270 40 {lab=vin_n}
C {lab_pin.sym} -270 40 0 0 {name=l14 lab=vin_n}
N 250 -40 270 -40 {lab=o1_p}
C {lab_pin.sym} 270 -40 2 0 {name=l15 lab=o1_p}
N 250 40 270 40 {lab=o1_n}
C {lab_pin.sym} 270 40 2 0 {name=l16 lab=o1_n}
N -100 150 -100 170 {lab=s1_p}
C {lab_pin.sym} -100 170 1 0 {name=l17 lab=s1_p}
N 100 150 100 170 {lab=s1_n}
C {lab_pin.sym} 100 170 1 0 {name=l18 lab=s1_n}
N -195 -150 -195 -170 {lab=phi1}
C {lab_pin.sym} -195 -170 3 0 {name=l19 lab=phi1}
N -165 -150 -165 -170 {lab=phi1b}
C {lab_pin.sym} -165 -170 3 0 {name=l20 lab=phi1b}
N -135 -150 -135 -170 {lab=phi2}
C {lab_pin.sym} -135 -170 3 0 {name=l21 lab=phi2}
N -105 -150 -105 -170 {lab=phi2b}
C {lab_pin.sym} -105 -170 3 0 {name=l22 lab=phi2b}
N -75 -150 -75 -170 {lab=rst}
C {lab_pin.sym} -75 -170 3 0 {name=l23 lab=rst}
N -45 -150 -45 -170 {lab=rstb}
C {lab_pin.sym} -45 -170 3 0 {name=l24 lab=rstb}
N -15 -150 -15 -170 {lab=vdd}
C {lab_pin.sym} -15 -170 3 0 {name=l25 lab=vdd}
N 15 -150 15 -170 {lab=vcm}
C {lab_pin.sym} 15 -170 3 0 {name=l26 lab=vcm}
N 45 -150 45 -170 {lab=vcms}
C {lab_pin.sym} 45 -170 3 0 {name=l27 lab=vcms}
N 75 -150 75 -170 {lab=vbias}
C {lab_pin.sym} 75 -170 3 0 {name=l28 lab=vbias}
N 105 -150 105 -170 {lab=vcs}
C {lab_pin.sym} 105 -170 3 0 {name=l29 lab=vcs}
N 135 -150 135 -170 {lab=vdd}
C {lab_pin.sym} 135 -170 3 0 {name=l30 lab=vdd}
N 165 -150 165 -170 {lab=vdd}
C {lab_pin.sym} 165 -170 3 0 {name=l31 lab=vdd}
N 195 -150 195 -170 {lab=gnd}
C {lab_pin.sym} 195 -170 3 0 {name=l32 lab=gnd}
N -195 150 -195 170 {lab=icm1}
C {lab_pin.sym} -195 170 1 0 {name=l33 lab=icm1}
T {Integrator 2} 700 -400 0 0 0.55 0.55 {}
C {top_level/xschem/SD_STAGE_CHIP.sym} 1000 0 0 0 {name=X2}
N 750 -40 730 -40 {lab=o1_p}
C {lab_pin.sym} 730 -40 0 0 {name=l34 lab=o1_p}
N 750 40 730 40 {lab=o1_n}
C {lab_pin.sym} 730 40 0 0 {name=l35 lab=o1_n}
N 1250 -40 1270 -40 {lab=o2_p}
C {lab_pin.sym} 1270 -40 2 0 {name=l36 lab=o2_p}
N 1250 40 1270 40 {lab=o2_n}
C {lab_pin.sym} 1270 40 2 0 {name=l37 lab=o2_n}
N 900 150 900 170 {lab=s2_p}
C {lab_pin.sym} 900 170 1 0 {name=l38 lab=s2_p}
N 1100 150 1100 170 {lab=s2_n}
C {lab_pin.sym} 1100 170 1 0 {name=l39 lab=s2_n}
N 805 -150 805 -170 {lab=phi1}
C {lab_pin.sym} 805 -170 3 0 {name=l40 lab=phi1}
N 835 -150 835 -170 {lab=phi1b}
C {lab_pin.sym} 835 -170 3 0 {name=l41 lab=phi1b}
N 865 -150 865 -170 {lab=phi2}
C {lab_pin.sym} 865 -170 3 0 {name=l42 lab=phi2}
N 895 -150 895 -170 {lab=phi2b}
C {lab_pin.sym} 895 -170 3 0 {name=l43 lab=phi2b}
N 925 -150 925 -170 {lab=rst}
C {lab_pin.sym} 925 -170 3 0 {name=l44 lab=rst}
N 955 -150 955 -170 {lab=rstb}
C {lab_pin.sym} 955 -170 3 0 {name=l45 lab=rstb}
N 985 -150 985 -170 {lab=vdd}
C {lab_pin.sym} 985 -170 3 0 {name=l46 lab=vdd}
N 1015 -150 1015 -170 {lab=vcm}
C {lab_pin.sym} 1015 -170 3 0 {name=l47 lab=vcm}
N 1045 -150 1045 -170 {lab=vcms}
C {lab_pin.sym} 1045 -170 3 0 {name=l48 lab=vcms}
N 1075 -150 1075 -170 {lab=vbias}
C {lab_pin.sym} 1075 -170 3 0 {name=l49 lab=vbias}
N 1105 -150 1105 -170 {lab=vcs}
C {lab_pin.sym} 1105 -170 3 0 {name=l50 lab=vcs}
N 1135 -150 1135 -170 {lab=vdd}
C {lab_pin.sym} 1135 -170 3 0 {name=l51 lab=vdd}
N 1165 -150 1165 -170 {lab=vdd}
C {lab_pin.sym} 1165 -170 3 0 {name=l52 lab=vdd}
N 1195 -150 1195 -170 {lab=gnd}
C {lab_pin.sym} 1195 -170 3 0 {name=l53 lab=gnd}
N 805 150 805 170 {lab=icm2}
C {lab_pin.sym} 805 170 1 0 {name=l54 lab=icm2}
T {DAC feedback samplers (swapped branch)} -300 450 0 0 0.45 0.45 {}
C {top_level/xschem/FB_SAMP_CHIP.sym} 0 700 0 0 {name=XFB1}
N -150 680 -170 680 {lab=dac_n}
C {lab_pin.sym} -170 680 0 0 {name=l55 lab=dac_n}
N -150 720 -170 720 {lab=dac_p}
C {lab_pin.sym} -170 720 0 0 {name=l56 lab=dac_p}
N -100 620 -100 600 {lab=s1_p}
C {lab_pin.sym} -100 600 3 0 {name=l57 lab=s1_p}
N 100 620 100 600 {lab=s1_n}
C {lab_pin.sym} 100 600 3 0 {name=l58 lab=s1_n}
N -135 800 -135 820 {lab=phi1}
C {lab_pin.sym} -135 820 1 0 {name=l59 lab=phi1}
N -90 800 -90 820 {lab=phi1b}
C {lab_pin.sym} -90 820 1 0 {name=l60 lab=phi1b}
N -45 800 -45 820 {lab=phi2}
C {lab_pin.sym} -45 820 1 0 {name=l61 lab=phi2}
N 0 800 0 820 {lab=phi2b}
C {lab_pin.sym} 0 820 1 0 {name=l62 lab=phi2b}
N 45 800 45 820 {lab=vcm}
C {lab_pin.sym} 45 820 1 0 {name=l63 lab=vcm}
N 90 800 90 820 {lab=vdd}
C {lab_pin.sym} 90 820 1 0 {name=l64 lab=vdd}
N 135 800 135 820 {lab=gnd}
C {lab_pin.sym} 135 820 1 0 {name=l65 lab=gnd}
C {top_level/xschem/FB_SAMP_CHIP.sym} 1000 700 0 0 {name=XFB2}
N 850 680 830 680 {lab=dac_n}
C {lab_pin.sym} 830 680 0 0 {name=l66 lab=dac_n}
N 850 720 830 720 {lab=dac_p}
C {lab_pin.sym} 830 720 0 0 {name=l67 lab=dac_p}
N 900 620 900 600 {lab=s2_p}
C {lab_pin.sym} 900 600 3 0 {name=l68 lab=s2_p}
N 1100 620 1100 600 {lab=s2_n}
C {lab_pin.sym} 1100 600 3 0 {name=l69 lab=s2_n}
N 865 800 865 820 {lab=phi1}
C {lab_pin.sym} 865 820 1 0 {name=l70 lab=phi1}
N 910 800 910 820 {lab=phi1b}
C {lab_pin.sym} 910 820 1 0 {name=l71 lab=phi1b}
N 955 800 955 820 {lab=phi2}
C {lab_pin.sym} 955 820 1 0 {name=l72 lab=phi2}
N 1000 800 1000 820 {lab=phi2b}
C {lab_pin.sym} 1000 820 1 0 {name=l73 lab=phi2b}
N 1045 800 1045 820 {lab=vcm}
C {lab_pin.sym} 1045 820 1 0 {name=l74 lab=vcm}
N 1090 800 1090 820 {lab=vdd}
C {lab_pin.sym} 1090 820 1 0 {name=l75 lab=vdd}
N 1135 800 1135 820 {lab=gnd}
C {lab_pin.sym} 1135 820 1 0 {name=l76 lab=gnd}
T {Block 3: StrongARM, buffers, SR latch; Block 4: 1-bit DAC} 1700 -400 0 0 0.45 0.45 {}
C {blocks/03_StrongARM/xschem/StrongARM.sym} 1900 0 0 0 {name=XCMP}
N 1950 -30 1950 -50 {lab=vdd}
C {lab_pin.sym} 1950 -50 3 0 {name=l77 lab=vdd}
N 1750 -30 1750 -50 {lab=clk}
C {lab_pin.sym} 1750 -50 3 0 {name=l78 lab=clk}
N 1950 -10 1970 -10 {lab=cmp_p}
C {lab_pin.sym} 1970 -10 2 0 {name=l79 lab=cmp_p}
N 1950 10 1970 10 {lab=cmp_n}
C {lab_pin.sym} 1970 10 2 0 {name=l80 lab=cmp_n}
N 1750 -10 1730 -10 {lab=o2_p}
C {lab_pin.sym} 1730 -10 0 0 {name=l81 lab=o2_p}
N 1750 10 1730 10 {lab=o2_n}
C {lab_pin.sym} 1730 10 0 0 {name=l82 lab=o2_n}
N 1950 30 1950 50 {lab=gnd}
C {lab_pin.sym} 1950 50 1 0 {name=l83 lab=gnd}
C {blocks/04_1Bit_DAC/xschem/BUF_B01.sym} 2300 -150 0 0 {name=XBP}
N 2280 -230 2280 -250 {lab=vdd}
C {lab_pin.sym} 2280 -250 3 0 {name=l84 lab=vdd}
N 2220 -150 2200 -150 {lab=cmp_p}
C {lab_pin.sym} 2200 -150 0 0 {name=l85 lab=cmp_p}
N 2380 -150 2400 -150 {lab=p_buf}
C {lab_pin.sym} 2400 -150 2 0 {name=l86 lab=p_buf}
N 2280 -70 2280 -50 {lab=gnd}
C {lab_pin.sym} 2280 -50 1 0 {name=l87 lab=gnd}
C {blocks/04_1Bit_DAC/xschem/BUF_B01.sym} 2300 150 0 0 {name=XBN}
N 2280 70 2280 50 {lab=vdd}
C {lab_pin.sym} 2280 50 3 0 {name=l88 lab=vdd}
N 2220 150 2200 150 {lab=cmp_n}
C {lab_pin.sym} 2200 150 0 0 {name=l89 lab=cmp_n}
N 2380 150 2400 150 {lab=n_buf}
C {lab_pin.sym} 2400 150 2 0 {name=l90 lab=n_buf}
N 2280 230 2280 250 {lab=gnd}
C {lab_pin.sym} 2280 250 1 0 {name=l91 lab=gnd}
C {blocks/03_StrongARM/xschem/SR_Latch.sym} 2700 0 0 0 {name=XSR}
N 2570 -50 2570 -70 {lab=p_buf}
C {lab_pin.sym} 2570 -70 3 0 {name=l92 lab=p_buf}
N 2570 50 2550 50 {lab=n_buf}
C {lab_pin.sym} 2550 50 0 0 {name=l93 lab=n_buf}
N 2830 -50 2830 -70 {lab=q}
C {lab_pin.sym} 2830 -70 3 0 {name=l94 lab=q}
N 2830 50 2850 50 {lab=qb}
C {lab_pin.sym} 2850 50 2 0 {name=l95 lab=qb}
N 2680 100 2680 120 {lab=gnd}
C {lab_pin.sym} 2680 120 1 0 {name=l96 lab=gnd}
N 2720 100 2720 120 {lab=vdd}
C {lab_pin.sym} 2720 120 1 0 {name=l97 lab=vdd}
C {blocks/04_1Bit_DAC/xschem/DAC_1bit.sym} 3100 0 0 0 {name=XDAC}
N 2950 -80 2930 -80 {lab=vrefp}
C {lab_pin.sym} 2930 -80 0 0 {name=l98 lab=vrefp}
N 2950 -40 2930 -40 {lab=vrefn}
C {lab_pin.sym} 2930 -40 0 0 {name=l99 lab=vrefn}
N 2950 20 2930 20 {lab=q}
C {lab_pin.sym} 2930 20 0 0 {name=l100 lab=q}
N 2950 60 2930 60 {lab=qb}
C {lab_pin.sym} 2930 60 0 0 {name=l101 lab=qb}
N 3060 -150 3060 -170 {lab=vdd}
C {lab_pin.sym} 3060 -170 3 0 {name=l102 lab=vdd}
N 3140 150 3140 170 {lab=gnd}
C {lab_pin.sym} 3140 170 1 0 {name=l103 lab=gnd}
N 3250 -50 3270 -50 {lab=dac_p}
C {lab_pin.sym} 3270 -50 2 0 {name=l104 lab=dac_p}
N 3250 50 3270 50 {lab=dac_n}
C {lab_pin.sym} 3270 50 2 0 {name=l105 lab=dac_n}
T {Block 6: NONOV clock generator, comparator clock = phi2b through 2 inverters} 1700 -1000 0 0 0.45 0.45 {}
C {blocks/06_Clock_gen/xschem/B6_NONOV.sym} 1900 -800 0 0 {name=XNONOV}
N 1820 -800 1800 -800 {lab=clkm}
C {lab_pin.sym} 1800 -800 0 0 {name=l106 lab=clkm}
N 1980 -860 2000 -860 {lab=phi1}
C {lab_pin.sym} 2000 -860 2 0 {name=l107 lab=phi1}
N 1980 -820 2000 -820 {lab=phi1b}
C {lab_pin.sym} 2000 -820 2 0 {name=l108 lab=phi1b}
N 1980 -780 2000 -780 {lab=phi2}
C {lab_pin.sym} 2000 -780 2 0 {name=l109 lab=phi2}
N 1980 -740 2000 -740 {lab=phi2b}
C {lab_pin.sym} 2000 -740 2 0 {name=l110 lab=phi2b}
N 1860 -920 1860 -940 {lab=vdd}
C {lab_pin.sym} 1860 -940 3 0 {name=l111 lab=vdd}
N 1940 -920 1940 -940 {lab=vbp_b6}
C {lab_pin.sym} 1940 -940 3 0 {name=l112 lab=vbp_b6}
N 1860 -680 1860 -660 {lab=gnd}
C {lab_pin.sym} 1860 -660 1 0 {name=l113 lab=gnd}
N 1940 -680 1940 -660 {lab=vbn_b6}
C {lab_pin.sym} 1940 -660 1 0 {name=l114 lab=vbn_b6}
C {blocks/06_Clock_gen/xschem/B6_INV.sym} 2400 -800 0 0 {name=XCI1}
N 2340 -800 2320 -800 {lab=phi2b}
C {lab_pin.sym} 2320 -800 0 0 {name=l115 lab=phi2b}
N 2460 -800 2480 -800 {lab=clkc1}
C {lab_pin.sym} 2480 -800 2 0 {name=l116 lab=clkc1}
N 2400 -850 2400 -870 {lab=vdd}
C {lab_pin.sym} 2400 -870 3 0 {name=l117 lab=vdd}
N 2400 -750 2400 -730 {lab=gnd}
C {lab_pin.sym} 2400 -730 1 0 {name=l118 lab=gnd}
C {blocks/06_Clock_gen/xschem/B6_INV.sym} 2700 -800 0 0 {name=XCI2}
N 2640 -800 2620 -800 {lab=clkc1}
C {lab_pin.sym} 2620 -800 0 0 {name=l119 lab=clkc1}
N 2760 -800 2780 -800 {lab=clk}
C {lab_pin.sym} 2780 -800 2 0 {name=l120 lab=clk}
N 2700 -850 2700 -870 {lab=vdd}
C {lab_pin.sym} 2700 -870 3 0 {name=l121 lab=vdd}
N 2700 -750 2700 -730 {lab=gnd}
C {lab_pin.sym} 2700 -730 1 0 {name=l122 lab=gnd}
T {Bias generator (from IREF) and MIM decoupling} -300 -1100 0 0 0.45 0.45 {}
C {top_level/xschem/BIASGEN.sym} 0 -800 0 0 {name=XBG}
N -100 -920 -100 -940 {lab=vdd}
C {lab_pin.sym} -100 -940 3 0 {name=l123 lab=vdd}
N -100 -880 -120 -880 {lab=iref}
C {lab_pin.sym} -120 -880 0 0 {name=l124 lab=iref}
N 100 -920 100 -940 {lab=vbias}
C {lab_pin.sym} 100 -940 3 0 {name=l125 lab=vbias}
N 100 -880 120 -880 {lab=vcms}
C {lab_pin.sym} 120 -880 2 0 {name=l126 lab=vcms}
N 100 -840 120 -840 {lab=vcs}
C {lab_pin.sym} 120 -840 2 0 {name=l127 lab=vcs}
N 100 -800 120 -800 {lab=vbn_b6}
C {lab_pin.sym} 120 -800 2 0 {name=l128 lab=vbn_b6}
N 100 -760 120 -760 {lab=vbp_b6}
C {lab_pin.sym} 120 -760 2 0 {name=l129 lab=vbp_b6}
N 100 -720 120 -720 {lab=icm1}
C {lab_pin.sym} 120 -720 2 0 {name=l130 lab=icm1}
N 100 -680 120 -680 {lab=icm2}
C {lab_pin.sym} 120 -680 2 0 {name=l131 lab=icm2}
N -40 -620 -40 -600 {lab=gnd}
C {lab_pin.sym} -40 -600 1 0 {name=l132 lab=gnd}
C {sky130_fd_pr/cap_mim_m3_1.sym} 400 -900 0 0 {name=CDB model=cap_mim_m3_1 W=15.65 L=15.65 MF=4 spiceprefix=X}
N 400 -930 400 -950 {lab=vbias}
C {lab_pin.sym} 400 -950 3 0 {name=l133 lab=vbias}
N 400 -870 400 -850 {lab=gnd}
C {lab_pin.sym} 400 -850 1 0 {name=l134 lab=gnd}
C {sky130_fd_pr/cap_mim_m3_1.sym} 550 -900 0 0 {name=CDS model=cap_mim_m3_1 W=15.65 L=15.65 MF=4 spiceprefix=X}
N 550 -930 550 -950 {lab=vcs}
C {lab_pin.sym} 550 -950 3 0 {name=l135 lab=vcs}
N 550 -870 550 -850 {lab=vdd}
C {lab_pin.sym} 550 -850 1 0 {name=l136 lab=vdd}
C {capa.sym} 700 -900 0 0 {name=CBP_CDS value=4e-14 m=1}
N 700 -930 700 -950 {lab=vdd}
C {lab_pin.sym} 700 -950 3 0 {name=l137 lab=vdd}
N 700 -870 700 -850 {lab=gnd}
C {lab_pin.sym} 700 -850 1 0 {name=l138 lab=gnd}
C {sky130_fd_pr/cap_mim_m3_1.sym} 850 -900 0 0 {name=CDM model=cap_mim_m3_1 W=15.65 L=15.65 MF=4 spiceprefix=X}
N 850 -930 850 -950 {lab=vcms}
C {lab_pin.sym} 850 -950 3 0 {name=l139 lab=vcms}
N 850 -870 850 -850 {lab=gnd}
C {lab_pin.sym} 850 -850 1 0 {name=l140 lab=gnd}
T {On-chip VCM: 2 x 50 kOhm xhigh_po between VREFP and VREFN, 10 pF MIM} -1100 1200 0 0 0.45 0.45 {}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} -900 1400 0 0 {name=RVCMA L=8.647 model=res_xhigh_po_0p35 mult=1 spiceprefix=X}
N -900 1430 -900 1450 {lab=vcm}
C {lab_pin.sym} -900 1450 1 0 {name=l141 lab=vcm}
N -900 1370 -900 1350 {lab=vrefp}
C {lab_pin.sym} -900 1350 3 0 {name=l142 lab=vrefp}
N -920 1400 -940 1400 {lab=gnd}
C {lab_pin.sym} -940 1400 0 0 {name=l143 lab=gnd}
C {sky130_fd_pr/res_xhigh_po_0p35.sym} -700 1400 0 0 {name=RVCMB L=8.647 model=res_xhigh_po_0p35 mult=1 spiceprefix=X}
N -700 1430 -700 1450 {lab=vrefn}
C {lab_pin.sym} -700 1450 1 0 {name=l144 lab=vrefn}
N -700 1370 -700 1350 {lab=vcm}
C {lab_pin.sym} -700 1350 3 0 {name=l145 lab=vcm}
N -720 1400 -740 1400 {lab=gnd}
C {lab_pin.sym} -740 1400 0 0 {name=l146 lab=gnd}
C {sky130_fd_pr/cap_mim_m3_1.sym} -500 1400 0 0 {name=CVCM model=cap_mim_m3_1 W=15.65 L=15.65 MF=20 spiceprefix=X}
N -500 1370 -500 1350 {lab=vcm}
C {lab_pin.sym} -500 1350 3 0 {name=l147 lab=vcm}
N -500 1430 -500 1450 {lab=gnd}
C {lab_pin.sym} -500 1450 1 0 {name=l148 lab=gnd}
T {Input protection: 1 kOhm high_po series resistor + off-MOS clamps to vdd / gnd} 0 1200 0 0 0.45 0.45 {}
C {sky130_fd_pr/res_high_po_1p41.sym} 100 1400 0 0 {name=RPROT_p L=3.239 model=res_high_po_1p41 mult=1 spiceprefix=X}
N 100 1430 100 1450 {lab=vin_p}
C {lab_pin.sym} 100 1450 1 0 {name=l149 lab=vin_p}
N 100 1370 100 1350 {lab=inp}
C {lab_pin.sym} 100 1350 3 0 {name=l150 lab=inp}
N 80 1400 60 1400 {lab=gnd}
C {lab_pin.sym} 60 1400 0 0 {name=l151 lab=gnd}
C {sky130_fd_pr/nfet_01v8.sym} 300 1400 0 0 {name=MCN_p W=10 L=0.5 mult=1 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N 320 1370 320 1350 {lab=vin_p}
C {lab_pin.sym} 320 1350 3 0 {name=l152 lab=vin_p}
N 280 1400 260 1400 {lab=gnd}
C {lab_pin.sym} 260 1400 0 0 {name=l153 lab=gnd}
N 320 1430 320 1450 {lab=gnd}
C {lab_pin.sym} 320 1450 1 0 {name=l154 lab=gnd}
N 320 1400 340 1400 {lab=gnd}
C {lab_pin.sym} 340 1400 2 0 {name=l155 lab=gnd}
C {sky130_fd_pr/pfet_01v8.sym} 500 1400 0 0 {name=MCP_p W=20 L=0.5 mult=1 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 520 1430 520 1450 {lab=vin_p}
C {lab_pin.sym} 520 1450 1 0 {name=l156 lab=vin_p}
N 480 1400 460 1400 {lab=vdd}
C {lab_pin.sym} 460 1400 0 0 {name=l157 lab=vdd}
N 520 1370 520 1350 {lab=vdd}
C {lab_pin.sym} 520 1350 3 0 {name=l158 lab=vdd}
N 520 1400 540 1400 {lab=vdd}
C {lab_pin.sym} 540 1400 2 0 {name=l159 lab=vdd}
C {sky130_fd_pr/res_high_po_1p41.sym} 800 1400 0 0 {name=RPROT_n L=3.239 model=res_high_po_1p41 mult=1 spiceprefix=X}
N 800 1430 800 1450 {lab=vin_n}
C {lab_pin.sym} 800 1450 1 0 {name=l160 lab=vin_n}
N 800 1370 800 1350 {lab=inn}
C {lab_pin.sym} 800 1350 3 0 {name=l161 lab=inn}
N 780 1400 760 1400 {lab=gnd}
C {lab_pin.sym} 760 1400 0 0 {name=l162 lab=gnd}
C {sky130_fd_pr/nfet_01v8.sym} 1000 1400 0 0 {name=MCN_n W=10 L=0.5 mult=1 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N 1020 1370 1020 1350 {lab=vin_n}
C {lab_pin.sym} 1020 1350 3 0 {name=l163 lab=vin_n}
N 980 1400 960 1400 {lab=gnd}
C {lab_pin.sym} 960 1400 0 0 {name=l164 lab=gnd}
N 1020 1430 1020 1450 {lab=gnd}
C {lab_pin.sym} 1020 1450 1 0 {name=l165 lab=gnd}
N 1020 1400 1040 1400 {lab=gnd}
C {lab_pin.sym} 1040 1400 2 0 {name=l166 lab=gnd}
C {sky130_fd_pr/pfet_01v8.sym} 1200 1400 0 0 {name=MCP_n W=20 L=0.5 mult=1 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 1220 1430 1220 1450 {lab=vin_n}
C {lab_pin.sym} 1220 1450 1 0 {name=l167 lab=vin_n}
N 1180 1400 1160 1400 {lab=vdd}
C {lab_pin.sym} 1160 1400 0 0 {name=l168 lab=vdd}
N 1220 1370 1220 1350 {lab=vdd}
C {lab_pin.sym} 1220 1350 3 0 {name=l169 lab=vdd}
N 1220 1400 1240 1400 {lab=vdd}
C {lab_pin.sym} 1240 1400 2 0 {name=l170 lab=vdd}
