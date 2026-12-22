# Digest C — module mechanics (kept panel) and the tooling workflow

Repo `/home/user/Woody`, branch `claude/project-thread-hhgg55`, HEAD `e00c420d`. Read 2026-12-22.
Marks: `[repo]` read from the file named, `[calc]` arithmetic shown, `[inferred]` my reasoning, `[unverified]` not run.
Not read, by instruction: `docs/review/`, `docs/log/`, `docs/research/`.

## 0. Six things to know before anything else

1. **The panel in CAD is missing two parts the BOM and sheets already have.** `SW-BREATH-BW` (NKK M2024SD4G01,
   3-way toggle) and `LED-BREATH` (second Dialight 605) were added 2026-10-04 (#32) to
   `hardware/module/breath-receive-stage` and the BOM, and are "on no drawing of the panel yet ... nothing in
   `config/module.yaml` has moved for it" (`hardware/module/panel/panel.md` §"Two parts waiting for the layout").
   So "keep the panel exactly as is" and "build the current circuits" conflict: either the panel gains two holes
   (toggle row) or those two parts are dropped/moved. **Needs an owner decision.** Details in §1a.
2. **The tree is already red.** `check-staleness.py` today: `FAIL ... 7 cad + 1 sim`. The 7: `module-photo-hero/front/detail`
   stale (config/body.yaml changed), `module-clash` stale (config/clearance.yaml changed) plus its three UNDER MINIMUM
   lines (jack board x rail top 0.00/0.50; iso board x tall cap 1 and 2, 0.85/1.00). The 1 sim: `boards/module-iso`
   has no row in the Coverage table of `docs/reference/tooling.md`. `kicad.py check` is also red on `module-main`
   (routing incomplete, 31 unrouted, shorts — `hardware/boards/module-main/README.md`). Commits therefore need a
   `Gate-Red:` trailer until the module is rebuilt (§2d).
3. **Tools are on PATH now**: `/usr/bin/kicad-cli`, `/usr/bin/openscad`, `/usr/bin/ngspice`. `blender` is not.
4. **There is no partial-clash flag.** The narrowest unit is one named output (`module-clash` is the whole module,
   separate from the body). See §1d.
5. **Board and connector names are hard-coded in three tools.** Renaming/removing `module-jack`, `module-main`,
   `module-iso`, `J-B2B-MOD`, `J-B2B-ISO`, `J-PWR-EURO`, `J-LED-PANEL`, `J-UMBILICAL` needs tool edits (§2b).
6. **Disclosure.** While probing `--help` I found that `merge-bom.py`, `merge-manifests.py`, `check-staleness.py`,
   `check-netlist.py`, `adr-index.py`, `sim_coverage.py`, `verify-datasheets.py`, `audit-notes.py` ignore `--help`
   and simply run. Two of them rewrite generated files (`hardware/bom.csv`, `datasheets/MANIFEST.csv`), one writes
   `.staleness/`. `git status --short` was empty afterwards (outputs byte-identical), so the repo is unchanged, but
   the read-only rule was technically breached. Do not pass `--help` to those tools expecting help.

---

# PART 1 — Panel and envelope

## 1a. Coordinate frames

- **`config/module.yaml` = PANEL FRAME, seen from the front.** x across, 0 at the panel's left edge, + right.
  y up, 0 at the bottom edge. Depth into the case is measured from the panel FRONT face (model −z); the panel is
  2.0 thick, so "behind the rear face" = depth − 2.0. `[repo config/module.yaml header]`
- **`mechanical/module/export/pcb-geometry.echo`** uses the same x,y. Board `depth` there is the board's FRONT
  face behind the panel REAR face. A board's "front" faces the panel.
- **KiCad**: "top view of either board, looking from the panel, is this view with y negated". `tools/pcb.py`
  maps with `OX, OY = 60.0, 150.0`, `to_pcb(x, y) = (x + OX, OY − y)`. So panel (25.25, 77.0) is KiCad (85.25, 73.0).
  F.Cu is the face toward the panel on all module boards (through-pin headers are deliberately NOT mirrored).

## 1b. Panel (kept): plate and holes

Plate: 50.5 wide (figure `panel-width`, 10HP) x 128.5 high x 2.0 thick, black anodised aluminium, CNC + UV print,
one vendor (ADR 0024, ADR 0026). Cut file `mechanical/module/export/panel.dxf`; print `mechanical/module/art/panel-art.pdf`.
Legends: pots "gain / offset / curve"; art "woody", "space coast synthesizers".

| Feature | Part / P/N | Panel x, y | Panel hole | Source |
|---|---|---|---|---|
| Mount slots x4 | Doepfer, M3 | (7.5, 3.0) (43.06, 3.0) (7.5, 125.5) (43.06, 125.5) | 3.2 wide slot, 3.0 travel in x (centres ±1.5) | `panel.hole_*`, `slot_travel`; 43.06 = 7.5 + 7x5.08 `[calc]` |
| POT-GAIN | Song Huei R0904N-B50K L-25 KC (T18 shaft) | (8.25, 106) | 7.0 | `layout.pot_y`, `pot_pitch` 17.0 |
| POT-OFFSET | Song Huei R0904N-B10K L-25 KC | (25.25, 106) | 7.0 | |
| POT-RESP | Alpha RV09AF-40-25B-B50K-0C (centre click) | (42.25, 106) | 7.0 | same footprint as R0904N |
| J-CV-BREATH | PJ398SM | (15.75, 88.5) | 6.3 | rows at y 88.5 / 75.5 / 62.5, columns x 15.75 / 34.75 |
| J-CV-PITCH | PJ398SM | (34.75, 88.5) | 6.3 | |
| J-CV-MOD1 | PJ398SM | (15.75, 75.5) | 6.3 | |
| J-CV-MOD3 | PJ398SM | (34.75, 75.5) | 6.3 | |
| J-CV-MOD2 | PJ398SM | (15.75, 62.5) | 6.3 | |
| J-CV-MOD4 | PJ398SM | (34.75, 62.5) | 6.3 | |
| LED-PANEL | Dialight 605-2211-110F | (6.375, 49.5) | 5.2 | x = (ec_x − flange/2)/2 = (25.25 − 12.5)/2 `[calc, module.scad:78]` |
| SW-POWER | NKK M2011SD4G01 | (25.25, 49.5) | 6.5 with 5.8 D-flat, flat on the LEFT (figure `panel-toggle-hole`) | lever throws left–right, ON = right |
| J-UMBILICAL | Neutrik NE8FAV (LCSC C368526) | axis (25.25, 25.0) | bore 22.0; two 3.2 holes on the diagonal at (15.35, 34.9) upper-left and (35.15, 15.1) lower-right `[calc: ±19.8/2]`; flange 25x25; NO PUSH-tab slot | `ethercon.*` in config/body.yaml + module.yaml |
| Panel studs x2 | PEM FHA-M3-8 (`MECH-PANEL-STUD-MOD`) | (6.375, 15.0) (44.125, 15.0) | 3.0; flush head d 4.6 shows on the face | `panel_standoff.*` |
| **SW-BREATH-BW** | NKK M2024SD4G01 | **not placed** | same as SW-POWER | pending, see below |
| **LED-BREATH** | Dialight 605-2211-110F | **not placed** | 5.2 | pending, see below |

Pending parts (`panel.md` lines 42–68, ADR 0004 line ~1093, ADR 0024 point 18):
- LED-BREATH: owner placed it "in the toggle row, on the other side of SW-POWER from LED-PANEL" — by symmetry
  (44.125, 49.5) `[inferred]`. Lead to a second B2B-XH-A (`J-LED-BREATH`) on the main board front face below it.
  Legend BREATH.
- SW-BREATH-BW: same hole, D-flat left, throws left–right (left 500 Hz, centre 1.5 kHz, right WIDE), double-pole
  body 12.7 across (SW-POWER 7.9), 9.4 behind the bushing, two lug rows 4.8 apart; three wires to pads beside
  `U-BW-SW`. "Must sit below the jack board's bottom edge." Position in the toggle row "is the re-layout's".
  J-B2B-MOD is used by neither.

Panel rule values that any added hole must pass (`rules:` in module.yaml, checked by `drc.echo`): web_min 3.5,
knob_gap_min 3.0, plug_gap_min 2.0, knob_edge_min 1.0, legend 3.0 x 8.0, front_clear 1.0, label_band 5.0.

## 1c. Behind the panel: each part's geometry

All depths below are behind the panel REAR face unless said.

**PJ398SM jack** (`jack:` in module.yaml; footprint
`Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles`; hand-placed, no LCSC)
- Body front seats on the panel rear face; body depth **9.0 — this sets the PCB plane: board front face at 9.0.**
- Body 9.0 wide; 6.0 on the pin-3 side and 4.5 on the pin-1 side of the barrel axis. Bushing 5.5 long. Tails 3.5
  below the seating plane (1.9 proud of a 1.6 board `[calc]`). Nut d 8.0 x 2.0 (tbd), plug d 10.0 (tbd).
- Pins on ONE line through the barrel axis: pin 3 TIP at 4.92 one way; pin 2 TIP-NORMAL at 3.38 and pin 1 SLEEVE
  at 6.48 the other way. Pads: T and TN 2.6x2.6 roundrect, S 3.1x2.3 oval.
- **Orientation (current design, a choice):** jacks lie sideways, sleeve toward the nearer side edge. Left column
  angle 180: sleeve pad x = 9.27, TN 12.37, tip 20.67. Right column angle 0: tip 29.83, TN 38.13, sleeve 41.23 `[calc]`.
  Reason: the footprint is 13.85 along the pin line against a 13.0 row pitch, so vertical does not fit (`drc.echo`).
  Coordinator note from the owner: "Lh 1 and 2 signal can come up diagonally" concerned key boards, not this.
- Keep-out: d 3.0 no copper under each barrel (Thonk note).

**R0904N / RV09 pot** (footprint `woody:Potentiometer_SongHuei_R0904N_Single_Vertical`, in `hardware/lib/woody.pretty`)
- No bushing: "the board locates it". Bracket top is 7.8 above the seating plane and sits 1.2 behind the panel rear
  face, so the **seating plane (PCB front face) is at 9.0** `[calc 7.8 + 1.2; drc.echo]` — the same plane as the jacks.
- Body envelope `[-6.22, 5.48, 9.7, 7.8]`; three pins on a row 6.7 below the shaft axis (dy −6.7), pitch 2.5
  (x0 − 2.5, x0, x0 + 2.5); legs 3.7 below the seating plane; two mounting lugs, span 10.6 (BOM POT-RESP note).
  Shaft top 25.0 above seating plane, 14 proud of the panel front. Knob Davies 1900h clone T18, d 12 (max 14), h 16.
- **Open:** drawing says pin row 7.0 from shaft, CAD says 6.7; the footprint uses 7.0, so the shaft sits 0.3 above
  hole centre in a 7.0 hole (`hardware/boards/module-jack/README.md`). Pot rotation sense unverified.

**NKK M2011 toggle SW-POWER** (panel-mount, wired; footprint on the board is only wire pads:
`Connector_Wire:SolderWire-0.25sqmm_1x02_P4.2mm_D0.65mm_OD1.7mm`; the 3-way uses `..._1x03_...`)
- Body `[7.9, 13.0, 9.4]`: 7.9 across x, 13.0 in y, 9.4 deep behind the panel; lugs 4.5 more → lug ends at 13.9.
  One nut on the front only. Bushing 8.9, panel_max 2.6. Lever 25 long.
- Deeper than 9.0, so **no board at the 9.0 plane can cover it**; `boards.jack_y0` 57.5 = the jack board's bottom edge,
  set by the toggle body top (49.5 + 6.5 = 56.0) + `toggle_clear` 1.0 `[calc, 0.5 slack]`.
- On a board at 18.3 it leaves 4.4 between lug ends and the board; keep-out (18.75, 45.55)–(31.75, 53.45), max part
  height 4.4.

**Dialight 605 LED-PANEL** (panel-mount, wired to `J-LED-PANEL`, JST B2B-XH-A,
`Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical`, LCSC C158012; cable housing XHP-2 C144401, crimps C140573)
- Housing back at 7.0 behind the rear face (body_l 9.0 from the front face), leads cut to 3.0, sleeved tail 6.0 →
  ends at 13.0, 5.3 in front of a board at 18.3. Nut d 9.2 x 2.5 (tbd). Cable 80 long.
- Current header position (6.375, 33.0) on the main board FRONT face, row along x, pin 1 LED_ANODE on the left,
  mated height 9.8 (fits only below the jack board, where the full 18.3 is free). A choice, not forced.
- Keep-out under the LED on an 18.3 board: (1.775, 44.9)–(10.975, 54.1), max height 4.8.

**Neutrik NE8FAV J-UMBILICAL** (footprint `woody:Neutrik_NE8FAV_etherCON_Vertical`; origin on the axis, latch up,
already mirrored to the view from the panel)
- Rear-mounted: flange against the panel REAR face. **`pcb_setback` 18.3 = flange front face to PCB front face.
  This forces a PCB plane at 18.3.** Tails 3.4 behind the PCB front face (so 1.8 proud of the rear), over x ±9.28,
  y −11.0..+12.35 from the axis; deepest point 21.7.
- Footprint: 8 contacts d 0.8 in two rows 2.11 and 4.65 above the axis, pin 1 at x 4.445; shield tab G d 1.2 at 10.55
  below the axis, 6.6 across; four d 1.7 NPTH (two posts at ±5.8 x, 11.5 above; pegs `[5.855, 3.0, 13.5]`); latch
  slot 10.05 above. Pegs are 1.0 clear of the rail band.
- **Contact order changed after the old copper was drawn**: the sheet now wires contact 9−N to conductor N
  (figure `umbilical-pinmap`, ADR 0021 amendment 2026-11-22). The old placement (analog left, SPI right of the jack)
  "wants mirroring" (`module-main/README.md`).
- Plug needs d 20.1 cable clearance and ≥ 50 in front.

**Panel studs + spacers.** PEM stud shank reaches 6 behind the rear face; a female-female M3 hex spacer (AF 6.0)
runs from the panel rear face to the 18.3 board: derived length 18.3 (20.0 stock faced by 1.7). M3 screw from the
board's rear; 12.3 of thread room. Hole in board 3.2; keep-out d 7.0 (head 6.0 + 2 x 0.5), pad on no net on main.

**Doepfer slots.** Rail band 10.0 (tbd) top and bottom: boards must stay inside y 10.0..118.5. Rail depth 10.0 (tbd).
Washer OD 7.0.

## 1d. The current board stack (all of this is the OLD design)

| Board | Outline (x0,y0)–(x1,y1) | Front face depth | Layers | Carries |
|---|---|---|---|---|
| `module-jack` (PCB-MODULE-JACK) | (1, 57.5)–(49.5, 118.5), plain rectangle | 9.0 (rear 10.6) | 2, AGND_MOD pour | 6 jacks, 3 pots, D-ESD-PITCH, J-B2B-MOD posts |
| `module-main` (PCB-MODULE) | (1, 10)–(49.5, 118.5) | 18.3 (rear 19.9) | 4, 1.6 | NE8FAV, everything active, J-PWR-EURO + trimmers + bulk caps on rear |
| `module-iso` (PCB-MODULE-ISO) | polygon (1,37.85) (37.1,37.85) (37.1,49.985) (49.5,49.985) (49.5,84) (1,84) | 27.9 | 2 | U-ISO RPA20-2412SAW + filter, on its REAR |

- Side margin 1.0 each side (`boards.side_margin`); copper_edge 0.5; part_clear 0.5; board t 1.6.
- **Standoffs**: jack↔main two at (16.75, 114.8), (33.75, 114.8), length 7.7 (8.0 stock faced 0.3), pads AGND_MOD on
  the jack board. Panel↔main two at (6.375, 15), (44.125, 15), length 18.3. Main↔iso two at (11.5, 41.8),
  (45.7, 80.1), length 8.0. All: hole 3.2, head/AF 6, keep-out d 7.
- **J-B2B-MOD**: Samtec TSW-110-09-G-D 2x10 2.54, soldered into both boards (no mated contact), at (25.25, 77.0), long
  axis along y, pin 1 top left, insulator (2.54) on the main board front, derived pin length 13.9. Allocation
  (grounds 2, 5, 10, 13, 18; pin 19 spare) is in `hardware/boards/module-main/README.md`; there is no
  `allocation.yaml` for module boards.
- **J-B2B-ISO**: Samtec TSW-105-09-G-D 2x5 at (30.0, 42.0), long axis x, pin 1 bottom left; pins 1,2 PWR_GND;
  3,4 ISO_POS12; 5,6 open; 7,8 ISO_FILT_NEG; 9,10 ISO_FB2. Pin length 14.2.
- **J-PWR-EURO**: XFCN BH254V-16P shrouded 2x8 (LCSC C492443), `Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical`,
  main board REAR face at (42.5, 35.0), long axis y, **pin 1 = −12 V at the bottom** (red stripe; mark on silk).
  16-pin bus header kept for cable commonality, **+5 V and CV/Gate pins unused** (owner 2026-09-30, ADR 0023 pt 3).
  Shroud 27.97 x 8.8 x 9.05; mated socket 14.35 high; ribbon 20.32 wide; fold keep-out rear (25.23, 10)–(45.55, 47.41),
  max height 16.9. Star ground at its ground pins via NT-AGND-MOD, NT-DIG-MOD, NT-UMB-MOD.
- **Trimmers**: SUPERSEDED position. module.yaml `tall.at` still places 3296W top-adjust envelopes at (25.25, 95),
  (14, 95), (36.5, 95) and an SMD one at (46, 95). ADR 0024 amendment 2026-10-04 (#32) makes all four **Bourns 3296X
  side-adjust** (`Potentiometer_THT:Potentiometer_Bourns_3296X_Horizontal`; TRIM-BREATH-ZERO 10k, TRIM-OFFSET 10k,
  TRIM-RESP 10k, TRIM-GAIN 200R), at a side edge of the main board, screw facing out, pin 3 nearest the edge, screw
  1.52 proud. The CAD and its "adjustable from behind" rule were never updated ("not yet").
- **Bulk caps** envelopes d 6.3 x 11.0 (tbd) at (36, 88), (44.5, 88), (36, 103.5), (44.5, 103.5), rear.
- **Iso parts**: U-ISO body 25.4 x 25.4 x 10.2 at (14.45, 63.0), pins 1,2,4,5,6 at offsets (2.54,10.16) (−2.54,10.16)
  (−10.16,−10.16) (0,−10.16) (10.16,−10.16), pin 1.0 dia; RPA20 is EOL, RP20-2412SAW is the drop-in with pads 4/6
  swapped (footprint `woody:Converter_DCDC_RECOM_RPA20-RP20-xxxxSAW_THT` covers both). L-CM-ISO Bourns PM3700-40-RC
  (`woody:L_CommonModeChoke_Bourns_PM3700`) at (38.75, 63), d 17.78, h 11.43, turned 45 degrees. C-ISO-BULK (15.2, 80),
  C-ISO-OUT (20.5, 46), L-ISO-IN (33.6, 48.6).

Keep-outs / height limits from `pcb-geometry.echo` (compact):

| Board, face | Region | Max part height | Why |
|---|---|---|---|
| jack, both | d 3.0 under each barrel | no copper | Thonk note |
| all | d 7.0 at each standoff | no parts, no copper but own pad | metal hex spacer |
| main, front | (1, 57.5)–(49.5, 118.5) | 5.1 (5.3 under jack tails) | under the jack board, pot legs |
| jack, rear | whole | 7.2 less what main puts under it | gap 7.7 − 0.5 |
| main, front | (18.75, 45.55)–(31.75, 53.45) | 4.4 | SW-POWER lugs |
| main, front | (1.775, 44.9)–(10.975, 54.1) | 4.8 | LED-PANEL tail |
| main, rear | (25.23, 10)–(45.55, 47.41) | 16.9 | ribbon fold |
| main, rear | under iso board (two rects) | 3.0 | `iso_board.under_h` |
| iso, front | whole | 3.0 | faces main rear |
| iso, rear | ribbon fold rect | 6.8 | |

`layout.yaml rooms:` in the old boards: jack `{front: 9.0}`, main `{front: 18.3, rear: 25.6}`.

**Depth.** `case.depth_max` 45.5 (Intellijel Palette) behind the rear face. Current deepest: iso stack 40.93 (4.57 spare);
power socket + ribbon 38.8; shroud 28.95; bulk cap 30.9; trimmer 29.93; NE8FAV tails 21.7. In `drc.echo` this is INFO,
"not a rule: the owner, 2026-09-30, 'Don't worry about module depth'" (ADR 0024 point: depth INFO only).
Without the iso board the stack is ~38.8 at the mated power ribbon `[inferred from the same lines]`.

## 1e. Forced by the panel parts vs. chosen by the old design

Forced:
- A PCB front face at **9.0** carrying the 6 jacks and 3 pots (jack body 9.0; pot bracket 7.8 + 1.2). **One board
  serves both** — they are the same plane, already so today.
- A PCB front face at **18.3** carrying the NE8FAV (flange-to-PCB setback). The jacks cannot reach it and the
  NE8FAV cannot reach 9.0, so **two planes minimum** as long as both are board-mounted `[inferred]`.
- The 9.0 board cannot extend below y ≈ 57 at x 21.3..29.2 (toggle body, 9.4 deep) nor over the LED at
  (6.375, 49.5) (housing to 7.0, tail to 13.0), nor over the NE8FAV body. It could have a different outline than
  the rectangle `[inferred]`; ADR 0024 chose a plain rectangle.
- Any board must stay inside y 10..118.5 (rail band) and should stay 1.0 inside each side.
- The 18.3 board must reach y ≈ 14..37 at x 16..34.5 to take the NE8FAV; the studs at y 15 hold it there.
- Toggle and LEDs are wired: they force nothing but the keep-outs above.

Choices of the old design (free to discard):
- The third board at 27.9 and everything on it; J-B2B-ISO; its two standoffs.
- The main board being full height (10..118.5) and 4 layers; where J-B2B-MOD sits (25.25, 77) and its allocation;
  jack-board standoff positions (16.75/33.75, 114.8); J-PWR-EURO at (42.5, 35) rear; J-LED-PANEL at (6.375, 33);
  trimmer and cap places; jack orientation (sideways, sleeve out) — though vertical does not fit a 13.0 pitch.
- NOT free without touching the panel: the two stud positions (their heads show on the face), all hole positions.
- Free space between the two planes: 7.7 (10.6 → 18.3). Free in front of the 18.3 board below y 57.5: the full 18.3
  less wired parts.

## 1f. How the module CAD is parametrised

Pipeline: `config/module.yaml` → `python3 tools/cad.py params` → `mechanical/cad/generated/module-params.scad`
(yaml leaf `a.b.c` becomes `a_b_c`) → `mechanical/cad/module.scad` → outputs listed in `mechanical/module/outputs.yaml`,
ledger `mechanical/module/OUTPUTS.csv` (fingerprint = hash of git blob ids of every input).

module.yaml leaves that describe the STACK (change these): `boards.*` (t, side_margin, toggle_clear, jack_y0,
copper_edge, part_clear), `standoff.*`, `panel_standoff.stock_l`, `b2b.*`, `power.*`, `tall.*`, `iso.*`, `iso_board.*`,
`b2b_iso.*`, `led.header_below / header / header_pitch`. Leaves that are the PANEL (do not touch): `panel.*`, `layout.*`,
`rules.*`, `art.*`, hole_d of `jack/pot/led/toggle`, `ethercon.*`, `panel_standoff.at / stud_*`, `knob.*`.

module.scad, derived (lines ~60–125): `jb_d = jack_body_d; mb_d = ethercon_pcb_setback; so_l = jb_z0 − mb_z1;
pso_l = zd(0) − mb_z1; b_x0 = boards_side_margin; b_y0 = rail_band; jb_y0 = boards_jack_y0; ib_gap = standoff_stock_l`.
Modules that change with the stack: `jack_board_2d/3d`, `main_board_2d/3d`, `iso_board_2d/3d`, `between_3d`,
`b2b_pins`, `b2bi_pins`, `power_plug_3d`, `led_3d` (the header), `assembly()`, `drc_report()` (lines 653–970),
`pcb_geometry()` (996–1056), and the figures `fig_module_boards.scad`, `fig_module_section.scad`.
Kept: `panel_2d()`, `panel_3d`, `panel_art()`, and the jack/pot/toggle/etherCON part envelopes.
Solids are named with `P(colour, see, "id")`; those ids are what `config/clearance.yaml` globs match.
Parts selectable with `part=`: assembly, panel, jack_board, main_board, iso_board, drc, pcb_geom, art.

Also edit when the stack changes: `mechanical/module/outputs.yaml` (e.g. drop `module-dxf-iso-board`, rename DXFs),
`config/clearance.yaml` `module` set (classes rail-band 0.5, seated 0, thread 0, through-hole 0.2, rail-band-other 0.5,
part-to-board 1.0 with globs "tall *", "U-ISO*", "C-ISO-*", "L-*", "J-*", "POT-*", "SW-POWER*", "LED-PANEL*" vs "* board"),
`mechanical/module/README.md` (build order of the stack), and `pcb_geometry()` so the echo names the new boards,
connectors, keep-outs (the keep-out names must start "front" / "rear" for `check_heights`).

What `cad.py build` regenerates for the module (`outputs.yaml`): meshes (ne8fav, pj398sm, ne8mx, r0904n STL);
renders `module-hero`, `-rear`, `-exploded`, `-section`, `-panel`, `-boards`; exports `module-drc` (drc.echo),
`module-dxf-panel`, `module-dxf-jack-board`, `module-dxf-main-board`, `module-dxf-iso-board`, `module-pcb-geometry`,
`module-art-echo`; clash `module-clash` (clash.txt; 98 solids today); panel-art scripts (`tools/panel-art.py`:
check, svg, pdf, proof, tex-albedo/roughness/height); Blender photos `module-photo-hero/front/detail`
(`tools/render-module.py`, Cycles CPU, "tens of minutes each"; blender is not installed here).
**Any edit to config/module.yaml marks every one of them stale**, including the photos.

Commands:
```
python3 tools/cad.py params                                   # regenerate *params.scad only
python3 tools/cad.py build module-drc module-pcb-geometry     # fast loop: rules + the echo pcb.py reads
python3 tools/cad.py build module-dxf-jack-board module-dxf-main-board   # board outlines for pcb.py
python3 tools/cad.py build module-clash                       # the module clash, whole module, on request only
python3 tools/cad.py build                                    # everything stale (body + module: 2–5 min, mostly clash; photos far longer)
python3 tools/cad.py explain module-clash                     # which input moved
python3 tools/cad.py check                                    # hashes only; also fails on any CLASH / UNDER MINIMUM line in clash.txt not excused
```
- An OpenSCAD WARNING fails a build. `drc.echo` FAIL lines are the module's own rule check; read it after every build.
- **Partial clash (owner rule: clash only touched areas; full clash only on request / before release):** `cad.py` has
  no subset flag. What exists: (1) module and body clash are separate outputs, so `module-clash` alone is already
  "the touched area" for module work and never rebuilds the body; (2) per-solid meshes are cached in
  `~/.cache/woody/clash-solids/`, but a module-params change invalidates all module solids; (3) `module.scad` has
  `only=` / `list_solids` defines the clash uses internally — a hand-run narrower check would be a new small tool
  feature `[inferred]`. Practical recipe: iterate on `module-drc` (seconds, has the height/gap arithmetic), run
  `module-clash` once per stack revision, never the body.
- Excusing a standing clash line: `mechanical/module/clash-allow.yaml` (currently `allow: []`). HEAD's "#58 standing
  clash findings logged as accepted exceptions" did not clear the three module lines (they are in today's report).
- `pcb.py check` fails a module board whose CAD exports are stale (`cad_export_problems`), so after a module.yaml edit:
  build `module-pcb-geometry` + the DXFs BEFORE checking boards.

---

# PART 2 — Tooling workflow recipe

Install (already done in this environment): `sudo bash tools/setup-env.sh` (~3 min; pins in `toolchain.yaml`).

## 2a. Creating a circuit

A circuit is `hardware/<group>/<name>/` holding: `<name>.md` (page), `bom.csv` (fragment), `circuit.yaml`,
`netlist.yaml`, `notes.md` (history only), `<name>.kicad_sch` + `<name>.sch.png`, and `sim/` (`README.md`, `*.cir`,
`sims.yaml`, `results.yaml`). Current module circuits: breath-output-stage, breath-receive-stage,
breath-response-shaper, dac8568, digital-and-supervision, link-supervision (no parts), mod-channels, panel (no
electrical parts), panel-led, pitch-stage, power-entry, umbilical-load-switch; plus `hardware/module/module.md` and
`hardware/module/bom.csv`.

**ADR 0019: the KiCad sheet is the source** once it exists (title block carries `circuit: <id>`); `netlist.yaml` is then
EXPORTED from it by `kicad.py export` and must not be hand-edited. A circuit split over boards is a parent plus pages
`<name>.main.kicad_sch` / `.jack` / `.iso`.

Step by step for a NEW circuit:

1. **Page** `<name>.md`: Markdown, ASCII drawing with labels exactly `[REFDES value]` on one line, derivations inline,
   and an `## Interfaces` section:
   ```
   ## Interfaces
   | Node | Dir | Peer | Figure | Note |
   |---|---|---|---|---|
   | `LED_ANODE` | in | `module/umbilical-load-switch` | `panel-height-budget` | ... |
   ```
   Dir is `in` / `out` / `in-out` / `ref` / `—`; Peer is a circuit id; Figure is a `config/figures.yaml` id (never a
   restated number). Exactly one page sources (`out`) each net. (`hardware/README.md` "The Interfaces table".)
2. **`circuit.yaml`** (example `hardware/module/panel-led/circuit.yaml`):
   ```yaml
   id: module/panel-led
   title: Module panel LED
   last_reviewed: 2026-10-01
   depends_on:
     - circuit:module/umbilical-load-switch   # one per Peer id, declared at BOTH ends
     - fig:panel-height-budget
     - refdes:LED-PANEL
     - adr:0024
   ```
   Every edge must resolve; do not paste the 39-line header the old copies had.
3. **`bom.csv` fragment**: 11 columns, **CRLF**, header exactly
   `ref,category,part,manufacturer,description,package,qty,status,source,adr,notes`. Write with
   `csv.writer(f, lineterminator="\r\n")`. A row lives with the circuit whose page derives its value. `status`
   values seen: selected / candidate / open. A `candidate`/`open` row whose part has an MPN on the sheet fails
   `merge-bom.py --check`. Notes: only what tells a builder what to do (CLAUDE.md 2b); no history in CSV.
   LCSC numbers go in notes as `LCSC C158012` and on the sheet field `LCSC`.
4. **`netlist.yaml`** (hand-written first; later exported):
   ```yaml
   circuit: module/panel-led
   title: Module panel LED
   page: panel-led.md
   ports:
     UMBILICAL_POS12: {dir: in, from: module/umbilical-load-switch, figure: umbilical-supply}
   components:
     R-LED-PANEL: {value: 10k, pins: [1, 2]}
     J-LED-PANEL: {value: B2B-XH-A, pins: [1, 2], note: "..."}
   nets:
     UMBILICAL_POS12: [{port: UMBILICAL_POS12}, R-LED-PANEL.1]
     LED_ANODE: [R-LED-PANEL.2, J-LED-PANEL.1]
     AGND_MOD: [{port: AGND_MOD}, J-LED-PANEL.2]
   ```
   Optional keys: `of:` on a component (BOM row when refdes differs), `external_endpoints`, `foreign` (parts drawn but
   owned elsewhere), `replicated`. Every pin used exactly once.
5. **`schematic.yaml` + `python3 tools/sch.py build hardware/module/<name>`** to generate the sheet from the netlist.
   No schematic.yaml exists in the tree now (they were removed once sheets became source); an example is in history:
   `git show 2920ace1^:hardware/carrier/led-strip-drive/schematic.yaml`. Keys: `name`, `paper`,
   `title: {title, comment}`, `power: {NET: GND|+5V|+12V}`, `ports: {X: {shape}}`, `flags_at`,
   `components: {REF: {symbol: "Lib:Name", value, pins: {name: number | [number, libname]}, at: [x, y, rot] | units: {n: [x, y, rot]}, footprint, pins_source, fields}}`,
   `wires` (orthogonal polylines of "REF.pin" and [x, y]), `labels: [{net, at, dir, local}]`, `power_symbols`,
   `notes: [{at, text}]`, `hierarchical: true` (needed for a circuit that will sit on a board), `hier_endpoints`,
   `supplied`, `repeat`. Coordinates mm, y down, 1.27 grid. Symbols from `/usr/share/kicad/symbols` or the `woody` lib
   (`hardware/lib/woody.kicad_sym`). `sch.py build` writes sheet + PNG, compares KiCad's netlist with netlist.yaml pin
   by pin and runs ERC. `python3 tools/sch.py check <dir>` exits 1 if stale.
   Alternative: draw/edit the `.kicad_sch` directly (it is the source afterwards anyway).
6. **Sheet fields** every part needs (ADR 0019): `Row` (BOM ref), `Pins`, `Pins_source` (datasheet + page), `Note`,
   `Manufacturer`, `MPN`, `LCSC`, `Assembly` (`machine` / `hand` / `none`), `Footprint`. sch.py sets Row, Pins,
   Drawn_as, Note, Pins_source; add the rest with
   `python3 tools/kicad.py set-field <sheet.kicad_sch> <REF> <field> <value>`.
   Ports are hierarchical labels carrying fields `Dir`, peer and figure. **Every net must carry a label.**
7. `python3 tools/kicad.py export hardware/module/<name>` → writes `netlist.yaml` from the sheet (+ERC).
   `python3 tools/kicad.py render hardware/module/<name>` → `<name>.sch.png`; ledger `hardware/SHEETS.csv`
   (`render,sha1,inputs`) is updated by the tool, never by hand.
8. **`hardware/nets.yaml`**: add every net that crosses the circuit boundary:
   ```yaml
   nets:
     LED_ANODE:
       kind: signal
       carries: "..."
       driver: module/panel-led
       receivers: [module/...]
       reference: AGND_MOD
       figure: ...
   ```
   (also `per_board`, `multi_driver`, `undriven`). Both halves of every boundary net must exist.
9. `python3 tools/merge-bom.py` (rewrites `hardware/bom.csv` from fragments; `--check` to verify only).
10. `python3 tools/check-netlist.py --strict` (refdes/value vs BOM, boundary nets, pins once, instance counts vs qty,
    every `[REFDES value]` drawing label). Today: `23 circuits, 339 components, 330 nets, 68 master nets | 0 problems`,
    one known short `U-BREATH 1/2`.
11. **Sim**: `sim/sims.yaml` + deck, `python3 tools/sim.py run <dir>` / `check` / `show`; and a row for the circuit
    in the table `### Coverage — every circuit and board` of `docs/reference/tooling.md` (own / covered / n/a) or
    `python3 tools/sim_coverage.py` fails. Boards with a `board-netlist.yaml` need a row too.
12. `python3 tools/check-staleness.py` (details in `.staleness/report.txt`).

Net-name collisions to respect (`docs/reference/pcb-pipeline.md`): AGND_SENSE / AGND_MOD / AGND_INST; BREATH_SENSE /
BREATH_OUT; SCLK / SCLK_DAC; OE_MOD / OE_INST; CS_MOD / CS_ADC.

## 2b. Deleting or replacing a circuit or a board

Clean, in this order:
1. The directory (or its files); its rows leave via the fragment → `python3 tools/merge-bom.py`.
2. `hardware/nets.yaml`: drivers/receivers naming the circuit (71 lines mention `module/`).
3. Every other circuit's `circuit.yaml` `depends_on: circuit:<id>` and `## Interfaces` Peer cells (edges are declared
   at both ends); `refdes:` edges to deleted parts.
4. `config/figures.yaml`: figures whose `owner:` is a deleted page; `fig:` citations. Module-panel figures to KEEP:
   `panel-width`, `panel-height-budget`, `panel-toggle-hole` (owner `hardware/module/panel/panel.md`).
5. Board root sheets that instantiate the circuit's sheet; then `kicad.py export <board>`.
6. `hardware/SHEETS.csv` rows for removed renders (82 module rows; the tools maintain it — an unledgered or orphaned
   render fails `kicad.py check`).
7. `hardware/unplaced.csv` module rows (U-OPA-GEN, J-UMBILICAL-CABLE, PCB-MODULE, KNOB-BREATH, U-TVS-MODULE,
   PCB-MODULE-JACK, PCB-MODULE-ISO, MECH-STANDOFF-MOD, MECH-STANDOFF-ISO, MECH-PANEL-STANDOFF-MOD,
   MECH-PANEL-STUD-MOD, MECH-STANDOFF-SCREW-MOD, MECH-PANEL-SCREW-MOD, MECH-ETHERCON-SCREW-MOD, CBL-PWR-EURO).
8. The Coverage table in `docs/reference/tooling.md`; sims that cite the circuit (`sim_recheck.py`).
9. Prose that depends on it: `hardware/module/module.md`, `README.md`, `ROADMAP.md`, ADRs (do NOT rewrite an ADR:
   amend with a dated `## Amendment` or supersede), board READMEs.
10. **Hard-coded names in tools** (must be edited if boards/connectors change):
    - `tools/kicad.py`: `THROUGH = {"J-B2B-MOD": ("module-main", "module-jack"), "J-B2B-ISO": ("module-main", "module-iso")}`
      (fails "there is no board X" if a named board is gone); `UMBILICAL_ENDS` contains
      `("module-main", "J-UMBILICAL", "J-UMB-MOD")` (the board needs exactly one `J-UMBILICAL` row part wired as the
      spi-link netlist's `J-UMB-MOD`).
    - `tools/pcb_module.py` `fixed_pads`: placement rules exist only for J-B2B-MOD, J-B2B-ISO, J-PWR-EURO, J-LED-PANEL,
      J-UMBILICAL; any other CAD-placed connector gives "no rule for placing it". Jacks are matched through
      `layout.yaml jacks:` with BOM row `J-CV`; pots by BOM ref; `cad_tall` knows U-ISO.
    - `config/clearance.yaml` globs; `mechanical/module/outputs.yaml`; `module.scad pcb_geometry()`.
    - `tools/commit-gate.py` `KICAD_INPUTS` lists `mechanical/export/` but not `mechanical/module/export/` `[inferred gap]`.
11. Old board files to remove with a board: `<b>.kicad_pcb/.kicad_pro/.kicad_sch`, `board-netlist.yaml`, `layout.yaml`,
    `fp-lib-table`, `sym-lib-table`, `*.sch.png`, `*.pcb-*.png`, `fab/`, README.

Checks that catch leftovers: `check-staleness.py` (owners, links, sections, deps, generated, register-vs-bom,
sheet-fields, unwired), `check-netlist.py --strict` (dangling boundary nets, labels, counts), `merge-bom.py --check`,
`kicad.py check` (stale exports, unledgered renders, through-connectors netted differently on two boards),
`sim_coverage.py`, `sim.py check`, `adr-index.py --check`, `cad.py check`. None catch semantic leftovers (CLAUDE.md 5).

## 2c. Creating a board project

Directory `hardware/boards/<board>/`:
- `<board>.kicad_sch` — root sheet instantiating the circuits' (hierarchical) sheets, plus board-only parts
  (mounting holes `MountingHole:MountingHole_3.2mm_M3_Pad` H1/H2, net ties `NetTie:NetTie-2_SMD_Pad0.5mm`,
  through headers). `<board>.kicad_pro`.
- `fp-lib-table` / `sym-lib-table`, verbatim:
  ```
  (fp_lib_table
    (version 7)
    (lib (name "woody")(type "KiCad")(uri "${KIPRJMOD}/../../lib/woody.pretty")(options "")(descr "Woody project footprints - hardware/lib/README.md"))
  )
  (sym_lib_table
    (version 7)
    (lib (name "woody")(type "KiCad")(uri "${KIPRJMOD}/../../lib/woody.kicad_sym")(options "")(descr "Woody project symbols - hardware/lib/README.md"))
  )
  ```
- `board-netlist.yaml` — GENERATED: `python3 tools/kicad.py export hardware/boards/<board>` (flattened; components
  carry `of`, `value`, `pins`, `sheet`).
- `allocation.yaml` — only `hardware/cluster/key-marker-and-bits/allocation.yaml` exists; module boards have none.
  Connector pin allocation lives on the sheets and in the board README.
- `layout.yaml` — schema as used by module boards: `kind: module`, `cluster: <name in pcb-geometry.echo>`,
  `outline: <dxf under mechanical/module/export/>`, `layers`, `rules`, `fab`, `stackup`, `not_on_board`, `mounts`
  ({footprint, net, on_sheet}), `jacks` ({CAD name: tip net}), `connectors`, `models`, `b2b`,
  `parts` ([x, y, rot(, rear)] — every part must be here or CAD-placed), `planes`, `islands` (net, layer, ties, moat,
  tie_window, windows, outline, foreign_ok), `pours`, `isolation`, `pairs` (`guard:`), `net_classes`, `fanout`, `escape`,
  `connect_first` ([{pads, max_mm, why}]), `guards`, `rooms`, `heights` (one entry per footprint family, mandatory),
  `silk` ({at, top_at, title, rev "A", date, names}), **`route: false`** for a hand-laid board, `directions`,
  `ground_net`, `power_nets`, optional `courtyard_overhang`.
- `<board>_layout.py` — the hand layout script (below). `README.md` — rebuild sequence, how it is laid out, open items.
- New footprints go in `hardware/lib/woody.pretty` with a 3D model; `python3 tools/lib-models.py --check`;
  JLC rotations in `hardware/lib/jlc-rotation.csv` (e.g. SOIC-16 −90).

Rules values in use (2-layer key board `hardware/boards/key-board-lh/layout.yaml`): track 0.25, track_min 0.2,
clearance 0.2, via 0.8 / drill 0.3 (via_min 0.66, drill_min 0.3), edge_clearance 0.3, power_track 0.4.
4-layer module-main: via 0.7 / 0.3, edge_clearance 0.5 (must be ≥ `boards.copper_edge`), net classes supply 0.5,
rail12 0.4, rails_low 0.3; stackup JLC04161H-7628.
`fab:` house JLCPCB, hole_clearance 0.28, hole_to_hole 0.45, annular_min 0.18, silk_text_min 1.0, silk_line_min 0.15,
silk_to_pad 0.15, finish "HAL lead-free", copper_oz 1.
JLC 2-layer 1 oz capability table (LH README): track ≥ 0.10, spacing ≥ 0.10, copper-to-edge ≥ 0.20, PTH ring ≥ 0.18
absolute / 0.25 recommended, via hole ≥ 0.15 (0.25 rec.), via dia ≥ hole + 0.10, hole-to-hole 0.20 / 0.45,
PTH-to-track 0.28, mask bridge 0.10 green / 0.13 black-white, silk line 0.15, text 1.0.
Constants in `tools/pcb.py`: `PAD_CLEAR = 0.3`, `VIA_DAM = 0.25` (no via nearer a pad than this: no via-in-pad, mask
dam), `PAD_RUN = 1.2`. Thermal relief: zones on ground are relieved (`pcb_hand.relieve`); mounts solid; 1.27 headers
get one spoke via a `.kicad_dru` (main board).

**`tools/pcb_hand.py` API** (written for key boards: `GND = "GND_CHAIN"`, default layer B_Cu, `BODY = ("SW","J","H")`):
`TW, PW = 0.25, 0.4`; `DRILL = 0.3`; `seat(fp, x, y, way)` (way "+x"/"-x"/"+y"/"-y"/None = pad-1 direction);
`refit(board, comps, nets)`; `seat_all(board, place)`; `strip(board)` (delete tracks, unfill zones, delete silk
drawings); `class Copper(lay)`: `.track(net, pts, w=TW, layer=pcbnew.B_Cu)` (asserts every segment 0/45/90),
`.via(net, p)`, `.draw(board)`, `.segments()`; `relieve`, `fill(path)` (zone fill in a fresh subprocess),
`finish(board, lay, comps, out, labels=None)` (date, relieve, silk, save, fill).
**For the module follow `hardware/boards/main-board/main_layout.py`** (4-layer hand pattern): lists `CU, VIAS`;
`T(net, pts, w=SIG, face="F")`, `via(net, x, y, pad=None, w=SIG)`; `SIG, FINE, PWR = 0.25, 0.2, 0.4`; points may be
pad names like `"R7.2"`; `STAGES = [...]` of functions drawn in order; `square()` snaps a pad end to 0/45/90 within
0.06; own `seat(fp, x, y, how)` with `how` = way string / None / (pad, (dx, dy)) / (netname, "N|S|E|W") /
(pad, "NW|NE|SW|SE"); `planes()` from layout.yaml; trial flags `--place-only --out <file>` and `--copper --out <file>`.
Script skeleton (LH): docstring floorplan with reasons → `PLACE = {ref: (x, y, way)}` → `routes(cu, ...)` →
`main()`: load layout.yaml, `pcb.sheet_netlist(sch)`, geometry (`pcb_module.geometry(cluster)` for a module board),
`pcbnew.LoadBoard`, strip, refit, seat, copper, finish. Uses KiCad's Python (`pcbnew`), so run with the system python3.

**Commands** (there is no `pcb.py fab`; `render` writes `fab/`):
```
python3 tools/kicad.py export hardware/boards/<b>          # board-netlist.yaml + ERC
python3 tools/pcb.py layout hardware/boards/<b> --no-route # first .kicad_pcb from CAD + layout.yaml (refuses if exists; --force)
python3 hardware/boards/<b>/<b>_layout.py --place-only --out /tmp/x.kicad_pcb   # trials outside the repo
python3 hardware/boards/<b>/<b>_layout.py                  # write the board
python3 tools/pcb.py check hardware/boards/<b>
python3 tools/pcb.py render hardware/boards/<b>            # PNGs + fab/ ; refuses a failing board
python3 tools/pcb.py render hardware/boards/<b> --preview /tmp/prev   # pictures of a failing board, outside the repo
python3 tools/pcb.py stackup hardware/boards/<b>           # mask/silk/finish from layout.yaml fab:
python3 tools/pcb.py update-footprints hardware/boards/<b> <footprint>
python3 tools/kicad.py render hardware/boards/<b>          # schematic page PNGs
python3 tools/kicad.py check --board <b>                   # scoped gate for one board
```
`pcb.py check` enforces, in order: KiCad DRC with `--schematic-parity --severity-all` (warnings are errors; only six
`IGNORE_OK` kinds excused), zero unrouted; `cad_export_problems` (stale module CAD exports fail the board);
`jlc_rotation_problems`; `check_rules` (design settings still equal layout.yaml rules/fab); `check_courtyards`;
`check_silk`; `check_tracks` (acid traps, angles); `check_joints` when `route: false`; `check_title`;
`check_pair_guard`; `check_holes`; `check_connect_first`; `check_iron` (hand-solder room); then for `kind: module`
`check_cad` (thickness = boards.t, edge clearance ≥ 0.5, outline within 0.05 of the DXF, CAD-fixed pads within 0.05 and
on the right face, standoff pad position/hole/net, no copper under heads), `check_heights` (every footprint family
has a `heights:` entry and fits the room of the keep-out it sits in), `check_isolation`, `check_b2b` (through header
pads coincide on both boards); `check_planes` when planes/islands exist. Assembly: `Assembly none` must be
exclude-from-BOM or a NetTie; `machine` needs an `LCSC` and to be in the position export.

**JLCPCB conventions**: order Standard PCBA; `fab/` holds gerbers, drill, `bom-jlc.csv`, `cpl-jlc.csv`; make the gerber
zip OUTSIDE `fab/` (an extra file there fails the ledger). Check stock on jlcpcb.com/parts, not LCSC. Basic parts
preferred; each Extended part costs a feeder fee (~$3). Jacks, pots, NE8FAV-class THT are hand-placed. Silk reads
rev A until a board is fabricated; pre-order changes move only the date. No test pads (owner, LH README).

## 2d. Datasheets, figures, the commit gate

**Datasheets** (`datasheets/`, CLAUDE.md 3–4; `docs/reference/repo-maintenance.md` §3): bank the real file, add a row
to a NEW fragment `datasheets/.manifest-R<n>.csv` (never edit `MANIFEST.csv` or another wave's fragment), with
SHA-256; an unfetchable part gets `status=BLOCKED` with the exact URLs. To close an old BLOCKED row, the new row says
`SUPERSEDES` / `RETIRES THE BLOCKED ROW '<exact part>'`. Then `python3 tools/merge-manifests.py` and
`python3 tools/verify-datasheets.py` (today: 405 verified, 61 blocked/not-fetched, 0 problems). Cite as
`[ds <FILE>.pdf p.N]`. A number read off a banked document beats one from a review.

**Figures three-step rule** (`config/figures.yaml`; entry fields `id, quantity, value, status, owner, derivation,
forbidden, false_positive_note, companion, ...`): (1) change `value`; (2) grep the corpus for the OLD value FIRST and add
one `forbidden` pattern per spelling found (CSV spells `97mm`, prose `97 mm`; no hard wraps in a pattern; most hits are
legitimate — use `false_positive_note`); (3) `python3 tools/check-staleness.py` and fix every file it names in the
same commit. Other documents cite the figure id, never the number. A forbidden value in `.csv`/`.yaml` is always a
defect; refutation wording only excuses `.md` prose (same line inside tables/fences).

**Commit gate** (`tools/commit-gate.py`, wired as a `PreToolUse` hook on every Bash call, timeout 240 s, in
`.claude/settings.json`). It acts only when the command is a commit. It runs:
- `check-staleness.py` (~30 s), which itself shells out to merge-bom --check, merge-manifests --check,
  verify-datasheets, check-netlist --strict, adr-index --check, cad.py check, sim.py check, sim_coverage, sim_recheck;
- `kicad.py check` (~70 s) in parallel, when `kicad-cli` exists and the commit can touch `hardware/`,
  `mechanical/export/`, `tools/kicad.py`, `tools/pcb*`, `tools/sch.py`, `tools/lib-models.py`, or uses `git add` / `-a`
  / merge in the same command. Both together ~2 min; each has 200 s; a crash or timeout is a FAIL.
- **A FAIL denies the commit** (`permissionDecision: deny` — `commit-gate.py` lines 18, 193; `tooling.md` §4). The
  CLAUDE.md paragraph saying it "never blocks" describes an earlier hook and is superseded by the code `[repo]`.
- To commit on a known-red tree add a trailer line to the message:
  `Gate-Red: <which failures, and why this commit goes in with them>`; `git log --grep Gate-Red` lists them.
- Detail: `.staleness/report.txt`, `.staleness/gate.txt`. Self-test: `python3 tools/commit-gate.py --self-test`.
- Because the hook runs before every Bash call, keep tool-call loops short.
- CI `.github/workflows/gate.yml`: jobs `corpus (no KiCad)` and a KiCad job run the same checks on every push; nothing
  is allow-listed and Gate-Red does not make CI green.

## 2e. Issues and commits (`docs/reference/workflow.md`)

- Issues in `jeffmhopkins/woody`. Kinds feature / task / review / defect. Labels: exactly one `kind:`, exactly one
  `status:` (queued / in progress / needs owner decision / gated), at least one `area:` (module, controller, key-boards,
  mechanical, sims, tooling, docs, bom). Milestones: Design freeze, Rev A layout, Rev A order, Bring-up, Finish.
- Commits go straight to the integration branch. Subject `#<issue> <finding id>: <what>` (e.g. `#9 G2: ...`,
  `#58: the tail cap is whole across its middle`); body `Refs #7` / `Closes #n`. End with the attribution trailer the
  session specifies.
- An owner decision made in chat becomes an ADR (or dated amendment) quoting the owner's words. Next free ADR
  number: **0032** (last is `0031-two-ls-finger-joints-and-magnets.md`); after adding one run
  `python3 tools/adr-index.py` (`--check` in the gate). Never edit an old ADR's decision: supersede or amend.
- Issue comments answer findings by id with commit links.

## 2f. Owner-approved hand-layout style — checklist

Sources: ADR 0030 (rules 1–8 + amendments: Matrix carrier, main board points 1–6, fabrication review 2026-11-22),
`hardware/boards/key-board-lh/README.md`, `hardware/boards/main-board/README.md`, `module-main/README.md` layout notes.
ADR 0029 (topological router) and the `.claude/skills/pcb-routing` families method are the router path; hand layout
(`route: false`) replaces them for boards the owner wants by hand.

- [ ] One script per board, floorplan and the reason for each placement in its docstring; placement and copper are
      data in the script; never hand-edit the `.kicad_pcb`.
- [ ] Every segment 0 / 45 / 90 degrees; no acid traps; tracks leave pads squarely (`square()`).
- [ ] Widths: signal 0.25, fine 0.2 only where needed, power 0.4+ (module classes supply 0.5 / rail12 0.4 / rails_low 0.3).
- [ ] No via in or against a pad (VIA_DAM 0.25); power paths without vias, or several vias into a plane.
- [ ] 4-layer: layer 2 solid ground plane, layer 3 power plane, no outer-layer pour; analog ground an island with
      exactly ONE net tie (a second tie fails check).
- [ ] Decouplers at the pins they serve; `connect_first` entries with `max_mm` for the ones that matter.
- [ ] Sensitive pair straight or 45 only, symmetric, 3W keep-off (`pairs: guard:`).
- [ ] Thermal relief spokes on plane/pour pads that are hand-soldered; mounting pads solid.
- [ ] Hand-solder room (`check_iron`): 2.0 / 1.5 mm; courtyards ≥ 1 mm apart; 0805 side by side on 3 mm, end to end
      on 4.5 mm.
- [ ] Parts on a grid, like orientation for like parts, ICs pin 1 the same way where it costs nothing; silk names
      readable, off pads and vias; title, rev and date on silk.
- [ ] Module-specific (old README notes, electrically still valid unless the circuit changes): R-SET-DAC ≥ 5 mm from
      standoffs/connectors/edges, long axis parallel to the long edge; SET guard ring at DAC_AVDD on both sides; OUTS
      Kelvin to C-REG-OUT; U-LVL-MOD's DAC_AVDD on its own branch; C-FILT-PITCH / C-FILT-MOD at the header pins;
      LT1641 SENSE/VCC Kelvin to R-ILIM; isolation gap 2.0 mm functional; PWR_GND its own copper, meeting DIG_GND only
      at the etherCON; DIG_GND island under etherCON / U-LVL-MOD / U-REG-LOGIC / SPI with the DAC at the boundary;
      L-CM-ISO between L-ISO-IN and the converter, C-ISO-Y beside the converter; D-ESD-PITCH at the jack tip;
      star at J-PWR-EURO ground pins through the three net ties; −12 V pin 1 marked on silk.
- [ ] Trimmers 3296X at a side edge, screw outward, pin 3 nearest the edge (ADR 0024 amendment).
- [ ] Show the owner renders (`pcb.py render --preview`) before calling a board done; fabrication review points
      of 2026-11-22 apply to every board.

## 2g. What the repo says about re-laying the MODULE boards

- ADR 0030 "Open": "The owner has not yet said whether the module's boards follow" hand layout — SUPERSEDED in chat by
  the owner's instruction to redo the whole module by hand (coordinator context); this needs recording as an ADR
  amendment or ADR 0032 with the owner's words.
- `hardware/boards/module-main/README.md`: owner 2026-11-22, "We're going to completely relay out the module so it
  doesn't matter" (about the etherCON contact-order change); routing there is abandoned mid-way (31 unrouted, shorts);
  the placement round the jack "wants mirroring".
- `hardware/module/panel/panel.md`: "The module's boards and panel are being re-laid out separately"; SW-BREATH-BW and
  LED-BREATH positions "are the re-layout's".
- ADR 0024 amendment: trimmers move to side-adjust at the board edge; the CAD rule "trimmers adjustable from behind"
  is to be replaced by one measuring screw-to-board-edge. ADR 0023 amendment 2026-10-04: with rear-adjust gone, the
  iso board's outline constraint is released.
- Old module boards carry `route: astar` (module-jack) and router-era keys (`families`, `rip_up`, `directions`); a
  hand-laid replacement sets `route: false`, which switches `check_joints` on.
- "LH 1 and 2 ... diagonally" and "turn the header 180" in the coordinator context are key-board decisions, not module.

## Checks run for this digest

Read-only reads of the files cited. Tools that ran (see §0.6): check-netlist (0 problems), merge-bom (270 rows, no
diff), adr-index (current), sim_coverage (FAIL, module-iso row), merge-manifests (466 rows, no diff),
verify-datasheets (0 problems), check-staleness (FAIL 7 cad + 1 sim), audit-notes. Not run: `kicad.py check`,
`pcb.py check`, `cad.py build/check`, any sim. `git status --short` empty at the end.
