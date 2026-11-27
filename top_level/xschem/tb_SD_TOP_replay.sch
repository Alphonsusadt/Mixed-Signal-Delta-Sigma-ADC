v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
B 2 600 -600 2200 -250 {flags=graph
y1=-0.4
y2=0.4
ypos1=0
ypos2=2
divy=8
subdivy=1
unity=1
x1=0
x2=0.00104
divx=10
subdivx=1
node="cic_a
fir_a"
color="4 7"
dataset=-1
unitx=u
logx=0
logy=0
}
B 2 600 -200 2200 0 {flags=graph
y1=-0.1
y2=1.1
ypos1=0
ypos2=2
divy=2
subdivy=1
unity=1
x1=0
x2=0.00104
divx=10
subdivx=1
node="dsp_cicv
dsp_firv
dsp_ovr"
color="4 7 5"
dataset=-1
unitx=u
logx=0
logy=0
}
B 2 600 50 2200 250 {flags=graph
y1=-0.1
y2=1.9
ypos1=0
ypos2=2
divy=2
subdivy=1
unity=1
x1=0
x2=0.00104
divx=10
subdivx=1
node="q
dclk
rst"
color="4 7 5"
dataset=-1
unitx=u
logx=0
logy=0
}
T {REPLAY TESTBENCH - replays a transistor-level bitstream, does NOT simulate the modulator} -700 -900 0 0 0.6 0.6 {}
T {q is an ideal PWL source (replay_q.spice) holding the bitstream recorded from closed-loop run f12, TT 27 C 1.80 V
(transistor-level modulator with the real bias generator v2 and MIM capacitors, 4096 bits, 300 mV pk sine at bin 13 = 12.695 kHz).
XDSP runs the RTL of Block 7 (CIC sinc3, R = 80) and Block 8 (FIR, 21 taps) through ngspice d_cosim (Verilator).
Before simulating: python3 top_level/xschem/replay/make_replay.py   (writes replay_q.spice and the golden data)
Headless check (netlist + ngspice + bit-exact compare): python3 top_level/xschem/replay/check_replay.py
The full mixed-signal run with the modulator in the loop is tb_SD_TOP_dsp.sch (several hours, cannot be segmented).} -700 -820 0 0 0.35 0.35 {}
T {Clock and reset of the decimator (as tb_SD_TOP_dsp: q read on the rising edge of dclk at 80 ns + k*250 ns)} -700 -470 0 0 0.4 0.4 {}
T {OSCILLOSCOPE: Netlist + Simulate (about 1 ms, a few minutes), then Ctrl+Left-Click the launcher to load tb_SD_TOP_replay.raw.} 600 -720 0 0 0.4 0.4 {}
T {CH1: CIC output cic_a and FIR output fir_a, in volts of the differential input (output / 512000 * 0.6 V).
Expected: fir_a about 0.3 V peak, settled after about 21 outputs (420 us: input start + CIC and FIR fill) (CIC droop 0.72 at 12.7 kHz, cic_a about 0.217 V).} 600 -680 0 0 0.3 0.3 {}
T {CH2: output strobes dsp_cicv, dsp_firv (50 kS/s) and FIR overrun dsp_ovr (must stay 0)} 600 -230 0 0 0.3 0.3 {}
T {CH3: replayed bitstream q, decimator clock dclk and reset rst (zoom in)} 600 20 0 0 0.3 0.3 {}
C {top_level/xschem/cosim/CIC_FIR_COSIM.sym} 0 100 0 0 {name=XDSP}
C {lab_pin.sym} -140 0 0 0 {name=l1 lab=q}
C {lab_pin.sym} -140 40 0 0 {name=l2 lab=dclk}
C {lab_pin.sym} -140 80 0 0 {name=l3 lab=rst}
C {lab_pin.sym} 140 0 2 0 {name=l4 lab=cic_a}
C {lab_pin.sym} 140 40 2 0 {name=l5 lab=fir_a}
C {lab_pin.sym} 140 80 2 0 {name=l6 lab=dsp_cicv}
C {lab_pin.sym} 140 120 2 0 {name=l7 lab=dsp_firv}
C {lab_pin.sym} 140 160 2 0 {name=l8 lab=dsp_ovr}
C {vsource.sym} -600 -350 0 0 {name=VDCLK value="PULSE(0 1.8 79.5n 1n 1n 100n 250n)" savecurrent=false}
C {lab_pin.sym} -600 -380 0 1 {name=l9 lab=dclk}
C {lab_pin.sym} -600 -320 0 1 {name=l10 lab=GND}
C {vsource.sym} -300 -350 0 0 {name=VRST value="PWL(0 1.8 30n 1.8 31n 0)" savecurrent=false}
C {lab_pin.sym} -300 -380 0 1 {name=l11 lab=rst}
C {lab_pin.sym} -300 -320 0 1 {name=l12 lab=GND}
C {top_level/xschem/replay/REPLAY_Q.sym} -500 0 0 0 {name=XQ}
C {lab_pin.sym} -360 0 2 0 {name=l13 lab=q}
C {noconn.sym} 140 0 2 0 {name=l14}
C {noconn.sym} 140 40 2 0 {name=l15}
C {noconn.sym} 140 80 2 0 {name=l16}
C {noconn.sym} 140 120 2 0 {name=l17}
C {noconn.sym} 140 160 2 0 {name=l18}
N -360 0 -140 0 {lab=q}
C {code.sym} -700 350 0 0 {name=s1 only_toplevel=true value="
.include /foss/designs/Portfolio_Mixed_repo/top_level/xschem/cosim/cic_fir_cosim.spice
.include /foss/designs/Portfolio_Mixed_repo/top_level/xschem/replay/replay_q.spice
* subckt REPLAY_Q (instance XQ, drives q) is in replay_q.spice: run replay/make_replay.py first.
* 1.035 ms = 4096 bits + 40 periods so the last FIR output is out.
.control
save v(q) v(dclk) v(rst) v(cic_a) v(fir_a) v(dsp_cicv) v(dsp_firv) v(dsp_ovr)
tran 5n 1.035m
wrdata replay_fir.txt v(dsp_firv) v(fir_a) v(dsp_ovr)
write tb_SD_TOP_replay.raw
.endc
"}
C {launcher.sym} 660 -760 0 0 {name=h1
descr="Ctrl+Left-Click: load/unload waveforms"
tclcommand="xschem raw_read $netlist_dir/tb_SD_TOP_replay.raw tran"
}
