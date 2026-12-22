# dac simulations

`python3 tools/sim.py run hardware/module/dac/sim`

| Sim | Deck | What it answers |
|---|---|---|
| `power-on` | `dac-power-on.cir` | what the pitch jack and a mod jack do as the DAC passes from no supply, through its reference-alarm state, to its reset code; and what a mod jack would do with its offset taken from VREF_BUF instead |

It includes `../../pitch-out/sim/pitch-out.lib` and takes its parameters from
`pitch-out`'s `sims.yaml`, so it must be re-run after either changes.

## What is approximated

- **The DAC is three scripted states, not a device model.** Each output is a
  source that steps between 0 V and midscale at set times, with a 25 mV glitch
  on the step; REF is a source that comes up at the start of the alarm state.
  The order and the levels are the datasheet's text. The *times* are placeholders:
  how long the alarm state lasts is `cv-supply`'s `avdd` sim, and the voltage at
  which it ends has no published tolerance.
- **All DAC outputs step at the same instant with the same shape.** The mods'
  cancellation of a common step depends on that. Channel-to-channel skew inside
  the part is not modelled; at the mod stage's 2 kHz corner, skew of microseconds
  would add millivolts.
- The amplifiers are TI's OPAx197 model; the mod channel and its tap are as
  netlisted in `mod-out`, restated in the deck rather than included, because
  `mod-out` has no subcircuit library. A change to the mod stage's values must be
  made in this deck too. The values themselves come from `mod-out`'s netlist
  through `params_from`, so only a change of topology can go stale.
- No SPI. Frame format and timing are the datasheet's, stated on the page, and
  are not simulated.
