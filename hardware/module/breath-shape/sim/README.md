# breath-shape simulations

`python3 tools/sim.py run hardware/module/breath-shape/sim` (about fifteen
minutes: some 700 runs, six instances of TI's op-amp model in each)

The circuit is one subcircuit, `shape.lib`, exactly as netlisted. Its six
amplifiers are instances of a subcircuit `OPA` that **each deck defines**: a
wrapper round TI's OPAx197 model, or the behavioural amplifier where TI's
cannot be used (below). Four of the six are U-QC, an OPA4197; the REF5 doubler
and the output stage are U-BR-OUT, an OPA2192 — the same TI family with the
same dynamic figures and a lower trimmed offset `[ds TI-OPA2192.pdf p.8-9]`,
run here on the OPAx197 model. No deck names a package pin. The chain decks include
`../../breath-receive/sim/rxnet.lib` and `ad8226.lib` and take that sim's
`params:`; re-run this after any change there.

| Sim | Deck | Amplifier | What it answers |
|---|---|---|---|
| `law`, `law-25` | `law.cir` | TI | the squarer against `x'^2/5` at ten points and its worst error, at 10, 25, 45 C; its slope; LOG's slope |
| `law-lot`, `law-lot-wide` | `law.cir` | TI | a diode reel at either end of its forward-voltage window, the loop diodes off the others; twice the window |
| `law-tol` | `law.cir` | TI | the squarer's eight 0.1 % resistors, 256 corners |
| `family` | `family.cir` | TI | jack against `x'` at CURVE CCW / detent / CW and GAIN min / half / max; end point; monotonic to 5 % past full scale; the onset blip |
| `overblow` | `overblow.cir` | behavioural | BR_N0 to the in-amp's rail: does anything fold over when stages clip |
| `endpoint-tol` | `hold.cir` | TI | the jack at `x'` = 5 V with the log mix's and output stage's resistors at every end |
| `gain`, `gain-max`, `gain-min` | `hold.cir` | TI | the gain law across the knob; its ends at every tolerance end |
| `offset`, `offset-centre` | `hold.cir` | TI | the offset law, its independence of both pots' tolerance and of CURVE; zero at centre |
| `idle` | `hold.cir` | TI | the jack with BR_N0 positive, five states |
| `load` | `hold.cir` | TI | the loss in R-OUT-BREATH into 100 kohm and 10 kohm |
| `onset` | `step.cir` | TI | a note's start from the saturated resting state: time to 10 % and 90 %, overshoot |
| `chain-bw` | `chain-ac.cir` | behavioural | -3 dB, sensor to jack, in each SW-BW position |
| `chain-step` | `chain-step.cir` | TI | a 1 V step of breath at the sensor to the jack: rise time, overshoot |
| `noise` | `noise.cir` | behavioural | noise at the jack at rest and blowing, GAIN at half and full |
| `short`, `patch` | `abuse.cir` | TI | the jack shorted to ground, and joined to a stiff bus rail |

## What is approximated

- **The five diodes are one fitted SPICE diode**, not a vendor model: N, IS
  and EG fitted to Vishay's typical 1N4448W curves, the lot corner taken from
  that part's guaranteed window. `sims.yaml`'s header has the detail. The
  part bought is a 1N4148W from another maker.
- **TI's model in ngspice 42 does not find this circuit's operating point**
  when a stage is off its linear range, and does not converge through a
  clip. So: static values come from `hold.cir`, a transient that starts with
  every source at 0 V and walks them up (with the three 100 nF capacitors
  shrunk to 100 pF so it settles in milliseconds; they carry no current in a
  static state); transfers are transient ramps, not `.dc` sweeps; `family`
  stops 5 % past full scale, short of the output's clip.
- **The behavioural amplifier** (`overblow`, `chain-bw`, `noise`): a limited
  transconductance into 1 nF, clamped, buffered — gain-bandwidth, slew rate,
  DC gain, output limit and input voltage noise from the datasheet, nothing
  else. It has no offset, no bias current, no 1/f noise, no input
  capacitance. `overblow` proves only that the *circuit* does not fold over
  when a stage limits; that the *part* does not reverse phase is the
  datasheet's statement.
- **Temperature** moves the diodes and TI's model. Resistors have no
  coefficient here; 25 ppm/C over 35 C is 0.09 %, inside `law-tol`.
- **An assert cannot see a swept parameter** (`p[...]` in an assert is the
  nominal), so `hold.cir` computes `off_err_mv`, `lin_err` and `load_err`
  against the page's laws itself and the asserts read those.
- **Noise has no sensor in it** and no 1/f corner.
