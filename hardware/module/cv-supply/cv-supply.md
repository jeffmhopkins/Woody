# CV board supplies — rail filters, AVDD regulator, VIO

Takes the module's ±12 V and 3.3 V as they arrive on J-LINK and makes the four
supplies the DAC and the output amplifiers run from: `P12A` and `N12A` for the
op-amps, `AVDD` for the DAC's analog supply, `VIO` for its logic pins.

Provenance marks: `[ds FILE p.N]` is a banked datasheet page, `[calc]` shows its
arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`.

```
 P12 ──[R-FILT-P12 4.7R]──┬──────────────┬──────────── P12A ──► op-amps
 (J-LINK)                 │              │
              [C-BULK-P12A-1 10uF] [C-BULK-P12A-2 10uF]
                          │              │   (at U-REG-AVDD pin 8)
                         GND            GND

 N12 ──[R-FILT-N12 4.7R]──┬──────────────┬──────────── N12A ──► op-amps
              [C-BULK-N12A-1 10uF] [C-BULK-N12A-2 10uF]
                         GND            GND

                     [U-REG-AVDD TPS7A4901DGNR]
 P12A ──┬── 8 IN                      OUT 1 ──┬──────────┬───────── AVDD ──► DAC
        └── 5 EN                              │          │
            7 DNC (no copper)        [R-FB-TOP 34k] [C-FF 10nF]  [C-REG-OUT 10uF]
            6 NR/SS ──[C-NR 10nF]── GND       │          │               │
            3 NC ── GND               FB 2 ───┴──────────┘              GND
            4 GND, PAD ── GND                 │
                                     [R-FB-BOT 10k]
                                              │
                                             GND

 3V3 ──[R-VIO 100R]──┬── VIO ──► DAC pin 16
 (J-LINK)       [C-VIO 100nF]
                    GND
```

## Filter

One resistor and two capacitors per rail, no ferrite and no inductor. A series
resistor into ceramic is damped by construction; an inductor or bead into
ceramic is a resonator that needs a second, lossy capacitor to tame it, and a
bead's impedance collapses with the DC current it carries. The rails here carry
tens of milliamps, so the resistor's price is a tenth of a volt.

- Corner. Two 10 µF 25 V X7R 1206 capacitors keep about half their marked value
  at this bias `[from memory — Open]`, so 10 µF effective:
  `1/(2π × 4.7 Ω × 10 µF) = 3.4 kHz` `[calc]`.
- Attenuation, P12 to P12A, at that derating: −0.4 dB at 1 kHz, −9.9 dB at
  10 kHz, −39 dB at 300 kHz `[sim rails-quiet]`. The filter is for what an
  isolated converter and the rack's other modules put on the rail above the audio
  band. Below the corner the amplifiers' own supply rejection does the work.
- Drop. At the board's own draw P12A is 11.39 V and N12A −11.42 V from ±11.5 V
  at J-LINK `[sim rails-quiet]`.

## Budget

Quiescent and signal current from each rail. `typ` is the working figure,
`worst` adds every maximum and every jack shorted at full output of one sign.

| Load | P12A typ | P12A worst | N12A typ | N12A worst | Source |
|---|---|---|---|---|---|
| Three OPA4197 (12 amplifiers) | 12.0 mA | 15.6 mA | 12.0 mA | 15.6 mA | 1.0 mA typ, 1.3 mA max per amplifier `[ds OPA2197.pdf p.8]` |
| DAC through U-REG-AVDD | 5.0 mA | 6.0 mA | — | — | `[ds TI-DAC80508.pdf p.9]`; the regulator's own 49 µA `[ds TI-TPS7A49.pdf p.6]` is inside the rounding |
| Breath receiver and signal currents | 3.4 mA | 4.4 mA | 3.4 mA | 4.4 mA | allowance for `module/breath-receive` and `module/breath-shape`; their pages own the figure |
| Mod and pitch feedback networks, jacks into 100 kΩ | 0.6 mA | 1.0 mA | 0.6 mA | 1.0 mA | `[calc]` 10 V / 120 kΩ + 10 V / 101 kΩ per mod |
| Pitch jack shorted | — | 11 mA | — | 11 mA | `[sim short]` in `module/pitch-out` |
| Four mod jacks shorted | — | 40 mA | — | 40 mA | 10 V / 1 kΩ each `[calc]` |
| Breath jack shorted | — | 10 mA | — | 10 mA | allowance; `module/breath-shape` owns it |
| **Total** | **21 mA** | **88 mA** | **16 mA** | **72 mA** | |

The simulations take 22 mA / 15 mA and 90 mA / 83 mA, which bound the table.

- With every jack shorted P12A is 11.03 V and N12A −11.07 V; at the lowest bus
  the simulation covers, 10.1 V `[sim rails-worst]`. The mods need 10 V plus the
  op-amp's output headroom, and a board with all six jacks shorted is not
  playing.
- R-FILT-P12 then dissipates 38 mW of the 125 mW an 0805 is rated for
  `[sim rails-worst]`.

## AVDD

The DAC needs `VDD ≥ 2 × VREF` to give a 0–5 V output from its 2.5 V reference
`[ds TI-DAC80508.pdf p.6]`, and it may not exceed 5.5 V. The reference's maximum
is 2.505 V `[ds TI-DAC80508.pdf p.9]`, so the window is 5.01 V to 5.5 V and a
5.0 V rail is under it. AVDD is set in the middle.

- Set point. `VOUT = VFB × (1 + R-FB-TOP/R-FB-BOT) = 1.185 × 4.4 = 5.214 V`
  `[calc]`, VFB 1.185 V `[ds TI-TPS7A49.pdf p.6]`.
- Tolerance. The regulator's overall accuracy is ±2.5 % over line, load and
  temperature `[ds TI-TPS7A49.pdf p.6]`; the 0.1 % resistors move the ratio by
  ±0.15 % `[calc: 2 × 0.1 % × 3.4/4.4]`. AVDD is 5.076 V to 5.352 V across all
  corners `[sim avdd]` — 66 mV over the floor, 148 mV under the ceiling.
  Centred instead on the internal reference's 1.188 V typical
  `[ds TI-TPS7A49.pdf p.6]` the same stack is 5.089 V to 5.366 V
  `[calc: 1.188 × 4.4 × (1 ± 0.025) × (1 ± 0.0015)]`: inside the window either
  way. The accuracy figure holds from 1 mA of load; the DAC and the divider draw
  over 5 mA.
- Divider current 1.185 V / 10 kΩ = 119 µA `[calc]`, against a 5 µA minimum
  `[ds TI-TPS7A49.pdf p.14]`.
- Noise. C-NR and C-FF are both at the datasheet's 10 nF maximum
  `[ds TI-TPS7A49.pdf p.5]`; with them the part is characterised at
  21 µV RMS for a 5 V output `[ds TI-TPS7A49.pdf p.6]`. The DAC's outputs are
  referred to its reference, not to AVDD, so this is margin.
- Soft start. `1.4 ms/nF × 10 nF = 14 ms` `[ds TI-TPS7A49.pdf p.12]`. AVDD
  therefore spends 7.5 ms between the DAC's reset release and `2 × VREF`
  `[sim avdd]`. What the DAC does in that window is on `module/dac`, *Power-on*.
- EN is tied to IN. The regulator has nothing to wait for: the op-amp rails and
  AVDD come up together, and the DAC's outputs are defined from its own reset.
- Capacitors. Input and output are 10 µF against a 2.2 µF minimum
  `[ds TI-TPS7A49.pdf p.5]`; the input capacitor is C-BULK-P12A-2, placed at
  pin 8.
- Dissipation. `(11.4 − 5.2) V × 6 mA = 37 mW` `[sim avdd]`, 2.4 °C of rise at
  63.4 °C/W `[ds TI-TPS7A49.pdf p.6]`.
- Headroom. The dropout is 0.6 V at 25 times this load
  `[ds TI-TPS7A49.pdf p.6]`; P12A can fall to 6 V before AVDD moves.

## VIO

The DAC's logic supply is the 3.3 V that the SPI receiver's outputs swing to, so
its thresholds track the signals it reads. It crosses J-LINK next to those
signals. R-VIO and C-VIO keep what the connector picks up out of the DAC:
`1/(2π × 100 Ω × 100 nF) = 16 kHz` `[calc]`. VIO draws 3 µA at most with
the bus static `[ds TI-DAC80508.pdf p.9]`, 0.3 mV across R-VIO.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `P12` | in | `module/rail-entry` | — | +12 V after the module's protection, at J-LINK |
| `N12` | in | `module/rail-entry` | — | −12 V, likewise |
| `3V3` | in | `module/rail-entry` | — | logic 3.3 V; this circuit takes microamps from it |
| `GND` | ref | `module/rail-entry` | — | one plane on the CV board |
| `P12A` | out | `module/pitch-out`, `module/mod-out`, `module/breath-receive`, `module/breath-shape` | `cv-board-current` | filtered +12 V for every op-amp on the board |
| `N12A` | out | the same | `cv-board-current` | filtered −12 V |
| `AVDD` | out | `module/dac` | `avdd-rail` | DAC analog supply only; nothing else may load it |
| `VIO` | out | `module/dac` | — | DAC logic supply |

## Layout

- R-FILT-P12 and R-FILT-N12 at J-LINK's pins, each with its first bulk capacitor
  directly behind it. Everything on the board takes its rails from the capacitor
  side.
- C-BULK-P12A-2 at U-REG-AVDD pin 8, C-REG-OUT at pin 1, both returning to the
  regulator's pad ground.
- R-FB-TOP, R-FB-BOT, C-FF and C-NR against pins 2 and 6, on the side away from
  J-LINK. R-FB-BOT and C-NR return to pin 4.
- Pin 7 (DNC): a pad and nothing else.
- U-REG-AVDD within 15 mm of U-DAC, AVDD as a short wide trace over ground.
- R-VIO and C-VIO at U-DAC pin 16, not at J-LINK.

## Open

- **What P12 and N12 are at J-LINK.** The simulations assume ±11.5 V behind
  0.5 Ω. `module/rail-entry` decides it; if it is under 10.9 V at the low-bus
  corner, the mods' full-scale headroom on `module/mod-out` is what to recheck.
- **The 10 µF capacitor's value at 11.5 V.** Taken as half from memory. The
  part's DC-bias curve decides it, and only moves the filter corner.
- **The breath circuits' draw.** The table's two allowances are replaced by the
  figures on `module/breath-receive` and `module/breath-shape` when those pages
  state them.
- **The regulator is modelled as its equations**, not as TI's device model: set
  point, dropout and soft-start slope. Its loop stability with 10 µF of ceramic
  rests on the datasheet's ≥ 2.2 µF statement; the first board's AVDD on a scope
  at power-on decides it.
