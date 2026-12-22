# Eurorack module — parametric CAD

The module's panel, its two boards and every part that sets their positions
and depths, as an OpenSCAD model: [`../cad/module.scad`](../cad/module.scad).
The panel is [ADR 0024](../../docs/decisions/0024-module-panel-layout-and-stack.md)'s,
kept as it is; the stack behind it is the module redesign's (issue #61,
[`docs/log/2026-12-21-module-redesign/`](../../docs/log/2026-12-21-module-redesign/)):
**the CV board** on the jacks' plane - jacks, pots, the DAC and every analog
stage - and **the power board** on the NE8FAV's - the etherCON, the power
header, `U-ISO`, the fuse and the SPI receiver - joined by one header,
`J-LINK`, soldered through both where they overlap. The model goes as far as
the line before board layout: outlines, positions, keep-outs and the cut
file, not copper.

**The etherCON is the panel's bottom row** (ADR 0024 point 11, the owner's
instruction of 2026-09-30: *"Power switch should not be underneath the
connector"*). The toggle and the LED are the row above it, so the umbilical's
plug and cable drop below every control. The panel drawing shades that drop
zone, and `drc.echo` holds the rule that keeps controls out of it: *no panel
control under the umbilical: clear of the NE8MX's grip and its cable's drop
zone*, with *the umbilical's plug stands proud of every control* beside it.
Behind the panel, the CV board is a plain rectangle that ends just below
the bottom jack row (ADR 0024 point 15, the owner, 2026-10-01: *"Can we not
rectangle it out up higher?"*), above the toggle's body and the NE8FAV; the
power board is a plain rectangle from the bottom rail band up to just past
`J-LINK` (`boards.power_y1`; *power board top edge*). **Nothing stands
between the two boards but `J-LINK`**: the jack nuts hold the CV board, the
NE8FAV's screws and the two panel standoffs hold the power board. Above the
power board's top edge the CV board's rear face is open to the rear, and
`SW-BW`, the breath bandwidth switch, stands there with its knob pointing
back - set with the module out of the rack (*SW-BW on the CV board's rear
face*). The
LED is a panel-mount indicator on its own nut, its lead plugged into a
header on the power board's front face (ADR 0024 point 16: the owner,
2026-10-01, *"remove power led light pipe and do a panel mount led with
connector to header"*), and the power board's two low mounting points are spacers from the panel's rear face,
on self-clinching studs.

**The toggle throws left–right, ON to the right** (ADR 0024 point 12, the
owner, 2026-09-30: *"to avoid inadvertent triggering"*). One leaf,
`layout.toggle_on`, turns everything that turns with the switch: the panel
hole's D-flat (on the OFF side, the left — NKK's M2011 is ON with its lever
away from the flat), the lever's sweep and the legends derived from it, the
body's terminal field and lugs, and the power board's wiring keep-out. The panel drawing outlines the sweep and marks ON.

![The module, three-quarter front](renders/hero.png)

## The one rule, as for the body

**Change `config/module.yaml`, run the build, commit what it produced.** Never
type a number into a `.scad` file, and never touch a file under `renders/`,
`export/` or the generated parameters. The NE8FAV's numbers are not in
`config/module.yaml` at all: its leaves say `ref: config/body.yaml:ethercon.*`
and `tools/cad.py` copies them, so the connector is dimensioned once for both
ends. A leaf that names a register figure (`figure: panel-width`) fails the
build if the figure moves.

```
config/module.yaml ──┐  (+ config/body.yaml ethercon.*, config/figures.yaml)
                     └─> cad/generated/module-params.scad ─> cad/module.scad ─┬─> module/renders/*.png   (stamped)
datasheets/… (STEP) ─> cad/vendor/{ne8fav,pj398sm,r0904n}.stl ────────────────┤─> module/export/*.dxf    (cut files)
                                                                               ├─> module/drc.echo        (design rules)
                                                                               └─> module/clash.txt       (interference)
                                        every arrow fingerprinted in module/OUTPUTS.csv
```

```
python3 tools/cad.py build                       # everything stale, body and module
python3 tools/cad.py build module-drc module-clash
python3 tools/cad.py check
```

The module is **a separate model with its own spec and ledger**
([`outputs.yaml`](outputs.yaml), `OUTPUTS.csv`), built by the same tool as the
body (`mechanical/README.md` says how staleness is tracked). A change to the
body never marks a module picture stale, nor the reverse.

## What is here

| Path | What it is |
|---|---|
| [`../cad/module.scad`](../cad/module.scad) | The model. `part=` selects the assembly, a 2D cut (`panel`, `cv_board`, `power_board`), the DRC or the PCB geometry |
| `../cad/fig_module_*.scad` | The drawings: the panel, the two boards, the side section |
| `../cad/generated/module-params.scad` | **Generated** from `config/module.yaml` |
| [`drc.echo`](drc.echo) | **Generated.** Every design rule, `PASS`/`FAIL`/`NOTE`/`INFO` with its measured value. Pages cite rules by name |
| [`clash.txt`](clash.txt) | **Generated.** Every named envelope against every other: overlaps, and every pair under its class's minimum gap ([`config/clearance.yaml`](../../config/clearance.yaml)) |
| [`clash-allow.yaml`](clash-allow.yaml) | Interference the design intends (`allow:`) and near-misses it accepts (`near:`), each with its reason |
| `export/panel.dxf` | **Generated.** The panel as it goes to the cutter |
| `export/cv-board.dxf`, `export/power-board.dxf` | **Generated.** The boards' outlines; the power board's with its two panel-standoff holes |
| [`export/pcb-geometry.echo`](export/pcb-geometry.echo) | **Generated.** Where every board-mounted part is, each face's keep-outs and height limits - the board layout's input, in the body's `pcb-geometry.echo` format |
| [`export/panel-art.echo`](export/panel-art.echo) | **Generated.** Every legend and graphics zone's position, every keep-out on the face, where each part sits - the artwork's and the photographs' input (ADR 0026) |
| `art/` | **Generated** by `tools/panel-art.py`: the print PDF and SVG, the proof, the placement report, the render textures |
| `blender/studio_small_08_1k.hdr` | The photographs' light probe, banked (Poly Haven, CC0) |
| `renders/*.png` | **Generated.** Every image on this page; `photo-*.png` by `tools/render-module.py` |

The clash check and the DRC use **envelopes** from `config/module.yaml`, not
the vendor meshes (`vendor=false`); the meshes are for the pictures. So a
clean clash is only as good as the envelopes, and several are `tbd` — the DRC's
first line lists each one in play.

## The panel's print (ADR 0026)

![The module in a slice of a black case: patched, the umbilical home, the power LED lit](renders/photo-hero.png)

The printed graphics follow Pittsburgh Modular's dark Lifeforms language —
black anodise, three grey islands, a light-grey header pill, white lowercase
Inter, every jack's word knocked out of a light-grey pill (they are all
outputs), no scales but OFFSET's − and + — as an original design
([ADR 0026](../../docs/decisions/0026-module-panel-graphics.md)). Nothing in
it is drawn by hand:

```
config/module.yaml art.*  ──┐
cad/module.scad (part=art) ─┴─> export/panel-art.echo ─┐   every zone's position, every keep-out, every part
export/panel.dxf ──────────────────────────────────────┼─> tools/panel-art.py ─┬─> art/panel-art.pdf   spot inks, to the panel maker
datasheets/fonts/Inter-*.ttf ──────────────────────────┘                        ├─> art/panel-art.svg   the master, Inkscape layers
                                                                                ├─> art/panel-art.png   the proof
                                                                                ├─> art/panel-art-check.txt   every word's zone and air
                                                                                └─> art/tex-*.png ─> tools/render-module.py ─> renders/photo-*.png
```

- `module.scad` derives the islands, the `breath` header pill, the
  OFFSET marks and the name between the top screws from the layout, and `drc.echo` checks each
  (`art:` and `art zone:` rules). The legend zones ADR 0024 already had are
  exported with their positions too.
- `tools/panel-art.py` sets the words and **fails** on any placement rule;
  its report, `art/panel-art-check.txt`, gives every word's ink box, its air
  inside its zone, its distance to a cut and to the nearest keep-out, its
  stem, and each ink pair's contrast. The words themselves are
  `config/module.yaml` `art.text.*` — the knobs read *gain, offset, curve*.
- **To the panel maker**: `export/panel.dxf` (the cut) with
  `art/panel-art.pdf` (UV print, "use white ink" and "underprint white" on).
  A 1:1 paper print of the PDF over a cut template first, then one proof panel.

![The artwork proofed on the anodise, the cuts shown light](art/panel-art.png)

The photographs are Cycles renders of a scripted scene
(`tools/render-module.py`, Blender as a Python module): the panel is
`panel.dxf` extruded, the print is the same textures at
`art.texture.px_mm`, the NE8FAV, the NE8MX and the jacks are the banked
vendor solids, and the knob, the toggle's lever, the nuts, the patch cables
and the case are modelled from `config/module.yaml`. The studio light probe
is Poly Haven's *studio_small_08* (CC0, Sergej Majboroda,
https://polyhaven.com/a/studio_small_08), banked at 1k in `blender/`. Each
render takes tens of minutes on a CPU; `cad.py build` redoes one only when
something it shows moved.

| | |
|---|---|
| ![Straight on, orthographic, no patch cables: the print against the parts](renders/photo-front.png) Straight on — for checking the print against the parts | ![Close-up of the breath knobs and the first outputs' pills](renders/photo-detail.png) The breath knobs, the OFFSET marks, the pitch and breath pills |

## The views

![The panel drawing: cuts, centres, legend zones, the washers' reach along their slots](renders/panel.png)

![The two boards seen from the panel: the CV board a plain rectangle above the toggle and the NE8FAV, with J-LINK between the jack columns and SW-BW outlined on its rear face; the power board with its two panel standoffs, J-LINK, J-LED-PANEL with the LED's nut and its lead's run outlined above it, and on its rear face U-ISO, J-PWR-EURO and the tall parts](renders/boards.png)

![Side section through the panel's centre, with every depth and the Palette's limit read both ways](renders/section.png)

| | |
|---|---|
| ![The stack pulled apart](renders/exploded.png) The stack pulled apart | ![From behind](renders/rear.png) From behind: the power header, its socket and the ribbon folded down, `U-ISO` and the tall parts (envelopes, where the placement study put them), and above the power board's top edge the CV board's rear face with `SW-BW` |

**The photographs (`renders/photo-*.png`) are of the module's front and do not show the boards; they are STALE until Blender rebuilds them** (`python3 tools/cad.py build`), because every module output is fingerprinted against `config/module.yaml`.

## Build order — the stack

The stack can only be soldered in one order, and its depth is set by more
than one part, so neither is left to the builder to discover
(ADR 0024; the depths are `drc.echo`'s, not restated here).

1. **Each board's own parts first.** On the CV board: jacks and pots (their
   joints are on its rear face) and `SW-BW`. On the power board:
   `J-LED-PANEL`, `J-PWR-EURO`, the NE8FAV, `U-ISO` - **cut `U-ISO`'s six
   tails short after soldering**: uncut they stand out of the front face
   (*U-ISO's tails, out of the power board's front face*; *U-ISO's tails
   under the CV board*) - and **`J-LINK`, its insulator seated on the power
   board's FRONT face, soldered on the rear.**
2. **The panel's own hardware**: the two studs (`MECH-PANEL-STUD-MOD`,
   clinched by the panel vendor); **`LED-PANEL`** from the front, its nut and
   lock washer behind — **mark its anode lead (the dot on the housing's
   back) before cutting the leads** to `led.lead_cut`, then solder
   `CBL-LED-PANEL`'s red wire to the anode, the black to the cathode, and
   sleeve both (*LED-PANEL behind the panel: in front of the power board*);
   and **`SW-POWER`**, one nut on the front and none behind
   (*toggle's lugs in front of the power board*), and its two wires soldered to
   its lugs, long enough to reach the power board.
3. **Offer both boards up to the panel, dry**: the CV board on its jack
   nuts, the power board on the NE8FAV's screws and its two panel spacers,
   `J-LINK`'s posts through the CV board, **unsoldered**. Two things set the
   gap between the boards — the jacks' bodies against the panel and the
   NE8FAV's setback — and each board's thickness tolerance adds to it
   (*gap between the boards (derived)*). **Measure the gap at the power
   board's two top corners and set a gauge to it** (two loose blocks or a
   shim stack; nothing is left in), and face each panel spacer to the gap
   between the panel's rear face and the power board with the NE8FAV seated
   (*panel standoff length (derived), faced from stock*): the NE8FAV fixes
   that gap, so a spacer that is off bends the board against the connector.
4. **Take the panel off, clamp the two boards on the gauge and solder
   `J-LINK` on the CV board's FRONT face**: those joints sit in the slot
   between the jack bodies and cannot be reached once the panel is on, nor
   from the gap. The header, once soldered, freezes the gap, and the two
   boards are one assembly from here on. No spacer stands between them.
5. **Plug `CBL-LED-PANEL` into `J-LED-PANEL`** (pin 1, the red wire, the
   anode) while the power board is still clear of the panel, and **feed
   `SW-POWER`'s wires** below the CV board's bottom edge to their two pads
   (`W-SW-A`, `W-SW-B`, right of the toggle) and solder them from the power
   board's rear; fold the LED's lead into the gap (*CBL-LED-PANEL's run, LED
   to header*), then fit the panel (its two spacers on their studs), the
   jack nuts, the NE8FAV's screws, the two screws from the power board's
   rear and the toggle's nut.
6. **`SW-BW`** is set from behind, with the module out of the rack: its knob
   stands above the power board's top edge (*SW-BW on the CV board's rear face*).
