# Mod outputs — four bipolar CV amplifiers

Four identical inverting stages on one quad op-amp turn four 0–5 V DAC outputs
into four ±10 V control voltages at the MOD 1–4 jacks. A fifth DAC output,
divided once, is the offset all four subtract from.

Provenance marks: `[ds FILE p.N]` is a banked datasheet page, `[calc]` shows its
arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`.

One channel and the shared tap (channels 2–4 are the same, on sections B, C, D):

```
                              ┌──[C-FB-MOD1 680pF]──┐
                              ├──[R-FB-MOD1 120k]───┤
                              │                     │
 DAC_MOD1 ──[R-IN-MOD1 30k]───┴──(−)                │
                                  [U-QB OPA4197IDR] ├──[R-OUT-MOD1 1k]──┬──────────┬──── J-MOD1 tip
 MOD_TAP ────────────────────────(+)  section A ────┘                   │          │
                                                              [C-JACK-MOD1 1nF] [D-ESD-MOD1 PESD15VL1BA]
                                                                        │          │
                                                                       GND        GND (sleeve)

 DAC_MODREF ──[R-TAP-TOP 30k]──┬──────────┬── MOD_TAP ──► the (+) input of all four sections
                        [R-TAP-BOT 120k] [C-TAP 680pF]
                               │          │
                              GND        GND
```

U-QB pins: section A 1/2/3 (out, −, +), B 7/6/5, C 8/9/10, D 14/13/12, V+ 4,
V− 11 `[ds OPA2197.pdf p.4]`, each supply pin with its own
[C-DEC-QB-P 100nF] / [C-DEC-QB-N 100nF].

## Transfer

The tap is `0.8 × V(DAC_MODREF)`. Each stage has a signal gain of −4 and a
noise gain of 5 `[calc: 120k/30k; 1 + 120k/30k]`:

`MODn_AMP = 5 × 0.8 × V(DAC_MODREF) − 4 × V(DAC_MODn) = 4 × (V(DAC_MODREF) − V(DAC_MODn))`

With DAC_MODREF at midscale, 2.5 V: +10 V at code 0, 0 V at midscale, −10 V at
full scale. In codes the law and its sign are on `module/dac`, *Code to
voltage*. Simulated at the amplifier's output with nominal parts: +9.9995 V and
−10.000 V `[sim range]`.

30 kΩ and 120 kΩ are both E24 values and an exact 1:4, so the gain needs no
trim and both resistors come from two reels of one series. 10 kΩ would need
40 kΩ, which is not a value; 10 kΩ with 40.2 kΩ is a built-in 0.5 % error, and
loads each DAC pin three times as hard.

## The tap

The offset comes from a DAC channel, not from the buffered reference, for what
happens when the DAC is not running normally. In its reference-alarm state the
DAC holds every output at 0 V **while its reference stays up**
(`module/dac`, *Power-on*). An offset taken from the reference would then put
+10 V on all four mod jacks for the length of every power-on and of every
supply dip. Taken from a DAC output, the offset falls with the channels and the
jacks stay at 0 V `[sim power-on]` in `module/dac`.

For that to hold during the step and not only after it, the tap must move
exactly as slowly as the channel it offsets. A step `V` common to all DAC
outputs gives

`MODn_AMP = V × [ 0.8 × (5 + s·τf) / ((1 + s·τt)(1 + s·τf)) − 4 / (1 + s·τf) ]`

with `τf = R-FB × C-FB` and `τt = (R-TAP-TOP ∥ R-TAP-BOT) × C-TAP`. The bracket
is zero at every frequency when `τt = τf/5`: `120 kΩ × 680 pF / 5 = 16.3 µs`
and `24 kΩ × 680 pF = 16.3 µs` `[calc]`. **So C-TAP is the same value as the
feedback capacitors**, and a larger "quieter" capacitor there is a defect: at
100 nF the mods swing by volts for milliseconds at every power-on. With matched
values the step leaves 0.2 mV at the nominal and 0.14 V for under a millisecond
at the worst 5 % capacitor corner `[sim power-on]` in `module/dac`.

The tap divider is the only load on DAC_MODREF: 16.7 µA `[sim range]`. The four
(+) inputs take picoamps, so one tap serves all four with no buffer.

## Tolerance

Nothing here is trimmed; four 0.1 % resistors set each channel.

- Zero. With every DAC output at midscale a jack is at −0.4 mV nominal and
  within ±8.4 mV at every resistor corner `[sim zero]`. The op-amp's offset,
  ±100 µV max `[ds OPA2197.pdf p.7]` times the noise gain of 5, is inside that.
- Span at the amplifier: 20.00 V, 19.96 V to 20.04 V at the corners
  `[sim range]`.
- Both are static and the same at every power-on. Firmware that wants the mods
  exact stores a zero and a span per channel.
- Drift is the resistors' 25 ppm/°C in ratio at worst: 0.5 mV/°C at full scale
  `[calc: 2 × 25 ppm × 10 V]`.

## At the jack

R-OUT-MODn is outside the loop. It makes the stage indifferent to whatever
capacitance a cable adds, at the price of a divider against the load: into
100 kΩ the jack reads 1 % low, ±9.90 V `[sim range]`, span 19.80 V. Into
anything above 1 MΩ it is the amplifier's voltage.

- Range. ±10 V is reached with P12/N12 anywhere from 10.6 V to 12.5 V at
  J-LINK `[sim range-supply]`.
- Clipping. Asked for more than the rail, the output stops 23 mV inside it
  (11.44 V on an 11.47 V rail), does not reverse, and is back within 1 mV of
  where it is going 0.45 ms after the overdrive ends `[sim clip]`.
- Steps. No overshoot into 0 to 100 nF; within 1 % in 0.38 ms unloaded and
  0.61 ms into 100 nF `[sim step]`.
- Loop. Phase margin 67° at every load `[sim loop]` — the load is not in the
  loop.

## The corner

`1/(2π × 120 kΩ × 680 pF) = 1.95 kHz` `[calc]`; 1.85 to 2.05 kHz over the
capacitor's 5 % and the resistor's 0.1 % `[sim corner]`. It smooths the DAC's
steps at the link's update rate into slopes and takes the DAC's wideband noise
off the jack. Resistor noise at the amplifier is about 140 nV/√Hz, 8 µV RMS in
the corner's bandwidth `[calc: 44.5 nV (120k) ⊕ 4 × 22.3 nV (30k) ⊕ 5 × 19.9 nV
(24k tap); × √(1.57 × 1950 Hz)]` — a fortieth of one DAC code.

## Abuse and protection

| Event | Result | Source |
|---|---|---|
| Jack shorted to ground at ±10 V | 10 mA, 0.10 W in R-OUT-MODn, indefinitely; the amplifier still holds its 10 V | `[sim short]` |
| Patched to a stiff output at the opposite rail | 22.6 mA, 0.51 W in R-OUT-MODn against its 0.66 W rating `[ds PANASONIC-ERJ-P08-ANTI-SURGE-THICK-FILM.pdf p.1]`; the amplifier carries a third of its ±65 mA limit `[ds OPA2197.pdf p.8]` | `[sim patch]` |
| ESD at the tip | D-ESD-MODn clamps at the jack, 44 V at 5 A `[ds NEXPERIA-PESD15VL1BA.pdf p.4]`; R-OUT-MODn stands between that and the amplifier's output, whose own protection is ±4 kV HBM `[ds OPA2197.pdf p.5]` | — |

**No diode clamps to the rails.** A pair of rail diodes at the jack would steer
a neighbour's +12 V into P12A through a few ohms; here the worst a patch cord
can present is another module's rail, which is inside the 15 V standoff of the
TVS, and R-OUT-MODn limits what it drives into the amplifier to the patch row
above. The TVS conducts only for ESD:
50 nA at most at 15 V `[ds NEXPERIA-PESD15VL1BA.pdf p.4]`, and its 16 pF with
C-JACK-MODn's 1 nF is outside the loop.

**The switch contact of each jack is left open.** The Thonkiconn's third pin
touches the tip when nothing is plugged in. Tying it to ground would short the
output through R-OUT-MODn whenever the jack is empty — 10 mA per jack for
nothing. Nothing reads plug presence.

## Crosstalk into pitch

The mods share rails and ground with the pitch amplifier and nothing else. All
four stepping full scale together, with the rails behind their filter resistors
as built:

- jacks into 100 kΩ: the pitch jack moves 0.33 µV `[sim crosstalk]`;
- all four jacks shorted, so each step swings 40 mA through R-FILT and the rail
  moves 0.19 V: 24 µV peak at the pitch jack, 0.03 cent, for the length of the
  rail's settling `[sim crosstalk-shorted]`.

A tenth of a cent is 83 µV. The DAC's own channel-to-channel figure is on
`module/pitch-out`, *Static errors*. The mods put no load on the buffered
reference at all, so there is no path through it.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `DAC_MOD1`…`DAC_MOD4` | in | `module/dac` | `mod-transfer` | 0–5 V; each loaded by 30 kΩ to a 2 V virtual ground, ≤ 0.1 mA either way |
| `DAC_MODREF` | in | `module/dac` | `mod-transfer` | held at midscale; loaded by 150 kΩ |
| `P12A`, `N12A` | in | `module/cv-supply` | — | U-QB's rails |
| `GND` | ref | `module/cv-supply` | — | |
| `MOD1_OUT`…`MOD4_OUT` | out | jack tips, off-board | `mod-jack-range` | ±10 V behind 1 kΩ |

## Layout

- R-IN-MODn, R-FB-MODn and C-FB-MODn against their (−) pin (2, 6, 9, 13). The
  (−) node is a 30 kΩ-impedance node: keep it a few millimetres long and away
  from SCLK_B.
- R-TAP-TOP, R-TAP-BOT and C-TAP at U-QB, not at the DAC; MOD_TAP runs to pins
  3, 5, 10 and 12 and nowhere else.
- C-DEC-QB-P at pin 4, C-DEC-QB-N at pin 11.
- D-ESD-MODn and C-JACK-MODn at the jack's pins, tip to sleeve, then R-OUT-MODn,
  then the trace to the amplifier. An ESD strike must meet the TVS before it
  meets anything else.
- R-OUT-MODn can run at 0.5 W for as long as a wrong patch lasts: give its pads
  copper and keep it off the precision resistors of `module/pitch-out`.

## Open

- **Whether the mods get a stored zero and span.** ±8.4 mV and ±0.2 % uncorrected
  is the hardware. The firmware's calibration scope decides whether to store
  two numbers per channel.
- **The rails under load.** Headroom at ±10 V rests on P12 and N12 being at
  least 10.6 V at J-LINK; `module/rail-entry` decides that figure.
- **Crosstalk through copper.** The simulation has the shared rails and the
  filter, not the board: ground return paths and trace coupling are a layout
  property. The first board decides it — all four mods stepping full scale into
  shorted jacks with the pitch jack on a 6½-digit meter.
- **The TVS is modelled as its capacitance and leakage**, not as a clamp; the
  ESD row above is the datasheets' figures, not a simulation.
