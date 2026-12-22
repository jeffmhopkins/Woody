# Hand-off: the CV board's layout (#61 M4)

2026-12-22. Branch `layout-cv`. The board is `hardware/boards/module-cv/`; what it is
and how to order it is its `README.md`; where each part stands and why is the header
and comments of `module_cv_layout.py`. This file is what the lead needs to merge it and
what the owner needs to be told.

## What was built

A four-layer board to the outline the module CAD exports, laid out by hand in one
script: every place, track and via is a line in `module_cv_layout.py` with its reason.
`python3 tools/pcb.py check hardware/boards/module-cv` reports 0 errors.

| Layer | Use |
|---|---|
| F.Cu (toward the panel) | Through-hole pads and the long lines |
| In1.Cu | GND, whole. `module-cv.kicad_dru` forbids a track on it |
| In2.Cu | P12A plane, with lines of four nets cut in it (below) |
| B.Cu (rear) | Every surface-mount part, `SW-BW`, the short lines. **No pour** |

Rules are `layout.yaml`'s `rules:` and net classes; the `.kicad_dru` adds the two
KiCad's board setup cannot hold (no track on In1; a via's hole clear of a
surface-mount pad).

## Where it departs from the brief

1. **No ground pour on the rear, and so no stitching vias round the DAC.** Every GND
   pad has its own via straight to In1, every P12A pad its own to In2, the DAC's
   decouplers included. A rear pour on this face would be slivers between 0603 pads,
   each needing its own via anyway; with none there is nothing to stitch.
2. **In2 is not power alone.** It carries lines of four nets: N12A's branches (to
   U-QB, the AD8226 and U-BR-OUT), `DAC_MOD4`, `DAC_ZERO`, and `REF5`'s drop to the
   OFFSET pot. All DC or sub-audio. The plane was checked to stay one piece (KiCad
   reports nothing unconnected); `VREF_BUF` was first routed there, split the plane
   along the east edge, and was moved to the front.
3. **In1 has one island** of about 1.4 mm² between `J-LINK`'s pin rows, cut off by
   the pins' clearances. It carries nothing and DRC is clean.
4. **Fifty references have no silkscreen legend**: the rear is full. Function legends
   (jack names, pot names, `SW1 BW`, the board's name, revision and date) are all
   there. The script prints the references it could not place.
5. **The switch's throw legend is a two-line block beside the switch**, `SW1 BW` over
   `500/1k5/WIDE`, not one word at each terminal: there is no room at the terminals.
   Which slider position is which is still open (README, *Open*).

## Changes outside the board's own directory

- `hardware/module/pitch-out/pitch-out.kicad_sch`: **`RN-PITCH`'s `Assembly` went from
  `machine` to `hand`.** The part is not in JLC's library (`handoff-lib.md`, point
  11), so no row in `hardware/lib/jlc-rotation.csv` can be proved and
  `tools/pcb.py check` refuses a machine part without one. The netlist export is
  unchanged. **Owner: a 0.65 mm pitch SOT-23-8 is now hand-fitted, or consigned to
  the assembler; say if neither is acceptable.**
- `hardware/module/breath-receive/breath-receive.md`, *Open*: one clause added — the
  board is now laid out to the assumed terminal order, so the meter check is due
  before ordering, not before layout.
- `tools/pcb.py`, `cmd_render`: a board taller than it is wide gets an upright frame
  for the plan and 3D renders (it was cropped). **Shared file; the power board gets
  the same frame. A conflict here with the power engineer's branch is this hunk.**
- `tools/pcb_module.py`: `SW-BW`'s pad numbering in `fixed_pads`; a board with no
  `mounts:` key is accepted when the CAD gives it no standoffs; comments name
  `J-LINK`.
- `config/module.yaml`, `mechanical/cad/module.scad`: `boards.rail_clear` and the
  settled `sw_bw.*` keys (first commit), with the module exports regenerated except
  the three `module-photo-*`.
- `docs/reference/tooling.md`: the module section, for two boards.
- `hardware/lib/jlc-rotation.csv`: unchanged. Placement rows were read for U-QC,
  D-GAIN-B and U-DAC against the tool's rule and agree; JLC's preview is the last
  check.

## Electrically notable

- **Pitch.** Force (from R-ISO-PITCH) and sense (to RN-PITCH) are separate lines on
  the front that meet only at the PITCH jack's tip pad. The whole pitch group is
  on the east side, the width of the board from SPI's entry and from the shaper's
  diodes.
- **Breath pair.** From `J-LINK` pins 1 and 2 to the AD8226 side by side on the
  rear, the input network on them within a few millimetres of the pins.
- **SPI.** `J-LINK` to the DAC on the rear, over unbroken In1.
- **Supply.** The filters stand where the rails come in at `J-LINK`; N12A is a line,
  not a plane.
- **Plating.** `layout.yaml` `fab:` says lead-free HAL; the DAC is a 0.5 mm pitch
  WQFN. Owner question before ordering (README, *Open*).

## Moves from the placement study, over 2 mm

98 parts. The study placed by sheet in blocks; routing regrouped them by net.
The panel parts and `J-LINK` did not move: the study's table gives their body
centres and the board their pin-1 anchors, which is the constant difference the raw
comparison shows for them. In groups:

- **REF5 buffer and the breath output amplifier** went north to U-BR-OUT, over CURVE:
  the study had them beside the PITCH jack.
- **RN-PITCH and the pitch amplifier's network** went east of the PITCH jack, to
  the amplifier's own pins.
- **The breath input network** went south to `J-LINK` pins 1 and 2.
- **The DAC** went beside `J-LINK` with its three capacitors, so SPI is
  short and straight; the bulk capacitors and the AVDD regulator followed the rails.
- **The squarer's cells, the tap divider, and the jack-side parts** moved within
  their own blocks to make lanes.

Positions are panel-frame millimetres, study then board.

| Part | Study | Board | Moved |
|---|---|---|---|
| R-REF5-FB (R30) | (41.9, 85.7) | (38.9, 116.3) | 30.7 |
| R-REF5-G (R31) | (45.0, 85.7) | (42.2, 116.3) | 30.7 |
| C-OUT-FB (C44) | (41.9, 78.0) | (40.3, 106.7) | 28.8 |
| C-REF5-IN (C37) | (47.8, 83.2) | (46.4, 111.8) | 28.7 |
| R-OUT-FB (R54) | (41.9, 79.5) | (40.3, 105.2) | 25.7 |
| R-REF5-IN (R29) | (41.9, 84.2) | (43.8, 109.5) | 25.4 |
| C-CURVE-W (C41) | (41.9, 81.0) | (43.1, 105.2) | 24.2 |
| R-OUT-G (R53) | (45.0, 79.5) | (40.2, 102.8) | 23.8 |
| R-RX-AGND (R25) | (36.0, 99.2) | (24.2, 81.3) | 21.5 |
| RN-PITCH (RN1) | (26.2, 85.0) | (47.3, 86.2) | 21.2 |
| C-RX-CM-AGND (C30) | (36.0, 102.3) | (23.4, 87.1) | 19.8 |
| C-BULK-AVDD (C10) | (22.8, 58.9) | (40.5, 67.1) | 19.6 |
| R-ISO-PITCH (R7) | (25.3, 88.3) | (44.4, 88.3) | 19.1 |
| C-AA-PITCH (C12) | (27.6, 82.3) | (46.5, 80.2) | 19.0 |
| C-RX-DIFF (C31) | (36.0, 103.9) | (25.0, 89.1) | 18.5 |
| D-RX-AGND (D7) | (32.3, 100.3) | (23.1, 84.6) | 18.2 |
| R-RX-BIAS-AGND (R26) | (36.0, 100.8) | (23.4, 90.6) | 16.3 |
| R-AA-PITCH (R6) | (31.2, 84.2) | (47.3, 82.6) | 16.2 |
| C-BULK-N12A-2 (C7) | (35.4, 66.6) | (33.4, 82.5) | 16.0 |
| C-DEC-AVDD (C9) | (25.9, 58.9) | (39.0, 67.1) | 15.5 |
| C-RX-REF (C36) | (19.9, 93.6) | (33.4, 96.3) | 13.8 |
| C-BULK-P12A-1 (C1) | (32.9, 71.4) | (39.8, 59.5) | 13.7 |
| R-OUT-MOD4 (R22) | (39.7, 59.5) | (26.4, 62.5) | 13.6 |
| C-BULK-N12A-1 (C6) | (32.9, 66.6) | (33.4, 80.1) | 13.5 |
| R-TAP-BOT (R10) | (4.5, 68.2) | (10.5, 80.1) | 13.4 |
| C-FB-PITCH (C13) | (31.2, 85.8) | (44.4, 84.3) | 13.3 |
| C-RX-CM-BREATH (C29) | (36.4, 92.4) | (26.5, 83.6) | 13.2 |
| C-DEC-RX-N (C35) | (21.6, 92.0) | (32.2, 98.9) | 12.6 |
| C-BULK-P12A-2 (C2) | (35.4, 71.4) | (47.3, 74.9) | 12.4 |
| C-TAP (C18) | (7.5, 68.2) | (8.9, 80.2) | 12.1 |
| C-DEC-RX-P (C34) | (21.6, 95.2) | (33.3, 92.2) | 12.1 |
| R-RX-BREATH (R23) | (30.0, 92.5) | (25.8, 81.3) | 12.0 |
| C-REF (C11) | (29.1, 60.2) | (34.2, 70.9) | 11.8 |
| U-DAC (U2) | (25.2, 61.9) | (35.2, 67.2) | 11.3 |
| D-GAIN-A (D9) | (11.0, 108.8) | (20.0, 102.4) | 11.0 |
| R-SQ-B3 (R44) | (4.8, 111.6) | (15.7, 112.5) | 10.9 |
| R-TAP-TOP (R9) | (4.5, 69.7) | (7.2, 80.1) | 10.8 |
| R-FB-BOT (R3) | (38.6, 66.8) | (47.5, 71.8) | 10.2 |
| U-REG-AVDD (U1) | (40.2, 71.6) | (46.0, 63.6) | 9.9 |
| R-RX-BIAS-BREATH (R24) | (36.4, 90.8) | (26.6, 90.6) | 9.8 |
| D-RX-BREATH (D6) | (30.5, 95.3) | (27.0, 86.6) | 9.4 |
| C-RX-BW-NARROW (C32) | (47.2, 91.7) | (38.0, 92.1) | 9.2 |
| R-BR-FILT (R32) | (3.1, 101.2) | (10.8, 96.2) | 9.2 |
| C-NR (C3) | (41.8, 66.8) | (47.1, 59.5) | 9.0 |
| D-ESD-MOD2 (D3) | (11.3, 59.2) | (19.6, 58.6) | 8.3 |
| R-GAIN-FLOOR (R34) | (9.3, 102.8) | (5.8, 96.2) | 7.5 |
| C-VREF-IN (C15) | (31.2, 81.2) | (38.4, 79.7) | 7.4 |
| R-SQ-A1 (R39) | (7.9, 116.4) | (5.9, 109.4) | 7.3 |
| R-FB-TOP (R2) | (38.6, 68.4) | (45.9, 68.6) | 7.3 |
| R-SQ-B2 (R42) | (4.8, 114.0) | (11.8, 112.5) | 7.1 |
| D-ESD-MOD1 (D2) | (12.6, 78.4) | (19.6, 79.4) | 7.1 |
| D-ESD-BREATH (D13) | (12.6, 85.7) | (17.8, 90.4) | 7.0 |
| C-DEC-QC-P (C46) | (19.9, 113.2) | (22.8, 106.9) | 6.9 |
| D-SQ-1 (D10) | (11.9, 116.4) | (5.9, 113.3) | 6.8 |
| C-BR-FILT (C38) | (4.3, 103.0) | (10.8, 102.5) | 6.5 |
| R-OUT-BREATH (R55) | (20.0, 85.6) | (20.7, 91.9) | 6.3 |
| R-SQ-A3 (R43) | (7.9, 111.6) | (13.7, 109.4) | 6.2 |
| R-OUT-MOD1 (R13) | (19.9, 78.6) | (19.4, 72.8) | 5.8 |
| R-OUT-MOD2 (R16) | (18.6, 59.5) | (19.4, 65.2) | 5.8 |
| R-VREF-IN (R8) | (31.2, 79.6) | (36.8, 78.2) | 5.8 |
| D-ESD-MOD3 (D4) | (23.9, 82.3) | (28.8, 79.4) | 5.7 |
| R-OUT-MOD3 (R19) | (24.9, 80.0) | (29.8, 82.8) | 5.6 |
| C-JACK-MOD2 (C22) | (14.6, 59.0) | (19.9, 60.3) | 5.4 |
| R-SQ-B1 (R40) | (4.8, 116.4) | (7.8, 112.5) | 5.0 |
| R-SQ-A2 (R41) | (7.9, 114.0) | (9.8, 109.4) | 5.0 |
| R-CURVE-CCW (R49) | (45.4, 101.2) | (40.6, 101.3) | 4.8 |
| R-CURVE-CW (R50) | (39.2, 101.2) | (43.9, 101.3) | 4.7 |
| D-ESD-MOD4 (D5) | (35.5, 59.2) | (30.9, 58.6) | 4.7 |
| R-GAIN-PAR (R33) | (6.2, 101.2) | (8.3, 97.0) | 4.7 |
| C-FF (C4) | (41.8, 68.4) | (45.9, 70.2) | 4.5 |
| C-RX-BW-MID (C33) | (43.1, 92.4) | (47.4, 92.1) | 4.3 |
| C-OFF-FB (C43) | (36.6, 111.0) | (33.2, 108.4) | 4.2 |
| C-JACK-MOD1 (C20) | (15.9, 78.2) | (19.9, 77.7) | 4.0 |
| C-VIO (C8) | (29.4, 65.6) | (32.0, 68.5) | 3.9 |
| C-JACK-PITCH (C14) | (29.9, 90.7) | (32.0, 87.7) | 3.6 |
| D-GAIN-B (D8) | (15.9, 108.8) | (16.6, 105.2) | 3.6 |
| R-FB-MOD2 (R15) | (18.3, 65.0) | (14.9, 65.8) | 3.5 |
| R-FB-MOD1 (R12) | (18.3, 72.8) | (14.9, 72.2) | 3.5 |
| U-INAMP (U5) | (25.3, 94.3) | (28.7, 94.9) | 3.5 |
| C-FB-MOD4 (C25) | (7.5, 71.2) | (4.4, 72.2) | 3.3 |
| C-FB-MOD3 (C23) | (7.5, 66.6) | (4.4, 65.8) | 3.3 |
| R-GAIN-G (R36) | (16.8, 111.6) | (19.4, 109.9) | 3.1 |
| C-JACK-BREATH (C45) | (15.9, 85.9) | (18.5, 87.7) | 3.1 |
| C-DEC-QB-P (C27) | (18.3, 69.7) | (15.7, 69.0) | 2.7 |
| C-DEC-QB-N (C28) | (7.5, 69.7) | (5.1, 69.0) | 2.5 |
| U-QB (U4) | (12.9, 69.0) | (10.4, 69.0) | 2.5 |
| D-SQ-3 (D12) | (11.9, 111.6) | (13.7, 113.3) | 2.5 |
| D-ESD-PITCH (D1) | (33.2, 91.1) | (30.9, 90.3) | 2.4 |
| R-LOG-S (R47) | (33.7, 116.2) | (34.4, 113.9) | 2.4 |
| R-IN-MOD2 (R14) | (21.4, 66.6) | (19.2, 67.3) | 2.3 |
| R-IN-MOD1 (R11) | (21.4, 71.2) | (19.2, 70.7) | 2.2 |
| D-SQ-2 (D11) | (11.9, 114.0) | (9.8, 113.3) | 2.2 |
| R-GAIN-FB (R37) | (19.9, 110.0) | (20.2, 112.2) | 2.2 |
| R-RX-BLEED-NARROW (R27) | (39.5, 90.8) | (41.3, 92.1) | 2.2 |
| C-FB-MOD1 (C19) | (18.3, 71.2) | (16.4, 72.2) | 2.1 |
| R-RX-BLEED-MID (R28) | (42.6, 90.8) | (44.3, 92.1) | 2.1 |
| C-FB-MOD2 (C21) | (18.3, 66.6) | (16.4, 65.8) | 2.1 |
| C-JACK-MOD4 (C26) | (32.2, 59.0) | (30.6, 60.3) | 2.1 |

## What is red, and whose

- `python3 tools/check-staleness.py`: the `photo-*` and `module-photo-*` outputs
  (Blender is not installed) and the body `clash` (not to be run, by the brief).
  None is this board's.
- `python3 tools/check-netlist.py --strict` notes U-BREATH placed short of its BOM
  quantity. It predates this work and is not on this board.
- `python3 tools/pcb.py check hardware/boards/module-cv` notes that `J-LINK` is
  checked against the module CAD only until the power board has a layout.
