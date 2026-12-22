# breath-receive simulations

`python3 tools/sim.py run hardware/module/breath-receive/sim` (about five
minutes: 3807 runs, most of them the three 1024-corner rejection sweeps)

The receiving network and the cable are one subcircuit, `rxnet.lib`; the
in-amp is another, `ad8226.lib`. `module/breath-shape/sim` includes both and
takes this file's `params:`. Re-run it after any change here.

| Sim | Deck | What it answers |
|---|---|---|
| `inamp-model` | `inamp.cir` | the behavioural in-amp against its datasheet: gain, bandwidth, rejection at 60 Hz and 5 kHz, output noise, REF resistance and gain, slew |
| `bw`, `bw-narrow`, `bw-mid`, `bw-wide` | `rx-ac.cir` | the corner in each SW-BW position at every tolerance end; the pass-band gain |
| `bw-film` | `rx-ac.cir` | a tarnished switch contact, 1 kohm and 10 kohm |
| `cmrr` | `rx-ac.cir` | common-mode rejection from 1 Hz to 330 kHz in each position, 1024 corners; the worst value inside the band and where the requirement is crossed |
| `cmrr-cable` | `rx-ac.cir` | the cable's own capacitance unbalance |
| `cmrr-ref` | `rx-ac.cir` | resistance in series with the in-amp's REF pin |
| `dc`, `dc-ground-offset` | `rx-dc.cir` | the transfer across the sensor's range; a ground difference of 0.3 V either way |
| `dc-unplugged`, `dc-instrument-off` | `rx-dc.cir` | the node with the cable out, and with the instrument unpowered at two DAC states |
| `dc-fault-breath`, `dc-fault-agnd` | `rx-dc.cir` | +12 V on either conductor at three rail voltages: the input node, the current, the output |
| `noise` | `rx-noise.cir` | noise at BR_N0 in each position |
| `switch-step`, `switch-step-nobleed` | `rx-sw.cir` | SW-BW moved a second after a hard blow, with the bleed resistors and without |

## What is approximated

- **The in-amp is behavioural.** ADI's model could not be fetched (the URL is
  in `sims.yaml`'s header). `ad8226.lib` is the datasheet's three-op-amp
  structure with its tabulated bias current, input capacitance, bandwidth,
  slew rate, swing and noise, and its common-mode rejection **held at the
  datasheet's minimums** at 60 Hz and 5 kHz with a single zero between them.
  `inamp-model` fails if the model stops matching the table. Above 5 kHz the
  model's rejection keeps falling at 20 dB per decade, which the datasheet's
  typical curve supports but does not guarantee.
- **The rejection corners are the network's**, on top of that in-amp: both
  ends' series resistors, both bias resistors, both common-mode capacitors
  and 1.5 pF of stray difference between the two input nodes. The stray is an
  assumption until a board is extracted.
- **The cable** is 100 pF between the pair's conductors and 50 pF from each
  to everything else, lumped. `cmrr-cable` unbalances the 50 pF pair by a
  figure quoted from memory.
- **The DAC's noise on REF** is a white generator at its datasheet density
  for gain 2 at midscale, which is high for the code used here.
- **No 1/f noise** anywhere.
- **`cmrr` at 1 Hz and DC**: the bleed resistors make the differential gain
  0.2 to 0.4 % lower above a few hertz than at DC; rejection is quoted
  against the gain at 1 Hz.
