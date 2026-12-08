v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
E {}
T {BIASGEN (v4): one reference current IREF into nref, mirrored by identical units (IREF/4, W4/W8 x L8) into diode replicas of the OTA bias devices} -200 -760 0 0 0.45 0.45 {}
T {vbias 6 uA (24 u) | vcms 16 uA (64 u) | vcs 13 uA (52 u) | Block 6 vbn/vbp 7 uA (28 u) | icm1, icm2 10 uA each (40 u) to CMFB_OUT of stage 1 / 2} -200 -720 0 0 0.35 0.35 {}
C {iopin.sym} -600 -600 0 0 {name=P1 lab=vdd}
C {iopin.sym} -600 -560 0 0 {name=P2 lab=nref}
C {iopin.sym} -600 -520 0 0 {name=P3 lab=vbias}
C {iopin.sym} -600 -480 0 0 {name=P4 lab=vcms}
C {iopin.sym} -600 -440 0 0 {name=P5 lab=vcs}
C {iopin.sym} -600 -400 0 0 {name=P6 lab=vbn_b6}
C {iopin.sym} -600 -360 0 0 {name=P7 lab=vbp_b6}
C {iopin.sym} -600 -320 0 0 {name=P8 lab=icm1}
C {iopin.sym} -600 -280 0 0 {name=P9 lab=icm2}
C {iopin.sym} -600 -240 0 0 {name=P10 lab=gnd}
C {sky130_fd_pr/nfet_01v8.sym} -200 -400 0 0 {name=MN0 W=4 L=8 mult=4 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N -180 -430 -180 -450 {lab=nref}
C {lab_pin.sym} -180 -450 3 0 {name=l11 lab=nref}
N -220 -400 -240 -400 {lab=nref}
C {lab_pin.sym} -240 -400 0 0 {name=l12 lab=nref}
N -180 -370 -180 -350 {lab=gnd}
C {lab_pin.sym} -180 -350 1 0 {name=l13 lab=gnd}
N -180 -400 -160 -400 {lab=gnd}
C {lab_pin.sym} -160 -400 2 0 {name=l14 lab=gnd}
C {sky130_fd_pr/nfet_01v8.sym} 0 -400 0 0 {name=MN1 W=4 L=8 mult=4 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N 20 -430 20 -450 {lab=pg}
C {lab_pin.sym} 20 -450 3 0 {name=l15 lab=pg}
N -20 -400 -40 -400 {lab=nref}
C {lab_pin.sym} -40 -400 0 0 {name=l16 lab=nref}
N 20 -370 20 -350 {lab=gnd}
C {lab_pin.sym} 20 -350 1 0 {name=l17 lab=gnd}
N 20 -400 40 -400 {lab=gnd}
C {lab_pin.sym} 40 -400 2 0 {name=l18 lab=gnd}
C {sky130_fd_pr/pfet_01v8.sym} 200 -400 0 0 {name=MP0 W=8 L=8 mult=4 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 220 -370 220 -350 {lab=pg}
C {lab_pin.sym} 220 -350 1 0 {name=l19 lab=pg}
N 180 -400 160 -400 {lab=pg}
C {lab_pin.sym} 160 -400 0 0 {name=l20 lab=pg}
N 220 -430 220 -450 {lab=vdd}
C {lab_pin.sym} 220 -450 3 0 {name=l21 lab=vdd}
N 220 -400 240 -400 {lab=vdd}
C {lab_pin.sym} 240 -400 2 0 {name=l22 lab=vdd}
C {sky130_fd_pr/nfet_01v8.sym} 400 -400 0 0 {name=MN2 W=4 L=8 mult=52 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N 420 -430 420 -450 {lab=vcs}
C {lab_pin.sym} 420 -450 3 0 {name=l23 lab=vcs}
N 380 -400 360 -400 {lab=nref}
C {lab_pin.sym} 360 -400 0 0 {name=l24 lab=nref}
N 420 -370 420 -350 {lab=gnd}
C {lab_pin.sym} 420 -350 1 0 {name=l25 lab=gnd}
N 420 -400 440 -400 {lab=gnd}
C {lab_pin.sym} 440 -400 2 0 {name=l26 lab=gnd}
C {sky130_fd_pr/pfet_01v8.sym} -200 -150 0 0 {name=MP1 W=8 L=8 mult=24 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N -180 -120 -180 -100 {lab=vbias}
C {lab_pin.sym} -180 -100 1 0 {name=l27 lab=vbias}
N -220 -150 -240 -150 {lab=pg}
C {lab_pin.sym} -240 -150 0 0 {name=l28 lab=pg}
N -180 -180 -180 -200 {lab=vdd}
C {lab_pin.sym} -180 -200 3 0 {name=l29 lab=vdd}
N -180 -150 -160 -150 {lab=vdd}
C {lab_pin.sym} -160 -150 2 0 {name=l30 lab=vdd}
C {sky130_fd_pr/pfet_01v8.sym} 0 -150 0 0 {name=MP2 W=8 L=8 mult=64 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 20 -120 20 -100 {lab=vcms}
C {lab_pin.sym} 20 -100 1 0 {name=l31 lab=vcms}
N -20 -150 -40 -150 {lab=pg}
C {lab_pin.sym} -40 -150 0 0 {name=l32 lab=pg}
N 20 -180 20 -200 {lab=vdd}
C {lab_pin.sym} 20 -200 3 0 {name=l33 lab=vdd}
N 20 -150 40 -150 {lab=vdd}
C {lab_pin.sym} 40 -150 2 0 {name=l34 lab=vdd}
C {sky130_fd_pr/pfet_01v8.sym} 200 -150 0 0 {name=MP3 W=8 L=8 mult=28 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 220 -120 220 -100 {lab=vbn_b6}
C {lab_pin.sym} 220 -100 1 0 {name=l35 lab=vbn_b6}
N 180 -150 160 -150 {lab=pg}
C {lab_pin.sym} 160 -150 0 0 {name=l36 lab=pg}
N 220 -180 220 -200 {lab=vdd}
C {lab_pin.sym} 220 -200 3 0 {name=l37 lab=vdd}
N 220 -150 240 -150 {lab=vdd}
C {lab_pin.sym} 240 -150 2 0 {name=l38 lab=vdd}
C {sky130_fd_pr/pfet_01v8.sym} 400 -150 0 0 {name=MP4 W=8 L=8 mult=40 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 420 -120 420 -100 {lab=icm1}
C {lab_pin.sym} 420 -100 1 0 {name=l39 lab=icm1}
N 380 -150 360 -150 {lab=pg}
C {lab_pin.sym} 360 -150 0 0 {name=l40 lab=pg}
N 420 -180 420 -200 {lab=vdd}
C {lab_pin.sym} 420 -200 3 0 {name=l41 lab=vdd}
N 420 -150 440 -150 {lab=vdd}
C {lab_pin.sym} 440 -150 2 0 {name=l42 lab=vdd}
C {sky130_fd_pr/pfet_01v8.sym} 600 -150 0 0 {name=MP5 W=8 L=8 mult=40 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 620 -120 620 -100 {lab=icm2}
C {lab_pin.sym} 620 -100 1 0 {name=l43 lab=icm2}
N 580 -150 560 -150 {lab=pg}
C {lab_pin.sym} 560 -150 0 0 {name=l44 lab=pg}
N 620 -180 620 -200 {lab=vdd}
C {lab_pin.sym} 620 -200 3 0 {name=l45 lab=vdd}
N 620 -150 640 -150 {lab=vdd}
C {lab_pin.sym} 640 -150 2 0 {name=l46 lab=vdd}
C {sky130_fd_pr/nfet_01v8.sym} -200 100 0 0 {name=R3 W=8 L=2 mult=4 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N -180 70 -180 50 {lab=vbias}
C {lab_pin.sym} -180 50 3 0 {name=l47 lab=vbias}
N -220 100 -240 100 {lab=vbias}
C {lab_pin.sym} -240 100 0 0 {name=l48 lab=vbias}
N -180 130 -180 150 {lab=gnd}
C {lab_pin.sym} -180 150 1 0 {name=l49 lab=gnd}
N -180 100 -160 100 {lab=gnd}
C {lab_pin.sym} -160 100 2 0 {name=l50 lab=gnd}
C {sky130_fd_pr/nfet_01v8.sym} 0 100 0 0 {name=R11 W=40 L=1 mult=1 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N 20 70 20 50 {lab=vcms}
C {lab_pin.sym} 20 50 3 0 {name=l51 lab=vcms}
N -20 100 -40 100 {lab=vcms}
C {lab_pin.sym} -40 100 0 0 {name=l52 lab=vcms}
N 20 130 20 150 {lab=gnd}
C {lab_pin.sym} 20 150 1 0 {name=l53 lab=gnd}
N 20 100 40 100 {lab=gnd}
C {lab_pin.sym} 40 100 2 0 {name=l54 lab=gnd}
C {sky130_fd_pr/pfet_01v8.sym} 200 100 0 0 {name=R13 W=480 L=1.2 mult=4 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 220 130 220 150 {lab=vcs}
C {lab_pin.sym} 220 150 1 0 {name=l55 lab=vcs}
N 180 100 160 100 {lab=vcs}
C {lab_pin.sym} 160 100 0 0 {name=l56 lab=vcs}
N 220 70 220 50 {lab=vdd}
C {lab_pin.sym} 220 50 3 0 {name=l57 lab=vdd}
N 220 100 240 100 {lab=vdd}
C {lab_pin.sym} 240 100 2 0 {name=l58 lab=vdd}
C {sky130_fd_pr/nfet_01v8.sym} 400 100 0 0 {name=B6N1 W=0.5 L=1 mult=8 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N 420 70 420 50 {lab=vbn_b6}
C {lab_pin.sym} 420 50 3 0 {name=l59 lab=vbn_b6}
N 380 100 360 100 {lab=vbn_b6}
C {lab_pin.sym} 360 100 0 0 {name=l60 lab=vbn_b6}
N 420 130 420 150 {lab=gnd}
C {lab_pin.sym} 420 150 1 0 {name=l61 lab=gnd}
N 420 100 440 100 {lab=gnd}
C {lab_pin.sym} 440 100 2 0 {name=l62 lab=gnd}
C {sky130_fd_pr/nfet_01v8.sym} 600 100 0 0 {name=B6N2 W=0.5 L=1 mult=8 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=nfet_01v8 spiceprefix=X}
N 620 70 620 50 {lab=vbp_b6}
C {lab_pin.sym} 620 50 3 0 {name=l63 lab=vbp_b6}
N 580 100 560 100 {lab=vbn_b6}
C {lab_pin.sym} 560 100 0 0 {name=l64 lab=vbn_b6}
N 620 130 620 150 {lab=gnd}
C {lab_pin.sym} 620 150 1 0 {name=l65 lab=gnd}
N 620 100 640 100 {lab=gnd}
C {lab_pin.sym} 640 100 2 0 {name=l66 lab=gnd}
C {sky130_fd_pr/pfet_01v8.sym} 800 100 0 0 {name=B6P1 W=1 L=1 mult=8 nf=1 ad="expr('int((@nf + 1)/2) * @W / @nf * 0.29')" pd="expr('2*int((@nf + 1)/2) * (@W / @nf + 0.29)')" as="expr('int((@nf + 2)/2) * @W / @nf * 0.29')" ps="expr('2*int((@nf + 2)/2) * (@W / @nf + 0.29)')" nrd="expr('0.29 / @W ')" nrs="expr('0.29 / @W ')" sa=0 sb=0 sd=0 model=pfet_01v8 spiceprefix=X}
N 820 130 820 150 {lab=vbp_b6}
C {lab_pin.sym} 820 150 1 0 {name=l67 lab=vbp_b6}
N 780 100 760 100 {lab=vbp_b6}
C {lab_pin.sym} 760 100 0 0 {name=l68 lab=vbp_b6}
N 820 70 820 50 {lab=vdd}
C {lab_pin.sym} 820 50 3 0 {name=l69 lab=vdd}
N 820 100 840 100 {lab=vdd}
C {lab_pin.sym} 840 100 2 0 {name=l70 lab=vdd}
