# Hand-off: mechanical stack and placement study (module redesign, issue #61)

Written 2026-12-22 by the mechanical/placement engineer. Measured against HEAD
`505aac7e` plus the uncommitted work of that hour; the netlists the study read
were copied from `hardware/module/*/netlist.yaml` at 03:48 UTC. Provenance
marks: `[cad]` = `mechanical/module/drc.echo` or `export/pcb-geometry.echo`,
`[study]` = the pcbnew placement study in `/tmp/place/` (throwaway; its two
boards are copied to `/mnt/project-files/module-redesign/module-{cv,power}.kicad_pcb`),
`[ds]` = a datasheet, `[calc]` with the sum shown.

Frames: **panel frame** = x from the panel's left edge, y up from its bottom
edge, seen from the front, mm. **KiCad** = `tools/pcb.py`'s
`to_pcb(x, y) = (x + 60, 150 - y)`; F.Cu faces the panel. "Front" = the face
toward the panel, "rear" = away from it.

## 1. The stack

Two boards, the panel untouched. All values are leaves of `config/module.yaml`
or rules in `mechanical/module/drc.echo`; the numbers here are a snapshot for
the reader of this log and are not to be cited.

| | CV board (`module-cv`) | power board (`module-power`) |
|---|---|---|
| outline, panel frame | x 1.0..49.5, y 57.5..118.5 (48.5 x 61.0) | x 1.0..49.5, y 10.0..80.0 (48.5 x 70.0) |
| front face behind the panel's rear face | 9.0 (the PJ398SM's body) | 18.3 (the NE8FAV's setback) |
| thickness | 1.6 | 1.6 |
| held by | the six jack nuts and three pot nuts | the NE8FAV's two panel screws, two panel standoffs on the existing studs at (6.375, 15) and (44.125, 15) |

- Gap between the boards 7.7 `[cad]` (18.3 - 9.0 - 1.6 `[calc]`). They overlap
  over y 57.5..80.0, 22.5 mm.
- **`J-LINK`**, 2x6, 2.54 mm pin header, centre (25.25, 71.5), long axis along
  y, in the slot between the two jack columns. Insulator on the power board's
  front face, soldered on its rear; posts through the CV board, soldered on the
  CV board's front face. Post length needed 13.9 `[cad]`, a stock long-post
  header cut to length or a 2x6 with 11+ mm posts above the insulator.
- **No standoff between the boards.** Twelve soldered posts and the two
  boards' separate fixings to the panel hold the gap. `MECH-STANDOFF-MOD` and
  its screws have no place left (BOM rows are the integration engineer's).
- Deepest point: the mated power socket and the ribbon folded down, 38.8
  behind the panel's rear face `[cad]`, 6.7 inside the shallowest case in
  `config/module.yaml` `case`. `U-ISO`'s top is at 30.1. Depth is INFO only.

## 2. Positions the CAD fixes (`export/pcb-geometry.echo`)

| ref | board, face | centre | notes |
|---|---|---|---|
| J-MOD2, J-MOD4, J-MOD1, J-MOD3, J-BREATH, J-PITCH | CV, front | panel layout, unchanged | PJ398SM |
| POT-GAIN, POT-OFFSET, POT-RESP | CV, front | panel layout, unchanged | R0904N |
| J-LINK | both | (25.25, 71.5) | pin 1 top-left seen from the panel; pads x 23.98 / 26.52, y 77.85 down to 65.15 |
| SW-BW | CV, rear | (41.6, 95.7) | vertical slide switch, long axis x, knob points back; above the power board's top edge by 13.5 |
| J-UMBILICAL (NE8FAV) | power, front | (25.25, 25.0) | unchanged |
| J-PWR-EURO | power, rear | (42.5, 35.0) | pin 1 (-12 V) at the bottom; in the study the odd column is the LEFT one (x 41.23) |
| J-LED-PANEL | power, front | (6.375, 33.0) | unchanged |
| W-SW-A, W-SW-B | power | (35.0, 44.5), (35.0, 48.0) | wire pads for SW-POWER, soldered from the rear |
| U-ISO (THL 15-2412WI) | power, rear | (14.2, 50.7) | body x 1.5..26.9, y 38.0..63.4; pins below |
| panel standoff holes | power | (6.375, 15.0), (44.125, 15.0) | on the panel's existing studs |

U-ISO pins, panel frame `[cad]` `[ds: Traco THL 15WI, bottom view turned to the rear face]`:
1 +Vin (16.74, 60.86), 2 -Vin (11.66, 60.86), 6 Remote (4.04, 60.86),
3 +Vout (24.36, 40.54), 4 Trim (14.2, 40.54), 5 -Vout (4.04, 40.54).
Pins are 6.0 long: 4.4 stands out of the power board's front face, under the
CV board for pins 1, 2, 6 - **cut after soldering** (build order, step 1).

**Footprint handedness, for the library engineer:** `handoff-power.md` gives
the THL's pad coordinates y-UP. In a `.kicad_mod` (y down) the 3-4-5 row is at
y = -20.32, not +20.32. I made this error once in the study; the fixed-pad
check in `tools/pcb_module.py` (`U-ISO` rule) will catch a mirrored footprint.

**NE8FAV courtyard:** `woody:Neutrik_NE8FAV_etherCON_Vertical`'s courtyard
runs up to panel y 41.85 because it includes the PUSH tab, which is in front
of the panel. At the board the body ends at y 37.5. U-ISO's pin 3 pad sits
inside that courtyard on the opposite face; the study exempts it and the 3D
clash is clean. Either trim the courtyard to the body at the board or carry
the exemption into the layout's DRC.

## 3. Keep-outs and heights, per face (`export/pcb-geometry.echo` `keepout` lines)

| board, face | region | limit |
|---|---|---|
| CV front | whole face | max part height 8.5; the study puts no SMD part here |
| CV front | each jack's barrel | no copper in a 3 mm circle (Thonk's PJ398SM note) |
| CV rear, y 57.5..80 (over the power board) | all | 7.7 gap less clearance: parts to 7.2; 2.8 over an uncut U-ISO tail |
| CV rear, y > 80 | all | open to the rear; SW-BW's knob ends 19.3 behind the panel's rear face |
| power front, y 57.5..80 (under the CV board) | all | 5.3 |
| power front, elsewhere | all | 18.3 to the panel, less LED-PANEL's body (max 4.8 under it), SW-POWER's lugs and wires (max 4.4; the study kept the area empty), the NE8FAV |
| power, both faces | the two standoff heads, 7 mm circles | no parts, no copper but the mount's own pad, on no net |
| power rear | ribbon fold, x 25.2..45.6, y 10..47.4 | 16.9 (the study used 10.0, stricter) |
| power rear | under U-ISO | no part, and no copper or via on the rear layer (Traco's note) |
| power rear | NE8FAV tails | keep clear |

## 4. J-LINK allocation - one re-order against ARCH.md

ARCH.md lets layout re-order once. The study's order (pin 1 top-left, odd pins
in the left column x 23.98, even in the right x 26.52, pin 1/2 at the top):

| pin | net | pin | net |
|---|---|---|---|
| 1 | AGND_SENSE | 2 | BREATH_SENSE |
| 3 | GND | 4 | GND |
| 5 | GND | 6 | P12 |
| 7 | GND | 8 | N12 |
| 9 | CS_B | 10 | 3V3 |
| 11 | SCLK_B | 12 | MOSI_B |

Why: the breath pair leaves at the top, toward the receiver above the jacks,
with a ground row under it; the SPI lines leave at the bottom, where U-DAC
sits 3 mm below pin 11/12 on the CV board and the etherCON is on the power
board; the rails are in the right column beside the CV supply filter. With it
SCLK_B, MOSI_B and CS_B are each under 6 mm on the CV board `[study]`.
Twelve nets cross, nothing else: every other net stays on one board.
**`tools/kicad.py`'s `THROUGH` / `UMBILICAL_ENDS` tables and the
`allocation.yaml` for the boards are the integration engineer's and still
need this order and the names `J-LINK`, `module-cv`, `module-power`.**

## 5. Placement study

Method `[study]`: every part of every circuit's `netlist.yaml` placed with
pcbnew using the footprint its BOM package implies (stock KiCad or the repo's
`hardware/lib`; three stand-ins drawn from datasheets where no footprint
exists yet: U-ISO, L-CM-ISO, SW-BW). Checks: courtyard overlap per face,
through-hole pads against bodies on the other face, courtyards inside the
outline, heights against the keep-outs. **Both boards: 0 problems.** Nothing
is routed. Ratsnest (minimum spanning tree per net, pad to pad): CV 967 mm in
172 links, power 641 mm in 75 links.

Pictures (`/mnt/project-files/module-redesign/`): `cv-board-placement.png`,
`power-board-placement.png` (each: front face seen from the panel on the left,
rear face seen from behind, mirrored, on the right), `cv-board-ratsnest.png`,
`power-board-ratsnest.png`, `stack-section.png`, `stack-boards.png`.

### 5.1 CV board - how it is arranged

All SMD on the rear face. Bottom centre: U-DAC under J-LINK's SPI rows with
its reference and decoupling. Right of J-LINK: the CV supply (filters, AVDD
regulator). Left, between the two lower jack rows: U-QB with the four mod
networks; each output's series resistor, capacitor and clamp at its jack's tip
pad. Between the MOD and PITCH/BREATH rows right: U-QA with the pitch
network to its west and the 5 V reference and breath output stage to its
east. Above the top jack row: the breath receiver (U-INAMP centre, SW-BW
right, clamps and filters). Above the pots: U-QC with gain and squarer west,
log, curve and offset east. It fits with room; the tightest place is the
strip y 90..97 between the top jack row and the pot pins, where SW-BW, the
in-amp and the receive network share 7 mm of height.

Longest signal links, candidates for the layout to shorten: `MOD4_AMP` and
`MOD3_AMP` (U-QB is on the left, J-MOD3/J-MOD4 on the right: 39 and 20 mm;
swapping which QB section drives which jack would shorten both, a netlist
change), `DAC_ZERO` 37 mm to the in-amp's REF, `REF5` 64 mm in total over
five loads, the breath-shape net named `OFF` 44 mm (U-QC to the output
stage beside U-QA).

**Found on the way:** the breath-shape netlist's net key `OFF` is read by a
YAML 1.1 loader as the boolean `False` (the study saw a net called `False`).
Whether the repo's tools mis-read it depends on the loader; rename it or
quote it. Integration engineer's file.

| ref | x | y | KiCad x | KiCad y | rot | face | footprint (study) | h |
|---|---|---|---|---|---|---|---|---|
| C-AA-PITCH | 27.60 | 82.30 | 87.60 | 67.70 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-BR-FILT | 4.30 | 103.00 | 64.30 | 47.00 | 180 | rear | `Capacitor_SMD:C_0805_2012Metric` | 0.95 |
| C-BULK-AVDD | 22.75 | 58.85 | 82.75 | 91.15 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-BULK-N12A-1 | 32.90 | 66.64 | 92.90 | 83.36 | -90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-BULK-N12A-2 | 35.40 | 66.64 | 95.40 | 83.36 | -90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-BULK-P12A-1 | 32.90 | 71.36 | 92.90 | 78.64 | -90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-BULK-P12A-2 | 35.40 | 71.36 | 95.40 | 78.64 | -90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-CURVE-W | 41.90 | 81.05 | 101.90 | 68.95 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-AVDD | 25.90 | 58.85 | 85.90 | 91.15 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-QA-N | 41.90 | 82.60 | 101.90 | 67.40 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-QA-P | 31.20 | 82.70 | 91.20 | 67.30 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-QB-N | 7.55 | 69.70 | 67.55 | 80.30 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-QB-P | 18.30 | 69.70 | 78.30 | 80.30 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-QC-N | 30.60 | 113.15 | 90.60 | 36.85 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-QC-P | 19.90 | 113.15 | 79.90 | 36.85 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-RX-N | 21.60 | 92.00 | 81.60 | 58.00 | -90 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DEC-RX-P | 21.60 | 95.20 | 81.60 | 54.80 | -90 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-FB-MOD1 | 18.30 | 71.25 | 78.30 | 78.75 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-FB-MOD2 | 18.30 | 66.60 | 78.30 | 83.40 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-FB-MOD3 | 7.55 | 66.60 | 67.55 | 83.40 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-FB-MOD4 | 7.55 | 71.25 | 67.55 | 78.75 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-FB-PITCH | 31.20 | 85.80 | 91.20 | 64.20 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-FF | 41.75 | 68.40 | 101.75 | 81.60 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-JACK-BREATH | 15.90 | 85.90 | 75.90 | 64.10 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-JACK-MOD1 | 15.90 | 78.20 | 75.90 | 71.80 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-JACK-MOD2 | 14.60 | 59.05 | 74.60 | 90.95 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-JACK-MOD3 | 29.90 | 78.00 | 89.90 | 72.00 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-JACK-MOD4 | 32.25 | 59.05 | 92.25 | 90.95 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-JACK-PITCH | 29.95 | 90.70 | 89.95 | 59.30 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-LOG-FB | 30.60 | 114.70 | 90.60 | 35.30 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-NR | 41.75 | 66.80 | 101.75 | 83.20 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-OFF-FB | 36.60 | 111.00 | 96.60 | 39.00 | 90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-OFF-W | 24.00 | 102.60 | 84.00 | 47.40 | 180 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-OUT-FB | 41.90 | 77.95 | 101.90 | 72.05 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-REF | 29.05 | 60.25 | 89.05 | 89.75 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-REF5-IN | 47.80 | 83.20 | 107.80 | 66.80 | -90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-REG-OUT | 45.20 | 71.20 | 105.20 | 78.80 | -90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-RX-BW-MID | 43.10 | 92.40 | 103.10 | 57.60 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-RX-BW-NARROW | 47.20 | 91.70 | 107.20 | 58.30 | 0 | rear | `Capacitor_SMD:C_0805_2012Metric` | 0.95 |
| C-RX-CM-AGND | 36.05 | 102.35 | 96.05 | 47.65 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-RX-CM-BREATH | 36.40 | 92.40 | 96.40 | 57.60 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-RX-DIFF | 36.05 | 103.90 | 96.05 | 46.10 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-RX-REF | 19.90 | 93.60 | 79.90 | 56.40 | 90 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-SQ-FB | 19.90 | 114.70 | 79.90 | 35.30 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-TAP | 7.55 | 68.15 | 67.55 | 81.85 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-VIO | 29.40 | 65.60 | 89.40 | 84.40 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-VREF-IN | 31.20 | 81.15 | 91.20 | 68.85 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| D-ESD-BREATH | 12.60 | 85.70 | 72.60 | 64.30 | 180 | rear | `Diode_SMD:D_SOD-323` | 1.1 |
| D-ESD-MOD1 | 12.60 | 78.40 | 72.60 | 71.60 | 180 | rear | `Diode_SMD:D_SOD-323` | 1.1 |
| D-ESD-MOD2 | 11.30 | 59.25 | 71.30 | 90.75 | 180 | rear | `Diode_SMD:D_SOD-323` | 1.1 |
| D-ESD-MOD3 | 23.90 | 82.30 | 83.90 | 67.70 | 180 | rear | `Diode_SMD:D_SOD-323` | 1.1 |
| D-ESD-MOD4 | 35.55 | 59.25 | 95.55 | 90.75 | 0 | rear | `Diode_SMD:D_SOD-323` | 1.1 |
| D-ESD-PITCH | 33.20 | 91.10 | 93.20 | 58.90 | 0 | rear | `Diode_SMD:D_SOD-323` | 1.1 |
| D-GAIN-A | 11.00 | 108.75 | 71.00 | 41.25 | 180 | rear | `Diode_SMD:D_SOD-123` | 1.35 |
| D-GAIN-B | 15.90 | 108.75 | 75.90 | 41.25 | 180 | rear | `Diode_SMD:D_SOD-123` | 1.35 |
| D-RX-AGND | 32.30 | 100.30 | 92.30 | 49.70 | -90 | rear | `Package_TO_SOT_SMD:SOT-23` | 1.1 |
| D-RX-BREATH | 30.50 | 95.35 | 90.50 | 54.65 | -90 | rear | `Package_TO_SOT_SMD:SOT-23` | 1.1 |
| D-SQ-1 | 11.90 | 116.40 | 71.90 | 33.60 | 0 | rear | `Diode_SMD:D_SOD-123` | 1.35 |
| D-SQ-2 | 11.90 | 114.00 | 71.90 | 36.00 | 0 | rear | `Diode_SMD:D_SOD-123` | 1.35 |
| D-SQ-3 | 11.90 | 111.60 | 71.90 | 38.40 | 0 | rear | `Diode_SMD:D_SOD-123` | 1.35 |
| J-BREATH | 15.58 | 88.50 | 75.58 | 61.50 | -90 | front | `pj:PJ398SM` | 9 |
| J-LINK | 25.25 | 71.50 | 85.25 | 78.50 | 0 | front | `Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical` | 2.54 |
| J-MOD1 | 15.58 | 75.50 | 75.58 | 74.50 | -90 | front | `pj:PJ398SM` | 9 |
| J-MOD2 | 15.58 | 62.50 | 75.58 | 87.50 | -90 | front | `pj:PJ398SM` | 9 |
| J-MOD3 | 34.92 | 75.50 | 94.92 | 74.50 | 90 | front | `pj:PJ398SM` | 9 |
| J-MOD4 | 34.92 | 62.50 | 94.92 | 87.50 | 90 | front | `pj:PJ398SM` | 9 |
| J-PITCH | 34.92 | 88.50 | 94.92 | 61.50 | 90 | front | `pj:PJ398SM` | 9 |
| POT-GAIN | 8.25 | 105.08 | 68.25 | 44.92 | 0 | front | `woody:Potentiometer_SongHuei_R0904N_Single_Vertical` | 7.8 |
| POT-OFFSET | 25.25 | 105.08 | 85.25 | 44.92 | 0 | front | `woody:Potentiometer_SongHuei_R0904N_Single_Vertical` | 7.8 |
| POT-RESP | 42.25 | 105.08 | 102.25 | 44.92 | 0 | front | `woody:Potentiometer_SongHuei_R0904N_Single_Vertical` | 7.8 |
| R-AA-PITCH | 31.20 | 84.25 | 91.20 | 65.75 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-BR-FILT | 3.10 | 101.20 | 63.10 | 48.80 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-CURVE-CCW | 45.40 | 101.20 | 105.40 | 48.80 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-CURVE-CW | 39.20 | 101.20 | 99.20 | 48.80 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-FB-BOT | 38.60 | 66.80 | 98.60 | 83.20 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-FB-MOD1 | 18.30 | 72.80 | 78.30 | 77.20 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-FB-MOD2 | 18.30 | 65.05 | 78.30 | 84.95 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-FB-MOD3 | 7.55 | 65.05 | 67.55 | 84.95 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-FB-MOD4 | 7.55 | 72.80 | 67.55 | 77.20 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-FB-TOP | 38.60 | 68.40 | 98.60 | 81.60 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-FILT-N12 | 29.60 | 70.40 | 89.60 | 79.60 | 180 | rear | `Resistor_SMD:R_0805_2012Metric` | 0.6 |
| R-FILT-P12 | 29.60 | 72.60 | 89.60 | 77.40 | 180 | rear | `Resistor_SMD:R_0805_2012Metric` | 0.6 |
| R-GAIN-FB | 19.90 | 110.05 | 79.90 | 39.95 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-GAIN-FLOOR | 9.30 | 102.75 | 69.30 | 47.25 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-GAIN-G | 16.80 | 111.60 | 76.80 | 38.40 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-GAIN-PAR | 6.20 | 101.20 | 66.20 | 48.80 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-GAIN-W | 9.30 | 101.20 | 69.30 | 48.80 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-IN-MOD1 | 21.40 | 71.25 | 81.40 | 78.75 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-IN-MOD2 | 21.40 | 66.60 | 81.40 | 83.40 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-IN-MOD3 | 4.45 | 66.60 | 64.45 | 83.40 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-IN-MOD4 | 4.45 | 71.25 | 64.45 | 78.75 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-ISO-PITCH | 25.30 | 88.35 | 85.30 | 61.65 | 180 | rear | `Resistor_SMD:R_1206_3216Metric` | 0.7 |
| R-LOG-FB | 30.60 | 116.25 | 90.60 | 33.75 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-LOG-N | 33.70 | 114.70 | 93.70 | 35.30 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-LOG-S | 33.70 | 116.25 | 93.70 | 33.75 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-OFF-FB | 30.60 | 110.05 | 90.60 | 39.95 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-OFF-G | 33.70 | 110.05 | 93.70 | 39.95 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-OUT-BREATH | 20.00 | 85.60 | 80.00 | 64.40 | 180 | rear | `Resistor_SMD:R_1206_3216Metric` | 0.7 |
| R-OUT-FB | 41.90 | 79.50 | 101.90 | 70.50 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-OUT-G | 45.00 | 79.50 | 105.00 | 70.50 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-OUT-MOD1 | 19.90 | 78.60 | 79.90 | 71.40 | 180 | rear | `Resistor_SMD:R_1206_3216Metric` | 0.7 |
| R-OUT-MOD2 | 18.60 | 59.45 | 78.60 | 90.55 | 180 | rear | `Resistor_SMD:R_1206_3216Metric` | 0.7 |
| R-OUT-MOD3 | 24.95 | 80.05 | 84.95 | 69.95 | 0 | rear | `Resistor_SMD:R_1206_3216Metric` | 0.7 |
| R-OUT-MOD4 | 39.70 | 59.45 | 99.70 | 90.55 | 180 | rear | `Resistor_SMD:R_1206_3216Metric` | 0.7 |
| R-REF5-FB | 41.90 | 85.70 | 101.90 | 64.30 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-REF5-G | 45.00 | 85.70 | 105.00 | 64.30 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-REF5-IN | 41.90 | 84.15 | 101.90 | 65.85 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-RX-AGND | 36.05 | 99.25 | 96.05 | 50.75 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-RX-BIAS-AGND | 36.05 | 100.80 | 96.05 | 49.20 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-RX-BIAS-BREATH | 36.40 | 90.85 | 96.40 | 59.15 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-RX-BLEED-MID | 42.60 | 90.85 | 102.60 | 59.15 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-RX-BLEED-NARROW | 39.50 | 90.85 | 99.50 | 59.15 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-RX-BREATH | 30.00 | 92.50 | 90.00 | 57.50 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-SQ-A1 | 7.90 | 116.40 | 67.90 | 33.60 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-SQ-A2 | 7.90 | 114.00 | 67.90 | 36.00 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-SQ-A3 | 7.90 | 111.60 | 67.90 | 38.40 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-SQ-B1 | 4.80 | 116.40 | 64.80 | 33.60 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-SQ-B2 | 4.80 | 114.00 | 64.80 | 36.00 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-SQ-B3 | 4.80 | 111.60 | 64.80 | 38.40 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-SQ-FB | 19.90 | 116.25 | 79.90 | 33.75 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-SQ-LIN | 16.80 | 114.70 | 76.80 | 35.30 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-TAP-BOT | 4.45 | 68.15 | 64.45 | 81.85 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-TAP-TOP | 4.45 | 69.70 | 64.45 | 80.30 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-VIO | 29.40 | 67.60 | 89.40 | 82.40 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-VREF-IN | 31.20 | 79.60 | 91.20 | 70.40 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| RN-PITCH | 26.20 | 85.00 | 86.20 | 65.00 | 180 | rear | `Package_TO_SOT_SMD:TSOT-23-8` | 1.1 |
| SW-BW | 41.60 | 95.70 | 101.60 | 54.30 | 0 | rear | `custom:SW_SS13D07VG4` | 8.7 |
| U-DAC | 25.25 | 61.85 | 85.25 | 88.15 | 180 | rear | `Package_DFN_QFN:Texas_RTE0016D_WQFN-16-1EP_3x3mm_P0.5mm_EP0.8x0.8mm` | 0.8 |
| U-INAMP | 25.30 | 94.30 | 85.30 | 55.70 | -90 | rear | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | 1.75 |
| U-QA | 36.60 | 82.00 | 96.60 | 68.00 | 0 | rear | `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` | 1.75 |
| U-QB | 12.90 | 69.00 | 72.90 | 81.00 | 180 | rear | `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` | 1.75 |
| U-QC | 25.25 | 112.90 | 85.25 | 37.10 | 0 | rear | `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` | 1.75 |
| U-REG-AVDD | 40.20 | 71.60 | 100.20 | 78.40 | 0 | rear | `Package_SO:HVSSOP-8-1EP_3x3mm_P0.65mm_EP1.57x1.89mm` | 1.1 |

### 5.2 Power board - how it is arranged

Front face: the NE8FAV, J-LED-PANEL, C-ISO-OUT and R-ISO-BLEED. Rear:
U-ISO left; its input filter (C-ISO-BULK, L-ISO-DM, L-CM-ISO, Q-REMOTE)
above it, top-left; rail entry (PTCs, Schottkys, the two bulk cans, the 3V3
regulator) top-right above J-PWR-EURO; the SPI receiver in the 5.6 mm
corridor x 27.4..33 between U-ISO and J-PWR-EURO; fuse and umbilical output
bottom-left beside the etherCON's tails; NT-ISO at the etherCON.

Tight places: the SPI corridor (one column of 0603 pairs plus a SOT; fine
for placement, the routing needs inner layers); **U-ESD-SPI is about 10 mm of
trace from the NE8FAV's contacts, not within the 5 mm `handoff-power.md`
asks** - the etherCON's tail keep-out and U-ISO's pin 3 take the nearer
ground; C-ISO-BULK to U-ISO 0.85 and the NE8FAV's tails to U-ISO 0.65 in the
clash report (NEAR, not under minimum). ISO_12V runs about 15 mm from U-ISO
pin 3 to the fuse.

| ref | x | y | KiCad x | KiCad y | rot | face | footprint (study) | h |
|---|---|---|---|---|---|---|---|---|
| C-BULK-N12 | 44.00 | 61.80 | 104.00 | 88.20 | 180 | rear | `Capacitor_SMD:CP_Elec_6.3x5.8` | 5.8 |
| C-BULK-P12 | 44.00 | 69.20 | 104.00 | 80.80 | 180 | rear | `Capacitor_SMD:CP_Elec_6.3x5.8` | 5.8 |
| C-DEC-RX | 30.00 | 55.60 | 90.00 | 94.40 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-DVDT | 6.60 | 23.10 | 66.60 | 126.90 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-FUSE-IN | 3.30 | 30.60 | 63.30 | 119.40 | 180 | rear | `Capacitor_SMD:C_0805_2012Metric` | 1.4 |
| C-FUSE-OUT | 6.60 | 21.55 | 66.60 | 128.45 | 180 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-ISO-BULK | 14.20 | 67.40 | 74.20 | 82.60 | 180 | rear | `Capacitor_SMD:CP_Elec_6.3x7.7` | 7.7 |
| C-ISO-IN | 7.60 | 66.25 | 67.60 | 83.75 | -90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-ISO-OUT | 6.40 | 24.30 | 66.40 | 125.70 | 0 | front | `Capacitor_SMD:CP_Elec_6.3x5.8` | 5.8 |
| C-ISO-OUTC | 2.80 | 35.20 | 62.80 | 114.80 | -90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-ISO-PRE | 2.80 | 76.00 | 62.80 | 74.00 | 90 | rear | `Capacitor_SMD:C_1206_3216Metric` | 1.8 |
| C-ISO-Y | 20.90 | 65.60 | 80.90 | 84.40 | 90 | rear | `Capacitor_SMD:C_0805_2012Metric` | 1.4 |
| C-REG3-IN | 35.30 | 68.40 | 95.30 | 81.60 | 180 | rear | `Capacitor_SMD:C_0805_2012Metric` | 1.4 |
| C-REG3-OUT | 35.30 | 70.60 | 95.30 | 79.40 | 180 | rear | `Capacitor_SMD:C_0805_2012Metric` | 1.4 |
| C-REM | 6.25 | 69.45 | 66.25 | 80.55 | 0 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-RX-CS | 31.60 | 49.80 | 91.60 | 100.20 | 90 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-RX-MOSI | 30.00 | 49.80 | 90.00 | 100.20 | 90 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| C-RX-SCLK | 28.40 | 49.80 | 88.40 | 100.20 | 90 | rear | `Capacitor_SMD:C_0603_1608Metric` | 0.9 |
| D-ISO | 35.40 | 64.20 | 95.40 | 85.80 | 0 | rear | `Diode_SMD:D_SMA` | 2.4 |
| D-N12 | 45.00 | 56.10 | 105.00 | 93.90 | 180 | rear | `Diode_SMD:D_SMA` | 2.4 |
| D-P12 | 37.40 | 56.10 | 97.40 | 93.90 | 180 | rear | `Diode_SMD:D_SMA` | 2.4 |
| D-TVS-UMB | 12.10 | 35.75 | 72.10 | 114.25 | 0 | rear | `Diode_SMD:D_SMA` | 2.4 |
| D-UMB-CLAMP | 12.10 | 21.60 | 72.10 | 128.40 | 0 | rear | `Diode_SMD:D_SMA` | 2.4 |
| J-LED-PANEL | 6.38 | 32.47 | 66.38 | 117.53 | 0 | front | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` | 9.8 |
| J-LINK | 25.25 | 71.50 | 85.25 | 78.50 | 0 | front | `Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical` | 2.54 |
| J-PWR-EURO | 42.50 | 35.00 | 102.50 | 115.00 | 0 | rear | `Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical` | 9.05 |
| J-UMBILICAL | 25.25 | 27.05 | 85.25 | 122.95 | 0 | front | `woody:Neutrik_NE8FAV_etherCON_Vertical` | 0 |
| L-CM-ISO | 9.60 | 76.00 | 69.60 | 74.00 | 0 | rear | `custom:L_Bourns_SRF0905` | 5.3 |
| L-ISO-DM | 19.30 | 75.95 | 79.30 | 74.05 | 0 | rear | `Inductor_SMD:L_Sunlord_SWPA6028S` | 2.8 |
| NT-ISO | 20.80 | 24.90 | 80.80 | 125.10 | 180 | rear | `NetTie:NetTie-2_SMD_Pad0.5mm` | 0.1 |
| PTC-ISO | 35.90 | 60.20 | 95.90 | 89.80 | 180 | rear | `Fuse:Fuse_1812_4532Metric` | 1.6 |
| PTC-N12 | 45.30 | 52.20 | 105.30 | 97.80 | 0 | rear | `Fuse:Fuse_1812_4532Metric` | 1.6 |
| PTC-P12 | 35.90 | 52.20 | 95.90 | 97.80 | 180 | rear | `Fuse:Fuse_1812_4532Metric` | 1.6 |
| Q-REMOTE | 3.80 | 66.00 | 63.80 | 84.00 | 180 | rear | `Package_TO_SOT_SMD:SOT-23` | 1.1 |
| R-3V3-BLEED | 31.00 | 72.50 | 91.00 | 77.50 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-ILIM | 6.60 | 24.65 | 66.60 | 125.35 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-IMON | 6.60 | 26.20 | 66.60 | 123.80 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-ISO-BLEED | 6.40 | 38.20 | 66.40 | 111.80 | 0 | front | `Resistor_SMD:R_1206_3216Metric` | 0.65 |
| R-LED-PANEL | 3.30 | 28.40 | 63.30 | 121.60 | 180 | rear | `Resistor_SMD:R_0805_2012Metric` | 0.65 |
| R-MODE | 6.60 | 27.75 | 66.60 | 122.25 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-OUT-CS | 31.60 | 58.60 | 91.60 | 91.40 | 90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-OUT-MOSI | 30.00 | 58.60 | 90.00 | 91.40 | 90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-OUT-SCLK | 28.40 | 58.60 | 88.40 | 91.40 | 90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-PD-MOSI | 30.00 | 43.60 | 90.00 | 106.40 | 90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-PD-SCLK | 28.40 | 43.60 | 88.40 | 106.40 | 90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-PU-CS | 31.60 | 43.60 | 91.60 | 106.40 | -90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-REM-PD | 3.10 | 70.95 | 63.10 | 79.05 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-REM-PU | 3.10 | 69.40 | 63.10 | 80.60 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-REM-SER | 7.05 | 71.30 | 67.05 | 78.70 | 180 | rear | `Resistor_SMD:R_1206_3216Metric` | 0.65 |
| R-RX-CS | 31.60 | 46.70 | 91.60 | 103.30 | 90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-RX-MOSI | 30.00 | 46.70 | 90.00 | 103.30 | 90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-RX-SCLK | 28.40 | 46.70 | 88.40 | 103.30 | 90 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-UV-HI | 6.60 | 30.85 | 66.60 | 119.15 | 180 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| R-UV-LO | 6.60 | 29.30 | 66.60 | 120.70 | 0 | rear | `Resistor_SMD:R_0603_1608Metric` | 0.55 |
| U-ESD-SPI | 30.00 | 39.75 | 90.00 | 110.25 | -90 | rear | `Package_TO_SOT_SMD:SOT-23-6` | 1.45 |
| U-FUSE | 11.90 | 28.00 | 71.90 | 122.00 | -90 | rear | `Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm` | 1.2 |
| U-ISO | 14.20 | 50.70 | 74.20 | 99.30 | 0 | rear | `custom:Converter_Traco_THL15WI` | 10.2 |
| U-REG-3V3 | 31.00 | 69.60 | 91.00 | 80.40 | 0 | rear | `Package_TO_SOT_SMD:SOT-23-5` | 1.45 |
| U-RX | 30.00 | 53.00 | 90.00 | 97.00 | 0 | rear | `Package_SO:VSSOP-8_2.3x2mm_P0.5mm` | 0.9 |
| W-SW-A | 35.00 | 44.50 | 95.00 | 105.50 | 0 | rear | `Connector_Wire:SolderWire-0.25sqmm_1x01_D0.65mm_OD1.7mm` | 0.5 |
| W-SW-B | 35.00 | 48.00 | 95.00 | 102.00 | 0 | rear | `Connector_Wire:SolderWire-0.25sqmm_1x01_D0.65mm_OD1.7mm` | 0.5 |

## 6. Part and partition changes recommended

1. **SW-BW: the vertical SS-13D07VG4, not the right-angle SK13D07VG5** that
   `handoff-breath.md` picked. A side-pointing knob needs 12.8 mm of free
   board edge between jack bodies and the panel's edge (9.9 is there) or
   overhangs the panel; and a through-hole part cannot stand behind a jack or
   pot body on the other face. The vertical part stands on the CV board's
   rear face above the power board's top edge with its knob toward the back.
   Its datasheet is at `/home/user/keep/ds/lcscmirror_shouhan_SS13D07VG4.pdf`,
   **not yet banked**; `config/module.yaml` `sw_bw.*` leaves are `tbd` until
   it is. BOM row and sheet are the integration engineer's.
2. `MECH-STANDOFF-MOD` and its screws go (section 1).
3. J-LINK's re-order (section 4).
4. Optional: swap U-QB's sections so MOD3/MOD4 are driven from the side
   nearest their jacks (section 5.1).
5. The partition holds. Nothing wants to change boards.

## 7. What `tools/pcb_module.py` has and still needs

Done: `fixed_pads` knows J-LINK, U-ISO (six pins from the CAD's offsets),
W-SW-A/B and SW-BW; the old `J-B2B-*` and `cad_tall` rules are gone;
`check_b2b` defaults to `J-LINK`.
Not done, for the layout phase: comments still say jack/main board;
`mount_holes` still expects jack-board standoff holes (H1/H2) that no longer
exist - the power board has two panel-standoff holes, the CV board none;
`check_isolation` should be re-read against the one-board isolation boundary
around U-ISO; the tall parts (`tall` lines in `pcb-geometry.echo`: the three
cans, L-CM-ISO, L-ISO-DM, C-ISO-OUT on the front) are the study's positions,
not constraints - if the layout moves one, move the `tall.at` entry in
`config/module.yaml` with it so the clash stays true.

## 8. State of every module CAD output (2026-12-22, uncommitted)

| output | state |
|---|---|
| `drc.echo` | rebuilt: 74 PASS, 0 FAIL |
| `export/pcb-geometry.echo` | rebuilt |
| `export/cv-board.dxf`, `export/power-board.dxf` | new |
| `export/iso-board.dxf`, `jack-board.dxf`, `main-board.dxf` | deleted (orphans) |
| `export/panel.dxf`, `art/panel-art.echo`, every `art/` file but one | byte-identical to HEAD |
| `art/panel-art.png`, `renders/panel.png` | re-stamped only: pixels differ in the fingerprint strip and nowhere else |
| `renders/hero, rear, exploded, section, boards` | rebuilt |
| `renders/photo-hero, photo-front, photo-detail` | **STALE**: Blender is not installed here |
| `clash.txt` | rebuilt once: CLASH 0, UNDER MINIMUM 1, NEAR 20 |

The one UNDER MINIMUM is `cv board x rail top`, gap 0.00 against the 0.50
rail band: the same standing finding HEAD carried as `jack board x rail
top` (HEAD had three). Pulling the CV board's top edge down 0.5 would clear
it; the outline was left as the panel-side rule has it, for the owner.

`python3 tools/cad.py check` is red on: the three photographs; the rail-band
finding; and **body** outputs that I did not build - the body `clash` is
marked stale by my `config/clearance.yaml` edit (module set only; the body
set's text is unchanged) and others by the BOM. Never run the body clash;
the lead decides how to re-stamp it.

Not run by me after these edits: `check-staleness.py`, `check-netlist.py`,
`tools/kicad.py check`.

## 9. Open

- Bank the SS-13D07VG4 datasheet; settle `sw_bw.*` from it.
- J-LINK header part: choose the stock part and
  put its leaves in `config/module.yaml` `link` (now `nominal` values from
  the generic 2.54 mm header).
- U-ISO, L-CM-ISO and SW-BW footprints in `hardware/lib` (library engineer).
- U-ESD-SPI distance (section 5.2): accept, or move it to the front face
  between the etherCON's contact rows and J-LED-PANEL.
- The rail-band finding (section 8).
- `README.md` in `mechanical/module/` is rewritten for two boards and the new
  build order; its photographs' captions are unchanged.
