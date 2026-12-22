# Pitch output — VREF buffer and the 1 V/oct amplifier

Turns the DAC's 0–5 V pitch output into the −2.5 V to +7.5 V at the PITCH jack,
1 V per octave, and buffers the DAC's 2.5 V reference for itself and for the
breath shaper. One dual op-amp of its own, one matched resistor pair, and
a jack that survives being shorted, patched to another output, and hot-plugged.

Provenance marks: `[ds FILE p.N]` is a banked datasheet page, `[calc]` shows its
arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`.

```
 VREF ──[R-VREF-IN 1k]──┬──(+)
                 [C-VREF-IN 1uF]  [U-PITCH OPA2192IDR]  section B
                        │         ────────┬──────────────────── VREF_BUF ──► module/breath-shape
                       GND   ┌─(−)        │
                             └────────────┤
                                          │
                              [RN-PITCH RES21A10DDFR]
                                      R1 10k   (pin 1 to pin 2)
                                          │
                 ┌────────────────────────┼──── R2 10k (pin 2 to pin 3) ────────────┐
                 │                        │                                         │
                 │   ┌──[C-FB-PITCH 4.7nF]┤                                         │
                 │   │                    │                                         │
                 └───┼───────────────────(−)                                        │
                     │      [U-PITCH OPA2192IDR]  section A                     │
 DAC_PITCH ──[R-AA-PITCH 2.4k]──┬──(+)   ───┴──[R-ISO-PITCH 1k]──┬──────────┬───────┴── J-PITCH tip
                     [C-AA-PITCH 10nF]                           │          │
                                │                    [C-JACK-PITCH 1nF] [D-ESD-PITCH PESD15VL1BA]
                               GND                               │          │
                                                                GND        GND (sleeve)
```

C-FB-PITCH runs from the amplifier's **output pin** to its (−) input. R2 runs
from the (−) input to the **jack tip**, on the far side of R-ISO-PITCH. U-PITCH
is an OPA2192 in SOIC-8: pins 1/2/3 (section A, the pitch amplifier: out, −, +),
7/6/5 (section B, the follower), V− 4, V+ 8 `[ds TI-OPA2192.pdf p.5]`, with
[C-DEC-PITCH-P 100nF] at pin 8 and [C-DEC-PITCH-N 100nF] at pin 4. The package
is this circuit's alone: no integrated circuit on the module is shared between
two circuits (ADR 0032).

**Why an OPA2192 here and OPA4197 quads elsewhere.** The two are one family
(same 36 V process, 10 MHz, rail-to-rail in and out, inputs that may stand a
full supply apart, ±65 mA output); the OPA2192 is the trimmed grade, ±25 µV
and ±0.5 µV/°C maximum in SOIC `[ds TI-OPA2192.pdf p.8]` against the OPAx197's
±100 µV and ±2.5 µV/°C `[ds OPA2197.pdf p.7]`. The pitch stage is the one place
on the module where that difference is in the budget.

## Transfer

`PITCH_OUT = (1 + R2/R1) × V(DAC_PITCH) − (R2/R1) × VREF_BUF = 2 × V(DAC_PITCH) − 2.5 V`

The DAC's 0–5 V becomes −2.5 V to +7.5 V; the instrument's range of −2 V to
+7 V uses the DAC from 0.25 V to 4.75 V, clear of both ends where a DAC's
linearity is worst. In codes the law is on `module/dac`, *Code to voltage*.

Simulated on TI's device model with nominal parts: gain 2.000000, intercept
−2.5000 V `[sim dc-transfer]`. The amplifier's output sits at 7.9 V for +7 V at
the jack into 10 kΩ `[sim dc-load]`, 3.5 V inside the rail.

The reference is subtracted rather than a ground-referred offset added, so the
reference's own error and drift enter the offset and the gain of the DAC's
output in a fixed ratio and the two-point calibration below sees one line.

## VREF buffer

Section B is a follower. R-VREF-IN and C-VREF-IN ahead of it are a 159 Hz
low-pass `[calc: 1/(2π × 1 kΩ × 1 µF)]` on the reference's noise, and they keep
the DAC's REF pin looking into 1 kΩ rather than into a capacitor it was not
compensated for (C-REF on `module/dac` is that pin's capacitor). The follower's
input takes picoamps; the REF pin supplies 4.4 nA `[sim power-on]` in
`module/dac`.

VREF_BUF's loads are R1 of the pitch pair (at most 0.5 mA) and whatever
`module/breath-shape` hangs on it. The mods do not use it (`module/mod-out`,
*The tap*).

## Static errors

Removed by a two-point calibration of the pitch jack against a meter, stored in
the instrument:

- RN-PITCH's ratio, ±0.05 % max `[ds TI-RES21A.pdf p.6]`, moves the gain by
  ±0.025 %: 1.9995 to 2.0005 `[sim dc-transfer]`. Its absolute value, ±12 %
  `[ds TI-RES21A.pdf p.7]`, moves both resistors together and the gain not at
  all.
- The reference's initial value, the DAC's gain and offset error
  `[ds TI-DAC80508.pdf p.7, p.9]`, and both op-amp offsets, ±25 µV max each
  `[ds TI-OPA2192.pdf p.8]`.

Not removed by two points:

- DAC integral nonlinearity, ±1 LSB max `[ds TI-DAC80508.pdf p.7]`: ±153 µV at
  the jack, **±0.18 cent** `[calc: 76.3 µV × 2 / 0.8333 mV per cent]`. A
  per-octave table removes most of it; the budget below does not assume one.
- DAC channel-to-channel DC crosstalk, 10 µV with all other channels moving full
  scale `[ds TI-DAC80508.pdf p.8]`: 20 µV, 0.024 cent.

## Load

R-ISO-PITCH is inside the loop: R2 senses the jack tip, so the jack's DC output
impedance is 1 kΩ divided by the loop gain, and the 1 kΩ still stands between
the amplifier and whatever the jack touches.

| Load | Shift at the jack, −2 V / +7 V | Source |
|---|---|---|
| 10 kΩ against 100 kΩ | +0.3 µV / −1.0 µV | `[sim dc-load]` |
| open against 100 kΩ | under 0.2 µV | `[sim dc-load]` |
| rails 10.6 V to 12.5 V at J-LINK | under 1 µV | `[sim dc-supply]` |

A cent is 833 µV. Ten oscillators on a passive multiple do not detune the note.

## Stability

Three parts set the dynamics and must be changed together or not at all.

- **Loop.** C-FB-PITCH closes the loop locally at high frequency, where R2 and
  the load are out of the picture. Phase margin is 69° with anything from
  nothing to 100 nF on the jack `[sim loop]`.
- **Response.** With an ideal amplifier the jack follows the (+) input as
  `(2 + s·τ) / (1 + s·τ + s²·Cf·CL·R-ISO·R2)`, `τ = Cf × (R2 + R-ISO) = 51.7 µs`
  `[calc]`: a pole at 3.1 kHz, a zero at twice that, and a quality factor of
  `√(CL × R-ISO × R2 / Cf) / (R2 + R-ISO)` that grows with the load `CL`
  `[calc]`. Q reaches 0.62 at 22 nF and 0.71 at 28 nF.
- **The DAC-side filter cancels the zero.** R-AA-PITCH × C-AA-PITCH = 24 µs
  against the zero's τ/2 = 25.9 µs `[calc]`. What is left from DAC pin to jack
  is one pole, −3 dB at 3.2 kHz `[sim noise]`: DAC steps and glitches become
  slopes, and nothing peaks.

| On the jack | Overshoot of a note step, nominal | Worst corner | Within 1 cent of a semitone |
|---|---|---|---|
| nothing to 10 nF | 0 % | 0 % | 0.19–0.23 ms nominal, 0.27 ms worst |
| 22 nF | 1.9 % | 3.3 % | 0.21 ms nominal, 0.22 ms worst |
| 47 nF | 13 % | 15 % | recorded limit, not supported |
| 100 nF | 28 % | 31 % | recorded limit |

`[sim step]`, `[sim step-heavy]`; corners are C-FB-PITCH and C-AA-PITCH ±5 %,
R-ISO-PITCH ±1 %, RN-PITCH ±12 %. **The supported load is 0 to 22 nF**: 2 m of
patch cable is about 0.2 nF, so the bound is another module's input filter or
several jack capacitors on a multiple. Past it the stage is still stable — the
loop margin does not move — but a step rings once.

### Plug-in

Joining the jack to a discharged capacitance while it holds +7 V
`[sim plug]`, `[sim plug-heavy]`:

| Capacitance | Dip | Rebound past the note | Within a cent again |
|---|---|---|---|
| 0.2 nF (a cable) | 1.2 V | none | 0.20 ms |
| 1 nF | 3.5 V | 1.4 % | 0.22 ms |
| 22 nF | 6.7 V | 18 %, once | 0.35 ms |

The dip is charge sharing with C-JACK-PITCH and cannot be designed out of any
output. What matters is that the recovery is one excursion and not a ring; into
a cable there is no rebound at all.

## Abuse and protection

| Event | Result | Source |
|---|---|---|
| Tip shorted to sleeve, any note | The amplifier rails; 10–12 mA, 0.10–0.15 W in R-ISO-PITCH, indefinitely. VREF_BUF moves 1.5 mV while it lasts. | `[sim short]` |
| Short released | The jack jumps to within a volt of the rail the amplifier was sitting on and is back within a cent in 0.5 ms. A patched oscillator chirps once. | `[sim short]` |
| Patched to a stiff output at ±12.6 V | 22–24 mA, 0.49–0.59 W in R-ISO-PITCH against 0.66 W `[ds PANASONIC-ERJ-P08-ANTI-SURGE-THICK-FILM.pdf p.1]`; the amplifier at a third of its ±65 mA limit `[ds TI-OPA2192.pdf p.9]`. Indefinitely. | `[sim patch]` |
| Patched to another output through its 1 kΩ | Against +12.6 V the stage still holds its note; against −12.6 V it rails and the jack is wrong (−0.8 V where +2.5 V was asked) for as long as the patch stays. No damage: 12 mA, 0.14 W. | `[sim patch]` |
| ESD at the tip | D-ESD-PITCH clamps at the jack: 44 V at 5 A `[ds NEXPERIA-PESD15VL1BA.pdf p.4]`. | — |

**Why the TVS and no rail diodes.** R2 of RN-PITCH connects the jack tip
directly to a part rated ±1 kV HBM and ±135 V instantaneous
`[ds TI-RES21A.pdf p.4]`; without a clamp at the tip a hand on the plug kills
the gain pair. The TVS holds the tip under the pair's rating and R-ISO-PITCH
and R2 limit what reaches the op-amp, itself ±4 kV HBM `[ds TI-OPA2192.pdf p.6]`.
Diodes to the rails would add leakage that drifts with temperature on the one
node where microvolts count, and would steer a neighbour's rail into P12A; a
patch to ±12.6 V needs no clamp at all, because it is inside the TVS's 15 V
standoff and the op-amp's inputs may stand a full supply apart (the OPAx192 has
no diodes between them `[ds TI-OPA2192.pdf p.1]`).

The TVS's leakage, 50 nA max at 15 V `[ds NEXPERIA-PESD15VL1BA.pdf p.4]`, flows
into a node the loop holds: it is a load, and the *Load* table says what loads
do.

**The jack's switch contact is left open.** It touches the tip when nothing is
plugged in. Grounded, it would be the short of the first row whenever the jack
is empty, and the release chirp would land on every plug-in.

## Noise

11.5 µV RMS at the jack, 10 Hz to 100 kHz; 10.9 µV in the audio band
`[sim noise]` — 0.014 cent. Nearly all of it is the DAC's output noise through
the gain of 2, band-limited by the 3.2 kHz pole; the reference's contribution
is held down by C-VREF-IN.

## Pitch error budget

Drift over 10 °C after calibration, at +7 V, the worst note
(1 cent = 0.8333 mV):

| Term | Datasheet figure | At the jack | Cents |
|---|---|---|---|
| DAC reference | 5 ppm/°C max `[ds TI-DAC80508.pdf p.9]` | 2.8 × 2.5 V × 50 ppm = 350 µV | 0.42 |
| DAC gain drift | 1 ppm of FSR/°C typ `[ds TI-DAC80508.pdf p.7]` | 10 V × 10 ppm × 0.95 = 95 µV | 0.12 |
| DAC offset drift | 1 µV/°C typ `[ds TI-DAC80508.pdf p.7]` | 2 × 10 µV = 20 µV | 0.024 |
| RN-PITCH ratio | ±2 ppm/°C max `[ds TI-RES21A.pdf p.7]` | 20 ppm × (4.75 − 2.5) V = 45 µV | 0.054 |
| Amplifier offset drift | ±0.5 µV/°C max, SOIC, 0 to 85 °C `[ds TI-OPA2192.pdf p.8]` | 2 × 5 µV = 10 µV | 0.012 |
| Buffer offset drift | the same | 1 × 5 µV = 5 µV | 0.006 |
| RN-PITCH voltage coefficient | ±0.15 ppm/V `[ds TI-RES21A.pdf p.7]` | under 2 µV | 0.002 |
| Load, 10 kΩ against 100 kΩ | — | 1 µV `[sim dc-load]` | 0.001 |
| **Sum** | | | **0.63 linear, 0.44 RSS** |

All `[calc]`. Separately and not drift: DAC nonlinearity ±0.18 cent and DAC
crosstalk 0.024 cent (*Static errors*). Also outside it, because they are
ageing and not temperature: the reference's thermal hysteresis, 50 ppm on the
first cycle and 18 ppm on each further one, and its 4.8 ppm over 1600 hours
`[ds TI-DAC80508.pdf p.9]` — 0.42, 0.15 and 0.04 cent at +7 V `[calc: ppm ×
7 V]`. They are what a recalibration is for. The reference is 66 % of the linear sum;
nothing in this circuit can improve on it, and nothing in this circuit is the
next largest term.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `VREF` | in | `module/dac` | — | the DAC's REF pin; loaded by R-VREF-IN into C-VREF-IN only |
| `DAC_PITCH` | in | `module/dac` | `pitch-transfer` | 0–5 V; sees 2.4 kΩ into 10 nF |
| `P12A`, `N12A` | in | `module/cv-supply` | — | U-PITCH's rails |
| `GND` | ref | `module/rail-entry` | — | the CV board's plane |
| `VREF_BUF` | out | `module/breath-shape` | — | 2.5 V buffered; low impedance, not for capacitive loads over 1 nF without a series resistor |
| `PITCH_OUT` | out | jack tip, off-board | `pitch-cents-budget`, `pitch-cap-load-limit` | 1 V/oct |

## Layout

- **R2's jack end is a sense line.** Pin 3 of RN-PITCH goes to the jack-side pad
  of R-ISO-PITCH by its own trace, joining the output there and nowhere
  earlier. Any trace resistance between that junction and the jack tip is
  outside the loop: keep it under 10 mΩ (a few millimetres of 0.5 mm trace).
- RN-PITCH against U-PITCH pin 2; C-FB-PITCH directly between pins 2 and 1. The
  (−) node is three pads and nothing else: no test point, no via stub.
- RN-PITCH pin 4 to ground, **pin 8 a bare pad**; pins 5, 6 and 7 to ground.
- Keep RN-PITCH away from R-ISO-PITCH, the five R-OUT resistors and U-REG-AVDD:
  each can dissipate, and the pair's ratio drift is the term that responds to a
  gradient across the package.
- R-AA-PITCH and C-AA-PITCH at U-PITCH pin 3, C-AA-PITCH's ground beside
  C-VREF-IN's: the two inputs of the pitch equation share one ground point.
- The jack's sleeve returns to the ground plane at the jack; D-ESD-PITCH and
  C-JACK-PITCH across the jack's own pins.
- C-DEC-PITCH-P at pin 8, C-DEC-PITCH-N at pin 4.

## Open

- **The simulations run on TI's OPAx197 model**, not an OPA2192 model. Same
  family and the same dynamic figures (`sim/README.md`); the first board's step
  response into 22 nF decides whether the difference is visible.
- **The two-point calibration and whether a per-octave table follows it.** The
  hardware supports either. The firmware's calibration scope decides; ±0.18 cent
  of nonlinearity is the price of two points.
- **Thermal gradient across RN-PITCH.** The budget uses the datasheet's ratio
  drift for a uniform temperature. The first board decides it: +7 V on a
  6½-digit meter while a mod jack is shorted and released.
- **RN-PITCH supply.** LCSC stock was 29 pieces when checked; TI direct is the
  second source. Decided at ordering.
- **The plug and short models.** A plug is an ideal switch onto a capacitor and
  the TVS is its capacitance and leakage. Real contacts bounce; the first
  board's jack on a scope decides whether the 22 nF row is ever seen.
