# Module power board — `module-power`

The rear one of the Eurorack module's two boards (ADR 0032): behind the CV
board, at the depth the etherCON fixes. It carries everything between the
rack's power header and the umbilical, and the SPI receiver:

| Sheet | Circuit | What it is here |
|---|---|---|
| `rail-entry` | [`module/rail-entry`](../../module/rail-entry/rail-entry.md) | `J-PWR-EURO`, the three fused and diode-protected branches, the 3V3 regulator |
| `instrument-supply` | [`module/instrument-supply`](../../module/instrument-supply/instrument-supply.md) | the input filter, the isolated converter `U-ISO`, the power toggle's two wire pads and its switching, the output reservoir |
| `umbilical-switch` | [`module/umbilical-switch`](../../module/umbilical-switch/umbilical-switch.md) | the electronic fuse, the panel LED's header, the clamps at the etherCON, and `NT-ISO`, the one tie between `ISO_RTN` and `GND` |
| `spi-receive` | [`module/spi-receive`](../../module/spi-receive/spi-receive.md) | the clamp, pulls, filter and Schmitt buffer between the etherCON and `J-LINK` |

On the root sheet, and in no circuit:

- **`J1`, `J-UMBILICAL`** — the NE8FAV, soldered into this board. Which
  conductor is on which contact is `hardware/interfaces/spi-link`'s (its
  `J-UMB-MOD`); it is not restated here, and `tools/kicad.py check` holds `J1`
  to that sheet pin by pin. Two of the umbilical's names are other nets'
  names on this board — `PWR_GND` is `ISO_RTN` and `DIG_GND` is `GND` — which
  `umbilical-switch`'s ports say and the check's `UMBILICAL_ALIAS` follows.
  The G (shield) tab is on no net.
- **`J2`, `J-LINK`** — the 2 × 6 header soldered through this board and the
  CV board, the only connection between them. Pin *k* is one conductor on
  both, so both sheets net it the same (`tools/kicad.py check`, *through*).
  The allocation's home is [`module.md`](../../module/module.md), *J-LINK*.
  This board's symbol is the one that is bought (`Assembly` = `hand`).
- **`BREATH_SENSE`, `AGND_SENSE`** — from the etherCON straight to `J-LINK`,
  touching nothing on this board; the receiver is `module/breath-receive`, on
  the CV board.
- **`H1`, `H2`** — the two low M3 holes that screw to
  `MECH-PANEL-STANDOFF-MOD`. Plated pads on no net.

Off the board, drawn on the sheets as stand-ins with no footprint:
`SW-POWER` (the panel toggle, two wires to `W-SW-A` and `W-SW-B`) and
`LED-PANEL` (on its lead, plugged into `J-LED-PANEL`).

> **Status: laid out, revision A (#61).** `python3 tools/pcb.py check
> hardware/boards/module-power` passes: KiCad's DRC with schematic parity,
> nothing unrouted, the module CAD's fixed parts and height rooms, the joints,
> the planes and the isolation barrier. Not yet ordered; *Open* below says
> what stands between this and an order.

| File | What it is |
|---|---|
| `module-power.kicad_sch` | **Source.** The root sheet: the four circuit sheets placed once each, `J1`, `J2`, `H1`, `H2` |
| `../../module/<circuit>/<circuit>.kicad_sch` | **Source**, each circuit's own sheet; this project gives its parts their board references (`R1`, `C1`, …) |
| `module-power.kicad_pro`, `fp-lib-table`, `sym-lib-table` | The project, and the `woody` libraries (`hardware/lib/README.md`) |
| `module_power_layout.py` | **Source of the first board.** Places every part and writes out every track and via by hand, with the reason for each (ADR 0030); no router. Re-running it rebuilds the board from nothing |
| `layout.yaml` | The rules, the board house's limits, the stack, the planes and islands, the isolation barrier, the net classes, the silkscreen's words |
| `module-power.kicad_pcb` | **The board.** Written by the script; the source once it is edited in KiCad |
| `module-power.kicad_dru` | KiCad's own rule for the barrier on the two plane layers |
| `*.pcb-*.png`, `fab/` | Exported (`python3 tools/pcb.py render hardware/boards/module-power`), recorded in `hardware/SHEETS.csv` |
| `board-netlist.yaml` | Exported (`python3 tools/kicad.py export hardware/boards/module-power`) |
| `*.sch.png` | Renders, one per sheet, recorded in `hardware/SHEETS.csv` |

## The layout

Four layers, the board house's standard stack (`layout.yaml` `stackup:`). The
outline, the etherCON, `J-LINK`, the rack header, the LED header, the two
wire pads, `U-ISO` and the two standoff holes stand where the module CAD puts
them (`mechanical/module/export/`); everything else is the script's.

| Layer | What is on it |
|---|---|
| `F.Cu`, the front, toward the panel | The lines that must cross under `U-ISO`'s body or past the etherCON: `ISO_12V` from the converter to the fuse, the converter's feed pair, the toggle's two lines, the breath pair, `NT-ISO`. Six parts: `C8`, `C9`, `C10`, `C11`, `R2` and the tie |
| `In1.Cu`, `In2.Cu` | Return planes, both cut into the same three regions: `GND`, an `ISO_RTN` island under the fuse and the etherCON's supply side, an `ISO_INN` island under the converter's input filter. Bare under `U-ISO` between its pin rows |
| `B.Cu`, the rear | Every other part, and most of the copper: the rail entry top right, the SPI chain in a column between `U-ISO` and the rack header, the fuse bottom left |

**In2 is a second return plane, not a power layer.** The rails here are three
short runs to `J-LINK`; they are tracks at their net class's width, and both
inner layers give the SPI and breath lines an unbroken return.

**The barrier.** `ISO_RTN` and `GND` meet at `NT-ISO` and nowhere else. On
every layer the instrument's side keeps `layout.yaml` `isolation:` `gap` from
the rack's side, except at `C9` (`C-ISO-Y`, which bridges it by design) and
inside the one disc at the etherCON's contacts, where one cable carries both
sides at the connector's own pitch. `tools/pcb_module.py` `check_isolation`
measures it on the filled board; `module-power.kicad_dru` holds the planes to
it in KiCad as well. The silkscreen draws it as a dashed line where there is
room for one.

**Rules.** `layout.yaml` `rules:` and `fab:`, the latter read off the board
house's published limits on the date it gives; `net_classes:` for the supply
widths and the arithmetic behind them.

### What is soldered by hand, and in what order

`fab/module-power-hand-assembly.csv` is the list: `J1` (the etherCON), `J2`
(`J-LINK`), `J3` (the rack header), `J4` (the LED header), `U2` (`U-ISO`), and
the toggle's two wires into `TP1` and `TP2`.

1. **`U-ISO` before the etherCON.** Its pin 3 is soldered on the front face
   1.8 mm above the NE8FAV's body; with the connector fitted an iron does
   not reach it squarely.
2. The rack header and the LED header.
3. The etherCON, pushed home before soldering.
4. `J-LINK` last, through both boards with the standoffs fitted.

The board house places both faces: 48 parts on the rear, five on the front
(`C8`, `C9`, `C10`, `C11`, `R2`).

### Where the layout departs from a circuit page's *Layout* section

- **`C-ISO-Y` (`C9`)** is on the front face under `U-ISO`'s body, about 9 mm
  of track from pin 5 and longer to pin 1. The page asks under 5 mm each; the
  two pins are 20 mm apart and nothing may be routed on the rear under the
  converter, so one capacitor cannot be within 5 mm of both.
- **`C-ISO-OUTC` (`C10`)** is about 6 mm from pin 3, on the front, because
  the NE8FAV's courtyard takes the ground nearer.
- **The three PTCs** do not have 3 mm of bare board round them; the rail
  entry is 10 mm wide.
- **`R-SPI-PD` and the pulls** stand at the receiver's columns, after the
  clamp and not beside it.
- **The breath pair's guard** is a ground track each side over most of its
  run, not all of it: where the rails cross it on the rear it relies on the
  two planes.

### Not on the silkscreen

For want of room the references of `C17`, `C18`, `D2`, `F2`, `R3`, `R11`,
`R13`, `R18` and `R19` are on the fab layer only. `python3 tools/pcb_silk.py
hardware/boards/module-power --audit` lists what is printed.

## What is checked

`python3 tools/kicad.py check`: the export is current, ERC has no error, the
renders are current, `J1` follows `interfaces/spi-link`, `J2` agrees with
the CV board's `J-LINK` pin for pin, and `tools/pcb.py check` passes on the
board. ERC's two `multiple_net_names` warnings are the two pairs of names
above.

## Open, and what decides each

| Item | Decided by |
|---|---|
| `J-LINK`'s order code (its BOM row is `open`: the lead style) | the gap between the two boards, which is the module CAD's (#61) |
| `U-ISO` (THL 15-2412WI) is hand-fitted: the board house's library listed none in stock on 2026-12-22 | ordering; a distributor's stock |
| The NE8FAV's footprint | the first board, with the connector pushed into it before soldering (`../umb-adapter/README.md`, *Open*) |
| Thermal relief on the plane and pour connections: every pad joins its plane solid (`tools/pcb_main.py` `copper_zone`) | the first hand-soldered board: whether `J-LINK`'s and the headers' ground pins take solder |
| JLC rotation offsets for 32 unpolarised chip passives (`python3 tools/pcb.py render` names them; every polarised part has one) | the board house's placement preview at order, or a banked footprint for each (`hardware/lib/jlc-rotation.csv`) |
| Solder mask colour (`layout.yaml` `fab:` carries the board house's default) | the owner |
| `ISO_RTN` passes between the etherCON's contacts 2 and 4 on a 0.9 mm neck, and `U-FUSE`'s `IN` and `OUT` pins each on their own 0.3 mm stub into wide copper | a thermal look at the first board at the fuse's limit |
