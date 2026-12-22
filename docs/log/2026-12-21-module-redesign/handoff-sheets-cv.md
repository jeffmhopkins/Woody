# Hand-over: the CV board's sheets and board project (2026-12-22, issue #61, M2)

Branch `sheets-cv`, cut from `claude/project-thread-hhgg55` at `7a1168ad`.
Provenance: `[repo]` read from this tree, `[test]` a command run here,
`[web]` with its URL.

## What exists now

| Thing | State |
|---|---|
| `hardware/module/{cv-supply,dac,pitch-out,mod-out,breath-receive,breath-shape}/<c>.kicad_sch` | Source (ADR 0019). Built by `tools/sch.py build` from a `schematic.yaml`, `netlist match: PASS` on all six `[test]`; then fields set, `tools/kicad.py export`, `render`. Each exported `netlist.yaml` equals the hand-written one in every port, part (value, row, pins, note) and net `[test: yaml compare]` |
| `schematic.yaml` | Removed from all six, as the migrated circuits did. The scripts that wrote them are kept beside this file in `sheets-cv-gen/` as a record: they are not tools and nothing runs them |
| `hardware/boards/module-cv/` | Root sheet (six sheets once each, `J7` = `J-LINK`), `.kicad_pro`, both library tables, `board-netlist.yaml` (136 parts), seven page renders, README. ERC: 0 errors, 0 warnings `[test: tools/kicad.py export hardware/boards/module-cv]`. No `.kicad_pcb`, no `layout.yaml` |

Paper: `breath-shape` is A2, `mod-out` and `breath-receive` A3, the rest A4.
All six were looked at as PNGs and re-placed until nothing overlapped.

## Reference designators and footprints

Opened alone, a sheet shows a part under its circuit name; through the
board project it shows the board reference. Units of one package share a
reference (`U-QC` is `U5` five times).

### `cv-supply`

| Circuit name | Board ref | Footprint |
|---|---|---|
| `R-FILT-P12` | `R1` | `Resistor_SMD:R_0805_2012Metric` |
| `C-BULK-P12A-1` | `C1` | `Capacitor_SMD:C_1206_3216Metric` |
| `C-BULK-P12A-2` | `C2` | `Capacitor_SMD:C_1206_3216Metric` |
| `U-REG-AVDD` | `U1` | `woody:Texas_DGN0008D_HVSSOP-8-1EP_3x3mm_P0.65mm_EP2x2.94mm_Mask1.57x1.89mm` |
| `C-NR` | `C3` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-FB-TOP` | `R2` | `Resistor_SMD:R_0603_1608Metric` |
| `C-FF` | `C4` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-FB-BOT` | `R3` | `Resistor_SMD:R_0603_1608Metric` |
| `C-REG-OUT` | `C5` | `Capacitor_SMD:C_1206_3216Metric` |
| `R-FILT-N12` | `R4` | `Resistor_SMD:R_0805_2012Metric` |
| `C-BULK-N12A-1` | `C6` | `Capacitor_SMD:C_1206_3216Metric` |
| `C-BULK-N12A-2` | `C7` | `Capacitor_SMD:C_1206_3216Metric` |
| `R-VIO` | `R5` | `Resistor_SMD:R_0603_1608Metric` |
| `C-VIO` | `C8` | `Capacitor_SMD:C_0603_1608Metric` |

### `dac`

| Circuit name | Board ref | Footprint |
|---|---|---|
| `U-DAC` | `U2` | `woody:Texas_RTE0016D_WQFN-16-1EP_3x3mm_P0.5mm_EP0.8x0.8mm` |
| `C-DEC-AVDD` | `C9` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-BULK-AVDD` | `C10` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-REF` | `C11` | `Capacitor_SMD:C_0603_1608Metric` |

### `pitch-out`

| Circuit name | Board ref | Footprint |
|---|---|---|
| `U-PITCH` | `U3` | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` |
| `R-AA-PITCH` | `R6` | `Resistor_SMD:R_0603_1608Metric` |
| `C-AA-PITCH` | `C12` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-FB-PITCH` | `C13` | `Capacitor_SMD:C_0603_1608Metric` |
| `RN-PITCH` | `RN1` | `woody:Texas_DDF0008A_SOT-23-8_1.6x2.9mm_P0.65mm` |
| `R-ISO-PITCH` | `R7` | `Resistor_SMD:R_1206_3216Metric` |
| `C-JACK-PITCH` | `C14` | `Capacitor_SMD:C_0603_1608Metric` |
| `D-ESD-PITCH` | `D1` | `Diode_SMD:D_SOD-323` |
| `J-PITCH` | `J8` | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` |
| `R-VREF-IN` | `R8` | `Resistor_SMD:R_0603_1608Metric` |
| `C-VREF-IN` | `C15` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-DEC-PITCH-P` | `C16` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-DEC-PITCH-N` | `C17` | `Capacitor_SMD:C_0603_1608Metric` |

### `mod-out`

| Circuit name | Board ref | Footprint |
|---|---|---|
| `R-TAP-TOP` | `R9` | `Resistor_SMD:R_0603_1608Metric` |
| `R-TAP-BOT` | `R10` | `Resistor_SMD:R_0603_1608Metric` |
| `C-TAP` | `C18` | `Capacitor_SMD:C_0603_1608Metric` |
| `U-QB` | `U4` | `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` |
| `R-IN-MOD1` | `R11` | `Resistor_SMD:R_0603_1608Metric` |
| `R-FB-MOD1` | `R12` | `Resistor_SMD:R_0603_1608Metric` |
| `C-FB-MOD1` | `C19` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-OUT-MOD1` | `R13` | `Resistor_SMD:R_1206_3216Metric` |
| `C-JACK-MOD1` | `C20` | `Capacitor_SMD:C_0603_1608Metric` |
| `D-ESD-MOD1` | `D2` | `Diode_SMD:D_SOD-323` |
| `J-MOD1` | `J9` | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` |
| `R-IN-MOD2` | `R14` | `Resistor_SMD:R_0603_1608Metric` |
| `R-FB-MOD2` | `R15` | `Resistor_SMD:R_0603_1608Metric` |
| `C-FB-MOD2` | `C21` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-OUT-MOD2` | `R16` | `Resistor_SMD:R_1206_3216Metric` |
| `C-JACK-MOD2` | `C22` | `Capacitor_SMD:C_0603_1608Metric` |
| `D-ESD-MOD2` | `D3` | `Diode_SMD:D_SOD-323` |
| `J-MOD2` | `J10` | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` |
| `R-IN-MOD3` | `R17` | `Resistor_SMD:R_0603_1608Metric` |
| `R-FB-MOD3` | `R18` | `Resistor_SMD:R_0603_1608Metric` |
| `C-FB-MOD3` | `C23` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-OUT-MOD3` | `R19` | `Resistor_SMD:R_1206_3216Metric` |
| `C-JACK-MOD3` | `C24` | `Capacitor_SMD:C_0603_1608Metric` |
| `D-ESD-MOD3` | `D4` | `Diode_SMD:D_SOD-323` |
| `J-MOD3` | `J11` | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` |
| `R-IN-MOD4` | `R20` | `Resistor_SMD:R_0603_1608Metric` |
| `R-FB-MOD4` | `R21` | `Resistor_SMD:R_0603_1608Metric` |
| `C-FB-MOD4` | `C25` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-OUT-MOD4` | `R22` | `Resistor_SMD:R_1206_3216Metric` |
| `C-JACK-MOD4` | `C26` | `Capacitor_SMD:C_0603_1608Metric` |
| `D-ESD-MOD4` | `D5` | `Diode_SMD:D_SOD-323` |
| `J-MOD4` | `J12` | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` |
| `C-DEC-QB-P` | `C27` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-DEC-QB-N` | `C28` | `Capacitor_SMD:C_0603_1608Metric` |

### `breath-receive`

| Circuit name | Board ref | Footprint |
|---|---|---|
| `R-RX-BREATH` | `R23` | `Resistor_SMD:R_0603_1608Metric` |
| `D-RX-BREATH` | `D6` | `Package_TO_SOT_SMD:SOT-23` |
| `R-RX-BIAS-BREATH` | `R24` | `Resistor_SMD:R_0603_1608Metric` |
| `C-RX-CM-BREATH` | `C29` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-RX-AGND` | `R25` | `Resistor_SMD:R_0603_1608Metric` |
| `D-RX-AGND` | `D7` | `Package_TO_SOT_SMD:SOT-23` |
| `R-RX-BIAS-AGND` | `R26` | `Resistor_SMD:R_0603_1608Metric` |
| `C-RX-CM-AGND` | `C30` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-RX-DIFF` | `C31` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-RX-BW-NARROW` | `C32` | `Capacitor_SMD:C_0805_2012Metric` |
| `C-RX-BW-MID` | `C33` | `Capacitor_SMD:C_0603_1608Metric` |
| `SW-BW` | `SW1` | `woody:SW_Slide_SP3T_Vertical_Shouhan_SS-13D07VG4` |
| `R-RX-BLEED-NARROW` | `R27` | `Resistor_SMD:R_0603_1608Metric` |
| `R-RX-BLEED-MID` | `R28` | `Resistor_SMD:R_0603_1608Metric` |
| `U-INAMP` | `U5` | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` |
| `C-DEC-RX-P` | `C34` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-DEC-RX-N` | `C35` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-RX-REF` | `C36` | `Capacitor_SMD:C_0603_1608Metric` |

### `breath-shape`

| Circuit name | Board ref | Footprint |
|---|---|---|
| `U-QC` | `U6` | `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` |
| `U-BR-OUT` | `U7` | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` |
| `R-REF5-IN` | `R29` | `Resistor_SMD:R_0603_1608Metric` |
| `C-REF5-IN` | `C37` | `Capacitor_SMD:C_1206_3216Metric` |
| `R-REF5-FB` | `R30` | `Resistor_SMD:R_0603_1608Metric` |
| `R-REF5-G` | `R31` | `Resistor_SMD:R_0603_1608Metric` |
| `R-BR-FILT` | `R32` | `Resistor_SMD:R_0603_1608Metric` |
| `C-BR-FILT` | `C38` | `Capacitor_SMD:C_0805_2012Metric` |
| `POT-GAIN` | `RV1` | `woody:Potentiometer_SongHuei_R0904N_Single_Vertical` |
| `R-GAIN-PAR` | `R33` | `Resistor_SMD:R_0603_1608Metric` |
| `R-GAIN-FLOOR` | `R34` | `Resistor_SMD:R_0603_1608Metric` |
| `R-GAIN-W` | `R35` | `Resistor_SMD:R_0603_1608Metric` |
| `R-GAIN-G` | `R36` | `Resistor_SMD:R_0603_1608Metric` |
| `R-GAIN-FB` | `R37` | `Resistor_SMD:R_0603_1608Metric` |
| `D-GAIN-B` | `D8` | `Diode_SMD:D_SOD-123` |
| `D-GAIN-A` | `D9` | `Diode_SMD:D_SOD-123` |
| `R-SQ-LIN` | `R38` | `Resistor_SMD:R_0603_1608Metric` |
| `R-SQ-A1` | `R39` | `Resistor_SMD:R_0603_1608Metric` |
| `R-SQ-B1` | `R40` | `Resistor_SMD:R_0603_1608Metric` |
| `D-SQ-1` | `D10` | `Diode_SMD:D_SOD-123` |
| `R-SQ-A2` | `R41` | `Resistor_SMD:R_0603_1608Metric` |
| `R-SQ-B2` | `R42` | `Resistor_SMD:R_0603_1608Metric` |
| `D-SQ-2` | `D11` | `Diode_SMD:D_SOD-123` |
| `R-SQ-A3` | `R43` | `Resistor_SMD:R_0603_1608Metric` |
| `R-SQ-B3` | `R44` | `Resistor_SMD:R_0603_1608Metric` |
| `D-SQ-3` | `D12` | `Diode_SMD:D_SOD-123` |
| `R-SQ-FB` | `R45` | `Resistor_SMD:R_0603_1608Metric` |
| `C-SQ-FB` | `C39` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-LOG-N` | `R46` | `Resistor_SMD:R_0603_1608Metric` |
| `R-LOG-S` | `R47` | `Resistor_SMD:R_0603_1608Metric` |
| `R-LOG-FB` | `R48` | `Resistor_SMD:R_0603_1608Metric` |
| `C-LOG-FB` | `C40` | `Capacitor_SMD:C_0603_1608Metric` |
| `POT-RESP` | `RV2` | `woody:Potentiometer_SongHuei_R0904N_Single_Vertical` |
| `R-CURVE-CCW` | `R49` | `Resistor_SMD:R_0603_1608Metric` |
| `R-CURVE-CW` | `R50` | `Resistor_SMD:R_0603_1608Metric` |
| `C-CURVE-W` | `C41` | `Capacitor_SMD:C_0603_1608Metric` |
| `POT-OFFSET` | `RV3` | `woody:Potentiometer_SongHuei_R0904N_Single_Vertical` |
| `C-OFF-W` | `C42` | `Capacitor_SMD:C_1206_3216Metric` |
| `R-OFF-G` | `R51` | `Resistor_SMD:R_0603_1608Metric` |
| `R-OFF-FB` | `R52` | `Resistor_SMD:R_0603_1608Metric` |
| `C-OFF-FB` | `C43` | `Capacitor_SMD:C_1206_3216Metric` |
| `R-OUT-G` | `R53` | `Resistor_SMD:R_0603_1608Metric` |
| `R-OUT-FB` | `R54` | `Resistor_SMD:R_0603_1608Metric` |
| `C-OUT-FB` | `C44` | `Capacitor_SMD:C_0603_1608Metric` |
| `R-OUT-BREATH` | `R55` | `Resistor_SMD:R_1206_3216Metric` |
| `C-JACK-BREATH` | `C45` | `Capacitor_SMD:C_0603_1608Metric` |
| `D-ESD-BREATH` | `D13` | `Diode_SMD:D_SOD-323` |
| `J-BREATH` | `J13` | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` |
| `C-DEC-QC-P` | `C46` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-DEC-QC-N` | `C47` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-DEC-BO-P` | `C48` | `Capacitor_SMD:C_0603_1608Metric` |
| `C-DEC-BO-N` | `C49` | `Capacitor_SMD:C_0603_1608Metric` |

### Board level

| Circuit name | Board ref | Footprint |
|---|---|---|
| `J-LINK` | `J7` | `Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical` |

## What changed in a circuit, and why

| Circuit / file | Change | Why |
|---|---|---|
| `module.md`, ADR 0032, `hardware/module/bom.csv` | J-LINK re-ordered once (table on `module.md`); the CV board's instance is `Assembly none` | The coordinator's allocation from the placement study |
| `breath-receive` (page, BOM, netlist via the sheet, `sim/sims.yaml` source text) | `SW-BW` is the vertical SHOU HAN SS-13D07VG4, LCSC C2681578, hand-assembled | The knob must stand off the rear face. Stock at JLCPCB 28,596 `[web https://cart.jlcpcb.com/shoppingCart/smtGood/getComponentDetail?componentCode=C2681578, 2026-12-22]` |
| `hardware/lib` | New footprint `SW_Slide_SP3T_Vertical_Shouhan_SS-13D07VG4`, symbol `SW_SP3T_SS13D07VG4`, STEP model; the SK13D07VG5 footprint, symbol and model removed (nothing used them) | As above. Drawn from the maker's drawing, `datasheets/connectors/SHOUHAN-SS-13D07VG4.pdf` p.4; EasyEDA's footprint for C2681578 could not be fetched (HTTP 403) |
| `breath-shape` | Net `OFF` is `OFF_OUT` (netlist, page drawing and two formulas, two comment lines in `sim/shape.lib`) | `OFF` is a YAML boolean. The deck's own node name did not change |
| `breath-receive`, `cv-supply` notes | "J-LINK's BREATH_SENSE pin" and the like instead of pin numbers | So the notes do not restate the allocation |
| All six sheets | A lone named pin (`REG_DNC`, `DAC_SDO`, `DAC_SPARE7`, `RN_SUB8`, the jacks' `*_TN`, `BW_WIDE`, `INAMP_RG1/2`) has its label **and** a no-connect flag | The label keeps the net's name through `kicad.py export`; without the flag the board's ERC reports `label_dangling` |
| All six sheets | No `PWR_FLAG` on a circuit sheet; four on the board root (`GND`, `P12A`, `N12A`, `VIO`) | `sch.py` puts a flag group on every sheet with a supplied rail; on a board two flags on one net are an ERC error (`pin_to_pin`, power output to power output). `AVDD` needs none: the regulator's OUT pin drives it |
| Rails inside a sheet | Power symbols (stock `power:` symbols with the net's name as value) and one hierarchical label per rail port | The earlier migrated sheets put a hierarchical label on every supply pin; with 80 parts that buries the drawing |

Nothing electrical changed: no value, no connection.

## Bought-part fields

`Manufacturer`, `MPN`, `LCSC`, `Assembly` on every part, read from the BOM
rows' notes (`sheets-cv-gen/fields.py`). By hand, because the row does not
spell them that way: the six jacks (`Qingpu` / `WQP-PJ398SM`, hand — the
name is the stock KiCad footprint's `[repo]`), the three pots (the order
codes in their rows' notes, hand). `J-LINK` on this board: all four empty
but `Assembly none`, `in_bom no`.

Stock at JLCPCB was read for every LCSC number on the six fragments on
2026-12-22 `[web: the endpoint above, one request per number]`; every number
resolved to the MPN its row names. Thin: C705732 (R-SQ-B3) 11, C52995515
(RN-PITCH, RES21A10DDFR) 29, C705770 (R-FB-TOP) 786, C705797 (R-SQ-B1) 1921,
C4261071 (the jacks' 1k pulse resistors) 1967. `handoff-lib.md` planned
RN-PITCH for hand assembly because it found no EasyEDA footprint; JLCPCB
lists the part, so its row's `machine` stands, with 29 in stock.

## The library engineer's three hand-overs

Applied: `lib-models.patch` to `tools/lib-models.py` (`--check` passes),
the nine models added to `tools/setup-env.sh` and installed here, eighteen
rows appended to `hardware/lib/jlc-rotation.csv` with their evidence banked
(`datasheets/.manifest-R64-module-redesign.csv`; `verify-datasheets.py`:
0 problems). The C353478 row keeps its SMAF caveat in its evidence text.

**Consequence:** `jlc-rotation.csv` is an input of every board's fabrication
set, so `kicad.py check` reported the five instrument boards' `fab/` stale.
All five were re-rendered (`tools/pcb.py render`); the Gerbers differ in
their creation-date lines only `[test: git diff]`.

## Tooling

- `tools/sch.py`: one line. A two-pin part turned 180 degrees had its
  reference and value plotted upside down; the field angle is now 0 for that
  rotation.
- **A trap in hand-written `schematic.yaml` wires:** a wire END landing in the
  middle of another wire, with a junction, leaves the far pin off the net in
  `kicad-cli`'s netlist. Wires must be broken at every T
  (`sheets-cv-gen/draw.py`, `split`). `sch.py`'s parity check catches it.
- No tool writes a board's root sheet or a board's references into the
  circuit sheets; `sheets-cv-gen/board.py` did both here.

## Not done, and whose

| Item | Whose |
|---|---|
| `kicad.py check`: "J-LINK joins module-cv and module-power, but there is no board module-power" | The power board's sheets (`sheets-power`); clears when both merge |
| `config/module.yaml` `sw_bw.*` still `tbd`, and its comment still says the vertical part's sheet is not banked | Mechanical: editing it stales the module CAD's renders, which cannot be rebuilt here |
| `SW-BW`'s terminal order and whether it shorts between positions | `breath-receive.md`, *Open items* |
| Layout | #61 |
| `check-staleness.py` cad: the sixteen `photo-*` outputs stale on `tools/lib-models.py` | Needs Blender, which is not installed here |
| `check-staleness.py` cad: the eight `fab-pdf-*` outputs stale on `hardware/bom.csv` | Whoever merges the last branch that moves `bom.csv`: `python3 tools/cad.py build fab-pdf-plate-top ...` takes 25 s. Rebuilt and reverted here, because every module branch moves `bom.csv` and the PDFs would conflict |
| `check-staleness.py` cad: `clash`, the three `module-photo-*`, and `module-clash` under minimum | Stale or red before this branch: `config/clearance.yaml`, `config/body.yaml`, `config/module.yaml` are not touched here |
