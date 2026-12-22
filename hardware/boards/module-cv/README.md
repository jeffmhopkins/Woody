# Module CV board — `module-cv`

The Eurorack module's signal board (`PCB-MODULE-CV`, ADR 0032): the six jacks,
the three pots, the DAC and every analog stage between them, and the breath
bandwidth switch on its rear face. Each output is made beside its own jack.
It carries no connector to the outside but `J-LINK`, the header soldered
through it and the power board (`hardware/boards/module-power`).

> **Status: schematic only. Layout not started (#61).** There is no
> `module-cv.kicad_pcb` and no `layout.yaml` yet; the root sheet's ERC is
> clean and `board-netlist.yaml` is exported from it.

| File | What it is |
|---|---|
| `module-cv.kicad_sch` | **Source.** The root sheet: the six circuit sheets once each, and `J7` (`J-LINK`) |
| `module-cv.kicad_pro`, `fp-lib-table`, `sym-lib-table` | The KiCad project and its two library tables (`hardware/lib`) |
| `board-netlist.yaml` | Exported (`python3 tools/kicad.py export hardware/boards/module-cv`): the flattened netlist, every part under its reference on this board |
| `*.sch.png` | Renders (`python3 tools/kicad.py render hardware/boards/module-cv`), one per page, recorded in `hardware/SHEETS.csv` |

## What it carries

| Page | Circuit sheet (the source of that circuit) |
|---|---|
| 2 | `hardware/module/cv-supply` — the filtered ±12 V, the DAC's AVDD and VIO |
| 3 | `hardware/module/dac` — the DAC80508 |
| 4 | `hardware/module/pitch-out` — the pitch output, its jack, and the reference follower |
| 5 | `hardware/module/mod-out` — MOD 1–4 and their jacks |
| 6 | `hardware/module/breath-receive` — the differential receiver and `SW-BW` |
| 7 | `hardware/module/breath-shape` — GAIN, CURVE, OFFSET, the breath output and its jack |

The jacks and the pots belong to their circuits and are on those sheets. The
only board-level part is `J-LINK`, and **this board's instance buys nothing**
(`Assembly` = `none`): the power board's sheet carries the bought header
(`hardware/module/bom.csv`, `J-LINK`). The board has no mounting holes: it
hangs on its jacks' and pots' nuts (`mechanical/module/README.md`).

## J-LINK

The allocation's home is `hardware/module/module.md`, *J-LINK*; the root
sheet labels each pin of `J7` with that table's net and
`python3 tools/kicad.py check` holds pin *k* here to pin *k* on the power
board.

## How the sheets are wired

Every sheet pin on the root carries a label with the port's own name, and
equal labels are one net, so no wire crosses the page. `P12`, `N12`, `3V3`
and `GND` arrive over `J-LINK`; `cv-supply` makes `P12A`, `N12A`, `AVDD` and
`VIO` from them and every other circuit takes its rails from there. Inside a
circuit sheet a rail is drawn with a power symbol whose value is the net's
name, and its port is one hierarchical label wired to that symbol. The
`PWR_FLAG`s are on the root only, one per rail that reaches a supply pin
through a resistor: a second flag on the same net is an ERC error.

A spare pin that keeps a name of its own (a jack's tip-normal contact, the
regulator's DNC, the switch's open throw) has a label and a no-connect flag.

## Reference designators

The sheets show a part under its circuit's name when opened alone
(`R-FILT-P12`) and under its reference on this board when opened through the
project (`R1`). Every part's `Row` field names its BOM row either way; `board-netlist.yaml`
gives each board reference its row (`of:`) and its sheet, and the map from
circuit name to board reference is in
`docs/log/2026-12-21-module-redesign/handoff-sheets-cv.md`.

## Open, and what decides each

| Item | Decided by |
|---|---|
| Layout: placement, the four-layer stack, copper | #61, from the module CAD's exports (`mechanical/module/README.md`) |
| `SW-BW`'s terminal order | `hardware/module/breath-receive/breath-receive.md`, *Open items*: a meter on the bought part before the board is laid out |
| `J-LINK`'s lead style | `hardware/module/bom.csv`, `J-LINK` |
