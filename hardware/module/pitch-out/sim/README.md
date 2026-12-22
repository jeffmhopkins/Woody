# pitch-out simulations

`python3 tools/sim.py run hardware/module/pitch-out/sim` (about eight minutes:
256 runs on TI's device model)

The stage is one subcircuit, `pitch-out.lib`, which `dac` and `mod-out` also
include. Re-run those two after any change here.

**The op-amp model is the OPAx197's.** U-PITCH is an OPA2192: the same TI
family (same process, 10 MHz, 20 V/µs, 375 Ω open-loop output impedance,
±65 mA, 1 mA per amplifier `[ds TI-OPA2192.pdf p.8-9]`) with a lower trimmed
offset and drift. No deck names a package pin, so nothing here changes with the
part; what the OPA2192 improves is the two offset-drift rows of the page's
budget, which are `[calc]` and not simulated.

| Sim | Deck | What it answers |
|---|---|---|
| `dc-transfer`, `dc-load`, `dc-supply` | `pitch-dc.cir` | gain and intercept, the shift between 100 kohm, 10 kohm and open, and against the rails |
| `step`, `step-heavy`, `step-supply` | `pitch-step.cir` | a one-octave step into 0 to 22 nF (and 47 nF, 100 nF as recorded limits): overshoot and time to within a cent |
| `loop` | `pitch-loop.cir` | phase margin, loop broken at the op-amp's inverting input |
| `plug`, `plug-heavy` | `pitch-plug.cir` | a discharged capacitance switched onto the jack at +7 V |
| `short`, `patch` | `pitch-abuse.cir` | tip to ground, and tip to another output at +-12.6 V, stiff or through 1 kohm |
| `noise` | `pitch-noise.cir` | RMS noise at the jack and the -3 dB point from DAC pin to jack |

## What is approximated

- **DC transfer is a walked transient, not a `.dc` sweep.** ngspice finds a
  false operating point for this model in `.dc` and `.op` (the jack at 0.08 V
  for a -2 V code). `pitch-dc.cir` starts from the 0 V code, where the transient
  start is true, and steps the DAC through three codes with 4 ms holds. Values
  are read at the end of each hold; microvolt differences between loads are
  differences between three instances in one run, so solver tolerance is common
  to them.
- **`pitch-loop.cir` needs `gminsteps=100` and no `rshunt`** to find its
  operating point; every other deck needs `rshunt=1e10`. Both are in the decks.
  If a future ngspice changes this, `sim.py` refuses the run rather than report
  a number from a false operating point.
- **Noise is not from TI's model.** `pitch-noise.cir` uses behavioural
  single-pole amplifiers and white generators at the datasheets' densities for
  the DAC output, the reference and the op-amp input. No 1/f: the figure is
  honest above about 10 Hz and says nothing about drift-band wander.
- **The DAC is an ideal source** with a 1 us edge; the reference an ideal
  2.5 V. Their output impedances and C-REF are not in these decks.
- **RN-PITCH is two ideal resistors.** `r_abs` scales both, `r_ratio` scales
  R2 alone. No temperature or voltage coefficient: those are `[calc]` rows of
  the page's budget.
- **The TVS is 16 pF and 300 Mohm.** It never conducts here; ESD is not
  simulated.
- **A plug is an ideal switch** onto a capacitor, and a short is an ideal
  switch to a source. No contact bounce, no cable inductance.
- The step is one octave; a semitone is the same waveform scaled, and its
  time to within a cent is read off the octave step at the level that is one
  cent of a semitone step's scale.
