# Instrument power entry — simulation

`sims.yaml` says what is simulated and what every run must show; `pei-z.cir`
(the impedance the buck sees), `pei-pwm.cir` (the LED row's PWM on the input
LC at the operating point, #12) and `pei-or.cir` (the 5 V OR, #39) are the
decks; `results.yaml` is **generated** by
`python3 tools/sim.py run hardware/carrier/power-entry-instrument/sim`.
`docs/reference/tooling.md` §5 explains the tool.

**No part value is written here.** The decks read this circuit's netlist
(`C-STRIP-BULK`, `L-BUCK-IN`, `C-BUCK-IN`), the LED row's count from
`carrier/led-strip-drive`'s, and the module's output capacitor (`C-ISO-OUT`)
from `module/instrument-supply`'s. The module's end is otherwise two numbers
with their sources in `sims.yaml`: the converter's output resistance and the
fuse's on-resistance (`U-FUSE`, swept to its maximum). The umbilical is one
conductor each way, R and L from the banked Cat5e datasheet, the resistance
swept up to 28 AWG because the gauge is open. The buck is a constant-power
load (1.26 W, from `umbilical-current`'s derivation) from its 8 V input
minimum up.

**The start is not simulated here since ADR 0032.** Cold start, hot-plug and
replug are a property of the module's fuse against this circuit's input, and
`module/umbilical-switch/sim` runs them on this circuit's netlisted input
(`cold-start`, `hot-plug`, `quick-replug`), holding `INST_POS12` under the LED
row's 13.5 V and the plug's ring at `J-UMB` under `D-TVS-PWR`'s standoff. The
start sims that were here modelled the module's supply of 2026-09-30 (an
LT1641 behind a RECOM converter) and were retired with it. Two things they
measured are not measured anywhere now, and ADR 0032 lists them as open:
whether the buck's input ever falls back once it has started
(`v_buck_fallback`), and `Q-INRUSH`'s peak dissipation during the ramp.

## What it shows

| Sim | What | Result |
|---|---|---|
| `input-z` | the impedance at `C-BUCK-IN`, looking back through `L-BUCK-IN`, `C-STRIP-BULK`, the cable and the module's fuse | peak 0.65 Ω at 4.0 kHz at the nominal; **55× (35 dB) under the buck's −103 Ω at the worst corner**, 158× at the nominal. Swept 1 Hz–10 MHz since #5: at some corners the largest value is an END of the sweep (`z_edge` = 1) — the path's DC resistance at 1 Hz, or `C-BUCK-IN`'s ESR plateau at 10 MHz — not a resonance, and the margin is read against it all the same |
| `led-pwm` | the LED row's PWM (in phase, half duty, 2/3/3.39/4 kHz, 0.195 A — every LED, thirteen — and 0.367 A swing) on the input LC | `BUCK_IN` ripple **22–142 mV p-p**, never below **11.20 V**; `INST_POS12` ripple 17–142 mV p-p, never above **12.31 V** |
| `led-pwm-matrix` | the same with the buck's input power swinging 3.08 W in phase (the Matrix from typical play to the 5 V rail's clamp-legal worst) | `BUCK_IN` ripple up to **0.97 V p-p** at `C-BUCK-IN`'s 120 Hz ESR maximum, never below **10.65 V** — 2.6 V over the R-78E5.0's 8 V minimum; `INST_POS12` at most 12.27 V |
| `or-rack`, `or-both`, `or-usb-unplug`, `or-rack-loss` | the 5 V OR (#39): `U-USBOR` (LM74700-Q1, behavioural from its datasheet) and `Q-USBOR` (DMN3404L, level 1) between the buck and `INST_5V_A`, against the Matrix's `VBUS` through `D1` (B5819WS); deck `pei-or.cir`. The or- tolerance ranges ride on each sim's `tol:`, not in `vary:` (the assertions' environment takes the product of every `vary:` entry) | the results are tabled in `power-entry-instrument.md` §1b, which owns them |

## What it says that the page does not

- **The damping claim holds, for a different reason than the page gives.**
  The page puts `Q` between 0.25 and 1.8 by reading `C-BUCK-IN`'s ESR between
  its two datasheet *maxima*; a real part sits below its maximum, so that range
  is not a worst case. The run sweeps the ESR down to a third of the 100 kHz
  maximum and finds the margin still 55×, because `C-STRIP-BULK` (two 220 µF
  polymer cans since #19, their ESR swept from half the 100 kHz maximum to the
  120 Hz figure) sits at the input node ahead of the LC and the cable's resistance
  behind it: they, not `C-BUCK-IN`'s ESR alone, set the peak. Keep the
  electrolytic — the conclusion survives, the arithmetic behind it does not.
- **The LED row's PWM is run on the input LC** (`led-pwm`, `led-pwm-matrix`).
  The LC's 3.39 kHz sits inside the row's 2–4 kHz, and `input-z` only checks its
  small-signal peak. Driven, the buck's input keeps at least 2.6 V over its
  minimum even with the Matrix swinging in phase, which it need not be;
  `INST_POS12` never approaches 13.5 V. Neither PWM sim models the converter's
  loop: it is a stiff source behind `r_bus`, leaving the damping to the network.
  What the same PWM does on the rack's rails is `module/instrument-supply/sim`'s.

## In the register

This README owns, in `config/figures.yaml`:

- `instrument-input-z-margin`: 55x worst corner, 158x nominal (peak 0.65 ohm at 4.0 kHz)

## What a result is worth

A converter modelled as a stiff source behind its output capacitor, a fuse
modelled as its on-resistance, and a buck modelled as a constant-power load.
A screen for the input network's damping, not a model of either converter's
loop. The instrument's input is modelled twice in this repository — here and
in `module/umbilical-switch/sim/inst.inc`, both from this circuit's netlist —
and the two are not yet one file (ADR 0032, open).
