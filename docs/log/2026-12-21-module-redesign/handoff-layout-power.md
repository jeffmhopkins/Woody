# Hand-off: the module power board's layout (`module-power`, #61 M4)

2026-12-22. Branch `layout-power`, from 587741f5. Everything below is
`[repo]` (read off the board or the files named) unless marked.

## 1. What exists

`hardware/boards/module-power/`: `module_power_layout.py` (the one script:
placement, then every track and via as explicit 45-degree segments; no
router; re-running it rebuilds the board), `layout.yaml`,
`module-power.kicad_pcb`, `module-power.kicad_dru`, the project file with
net classes, ten `*.pcb-*.png` renders, `fab/` (18 files), `README.md`.
63 footprints, 43 vias, 249 track segments.

## 2. Layers

| Layer | Use |
|---|---|
| F.Cu (front, toward the panel) | What must pass under U-ISO's body or past the etherCON: ISO_12V from converter pin 3 to the fuse, the converter's feed pair, the toggle's two lines, the breath pair, NT-ISO. An ISO_RTN pour under the fuse. Parts: C8, C9, C10, C11, R2, NT1 |
| In1.Cu | Return plane in three regions: GND; an ISO_RTN island (fuse, etherCON supply side); an ISO_INN island (converter input filter). Bare under U-ISO between its pin rows, but for a tab of ISO_INN on the input side |
| In2.Cu | The same three regions again. **Not power pours** as the brief suggested: the rails are three short runs to J-LINK and go as tracks; a second unbroken return under the SPI and breath lines was worth more |
| B.Cu (rear) | All other parts and most copper. An ISO_RTN pour round the fuse, stitched to the thermal pad's vias |

Stack: the board house's standard 1.6 mm four-layer, named in `layout.yaml`
`stackup:`.

## 3. Rules

`layout.yaml` `rules:` and `fab:` own the numbers. Signal 0.2 mm, vias
0.6/0.3, supply classes 1.0 mm (umbilical, converter input) and 0.8 mm
(rails). Board-house limits `[web]`
https://jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-22, quoted in
the comment above `fab:`; no rule sits at a floor.

`module-power.kicad_dru` carries one rule: the barrier on the inner layers.
KiCad cannot be told about the window at the etherCON's contacts, so the
outer layers are held by `check_isolation` only. `[test]` raising the rule
to 1.7 mm makes KiCad report the plane gap as 1.68 mm on both inner layers,
so the rule is live and that is the gap achieved on the planes.

## 4. The barrier

- One join, NT1 (NT-ISO), on F.Cu between etherCON contacts 1 and 3.
- Planes: 1.68 mm ISO_RTN to GND (above). Under U-ISO the ISO_RTN island
  ends at y 44.5 and the nearest input-side plane copper is the ISO_INN tab
  at y 52.0: 7.5 mm; elsewhere under the body 13.5 mm.
- Outer layers: at least `isolation: gap` everywhere, `check_isolation`
  passing, with two exemptions it is told about: C9's courtyard (C-ISO-Y
  bridges by design) and one disc at the etherCON's contacts, radius in
  `isolation: windows:`, where one cable carries both sides at 1.27 mm.
- No plane of one side under the other side's parts, with one exception to
  know about: C9's output-side pad and its track from pin 5 run on F.Cu
  over bare board, and its input-side track runs over the ISO_INN tab.
- Silk: the barrier is a dashed line on both faces wherever nothing else
  stands (10 dashes rear, 15 front); it is not continuous.

## 5. Moves from the placement study, over 2 mm

The study's three regions are kept (fuse bottom left, SPI column between
U-ISO and the rack header, rail entry top right, filter along the top), and
every fixed part is where the CAD puts it. Inside the regions almost
everything moved once real footprints and real pin positions were used.
Panel frame, mm, study -> board.

| Part | Study | Board | Why |
|---|---|---|---|
| U-ESD-SPI | 30.0, 39.8 | 24.7, 24.3 | REQUIRED: within 5 mm of the etherCON's contacts and before the series resistors. The study had it 14 mm up the corridor |
| U-FUSE | 12.0, 28.0 | 9.4, 25.0 | clear of the etherCON's contacts' rear lands; room for the supply lanes north of them |
| D-TVS-UMB | 12.1, 35.8 | 17.6, 30.8 | at the contacts, on the supply lane, before the fuse's output leaves the board |
| D-UMB-CLAMP | 12.1, 21.6 | 14.0, 30.8 | beside the TVS on the same lane |
| C-FUSE-IN | 3.3, 30.6 | 11.5, 19.3 | at U-FUSE's IN pins |
| C-FUSE-OUT | 6.6, 21.6 | 17.6, 36.0 | at the TVS, across the output |
| C-DVDT, R-ILIM, R-IMON, R-MODE, R-UV-HI, R-UV-LO | column at x 6.6 | round U-FUSE, each at its pin | the study's column sat on U-FUSE's thermal vias' front lands and C-ISO-OUT's pads |
| R-LED-PANEL | 3.3, 28.4 | 13.1, 35.6 | on the line to the LED header |
| R-ISO-BLEED | 6.4, 38.2 front | 15.2, 19.4 rear | off the front face; beside C-FUSE-IN |
| C-ISO-OUT | 6.4, 24.3 | 6.4, 22.2 | its front pads landed on U-FUSE's thermal vias |
| C-ISO-OUTC | 2.8, 35.2 rear | 17.7, 43.1 front | to converter pin 3; the NE8FAV's courtyard is a full rectangle, so it stands just above it |
| NT-ISO | 20.8, 24.9 rear | 22.1, 27.1 front | between contacts 1 and 3, which is where the page puts it |
| C-ISO-Y | 20.9, 65.6 rear | 5.8, 50.0 front | section 6 |
| C-ISO-IN | 7.6, 66.3 rear | 14.2, 64.0 front | between converter pins 1 and 2, which have no rear copper under the body |
| C-ISO-PRE, L-CM-ISO, L-ISO-DM | 2.8 / 9.6 / 19.3 along y 76 | 19.5 / 13.2 / 4.9 | the filter's order reversed, rack side on the right: the feed arrives from the right, and the schematic's flow is PRE, CM, DM, bulk, converter |
| R-REM-SER | 7.1, 71.3 rear | 7.2, 66.0 front | on the toggle's line where it arrives on F.Cu |
| R-REM-PU/PD, C-REM | x 3.1 to 6.3, y 69.4 to 71.0 | x 5.8 to 8.7, y 65.5 to 67.2 | at Q-REMOTE's gate, clear of L-ISO-DM |
| R-PD-MOSI, R-RX-SCLK, R-RX-MOSI, C-RX-SCLK, C-RX-MOSI, R-OUT (two) | rows at y 43.6, 46.7, 49.8, 58.6 | staggered, 2 to 4 mm off | three 0603s do not fit side by side at the study's 1.6 mm pitch; staggered so each line runs straight through its parts |
| R-PU-CS | 31.6, 43.6 | 33.5, 51.0 | at U-RX's CS input, on 3V3 |
| C-DEC-RX | 30.0, 55.6 | 35.3, 53.3 | at U-RX's supply pin, which is on the right with U-RX turned so the SPI lines need no via |
| PTC-ISO, PTC-P12, PTC-N12 | 35.9, 60.2 / 35.9, 52.2 / 45.3, 52.2 | 39.2 / 43.3 / 47.3 at y 53.4 | one row above the rack header, each above its header pins |
| D-ISO, D-P12, D-N12 | 35.4, 64.2 / 37.4, 56.1 / 45.0, 56.1 | 39.2 / 43.3 / 47.3 at y 60.3 | each above its PTC |
| C-BULK-N12 | 44.0, 61.8 | 42.8, 75.8 | the diode row took its place; above C-BULK-P12 |
| U-REG-3V3, C-REG3-IN, C-REG3-OUT, R-3V3-BLEED | x 31.0 to 35.3, y 68.4 to 72.5 | x 30.9 to 36.2, y 68.5 to 72.2 | regulator beside the P12 can; output toward J-LINK pin 10 |

`config/module.yaml` `tall: at:` now carries the board's positions for the
six tall parts; the module CAD outputs built from it were rebuilt (not the
three `module-photo-*`, not the body `clash`). `module-clash` reports no new
finding from the moves.

## 6. Electrically notable, and the compromises

1. **C-ISO-Y** cannot be "under 5 mm each side": converter pins 1 and 5 are
   20 mm apart and nothing routes on the rear under the body. It is on the
   front under the body, about 9 mm from pin 5 and longer to pin 1.
   If the page's 5 mm matters, the fix is two capacitors or a different
   pin pair, which is the circuit page's decision.
2. **C-ISO-OUTC** about 6 mm from pin 3, not within 5 mm.
3. **Supply path necks**: ISO_RTN passes between etherCON contacts 2 and 4
   at 0.9 mm; the feed pair is 0.8 mm for its last 2.5 mm into C5 and L1;
   P12 narrows to 0.5 to 0.75 mm in three short places (0.6 mm into J-LINK
   pin 6). U-FUSE's IN and OUT pins each leave on a 0.3 mm stub (pin pitch)
   into wide copper. The thermal pad is stitched by the footprint's own via
   array into pours on both outer layers and both island planes.
4. **The brief's "output loop"** named the chokes; on the schematic the
   whole filter is on the converter's INPUT. Laid out as drawn.
5. **Breath pair**: tight pair on F.Cu from the contacts, up x 39.0/39.4,
   along the top edge to J-LINK pins 2/1. Ground tracks beside it for most
   of the run, stitched where the rear is free. The rails and the feed cross
   it on the rear at right angles with both planes between; the N12 trunk
   runs near it for about 10 mm on the other outer layer.
6. **SPI**: contacts, U-ESD-SPI, series resistor, RC, U-RX, 220 R, J-LINK
   9/11/12, all on B.Cu with no via. The pulls stand at the receiver's
   columns, after the clamp.
7. **PTCs** lack 3 mm of bare board round them.
8. **Zone connections are solid** (the shared tool's default): no thermal
   reliefs on through-hole ground pins.
9. **Assembly order**: U-ISO before the etherCON. NE8FAV courtyard against
   U-ISO pin 3, checked on real geometry: not a collision (the PUSH tab is
   in front of the panel only; the pad's edge is 1.84 mm above the body).
   The THL footprint's pin rows match the banked Traco drawing, p.4.
10. Silkscreen: nine references are on the fab layer only (README lists
    them). TOGGLE is printed once for the pair of pads.

## 7. Files outside the board's directory

**`tools/pcb_module.py`** (shared; four power-board branches, each inert
for a board that does not set the key):

1. `fixed_pads`, connectors loop: `ref = spec["ref"] if spec.get("ref") else
   pcb.ref_of(comps, spec.get("row", name))`. W-SW-A and W-SW-B share one
   BOM row, so `layout.yaml` names TP1/TP2 directly.
2. `check_cad`, standoff pad net: a sheet-owned mount whose pad carries
   KiCad's `unconnected-...` name counts as on no net.
3. `check_isolation`: the skipped area is the bridge parts' courtyards grown
   by the gap, unioned with `isolation: windows:` discs `[x, y, r]`.
4. `check_heights`: `room_owners` in `layout.yaml`; a room that is one
   part's own seat is not held against that part.

`docs/reference/tooling.md` does not yet describe the three new
`layout.yaml` keys (`connectors: ref`, `isolation: windows`, `room_owners`).

**`hardware/module/instrument-supply/instrument-supply.kicad_sch`**: the two
`Connector:TestPoint` symbols (W-SW-A, W-SW-B) changed from `in_bom yes` to
`in_bom no`. They are `Assembly` = `none` and their BOM row says copper, not
a part; `tools/pcb.py render` refuses a board with an `Assembly = none` part
in the BOM. Netlist re-exported (unchanged), renders re-made.

**`config/module.yaml`**: `tall: at:` only (value, comment, source).

**`hardware/lib/jlc-rotation.csv`: NOT edited.** `pcb.py render` reports no
offset row for 32 parts, all unpolarised 0603, 0805 and 1206 chip passives
(C9 and R11 have rows). Proposed, for its owner to bank evidence for and
add: rotation 0 for each one's LCSC number (`fab/module-power-bom-jlc.csv`
lists them) `[by analogy: every banked chip-passive row is 0; no EasyEDA
footprint banked for these]`. Every polarised or multi-pin machine part on
the board has a row.

## 8. Checks, at the final commit

- `python3 tools/pcb.py check hardware/boards/module-power`: 0 errors,
  0 unconnected. Two notes (SW1 and D4 are on the sheets, not the board).
- `python3 tools/kicad.py check`: PASS. It says nothing about the CV board
  having no PCB on this branch.
- `python3 tools/check-netlist.py --strict`: 0 problems. Its instances line
  reports `U-BREATH 1/2` short; that is the CV board's, not touched here.
- `python3 tools/merge-bom.py --check`: 0 problems.
- `python3 tools/check-staleness.py`: FAIL on `cad` only, 21 lines, all
  expected and none mine: 16 `photo-*` and 3 `module-photo-*` (no Blender),
  body `clash` (stale by project rule), `module-clash` rail-band under
  minimum (the CV board against the rail; the mechanical engineer's).
