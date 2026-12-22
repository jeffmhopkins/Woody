# Instrument supply — the isolated 12 V, its input filter and the power toggle

The instrument's whole supply is made here: a 15 W isolated converter takes the
rack's +12 V and −12 V as one 24 V input and makes a floating 12 V. Because the
converter draws rail to rail and returns nothing in ground, the instrument's
current — which swings with breath and with its lights — cannot move the
module's ground against the rack's, and so cannot move pitch (ADR 0027). This
page owns the converter, the filter in front of it, the panel toggle that
starts and stops it, and the bleed that lets the toggle reset the fuse.

**The KiCad sheet `instrument-supply.kicad_sch` is the source** (ADR 0019), drawn in
[`instrument-supply.sch.png`](instrument-supply.sch.png) and placed on the module's power board
([`../../boards/module-power/README.md`](../../boards/module-power/README.md));
`netlist.yaml` is exported from it.

Provenance marks: `[ds FILE p.N]` is a datasheet page (banked under `datasheets/`), `[calc]`
shows its arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`.

```
 ISO_FEED ──┬── 1 [L-CM-ISO SRF0905-102Y] 4 ── [L-ISO-DM 22uH] ──┬────────┬──────────┬── ISO_INP
            │   .                                                │        │          │
   [C-ISO-PRE 4.7uF]                                   [C-ISO-BULK 100uF] │   [R-REM-PU 100k]
            │   .                                         + up   │ [C-ISO-IN 4.7uF]  │
 N12_BUS ───┴── 2 (same part, second winding) 3 ────────────────┴────────┴───┬──────│── ISO_INN
                                                                             │      │
                dots at pins 1 and 2                                         │    REM_G ──┬──────────┬── pad W-SW-A
                                                                             │      │     │          │
                                                                     [R-REM-PD 100k]  [C-REM 1nF]  [SW-POWER NKK M2011SD4G01]
                                                                             │      │     │        lever RIGHT closes 2-3
                                                                          ISO_INN ──┴─────┘          │
                                                                                               pad W-SW-B, SW_RTN
                                                                                                     │
                                                                                          [R-REM-SER 1k]
                                                                                                     │
                                                                                                  ISO_INN

                       [U-ISO THL 15-2412WI]
 ISO_INP ──── 1 +Vin             +Vout 3 ──┬───────────────┬────────────────┬── ISO_12V
 ISO_INN ──── 2 -Vin              Trim 4   │ (pad, no net) │                │
 REMOTE ───── 6 Remote           -Vout 5 ──│──┬────────────│──┬─────────────│──┬── ISO_RTN
    │                                      │  │            │  │             │  │
  drain                           [C-ISO-OUTC 10uF] [C-ISO-OUT 100uF] [R-ISO-BLEED 1k2]
 [Q-REMOTE 2N7002K]  gate: REM_G
  source
    │
 ISO_INN                 ISO_RTN ── [C-ISO-Y 100nF] ── ISO_INP   (beside U-ISO)
```

## The converter

`U-ISO` is a Traco THL 15-2412WI: 9–36 V in, 12 V at 1.25 A out, in a
25.4 × 25.4 × 10.2 mm shielded metal case
`[ds TRACO-THL-15WI.pdf p.1, p.4]`.

| Pin | Function | Net | Note |
|---|---|---|---|
| 1 | +Vin | `ISO_INP` | the rack's +12 V, filtered |
| 2 | −Vin | `ISO_INN` | the rack's **−12 V**, filtered — not ground |
| 3 | +Vout | `ISO_12V` | |
| 4 | Trim | — | left open: 12 V nominal. A pad and no copper |
| 5 | −Vout | `ISO_RTN` | the umbilical's return |
| 6 | Remote On/Off | `REMOTE` | referenced to pin 2 |

What the design uses from the datasheet `[ds same p.1–2]`:

| Quantity | THL 15-2412WI | THN 15-2412WI (second source) |
|---|---|---|
| Output | 12 V ±1 % set, 0.2 % line, 0.2 % load, 0.02 %/K | same class |
| Output at the top of all four | 12.27 V `[calc: 12 × (1 + 0.01 + 0.002 + 0.002 + 0.0002 × 40)]` | — |
| No-load input current, 24 V | 12 mA | 45 mA |
| Standby current, Remote off | 3 mA | 2.5 mA |
| Switching frequency | 330 kHz typ (310–385) | 400 kHz |
| Reflected input ripple current | 50 mA p-p typ | 30 mA p-p |
| Over-current point | 130–180 % of 1.25 A: 1.63 A at least | 135–204 % |
| Start-up time | 30 ms max | — |
| Maximum capacitive load | 870 µF | 1000 µF |
| Barrier capacitance | 1500 pF max | 1000 pF max |
| Remote: on / off | open or 3.5–12 V / 0–1.2 V or short to pin 2 | open or 3.0–15 V / 0–1.2 V |
| Case | metal, isolated from every pin | same |

The second-source column is `[ds TRACO-THN-15WI.pdf p.1–2]`.

**Load.** The fuse limits the umbilical to 0.96 A at most
(`module/umbilical-switch`), under the 1.25 A rating and well under the 1.63 A
over-current point: the converter never enters its own protection. In typical
play it runs at about 30 % load, 86.5 % efficient; it dissipates 0.7 W there and
1.6 W at the fuse's limit `[calc: 5.20 − 4.50 W; 13.55 − 11.92 W, from
module/rail-entry, Rack budget]`, a 13 K and 30 K rise at its 18.2 K/W
`[ds same p.3]`.

**Capacitance on its output.** `C-ISO-OUT` 100 µF, `C-ISO-OUTC` 10 µF and the
instrument's 541 µF: 651 µF, inside 870 µF.

### Footprint

No library footprint exists. The pattern below is read off the mechanical
drawings of both converters `[ds TRACO-THL-15WI.pdf p.4; TRACO-THN-15WI.pdf
p.4]`, **and the two are the same**: the THN drops into the THL's holes.

Coordinates in mm, **seen from the component side (top view)**, pin 1 at the
origin, x to the right, y towards the output row. The datasheets draw the
bottom view; these are that drawing mirrored in x.

| Pin | x | y |
|---|---|---|
| 1 +Vin | 0 | 0 |
| 2 −Vin | −5.08 | 0 |
| 6 Remote | −12.70 | 0 |
| 3 +Vout | +7.62 | 20.32 |
| 4 Trim | −2.54 | 20.32 |
| 5 −Vout | −12.70 | 20.32 |

- Body outline: x from −15.24 to +10.16, y from −2.54 to +22.86 (25.4 × 25.4).
- Pins are 1.0 mm diameter: **drill 1.3 mm, pad 2.2 mm**, six plated holes.
- Height 10.2 mm (THL), 9.9 mm (THN). Pin length 6.0 mm (THL), 5.6 mm (THN):
  through a 1.6 mm board either leaves 4 mm to trim.
- **No copper on the component-side layer under the body, and no vias there.**
  The case is metal; the datasheet asks for no traces beneath it.
- Print the outline and offer a real part up to the bare board before
  soldering: the table is a reading of two drawings, not a tested footprint.

## Input filter

```
 rack ── PTC-ISO, D-ISO ──┬── L-CM-ISO ── L-ISO-DM ──┬──────────┬── converter
                     C-ISO-PRE                  C-ISO-BULK   C-ISO-IN
```

Each part has one job.

- **`C-ISO-PRE`** (4.7 µF, 50 V X7R) closes the high-frequency loop on the rack
  side of the choke, so the ribbon carries no switching current.
- **`L-CM-ISO`** (1 mH per winding ±50 %, 0.31 Ω and 0.8 A per winding, 80 V
  `[ds BOURNS-SRF0905.pdf p.1]`) stands in the way of the
  converter's common-mode current, in both legs. Its two windings are pins 1–4
  and 2–3 with the dots at 1 and 2: pin 1 `ISO_FEED`, pin 2 `N12_BUS`.
- **`L-ISO-DM`** (22 µH shielded) is the differential inductor. It is there
  because the choke's leakage inductance — which would otherwise be the
  filter's only differential inductance — is not published. With 22 µH in
  series the filter's corner is a known number whatever the leakage is.
- **`C-ISO-BULK`** (100 µF, 50 V electrolytic, 0.34 Ω at 100 kHz
  `[ds datasheets/discrete-and-power/NICHICON-UCM-SERIES-UCM1E101MCL1GS.pdf
  p.3]`) is the reservoir **and the damping**. A converter's input looks like a
  negative resistance, and a filter with too little loss oscillates against
  it. This capacitor's ESR is that loss, which is why it must stay an
  electrolytic.
- **`C-ISO-IN`** (4.7 µF, 50 V X7R) is at the converter's pins for its
  switching edges.

**Damping** `[sim input-filter]`. The impedance the converter sees looking back
into its filter and the rack peaks at 1.37 Ω nominal and 1.80 Ω at the worst of
129 corners (rack impedance, PTC, choke leakage 1 to 30 µH, ceramic bias,
electrolytic ESR from a third to four times its 100 kHz figure). The
converter's input resistance is never smaller than −33 Ω (the second-source
part, fuse at its limit, bus 5 % low; `module/rail-entry`, *Rack budget*). The
margin is 18 times at worst, 24 nominal. The peak is the path's DC resistance,
not a resonance: the filter is overdamped.

**Switching ripple at the header** `[sim input-filter]`. With the datasheet's
50 mA p-p drawn at the converter's pins, the voltage across the header's ±12 V
pins at 300–420 kHz is 26 µV p-p nominal and 93 µV at the worst corner. With a
bound ten times that — the whole input current chopped at the pins — it is
0.93 mV. Under 0.4 % of the ripple current reaches the ribbon.

## What the instrument's lights do to the rack

The instrument's LED row is pulse-width modulated at 2 to 4 kHz, and its
current steps by up to 0.195 A (every LED, blank to full white; the top of
`led-row-current`) or 0.367 A (rest to clamp-legal worst). The converter is
taken as passing every load step straight to its input, which is the upper
bound. `[sim led-pwm]`, every LED in phase, rack supply 10 to 200 mΩ:

| PWM | Swing | Each rail at the header, nominal / worst | Bus tap, worst | `P12`, `N12`, worst |
|---|---|---|---|---|
| 2 kHz | 0.195 A | 2.6 / 6.0 mV p-p | 4.8 mV | 2.0 mV |
| 2 kHz | 0.367 A | 4.9 / 11.3 mV p-p | 9.0 mV | 3.7 mV |
| 3 kHz | 0.367 A | 2.6 / 7.1 mV p-p | 5.6 mV | 1.8 mV |
| 4 kHz | 0.367 A | 1.8 / 5.6 mV p-p | 4.4 mV | 1.2 mV |

The instrument's own 440 µF behind the cable takes most of each step, and
`C-ISO-BULK` behind the filter's resistance takes half of what is left: 33 to
71 % of the converter's 2–4 kHz input current reaches the ribbon
`[sim input-filter, rack_2k_pct]`. `led-pwm-rail-ripple` is the register's
figure for this quantity at the header.

**A pattern that blinks the whole row at 200 Hz** is below every filter on this
board `[sim led-pattern-200hz]`: each rail moves 15 mV p-p at the header with
the nominal rack and 0.195 A, 29 mV with 0.367 A, and up to 63 mV with a
0.2 Ω supply. That is the input current's swing times the rack's own
resistance; nothing here can change it, and `GND` does not move with it.

## Pitch

`[sim ground-shift]`, the instrument's current swinging over one breath:

| | 0.195 A swing | 0.367 A swing |
|---|---|---|
| Module ground against the rack's, as built | under 0.0001 µV | under 0.0001 µV |
| The same in cents at 1 V/octave | under 10⁻⁷ | under 10⁻⁷ |
| Current in `NT-ISO` | under 0.001 µA | under 0.001 µA |
| Each rail's movement at the header | 15 mV (10–32) | 28 mV (19–60) |
| *Comparison: the same current returned in ground* | *9.4 mV = 11 cents* | *17.6 mV = 21 cents* |

The ground term is zero by construction: the converter's input current flows
from the +12 V pins to the −12 V pins and the rack's ground conductor carries
none of it. One cent is 833 µV `[calc: 1 V / 1200]`.

What is left is the rails. A 15 to 28 mV breath-rate movement of `P12` and
`N12` reaches the pitch jack only through the CV board's supply rejection,
which this page does not own. As arithmetic: at 60 dB of total rejection,
28 mV becomes 28 µV, **0.034 cents**; at 80 dB, 0.003 cents `[calc: 28 mV /
1000 / 833 µV; / 10000]`. `module/cv-supply` and `module/pitch-out` own the
rejection figure; the number they need from here is the rail movement above.

## Common mode

The converter's switching node pushes current through its barrier capacitance
onto `ISO_RTN`. That current must get back to the converter's input pins. It
has two ways: straight home through **`C-ISO-Y`**, 100 nF from `ISO_RTN` to
`ISO_INP` beside the converter, or out through `NT-ISO` into `GND`, round the
module and the rack, and back through both windings of `L-CM-ISO`.

`[sim common-mode]`: from 300 kHz to 30 MHz the share crossing `NT-ISO` peaks
at 0.45 % nominal and **1.2 % at the worst corner** (choke at half its
inductance, its core loss at a third, 10 nH in the Y capacitor's loop). The
share is the same for either converter's barrier capacitance, 1000 or
1500 pF: the capacitance sets how much current there is, not how it divides.
Below 300 kHz, where the converter makes nothing, the share rises to 6 % at
100 kHz as the choke's impedance falls.

- **Rating.** `C-ISO-Y` sees 12 V DC: `ISO_INP` is the rack's +12 V and
  `ISO_RTN` is at `GND` through `NT-ISO`. 50 V X7R. The barrier is functional
  isolation, not safety isolation; nothing here needs a safety-rated part.
- **Return path.** It lands on `ISO_INP`, not on the −12 V leg, so that a
  shorted capacitor is a short from +12 V to ground **through `PTC-ISO`**.

## The toggle

`SW-POWER` is an SPST toggle whose contacts 2–3 are closed with the lever away
from the bushing's flat `[ds datasheets/connectors/NKK-SERIES-M-TOGGLE.pdf
p.5]`; the panel puts the flat on the left, so **lever right is closed**
(`config/module.yaml`, `layout.toggle_on`). The converter's Remote pin has the
opposite sense: open is on, shorted to −Vin is off. `Q-REMOTE` inverts it.

| Lever | `SW-POWER` | `REM_G` | `Q-REMOTE` | Remote pin | Converter |
|---|---|---|---|---|---|
| Right | closed | 0.23 V | off | open | **on** |
| Left | open | half the input, 12 V | on | 0.1 mV | **off**, 3 mA |
| (a wire broken) | open | 12 V | on | low | off |

- `R-REM-PU` and `R-REM-PD`, 100 kΩ each, put the gate at half the converter's
  input: 12.6 V at most, inside the gate's ±20 V, and above 3.5 V before the
  input reaches the converter's 7.5 V lockout. So with the lever left the rack
  can come up and the converter never starts `[sim toggle, v_before]`.
- With the lever right the gate sits at 0.23 V `[sim toggle, remg_on]`
  `[calc: 24 V × 1 kΩ / 101 kΩ]`, under a quarter of the FET's lowest
  threshold.
- `R-REM-SER`, 1 kΩ, is in the return wire so that a lug touching the panel
  (which is `GND`, 12 V above `ISO_INN`) puts 12 V across a 1206 resistor,
  0.15 W, and nothing else happens.
- The switch carries 0.12 mA `[calc: 12 V / 100 kΩ]`: gold contacts.
- The wire pads are **`W-SW-A`** on `REM_G` (lug 2, the centre) and
  **`W-SW-B`** on `SW_RTN` (lug 3). Both lugs are near −12 V; sleeve them.

The converter reaches its output 9 ms after the lever, 27 ms at the slowest
`[sim toggle, t_start]`; the fuse then ramps the umbilical
(`module/umbilical-switch`).

### Why the toggle is on the converter, and the alternative

The toggle could instead drive the fuse's shutdown pin and leave the converter
running. Compared:

| | Toggle on the converter's Remote (built) | Toggle on the fuse's SHDN |
|---|---|---|
| Off-state draw from the rack | 3 mA | 20 mA; 54 mA with the second-source converter |
| Off-state switching noise | none: the converter is stopped | 330 kHz converter running beside the CV board for nothing |
| Resetting a latched fuse | `ISO_12V` must fall under the fuse's reset threshold: the bleed, below | immediate: cycling SHDN is the datasheet's reset |
| Parts | `Q-REMOTE`, three resistors, one capacitor | two resistors |

**Built: the converter.** Off should mean off, for the rack's budget and for
noise. The cost is the reset time, which the bleed makes short. The SHDN
wiring remains the fallback if the bench finds the reset too slow: move the
toggle's two wires to a divider from `ISO_12V` to SHDN (47 kΩ above, 22 kΩ
below, closed = run) and tie `REMOTE` open.

## The bleed, and resetting the fuse

A latched fuse resets when its input falls under its power-on-reset threshold,
3.6 V at the lowest `[calc: 3.9 V rising minimum − 300 mV maximum hysteresis,
ds TI-TPS2660.pdf p.6]`. With the lever left the converter stops
and its output capacitors discharge through `R-ISO-BLEED` alone — a latched
fuse passes nothing.

`[calc]` t = R C ln(12.27 / 3.6) = 1.2 kΩ × C × 1.226. `[sim bleed]`, with
`C-ISO-OUT` 20 % high and the output at the top of its tolerance:

| Capacitance hidden inside the converter | Time to clear, nominal / worst |
|---|---|
| none | 0.15 / 0.18 s |
| 47 µF | 0.22 / 0.25 s |
| 150 µF | 0.36 / 0.40 s |

**Half a second of OFF clears a latched fuse**, for anything up to 150 µF
inside the converter. The bleed costs 10 mA and 0.12 W, in a 1206.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `ISO_FEED` | in | `module/rail-entry` | — | +12 V after `PTC-ISO` and `D-ISO` |
| `N12_BUS` | in | `module/rail-entry` | — | −12 V from the header: this circuit's negative input |
| `ISO_12V` | out | `module/umbilical-switch` | — | 11.73 to 12.27 V, floating |
| `ISO_RTN` | ref | `module/umbilical-switch` | — | the converter's −Vout; meets `GND` only at `NT-ISO` |
| `REM_G`, `SW_RTN` | — | SW-POWER (panel) | `panel-toggle-hole` | two wires, pads `W-SW-A` and `W-SW-B` |

## Layout

- `U-ISO` on the power board's rear face, input row towards `J-PWR-EURO`,
  output row towards the etherCON. Nothing under it on its own layer.
- `C-ISO-IN` across pins 1–2 and `C-ISO-OUTC` across pins 3–5, each within
  5 mm. `C-ISO-BULK` next to `C-ISO-IN`.
- `C-ISO-Y` bridges the gap beside the body, from the pin 5 side to the pin 1
  side, traces under 5 mm each. It is the only part that crosses.
- Signal flows one way: `C-ISO-PRE`, `L-CM-ISO`, `L-ISO-DM`, bulk, converter.
  `L-CM-ISO`'s rack side and converter side do not run alongside each other.
- `ISO_INP` and `ISO_INN` are a 24 V pair that is **neither ground**: keep
  0.5 mm from `GND` copper, and pour nothing but themselves between the choke
  and the converter.
- `ISO_12V` and `ISO_RTN` leave the output row as a pair to `U-FUSE`.
- `Q-REMOTE` and its three parts beside pin 6; `W-SW-A` and `W-SW-B` side by
  side at the board edge nearest the toggle, silk "SW".
- 1 mm traces for everything carrying the converter's input or output current.

## Open

- **The converter's own output capacitance** is not published. It sets the
  reset time (table above, swept to 150 µF). Decided by timing `ISO_12V`'s
  fall on the first board with the lever thrown.
- **The Remote pin's internal circuit** is not published beyond its
  thresholds. The model assumes a pull-up; `Q-REMOTE` pulling it to within
  millivolts of −Vin is inside the datasheet's "short" either way.
- **`L-CM-ISO`'s leakage** is unpublished and swept 1 to 30 µH; an LCR meter
  across one winding with the other shorted measures it.
- **Ceramic bias derating and `L-ISO-DM`'s resistance** are from memory
  (`sim/README.md`); both are swept or immaterial to the margins found.
- **Conducted emissions.** The filter is sized for damping and for what
  reaches the rack, not against a limit line. No compliance claim is made.
- **`led-row-current`** is itself blocked on a bench measurement; the table
  scales with it.
- **The footprint** is unbuilt: offer the part up to the bare board.
