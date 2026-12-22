# Breath shape — gain, curve, offset and the BREATH jack

Everything between `BR_N0` and the BREATH jack: how hard the player has to
blow for full output (GAIN), the shape of the response between nothing and
full (CURVE), where the output rests (OFFSET), and the jack. Six op-amp
sections — the four of U-QC, a quad, and the two of U-BR-OUT, a dual; both
packages are this circuit's alone (ADR 0032) — three panel pots, five signal
diodes. No trimmers.

Provenance marks: `[ds FILE p.N]` is a datasheet page, `[calc]` shows its
arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`, `[assumption]`
is what it says.

Signals, all in volts: `x'` is the breath after GAIN, 0 at rest and 5 at full
scale; `s'` is its square, `x'²/5`; `y'` is what the CURVE knob picks. The
node `BR_N` carries `−x'`.

```
 REF5 — twice the reference, for the breakpoints and the offset

 VREF_BUF ──[R-REF5-IN 100k]──┬──(+)
                      [C-REF5-IN 100nF]   [U-BR-OUT OPA2192IDR]  section A
                              │           ──────┬────────────── REF5  (5.000 V)
                             GND    ┌──(−)      │
                                    ├──[R-REF5-FB 10k]──┘
                              [R-REF5-G 10k]
                                    │
                                   GND

 GAIN — a divider, then a fixed gain of 4.4 that passes only breath

 BR_N0 ──[R-BR-FILT 392R]──┬── GAIN_TOP ──┬─────────────────┐
                    [C-BR-FILT 15nF]      │CW               │
                           │        [POT-GAIN 50k linear] [R-GAIN-PAR 10k]
                          GND             │W ── GAIN_W ──┬──┼──────────(+)
                                          │CCW     [R-GAIN-W 1M]    [U-QC OPA4197IDR]  section A
                             GAIN_FLOOR ──┴──────────────┴──┘       ───── GAIN_OA
                                          │                 ┌──(−)           │K
                                   [R-GAIN-FLOOR 2.61k]     │         [D-GAIN-B 1N4148W]
                                          │                 │                │A
                                         GND                │            GAIN_MID
                                                            │                │K
                                  GND ──[R-GAIN-G 10k]──────┤         [D-GAIN-A 1N4148W]
                                                            │                │A
                                                            └─[R-GAIN-FB 34k]┴──── BR_N  (= −x')

 SQUARER — four chords of x'²/5

 BR_N ─────[R-SQ-LIN 75k]──────────────────────┬── SQ_SUM ──┬──[R-SQ-FB 10k]──┐
                                               │            ├──[C-SQ-FB 100pF]┤
 GAIN_MID ─[R-SQ-A1 17.8k]─┬─ SQ_K1 ─K[D-SQ-1 1N4148W]A─────┤            │         │
        REF5 ─[R-SQ-B1 84.5k]┘                              │           (−)        │
 GAIN_OA ──[R-SQ-A2 17.8k]─┬─ SQ_K2 ─K[D-SQ-2 1N4148W]A─────┤     [U-QC OPA4197IDR]  section B
        REF5 ─[R-SQ-B2 31.6k]┘                              │           (+)─GND    ├── SQ  (= s')
 GAIN_OA ──[R-SQ-A3 15.8k]─┬─ SQ_K3 ─K[D-SQ-3 1N4148W]A─────┘
        REF5 ─[R-SQ-B3 18.7k]┘

 LOG — the mirror image of the square about the straight line

 BR_N ──[R-LOG-N 10k]──┬── LOG_SUM ──┬──[R-LOG-FB 20k]───┐
 SQ ────[R-LOG-S 20k]──┘             ├──[C-LOG-FB 100pF]─┤
                                    (−)                  │
                              [U-QC OPA4197IDR]  section C
                                    (+)─GND              ├── LOG  (= 2x' − s')

 CURVE, OFFSET and the output

 SQ ───┬─────────────────┐CW
  [R-CURVE-CW 2.2M]  [POT-RESP 50k linear, centre detent]
       ├─────────────────┤W ── CURVE_W (= y') ──┬─────────────(+)
  [R-CURVE-CCW 2.2M]     │               [C-CURVE-W 100pF]   [U-BR-OUT OPA2192IDR]  section B
 LOG ──┴─────────────────┘CCW                   │            ───┬── BREATH_AMP ──[R-OUT-BREATH 1k]──┬── J-BREATH tip
                                               GND   ┌──(−)     │                                   │
 REF5 ──┬────────────┐CCW                            ├─[R-OUT-FB 20k]──┤                 [C-JACK-BREATH 1nF]
        │     [POT-OFFSET 10k linear]                ├─[C-OUT-FB 100pF]┘                 [D-ESD-BREATH PESD15VL1BA]
        │            │W ── OFF_W ──┬──(+)            │                                              │
        │            │CW    [C-OFF-W 100nF]  [U-QC OPA4197IDR]  section D                          GND (sleeve)
        │           GND            │         ───┬─OFF_OUT─[R-OUT-G 20k]──┘
        │                         GND  ┌──(−)   │
        └──[R-OFF-G 10k]───────────────┼─[R-OFF-FB 10k]──┤
                                       └─[C-OFF-FB 100nF]┘
```

U-QC's supply pins carry [C-DEC-QC-P 100nF] and [C-DEC-QC-N 100nF]; U-BR-OUT's,
pins 8 and 4 `[ds TI-OPA2192.pdf p.5]`, carry [C-DEC-BO-P 100nF] and
[C-DEC-BO-N 100nF]. U-BR-OUT is an OPA2192, the OPAx197 family's trimmed grade:
the same part as `module/pitch-out`'s U-PITCH, so the board has one dual and
one quad on its reels. J-BREATH is one [J-BREATH PJ398SM]; its
switch contact is not connected.

The transfer, all of it:

`BREATH jack = 2 × y' + 10 V × (OFFSET rotation − ½)`,
`y' = (1 − k) × (2x' − s') + k × s'`, `k` the CURVE rotation,
`x' = G × (−BR_N0)` for negative `BR_N0` and 0 otherwise, `G` 1.01 to 4.25.

## Gain

POT-GAIN is a **divider ahead of a fixed-gain stage**, not a resistor in a
feedback path. Its wiper feeds an op-amp input and carries no current, so
wiper contact resistance and its noise convert to nothing. The stage's gain
is `1 + R-GAIN-FB / R-GAIN-G` = 4.40 `[calc: 1 + 34k/10k]`. The divider's
foot, R-GAIN-FLOOR, sets the least gain, and R-GAIN-PAR across the track
carries five-sixths of the divider's current, so the range belongs to 1 %
resistors and not to the pot's 20 % `[ds R0904N.pdf p.1]`.

`G = 4.40 × (2.61k + rotation × 8.333k) / (392 + 8.333k + 2.61k)`
`[calc: 8.333k = 50k ∥ 10k]`: linear in rotation, **clockwise for more**.

| Rotation | `x' / −BR_N0` `[sim gain]` | Sensor volts above its pedestal for full scale `[calc: 5 / (G × 0.98912)]` |
|---|---|---|
| full CCW | 1.013 | 4.99 V — more than the sensor's whole span; a full 6 kPa blow gives 9.2 V at the jack |
| ¼ | 1.814 | 2.79 V |
| ½ | 2.611 | 1.94 V |
| ¾ | 3.417 | 1.48 V |
| full CW | 4.247 | 1.19 V, 1.55 kPa |

At full CCW the jack follows the sensor volt for volt doubled: gain 1.002
from the sensor to `x'` `[calc: 1.013 × 0.98912]`. Over every tolerance end
of the pot and the five resistors, full CW is 4.17 to 4.32 and full CCW 0.96
to 1.08 `[sim gain-max, gain-min]`. The law bows 0.02 under the straight line
at mid-rotation, which is R-GAIN-W on the wiper `[sim gain: lin_err]`.

R-GAIN-W holds a lifted wiper at the divider's foot: least gain, never an
open input.

**R-BR-FILT and C-BR-FILT** are a 27 kHz low-pass `[calc: 1/(2π × 392 Ω ×
15 nF)]` between the in-amp and everything here. It is above the link's WIDE
corner and keeps the in-amp's noise beyond the audio band from being
multiplied by the gain. The in-amp needs the resistor to drive the capacitor:
R × C must be 5 µs or more `[ds ADI-AD8226.pdf p.24]`; it is 5.9 µs `[calc]`.

**The half-wave loop.** The op-amp's output reaches `BR_N` through two diodes
in series, and R-GAIN-FB closes the loop from `BR_N`. For breath (`BR_N0`
negative) the output sits two diode drops below `BR_N` and the loop holds
`BR_N = −x'` exactly; the drops are inside the loop. For `BR_N0` positive the
output goes to the positive rail, both diodes are off, and `BR_N` is 0 V
through R-GAIN-FB and R-GAIN-G. **That is the resting state**, since firmware
leaves `BR_N0` a few millivolts positive (`module/breath-receive`, *Zero*),
and it is the state with the instrument off.

The two diodes are there for the squarer, below. One would do for the
rectifier.

**Coming off the rail.** The amplifier rests at +11.37 V `[sim idle]` and has
to slew 12 V before a breath appears at `BR_N`. A step from the 5 mV rest
margin into breath reaches 10 % at the jack in 9 to 11 µs and 90 % in 23 to
25 µs; from the DAC's 2.5 V power-on state, 90 % in 31 to 32 µs; no overshoot
in either `[sim onset]`. The fastest SW-BW position has a 38 µs rise time
(below), so the dead time is inside the link's own.

Resting, the amplifier's two inputs are up to 11 V apart (the wiper follows
`BR_N0`; the inverting input is at 0 V). The OPAx197's inputs are rated for
the whole supply between them `[ds OPA2197.pdf p.5]` and draw nothing there.

**The onset blip.** That 12 V swing couples through the breakpoint diodes'
capacitance into the squarer for some tens of microseconds. With CURVE full
counter-clockwise the jack dips 2.1 to 2.5 mV under its resting level
`[sim family: onset_dip_mv]` before it rises; at the detent the
squarer cancels out of the output and there is no blip. It is recorded
because it is the one place the output is not monotonic.

## REF5

`REF5 = 2 × VREF_BUF` = 5.000 V, 4.995 to 5.005 V over its two 0.1 %
resistors `[sim offset-centre]`. It sets the squarer's breakpoints and the
ends of the OFFSET range, and it supplies 1.7 mA at most `[calc: 0.5 mA
POT-OFFSET, 0.5 mA R-OFF-G, 0.5 mA the three R-SQ-B, 0.25 mA its own
divider]`. R-REF5-IN and C-REF5-IN are a 16 Hz low-pass on the reference's
noise `[calc: 1/(2π × 100 kΩ × 100 nF)]`; REF5 takes 50 ms to arrive at
power-on `[calc: 5 τ]`.

The squarer's breakpoints are fixed voltages and `x'` is not referred to the
reference, so a REF5 error moves the curve's shape by its own fraction:
0.1 % of REF5 is under 0.1 % of full scale at any point.

## Squarer

Section B is an inverting amplifier whose input resistance falls in three
steps as `x'` rises: a piecewise-linear `s' = x'²/5` in four chords.

| Chord | Starts at `x'` `[calc]` | Slope added, `R-SQ-FB / R` | Slope |
|---|---|---|---|
| 1 | 0 | 10k / 75k | 0.133 |
| 2 | 1.05 V + 0.21 `V_d` | 10k / 17.8k | 0.695 |
| 3 | 2.82 V − 0.44 `V_d` | 10k / 17.8k | 1.257 |
| 4 | 4.22 V − 0.16 `V_d` | 10k / 15.8k | 1.890 |

Each breakpoint is where a diode starts to conduct: its cathode node is a
divider between REF5 and a negative copy of `x'`. `V_d` is one diode drop.

**Why the dividers hang off the gain stage's diodes.** Fed from `BR_N`
itself, each breakpoint would sit at `5 × Ra/Rb + V_d × (Ra + Rb)/Rb`: every
one of them late by 1.2 to 1.85 diode drops, moving together by 2 mV/°C times
that and by a reel's forward-voltage spread. Instead the first divider is fed
from `GAIN_MID`, one drop below `BR_N`, and the other two from `GAIN_OA`, two
drops below. A drop subtracted there cancels the drop of the breakpoint diode:
what is left is the `V_d` coefficients in the table, +0.21, −0.44 and −0.16
`[calc: (Ra + Rb)/Rb − 1 for the first, − 2 for the others]`, small and of
both signs. The seven resistor values were fitted in ngspice with the diodes
in place, then moved to E96.

**All five diodes are one part from one reel** (BOM row D-SHAPE) so that they
track.

Fit, on TI's op-amp model, nominal parts `[sim law]`:

| `x'` | ideal `x'²/5` | 10 °C | 25 °C | 45 °C |
|---|---|---|---|---|
| 0.5 V | 0.050 | 0.067 | 0.067 | 0.066 |
| 1.0 V | 0.200 | 0.162 | 0.167 | 0.173 |
| 1.5 V | 0.450 | 0.452 | 0.458 | 0.466 |
| 2.0 V | 0.800 | 0.785 | 0.791 | 0.800 |
| 2.5 V | 1.250 | 1.235 | 1.241 | 1.249 |
| 3.0 V | 1.800 | 1.821 | 1.825 | 1.831 |
| 3.5 V | 2.450 | 2.435 | 2.439 | 2.445 |
| 4.0 V | 3.200 | 3.179 | 3.187 | 3.198 |
| 4.5 V | 4.050 | 4.064 | 4.071 | 4.080 |
| 5.0 V | 5.000 | 4.980 | 4.986 | 4.994 |

| Condition | Worst error anywhere on 0–5 V, of 5 V | `s'` at 5 V | Sim |
|---|---|---|---|
| nominal, 25 °C | +0.51 %, −0.68 % | 4.986 V | `law-25` |
| nominal, 10 °C and 45 °C | +0.61 %, −0.77 % | 4.980 to 4.994 V | `law` |
| the eight 0.1 % resistors at every end, 25 °C | +0.78 %, −0.83 % | 4.966 to 5.006 V | `law-tol` |
| a reel at either end of the 1N4448W's forward-voltage window, loop diodes 9 mV off the others, 10 °C and 45 °C | +1.46 %, −1.24 % | 4.947 to 5.038 V | `law-lot` |
| a reel 100 mV high or low, twice that window, 25 °C | +0.84 %, −0.89 % | 4.965 to 5.007 V | `law-lot-wide` |

Targets were 1.5 % at 25 °C and 2.5 % from 10 to 45 °C; every row is inside
them. The slope never exceeds 1.865 `[sim law, law-lot: slope_max]`, which
matters below.

The diode is a fitted model, not a vendor's: the 1N4148W has no banked SPICE
model, and its datasheet guarantees one forward-voltage point
`[ds 1N4148W.pdf p.2]`. The lot corners are the 1N4448W's guaranteed window
`[ds 1N4448W.pdf p.2]` applied to it, and `law-lot-wide` doubles them.

## Curve

Section C makes `LOG = 2x' − s'` `[calc: −(20k/10k)(−x') − (20k/20k) s']`:
the square reflected about the straight line. POT-RESP runs between the two,
`SQ` at its clockwise end, and its wiper **is** the signal — it goes to the
output amplifier's input and nowhere else, so its 20 % track tolerance and
its contact resistance do not enter.

`y' = x' + (2k − 1)(s' − x')`: at the detent, `k = ½`, the squarer drops out
and `y' = x'` exactly.

At the jack, unloaded, offset at centre `[sim family]`; the same at every
GAIN setting:

| `x'` | CCW (logarithmic) | detent (linear) | CW (exponential) |
|---|---|---|---|
| 0 | 0.000 V | 0.000 V | 0.000 V |
| 1.25 V (¼) | 4.397 V | 2.499 V | 0.601 V |
| 2.5 V (½) | 7.517 V | 4.999 V | 2.482 V |
| 3.75 V (¾) | 9.432 V | 7.499 V | 5.567 V |
| 5 V (full) | 10.027 V | 9.999 V | 9.972 V |

**The end points do not move with the knob.** At `x' = 5 V`, `s'` is 5 V, so
`LOG` is 5 V and every mixture of the two is 5 V; the only error is the
squarer's own at that one point, which the knob scales by `(2k − 1)`. Nominal:
10 V within 0.3 % at any CURVE setting. With the log mix's and output stage's
0.1 % resistors at every end: 9.977 to 10.077 V CCW, 9.968 to 10.028 V at the
detent, 9.960 to 9.980 V CW `[sim endpoint-tol]`. Stacking the worst diode
reel, the worst temperature and the worst resistors gives −1.6 %, +1.3 % at
full CW `[calc: 2 × (4.947 − 0.020) × 0.999; 2 × (5.038 + 0.020) × 1.001]` —
0.1 % outside the 1.5 % target at that one stacked corner, inside it
everywhere else.

**Monotonic.** `LOG` rises as long as the squarer's slope is under 2, and it
is 1.865 at most, so `LOG`'s slope never falls below 0.135 `[sim law:
lg_slope_min]`. From `x'` = 50 mV to 5.25 V the jack never falls at any CURVE
or GAIN setting `[sim family]`. Beyond, with `BR_N0` taken all the way to the
in-amp's negative limit, the jack rises to its clip and stays there: 11.19 V
at nominal rails, at `x'` = 5.6 V at the detent, 5.3 V at full CW, and not
until the squarer itself clips (`x'` above 8 V) at full CCW
`[sim overblow]`. Nothing folds over.

R-CURVE-CW and R-CURVE-CCW hold a lifted wiper midway, the detent setting.

**The detent's accuracy is the pot's.** If the detent's electrical position
is off centre by 3 % of the track `[assumption]`, the "linear" setting bows by
1.5 % of full scale at mid-breath `[calc: (2 × 0.03) × 1.25 V × 2 / 10 V]`.
Open, below.

## Offset

`OFF_OUT = 2 × V(OFF_W) − REF5` `[calc: (1 + 10k/10k) × V(OFF_W) − (10k/10k) ×
REF5]`, and the output stage subtracts it. POT-OFFSET's **counter-clockwise
end is on REF5 and its clockwise end on GND**, so clockwise is more positive.

`jack offset = 10 V × (rotation − ½)`: −5.000 V, −2.500 V, 0.000 V, +2.500 V,
+5.000 V at the quarter points, each within 0.6 mV `[sim offset]`.

- **Zero is at the electrical centre exactly**, because REF5 enters twice and
  cancels: 0 V within 5.0 mV over the four 0.1 % resistors that set the two
  ratios `[sim offset-centre]`.
- **The pot's 20 % does nothing**: it is a divider with nothing on the wiper
  `[sim offset: maximum less minimum under 2 mV at every corner]`.
- **It does not interact with CURVE or GAIN**: the same three values at every
  CURVE setting `[sim offset]`.

C-OFF-W on the wiper and C-OFF-FB across the stage's feedback keep the pot's
wiper noise and REF5's out of the jack: 64 Hz and 159 Hz `[calc: 1/(2π ×
2.5 kΩ × 100 nF) at mid-rotation; 1/(2π × 10 kΩ × 100 nF)]`. The offset is a
setting, not a signal; it moves as fast as a hand.

POT-OFFSET has no detent. Its electrical centre is where the knob's pointer
says only as well as the pot's taper tolerance allows; the panel legend's 0
is a guide and a patched meter or the next module is the reference.

## Output

Section B of U-BR-OUT: `BREATH_AMP = 2 × y' − OFF_OUT`, R-OUT-BREATH outside the loop,
C-JACK-BREATH and D-ESD-BREATH at the jack — the same three parts and the
same jack as the other CV outputs (BOM rows R-OUT-CV, C-JACK-CV, D-ESD-CV,
J-CV; `module/pitch-out` derives them).

| | | |
|---|---|---|
| Range in play | 0 to 10 V, plus the offset | |
| Clip | 11.19 V at nominal rails | `[sim overblow]` |
| Into 100 kΩ / 10 kΩ | 1.0 % / 9.1 % low | `[sim load]` |
| Jack shorted to ground at full output | 9.9 mA, 0.10 W in R-OUT-BREATH, indefinitely; the jack returns to its level | `[sim short]` |
| Jack patched to a stiff −12.6 V while at +10 V | 22.5 mA, 0.51 W | `[sim patch]` |
| The same with the amplifier at its rail | 24 mA, 0.58 W `[calc: (11.4 + 12.6)² / 1 kΩ]` against a 0.66 W rating | `[ds PANASONIC-ERJ-P08-ANTI-SURGE-THICK-FILM.pdf p.1]` |

R-OUT-BREATH is outside the feedback loop, unlike the pitch jack's: breath is
not a calibrated voltage, 1 % into a 100 kΩ input is inside the GAIN knob's
reach, and an output that needs no compensation for a cable's capacitance is
worth more here.

## The chain, sensor to jack

With `module/breath-receive`'s network and in-amp ahead, GAIN at half, CURVE
at the detent:

| SW-BW | −3 dB `[sim chain-bw]` | 10–90 % rise `[sim chain-step]` | Overshoot |
|---|---|---|---|
| NARROW | 466 Hz | 749 µs | none |
| MID | 1.58 kHz | 219 µs | none |
| WIDE | 9.2 kHz | 38 µs | none |

The step is 1 V of breath at the sensor into 100 kΩ and 1 nF of patch cable.
NARROW and MID are the receive network's corners unchanged; WIDE is its
10.4 kHz and R-BR-FILT's 27 kHz together. Every pole is real: nothing rings.
`chain-bw` runs on a behavioural amplifier and `chain-step` on TI's; they
agree `[calc: 0.35 / 9.2 kHz = 38 µs]`.

## Noise

At the jack, electronics only (in-amp, DAC, reference, every resistor and
amplifier; not the sensor), SW-BW at WIDE, into 100 kΩ `[sim noise]`:

| State | At 1 kHz | 10 Hz – 10 kHz | 20 Hz – 20 kHz |
|---|---|---|---|
| at rest (any GAIN) | 52 nV/√Hz | 5.1 µV rms | 7.1 µV rms |
| blowing, GAIN at half | 776 nV/√Hz | 76 µV rms | 101 µV rms |
| blowing, GAIN full CW | 1.23 µV/√Hz | 121 µV rms | 161 µV rms |

Blowing, it is the in-amp's 145 nV/√Hz at `BR_N0` (`module/breath-receive`,
*Noise*) times the gain and the output's 2 `[calc: 145 × 2.61 × 2 = 757]`. At
rest the gain stage is off and the in-amp is disconnected from the jack: the
rest figure is the output and offset stages alone. 121 µV on 10 V is −98 dB.
No 1/f corner is modelled.

## States that are not playing

| `BR_N0` | Why | Jack, offset at centre `[sim idle]` |
|---|---|---|
| +5 mV | at rest, firmware's margin | −0.02 mV |
| +0.26 V | instrument off, DAC holding its zero | −0.03 mV |
| +2.5 V | instrument off, DAC at its power-on midscale | −0.1 mV |
| +5 V | DAC at full scale | −0.2 mV |
| +11.2 V | in-amp at its rail (a wrong lead on AGND_SENSE) | −0.4 mV |

The jack is at its offset setting and nothing else in every one, at either
end of GAIN. What is left is the two loop diodes' leakage into `BR_N`.

## What the player gets

For the panel page, in plain words:

- **GAIN** — how hard you have to blow for full output. Fully left, only the
  hardest blow the sensor can read gets there. Fully right, a quarter of that
  does. Evenly spread across the knob.
- **CURVE** — how the output grows between nothing and full. At the centre
  click it follows the breath evenly. To the left it rises quickly with soft
  breath and flattens toward the top; to the right it stays low and rises
  late. **Nothing and full stay where they are** whichever way it is turned;
  only the middle moves, by up to a quarter of the range either way.
- **OFFSET** — where the output rests with no breath: 0 V at centre, down to
  −5 V left, up to +5 V right. It adds to everything; it does not change the
  response.
- **BREATH jack** — 0 to 10 V with OFFSET at centre. It cannot go below its
  resting level, and above full it flattens at about 11 V.
- **The bandwidth switch** (`module/breath-receive`) — how fast the output
  may move: NARROW smooths flutter, WIDE passes growls and flutter-tongue.

## Layout

- **The five diodes together**, within a few millimetres of each other on one
  side of the board, away from the regulators and R-OUT resistors: they
  cancel only at one temperature. D-GAIN-A: anode on `BR_N`, cathode on
  `GAIN_MID`. D-GAIN-B: anode on `GAIN_MID`, cathode on `GAIN_OA`. D-SQ-1, -2,
  -3: anode on `SQ_SUM`, cathode on its `SQ_K` node.
- `SQ_SUM`, `LOG_SUM`, `OUT_SUM`, `OFF_SUM`, `GAIN_FB`, `REF5_M`: summing
  nodes. Resistors at the op-amp pin, no trace length, no pour under them.
- `GAIN_W`, `CURVE_W`, `OFF_W` run from a pot to an op-amp input at megohm
  impedance against nothing: short, away from the SPI lines, R-GAIN-W,
  R-CURVE-CW/CCW, C-CURVE-W and C-OFF-W at the op-amp end.
- R-BR-FILT at the in-amp's output pin; C-BR-FILT at POT-GAIN.
- R-OUT-BREATH, C-JACK-BREATH and D-ESD-BREATH at the jack, the capacitor
  and the diode returning to the sleeve pin.
- U-BR-OUT's section A (pins 1-3) is REF5 and section B (pins 5-7) the output
  stage `[ds TI-OPA2192.pdf p.5]`; C-DEC-BO-P at pin 8, C-DEC-BO-N at pin 4.
  Keep `BREATH_AMP` away from the pitch amplifier's inverting input.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `BR_N0` | in | `module/breath-receive` | — | 0 V at rest (firmware: a few mV positive), negative with breath, −4.55 V at the sensor's full scale; loaded by 11.3 kΩ behind 392 Ω |
| `VREF_BUF` | in | `module/pitch-out` | — | 2.500 V; loaded by 100 kΩ into an op-amp input, no DC current |
| `P12A`, `N12A` | in | `module/cv-supply` | — | U-QC, 4 mA quiescent `[ds OPA2197.pdf p.8]`, and U-BR-OUT, 2 mA `[ds TI-OPA2192.pdf p.9]`, plus up to 24 mA through R-OUT-BREATH into a fault |
| `GND` | ref | `module/rail-entry` | — | |

The BREATH jack's tip (`BREATH_OUT`) is this circuit's own net: the jack is
here.

## Open

- **The diode model is fitted, not a vendor's**, and the 1N4148W's
  forward-voltage spread at these currents (20 µA to 1 mA) is not guaranteed
  by its datasheet. *Decided by:* measuring `s'` at `x'` = 1, 2.5 and 5 V on
  the first board against the fit table; a reel outside `law-lot-wide`'s
  range shows there.
- **The end point at the stacked worst corner is −1.6 %** against a 1.5 %
  target, at full CW only. *Decided by:* the owner; a 0.05 % R-SQ-FB or
  sorting nothing else closes it, and the GAIN knob absorbs it in use.
- **POT-RESP's electrical position at its detent** is assumed within 3 %.
  *Decided by:* a measurement on the bought part (`SQ`-to-wiper against
  wiper-to-`LOG` resistance at the click).
- **The onset blip** is a simulated 2.5 mV for tens of microseconds, from a
  1.5 pF diode capacitance `[ds 1N4148W.pdf p.2]`; board capacitance between
  `GAIN_OA` and `SQ_SUM` adds to it. *Decided by:* a scope on the jack at
  CURVE full CCW on the first board.
- **Clipping is simulated on a behavioural amplifier**, because TI's model
  does not converge through a clip in ngspice 42; that the real part does not
  reverse phase there is the datasheets' statement `[ds OPA2197.pdf p.11,
  Figure 29]` for U-QC and `[ds TI-OPA2192.pdf p.26]` for U-BR-OUT. *Decided by:* overblowing the first board at GAIN full CW.
- **RV09's track tolerance** is not on its datasheet. Nothing here depends on
  it (the wiper is unloaded); recorded so nobody adds a load to that wiper.
