# Rail entry — the Eurorack header, three protected branches, and 3V3

The rack's ±12 V arrive on one 16-pin header and leave this circuit as three
things: the module's own analog rails `P12` and `N12`, the feed of the isolated
converter (`ISO_FEED` against `N12_BUS`), and a 3.3 V logic rail. Each branch has
its own resettable fuse and its own series diode, so a fault in one cannot take
the others down, and nothing the instrument draws passes through the parts that
feed the analog rails.

**The KiCad sheet `rail-entry.kicad_sch` is the source** (ADR 0019), drawn in
[`rail-entry.sch.png`](rail-entry.sch.png) and placed on the module's power board
([`../../boards/module-power/README.md`](../../boards/module-power/README.md));
`netlist.yaml` is exported from it.

Provenance marks: `[ds FILE p.N]` is a datasheet page (banked under `datasheets/`), `[calc]`
shows its arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`.

```
 [J-PWR-EURO BH254V-16P]
  9,10  +12 V ── P12_BUS ──┬── [PTC-P12 MF-MSMF020/60-2] ── [D-P12 SS14] ──┬───────────┬── P12
                           │                                anode > cathode │           │
                           │                               [C-BULK-P12 100uF]   [C-REG3-IN 1uF]
                           │                                               │           │
                           │                                              GND         GND
                           │
                           └── [PTC-ISO SMD1812P110TF/33] ── [D-ISO SS14] ── ISO_FEED
                                                              anode > cathode
  3..8  GND ─────────────────────────────────────────────────────────────── GND

  1,2   -12 V ── N12_BUS ──┬── [PTC-N12 MF-MSMF020/60-2] ── [D-N12 SS14] ──┬── N12
                           │                              cathode < anode   │
                           │                                       [C-BULK-N12 100uF]
                           │                                        + to GND, - to N12
                           └─────────────────────────────────────────────── N12_BUS
                                                    (to module/instrument-supply)
  11..16  +5 V, CV, Gate: pads, no net


  P12 ── IN 1 [U-REG-3V3 TPS70933DBVR] 5 OUT ──┬──────────────────┬── 3V3
              EN 3 open   NC 4   GND 2          │                  │
                                 │      [C-REG3-OUT 4.7uF]  [R-3V3-BLEED 10k]
                                GND             │                  │
                                               GND                GND
```

## The header

`J-PWR-EURO` is the standard 16-pin box header in the Doepfer assignment: pins
1–2 −12 V, 3–8 ground, 9–10 +12 V, 11–12 +5 V, 13–14 CV, 15–16 Gate. The last
six pins have pads and no net: the module makes its own 3.3 V and uses neither
bus signal. Pin 1 is the red stripe.

## Three branches

**Why three.** The converter's branch carries up to 0.66 A and steps with the
instrument's lights; the analog branches carry about 24 mA and 15 mA. A fuse
sized for the first would never protect the second, and a diode shared between
them would put the converter's load steps onto the analog rails as a changing
forward drop. So each has its own PTC and its own diode, joined only at the
header's pins.

**Analog rails.** `PTC-P12` and `PTC-N12` hold 0.20 A and trip at 0.40 A, 60 V,
0.40 Ω fitted and up to 6.0 Ω an hour after a trip
`[ds datasheets/discrete-and-power/BOURNS-MF-MSMF.pdf p.1]`. The CV board draws
22 mA and 15 mA with nothing shorted and 90 mA and 83 mA with all six jacks
shorted at full output (`module/cv-supply`, *Budget*); the 3V3 regulator adds
about 2 mA to the positive side. Even the short-circuit total is under half the
hold current at 25 °C, so the PTCs trip on a fault on this module's rails — a
shorted capacitor, a part fitted backwards — and on nothing else. What they
protect is the rack.

`D-P12` and `D-N12` are SS14: 40 V, 1 A, 0.50 V maximum at 1 A
`[ds datasheets/discrete-and-power/SS14.pdf p.1]`. `D-N12` faces the other way:
its cathode is on the bus side, because the −12 V rail's current flows out of
the module.

`C-BULK-P12` and `C-BULK-N12` are 100 µF, 25 V, 0.26 Ω at 100 kHz
`[ds datasheets/discrete-and-power/NICHICON-UCM-SERIES-UCM1E101MCL1GS.pdf p.2]`.
No ferrite bead is fitted here. `module/cv-supply` has its own series resistor
and capacitors on each rail directly behind J-LINK, and a bead ahead of those
adds a second resonance for nothing. **What this circuit presents at J-LINK**
is, per rail: 100 µF with 0.26 Ω ESR to GND, fed from the bus through the
diode's dynamic resistance (about 1.3 Ω at 24 mA `[calc: 1.1 × 25.85 mV /
24 mA + 0.1 Ω]`) and the PTC's 0.4 to 6 Ω.

**The converter's feed.** `PTC-ISO` holds 1.1 A at 25 °C, trips at 2.2 A, is
rated 33 V and measures 0.05 to 0.25 Ω `[ds PTTC-SMD1812.pdf
p.2]`. Three things set it:

- *Voltage.* The branch runs rail to rail. A tripped PTC stands off both rails,
  25.2 V with the bus 5 % high, so a 24 V part is not enough.
- *Hold current when warm.* The converter's highest sustained input is 0.66 A
  (table below, the second-source converter with the fuse at its limit and the
  bus low). The part's hold current derates to 0.83 A at 50 °C and 0.71 A at
  60 °C `[ds same, thermal derating table]`. A 0.75 A part of the same family
  would hold about 0.5 A at 60 °C `[calc: 0.75 × 0.71 / 1.1]` and would nuisance-trip in exactly the overload the electronic
  fuse is there to handle.
- *Start-up.* The converter can draw 1.5 A for its 30 ms start
  `[calc: its over-current point at its highest, 2.25 A × 12 V / 0.86 / 21 V]`;
  at 8 A this PTC takes 0.3 s to trip `[ds same]`, so a start cannot trip it.

`D-ISO` is the same SS14, in the positive leg only. **There is no diode in the
negative leg.** One series diode already blocks a reversed pair of rails, since
the converter's input is the only path between them; a second one would cost
another 0.4 V and 0.1 W for no added protection. `[sim ribbon-reversed]` shows
the reversed case: the converter's input and its electrolytic sit 0.5 V the
wrong way on the diode's leakage, under 1 mA from the rack.

## What each branch delivers

`[sim rails-typical]`, `[sim rails-worst]`, `[sim converter-idle]`, with the
bus ±5 % (Eurorack states no tolerance; this is an assumption), each PTC from
new to its post-trip maximum, and the SS14 at its datasheet maximum drop:

| Node | Typical | Range, playing | Range, worst load |
|---|---|---|---|
| `P12` at J-LINK | 11.68 V | 10.95 to 12.28 V | 10.47 to 12.18 V |
| `N12` at J-LINK | −11.70 V | −11.02 to −12.30 V | −10.53 to −12.19 V |
| Converter input, `ISO_INP` − `ISO_INN` | 23.40 V | 22.17 to 24.61 V | 21.65 to 24.18 V |
| Drop, bus to converter pins | 0.60 V | 0.59 to 0.63 V | 1.02 to 1.15 V |

"Worst load" is every jack shorted at full output for the analog rails and the
electronic fuse at its limit for the converter. The low end of the analog range
is a PTC that has just tripped and recovered, with all six jacks still
shorted: not a playing state. `PTC-ISO` dissipates 0.09 W at most.

## Rack budget

The converter's input power comes from its efficiency curve at 24 V in — 83.5,
86.5 and 88 % at 20, 30 and 50 % of 15 W `[ds TRACO-THL-15WI.pdf
p.3, read off the curve]` — and its no-load input current, 12 mA
`[ds same p.1]`. The board's own load on the isolated side is 15 mA: the bleed,
the panel LED and the fuse. Each row is solved with the branch's drop
`[calc: `budget.py` beside this page; e.g. typical play: (`umbilical-current` + 15 mA)
× 12 V = 4.50 W, over 86.5 % = 5.20 W, at 23.40 V = 222 mA]`. The module's own
24 mA and 15 mA are added to give what the rack sees.

| State | Converter in | Rack +12 V | Rack −12 V | Converter's input resistance |
|---|---|---|---|---|
| Toggle off | 3 mA | 27 mA | 18 mA | — |
| Toggle on, nothing plugged in | 20 mA (19–22) | 44 mA | 35 mA | −1.2 kΩ |
| Instrument at rest | 140 mA (133–148) | 164 mA | 155 mA | −168 Ω |
| Typical play (`umbilical-current`) | 222 mA (211–235) | 246 mA | 237 mA | −105 Ω |
| Clamp-legal worst | 348 mA (331–369) | 372 mA | 363 mA | −67 Ω |
| Fuse at its highest limit | 590 mA (559–626) | 614 mA | 605 mA | −39 Ω |

The bracket is the bus from 5 % high to 5 % low. "Toggle off" is the
converter's standby current, 3 mA `[ds same p.2]`, and the toggle's divider.
The last row is an overload the fuse is limiting; it lasts until the fuse
latches or indefinitely if the overload is mild (`module/umbilical-switch`,
*Behaviour*).

With the second-source converter (Traco THN 15-2412WI, 45 mA with no load
`[ds TRACO-THN-15WI.pdf p.1]`) add 34 mA to every row with the
toggle on: on the +12 V rail 78 mA idle, 281 mA typical, and 688 mA at the
fuse's limit with the bus low. Both analog loads rise to 116 mA and 98 mA with every jack shorted.

A rack must therefore supply **0.25 to 0.3 A on each rail in play and 0.7 A on
each in a sustained overload**. The current is the same on both rails and none of it
returns in the rack's ground.

## Plugging into a live rack

`[sim plug-in-surge]`: with the rack stiff and the ribbon pushed on live, the
charging pulse peaks at 21 A in `D-P12` and `D-N12` and 28 A in `D-ISO`, under
the SS14's 40 A surge rating `[ds SS14.pdf p.1]`, and leaves under 0.03 A²s in
any PTC. None trips.

## The 3V3 regulator

`U-REG-3V3` is a TPS70933: 3.3 V ±2 % over line, load and temperature, 30 V
input, 1 µA quiescent, reverse-current protected
`[ds TI-TPS709.pdf p.1, p.5]`. It is fed from `P12` because that
is the only positive rail the module has, and a 30 V part takes 12.6 V with
room. Its load is `U-RX`, the DAC's logic supply, `R-PU-CS` and `R-3V3-BLEED`:
under 2 mA, 20 mW in the regulator `[calc: 9 V × 2 mA]`.

- **EN is left open.** An open EN enables the part, and the pin's limit is
  6.5 V `[ds same p.3]`, so it may not be tied to `P12`.
- **`C-REG3-OUT` is 4.7 µF X7R.** The regulator needs 1.5 µF of effective
  capacitance at 3.3 V and tolerates 47 µF at most `[ds same p.13]`. The CV
  board adds its decouplers behind 100 Ω, well inside the limit.
- **`R-3V3-BLEED`** draws 0.33 mA. Its reason is the module unpowered with the
  cable driven: an instrument running from its USB holds `CS_MOD` high, which
  feeds 33 µA into the dead 3V3 through `R-PU-CS`. The regulator blocks reverse
  current, so without the bleed the rail would float up until something
  conducted. With it the rail stays at 0.34 V
  `[sim idle-module-off-cable-driven, module/spi-receive]`.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `P12_BUS`, `N12_BUS`, `GND` | in | J-PWR-EURO (the rack's bus board) | — | ±12 V, assumed ±5 % |
| `P12` | out | `module/cv-supply` | — | 10.5 to 12.3 V; crosses J-LINK |
| `N12` | out | `module/cv-supply` | — | −10.5 to −12.3 V; crosses J-LINK |
| `3V3` | out | `module/spi-receive` | — | 3.3 V ±2 %; also the DAC's logic supply, crossing J-LINK |
| `GND` | ref | `module/cv-supply` | — | the module's one ground; this circuit's header pins are its origin |
| `GND` | ref | `module/spi-receive` | — | the receiver's reference |
| `GND` | ref | `module/umbilical-switch` | — | meets `ISO_RTN` at `NT-ISO`, there and nowhere else |
| `ISO_FEED` | out | `module/instrument-supply` | — | the converter's positive feed, after `PTC-ISO` and `D-ISO` |
| `N12_BUS` | out | `module/instrument-supply` | — | the converter's negative feed, straight from pins 1–2 |

## Layout

- `J-PWR-EURO` on the power board's rear face, pin 1 marked, "−12 V" and a
  stripe on the silk.
- The three branches split **at the header's pins**: `PTC-P12` and `PTC-ISO`
  each take their own trace from pins 9–10, `PTC-N12` and `N12_BUS` each their
  own from pins 1–2. No shared length.
- Each PTC with 3 mm of copper-free board round it; `PTC-ISO` 10 mm from the
  converter's case.
- `ISO_FEED` and `N12_BUS` run as a pair to `C-ISO-PRE`, 1 mm wide.
- `C-BULK-P12` and `C-BULK-N12` beside J-LINK's rail pins, so the capacitor is
  what the CV board sees first.
- `U-REG-3V3` with `C-REG3-IN` and `C-REG3-OUT` at its pins, near `U-RX`.

## Open

- **The bus tolerance.** ±5 % is assumed. A rack whose rails sit outside it
  moves every range above by the same amount; nothing here is near a limit.
- **`L-ISO-DM`'s resistance** enters the converter's drop as 0.15 Ω from
  memory. The banked datasheet's table is an image; reading it settles this.
- **`PTC-ISO`'s datasheet** is a distributor's copy. A manufacturer's copy, or a
  measured hold current at 60 °C on the first board, settles the derating.
- **The SS14 model** is anchored on the datasheet's maximum drop, so the rails
  above are the low end. The first board's measured `P12` settles the typical.
