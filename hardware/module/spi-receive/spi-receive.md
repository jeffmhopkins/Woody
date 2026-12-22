# SPI receiver — SCLK, MOSI and CS_MOD from the umbilical to the DAC

Three logic lines arrive from the instrument on two metres of Cat5e. This
circuit gives each a defined level when nothing drives it, clamps static
discharge, filters what the cable adds, and squares the result in one Schmitt
buffer before it crosses to the DAC on the CV board. There is no line back:
the link is write-only (`interfaces/spi-link`).

**The KiCad sheet `spi-receive.kicad_sch` is the source** (ADR 0019), drawn in
[`spi-receive.sch.png`](spi-receive.sch.png) and placed on the module's power board
([`../../boards/module-power/README.md`](../../boards/module-power/README.md));
`netlist.yaml` is exported from it.

Provenance marks: `[ds FILE p.N]` is a datasheet page (banked under `datasheets/`), `[calc]`
shows its arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`.

```
                 [U-ESD-SPI TPD4E1U06DBVR]                         [U-RX SN74LVC3G17DCUR]
                  pin 2 and pin 6 to GND                            pin 8 VCC: 3V3, pin 4: GND
                                                                    [C-DEC-RX 100nF] 3V3 to GND
 etherCON
 SCLK ────┬── ESD pin 1 ──┬── [R-RX-SCLK 1k] ──┬── 1 1A      1Y 7 ── [R-OUT-SCLK 220R] ── SCLK_B
          │               │                    │
   [R-PD-SCLK 10k]        │            [C-RX-SCLK 68pF]
          │               │                    │
         GND                                  GND

 MOSI ────┬── ESD pin 3 ──┬── [R-RX-MOSI 1k] ──┬── 3 2A      2Y 5 ── [R-OUT-MOSI 220R] ── MOSI_B
          │               │                    │
   [R-PD-MOSI 10k]        │            [C-RX-MOSI 68pF]
          │               │                    │
         GND                                  GND

         3V3
          │
   [R-PU-CS 100k]
          │
 CS_MOD ──┴── ESD pin 4 ──┬── [R-RX-CS 1k] ────┬── 6 3A      3Y 2 ── [R-OUT-CS 220R] ── CS_B
                                               │
                                       [C-RX-CS 68pF]
                                               │
                                              GND
```

## What arrives

The instrument drives each line from a 3.3 V pad through 82 Ω
(`spi-series-r`), into a pair of the cable (`umbilical-pinmap`):

- `CS_MOD` on conductor 7, twisted with `DIG_GND` on conductor 8: a line with
  its own return.
- `SCLK` and `MOSI` on conductors 4 and 5, **twisted with each other**. Each
  edge on one couples onto the other, and both return through other pairs.

The instrument's ground is not the module's. The supply's return current
flows in conductors 6 and 8, and its drop lifts every level the instrument
sends. At the fuse's highest limit through the thinnest patch lead it is
0.22 V `[calc: 0.957 A × (0.18 Ω × 2.6 / 2), 28 AWG, two conductors in
parallel]`; at typical play on 24 AWG it is 22 mV. **Every result below is
proved with the grounds 0 V and 0.3 V apart.**

## Each part

### Pulls: `R-PD-SCLK`, `R-PD-MOSI`, `R-PU-CS`

With nothing plugged in the lines must rest where the DAC ignores them: clock
and data low, chip select high.

- `R-PD-SCLK` and `R-PD-MOSI`, 10 kΩ to `GND`. Against `U-RX`'s input leakage,
  5 µA at most `[ds TI-SN74LVC3G17.pdf p.5]`, the line sits at
  0.055 V `[sim idle-unplugged]`. Driven, they load the instrument's 82 Ω
  source by 1 % `[calc: 117 / 10 117]`.
- `R-PU-CS`, 100 kΩ to `3V3`. Unplugged, `CS_MOD` rests at 2.73 V or more
  `[sim idle-unplugged]`, 0.6 V above the highest threshold.

**Why the pull-up is 100 kΩ and not 10 kΩ.** The instrument has its own 10 kΩ
from `CS_MOD` to its own 3.3 V. Plugged in but unpowered, that rail is at
0 V and the two resistors form a divider. With 100 kΩ here the line sits at
0.35 V — a solid low — and the module pushes 35 µA into the instrument's dead
rail `[sim idle-instrument-off]`. With 10 kΩ here it would sit at half the
rail, inside the buffer's threshold band, and ten times the current would
flow.

### Clamp: `U-ESD-SPI`

A TPD4E1U06: four clamps to ground, 5.5 V working voltage, 0.8 pF per line
(1 pF at most) `[ds TI-TPD4E1U06.pdf p.5]`. Pin 1 `SCLK`, pin 3
`MOSI`, pin 4 `CS_MOD`, pin 2 `GND`; the unused fourth clamp, pin 6, is tied
to `GND`; pin 5 has no connection `[ds same p.3]`.

- It sits at the etherCON, ahead of everything else on the line.
- **It has no supply pin**, so a cable driven while the module is off cannot
  feed `3V3` through it.
- 0.8 pF does not disturb the line. On an ordinary edge the cable node stays
  between −0.02 and 3.79 V `[sim cs-edges]`: the clamp never conducts in use.

### Filter: `R-RX`, `C-RX`

1 kΩ and 68 pF at each input of `U-RX`, with the input's own 4 pF
`[ds TI-SN74LVC3G17.pdf p.5]`.

- Time constant 72 ns, corner 2.2 MHz `[calc: 1 kΩ × 72 pF; 1 / (2π × 72 ns)]`.
- **What it removes.** The cable's round trip is 19 ns `[calc: 2 × 2 m / (0.70
  × c)]`. Reflections, and the step `SCLK` and `MOSI` put on each other inside
  their pair, last about that long. Through a 72 ns filter they arrive a
  quarter of their size or less.
- **What it must leave.** Half a clock period at 2 MHz is 250 ns, 3.5 time
  constants: the clock reaches within 3 % of each level before it turns.
- `R-RX` also limits the current into `U-RX` during a discharge that the
  clamp is holding at its clamping voltage.
- `C-RX` is C0G, 5 %.

### Buffer: `U-RX`

An SN74LVC3G17: three Schmitt-trigger buffers, on the module's `3V3`. Gate 1
`SCLK`, gate 2 `MOSI`, gate 3 `CS_MOD`. Its thresholds on a 3.3 V rail of ±2 %:

| | Least | Most | Source |
|---|---|---|---|
| Rising threshold | 1.50 V | 2.10 V | `[ds TI-SN74LVC3G17.pdf p.5]`: 1.5 to 1.87 V at 3 V; the top is interpolated to 3.37 V towards the 4.5 V row |
| Falling threshold | 0.84 V | 1.31 V | same: 0.84 to 1.14 V at 3 V; top interpolated |
| Hysteresis | 0.56 V | — | same, at 3 V |

The two "most" figures are **interpolations between datasheet rows**, taken
on the side that hurts.

- Its inputs accept 0 to 5.5 V whatever its supply is, including a supply of
  0 V `[ds same p.4–5]`. A driven cable into an unpowered module is inside its
  ratings.
- Propagation delay 1.2 to 6.4 ns `[ds same p.6]`.

### Output resistors: `R-OUT`

220 Ω in series with each output, on this board, before `J-LINK`.

- They slow the buffer's edges into the link and the CV board: 2 to 7 ns into
  8 to 30 pF `[calc: 220 Ω × C]`. A sub-nanosecond logic edge is kept off the
  board that carries the pitch output.
- The DAC's inputs take no current, so no level is lost.

## Proof: one edge in, one edge out

A Schmitt input makes a false edge if the signal comes back across the
**other** threshold after crossing one. The thresholds can be anywhere in the
table above, so each edge is tested against the whole spread: after crossing
the band it must stay clear of the band's near end, and inside the band it
must not swing back by as much as the smallest hysteresis.

All figures are at `U-RX`'s input pin, worst over every corner in
`sim/sims.yaml`: driver strength and edge, cable impedance, the pair's
unpublished common-mode impedance at 70, 100 and 140 Ω, capacitances, both
supplies, and the two ground offsets.

| Case | Result | Needed | Sim |
|---|---|---|---|
| `CS_MOD` falling: highest point after the edge, below the lowest rising threshold by | 0.66 V | > 0 | `cs-edges` |
| `CS_MOD` rising: lowest point after the edge, above the highest falling threshold by | 0.79 V | > 0 | `cs-edges` |
| `SCLK` rising and falling, `MOSI` static low or high | 0.79 V and 0.66 V | > 0 | `pair-mosi-low`, `pair-mosi-high` |
| `SCLK` and `MOSI` switching together, same and opposite ways | 0.79 V and 0.66 V | > 0 | `pair-opposite-mosi-falls`, `pair-opposite-mosi-rises` |
| Swing back inside the band, every edge above | 0 V | < 0.56 V | all of the above |
| Static `MOSI` while `SCLK` clocks: distance from the band | 0.95 V | > 0 | `pair-mosi-low`, `pair-mosi-high` |
| Static `CS_MOD` while the other pair clocks: distance from the band | 1.12 V | > 0.5 V | `cs-static-under-clock` |
| `SCLK`'s low level under the lowest falling threshold, grounds 0.3 V apart | 0.26 V | > 0 | `pair-mosi-low` |
| The same, grounds together | 0.56 V | > 0 | `pair-mosi-low` |

Every edge is monotonic at the pin: the swing back is zero in all 2 363 runs.

**The smallest margin is the clock's low level with the grounds 0.3 V
apart: 0.26 V.** A low sent by the instrument arrives lifted by the ground
offset, and the lowest falling threshold is 0.84 V. The 0.3 V is the
architecture's allowance; what the cable can make is 0.22 V (above).

## Timing at the DAC

The filter delays an edge more the further its threshold is from where the
edge starts, so a threshold corner moves one line's edge against another's.
Each figure below takes the worst pair of thresholds for that interval, and
then subtracts the whole spread of gate delay and of `R-OUT` into the least
and most trace capacitance `[calc: (6.4 − 1.2) + 0.69 × 220 Ω × 22 pF =
8.5 ns]`. The pads are held to the firmware contract below.
`[sim frame-timing]`; the DAC's column is `[ds TI-DAC80508.pdf
p.28]`, write operation.

| At the DAC's pins | Worst case | DAC needs |
|---|---|---|
| CS low to first SCLK falling edge | 178 ns | 13 ns |
| Last SCLK falling edge to CS high | 112 ns | 10 ns |
| CS high between frames | 215 ns | 15 ns |
| Last SCLK falling edge to next CS low | 432 ns | 7 ns |
| SCLK high | 218 ns | 9 ns |
| SCLK low | 116 ns | 9 ns |
| SDI setup before SCLK falls | 165 ns | 5 ns |
| SDI hold after SCLK falls | 195 ns | 10 ns |

## What firmware must hold

At the instrument's pads:

1. **SPI mode 1** (clock idles low, data changes on the rising edge): the DAC
   latches on the falling edge `[ds TI-DAC80508.pdf p.25]`.
2. **2 MHz**, 24-bit frames, most significant bit first.
3. `CS_MOD` falls **no later than** the first rising edge of `SCLK`.
4. `CS_MOD` stays low **at least 250 ns after the last falling edge** of
   `SCLK`.
5. `CS_MOD` stays high **at least 250 ns** between frames.
6. `SCLK` and `MOSI` idle low; `CS_MOD` idles high.

Rule 4 is the one a host can break. Released on the last falling edge itself,
chip select reaches the DAC 58 to 83 ns **before** that clock edge does
`[sim frame-timing-cs-released-at-last-edge]`, because a rising edge crosses
its threshold sooner than a falling edge lifted by the ground offset. The
least hold that works is 147 ns `[sim frame-timing, need_csh]`; 250 ns is one
half clock period and leaves 100 ns. On the ESP32's SPI driver one bit-cycle
of post-transaction chip-select hold is 500 ns `[from memory: ESP-IDF
cs_ena_posttrans counts bit-cycles]`.

## At rest and off

| State | `CS_MOD` at `U-RX` | `SCLK`, `MOSI` | DAC sees | Sim |
|---|---|---|---|---|
| Playing, between frames | 3.13 V or more | 0.30 V or less | deselected | `idle-playing` |
| Nothing plugged in | 2.73 to 2.86 V | 0.055 V | deselected | `idle-unplugged` |
| Instrument plugged in, unpowered | 0.35 to 0.36 V | 0.055 V | **selected, no clock: nothing is written** | `idle-instrument-off` |
| Module off, instrument on USB and driving | 3.1 to 3.8 V at a buffer with no supply | driven | nothing: the DAC is unpowered | `idle-module-off-cable-driven` |

- **Instrument unpowered.** The DAC holds its last values with chip select
  low. A frame needs 24 clock edges and none come.
- **Module unpowered.** The only path from the cable into the module's supply
  is `R-PU-CS`: 28 to 34 µA, which `R-3V3-BLEED` (`module/rail-entry`) holds
  to 0.34 V on the dead rail. Nothing is back-powered.
- **Pulled mid-frame.** `SCLK` and `MOSI` fall within a microsecond; `CS_MOD`
  rises through 100 kΩ in about 8 µs `[calc: 100 kΩ × 78 pF × ln(3.3 / 1.2)]`.
  A frame cut short is ignored by the DAC `[ds TI-DAC80508.pdf p.25]`. See
  *Open* for what is left.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `SCLK` | in | `interfaces/spi-link` | `spi-series-r` | etherCON contact 5, conductor 4 |
| `MOSI` | in | `interfaces/spi-link` | `spi-series-r` | etherCON contact 4, conductor 5 |
| `CS_MOD` | in | `interfaces/spi-link` | `spi-series-r` | etherCON contact 2, conductor 7 |
| `3V3` | in | `module/rail-entry` | — | 3.3 V ±2 %; this circuit draws microamperes |
| `GND` | ref | `module/rail-entry` | — | the lines' reference at this end |
| `SCLK_B` | out | `module/dac` | — | over `J-LINK` |
| `MOSI_B` | out | `module/dac` | — | over `J-LINK`, to the DAC's SDI |
| `CS_B` | out | `module/dac` | — | over `J-LINK` |

Contacts follow `umbilical-pinmap`: each conductor N is on contact 9 − N.

## Layout

- `U-ESD-SPI` within 5 mm of the etherCON's pins, its ground pins straight
  into the `GND` plane through their own vias. Each line passes **over** its
  clamp pad on the way in, not past it on a stub.
- The pulls beside the clamp.
- `R-RX` and `C-RX` at `U-RX`, `C-RX` within 2 mm of its input pin.
  `C-DEC-RX` at pins 8 and 4.
- The three lines over unbroken `GND` from the etherCON to `U-RX`. Not over
  `ISO_RTN` copper and not under or beside `U-ISO`.
- `SCLK` and `MOSI` need no matching and no controlled impedance: the board's
  run is a hundredth of the cable's.
- `R-OUT` at `U-RX`'s outputs, then to `J-LINK`. On `J-LINK` give the three
  lines pins next to ground pins and away from the breath pair and the
  analog rails.
- `BREATH_SENSE` and `AGND_SENSE` cross this board from the etherCON to
  `J-LINK` as a pair of their own; keep the three logic lines 3 mm or more
  from that pair, with ground between.

## Open

- **The pair's common-mode impedance** is in no cable datasheet. It is swept
  70 to 140 Ω and the result does not depend on it (margins move by 0.05 V).
  Decided, if ever in doubt, by a scope on `U-RX` pin 1 and pin 3 with a real
  lead.
- **The two interpolated thresholds** (2.10 V and 1.31 V). Margins against
  them are 0.79 V and 0.66 V, so a datasheet row at 3.3 V would not change a
  conclusion.
- **The ground offset** is assumed up to 0.3 V. Decided by `umbilical-current`
  (blocked on a bench measurement) and the lead used: measure between the
  instrument's ground and the module's `GND` at full lights on the thinnest
  lead to hand.
- **The ESP32's pad edge** is unpublished; 1 to 3 ns is swept. The filter
  makes the result insensitive to it.
- **A corrupted frame during plugging or pulling.** Contact bounce on `SCLK`
  while `CS_MOD` is still low could complete a frame with wrong bits. The
  DAC's CRC mode makes it reject such a frame (32-bit frames with an 8-bit
  check `[ds TI-DAC80508.pdf p.26]`). Decided by `module/dac` and firmware:
  the timing above holds for 32-bit frames unchanged. Without it, a wrong
  value stays on that channel until the next good frame written to it.
- **Static discharge level.** The clamp's rating is the datasheet's; no test
  is planned. Decided only if a unit fails in use.
