# Supply: decision and evidence (task 7)

Status: final for the schematic review (2026-12-08). The organizers confirmed at the office hour of 2026-12-08
that a 1.8 V supply is acceptable for this block. Supply current and supply-ripple runs done (2026-12-07).

## Decision

The block runs from **one 1.8 V supply (VDD) and GND**. All devices are 1.8 V devices; there is no 3.3 V
device and no on-chip regulator.

| Option | What | Verdict |
|---|---|---|
| A | VDD from the harness 1.8 V domain, MIM decoupling on chip | **Chosen** (1.8 V confirmed by the organizers, 2026-12-08) |
| B | Clean 1.8 V from the test board through the third dedicated pin | Fallback if the harness 1.8 V is too noisy and the third dedicated pin is not needed for CLKM |
| C | On-chip LDO from 3.3 V | Not for this tape-out: a new block (reference, error amplifier, 3.3 V pass device, stability over load steps) that cannot be designed and verified before the review. Written as a limitation if the organizers require 3.3 V only |

Why option A is acceptable:
- The modulator is fully differential: supply ripple enters mainly as a common-mode signal.
- The DAC references (VREFP, VREFN) come from pins, not from VDD; VCM is divided from VREFP/VREFN.
- All bias currents are mirror ratios of the IREF pin current, not of VDD.
- Supply rejection of the closed loop is measured directly (run below), not assumed.

## Supply current (simulated)

`top_level/bias/supply_cur.py`: flow chip deck (Xschem netlist of `top_level/xschem/SD_TOP_CHIP.sch`), clock
running at 4 MHz, 300 mV tone at bin 13, average and peak I(VDD) over 40 clock periods after reset. The 1 uA
test-bench IREF source is subtracted. Not included: VREFP/VREFN currents (DAC charge, 6 uA VCM divider).

| Corner | VDD (V) | I avg (uA) | I peak (uA) | P avg (uW) |
|---|---|---|---|---|
| TT 27 C | 1.80 | 339 | 1276 | 610 |
| FS -40 C | 1.62 | 324 | 1003 | 524 |
| SS -40 C | 1.62 | 309 | 866 | 501 |
| SS 125 C | 1.62 | 335 | 948 | 542 |
| FF -40 C | 1.98 | 346 | 1685 | 685 |
| FF 125 C | 1.98 | 372 | 1634 | 737 |
| SF 125 C | 1.98 | 352 | 1425 | 696 |
| FS 125 C | 1.98 | 369 | 1542 | 730 |

Range 309-372 uA (500-737 uW), within the 400 uA target of the proposal. The peak current comes in short
pulses at the clock edges (integrator charge transfer, comparator, clock generator): this is what the on-chip
decoupling must supply.

## Supply rejection (simulated)

`top_level/bias/launch_psrr.sh`: flow chip, TT, input 300 mV at bin 13, plus a 20 mV sine on VDD at the
coherent bin 7 (6.84 kHz, inside the 25 kHz band). The spur at bin 7 in the bitstream, referred to the input,
gives the closed-loop PSRR at that frequency (`top_level/bias/sim_out/c5an/psrr.py`, compared with the same run
without ripple).

| Run | Power at bin 7 | Input-referred |
|---|---|---|
| TT, no ripple | -95.6 dBc | 5.0 uV (noise floor) |
| TT, 20 mV ripple on VDD | -95.2 dBc | 5.2 uV |

The ripple tone does not rise above the in-band noise floor: **PSRR >= 72 dB at 6.84 kHz**. This is a lower
bound set by the noise floor of a 4096-point FFT, not the true value. A 20 mV ripple on the harness supply
therefore stays below the noise of the modulator.

## Open points

1. ~~Organizers: is the 1.8 V domain available to an analog slot?~~ Answered 2026-12-08: 1.8 V is fine.
2. On-chip decoupling value between VDD and GND: sized at layout from the free area of the slot; the
   simulations use an ideal supply.
