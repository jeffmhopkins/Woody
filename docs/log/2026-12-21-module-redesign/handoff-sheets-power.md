# Hand-off — power board sheets (`sheets-power`, #61 M2)

Written 2026-12-22 by the sheet engineer for the power board. A record: not corpus.

## State

| Thing | State |
|---|---|
| `module/rail-entry`, `instrument-supply`, `umbilical-switch`, `spi-receive` | each has `<circuit>.kicad_sch` (source), an exported `netlist.yaml`, `<circuit>.sch.png`; `schematic.yaml` deleted after the build, as elsewhere |
| `boards/module-power` | root sheet, project, lib tables, `board-netlist.yaml` (65 parts, 54 nets), five renders, README. ERC 0 errors, 2 `multiple_net_names` warnings (ISO_RTN/PWR_GND, GND/DIG_GND: the two names `umbilical-switch`'s ports give one node). No `.kicad_pcb`, no `layout.yaml` |
| `interfaces/spi-link`, `breath-sense-link` | drawn text re-worded only; both `netlist.yaml` byte-identical after export; the controller boards' `board-netlist.yaml` untouched |

## How the sheets were made

`tools/sch.py build` from a generated `schematic.yaml` per circuit ("netlist match: PASS" on all four), then a post step for what `sch.py` has no key for: PWR_FLAGs, the dashed block frames, the isolation barrier (dash-dot line on `instrument-supply`), bold headings, the bought-part fields, a source sheet's title block. Then `tools/kicad.py export` and a semantic compare of the export against the hand netlist (equal on all four). The generators are not in the repository: the sheets are the source now.

## What changed in a circuit, and why

- **No connectivity changed.** Single-pin nets were renamed to their pin's name so the sheet draws them as no-connects and the export matches: rail-entry `BUS_5V_A/B`, `BUS_CV_A/B`, `BUS_GATE_A/B` -> `11`..`16`, `REG3_EN` -> `EN`, `REG3_NC` -> `NC`; instrument-supply `ISO_TRIM` -> `TRIM`; umbilical-switch `FUSE_SHDN` -> `SHDN`, `FUSE_NC4` -> `NC4`, `FUSE_NC13` -> `NC13`; spi-receive `ESD_NC` -> `NC`. No page named any of them.
- Every part has a `Note`; parts that had none got one from their BOM row and page.
- `U-ESD-SPI`: Note and BOM row now say within 5 mm of J-UMBILICAL's contacts, before the series resistors (the page's Layout section already said 5 mm; the row said 10).
- `D-TVS-UMB`: LCSC C353478 is an SMAF body. Now C148216, Littelfuse SMAJ15A, DO-214AC, unidirectional, 15 V `[web lcsc/jlc API, 2026-12-22]`.
- `PTC-ISO`: C21000's maker is RUILON, not PTTC. The banked sheet (`PTTC-SMD1812.pdf`) is PTTC's of the same part number; RUILON's own sheet is not banked. `datasheets/` is not mine: a gap for whoever owns it.
- BOM package cells of `W-SW`, `U-FUSE`, `U-RX` named KiCad stock footprints; they now name the `woody:` ones `handoff-lib.md` chose and the sheets use.
- Each of the four pages got one paragraph naming its sheet as the source.
- `tools/kicad.py`: `UMBILICAL_ALIAS` for `module-power` (`DIG_GND` -> `GND`, `PWR_GND` -> `ISO_RTN`). Without it `check_umbilical` and `check_through` cannot both pass: a KiCad net has one name.
- `docs/reference/tooling.md`: one Coverage row, `boards/module-power`.
- `boards/main-board`: sheet renders and `fab/` re-exported because `breath-sense-link.kicad_sch` (text only) is one of their ledgered inputs. The Gerber and drill diffs are creation dates only.

## J-LINK, as netted on this board

1 AGND_SENSE, 2 BREATH_SENSE, 3 GND, 4 GND, 5 GND, 6 P12, 7 GND, 8 N12, 9 CS_B, 10 3V3, 11 SCLK_B, 12 MOSI_B. `Assembly` = `hand` here (the bought one), MPN empty because the row is `open`. **`hardware/module/module.md`'s J-LINK table still shows the earlier order** and is the CV engineer's file.

## Bought parts

Stock read from the board house's parts API on 2026-12-22. Hand-fitted: `J-PWR-EURO` (C492443), `J-LED-PANEL` (C158012), `J-UMBILICAL` (C368526), `U-ISO` (THL 15-2412WI, C5797253: **none in stock** at the board house), `SW-POWER`, `LED-PANEL`, `J-LINK`. Thinnest machine-fitted stock: `C-DVDT` 560 nF C5360809 (about 3 000), `L-CM-ISO` C2651138 (about 1 800), the two 100 uF electrolytics C729678/C729685 (2 000 to 3 600), `L-ISO-DM` C51349 (about 2 400). C21190, C17520, C49678 and C28323 were taken from sheets already in the repository and not looked up again.

## References and footprints

| Sheet | BOM-style ref | Board ref | Footprint |
|---|---|---|---|
| rail-entry | `C-BULK-P12` | `C1` | `Capacitor_SMD:CP_Elec_6.3x5.8` |
| instrument-supply | `C-ISO-OUTC` | `C10` | `Capacitor_SMD:C_1206_3216Metric` |
| instrument-supply | `C-ISO-OUT` | `C11` | `Capacitor_SMD:CP_Elec_6.3x5.8` |
| umbilical-switch | `C-FUSE-IN` | `C12` | `Capacitor_SMD:C_0805_2012Metric` |
| umbilical-switch | `C-DVDT` | `C13` | `Capacitor_SMD:C_0603_1608Metric` |
| umbilical-switch | `C-FUSE-OUT` | `C14` | `Capacitor_SMD:C_0603_1608Metric` |
| spi-receive | `C-DEC-RX` | `C15` | `Capacitor_SMD:C_0603_1608Metric` |
| spi-receive | `C-RX-SCLK` | `C16` | `Capacitor_SMD:C_0603_1608Metric` |
| spi-receive | `C-RX-MOSI` | `C17` | `Capacitor_SMD:C_0603_1608Metric` |
| spi-receive | `C-RX-CS` | `C18` | `Capacitor_SMD:C_0603_1608Metric` |
| rail-entry | `C-BULK-N12` | `C2` | `Capacitor_SMD:CP_Elec_6.3x5.8` |
| rail-entry | `C-REG3-IN` | `C3` | `Capacitor_SMD:C_0805_2012Metric` |
| rail-entry | `C-REG3-OUT` | `C4` | `Capacitor_SMD:C_0805_2012Metric` |
| instrument-supply | `C-ISO-PRE` | `C5` | `Capacitor_SMD:C_1206_3216Metric` |
| instrument-supply | `C-ISO-BULK` | `C6` | `Capacitor_SMD:CP_Elec_6.3x7.7` |
| instrument-supply | `C-REM` | `C7` | `Capacitor_SMD:C_0603_1608Metric` |
| instrument-supply | `C-ISO-IN` | `C8` | `Capacitor_SMD:C_1206_3216Metric` |
| instrument-supply | `C-ISO-Y` | `C9` | `Capacitor_SMD:C_0805_2012Metric` |
| rail-entry | `D-ISO` | `D1` | `Diode_SMD:D_SMA` |
| rail-entry | `D-P12` | `D2` | `Diode_SMD:D_SMA` |
| rail-entry | `D-N12` | `D3` | `Diode_SMD:D_SMA` |
| umbilical-switch | `LED-PANEL` | `D4` | none: off the board, a stand-in symbol |
| umbilical-switch | `D-UMB-CLAMP` | `D5` | `Diode_SMD:D_SMA` |
| umbilical-switch | `D-TVS-UMB` | `D6` | `Diode_SMD:D_SMA` |
| rail-entry | `PTC-ISO` | `F1` | `woody:Fuse_1812_4532Metric_PTC` |
| rail-entry | `PTC-P12` | `F2` | `woody:Fuse_1812_4532Metric_PTC` |
| rail-entry | `PTC-N12` | `F3` | `woody:Fuse_1812_4532Metric_PTC` |
| (board) | `MECH-PANEL-STANDOFF-MOD` | `H1` | `MountingHole:MountingHole_3.2mm_M3_Pad` |
| (board) | `MECH-PANEL-STANDOFF-MOD` | `H2` | `MountingHole:MountingHole_3.2mm_M3_Pad` |
| (board) | `J-UMBILICAL` | `J1` | `woody:Neutrik_NE8FAV_etherCON_Vertical` |
| (board) | `J-LINK` | `J2` | `Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical` |
| rail-entry | `J-PWR-EURO` | `J3` | `Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical` |
| umbilical-switch | `J-LED-PANEL` | `J4` | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` |
| instrument-supply | `L-CM-ISO` | `L1` | `woody:Filter_Bourns_SRF0905_6.0x9.2mm` |
| instrument-supply | `L-ISO-DM` | `L2` | `Inductor_SMD:L_Sunlord_SWPA6028S` |
| umbilical-switch | `NT-ISO` | `NT1` | `NetTie:NetTie-2_SMD_Pad0.5mm` |
| instrument-supply | `Q-REMOTE` | `Q1` | `Package_TO_SOT_SMD:SOT-23` |
| rail-entry | `R-3V3-BLEED` | `R1` | `Resistor_SMD:R_0603_1608Metric` |
| umbilical-switch | `R-IMON` | `R10` | `Resistor_SMD:R_0603_1608Metric` |
| umbilical-switch | `R-LED-PANEL` | `R11` | `Resistor_SMD:R_0805_2012Metric` |
| spi-receive | `R-PD-SCLK` | `R12` | `Resistor_SMD:R_0603_1608Metric` |
| spi-receive | `R-RX-SCLK` | `R13` | `Resistor_SMD:R_0603_1608Metric` |
| spi-receive | `R-OUT-SCLK` | `R14` | `Resistor_SMD:R_0603_1608Metric` |
| spi-receive | `R-PD-MOSI` | `R15` | `Resistor_SMD:R_0603_1608Metric` |
| spi-receive | `R-RX-MOSI` | `R16` | `Resistor_SMD:R_0603_1608Metric` |
| spi-receive | `R-OUT-MOSI` | `R17` | `Resistor_SMD:R_0603_1608Metric` |
| spi-receive | `R-PU-CS` | `R18` | `Resistor_SMD:R_0603_1608Metric` |
| spi-receive | `R-RX-CS` | `R19` | `Resistor_SMD:R_0603_1608Metric` |
| instrument-supply | `R-REM-SER` | `R2` | `Resistor_SMD:R_1206_3216Metric` |
| spi-receive | `R-OUT-CS` | `R20` | `Resistor_SMD:R_0603_1608Metric` |
| instrument-supply | `R-REM-PU` | `R3` | `Resistor_SMD:R_0603_1608Metric` |
| instrument-supply | `R-REM-PD` | `R4` | `Resistor_SMD:R_0603_1608Metric` |
| instrument-supply | `R-ISO-BLEED` | `R5` | `Resistor_SMD:R_1206_3216Metric` |
| umbilical-switch | `R-UV-HI` | `R6` | `Resistor_SMD:R_0603_1608Metric` |
| umbilical-switch | `R-UV-LO` | `R7` | `Resistor_SMD:R_0603_1608Metric` |
| umbilical-switch | `R-MODE` | `R8` | `Resistor_SMD:R_0603_1608Metric` |
| umbilical-switch | `R-ILIM` | `R9` | `Resistor_SMD:R_0603_1608Metric` |
| instrument-supply | `SW-POWER` | `SW1` | none: off the board, a stand-in symbol |
| instrument-supply | `W-SW-A` | `TP1` | `woody:SolderWirePad_1x01_Drill1.0mm_Pad2.0mm` |
| instrument-supply | `W-SW-B` | `TP2` | `woody:SolderWirePad_1x01_Drill1.0mm_Pad2.0mm` |
| rail-entry | `U-REG-3V3` | `U1` | `Package_TO_SOT_SMD:SOT-23-5` |
| instrument-supply | `U-ISO` | `U2` | `woody:Converter_DCDC_TRACO_THL15-THN15-xxxxWI_THT` |
| umbilical-switch | `U-FUSE` | `U3` | `woody:Texas_PWP0016A_HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask3.3x3.3mm_ThermalVias` |
| spi-receive | `U-RX` | `U4` | `woody:Texas_DCU0008A_VSSOP-8_2.3x2mm_P0.5mm` |
| spi-receive | `U-ESD-SPI` | `U5` | `Package_TO_SOT_SMD:SOT-23-6` |

## Red, and whose

- `tools/kicad.py check`: `through: J-LINK joins module-cv and module-power, but there is no board module-cv` - the CV board's.
- `tools/check-staleness.py`: see the commit's gate output; nothing of it is from these sheets beyond what is listed in the final report.
