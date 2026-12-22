# DAC — DAC80508M, its reference, and the frames that drive it

One eight-channel 16-bit DAC with its own 2.5 V reference makes every voltage
the firmware sets: pitch, four mods, the breath zero and the mods' offset.
This page owns the part, its channel map, the code-to-voltage equations and the
contract the firmware writes to.

Provenance marks: `[ds FILE p.N]` is a banked datasheet page, `[calc]` shows its
arithmetic, `[sim NAME]` is a simulation in `sim/sims.yaml`.

```
                       [U-DAC DAC80508MRTER]
 AVDD ──┬─────────┬──── 7 VDD          REF 1 ──┬──────────── VREF
 [C-DEC-AVDD 100nF] [C-BULK-AVDD 1uF]          [C-REF 220nF]
        │         │                            │
       GND       GND                          GND
 VIO ────────────────── 16 VIO        OUT0 2 ────── DAC_PITCH
 (C-VIO is at this pin; module/cv-supply)
                                      OUT1 3 ────── DAC_MOD1
 CS_B ───────────────── 12 CS         OUT2 4 ────── DAC_MOD2
 SCLK_B ─────────────── 13 SCLK       OUT3 5 ────── DAC_MOD3
 MOSI_B ─────────────── 14 SDI        OUT4 8 ────── DAC_MOD4
            (no copper) 15 SDO        OUT5 9 ────── DAC_ZERO
                                      OUT6 10 ───── DAC_MODREF
 GND ────────────────── 6 GND, PAD    OUT7 11  (no copper)
```

## The part

`DAC80508MRTER`: WQFN-16, 3 × 3 mm `[ds TI-DAC80508.pdf p.5]`. The suffix
letters decide what the module does before firmware speaks:

- **M** resets every output to midscale with the output gain at 2
  `[ds TI-DAC80508.pdf p.21]`. Midscale is the code at which a mod jack is at
  0 V (below), so the mods are at rest from reset with no write.
- This package has no RESET, LDAC or CLR pin. Reset is the power-on reset or
  the soft-reset frame; outputs update on the rising edge of CS.
- Pin 15 is SDO. Nothing reads it and it is left open: the link is one-way.

## Channel map

| Output | Pin | Net | Drives | Reset state |
|---|---|---|---|---|
| OUT0 | 2 | `DAC_PITCH` | `module/pitch-out` | 2.5 V |
| OUT1 | 3 | `DAC_MOD1` | `module/mod-out` | 2.5 V |
| OUT2 | 4 | `DAC_MOD2` | `module/mod-out` | 2.5 V |
| OUT3 | 5 | `DAC_MOD3` | `module/mod-out` | 2.5 V |
| OUT4 | 8 | `DAC_MOD4` | `module/mod-out` | 2.5 V |
| OUT5 | 9 | `DAC_ZERO` | `module/breath-receive` | 2.5 V |
| OUT6 | 10 | `DAC_MODREF` | `module/mod-out`, the offset all four mods subtract from | 2.5 V |
| OUT7 | 11 | — | nothing; powered down by the CONFIG write | 2.5 V until then |

REF and OUT0–OUT2 are pins 1–4 on one edge, OUT5–OUT7 share an edge with CS,
and the other logic pins have an edge of their own: the analog outputs leave on
three edges and the SPI lines on the fourth corner.

## Code to voltage

With the gain at 2 and the reference undivided, every output is
`V(OUTn) = 2 × VREF × C/65536`, `VREF` = 2.5 V: 0 to 5 V, 76.3 µV per code
`[ds TI-DAC80508.pdf p.21]` `[calc: 5 V / 65536]`.

- **Pitch** (`module/pitch-out` owns the stage):
  `PITCH_OUT = 2 × V(OUT0) − VREF = VREF × (4 × C0/65536 − 1)`. That is
  6553.6 codes per volt and 546.13 codes per semitone `[calc: 65536/10, /12]`:
  0 V at 16384, −2 V at 3277, +7 V at 62259. These are the ideal codes; the
  firmware plays from the calibration table, not from this line.
- **Mods** (`module/mod-out` owns the stage):
  `MODn_OUT = 4 × (V(OUT6) − V(OUTn))` at the amplifier's output, which is
  `20 V × (C6 − Cn)/65536`. With OUT6 at 0x8000: +10 V at Cn = 0, 0 V at
  0x8000, −10 V at 0xFFFF, 305 µV per code. A larger code is a lower voltage.
- **Breath zero**: `DAC_ZERO = 5 V × C5/65536`. What the breath receiver does
  with it is on `module/breath-receive`.

## Frames

A frame is 24 bits, MSB first, CS low throughout
`[ds TI-DAC80508.pdf p.25]`:

```
 bit 23     22..20    19..16      15..0
 R/W = 0    0 0 0     A[3:0]      D[15:0]
```

- SDI is latched on the **falling** edge of SCLK; the frame takes effect on the
  **rising** edge of CS. In SPI terms: mode 1 (clock idles low, sample on the
  trailing edge).
- A frame with fewer than 24 clocks is ignored; with more, the first 24 count.
  A CS pulse carrying noise instead of clocks therefore does nothing.
- Addresses: 0x8 + n is the code of OUTn (0x8 to 0xF); 0x2 SYNC, 0x3 CONFIG,
  0x4 GAIN, 0x5 TRIGGER `[ds TI-DAC80508.pdf p.30]`.

Timing at VIO = 3.3 V `[ds TI-DAC80508.pdf p.28]`:

| Quantity | Limit |
|---|---|
| SCLK frequency | ≤ 50 MHz |
| SCLK high, SCLK low | ≥ 9 ns each |
| SDI setup before the falling edge / hold after | ≥ 5 ns / ≥ 10 ns |
| CS low before the first falling edge | ≥ 13 ns |
| Last falling edge before CS rises | ≥ 10 ns |
| CS high between frames | ≥ 15 ns |
| Between updates of one output | ≥ 1 µs |
| Supply valid to first frame | ≥ 250 µs |

The link's rate is `module/spi-receive`'s to state; every limit here is two
orders past anything a 2 m cable carries.

### Start-up writes

After AVDD has been up for the last row of the table, in this order:

| # | Bytes | Register | Why |
|---|---|---|---|
| 1 | `0x04 0x00 0xFF` | GAIN: reference undivided, every output ×2 | **Required.** The M part's reset already means this, but the datasheet's register table and its text disagree on the divider bit's reset value (Open). The write makes the transfer above true whichever is right. |
| 2 | `0x03 0x02 0x80` | CONFIG: SDO off, OUT7 powered down | SDO is unconnected; an unused output need not run. The reference stays on (bit 8 = 0). |
| 3 | `0x0E 0x80 0x00` | OUT6 = midscale | The mods' offset. Already there from reset; written so that it is the firmware's value and not an accident. |
| 4… | `0x08`–`0x0D` + code | OUT0–OUT5 | The first real values. |

SYNC is left at reset (every output updates on its own frame's CS edge).
Soft reset, if ever wanted, is `0x05 0x00 0x0A`.

**Refresh.** The link is one-way, so the firmware cannot learn that the DAC has
been reset by a supply dip. It sends writes 1–3 again at a slow fixed rate —
once a second is ample — and every output it holds steady at least that often.
A reset part is then wrong for at most that long.

## Power-on

What each jack does between the rails arriving and the first frame, in the
order the DAC passes through its states `[sim power-on]`:

| State | DAC outputs | Pitch jack | Mod jacks | DAC_ZERO |
|---|---|---|---|---|
| AVDD below the reset threshold (2.2 V `[ds TI-DAC80508.pdf p.24]`) | high-impedance, at 0 V | 0 V | 0 V | 0 V |
| Running, AVDD below `2 × VREF`: **reference alarm**, every output forced to 0 V with the reference up `[ds TI-DAC80508.pdf p.23]` | 0 V | −2.5 V | 0 V | 0 V |
| AVDD in regulation, no frame yet | 2.5 V | **+2.5 V** | 0 V | 2.5 V |
| After the start-up writes | as written | as written | as written | as written |

- The alarm state lasts about 7.5 ms on every power-on, set by the regulator's
  soft start (`module/cv-supply`, *AVDD*). It returns whenever AVDD dips under
  `2 × VREF`.
- **The pitch jack rests at +2.5 V until the first write.** Nothing in hardware
  makes it 0 V; a patched oscillator sounds a note 2.5 octaves up for as long as
  the instrument takes to boot. With no instrument connected it stays there.
  Whether the breath path keeps a VCA closed for that time is
  `module/breath-shape`'s to say.
- **The mods are at 0 V in every row**, because both terms of the mod equation
  are DAC outputs and move together. The step between rows is common to both
  and cancels in time as well as in level: 0.2 mV at the nominal, 0.14 V at the
  worst capacitor and resistor corner `[sim power-on]`. With the offset taken
  from the buffered reference instead, the alarm row is +9.9 V on all four mod
  jacks `[sim power-on, mod_alt_b]` — which is why OUT6 is spent on it.

## Decoupling and reference

- C-REF 220 nF. The reference pin needs at least 150 nF for stability when the
  internal reference is used `[ds TI-DAC80508.pdf p.23]`; 220 nF at −10 % and
  under 2.5 V of bias is still over it.
- C-DEC-AVDD 100 nF and C-BULK-AVDD 1 µF at pin 7
  `[ds TI-DAC80508.pdf p.40]`. C-VIO at pin 16 belongs to `module/cv-supply`.
- No series resistors and no pull resistors at the logic pins. The pins are
  2 pF `[ds TI-DAC80508.pdf p.9]` on a few centimetres of trace driven by
  `module/spi-receive`, which owns the edge rate and the idle levels. An idle
  low on CS_B with SCLK_B still is harmless: no clocks, no frame.

## Loads

| Output | Load | Current |
|---|---|---|
| OUT0 | R-AA-PITCH into an op-amp input | nanoamps at DC |
| OUT1–OUT4 | 30 kΩ to a 2.0 V virtual ground | −67 µA to +100 µA `[sim range]` in `module/mod-out` |
| OUT5 | `module/breath-receive` | that page |
| OUT6 | 150 kΩ to GND | 16.7 µA `[calc: 2.5 V / 150 kΩ]` |
| REF | 1 kΩ + 1 µF into an op-amp input | 4.4 nA `[sim power-on]` |

All far inside the output's rated load `[ds TI-DAC80508.pdf p.8]`. The
reference pin is not a supply: only the VREF buffer on `module/pitch-out`
touches it.

## Interfaces

| Node | Dir | Peer | Figure | Note |
|---|---|---|---|---|
| `AVDD` | in | `module/cv-supply` | `avdd-rail` | must be ≥ `2 × VREF` or every output goes to 0 V |
| `VIO` | in | `module/cv-supply` | — | sets the logic thresholds |
| `GND` | ref | `module/cv-supply` | — | pin 6 and the thermal pad |
| `SCLK_B` | in | `module/spi-receive` | — | mode 1 clock |
| `MOSI_B` | in | `module/spi-receive` | — | to SDI |
| `CS_B` | in | `module/spi-receive` | — | active low; its rising edge executes the frame |
| `VREF` | out | `module/pitch-out` | — | 2.5 V reference; one high-impedance load only |
| `DAC_PITCH` | out | `module/pitch-out` | `dac-channel-map` | OUT0 |
| `DAC_MOD1`…`DAC_MOD4` | out | `module/mod-out` | `dac-channel-map` | OUT1–OUT4 |
| `DAC_MODREF` | out | `module/mod-out` | `dac-channel-map` | OUT6, held at midscale |
| `DAC_ZERO` | out | `module/breath-receive` | `dac-channel-map` | OUT5 |

## Layout

- C-REF against pin 1, returning to the thermal-pad ground by the shortest path
  the package allows. C-DEC-AVDD against pin 7.
- The thermal pad is the ground connection: vias in it to the plane.
- SCLK_B, MOSI_B and CS_B enter at the pin 12–14 corner and stay away from pins
  1–5; nothing digital runs under the package or beside the REF trace.
- OUT0's trace to R-AA-PITCH is short and guarded by ground on both sides; the
  REF trace to R-VREF-IN likewise.
- Pins 11 and 15: pads only.

## Open

- **The divider bit's reset value.** The register table gives it as part-
  dependent and the text gives the M part's reset as undivided, gain 2
  `[ds TI-DAC80508.pdf p.21, p.34]`. Start-up write 1 removes the question for a
  running system. For the *Power-on* table it is decided by one measurement on
  the first board, OUT0 with no instrument connected: 2.5 V means undivided, as
  the table assumes; 1.25 V means the divider is on at reset, and then the pitch
  jack rests at 0 V and DAC_ZERO at 1.25 V until the first write. The mods are
  at 0 V either way.
- **How far AVDD must fall for the reference alarm.** The datasheet states the
  condition, not a threshold with tolerance. The first board decides it: ramp
  AVDD and note where the outputs drop. It bounds how small a supply dip resets
  the outputs to 0 V.
- **The DAC is modelled as its states**, not as a device model: reset
  thresholds, the alarm, the midscale code, a 25 mV step glitch
  `[ds TI-DAC80508.pdf p.8]`. `sim/README.md` says what that leaves out.
- **Supply.** LCSC lists the part as one reel line; a second source is TI
  direct. Decided at ordering.
