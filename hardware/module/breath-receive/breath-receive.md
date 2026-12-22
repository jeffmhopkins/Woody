# Breath receive — the differential pair, its zero and its bandwidth switch

Takes the breath sensor's voltage off the umbilical's first pair, rejects what
the two grounds do to it over 2 m of cable, subtracts the sensor's resting
pedestal, and hands the breath shaper one node: `BR_N0`, zero at rest and
**negative-going with breath**. One instrumentation amplifier at unity gain, a
passive input network, and a slide switch on the board that sets how fast
the breath output may move.

Provenance marks: `[ds FILE p.N]` is a datasheet page, `[calc]` shows its
arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`, `[assumption]` and
`[from memory]` are what they say.

```
                                    P12A                       P12A
                                     │K2                        │+VS  [C-DEC-RX-P 100nF] to GND
                          [D-RX-BREATH BAV199]                  │
                                     │COM                       │
 BREATH_SENSE ──[R-RX-BREATH 10k]────┼────┬────────┬───── RX_N ─┤-IN (1)
  (J-UMB pin 1)                      │A1  │        │            │
                                    N12A  │   [C-RX-CM-BREATH 33pF]     [U-INAMP AD8226ARZ]
                          [R-RX-BIAS-BREATH 1M]    │            │   RG (2), RG (3) open: G = 1
                                          │        │            │
                                         GND      GND           │VOUT (7) ──────────── BR_N0 ──► module/breath-shape
                                                                │
              RX_N ──┬──────────────┬──────────────────┐        │REF (6) ──┬────────── DAC_ZERO ◄── module/dac
                     │              │                  │        │          │
              [C-RX-DIFF 680pF] [C-RX-BW-MID 3.9nF] [C-RX-BW-NARROW 15nF]  [C-RX-REF 1nF]
                     │              │ BW_MID           │ BW_NARROW         │
                     │              ├─[R-RX-BLEED-MID 10M]──┐  │          GND
                     │              │                  ├─[R-RX-BLEED-NARROW 10M]──┐
                     │             T2                 T1        │                 │
                     │              └──[SW-BW SS-13D07VG4]─┘  T3 open (WIDE)      │
                     │                       │C                 │                 │
              RX_P ──┴───────────────────────┴──────────────────┼─────────────────┘
                                                                │
                                    P12A                        │
                                     │K2                        │
                          [D-RX-AGND BAV199]                    │
                                     │COM                       │
 AGND_SENSE ────[R-RX-AGND 10k]──────┼────┬────────┬───── RX_P ─┤+IN (4)
  (J-UMB pin 2)                      │A1  │        │            │
                                    N12A  │   [C-RX-CM-AGND 33pF]         │-VS  [C-DEC-RX-N 100nF] to GND
                          [R-RX-BIAS-AGND 1M]      │            │
                                          │        │           N12A
                                         GND      GND
```

Both bleed resistors and SW-BW's common are on `RX_P`; all three differential
capacitors have one end on `RX_N`. SW-BW's frame lugs go to GND.

## Transfer

`BR_N0 = V(DAC_ZERO) − g × (V_sensor − V_agnd)`, with `g = 0.98912`
`[calc: 1 MΩ / (1 MΩ + 10 kΩ + 1 kΩ)]` — each leg is the instrument's 1 kΩ
(`interfaces/breath-sense-link`), this board's 10 kΩ, and the 1 MΩ bias
return. Simulated: 0.98912 `[sim dc]`. The 1 % bias resistors move it between
0.98901 and 0.98923 `[calc: 1/(1 + 11k/0.99M), 1/(1 + 11k/1.01M)]`, a gain
error of ±0.011 % that the GAIN knob absorbs.

BREATH is on the amplifier's **inverting** input, so the node falls as breath
rises, and the amplifier's REF pin adds `DAC_ZERO` at a gain of exactly 1
`[ds ADI-AD8226.pdf p.4, REF gain]`. With the sensor anywhere in its span
(`sensor-full-scale`) and a typical pedestal nulled:

| Sensor | BR_N0 `[sim dc]` |
|---|---|
| 0.152 V (least pedestal, DAC_ZERO set for a typical one) | +0.112 V |
| 0.265 V (typical pedestal) | 0.000 V |
| 0.378 V (greatest pedestal, same DAC_ZERO) | −0.112 V |
| 2.411 V (a hard blow) | −2.123 V |
| 4.864 V (the sensor's full scale) | −4.549 V |

The in-amp's inputs sit between 0.15 V and 4.81 V `[sim dc]`, far inside its
input range of −VS − 0.1 V to +VS − 0.8 V `[ds ADI-AD8226.pdf p.4]`, which is
−10.9 V to +10.0 V at the lowest rails; its output needs −4.55 V against a
swing of 0.2 V inside the rail. A difference of 0.3 V either way between the
instrument's analog ground and this board's GND moves `BR_N0` by 0.11 mV at
the nominal parts and by 0.21 mV at the worst corner `[sim dc-ground-offset]`.

## Zero

`DAC_ZERO` is a DAC80508 output wired straight to the in-amp's REF pin, with
C-RX-REF at the pin. The firmware sets it; there is no trimmer.

**What firmware does.** The instrument reads the sensor's resting voltage
`V_rest` on its own ADC at power-on with no breath, and sends the code for

`V(DAC_ZERO) = g × V_rest + V_margin`, `g` as above, `V_margin` = 10 mV.

`BR_N0` then rests at `+V_margin`, slightly positive, and
`module/breath-shape`'s first stage passes only what is negative: the output
is exactly its offset setting until the breath exceeds `V_margin / g` at the
sensor. That margin is deliberate. It has to cover everything that could
otherwise leave the node negative at rest — a breath output that never quite
closes:

| Contribution | At BR_N0 | Source |
|---|---|---|
| instrument ADC, one step of its 12 bits behind the ×0.6 divider | 1.34 mV | `[calc: 3.3 V / 4096 / 0.6]` |
| instrument ADC reference and divider tolerance, on a 0.378 V pedestal | 3.8 mV | `[assumption: 1 % of 0.378 V, the 3V3 rail's and the divider's tolerance together]` |
| in-amp offset at G = 1, input plus output | 0.7 mV | `[ds ADI-AD8226.pdf p.3: 100 µV + 600 µV max, A grade]` |
| DAC offset and gain error at 0.4 V | 1.9 mV | `[ds TI-DAC80508.pdf p.7: ±1.5 mV offset max; ±0.1 % gain error on 0.4 V]` |
| `g` between its tolerance ends, on 0.378 V | 0.05 mV | `[calc: 0.378 × 0.00011]` |
| sensor zero drift in a session | not known | open, below |
| **sum, worst case, without drift** | **7.8 mV** | `[calc: 1.34 + 3.8 + 0.7 + 1.9 + 0.05]` |

10 mV at `BR_N0` is 10.1 mV at the sensor, **0.22 % of its span**, 13 Pa
`[calc: 10.1 mV / breath-sensor-slope]`: the dead band at the bottom of the
breath. One DAC step is 76 µV `[calc: 5 V / 65536]`, so the residual after
zeroing is the table, not the DAC's resolution. Firmware may re-measure
`V_rest` whenever the instrument is known to be idle and track it.

The DAC reaches the whole pedestal range: `g × 0.378 V + 10 mV` = 0.384 V, and
its span is 0 to 5 V.

**Driving REF.** The REF pin is 100 kΩ `[ds ADI-AD8226.pdf p.4]`, 3.8 µA at
0.384 V, which moves the DAC's output by 0.3 µV at its load regulation of
85 µV/mA `[ds TI-DAC80508.pdf p.8]`. Anything in series with REF unbalances
the in-amp's own subtractor: the datasheet asks for under 2 Ω
`[ds ADI-AD8226.pdf p.20]`. The DAC's output impedance is 0.085 Ω
`[ds TI-DAC80508.pdf p.8]`; with 0.2 Ω in series (the DAC plus the trace) the
link's rejection at 60 Hz is 85.6 dB, with 2 Ω 83.1 dB, 10 Ω 76.5 dB and
100 Ω 59.6 dB `[sim cmrr-ref]`. So: **no series resistor, and a short, wide
trace.** C-RX-REF is 1 nF, half the DAC's 2 nF capacitive-load limit
`[ds TI-DAC80508.pdf p.8]`.

## States that are not playing

| State | BR_N0 | At the BREATH jack |
|---|---|---|
| Instrument off, module on, DAC not yet written (its outputs power up at midscale) | +2.500 V `[sim dc-instrument-off]` | offset setting only |
| Instrument off after a session (DAC holds its last code) | DAC_ZERO, 0.26 V typical | offset setting only |
| Cable unplugged | DAC_ZERO within 0.54 mV; both inputs at 5 to 27 mV, set by the in-amp's bias current in the 1 MΩ returns `[sim dc-unplugged]` | offset setting only |
| +12 V on the AGND_SENSE conductor (a wrong lead) | positive rail | offset setting only |
| +12 V on the BREATH_SENSE conductor | **negative rail** | **full output** until the lead is removed |

With the instrument off both conductors are near 0 V, so the node sits at
`DAC_ZERO`: positive, which the shaper reads as less than no breath.

**Overvoltage.** With +12 V on either conductor the input node rises to
11.87 V at the nominal rails, one diode above P12A, and 12 µA flows in the
10 kΩ; at the lowest P12A it is 11.40 V and 59 µA
`[sim dc-fault-breath, dc-fault-agnd]`. The in-amp's inputs are rated for
+VS − 40 V to −VS + 40 V `[ds ADI-AD8226.pdf p.4]`, ±28 V at these rails, so
the fault itself is inside the part's rating without the clamps. The BAV199s
are there for what a cable brings when it is plugged: they hold the node one
diode outside the rails and the 10 kΩ limits the current. Their leakage is
5 nA maximum each at 25 °C `[ds NEXPERIA-BAV199.pdf p.2]`; a 5 nA difference
between the legs is 50 µV in 10 kΩ, inside the zero table above. The fault
on the BREATH conductor drives the jack to its maximum. It damages nothing.

## Bandwidth: SW-BW

The corner is one RC: the two legs' 22 kΩ `[calc: 2 × (1 k + 10 k)]` against
the capacitance between the in-amp's inputs. C-RX-DIFF is always there; SW-BW
adds one of two more.

| SW-BW | Throw | Capacitor added | Corner, nominal | Over tolerance |
|---|---|---|---|---|
| NARROW | T1 | C-RX-BW-NARROW 15 nF | 466 Hz | 443 to 492 Hz |
| MID (centre) | T2 | C-RX-BW-MID 3.9 nF | 1.59 kHz | 1.51 to 1.68 kHz |
| WIDE | T3 | none | 10.4 kHz | 9.9 to 11.0 kHz |

`[sim bw, bw-narrow, bw-mid, bw-wide]`: every tolerance end of the 1 % and
0.1 % resistors and the 5 % capacitors. The hand value agrees: 1/(2π × 22 kΩ ×
15.9 nF) = 455 Hz for NARROW, counting 680 pF, 15 nF, the cable's 100 pF and
half the two 33 pF `[calc]`.

All three capacitors are C0G. The switch carries no direct current and
switches only a capacitor, so a tarnished contact shows as a lower corner and
nothing else: 1 kΩ of film moves NARROW from 466 to 448 Hz, 10 kΩ to 364 Hz
`[sim bw-film]`.

**The bleed resistors.** A capacitor that is switched out keeps the voltage
it had, and would put that difference on the breath output as a step when
switched back in: 2.0 V at `BR_N0` if SW-BW is moved one second after a hard
blow `[sim switch-step-nobleed]`. R-RX-BLEED-NARROW and R-RX-BLEED-MID, 10 MΩ
across each open contact, keep the idle capacitors at the signal's own
voltage, and the same move makes 2.8 mV `[sim switch-step]`. Their cost is a
shelf: above a few hertz the idle capacitors' 10 MΩ load the 22 kΩ, so the
gain for moving breath is 0.2 % (NARROW, MID) to 0.44 % (WIDE) under `g`
`[sim bw: g_pass 0.9861, 0.9869, 0.9849]`. At DC the gain is `g` in every
position.

Whether SW-BW shorts between positions is not on its sheet `[ds
SHOUHAN-SS-13D07VG4.pdf p.4: the SCHEMATIC draws the contact bar and says no
more]`. Neither case steps the output. If it makes before it breaks, two
capacitors are briefly in parallel, which lowers the corner for that instant.
If it breaks first, neither is in for that instant, which is WIDE, and the
bleed resistors hold both at the signal's voltage as they do when idle. *Open*,
below.

## Common-mode rejection

What the link must reject is the difference between the instrument's analog
ground and this board's: the carried requirement is 58.5 dB from DC to the top
of the selected band, with WIDE's band taken to 7 kHz — the requirement
`interfaces/breath-sense-link` states for the link, which this receiver
inherits (figure `breath-link-cmrr` is the achieved value).

Three things limit it, each in its own range `[sim cmrr]`:

- **DC to about 1 kHz: the two 1 MΩ bias returns.** Each leg is a divider of
  11 kΩ into 1 MΩ; a 1 % mismatch between the two is 2 % × 11k/1M = 0.022 %
  `[calc]`, 73 dB, and the 1 % series resistors at the instrument add to it.
- **Above 1 kHz: the two common-mode capacitors and the two 11 kΩ legs.**
  This is why C-RX-CM is 33 pF at 1 % and R-RX-SER is 0.1 %.
- **The in-amp itself**, 86 dB minimum to 60 Hz and 80 dB minimum at 5 kHz at
  G = 1 `[ds ADI-AD8226.pdf p.3]`. The model is held at those minimums.

Worst of 1024 corners (instrument and module series resistors, both bias
resistors, both C-RX-CM, and 1.5 pF of stray mismatch between the legs):

| SW-BW | 50/60 Hz | 2 kHz | 4 kHz | 7 kHz | 10 kHz | 330 kHz |
|---|---|---|---|---|---|---|
| NARROW | 70.2 dB | 76.6 dB | 75.9 dB | 74.5 dB | 73.0 dB | 47.5 dB |
| MID | 70.2 dB | 70.0 dB | 69.5 dB | 68.8 dB | 68.2 dB | 47.5 dB |
| WIDE | 70.2 dB | 66.5 dB | 62.6 dB | 59.2 dB | 57.3 dB | 47.2 dB |

Nominal parts: 85.6 dB at 60 Hz, 80.8 dB at 4 kHz, 74.5 dB at 10 kHz.

**Against the requirement:** NARROW and MID hold 70 dB over their whole
bands. WIDE holds 59.4 dB or better from DC to 7 kHz at every corner and
crosses 58.5 dB at 7.9 kHz at the worst one `[sim cmrr: cmrr_band, f_req]`;
at its 10 kHz corner it is **57.3 dB, 1.2 dB short**, and that is recorded,
not passed. No part is hand-matched.

At 330 kHz (a switching converter's fundamental on the cable) the rejection
is 47 dB, and by then the differential path is itself 30 dB down in WIDE and
57 dB down in NARROW `[calc: 20 log(330k/10.4k), 20 log(330k/466)]`.

Cable imbalance is separate: 6.6 pF of difference between the pair's two
conductors to their neighbours `[from memory: Cat5e pair-to-ground unbalance,
330 pF per 100 m]` leaves 82.8 dB at 60 Hz, 70.9 dB at 4 kHz and 65.1 dB at
10 kHz with every other part nominal `[sim cmrr-cable]`.

## Noise

At `BR_N0`: 145 nV/√Hz at 1 kHz, 14.5 µV rms from 10 Hz to 10 kHz, the same in
every SW-BW position `[sim noise]`. It is the in-amp's output-stage noise,
120 nV/√Hz at G = 1 `[ds ADI-AD8226.pdf p.3]`, with the DAC's 78 nV/√Hz
`[ds TI-DAC80508.pdf p.8]` on REF added in quadrature; the 22 kΩ of source
resistance contributes 19 nV/√Hz `[calc: √(4kT × 22 kΩ)]` and does not show.
What reaches the jack is on `module/breath-shape`, *Noise*.

SW-BW does not change this number because the noise is generated after the
switched capacitors. It changes how much of the *sensor's* noise arrives,
which is the instrument's figure and is not simulated here.

## Layout

- R-RX-BREATH and R-RX-AGND next to each other, the pair entering between
  them; `RX_N` and `RX_P` routed side by side and the same length from there to
  the in-amp. A picofarad of difference between the two nodes is 3 % of
  C-RX-CM; the simulation allows 1.5 pF.
- The two BAV199s, the two C-RX-CM and the two 1 MΩ placed as mirror images
  about the pair.
- SW-BW stands on the board's rear face (`config/module.yaml` `sw_bw.at`)
  and `RX_P` runs to it. Keep that run short and
  give `RX_N` a matching stub: the run is the largest stray on either node.
  C-RX-BW-MID, C-RX-BW-NARROW and the two bleed resistors sit at the switch.
- `BW_MID` and `BW_NARROW` are 10 MΩ nodes when idle: no flux residue, no
  test pads, no copper pour closer than the board's ordinary clearance.
- `DAC_ZERO`: direct from the DAC pin, short and at least 0.25 mm wide, no
  vias in series if it can be avoided, C-RX-REF at pin 6.
- RG pins 2 and 3: no copper beyond the pads.
- C-DEC-RX-P and C-DEC-RX-N at pins 8 and 5.
- SW-BW is set with the module out of the case, from behind: its knob
  stands away from the board, toward the rear, above the power board's top
  edge (`docs/decisions/0032-the-module-designed-again.md` point 12). Knob
  toward the common terminal is NARROW. It is through-hole and its pins come
  out of the front face, so it cannot stand behind a jack's or a pot's body.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `BREATH_SENSE` | in | `interfaces/breath-sense-link` | `sensor-full-scale`, `umbilical-pinmap` | the sensor buffer through 1 kΩ at the instrument; 0.15 V to 4.86 V |
| `AGND_SENSE` | in | `interfaces/breath-sense-link` | `umbilical-pinmap` | the instrument's analog ground through 1 kΩ; carries no current but the bias returns' |
| `DAC_ZERO` | in | `module/dac` | — | 0 to 5 V, 76 µV steps; loaded by 100 kΩ and 1 nF; nothing in series |
| `BR_N0` | out | `module/breath-shape` | — | `DAC_ZERO − 0.98912 × (BREATH_SENSE − AGND_SENSE)`; loaded by 11.3 kΩ |
| `P12A`, `N12A` | in | `module/cv-supply` | — | 0.35 mA quiescent `[ds ADI-AD8226.pdf p.4]` |
| `GND` | ref | `module/rail-entry` | — | |

## Open

- **The in-amp is a behavioural model.** ADI's SPICE model could not be
  fetched. The model in `sim/ad8226.lib` is held to the datasheet's table by
  `[sim inamp-model]`; the network results do not depend on its internals,
  the settling and overload recovery would. *Decided by:* banking ADI's model
  and re-running `sim/`.
- **Sensor zero drift within a session** is not in the zero table. *Decided
  by:* a logged hour of `V_rest` on the first instrument; if it exceeds 2 mV,
  firmware tracks the zero when idle, which the contract already allows.
- **WIDE at 10 kHz is 1.2 dB under the requirement at the worst corner.**
  *Decided by:* the owner, as the old design's WIDE band was (taken to 7 kHz);
  0.5 % C-RX-CM parts would close it.
- **SW-BW's terminal order** is assumed, not read: the drawing `[ds
  SHOUHAN-SS-13D07VG4.pdf p.4]` numbers no terminal and names no common. The
  sheet takes the lone terminal (pin 1) as the common and the three at 2 mm
  pitch as the throws, NARROW nearest the common; which knob position closes
  which throw is equally unverified. *Decided by:* a meter on the bought part
  before the CV board is ordered: the board is laid out to this assumed order
  (`hardware/boards/module-cv/README.md`, *Open*). A wrong guess moves which position is
  which and, if the common is not the lone terminal, needs the sheet's pin
  map changed.
- **Whether SW-BW shorts between positions** is not on its sheet either.
  *Decided by:* the same meter; nothing in the circuit depends on the answer
  (*Bandwidth*, above).
- **Stray mismatch between `RX_N` and `RX_P`** is assumed at 1.5 pF. *Decided
  by:* the routed board's extracted capacitances.
- **The cable unbalance figure** is from memory. *Decided by:* the cable's
  datasheet, or a measurement of the link's rejection at 10 kHz.
