# mod-out simulations

`python3 tools/sim.py run hardware/module/mod-out/sim`

Includes `../../pitch-out/sim/pitch-out.lib` (the crosstalk sims put the real
pitch stage on the same rails) and takes parameters from `pitch-out`'s
`sims.yaml`: re-run after either changes.

| Sim | Deck | What it answers |
|---|---|---|
| `range`, `zero`, `range-supply` | `mod.cir` | both ends and the middle of the transfer at resistor and rail corners; DAC pin and tap currents |
| `clip` | `mod.cir` | where the output stops when asked for more than the rail, and how it comes back |
| `step` | `mod.cir` | a full-scale step into 0 to 100 nF |
| `short`, `patch` | `mod.cir` | jack to ground and to a stiff +-12.6 V |
| `crosstalk`, `crosstalk-shorted` | `mod.cir` | the pitch jack while all four mods step full scale together |
| `corner` | `mod-ac.cir` | the -3 dB point |
| `loop` | `mod-loop.cir` | phase margin |

## What is approximated

- **Crosstalk is through the rails only.** The deck has R-FILT and the derated
  bulk capacitors of `cv-supply` and both op-amp packages on them. It has no
  ground impedance, no trace coupling and no thermal coupling; those are
  layout properties and the page's Open section says what measures them.
- **All four mods are driven by identical sources** stepping at one instant.
- **The DAC outputs are ideal sources**: no output impedance, no glitch, no
  channel-to-channel crosstalk inside the DAC.
- **The rail's source and the capacitors' derating are assumptions** carried
  from `cv-supply`'s sims.
- **The TVS is its capacitance and leakage**; ESD and clamping are not
  simulated.
- `mod-loop.cir` breaks the loop with a large inductor and injection capacitor,
  which is valid here because the model finds its operating point with the loop
  closed at DC.
