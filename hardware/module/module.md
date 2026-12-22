# Interface module — board page

The 10HP Eurorack module. It takes ±12 V from the rack, makes the isolated
supply the instrument runs on, receives the instrument's SPI and breath
signal over the umbilical, and puts six voltages on six jacks.

This page is a board page: it says which board carries what and points at
the circuits. **The circuits own their own values** — nothing here restates
one. The design is the one [ADR 0032](../../docs/decisions/0032-the-module-designed-again.md)
records: the owner had the module designed again on 2026-12-21, keeping the
front panel and nothing behind it.

## Two boards, split by job

| Board | BOM row | Carries |
|---|---|---|
| `module-cv` | `PCB-MODULE-CV` | The six jacks, the three pots, and every signal circuit. An output is made beside its jack; nothing analog crosses a connector on its way out |
| `module-power` | `PCB-MODULE-PWR` | The etherCON, the Eurorack power header, and everything that switches or carries the cable |

Both are four layers (ADR 0032). **Neither board exists yet**: the KiCad
projects, the placement and the copper follow under #61, and the stack's
dimensions are the module CAD's (`config/module.yaml`,
`mechanical/module/README.md`). Each circuit's KiCad sheet is its source
(ADR 0019) once it has one; until then its `netlist.yaml` is hand-written
and each page says so.

### The CV board

| Directory | What it is |
|---|---|
| [`cv-supply/`](cv-supply/cv-supply.md) | The board's own rails: the filtered ±12 V and the DAC's supply (`avdd-rail`, `cv-board-current`) |
| [`dac/`](dac/dac.md) | The converter and what each channel is (`dac-channel-map`) |
| [`pitch-out/`](pitch-out/pitch-out.md) | The pitch jack (`pitch-transfer`, `pitch-cents-budget`, `pitch-cap-load-limit`) |
| [`mod-out/`](mod-out/mod-out.md) | The four mod jacks (`mod-transfer`, `mod-jack-range`) |
| [`breath-receive/`](breath-receive/breath-receive.md) | The module's end of the breath link: the receiver, its zero from the DAC, and the bandwidth switch on the board (`breath-link-cmrr`, `breath-link-gain`, `breath-zero-margin`, `breath-bw-corners`) |
| [`breath-shape/`](breath-shape/breath-shape.md) | GAIN, CURVE and OFFSET, and the breath jack (`breath-gain-range`, `breath-jack-range`, `breath-chain-bw`, `breath-jack-noise`) |

### The power board

| Directory | What it is |
|---|---|
| [`rail-entry/`](rail-entry/rail-entry.md) | Rack ±12 V in, protected, and what the module takes from the rack (`rack-draw`, `module-rail-window`, `converter-input`) |
| [`instrument-supply/`](instrument-supply/instrument-supply.md) | The isolated 12 V for the instrument, its filters, and the panel toggle (`iso-supply`, `toggle-function`, `fuse-reset-time`) |
| [`umbilical-switch/`](umbilical-switch/umbilical-switch.md) | The electronic fuse on the umbilical's supply, the one tie between the two grounds, and the panel LED (`umbilical-fuse-limit`, `ground-tie`, `panel-led-current`) |
| [`spi-receive/`](spi-receive/spi-receive.md) | The module's end of the SPI link (`spi-receive-margin`, `spi-frame-contract`) |

### The panel

[`panel/`](panel/panel.md): the panel's geometry and what is mounted in it
(ADR 0024's panel-face points, ADR 0026). The jacks and pots are soldered to
the CV board; the etherCON to the power board; the toggle and the LED are in
the panel on their own nuts and wired to the power board.

## J-LINK — the one connection between the boards

`J-LINK` is a 2 × 6 pin header **soldered through both boards**: no mated
contacts, pin *k* on one board is pin *k* on the other, and
`tools/kicad.py check` holds both boards' sheets to that. This table is the
allocation's home. The layout may re-order it once, here, before either
board is routed (#61); after that it is frozen.

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | `SCLK_B` | 2 | `GND` |
| 3 | `MOSI_B` | 4 | `CS_B` |
| 5 | `3V3` | 6 | `GND` |
| 7 | `P12` | 8 | `N12` |
| 9 | `GND` | 10 | `GND` |
| 11 | `BREATH_SENSE` | 12 | `AGND_SENSE` |

What crosses, and who owns each net, is in `hardware/nets.yaml`: the three
buffered SPI lines and the logic supply from `spi-receive`, the protected
rails from `rail-entry`, and the breath pair, which passes through the power
board from the etherCON to `breath-receive` without touching anything there.

**One ground.** The module has one ground net, `GND`, on a solid plane on
each board, partitioned by where parts are placed and not by cuts. The only
other return is the isolated side's, tied at one point (`ground-tie`).

The instrument's half of the breath chain and of the SPI path are **not
here**. They cross a board boundary and live in
[`hardware/interfaces/`](../interfaces/README.md).

## Still open at board level

- **Both boards**: sheets, placement shown to the owner, then copper
  (ADR 0030, ADR 0032 point 14; #61).
- **The module CAD** is rebuilt for two boards under the same issue; the
  panel's cut file and print (`mechanical/module/export/`,
  `mechanical/module/art/`, ADR 0026) are the kept panel's and do not move.
  Nothing has been cut yet.
- **No trimmers.** Every residual error is taken out by the firmware's
  calibration table (`firmware/README.md`), so commissioning needs a meter
  and no screwdriver.
- **The bus +5 V is not used**; the module keeps the 16-pin header
  (ADR 0023).
- ADR 0032's *Open* list holds what is unmeasured or undecided.
