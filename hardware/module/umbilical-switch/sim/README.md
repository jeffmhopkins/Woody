# umbilical-switch simulations

`python3 tools/sim.py run hardware/module/umbilical-switch/sim`

| Sim | Deck | What it answers |
|---|---|---|
| `cold-start` | `fuse.cir` | toggle on with the instrument plugged in: peak current, when the LED lights, LED current for both forward voltages |
| `hot-plug` | `fuse.cir` | the plug goes in with the output live |
| `quick-replug` | `fuse.cir` | pulled and put back 2, 20 and 100 ms later |
| `far-end-short` | `fuse.cir` | a dead short at the instrument, at 25 and 60 °C: limit, `ISO_12V`, time to latch |
| `rollover-lead` | `fuse.cir` | the supply backwards across the instrument's shunt diode |
| `overload-resistive` | `fuse.cir` | 24, 16 and 8 Ω of extra load at the instrument |
| `unplugged-ripple` | `ripple.cir` | converter ripple against the reverse-current comparator, 100 nF on the output |
| `unplugged-ripple-with-1uF` | `ripple.cir` | a recorded what-if: the same with 1 µF, which trips. It carries no assertion |

## What is approximated

- **`U-FUSE` is behavioural (`efuse.inc`), written from the TPS2660 datasheet's
  numbers.** TI's own model is encrypted and not banked. It has the UVLO and
  power-on-reset comparators, the dVdT ramp and its gain, a current limit, the
  reverse comparator with its two thresholds, the power-good delay, FLT, IMON
  and the fault latch.
- **Its thermal model is an assumption.** Two Foster stages (12 K/W with
  25 ms, 26.6 K/W with 5 s) that sum to the datasheet's junction-to-ambient
  figure and are fitted by eye to its thermal-shutdown plot. **Every latch
  time and junction temperature in the results depends on it.** That the fuse
  limits, and at what current, does not.
- **The fast-trip comparator is not modelled.** The limit acts at once, so the
  first microsecond of a short is the cable's inductance against the limit.
  The real part overshoots to its fast-trip level for 250 ns first.
- **The limit and the ramp are joined by a smooth minimum 1 mA wide**, so the
  solver has a derivative at the knee. Below the limit the FET is a plain
  resistor.
- **`U-ISO` is `module/instrument-supply`'s behavioural model** fed from a
  stiff source: its input side is that circuit's question.
- **The instrument (`inst.inc`) is rebuilt from `carrier/power-entry-instrument`'s
  netlist**: its limiter FET with its gate network, its bulk capacitors, its
  buck as a constant-power load above 8 V, its 12 V loads as a current. The
  FET is a level-1 model fitted to its on-resistance and threshold.
- **The cable is lumped**: one resistance and one inductance per leg, each
  inductance with 100 Ω across it (the pair's own impedance), which is what
  damps the plug's edge in a real cable and what a bare lumped inductor would
  leave out. Ringing at the connector is therefore indicative.
- **The plug and the faults are conductances that grow over about 10 µs.**
  Contact bounce is not modelled; `quick-replug` stands in for it at 2 ms.
- **`unplugged-ripple` drives the fuse's input with a sine** at the
  converter's switching frequency, at 20 mV and at the datasheet's no-capacitor
  ceiling of 100 mV p-p. Real ripple has edges; the margin at 100 mV is 3.5 mV.
- From memory, marked in `sims.yaml`: the ceramic's DC-bias factor.
