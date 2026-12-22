# Hand-off — power board circuits

`hardware/module/rail-entry`, `instrument-supply`, `umbilical-switch`,
`spi-receive`. Each has page, `netlist.yaml`, `bom.csv`, `circuit.yaml`, and
`sim/` (sims.yaml, decks, generated `results.yaml`, README). Nothing outside
those four directories and `/tmp/design/` was written. Nothing is staged.

Sim state at hand-off (all `python3 tools/sim.py run <dir>/sim`):

| Circuit | Runs | Assertions | Failed |
|---|---|---|---|
| rail-entry | 33 | 8 | 0 |
| instrument-supply | 251 | 28 | 0 |
| umbilical-switch | 119 | 25 | 0 |
| spi-receive | 2363 | 75 | 0 |

Validated in a scratch copy (`/tmp/design/scratch`: old module directories
removed, the four fragments added to `ORDER` in `tools/merge-bom.py`, the nets
below applied): `merge-bom.py` 0 problems; `check-netlist.py --strict` reports
nothing against these four circuits (drawings included); `check-staleness.py`
reports only the two things listed under "What the lead must add".

## 1. What the lead must add for the checks to pass

1. `tools/merge-bom.py` `ORDER`: the four `hardware/module/<name>/bom.csv`.
2. `hardware/nets.yaml`: section 2 (machine-readable copy:
   `/tmp/design/nets-power.yaml`).
3. `docs/reference/tooling.md` Coverage table: section 5.
4. ADR 0032 must exist (`circuit.yaml` cites `adr:0032`).
5. `datasheets/`: section 4. Pages cite `/tmp/parts/ds/<file>` for anything
   not yet banked; rewrite those paths when banked (grep `/tmp/parts/ds`).
6. Sheets: all four `netlist.yaml` are hand-written first netlists
   (`tools/sch.py build` next). Generic passives carry no MPN/LCSC — chosen on
   the sheet. Unverified part numbers were deliberately not written.

## 2. nets.yaml

`replace` = exists today, changes. `add` = new. See
`/tmp/design/nets-power.yaml` for the exact YAML that passed the checker.

| Net | Kind | Driver / origin | Receivers / reference | Figure | Change |
|---|---|---|---|---|---|
| `P12` | power | module/rail-entry | module/cv-supply | (proposed `module-rail-window`) | add |
| `N12` | power | module/rail-entry | module/cv-supply | same | add |
| `3V3` | power | module/rail-entry | module/spi-receive, module/cv-supply | — | add |
| `GND` | reference | origin module/rail-entry | cv-supply, spi-receive, umbilical-switch, dac, pitch-out, mod-out, breath-receive, breath-shape | (proposed `ground-tie`) | add |
| `ISO_FEED` | power | module/rail-entry | module/instrument-supply | — | add |
| `N12_BUS` | power | module/rail-entry | module/instrument-supply | — | add |
| `ISO_12V` | power | module/instrument-supply | module/umbilical-switch | — | add (replaces `ISO_POS12`) |
| `ISO_RTN` | reference | origin module/instrument-supply | module/umbilical-switch | — | add |
| `UMBILICAL_POS12` | power | module/umbilical-switch | carrier/power-entry-instrument, interfaces/spi-link | `umbilical-current` | replace: driver; `module/panel-led` leaves the receivers (the LED is inside umbilical-switch now) |
| `PWR_GND` | reference | origin module/umbilical-switch | today's list less the two dead module circuits | — | replace: origin. umbilical-switch puts this port on its `ISO_RTN` net |
| `DIG_GND` | reference | origin module/umbilical-switch | interfaces/spi-link, carrier/carrier | drop `dig-gnd-topology` | replace. umbilical-switch puts this port on its `GND` net |
| `SCLK`, `MOSI`, `CS_MOD` | signal | carrier/carrier (unchanged) | interfaces/spi-link, **module/spi-receive** | `spi-series-r` | replace: receiver |
| `SCLK_B`, `MOSI_B`, `CS_B` | signal | module/spi-receive | module/dac | — | add |

Not mine but touching this board: `BREATH_SENSE` and `AGND_SENSE` cross the
power board as two traces from the etherCON (contacts 8 and 7) to `J-LINK`.
No circuit of mine declares them; `interfaces/spi-link` already names
`J-UMB-MOD.8` / `.7`. Layout rule for them is on `spi-receive.md`, Layout.

Dead nets (driver or origin was a deleted circuit): `ISO_POS12`,
`MODULE_ANALOG_POS12` and its −12 V twin, `LOGIC_5V`, `DAC_AVDD`, `AGND_MOD`
and whatever else `module/power-entry` or `module/digital-and-supervision`
drove.

## 3. Figures

### Proposed (id — quantity — value — owner — derivation)

| id | Quantity | Value | Owner | Derivation |
|---|---|---|---|---|
| `rack-draw` | What the module takes from the rack, by state | toggle off +27 / −18 mA; on, unplugged +44 / −35; typical play +246 / −237; clamp-legal worst +372 / −363; fuse at its highest limit +614 / −605 mA (bus-low: +650 / −641) | rail-entry.md, Rack budget | `/tmp/design/budget.py` (copy it into the repo if the figure is adopted): converter efficiency curve at 24 V, 12 mA no-load, 15 mA on-board isolated load, cv-supply's 22 / 15 mA and 2 mA for the 3V3 |
| `module-rail-window` | `P12` / `N12` at `J-LINK` | 11.68 V typical; 10.95–12.28 V playing; 10.47–12.18 V with every jack shorted (N12 mirrors) | rail-entry.md | `[sim rails-typical, rails-worst]`; bus ±5 % ASSUMED; PTC 0.4–6 Ω; SS14 at its maximum drop |
| `converter-input` | `U-ISO`'s input voltage | 23.40 V typical (22.17–24.61); 21.65 V at worst | rail-entry.md | same sims |
| `iso-supply` | The instrument's supply at `ISO_12V` | 12 V, 11.73–12.27 V, 1.25 A rated, 1.63 A over-current at least | instrument-supply.md | Traco THL 15-2412WI datasheet p.1–2 |
| `umbilical-fuse-limit` | `U-FUSE` current limit, `R-ILIM` | 0.902 A (0.848–0.957), 13.3 kΩ | umbilical-switch.md | 12 / R(kΩ); ±5 % and 1 % |
| `umbilical-fuse-ramp` | Output ramp, `C-DVDT` | 58 ms (43–79), 560 nF; cold-start peak 0.51 A | umbilical-switch.md | 24.6 × 4.7 µA / C; `[sim cold-start]` |
| `umbilical-fuse-uvlo` | Fuse on / off voltage | on 10.35 V (10.04–10.85); off 9.57 V (9.23–9.96) | umbilical-switch.md | 1.19 / 1.10 V × 8.7 |
| `ground-tie` | Where the isolated return meets module ground | one place: `NT-ISO`, at the module etherCON between contact 3 (conductor 6) and contact 1 (conductor 8). One `GND` otherwise; no separate digital plane, no analog star on the power board | umbilical-switch.md | topology |
| `toggle-function` | What SW-POWER switches | `U-ISO`'s Remote pin through `Q-REMOTE`; lever right (closed) = on; off draws 3 mA from the rack | instrument-supply.md | THL datasheet p.2; `[sim toggle]` |
| `fuse-reset-time` | Toggle off until a latched fuse is reset | 0.15 s (0.18 worst) with no hidden capacitance; 0.36 / 0.40 s with 150 µF | instrument-supply.md | `[sim bleed]`, `R-ISO-BLEED` 1.2 kΩ |
| `panel-led-current` | LED-PANEL current | 4.5 mA at 2 V forward, 4.1 mA at 3 V; `R-LED-PANEL` 2.2 kΩ | umbilical-switch.md | `[sim cold-start]` |
| `spi-receive-margin` | Smallest margin at `U-RX`'s inputs | 0.26 V: SCLK's low under the lowest falling threshold, grounds 0.3 V apart (0.56 V with grounds together); static MOSI 0.95 V and static CS 1.12 V clear of the band | spi-receive.md | `[sim pair-mosi-low, cs-static-under-clock]` |
| `spi-frame-contract` | What firmware holds at the pads | SPI mode 1, 2 MHz, 24-bit; CS low by the first SCLK rise; CS low ≥ 250 ns after the last SCLK fall; CS high ≥ 250 ns | spi-receive.md | `[sim frame-timing]`: least hold that works is 147 ns |

### Existing figures

| id | Fate |
|---|---|
| `umbilical-current` | stays. Its `rack_note` and several forbidden patterns name the RECOM converter and "~0.22 A on each rail": rewrite the note from `rack-draw` |
| `module-own-draw` | dies → `rack-draw` (the CV board's own share is cv-supply's `cv-board-current`) |
| `dig-gnd-topology` | dies → `ground-tie`. No star, no DIG plane, no NT-DIG-MOD / NT-UMB-MOD / NT-AGND-MOD |
| `dac-rail` | dies here (no LT3042 on this board; AVDD is cv-supply's `avdd-rail`) |
| `loadswitch-timer`, `loadswitch-gate-cap`, `loadswitch-fb-divider` | die → `umbilical-fuse-*` |
| `hotplug-iso-ocp` | changes owner and value: hot-plug peak 0.49–0.53 A against the fuse's lowest limit 0.848 A; the converter's over-current point is never approached (`umbilical-switch/sim`, `hot-plug`). Old owner was the instrument's sim README |
| `led-pwm-rail-ripple` | changes: per rail at the header, 2 kHz and 0.195 A swing, 2.6 mV p-p nominal / 6.0 mV worst; on `P12` 2.0 mV worst. Full table (2–4 kHz, 0.367 A, the 200 Hz pattern at 15–63 mV) on instrument-supply.md. Owner → instrument-supply.md |
| `led-pwm-pitch` | owner was `interfaces/system/sim`. My `ground-shift` sim gives < 1e-7 cents isolated against 11–21 cents not isolated, as mechanism only. The system sim must be rebuilt on the new decks before this figure is restated |
| `diode-split-rationale` | dies, or is rewritten: three branches each with its own PTC and Schottky, for fault isolation; no bead and no HF claim (cv-supply filters) |
| `spi-pair-crosstalk` | dies → `spi-receive-margin` (it names U-RX-MOD and a 0.9 V threshold; the receiver is now an LVC Schmitt on 3.3 V) |
| `spi-series-r` | stays; its derivation's "2.0 V V_IH" comparison no longer describes the receiver (V_T+ max 2.10 V, first step 3.04 V: still passes) |
| `umbilical-pinmap` | stays; its derivation names `U-RX-MOD` → `U-RX` |
| `panel-toggle-hole` | stays, cited by instrument-supply |

## 4. Datasheets to bank (all in `/tmp/parts/ds/`)

| File | Part | Source |
|---|---|---|
| `traco-thl15wi.pdf` | U-ISO | Traco |
| `traco-thn15wi.pdf` | U-ISO second source | Traco |
| `bourns-srf0905.pdf` | L-CM-ISO | Bourns |
| `tps2660.pdf` | U-FUSE | TI SLVSDG2G |
| `ti_tps709.pdf` | U-REG-3V3 | TI |
| `ti_tpd4e1u06.pdf` | U-ESD-SPI | TI |
| `ti_sn74lvc3g17.pdf` | U-RX | TI |
| `ti_dac80508.pdf` | timing table p.28 used by spi-receive | TI |
| `pttc-smd1812.pdf`, `pttc-smd1812-older-rev.pdf` | PTC-ISO | mirror: `https://file.elecfans.com/web2/M00/4E/B7/pYYBAGK8J5WAW0PcAAVIxk9BS2I638.pdf`, `https://file.elecfans.com/web1/M00/8A/37/o4YBAFyPT2OAKU5gAAkZ89giqnk810.pdf` |
| `2n7002k-diodes.pdf` | Q-REMOTE | `https://www.diodes.com/assets/Datasheets/ds30896.pdf` |
| `2n7002k-onsemi.pdf` | Q-REMOTE (the BOM's manufacturer) | `https://www.onsemi.com/pdf/datasheet/2n7002k-d.pdf` |

Not fetched (BLOCKED rows if wanted): Sunlord SWPA6028S220MT (its DCR,
0.146 Ω, is from memory), the 4.7 µF 50 V and 10 µF 25 V ceramics' DC-bias
curves (factors from memory, swept), Dialight 605-2211-110F's two catalogue
generations (the 2 V / 3 V forward voltages come from the parts report).
Already banked and cited: SS14, SMAJ15A, MF-MSMF, Nichicon UCM, Belden 1752A,
ESP32-S3, AO3401A, NKK M toggles, NE8FAV.

## 5. Sim Coverage rows (`docs/reference/tooling.md`, Coverage table)

| Circuit | Simulated | What, or why not |
|---|---|---|
| `module/rail-entry` | own | each branch's delivered voltage across bus tolerance, PTC range and load; a reversed ribbon; the plug-in surge in each diode |
| `module/instrument-supply` | own | input filter against the converter's negative resistance; LED PWM on the rack's rails; common-mode share through `NT-ISO`; the toggle; the bleed's reset time; ground shift isolated and not. `U-ISO` is behavioural |
| `module/umbilical-switch` | own | cold start, hot-plug, quick replug, far-end short, rollover lead, resistive overloads, unplugged ripple against the reverse comparator. `U-FUSE` is behavioural with an assumed thermal model |
| `module/spi-receive` | own | every edge at `U-RX`'s input against its threshold spread, pair crosstalk, the DAC80508's frame timing at its pins, and the static levels in four power states |

The old prose rows naming `module/power-entry/sim`,
`umbilical-load-switch/sim`, `digital-and-supervision/sim` go.

**`hardware/carrier/power-entry-instrument/sim/sims.yaml` breaks when the old
directories go**: it has `params_from: [hardware/module/umbilical-load-switch/sim/sims.yaml]`,
includes `lt1641.inc`, and reads both old module netlists. Re-point it at
`hardware/module/umbilical-switch/sim/efuse.inc` and
`hardware/module/instrument-supply/sim/uiso.inc`. Its `circuit.yaml` has edges to
`circuit:module/power-entry` and `circuit:module/umbilical-load-switch`. My
umbilical-switch names only `interfaces/spi-link` as the peer of
`UMBILICAL_POS12` and `PWR_GND` (the cable is between). If the carrier's page
should name `module/umbilical-switch` directly instead, add a row to
umbilical-switch.md's Interfaces table and a `circuit:carrier/power-entry-instrument`
edge to its `circuit.yaml` in the same commit — the edge must exist at both
ends.
**Duplication to resolve:** `umbilical-switch/sim/inst.inc` is my
rebuild of the instrument's entry from the carrier netlist; the instrument's
own sim has the same thing in its deck. One of them should include the other.
`interfaces/system/sim` also reads the dead circuits.

## 6. `hardware/interfaces/spi-link/` must change

1. Receiver is `module/spi-receive` (`U-RX`, SN74LVC3G17 on 3.3 V), not
   `module/digital-and-supervision` (`U-RX-MOD`, 74AHCT14 on 5 V). Every
   threshold on that page and in its sim moves: V_T+ 1.50–2.10 V, V_T−
   0.84–1.31 V, hysteresis ≥ 0.56 V. Its `cs-fall-reentry` and pair-crosstalk
   sims are superseded by `spi-receive/sim` (which models the instrument end
   from the carrier netlist) — keep one.
2. Module-end parts changed: pulls are 10 kΩ down on SCLK and MOSI and
   **100 kΩ up on CS_MOD to the module's 3V3** (was whatever the old page
   states); filter 1 kΩ / 68 pF; clamp TPD4E1U06 at the connector.
3. `J-UMB-MOD` stays placed by spi-link. Its BOM row is `J-UMBILICAL` in
   `umbilical-switch/bom.csv` (it was in `module/power-entry/bom.csv`). Move
   it to `interfaces/spi-link/bom.csv` beside `J-UMBILICAL-INST` if you
   prefer; then delete it from mine.
4. `UMBILICAL_POS12`, `PWR_GND`, `DIG_GND` circuit edges: spi-link ↔
   `module/umbilical-switch`; `SCLK`/`MOSI`/`CS_MOD`: spi-link ↔
   `module/spi-receive`. Both are declared from my side.
5. Ground offset: the link is now proved with the instrument's ground up to
   0.3 V above the module's (return current in conductors 6 and 8). The page
   should say the two grounds differ and by how much.
6. **Finding, needs an owner: the 10/100 crossover lead.** With conductor N
   on contact 9 − N, and if the etherCON's contact numbers are the RJ45's pin
   numbers, a crossover lead (pins 1↔3, 2↔6) exchanges conductors 8↔6 and
   7↔3: the module's +12 V lands on the instrument's `CS_MOD` (82 Ω into
   U-TVS-SPI and the pad, about 55 mA, 0.25 W in an 0603; the fuse sees no
   fault). The old analysis ("a crossover lands on the breath pair") predates
   the contact renumbering. A gigabit crossover also exchanges conductors
   5↔2 and 4↔1 (SPI onto the breath pair). A rollover lead is safe (fuse
   latches, simulated). First confirm the contact numbering against the
   NE8FAV drawing; if confirmed, the instrument needs to survive 12 V on
   CS_MOD (a larger series resistor ahead of the TVS, or a different
   conductor assignment). Nothing on the power board can detect it.

## 7. Firmware contract

1. SPI mode 1, 2 MHz, 24-bit frames, MSB first, write-only.
2. `CS_MOD` low no later than the first rising edge of `SCLK`.
3. `CS_MOD` low at least 250 ns after the last falling edge of `SCLK`
   (ESP-IDF: `cs_ena_posttrans = 1`, from memory). Without hold the frame
   fails: CS reaches the DAC 58–83 ns before the last clock edge.
4. `CS_MOD` high at least 250 ns between frames.
5. Idle: `SCLK`, `MOSI` low; `CS_MOD` high.
6. Instrument plugged in but unpowered leaves the DAC selected and unclocked:
   harmless. The DAC powers up before any frame can arrive only if the rack is
   on; firmware cannot tell whether the module is powered (no line back) and
   must simply keep writing.
7. Optional, for `module/dac` to decide: DAC80508 CRC mode (32-bit frames)
   rejects a frame corrupted by contact bounce while plugging. Timing margins
   are unchanged.
8. LED PWM: 2 kHz is acceptable on the rack (table on instrument-supply.md);
   a 200 Hz animation pattern at full swing is not filtered (15–63 mV on the
   rack's rails) — keep large slow brightness steps ramped.
9. The panel toggle now removes the instrument's supply entirely; firmware
   sees a power loss, as before.

## 8. Rows that moved from old fragments

| Row | Was in | Now in | Changed |
|---|---|---|---|
| `J-PWR-EURO` | power-entry | rail-entry | part named (BH254V-16P) |
| `PTC-RAIL` | power-entry | rail-entry | qty 2, MF-MSMF020/60-2 |
| `PTC-ISO` | power-entry | rail-entry | SMD1812P110TF/33 (was MF-MSMF075) |
| `C-BULK-RAIL` | power-entry | rail-entry | |
| `U-ISO`, `L-CM-ISO`, `C-ISO-BULK`, `C-ISO-IN`→`C-ISO-CER`, `C-ISO-OUT`, `C-ISO-Y` | power-entry | instrument-supply | all re-valued |
| `SW-POWER` | umbilical-load-switch | instrument-supply | same part, now switches Remote |
| `R-ILIM` | umbilical-load-switch | umbilical-switch | new value and meaning |
| `LED-PANEL`, `R-LED-PANEL`, `J-LED-PANEL`, `CBL-LED-PANEL` | panel-led | umbilical-switch | R re-valued; LED now on the fuse's flag |
| `J-UMBILICAL` | power-entry | umbilical-switch | see 6.3 |

Dead refdes (grep the corpus): `D-REVPOL`, `U-REG-DAC`, `R-SET-DAC`,
`C-SET-DAC`, `C-REG-DAC`, `FB-IN`, `NT-AGND-MOD`, `U-REG-LOGIC`,
`C-LOGIC-REG`, `NT-DIG-MOD`, `NT-UMB-MOD`, `L-ISO-IN`, `U-LOADSW`, `Q-LOADSW`,
`R-FB-HI/LO`, `R-GATE-*`, `R-ON-*`, `C-ON-LOADSW`, `D-GATE-CLAMP`,
`C-TIMER-LOADSW`, `C-GATE-LOADSW`, `U-LVL-MOD`, `U-RX-MOD`, `R-RX-MOD`,
`C-RX-MOD`.

## 9. For the sibling circuits

- **cv-supply** assumes `P12` 10.6–12.5 V behind 0.5 Ω. Real: 10.47 V at the
  low end, and the source is `PTC-RAIL` (0.4 Ω fitted, up to 6 Ω after a
  trip) plus an SS14. Widen `v_p12` and `r_src`.
- **cv-supply / dac**: `3V3` is a TPS70933 (150 mA) with 4.7 µF at its output
  on the power board; keep what the CV board adds on `3V3`/`VIO` under 40 µF
  total (the regulator's start-up limit is 47 µF). `R-3V3-BLEED` 10 kΩ loads
  it by 0.33 mA.
- **dac**: `SCLK_B`, `MOSI_B`, `CS_B` arrive through 220 Ω each; 8–30 pF of
  trace and pin was assumed on the CV board.
- **J-LINK** carries from this board: `P12`, `N12`, `GND`, `3V3`, `SCLK_B`,
  `MOSI_B`, `CS_B`, `BREATH_SENSE`, `AGND_SENSE`.

## 10. Parts for layout

Heights are maximum above the board. `*` = from memory of the package
standard, not read from a datasheet in this session. Footprints are KiCad
standard-library names unless marked.

### rail-entry

| Ref (instances) | Part | Footprint | Height | LCSC | Assembly |
|---|---|---|---|---|---|
| J-PWR-EURO | BH254V-16P 2×8 box header | `Connector_IDC:IDC-Header_2x08_P2.54mm_Vertical` | 9.1 mm* | C492443 | hand |
| PTC-P12, PTC-N12 | MF-MSMF020/60-2 | `Fuse:Fuse_1812_4532Metric` | 1.6 mm* | C719178 | machine |
| PTC-ISO | SMD1812P110TF/33 | `Fuse:Fuse_1812_4532Metric` | 1.6 mm* | C21000 | machine |
| D-P12, D-N12, D-ISO | SS14 | `Diode_SMD:D_SMA` | 2.4 mm* | C2480 | machine |
| C-BULK-P12, C-BULK-N12 | 100 µF 25 V UCM1E101MCL1GS | `Capacitor_SMD:CP_Elec_6.3x5.8` | 5.8 mm | C729678 | machine |
| U-REG-3V3 | TPS70933DBVR | `Package_TO_SOT_SMD:SOT-23-5` | 1.45 mm | C89347 | machine |
| C-REG3-IN | 1 µF 50 V X7R | `Capacitor_SMD:C_0805_2012Metric` | 1.4 mm* | — | machine |
| C-REG3-OUT | 4.7 µF 16 V X7R | `Capacitor_SMD:C_0805_2012Metric` | 1.4 mm* | — | machine |
| R-3V3-BLEED | 10 kΩ 1 % | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm* | — | machine |

### instrument-supply

| Ref | Part | Footprint | Height | LCSC | Assembly |
|---|---|---|---|---|---|
| U-ISO | Traco THL 15-2412WI (2nd: THN 15-2412WI) | **none in any library — make it.** Top view, pin 1 at origin, mm: 1 (0, 0); 2 (−5.08, 0); 6 (−12.70, 0); 3 (+7.62, 20.32); 4 (−2.54, 20.32); 5 (−12.70, 20.32). Drill 1.3, pad 2.2, six plated holes. Body x −15.24…+10.16, y −2.54…+22.86. Pin 4 (Trim) gets a pad and no net. No copper and no vias on the component layer under the body. Derived from both datasheets' bottom views, mirrored; offer a real part to the bare board | 10.2 mm (THN 9.9) | THL: not at LCSC (DigiKey 1951-3322-ND). THN: C5960605 | hand |
| C-ISO-PRE, C-ISO-IN | 4.7 µF 50 V X7R | `Capacitor_SMD:C_1206_3216Metric` | 1.8 mm* | — | machine |
| L-CM-ISO | Bourns SRF0905-102Y | **none (SRF1260 exists, not this).** From the datasheet's recommended layout: four pads 2.0 × 1.2 mm, centres at x ±3.75, y ±1.27 (9.5 mm over the pads, 2.54 mm pitch). Pin 1 and 4 are one winding, 2 and 3 the other; dots at 1 and 2. Verify against the PDF | 5.3 mm | C2651138 | machine |
| L-ISO-DM | Sunlord SWPA6028S220MT | `Inductor_SMD:L_Sunlord_SWPA6028S` | 2.8 mm* | C51349 | machine |
| C-ISO-BULK | 100 µF 50 V UCM1H101MCL1GS | `Capacitor_SMD:CP_Elec_6.3x7.7` | 7.7 mm | C729685 | machine |
| C-ISO-Y | 100 nF 50 V X7R | `Capacitor_SMD:C_0805_2012Metric` | 1.4 mm* | — | machine |
| C-ISO-OUT | 100 µF 25 V UCM1E101MCL1GS | `Capacitor_SMD:CP_Elec_6.3x5.8` | 5.8 mm | C729678 | machine |
| C-ISO-OUTC | 10 µF 25 V X7R | `Capacitor_SMD:C_1206_3216Metric` | 1.8 mm* | — | machine |
| R-ISO-BLEED | 1.2 kΩ 1 % (0.12 W in it) | `Resistor_SMD:R_1206_3216Metric` | 0.65 mm* | — | machine |
| Q-REMOTE | 2N7002K | `Package_TO_SOT_SMD:SOT-23` | 1.1 mm | C116584 | machine |
| R-REM-PU, R-REM-PD | 100 kΩ 1 % | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm* | — | machine |
| R-REM-SER | 1 kΩ 1 % | `Resistor_SMD:R_1206_3216Metric` | 0.65 mm* | — | machine |
| C-REM | 1 nF 50 V C0G | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm* | — | machine |
| W-SW-A, W-SW-B | wire pads | `Connector_Wire:SolderWire-0.25sqmm_1x01_D0.65mm_OD1.7mm` | — | — | hand (wires) |
| SW-POWER | NKK M2011SD4G01 | on the panel, no footprint; lug 2 → W-SW-A, lug 3 → W-SW-B | — | — | hand |

### umbilical-switch

| Ref | Part | Footprint | Height | LCSC | Assembly |
|---|---|---|---|---|---|
| U-FUSE | TPS26600PWPR | `Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm` (a `_ThermalVias` variant exists with a smaller mask opening; check the pad size against TI's PWP0016 drawing) | 1.2 mm | C544399 | machine |
| C-FUSE-IN | 1 µF 50 V X7R | `C_0805_2012Metric` | 1.4 mm* | — | machine |
| C-FUSE-OUT | 100 nF 50 V X7R | `C_0603_1608Metric` | 0.9 mm* | — | machine |
| R-UV-HI, R-UV-LO, R-MODE, R-ILIM, R-IMON | 154 k, 20 k, 402 k, 13.3 k, 10 k, 1 % | `R_0603_1608Metric` | 0.55 mm* | — | machine |
| C-DVDT | 560 nF 25 V X7R | `C_0603_1608Metric` | 0.9 mm* | — | machine |
| D-UMB-CLAMP | SS14 | `Diode_SMD:D_SMA` | 2.4 mm* | C2480 | machine |
| D-TVS-UMB | SMAJ15A | `Diode_SMD:D_SMA` | 2.4 mm* | C353478 | machine |
| R-LED-PANEL | 2.2 kΩ 1 % | `R_0805_2012Metric` | 0.65 mm* | — | machine |
| J-LED-PANEL | JST B2B-XH-A | `Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical` | 7.0 mm; 9.8 mm mated | C158012 | hand |
| NT-ISO | net tie | `NetTie:NetTie-2_SMD_Pad0.5mm` | — | — | — |
| J-UMBILICAL (placed as J-UMB-MOD) | Neutrik NE8FAV | `woody:Neutrik_NE8FAV_etherCON_Vertical` | per the banked drawing | C368526 | hand |
| LED-PANEL, CBL-LED-PANEL | on the panel / a lead | no footprint | — | XHP-2 C144401, crimps C140573 | hand |

### spi-receive

| Ref | Part | Footprint | Height | LCSC | Assembly |
|---|---|---|---|---|---|
| U-ESD-SPI | TPD4E1U06DBVR | `Package_TO_SOT_SMD:SOT-23-6` | 1.45 mm | C124691 | machine |
| U-RX | SN74LVC3G17DCUR | `Package_SO:VSSOP-8_2.3x2mm_P0.5mm` | 0.9 mm | C68245 | machine |
| R-PD-SCLK, R-PD-MOSI | 10 kΩ 1 % | `R_0603_1608Metric` | 0.55 mm* | — | machine |
| R-PU-CS | 100 kΩ 1 % | `R_0603_1608Metric` | 0.55 mm* | — | machine |
| R-RX-SCLK, -MOSI, -CS | 1 kΩ 1 % | `R_0603_1608Metric` | 0.55 mm* | — | machine |
| C-RX-SCLK, -MOSI, -CS | 68 pF 50 V C0G 5 % | `C_0603_1608Metric` | 0.9 mm* | — | machine |
| C-DEC-RX | 100 nF 50 V X7R | `C_0603_1608Metric` | 0.9 mm* | — | machine |
| R-OUT-SCLK, -MOSI, -CS | 220 Ω 1 % | `R_0603_1608Metric` | 0.55 mm* | — | machine |

LCSC numbers verified against the mirror in this session: C116584, C353478,
C68245. The others come from the parts reports in `/tmp/parts/`; confirm each
on the sheet.

Tall parts for the stack-up: U-ISO 10.2 mm, J-PWR-EURO about 9 mm plus the
ribbon's plug, C-ISO-BULK 7.7 mm, J-LED-PANEL 9.8 mm mated, the two 5.8 mm
cans, L-CM-ISO 5.3 mm.

Placement rules that matter (each page's Layout section has the rest):
`NT-ISO` at the etherCON and the only ISO_RTN–GND contact; no copper under
U-ISO on its own layer; `C-ISO-Y` beside U-ISO; U-FUSE's pad on ≥ 15 × 15 mm
of ISO_RTN copper both sides; U-ESD-SPI within 5 mm of the etherCON; SPI
lines over GND, never over ISO_RTN; nothing added on `UMBILICAL_POS12`.

## 11. Deviations from ARCH.md §3, and open risks

Deviations (each argued on its page):

1. **Toggle on the converter's Remote pin, not the fuse's SHDN.** Off then
   means 3 mA from the rack and no switching noise, instead of an idling
   converter. The toggle is SPST (closed = on), Remote is active-high-open,
   so one 2N7002K inverts it. Cost: resetting a latched fuse waits for the
   bleed (0.15–0.4 s). SHDN wiring is documented as the fallback.
2. **One diode in the converter branch, in the + leg only.** `N12_BUS` goes
   to the converter straight from the header. A reversed ribbon is still
   blocked (simulated).
3. **No ferrite bead at the entry.** cv-supply's RC filters do that job.
4. **`L-ISO-DM` 22 µH added** to the input filter: the common-mode choke's
   leakage is unpublished, and the filter's corner should not depend on it.
5. **`C-ISO-Y` is 100 nF X7R**, not a small C0G: it cuts the common-mode
   share crossing `NT-ISO` from 5.6 % to 1.2 % worst.
6. **`R-3V3-BLEED` 10 kΩ added**: holds the dead 3V3 at 0.34 V when a
   USB-powered instrument drives CS_MOD into an unpowered module.
7. **`C-FUSE-OUT` is 100 nF, deliberately less than the datasheet's 1 µF**:
   with nothing plugged in, ripple through a larger capacitor trips the
   fuse's reverse comparator and the LED chatters (simulated both ways).
8. **OVP pin tied off**; an external divider (12.6–13.3 V) is costed in
   umbilical-switch.md, Open, and not fitted.
9. **`C-RX` 68 pF** (the first pass at 100 pF left 26 mV of margin on the
   clock's low level with the grounds 0.3 V apart; 68 pF gives 0.26 V).
10. Panel LED on the fuse's fault flag, fed from the fuse's output: lit =
    delivering.

Open risks, most important first:

1. **THL 15-2412WI is not stocked at LCSC** (DigiKey had 124). The THN
   second source drops into the same holes but idles at 45 mA instead of
   12 mA and LCSC showed 3 pieces. The footprint is unverified against a
   physical part.
2. **The crossover-lead finding** (6.6).
3. **`U-ISO` and `U-FUSE` are behavioural models.** Filter damping is an
   impedance-criterion result (margin 18× worst), not a loop simulation.
   The fuse's latch times rest on an assumed thermal network.
4. **A soft overload does not latch**: just past the limit the fuse limits
   indefinitely at about 2 W, the instrument browns out and the LED is dark.
   Safe, but not a clean trip.
5. **Rack tolerance ±5 % is assumed**; a rack at −5 % with every jack shorted
   gives `P12` 10.47 V.
6. **200 Hz LED patterns** put 15–63 mV on the rack's rails; no filter of
   this size removes it. Other modules in the case see it.
7. `umbilical-current` is still blocked on a bench measurement; the fuse
   limit has 46 % over the budgeted worst case.
8. From-memory numbers still in sims (all swept or marked): ceramic DC-bias
   factors, `L-ISO-DM` DCR, Cat5e unbalance, the ESP32 pad's edge, ESP-IDF's
   chip-select hold unit.
