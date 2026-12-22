# instrument-supply simulations

`python3 tools/sim.py run hardware/module/instrument-supply/sim`

| Sim | Deck | What it answers |
|---|---|---|
| `input-filter` | `isz.cir` | the filter's output impedance against the converter's negative input resistance, and the switching ripple left at the header |
| `led-pwm` | `ledpwm.cir` | what the instrument's LED PWM leaves on the rack's rails and on P12, per frequency and current step |
| `led-pattern-200hz` | `ledpwm.cir` | the same for a 200 Hz pattern, which no filter of this size removes |
| `common-mode` | `cm.cir` | the share of the converter's common-mode current that crosses `NT-ISO` into GND |
| `toggle` | `onoff.cir` | off at rack power-on, on, off: Remote's level, start time, feed inrush |
| `bleed` | `onoff.cir` | how long the output takes to fall under the fuse's reset threshold, against hidden capacitance |
| `ground-shift` | `gshift.cir` | pitch error from the instrument's current swing, isolated |
| `ground-shift-not-isolated` | `gshift.cir` | the same swing with the supply taken from the bus +12 V and returned in ground: the comparison that justifies the converter |

## What is approximated

- **U-ISO is behavioural (`uiso.inc`), built from the datasheet's numbers.**
  Traco publishes no model. It is a constant-power input (output power over
  efficiency, plus the no-load current), an output that ramps over the
  start-up time and limits at the over-current point, and a Remote comparator.
  Its control loop is taken as following the load instantly, so every load
  step reaches the input undiminished: pessimistic for ripple on the rack,
  and it says **nothing about the real loop's stability**. The filter-damping
  result is the standard impedance criterion (filter output impedance well
  under the converter's negative input resistance), not a loop simulation.
- **The Remote pin's internal pull-up is not published.** The model uses
  20 kΩ to an internal 5 V. The page's toggle circuit works for any pull-up
  that satisfies the datasheet's ±0.5 mA.
- **The converter's switching current is a 330 kHz source of the datasheet's
  reflected ripple current**, and its common-mode source is a voltage behind
  the datasheet's maximum barrier capacitance. Real spectra have harmonics;
  the sweeps cover 100 kHz to 30 MHz.
- **The rack is lumped (`rack.inc`)**: PSU resistance, the rack's decoupling,
  bus-board and ribbon resistance and inductance, all assumptions with their
  spread swept. Results quoted "at the header" depend on them directly.
- **The 22 µH inductor's DCR (0.146 Ω) and the ceramics' DC-bias factors
  are written from memory** and marked so in `sims.yaml`.
- **`L-CM-ISO`'s leakage inductance is not published**: 10 µH is assumed and
  swept 1 to 30 µH. `L-ISO-DM` is in series with it, so the filter's corner
  moves little across that sweep.
- **Ground shift** is the rack's and ribbon's ground copper as resistances and
  one 1 V/oct output read against the rack's ground. It shows the mechanism
  and its size, not a measurement of a particular rack.
