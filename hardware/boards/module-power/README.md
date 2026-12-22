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

> **Status: schematic only. Layout not started (#61).** There is no
> `.kicad_pcb` and no `layout.yaml`; the outline, the stack-up's rules and
> every placement are the layout's to decide. `module-power.kicad_pro`
> carries no net classes yet.

| File | What it is |
|---|---|
| `module-power.kicad_sch` | **Source.** The root sheet: the four circuit sheets placed once each, `J1`, `J2`, `H1`, `H2` |
| `../../module/<circuit>/<circuit>.kicad_sch` | **Source**, each circuit's own sheet; this project gives its parts their board references (`R1`, `C1`, …) |
| `module-power.kicad_pro`, `fp-lib-table`, `sym-lib-table` | The project, and the `woody` libraries (`hardware/lib/README.md`) |
| `board-netlist.yaml` | Exported (`python3 tools/kicad.py export hardware/boards/module-power`) |
| `*.sch.png` | Renders, one per sheet, recorded in `hardware/SHEETS.csv` |

## What is checked

`python3 tools/kicad.py check`: the export is current, ERC has no error, the
renders are current, `J1` follows `interfaces/spi-link`, and `J2` agrees with
the CV board's `J-LINK` pin for pin — which fails until `module-cv` exists.
ERC's two `multiple_net_names` warnings are the two pairs of names above.

## Open, and what decides each

| Item | Decided by |
|---|---|
| `J-LINK`'s order code (its BOM row is `open`: the lead style) | the gap between the two boards, which is the module CAD's (#61) |
| `U-ISO` (THL 15-2412WI) is hand-fitted: the board house's library listed none in stock on 2026-12-22 | ordering; a distributor's stock |
| The NE8FAV's footprint | the first board, with the connector pushed into it before soldering (`../umb-adapter/README.md`, *Open*) |
