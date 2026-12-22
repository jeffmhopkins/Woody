# Module CV board — `module-cv`

The Eurorack module's signal board (`PCB-MODULE-CV`, ADR 0032): the six jacks,
the three pots, the DAC and every analog stage between them, and the breath
bandwidth switch on its rear face. Each output is made beside its own jack.
It carries no connector to the outside but `J-LINK`, the header soldered
through it and the power board (`hardware/boards/module-power`).

> **Status: laid out by hand, four layers, revision A (#61).**
> `python3 tools/pcb.py check hardware/boards/module-cv` reports 0 errors: KiCad's
> DRC with schematic parity, nothing unrouted, every panel part where the module
> CAD puts it. **Not ordered, and not to be** until the items under *Open* that
> say "before ordering" are closed.

| File | What it is |
|---|---|
| `module-cv.kicad_sch` | **Source.** The root sheet: the six circuit sheets once each, and `J7` (`J-LINK`) |
| `module-cv.kicad_pro`, `fp-lib-table`, `sym-lib-table` | The KiCad project and its two library tables (`hardware/lib`) |
| `board-netlist.yaml` | Exported (`python3 tools/kicad.py export hardware/boards/module-cv`): the flattened netlist, every part under its reference on this board |
| `*.sch.png` | Renders (`python3 tools/kicad.py render hardware/boards/module-cv`), one per page, recorded in `hardware/SHEETS.csv` |
| `layout.yaml` | **Source.** The limits the board is held to (the board house's, with margin), the planes, the net classes, which jack is which, the height rooms. No placement and no routing order: see the next row |
| `module_cv_layout.py` | **Source.** The one script that makes the board: every part's place and every track and via written out, each group with its reason (ADR 0030). `python3 hardware/boards/module-cv/module_cv_layout.py` rewrites the `.kicad_pcb` |
| `module-cv.kicad_pcb` | The board. Written by the script; **the script is edited, not the board**, so a change is a line with its reason |
| `module-cv.kicad_dru` | What KiCad's board setup cannot hold: no track on layer 2, a via's hole clear of every surface-mount pad |
| `module-cv.pcb-*.png`, `fab/` | Exported (`python3 tools/pcb.py render hardware/boards/module-cv`) and recorded in `hardware/SHEETS.csv`: the two faces straight on and at an angle, each copper layer, each silkscreen; Gerbers, drill files, JLC's BOM and placement files, and `fab/module-cv-hand-assembly.csv` |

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

## Layout

The panel frame throughout (`config/module.yaml`): the front face, toward the
panel, is F.Cu; **every surface-mount part is on the rear face**, so the board
is assembled by machine on one side and the jacks, pots and switch are fitted
by hand afterwards.

| Layer | Carries |
|---|---|
| 1, F.Cu | The through-hole pads and the long lines. Nothing else is on this face |
| 2, In1.Cu | GND, one piece, no track (`module-cv.kicad_dru`) |
| 3, In2.Cu | P12A, one piece, with the lines of four nets cut in it: N12A's branches to U-QB, the AD8226 and U-BR-OUT, `DAC_MOD4`, `DAC_ZERO`, and `REF5`'s drop to OFFSET — DC or slower than audio, and with no way on the outer faces |
| 4, B.Cu | Every surface-mount part and its short lines. No pour |

**There is one ground and no ground copper on the outer faces.** Every GND pad
has its own via to layer 2 and every P12A pad its own to layer 3; a soldered
pin meets its plane through relief spokes. N12A has no plane: it is a line of
`rules.power_track` from R-N12's pad. The limits are `layout.yaml`'s `rules:`
and `fab:` — the board house's published minimums with margin
`[ds datasheets/fab/JLCPCB-PCB-CAPABILITIES.pdf]`.

Where things stand and why is the header of `module_cv_layout.py`, and its
comments group by group. In short: the DAC's two AVDD capacitors and the
reference's are at its pins; SPI runs from `J-LINK` to the DAC on the rear
over unbroken ground; the pitch path is on the right-hand side, away from SPI
and the shaper's diodes, and its force and sense lines meet only at the
PITCH jack's tip; the breath pair runs from `J-LINK` pins 1 and 2 to the
AD8226 as two lines side by side with the input network on them.

### Silkscreen

On the rear: each jack's, pot's and the switch's name beside its pads, the
board's name, revision and date, and each part's reference where
there is a clear place for one within reach of the part. **On a rear face
this full there is not one for every part**: the script names the references
it could not place when it runs, and the fab layer and `board-netlist.yaml`
carry all of them. `J-LINK` has no legend and no pin 1 mark in silk: pin 1 is the square pad. The machine places from `fab/module-cv-cpl-jlc.csv`, not
from the silkscreen.

### Fitted by hand

`fab/module-cv-hand-assembly.csv` is the list: the six jacks, the three pots,
`SW-BW` (from the rear), and **`RN-PITCH`** — the RES21A10 is not in JLC's
parts library, so no placement rotation can be proved for it and its sheet
says `Assembly` = `hand` (`docs/log/2026-12-21-module-redesign/handoff-lib.md`,
point 11). It is a 0.65 mm pitch SOT-23-8 on the rear, beside the PITCH jack.
`J-LINK`'s pins are soldered here when the two boards are joined.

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
| `SW-BW`'s terminal order, and which slider position is which bandwidth | `hardware/module/breath-receive/breath-receive.md`, *Open*: a meter on the bought part, **before ordering**. The board is laid out to the sheet's assumed order (the lone terminal the common). The rear legend `SW1 BW 500/1k5/WIDE` names the throws in terminal order 2, 3, 4 and says nothing about the slider |
| The plating: `layout.yaml` `fab:` says lead-free HAL | The assembler's advice for the DAC's 0.5 mm pitch WQFN, **before ordering**: ENIG is the usual choice for that package |
| The placement file's rotations | JLC's placement preview, **at ordering**: every polarised and multi-pin machine part has a proved row in `hardware/lib/jlc-rotation.csv`, and the preview is still the last check (`docs/reference/tooling.md`) |
| `J-LINK`'s mating with the power board | `python3 tools/pcb.py check`, once `hardware/boards/module-power` has a layout: until then pin *k* is held to the module CAD only |
| Part heights marked `[from memory]` in `layout.yaml` `heights:` | Each part's banked drawing; the rooms they are checked against have margin |
| `J-LINK`'s lead style | `hardware/module/bom.csv`, `J-LINK` |
