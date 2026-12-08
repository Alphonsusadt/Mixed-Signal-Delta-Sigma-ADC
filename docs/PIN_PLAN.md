# Pin plan: 2nd-order 1-bit SC delta-sigma modulator (Chipalooza #4, slot 6)

Status: draft for the schematic review (2026-12-05). Values marked *assumed* wait for the harness
specification (questions for the office hour of 2026-12-08 at the end).

The pins below are the pins of the top-level schematic `top_level/xschem/SD_TOP_CHIP.sch`, which is the
circuit of the final simulations (flow `chip`, `top_level/closed_loop/tools/chip/run_chip.py`), and is
checked against the closed-loop deck by netgen (`top_level/xschem/verify/xschem_vs_deck.py`).

## Harness resources used

Rule: at most 3 dedicated pins and 4 shared analog lines per slot, plus digital control inputs and
digital outputs.

| Harness resource | Used for | Count |
|---|---|---|
| Dedicated pins | INP, INN | 2 of 3 (the third is kept for CLKM, see below) |
| Shared analog lines | VREFP, VREFN, IREF | 3 of 4 (IREF only if the harness has no reference current of its own) |
| Digital control inputs | CLKM, RST, RSTB | 3 |
| Digital outputs | Q (QB optional) | 1 (2) |
| Supply | VDD 1.8 V, GND | harness 1.8 V domain |

Nothing else leaves the block: the common-mode voltage VCM and all bias voltages and currents are
generated on chip.

## Pin table

| Pin | Type | Dir | Nominal | Requirement / note |
|---|---|---|---|---|
| `inp`, `inn` | analog | in | CM 0.9 V, ±300 mV diff. (−6 dBFS full test level) | Differential signal input. On chip: 1 kOhm `res_high_po` series resistor + off-MOS clamps to VDD / GND per pin. Drives the 1 pF sampling capacitors at 4 MHz (110 ns phase); source impedance seen by the sampler ≤ 2 kOhm in total. Dedicated pads. |
| `vrefp` | analog | in | 1.2 V | DAC reference. Supplies the DAC charge every cycle (short current peaks); low resistance to the source and external decoupling. On chip it also feeds the VCM divider (2 × 50 kOhm, 6 uA from VREFP to VREFN). |
| `vrefn` | analog | in | 0.6 V | As VREFP. |
| `iref` | analog | in | 1 uA *assumed*, current into the pin | Reference current of the on-chip bias generator (BIASGEN v4): every bias current (OTA, CMFB, comparator clock delay cells, CMFB_OUT) is a mirror ratio of this current. Pin voltage 0.48–0.65 V over the 8 corners (VGS of the input diode): the compliance the current source must provide. |
| `clkm` | digital | in | 4 MHz, 50 % duty, 1.8 V CMOS | Master clock. The non-overlapping phases and the comparator clock are made on chip (Block 6). If the digital control path cannot carry 4 MHz, CLKM moves to the third dedicated pin. |
| `rst`, `rstb` | digital | in | 1.8 V CMOS, active high / low | Integrator reset (complementary). |
| `q` | digital | out | 1.8 V CMOS, 1 bit per clock | Bitstream (SR latch output). |
| `qb` | digital | out | complement of `q` | Optional; can stay unconnected. |
| `vdd` | supply | | 1.8 V (1.62–1.98 V simulated) | Single supply for the whole block. MIM decoupling on chip at the bias nodes. |
| `gnd` | ground | | 0 V | |

## Simulated conditions behind the numbers

8 PVT corners (TT 27 °C 1.80 V; FS/SS −40 °C 1.62 V; SS 125 °C 1.62 V; FF −40/125 °C 1.98 V; SF/FS 125 °C 1.98 V),
VREFP/VREFN 1.2/0.6 V, IREF 1 uA, CLKM 4 MHz, OSR 80.

## Open points (questions for the organizers)

1. Does the harness provide a reference current (value, tolerance, direction)? If yes, `iref` connects to it
   and the third shared analog line stays free. The design is parametric in IREF (all bias currents scale).
2. Digital level: answered 2026-12-08, the digital control inputs and outputs are 1.8 V (matches `clkm`, `rst`,
   `rstb`, `q`, `qb`; no level shifter needed). Still open: can they carry a 4 MHz clock and a 4 Mbit/s bitstream?
3. Can the shared analog lines reach 3.3 V (pad voltage)? Then VREFP, VREFN and IREF also need clamps
   (MOS clamps only: a series resistor in the reference path would add DAC settling error).
4. ~~Supply: is the 1.8 V domain available to analog slots?~~ Answered 2026-12-08: 1.8 V is fine (`docs/SUPPLY.md`).
5. Can RSTB be dropped (generated on chip from RST) to save a control input? (A one-inverter change.)
