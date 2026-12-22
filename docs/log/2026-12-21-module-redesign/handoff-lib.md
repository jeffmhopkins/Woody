# Handoff: library (issue #61, module redesign)

2026-12-22. Every part of the ten module circuits and of the board level has a symbol, a
footprint and a 3D model. Nothing is committed. Provenance marks: `[ds]` a data sheet
page I read, `[jlc]` JLC's library footprint for that LCSC number (EasyEDA API, fetched
2026-12-22, files in `/home/user/keep/easyeda-bank/`), `[model]` the bounding box of the 3D model,
`[calc]`, `[test]` a command I ran, `[from memory]`.

## 1. What was written

Under `hardware/lib/` (all untracked or modified, none committed):

| Item | Kind | For |
|---|---|---|
| `woody.pretty/Converter_DCDC_TRACO_THL15-THN15-xxxxWI_THT` + `woody.3dshapes/Traco_THL15WI.step` + symbol `THL15-xxxxWI` | new | U-ISO |
| `woody.pretty/SW_Slide_SP3T_Angled_Shouhan_SK13D07VG5` + `woody.3dshapes/Shouhan_SK13D07VG5.step` + symbol `SW_SP3T_SK13D07VG5` | new | SW-BW |
| `woody.pretty/Texas_DDF0008A_SOT-23-8_1.6x2.9mm_P0.65mm` + symbol `RES21AxxDDF` | KiCad's outline, TI's lands | RN-PITCH |
| `woody.pretty/Texas_DCU0008A_VSSOP-8_2.3x2mm_P0.5mm` | KiCad's outline, TI's lands | U-RX |
| `woody.pretty/Texas_DGN0008D_HVSSOP-8-1EP_3x3mm_P0.65mm_EP2x2.94mm_Mask1.57x1.89mm` + symbol `TPS7A4901DGN` | KiCad's outline, TI's lands | U-REG-AVDD |
| `woody.pretty/Texas_PWP0016A_HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask3.3x3.3mm_ThermalVias` | new land pattern | U-FUSE |
| `woody.pretty/Texas_RTE0016D_WQFN-16-1EP_3x3mm_P0.5mm_EP0.8x0.8mm` + symbol `DAC80508xRTE` | KiCad's footprint, model swapped | U-DAC |
| `woody.pretty/Filter_Bourns_SRF0905_6.0x9.2mm` + `woody.3dshapes/Bourns_SRF0905.step` | KiCad's footprint, model drawn | L-CM-ISO |
| `woody.pretty/Fuse_1812_4532Metric_PTC` + `woody.3dshapes/PTC_1812_4532Metric.step` | KiCad's footprint, model drawn | PTC-RAIL, PTC-ISO |
| `woody.pretty/SolderWirePad_1x01_Drill1.0mm_Pad2.0mm` | new, no model | W-SW (two) |
| symbols `TPS709xxDBV`, `TPD4E1U06DBV`, `AD8226xR` | new | U-REG-3V3, U-ESD-SPI, U-INAMP |
| `woody.pretty/Potentiometer_SongHuei_R0904N_Single_Vertical` | EXISTING, one block appended: it named no 3D model; now the banked `datasheets/connectors/SONGHUEI-R0904N-L25-BADPIXEL-3D.step` | POT-* |
| `hardware/lib/README.md` | eight rows added to its table | |

Outside the repository, for the lead (I may not edit `tools/`, `datasheets/` or a ledgered file):

- `/home/user/keep/lib-models.patch` — adds `traco_thl15wi`, `shouhan_sk13d07vg5`, `ptc_1812`, `bourns_srf0905` to
  `tools/lib-models.py`. `git apply --check` passes `[test]`. **Until it is applied the four new STEP files are
  not known to `tools/lib-models.py --check`** (it passes, 7 ok, because it does not look at them); with the
  patch it reports 11 ok `[test]`.
- `/home/user/keep/setup-env-new-models.txt` — nine KiCad models the new boards name that `tools/setup-env.sh` does not
  install yet (each returns 200 at `kicad-packages3D` tag 9.0.0 `[test]`; copies in `/home/user/keep/3dmodels/`).
  Without them `tools/pcb.py render` refuses the board.
- `/home/user/keep/jlc-rotation-new-rows.csv` — 18 proposed rows for `hardware/lib/jlc-rotation.csv`, and the 22
  footprint files they cite, named for banking, in `/home/user/keep/easyeda-bank/`. **I did not add the rows**:
  that file is ledgered into every board's `fab/` in `hardware/SHEETS.csv`, so one new row makes every board
  stale, and its evidence column must name a file banked under `datasheets/`, which is not mine to write.
- `/home/user/keep/libgen/` — `gen_fp.py` and `gen_sym.py` (rerunnable; they wrote every item above), `jlcrot.py`
  (the rotation measurement), `fpdump.py`, `pot_model.py` (a note).
- `/home/user/keep/ds/` — the maker's sheets read here. None is banked in `datasheets/` yet: the symbols'
  `Datasheet` fields are maker URLs (`~` for the switch), to be changed to banked paths when they are.

## 2. Part table

Height is the part's greatest height above the board. `rot` is the proposed `jlc-rotation.csv` value
(existing rows marked "has row"); "-" = hand-fitted or not a placed part. Stock libraries are KiCad 9.0.9's.

### ICs and semiconductors

| BOM ref | MPN | Symbol | Footprint | 3D model | Height mm | LCSC | rot | Verified against |
|---|---|---|---|---|---|---|---|---|
| U-DAC | DAC80508MRTER | `woody:DAC80508xRTE` | `woody:Texas_RTE0016D_WQFN-16-1EP_3x3mm_P0.5mm_EP0.8x0.8mm` | KiCad `WQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm` | 0.8 max `[ds]` | C2679529 | -90 | `ti_dac80508.pdf` p.5 pins, p.53 outline RTE0016D, p.54 lands 0.6 x 0.24 and 0.8 thermal land; `[jlc]` 0.03 mm |
| U-REG-AVDD | TPS7A4901DGNR | `woody:TPS7A4901DGN` | `woody:Texas_DGN0008D_HVSSOP-8-1EP_…` | KiCad `MSOP-8-1EP_3x3mm_P0.65mm_EP1.68x1.88mm` | 1.1 max `[ds]` | C16430 | -90 | `ti_tps7a49.pdf` p.4 pins, p.29/30 DGN0008D, p.32/33 DGN0008G; `[jlc]` 0.00 mm |
| U-PITCH, U-BR-OUT | OPA2192IDR | `Amplifier_Operational:OPA2197xD` | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | KiCad, same name | 1.75 max `[ds]` | C110074 | -90 | `ti_opa2192.pdf` pin configuration (D package: 1 OUT A, 2 -IN A, 3 +IN A, 4 V-, 5 +IN B, 6 -IN B, 7 OUT B, 8 V+) and D0008A; `[jlc]` 0.12 mm |
| U-QB, U-QC | OPA4197IDR | `Amplifier_Operational:OPA4197xD` | `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` | KiCad, same name | 1.75 max `[ds]` | C2058532 | -90 | `ti_opa2197.pdf` (OPAx197) pin configuration, D0014A; `[jlc]` 0.14 mm |
| U-INAMP | AD8226ARZ | `woody:AD8226xR` | `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | KiCad, same name | 1.75 max `[ds]` | C34250 (-R7 reel) | -90 | `lcscmirror_adi_AD8226.pdf` p.8 pins, R-8 outline; `[jlc]` 0.23 mm |
| RN-PITCH | RES21A10DDFR | `woody:RES21AxxDDF` | `woody:Texas_DDF0008A_SOT-23-8_1.6x2.9mm_P0.65mm` | KiCad `TSOT-23-8` | 1.1 max `[ds]` | C52995515: NOT in JLC's library | none | `ti_res21a.pdf` p.3 pins, p.47 outline, p.48 lands. No `[jlc]` check possible |
| U-REG-3V3 | TPS70933DBVR | `woody:TPS709xxDBV` | `Package_TO_SOT_SMD:SOT-23-5` | KiCad, same name | 1.45 max `[ds]` | C89347 | 180 | `ti_tps709.pdf` pins (DBV: 1 IN, 2 GND, 3 EN, 4 NC, 5 OUT), p.33/34 DBV0005A; `[jlc]` 0.20 mm |
| U-FUSE | TPS26600PWPR | `Power_Management:TPS26600PWP` | `woody:Texas_PWP0016A_HTSSOP-16-1EP_…_ThermalVias` | KiCad `TSSOP-16-1EP_4.4x5mm_P0.65mm` | 1.2 max `[ds]` | C544399 | -90 | `tps2660.pdf` pins, p.52 outline, p.53 lands, p.54 stencil; `[jlc]` 0.03 mm |
| U-ESD-SPI | TPD4E1U06DBVR | `woody:TPD4E1U06DBV` | `Package_TO_SOT_SMD:SOT-23-6` | KiCad, same name | 1.45 max `[ds]` | C124691 | 180 | `ti_tpd4e1u06.pdf` pins (1 D1+, 2 GND, 3 D2+, 4 D2-, 5 NC, 6 D1-), p.18/19 DBV0006A; `[jlc]` 0.21 mm |
| U-RX | SN74LVC3G17DCUR | `74xGxx:74LVC3G17` | `woody:Texas_DCU0008A_VSSOP-8_2.3x2mm_P0.5mm` | KiCad `VSSOP-8_2.3x2mm_P0.5mm` | 0.9 max `[ds]` | C68245 | 180 | `ti_sn74lvc3g17.pdf` pins, p.24 outline, p.25 lands; `[jlc]` 0.00 mm |
| Q-REMOTE | 2N7002K | `Transistor_FET:2N7002K` | `Package_TO_SOT_SMD:SOT-23` | KiCad, same name | 1.00 nominal `[ds 2n7002k-onsemi.pdf, case 318 title: 2.90 x 1.30 x 1.00]`; 1.20 `[model]` | C116584 | 180 | 1 G, 2 S, 3 D; `[jlc]` 0.08 mm |
| D-RX-CLAMP | BAV199 | `Device:D_Dual_Series_AKC` | `Package_TO_SOT_SMD:SOT-23` | KiCad, same name | 1.1 max `[ds]` | C40919 | 180 | `lcscmirror_nexperia_BAV199.pdf` pinning (1 anode, 2 cathode, 3 common) and SOT23 outline (A 0.9-1.1); `[jlc]` 0.22 mm |
| D-ESD-CV | PESD15VL1BA | `Device:D_TVS` | `Diode_SMD:D_SOD-323` | KiCad, same name | 1.10 `[model]` | C85378 | has row (0) | `datasheets/discrete-and-power/NEXPERIA-PESD15VL1BA.pdf`; bidirectional, no polarity |
| D-SHAPE | 1N4148W | `Device:D` (or `Diode:1N4148W`) | `Diode_SMD:D_SOD-123` | KiCad, same name | 1.25 `[model]` | C81598 | has row (0) | banked `SEMTECH-1N4148W-SOD123.pdf`; existing row |
| D-RAIL, D-UMB-CLAMP | SS14 (MDD) | `Device:D_Schottky` | `Diode_SMD:D_SMA` | KiCad, same name | 2.22 `[model]`; SMA family 2.29 max `[ds LITTELFUSE-SMAJ, dim D 0.090 in]` | C2480 | 0 | `[jlc]` pad 1 = K at -x. The existing row C47460 is Vishay's SS14-E3: a different LCSC number, so this part needs its own row |
| D-TVS-UMB | SMAJ15A | `Device:D_TVS` uni: use `Device:D_Zener` or `Diode:SMAJ15A` (see 4.6) | `Diode_SMD:D_SMA` | KiCad, same name | 2.29 max `[ds]` | **see 4.5**: C148216 has a row (0) and is a true SMA; C353478 is an SMAF | 0 | `datasheets/discrete-and-power/LITTELFUSE-SMAJ-SERIES-SMAJ15A.pdf` |

### Passives

| BOM ref | Part | Symbol | Footprint | 3D model | Height mm | LCSC | rot | Verified against |
|---|---|---|---|---|---|---|---|---|
| every 0603 resistor | per fragment | `Device:R` | `Resistor_SMD:R_0603_1608Metric` | KiCad, same name | 0.45 `[model]`; 0.55 max `[from memory]` | per the row | not needed (2 pads) | stock, in use on the main board |
| R-RAIL-FILT, R-LED-PANEL | 0805 resistor | `Device:R` | `Resistor_SMD:R_0805_2012Metric` | same | 0.45 `[model]` | | | |
| R-OUT-CV, R-ISO-BLEED, R-REM-SER | 1206 resistor (R-OUT-CV: ERJ-P08) | `Device:R` | `Resistor_SMD:R_1206_3216Metric` | same | 0.55 `[model]` | C4261071 (ERJ-P08F1001V) | | `[jlc]` R1206, pads at +-1.48 |
| every 0603 capacitor | per fragment | `Device:C` | `Capacitor_SMD:C_0603_1608Metric` | same (NOT installed: list in section 1) | 0.80 `[model]`; 0.95 max for 1 uF parts `[from memory]` | | | |
| C-RX-BW-NARROW, C-BR-FILT, C-REG3-IN, C-REG3-OUT, C-FUSE-IN, C-ISO-Y | 0805 capacitor | `Device:C` | `Capacitor_SMD:C_0805_2012Metric` | same | 1.25 `[model]`; 1.45 max `[from memory]` | | | |
| C-BULK-10U, C-C0G-100N, C-ISO-CER, C-ISO-OUTC | 1206 capacitor | `Device:C` | `Capacitor_SMD:C_1206_3216Metric` | same | 1.60 `[model]`; 10 uF and 4.7 uF 50 V parts reach 1.8-1.9 `[from memory]`: read the chosen part's sheet before these go under the jack tails | | | |
| C-BULK-RAIL, C-ISO-OUT | UCM1E101MCL1GS | `Device:C_Polarized` | `Capacitor_SMD:CP_Elec_6.3x5.8` | same | 5.8 `[ds NICHICON-UCM p.1 size table: 6.3 x 5.8]` | C729678 | has row (0) | banked sheet; existing row |
| C-ISO-BULK | UCM1H101MCL1GS | `Device:C_Polarized` | `Capacitor_SMD:CP_Elec_6.3x7.7` | same | 7.7 `[ds, same table]` | C729685 | 0 | `[jlc]` the same JLC package and + marks as C729678 |
| L-ISO-DM | SWPA6028S220MT | `Device:L` | `Inductor_SMD:L_Sunlord_SWPA6028S` | same | 2.8 `[model]`; the series name's 28 = 2.8 max `[from memory]` | C51349 | 0 | banked `SUNLORD-SWPA-SERIES-SWPA6028S220MT.pdf` (not re-read); `[jlc]` pads at +-2.6 |
| L-CM-ISO | SRF0905-102Y | `Device:L_Coupled_1423` (windings 1-4 and 2-3) | `woody:Filter_Bourns_SRF0905_6.0x9.2mm` | `woody.3dshapes/Bourns_SRF0905.step` | 5.0 +-0.3 = 5.3 max `[ds]` | C2651138 | 0 | `bourns-srf0905.pdf` dimensions and recommended layout; `[jlc]` 0.05 mm |
| PTC-RAIL | MF-MSMF020/60-2 | `Device:Polyfuse` | `woody:Fuse_1812_4532Metric_PTC` | `woody.3dshapes/PTC_1812_4532Metric.step` | 1.10 max `[ds BOURNS-MF-MSMF.pdf, Product Dimensions C]` | C719178 | 0 | see 4.3 |
| PTC-ISO | SMD1812P110TF/33 | `Device:Polyfuse` | `woody:Fuse_1812_4532Metric_PTC` | same | 1.30 max `[ds pttc-smd1812.pdf, Dimensions C]` | C21000 | 0 | see 4.4 |

### Connectors, controls, mechanical

| BOM ref | Part | Symbol | Footprint | 3D model | Height mm | LCSC | rot | Verified against |
|---|---|---|---|---|---|---|---|---|
| U-ISO | Traco THL 15-2412WI (THN 15-2412WI fits) | `woody:THL15-xxxxWI` | `woody:Converter_DCDC_TRACO_THL15-THN15-xxxxWI_THT` | `woody.3dshapes/Traco_THL15WI.step` | 10.2 (THN 9.9) `[ds]`; pins 6.0 (THN 5.6) below the case | C5797253 (THL); THN C5960605 not in JLC's library | - (hand) | `traco-thl15wi.pdf` p.4 and `traco-thn15wi.pdf` p.4; `[jlc]` THL 0.01 mm |
| SW-BW | SK13D07VG5 | `woody:SW_SP3T_SK13D07VG5` | `woody:SW_Slide_SP3T_Angled_Shouhan_SK13D07VG5` | `woody.3dshapes/Shouhan_SK13D07VG5.step` | 4.7 `[ds]`; lever centre 2.55 above the board, 4.0 past the +y face | C393948 | - (hand) | `lcscmirror_shouhan_SK13D07VG5.pdf` drawing; `[jlc]` pins and lugs at the same positions |
| J-UMBILICAL | Neutrik NE8FAV | `Connector:RJ45` (8 contacts; the footprint's ninth pad is the shell: check the old sheet's symbol) | `woody:Neutrik_NE8FAV_etherCON_Vertical` | `woody.3dshapes/Neutrik_NE8FAV.step` | 25.1 `[model]` (through the panel) | C368526 | - | existing, unchanged |
| J-CV jacks (board level) | PJ398SM | `Connector_Audio:AudioJack2_SwitchT` | `Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles` | banked model, installed by `setup-env.sh` | 14.5 `[model]` (through the panel); tails 3.5 below | | - | existing, unchanged |
| POT-GAIN, POT-RESP, POT-OFFSET | R0904N / RV09 | `Device:R_Potentiometer` | `woody:Potentiometer_SongHuei_R0904N_Single_Vertical` | banked `SONGHUEI-R0904N-L25-BADPIXEL-3D.step` (added) | body 7.8, shaft top 25.0 `[model]` | | - | existing footprint; model orientation checked by a top and a bottom render `[test]` |
| J-LINK (board level) | 2x6 2.54 pin header | `Connector_Generic:Conn_02x06_Odd_Even` | `Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical` | KiCad, same name (NOT installed) | plastic 2.54, pins to 8.54 above, 3.0 below `[model]` | | - | stock |
| J-PWR-EURO | BH254V-16P | `Connector_Generic:Conn_02x08_Odd_Even` | `Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical` | KiCad, same name (NOT installed; a copy is banked as `datasheets/connectors/KICAD-IDC-Header_2x08_P2.54mm_Vertical-3D.step`) | 9.1 `[model]` | C492443 | - | `[jlc]` fetched, not compared pad by pad |
| J-LED-PANEL | B2B-XH-A(LF)(SN) | `Connector_Generic:Conn_01x02` | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` | KiCad, same name (NOT installed) | 7.0 `[model]`; 9.8 mated `[ds JST-XH-SERIES.pdf p.1]` | C158012 | - | banked `JST-XH-SERIES.pdf` |
| W-SW (two) | wire pad | `Connector:TestPoint` or `Connector_Generic:Conn_01x01` | `woody:SolderWirePad_1x01_Drill1.0mm_Pad2.0mm` | none | 0 | | - | the row's own words: hole 1.0, pad 2.0 |
| SW-POWER, LED-PANEL, CBL-LED-PANEL | panel parts, wired | symbol only where the sheet draws them (`woody:SW_NKK_M2024_wired` exists for a wired toggle) | none | none | not on a board | | - | |
| NT-ISO | net tie | `Device:NetTie_2` | `NetTie:NetTie-2_SMD_Pad0.5mm` | none | 0 | | - | stock |
| M3 holes (board level) | | `Mechanical:MountingHole` (`_Pad` if grounded) | `MountingHole:MountingHole_3.2mm_M3` (`_Pad`) | none | 0 | | - | stock |

## 3. Checks run

- `[test]` Every new footprint loads through `pcbnew.FootprintLoad`; each has a courtyard, a fab outline, the
  reference on F.SilkS and the value on F.Fab, the right SMD / through-hole attribute, and a model path that
  resolves (the wire pad has none by design). Script: `/tmp/x/mk3.py`.
- `[test]` A board of the ten new footprints with every pad on its own net, under the main board's rules
  (0.2 mm clearance): **0 violations**. The only "unconnected" item is the switch's two frame lugs, which share
  pad 5.
- `[test]` The same DRC on KiCad's own `TSOT-23-8`, `VSSOP-8_2.3x2mm_P0.5mm` and `Texas_DGN0008D_…`: 18 clearance
  violations (0.15 against 0.20) and two silk-over-pad. That is why those three are woody footprints.
- `[test]` 3D render of that board looked at: every model sits on its pads; the switch's lever leaves the +y
  face; the Traco case covers its six holes.
- `[test]` `kicad-cli sym export svg hardware/lib/woody.kicad_sym`: all 13 symbols plot. Every new symbol
  and every stock symbol named above resolves through `tools/sch.py`'s `lib_symbol_text` / `lib_pins`.
- `[test]` `python3 tools/lib-models.py --check`: PASS (the seven models it knows). With the patch: 11 ok.
- `[test]` `python3 tools/check-staleness.py`: FAIL, as the tree is mid-redesign; no failure names a file
  under `hardware/lib/`.
- Not run: `tools/kicad.py check` (the boards are being rebuilt by others).

## 4. Where a data sheet and a stock item disagree, and other findings

1. **Three stock TI-package footprints break the 0.2 mm clearance rule** (above). Replaced with TI's own lands.
2. **Five stock footprints name 3D models that do not exist** at `kicad-packages3D` 9.0.0 (404): the RTE0016D,
   the DGN0008D, `HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3x3mm`, `Fuse_1812_4532Metric`,
   `Filter_Bourns_SRF0905_6.0x9.2mm` (and `Connector_Wire:SolderWire-…`). `pcb.py render` would refuse each.
   Hence the woody copies with a model that exists or is drawn.
3. **PTC land.** Bourns recommends pads 1.5 x 3.2 with a 2.7 gap for the MF-MSMF; KiCad's 1812 has 1.125 x 3.4
   with a 3.15 gap `[ds, fpdump]`. The part's terminals (0.3 min wide, body 4.37-4.73) still land on KiCad's
   pads with 0.6 or more of overlap `[calc: (4.37 - 3.15) / 2]`; JLC's own library pad is 1.41 x 3.5 at +-1.85.
   Kept KiCad's. Say if you want Bourns's.
4. **PTC-ISO's maker.** `pttc-smd1812.pdf` is RUILON's sheet, and LCSC C21000 is sold as RUILON; the BOM row
   says PTTC (Polytronics). One of the two is wrong. Not mine to edit.
5. **D-TVS-UMB's package.** JLC's library for C353478 (SMAJ15A) is an SMAF: pads 1.6 x 1.7 at +-1.96, a flat
   package. The row says DO-214AC and names `D_SMA`. C148216 (already in `jlc-rotation.csv`) is a true SMA.
   Choose the LCSC number to match the footprint.
6. **`Diode:SMAJ15A`'s pins**: pin 1 is the cathode but is named A1. Correct electrically with `D_SMA`.
7. **`Power_Management:TPS26600PWP`**: pins 4 and 13 (NC) are typed no_connect; the netlist names them, so ERC
   may warn. Leave them unwired in the sheet or accept the warning.
8. **`74xGxx:74LVC3G17`** is a four-unit symbol: unit 1 = pins 1 -> 7, unit 2 = pins 6 -> 2 (TI's gate 3),
   unit 3 = pins 3 -> 5, unit 4 = power. The netlist's pin numbers decide, not the unit letters.
9. **U-FUSE's vias**: the power handoff asks nine in the thermal land. The footprint has EIGHT, in the land's
   two ends under the solder mask, so none is an open hole in the paste; TI's drawing puts them on a 1.1 grid
   in the opening and relies on tenting or plugging. Add stitching vias in the copper round the part.
10. **SRF0905**: the sheet does not say whether its pad drawing is seen from above. The part is electrically
    symmetric (either winding, either end), so the footprint is right either way.
11. **RES21A10DDFR is not in JLC's library** (29 in stock at LCSC per the handoff): machine placement is not
    certain, and no rotation can be measured. Plan for hand fitting or a consigned part.
12. **The pot's banked model** has its pins 6.7 from the shaft; Song Huei's drawing says 7.0. The model is placed
    by its shaft, so its pins render 0.3 short of the holes. The footprint follows the drawing.
13. The NC and DNC pins of the new symbols are drawn passive (the netlists carry single-pin nets on them).

## 5. THL 15WI against THN 15WI: one footprint

Both p.4 drawings are bottom views with the same six pins at the same positions: rows 20.32 apart; +Vin,
-Vin and Remote on one side (5.08 and 7.62 apart `[ds]`); +Vout, Trim and -Vout on the other (10.16 apart).
Same functions per pin number. Neither has a case pin.

| | THL 15WI | THN 15WI |
|---|---|---|
| Case | 25.4 x 25.4 x 10.2 | 25.4 x 25.4 x 9.9 |
| Pin | dia 1.0 +-0.05, 6.0 long | dia 1.0, no diameter tolerance given, 5.6 long |
| Stated tolerances | x.x +-0.5, x.xx +-0.25, pins +-0.05 `[ds]` | +-0.5; pin pitch +-0.25 `[ds]` |
| Case | black anodised aluminium | nickel-plated copper |
| Remote | on at 3.5-12 V or open | on at 3.0-15 V or open |

The footprint: holes 1.40 (as KiCad drills its THL30 footprint for the same 1.0 pin; 0.4 over the pin against
a pitch tolerance of 0.25), pads 2.40, pin 1 square. It equals KiCad's `Converter_DCDC_TRACO_THL30-xxxxWI_THT` pad pattern and JLC's library footprint
for the THL 15-2412WI within 0.01 mm. The courtyard is the 25.4 case plus 0.5. **Both fit.** The 3D model is
the THL (the taller). Either is 10 mm high: it cannot sit between the boards (section 6).

## 6. Heights against the stack

Against the two limits the brief gives (between the boards where they overlap; under the jack tails):

- **Over the between-boards limit:** U-ISO 10.2, J-PWR-EURO 9.1, C-ISO-BULK 7.7, J-LED-PANEL 9.8 with its
  plug in (7.0 bare, which is exactly at the limit). These need the outside face of a board or a place
  outside the overlap.
- **Under it, but over the under-tails limit:** the two 6.3 x 5.8 cans (5.8) and L-CM-ISO (5.3 max).
- **Close to the under-tails limit:** SW-BW (4.7).
- Everything else is 2.8 (L-ISO-DM) or less; the SMA diodes 2.29 max, every IC 1.75 or less.

## 7. Doubts that need a part in hand

- **SW-BW**: which terminal is the common, and which lever position closes which throw. The drawing numbers
  nothing. JLC's symbol numbers the lone terminal 1, as the footprint does, and says no more. Meter one.
- **SW-BW** holes: round 0.9 for the 0.5 x 0.3 terminals and 0.7 x 1.7 slots for the lugs, from JLC's library
  footprint (0.92 round, 0.8 x 1.6 slots), not from the maker.
- **U-ISO**: pin 1's position against the case marking, on the first part delivered (the footprint is
  mirrored from two bottom views; KiCad's THL30 and JLC's THL15 agree, so the risk is small).
- **PTC-ISO**: measure the delivered part's height if it sits under anything; the two sheets differ.

## 8. Now unused (not deleted: the lead decides)

No sheet, board or layout file under `hardware/` names these any more `[test: grep]`:

- footprints `woody.pretty/Converter_DCDC_RECOM_RPA20-RP20-xxxxSAW_THT` (still named once in
  `config/module.yaml`) and `woody.pretty/L_CommonModeChoke_Bourns_PM3700`;
- symbols `DAC8568xPW`, `RPA20-xxxxSAW`, `TMUX6112xPW`; `SW_NKK_M2024_wired` unless the new sheet draws the toggle;
- `jlc-rotation.csv` may hold rows for parts the module no longer buys (the DAC8568's, the PM3700's). Not
  checked against the instrument's boards, which share the file; a row costs nothing and removing one restales
  every board.
