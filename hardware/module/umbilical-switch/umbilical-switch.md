# Umbilical switch — the electronic fuse, the panel LED and the isolated return's tie

The instrument's 12 V leaves the module here. One part, `U-FUSE`, stands
between the isolated converter and the etherCON: it ramps the output up, limits
the current into any fault to less than the converter can give, and latches off
if the fault stays. The panel LED hangs on its fault flag, so the LED is lit
exactly when the fuse is delivering. This page also owns the one point where
the isolated return meets the module's ground.

**The KiCad sheet `umbilical-switch.kicad_sch` is the source** (ADR 0019), drawn in
[`umbilical-switch.sch.png`](umbilical-switch.sch.png) and placed on the module's power board
([`../../boards/module-power/README.md`](../../boards/module-power/README.md));
`netlist.yaml` is exported from it.

Provenance marks: `[ds FILE p.N]` is a datasheet page (banked under `datasheets/`), `[calc]`
shows its arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`.

```
                          [U-FUSE TPS26600PWPR]
 ISO_12V ──┬──────┬────── 1,2 IN          OUT 15,16 ──┬────────┬────────┬────────┬── UMBILICAL_POS12
           │      │                                   │        │        │        │    etherCON contact 6
  [C-FUSE-IN 1uF] │                          [C-FUSE-OUT 100nF]│        │  [R-LED-PANEL 2k2]
           │  [R-UV-HI 154k]                          │  cathode up   cathode up │
           │      │                                   │ [D-UMB-CLAMP SS14]  [D-TVS-UMB SMAJ15A]
           │      ├────── 3 UVLO          FLT 14 ─────│────────│────────│────────┼── LED_A
           │  [R-UV-LO 20k]                           │        │        │        │
           │      │       5 OVP ── ISO_RTN            │        │        │  1 [J-LED-PANEL JST B2B-XH-A] 2
           │      │       6 MODE ── [R-MODE 402k] ── ISO_RTN   │        │        │                      │
           │      │       7 SHDN    open: a test pad  │        │        │   anode [LED-PANEL 605-2211-110F] cathode
           │      │      11 ILIM ── [R-ILIM 13k3] ── ISO_RTN   │        │                               │
           │      │      12 dVdT ── [C-DVDT 560nF] ── ISO_RTN  │        │                               │
           │      │      10 IMON ── [R-IMON 10k] ── ISO_RTN    │        │                               │
           │      │       8 RTN, 9 GND, pad                    │        │                               │
 ISO_RTN ──┴──────┴───────┴───────────────────────────┴────────┴────────┴───────────────────────────────┴── PWR_GND
                                                                                         etherCON contact 3
                                              ISO_RTN ── [NT-ISO net tie] ── GND, DIG_GND
                                                                             etherCON contact 1
```

## The fuse

`U-FUSE` is a TPS26600: a 60 V, 2 A electronic fuse with back-to-back FETs,
150 mΩ typical and 250 mΩ maximum from IN to OUT
`[ds TI-TPS2660.pdf p.1, p.8]`. It is used at a fifth of its voltage
and under half its current. What each pin does here:

| Pin | Name | Net | What it sets |
|---|---|---|---|
| 1, 2 | IN | `ISO_12V` | |
| 3 | UVLO | `UVLO` | turn-on and turn-off voltage, `R-UV-HI` / `R-UV-LO` |
| 4, 13 | N.C. | — | no copper |
| 5 | OVP | `ISO_RTN` | tied to RTN: the internal 33 V cut-off, never reached |
| 6 | MODE | `MODE` | `R-MODE` to RTN: limit, then latch off |
| 7 | SHDN | — | open (internal pull-up: enabled). A test pad |
| 8, 9, pad | RTN, GND | `ISO_RTN` | |
| 10 | IMON | `IMON` | current monitor, `R-IMON` |
| 11 | ILIM | `ILIM` | current limit, `R-ILIM` |
| 12 | dVdT | `DVDT` | output ramp, `C-DVDT` |
| 14 | FLT | `LED_A` | open drain, low when not delivering |
| 15, 16 | OUT | `UMBILICAL_POS12` | |

Pin numbers are the HTSSOP-16's `[ds same p.4–5]`.

### Current limit: `R-ILIM`

The limit is `12 / R(kΩ)` amperes `[ds same p.22]`.

- `R-ILIM` 13.3 kΩ gives **0.902 A** `[calc: 12 / 13.3]`.
- The datasheet's accuracy is ±5 % at its 1.5 A row and ±20 % at its 0.1 A row
  `[ds same p.7]`; 0.9 A sits beside the first. With ±5 % and the resistor's
  1 %: **0.848 to 0.957 A** `[calc: 0.902 × 0.95 × 0.99; × 1.05 × 1.01]`. If
  the part were as loose as ±8 % here it would be 0.82 to 0.98 A, and both
  conclusions below still hold.
- **Above the instrument.** Its largest legal draw is 0.58 A
  (`module/rail-entry`, Rack budget, the clamp-legal row less this board's
  15 mA). The lowest limit is 1.46 times that `[calc: 0.848 / 0.58]`.
- **Below the converter.** `U-ISO` is rated 1.25 A and its over-current point
  is 1.63 A at least (`module/instrument-supply`). The highest limit is
  0.957 A. The converter never reaches its own protection, so `ISO_12V` does
  not sag when the cable is shorted: 11.98 V through a dead short
  `[sim far-end-short]`.
- Do not fit less than 12 kΩ.

The fast-trip comparator, which opens the FET in 250 ns on a hard short, sits
at 1.70 A `[calc: 1.87 × 0.902 + 0.015; ds same p.8–9]`. The charge for that
instant comes from `C-ISO-OUT`, not through the converter.

### Fault response: `R-MODE`

`R-MODE` 402 kΩ to RTN selects **current limiting with latch-off**
`[ds same p.8, p.22]`. In an overload the fuse holds the limit; the FET heats; at
157 °C it turns off and stays off. It is reset by taking `ISO_12V` below the
power-on-reset threshold, 3.6 to 3.85 V `[ds same p.7: 3.9–4.1 V rising less
275 mV]` — the panel toggle does that through `R-ISO-BLEED`
(`module/instrument-supply`) — or by pulling SHDN low.

The other two settings are not wanted. MODE open makes this part number a
circuit breaker that opens after 4 ms and retries every 540 ms for ever; MODE
shorted retries after each thermal shutdown `[ds same p.4, p.9]`. A cable
fault should stop the supply until someone acts.

### Turn-on and turn-off voltage: `R-UV-HI`, `R-UV-LO`

The UVLO pin's thresholds are 1.19 V rising (1.175–1.225) and 1.10 V falling
(1.08–1.125) `[ds same p.7]`. The divider's ratio is 8.7
`[calc: 1 + 154 / 20]`, 8.55 to 8.85 with both resistors at 1 %.

| | Nominal | Range |
|---|---|---|
| Fuse turns on, `ISO_12V` rising | 10.35 V | 10.04 to 10.85 V |
| Fuse turns off, `ISO_12V` falling | 9.57 V | 9.23 to 9.96 V |

`[calc: 1.19 × 8.7; 1.175 × 8.55; 1.225 × 8.85; 1.10 × 8.7; 1.08 × 8.55;
1.125 × 8.85]`

- The converter's lowest output, 11.73 V, is 0.88 V above the highest turn-on
  voltage: the fuse always starts.
- Through every start, plug and replug `ISO_12V` stays at 11.71 V or more
  `[sim cold-start, hot-plug, quick-replug]`, 1.75 V above the highest
  turn-off voltage: the fuse does not chatter.
- The fuse starts its ramp only when the converter is already in regulation.
- The divider draws 69 µA `[calc: 12 / 174 kΩ]`.

### Output ramp: `C-DVDT`

The dVdT pin sources 4.7 µA (4 to 5.5) into `C-DVDT` and the output follows at
24.6 times that voltage `[ds same p.7, p.21]`.

- Slope: 206 V/s, so 0 to 12 V in **58 ms** `[calc: 24.6 × 4.7 µA / 560 nF;
  12 / 206]`. Over the current's spread and ±10 % on the capacitor it is 43 to
  79 ms.
- At that slope the instrument's 541 µF takes 0.11 A `[calc: 541 µF × 206]`,
  and its buck converter starts on top of it. The peak through the fuse on a
  cold start is **0.51 A** (0.50 to 0.52), under the lowest limit
  `[sim cold-start]`.
- The fault flag releases 12 ms after the ramp ends `[calc: 875 µs + 20 µs ×
  560; ds same p.9]`. The LED lights 68 to 102 ms after `ISO_12V` appears and
  the instrument's buck has its input 165 to 189 ms after `[sim cold-start]`.
- Any 470 to 680 nF X7R does.

### Overvoltage pin

OVP is tied to RTN, which selects the part's fixed 33 V cut-off
`[ds same p.19]`. On a 12 V rail that never acts. *Open* costs an external
divider.

### Current monitor: `R-IMON`

IMON sources 78.28 µA per ampere (72 to 85) `[ds same p.8]` into `R-IMON`:
**0.78 V per ampere** `[calc: 78.28 µA × 10 kΩ]`. It reads 0.28 V in typical
play `[sim cold-start]`. It is the bench's test point for `umbilical-current`.
Nothing else reads it. No capacitor goes across it.

### Output capacitor: `C-FUSE-OUT` is 100 nF and no more

The fuse blocks reverse current: when OUT rises 10 mV (5 to 15) above IN it
opens the FET and pulls FLT low, and it closes again only when IN is 96 mV
above OUT `[ds same p.8]`.

With nothing plugged in, the only load on OUT is the LED's 4.5 mA. The
converter's switching ripple on IN is then passed to whatever capacitor sits
on OUT, and the capacitor's charging current flows backwards through the FET
on each falling half-cycle. With 1 µF there — the datasheet's typical value —
100 mV p-p of ripple drives IN 81 mV below OUT: the comparator trips, the
LED goes dark and the output hunts `[sim unplugged-ripple-with-1uF]`.

With 100 nF the same ripple leaves IN no more than 1.5 mV below OUT, against a
threshold of 5 mV at its closest `[sim unplugged-ripple]`. And 100 mV is the
converter's ripple with no capacitor on it at all; behind `C-ISO-OUT` and
`C-ISO-OUTC` it is a few millivolts `[calc: 50 mA of ripple current into
10 µF at 330 kHz is 2.4 mV]`.

A small capacitor is also right for the plug: what discharges into the
contacts at the moment of a hot-plug is 7 µJ `[calc: ½ × 100 nF × 12²]`.

**Do not add capacitance on `UMBILICAL_POS12`.** `D-TVS-UMB` adds about 1 nF.

### Clamps: `D-UMB-CLAMP`, `D-TVS-UMB`

- **`D-UMB-CLAMP`** (SS14, cathode on the output). When the fuse opens with
  current flowing in two metres of cable, the cable's inductance pulls the
  output below `ISO_RTN`. The diode holds it at −0.42 V at worst
  `[sim far-end-short]`. On a rollover lead it carries the limited current
  until the fuse latches, under half a second, inside its 1 A rating.
- **`D-TVS-UMB`** (SMAJ15A, unidirectional, cathode on the output) is for
  static discharge and cable-borne surges at the connector. Its 15 V standoff
  clears the converter's highest output, 12.27 V; its breakdown is 16.7 V
  minimum and it clamps at 24.4 V, inside the fuse's 60 V
  `[ds datasheets/discrete-and-power/LITTELFUSE-SMAJ-SERIES-SMAJ15A.pdf]`.
  It does not protect the instrument's LED row, whose limit is lower
  (see *Open*).

## The panel LED

`R-LED-PANEL` runs from the fuse's **output** to the LED's anode, and the
fuse's open-drain FLT pin lands on the same node.

- FLT open (the fuse delivering): the LED runs from the output through 2.2 kΩ.
- FLT low: the pin shunts the node to `ISO_RTN` through 85 Ω (40 to 160)
  `[ds TI-TPS2660.pdf p.8]`. The anode sits at 0.81 V at most `[calc: 12.27 × 160
  / 2360]`, under any green LED's forward voltage. The LED is dark and the pin
  sinks 5.5 mA `[calc: 12 / 2.2 kΩ]`.

| State | FLT | LED |
|---|---|---|
| Toggle off, or rack off | — (no supply) | dark |
| Ramping, and 12 ms after | low | dark |
| Delivering, plugged or not | open | **lit** |
| Limiting an overload | low | dark |
| Latched off | low, and the output is at 0 V | dark |

**Lit means the fuse is delivering 12 V to the connector.** It does not mean
an instrument is plugged in, and it does not mean the rack is on with the
toggle off.

The LED's current depends on which lot is fitted. The two catalogue
generations of 605-2211-110F differ: about 2 V forward (the older, GaP) or
about 3 V (the newer, InGaN, much brighter per milliampere).

| Forward voltage | Current |
|---|---|
| 2.0 V | 4.5 mA (4.4 to 4.6) |
| 3.0 V | 4.1 mA (3.9 to 4.2) |

`[sim cold-start]`. If the bright lot is too bright behind the panel, fit
10 kΩ for about 0.9 mA `[calc: (12 − 3) / 10 kΩ]`. `R-LED-PANEL` dissipates
65 mW at most `[calc: 12² / 2.2 kΩ]`, hence the 0805.

`J-LED-PANEL` pin 1 is the anode (`LED_A`, the red wire), pin 2 the cathode
(`ISO_RTN`). The LED is on the isolated side. Its metal housing is in the
panel, which is rack ground; the LED's leads are insulated from the housing by
the part's own moulding.

## The isolated return's tie: `NT-ISO`

`ISO_RTN` is the converter's output return and the umbilical's `PWR_GND`
(conductor 6). `GND` is the module's ground and the umbilical's `DIG_GND`
(conductor 8). They meet at **one place**: `NT-ISO`, a copper tie between
etherCON contact 3 and contact 1, at the connector's pins.

- The instrument ties the same two conductors together at its end
  (`carrier/carrier`), so the supply's return current shares
  conductors 6 and 8.
- Both conductors start at the tie and end at the instrument. No part of the
  module's ground plane lies between them, so **none of the instrument's
  current flows in the module's ground**: that is what the converter is for.
- The tie fixes the isolated side's potential, so the converter's output does
  not float on its barrier capacitance.
- The converter's common-mode current crosses this tie into `GND`; how much is
  proved in `module/instrument-supply` `[sim common-mode]`.
- `SCLK`, `MOSI` and `CS_MOD` are referred to `GND` at the module and to the
  instrument's ground at the other end. The return current's drop along
  conductors 6 and 8 appears between those two grounds; `module/spi-receive`
  proves the link with it.

## What happens when

Every row is `[sim …]` of that name, across the corners listed in
`sim/sims.yaml`. Junction temperatures and latch times rest on an **assumed
thermal model** (see *Open*).

| Event | What the fuse does | Result |
|---|---|---|
| Toggle on, instrument plugged in (`cold-start`) | ramps over 58 ms; peak 0.51 A; never limits | instrument at 11.4 to 12.1 V; LED lit after 68–102 ms |
| Plug in with the output live (`hot-plug`) | nothing: the instrument's own limiter charges its capacitors at 0.53 A peak or less | connector peaks at 12.4 V; no latch |
| Pull and replug within 2 or 20 ms (`quick-replug`) | the instrument's limiter has not reset, so the fuse limits at 0.90 A for a few milliseconds | junction 33 °C at most; no latch; instrument back at 12 V |
| Pull and replug after 100 ms (`quick-replug`) | as a hot-plug | 0.53 A peak |
| Dead short at the far end (`far-end-short`) | limits at 0.86–0.95 A; `ISO_12V` holds 11.98 V; latches off after 0.08–0.30 s at 25 °C, 0.03–0.04 s at 60 °C | LED dark; 0.37 mA flows; toggle off and on to reset |
| Rollover lead, conductors n to 9 − n (`rollover-lead`) | the supply lands backwards on the instrument's `D-REVSHUNT`; limits, latches after 0.12–0.42 s | LED never lights; nothing is damaged |
| Overload to 0.84 A, a 24 Ω extra load (`overload-resistive`) | under the limit: delivers | instrument at 11.6 V; LED lit |
| Overload past the limit, 16 Ω extra (`overload-resistive`) | limits; the output sags to 9.0–10.2 V; junction 69–91 °C; **does not latch** | LED dark; the instrument runs low until the load goes |
| Heavy overload, 8 Ω extra (`overload-resistive`) | limits; output 6.2–6.9 V; junction 140 °C after 2.7 s and rising | LED dark; latches later |
| Nothing plugged in (`unplugged-ripple`) | stays on | LED lit |

**The fuse latches on heat, not on current.** A dead short puts 11 W in the
FET and latches in a fraction of a second. An overload a little past the
limit puts 2 W in it and may never latch: the fuse then holds the current at
the limit for as long as the overload lasts, the instrument's supply sags and
the LED goes dark. Nothing is damaged in that state — the FET is inside its
ratings and the converter is under its own — and the dark LED is the
indication.

### Wrong cables

The etherCON takes any RJ45 lead. Conductor numbers below are the umbilical's
(`umbilical-pinmap`).

| Lead | What it does | Outcome |
|---|---|---|
| Straight Cat5e/Cat6 patch | — | correct |
| Rollover (console) lead | swaps +12 V with `PWR_GND` | fuse latches (`rollover-lead`) |
| 10/100 crossover lead | swaps RJ45 pins 1↔3 and 2↔6 | **see below** |
| A live Ethernet port | data pairs through transformers | no DC path; `D-TVS-UMB` and `U-ESD-SPI` take the discharge. Power-over-Ethernet equipment does not apply power without a signature resistor, which this port does not present |

**The crossover lead needs a decision that is not this page's.** Each etherCON
carries conductor N on its contact 9 − N (`umbilical-pinmap`). If the
connector's contact numbers are the RJ45 plug's pin numbers, a crossover lead
exchanges contacts 1↔3 and 2↔6, which are conductors 8↔6 and 7↔3. Conductor 3
is +12 V and conductor 7 is `CS_MOD`: **the module's 12 V arrives on the
instrument's `CS_MOD` pin** through its 82 Ω series resistor and into its
clamp, about 55 mA `[calc: (12 − 7.5 V clamp) / 82 Ω]`. The fuse does not see
a fault: 55 mA is far under its limit. Nothing on this board can tell that
lead from a correct one. It is open on `interfaces/spi-link`, *The wrong
lead*, which names what decides it.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `ISO_12V` | in | `module/instrument-supply` | — | 11.73 to 12.27 V, floating |
| `ISO_RTN` | ref | `module/instrument-supply` | — | the converter's output return |
| `GND` | ref | `module/rail-entry` | — | meets `ISO_RTN` at `NT-ISO` only |
| `UMBILICAL_POS12` | out | `interfaces/spi-link` | `umbilical-current` | etherCON contact 6, conductor 3; limited to 0.96 A |
| `PWR_GND` | ref | `interfaces/spi-link` | `umbilical-pinmap` | etherCON contact 3, conductor 6; it is `ISO_RTN` |
| `DIG_GND` | ref | `interfaces/spi-link` | `umbilical-pinmap` | etherCON contact 1, conductor 8; it is `GND` |
| `LED_A`, `ISO_RTN` | — | LED-PANEL (panel), on `J-LED-PANEL` | — | pin 1 anode, pin 2 cathode |

The etherCON itself is bought on this circuit's `J-UMBILICAL` row and placed,
with its pin map, by `interfaces/spi-link` as `J-UMB-MOD`.

## Layout

- `U-FUSE` between `U-ISO`'s output pins and the etherCON, on the same face as
  the rest of the surface-mount parts. Its pad soldered to an `ISO_RTN` copper
  area of at least 15 × 15 mm on both outer layers, joined by nine or more
  vias in the pad. The datasheet's 38.6 K/W assumes that copper.
- `R-ILIM`, `C-DVDT`, `R-MODE` and `R-IMON` each within 3 mm of their pin,
  their far ends to pin 8's copper. No other trace on the `ILIM` node and
  nothing switching beside it.
- `C-FUSE-IN` across pins 1–2 and pin 8. `C-FUSE-OUT` and `D-UMB-CLAMP` across
  pins 15–16 and pin 8.
- `D-TVS-UMB` at the etherCON, between its contact 6 and contact 3, before
  the trace reaches anything else.
- `NT-ISO` at the etherCON, between contact 3 and contact 1. **`ISO_RTN`
  copper and `GND` copper touch nowhere else on the board.** Keep 0.5 mm or
  more between them everywhere; the converter's barrier is functional
  isolation, not a safety barrier.
- `UMBILICAL_POS12` and `ISO_RTN` to the etherCON: 0.6 mm or wider, side by
  side.
- `ISO_RTN` copper does not run under `SCLK`, `MOSI` or `CS_MOD`; those run
  over `GND`.
- `J-LED-PANEL` where `CBL-LED-PANEL` reaches the LED without crossing the
  converter; a test pad on `IMON`, `SHDN` and `ISO_RTN`, named on the silk.

## Open

- **Latch times and junction temperatures are from an assumed thermal model.**
  The datasheet gives 38.6 K/W junction to ambient and a thermal-shutdown plot;
  the model's two time constants are fitted to that plot. Decided by the first
  board: short the far end of a 2 m cable and time the LED going dark; hold a
  16 Ω overload and measure the case temperature.
- **`umbilical-current` is blocked on a bench measurement.** The limit has
  46 % of room over the largest legal draw as budgeted. Decided by reading
  `IMON` with a real instrument at full lights; `R-ILIM` moves if the margin
  is not there, down to 12 kΩ (1.0 A) and no further.
- **A converter that fails regulating high is not caught.** The instrument's
  LED row is limited to 13.5 V (`carrier/power-entry-instrument`). A divider
  on OVP could cut the fuse off between 12.62 and 13.26 V `[calc: 100 kΩ over
  10.2 kΩ, both 0.1 %: 1.17 × (1 + 9.804 × 0.998); 1.225 × (1 + 9.804 ×
  1.002); ds TI-TPS2660.pdf p.7]`. It is not fitted: its lowest trip point is
  2.8 % above the converter's highest steady output and the converter's
  step response is 3 % typical `[ds TRACO-THL-15WI.pdf p.2]`, so
  a load step could trip it, and a trip restarts the ramp with the instrument
  running. Decided by the owner (the failure was accepted as out of scope for
  the instrument) and, if wanted, by measuring `ISO_12V` on a scope during
  the instrument's largest load step.
- **Which LED lot arrives** decides whether `R-LED-PANEL` stays 2.2 kΩ.
  Decided by looking at it behind the panel.
- **The crossover lead** (above). Decided by `interfaces/spi-link` confirming
  the connector's contact numbering against the RJ45's, then by the
  instrument's owner page.
- **The fuse's own model.** `U-FUSE` is simulated from its datasheet's numbers,
  not from TI's model, and the fast-trip path is not simulated. Decided on
  the first board by the short-circuit test above, with a current probe.
