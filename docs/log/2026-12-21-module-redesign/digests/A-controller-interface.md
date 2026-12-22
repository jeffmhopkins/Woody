# Digest A — the controller's end of the umbilical (the fixed contract for the new module)

Read from the live corpus only (`hardware/**`, `docs/decisions/**`, `docs/reference/**`, `config/**`, `firmware/**`); nothing from `docs/review|log|research`.
Citations are `file:line` (line numbers as of this checkout) or file + section. `[inferred]` marks my own reading, not a statement in the repo.
Paths are relative to `/home/user/Woody/`.

**Naming.** "Conductor N" / "`J-UMB` pin N" = the umbilical's conductor as `umbilical-pinmap` numbers it. "Contact" = the etherCON's own RJ45 contact number. They are NOT the same number (section 1).

---

## 0. One-page contract

| Conductor (J-UMB pin) | etherCON contact (both ends) | Net | Dir | What the instrument puts on it / expects |
|---|---|---|---|---|
| 1 | 8 | `BREATH_SENSE` | inst -> mod | Buffered sensor voltage, 0.265 V rest (typ) to 4.86 V at 6 kPa, through 1 kΩ (R1). OPA2197 follower on +12 V. No capacitor at this end |
| 2 | 7 | `AGND_SENSE` | inst -> mod | Instrument analog star (taken at the sensor's GND area) through a matching 1 kΩ (R1b). A SIGNAL leg, carries no power current. Never tie to module ground |
| 3 | 6 | `UMBILICAL_POS12` | mod -> inst | +12 V nominal, isolated; ~0.36 A typical (upper bound), no fuse/switch at the instrument; inrush self-limited by Q-INRUSH |
| 6 | 3 | `PWR_GND` | return | Instrument's only supply return and its whole ground plane. Tied to conductor 8 at the instrument (NT-DIG) |
| 4 | 5 | `SCLK` | inst -> mod | 3.3 V CMOS from ESP32-S3 IO35 through 82 Ω; 2 MHz, SPI mode 1 (firmware) |
| 5 | 4 | `MOSI` | inst -> mod | 3.3 V CMOS from IO36 through 82 Ω |
| 7 | 2 | `CS_MOD` | inst -> mod | 3.3 V CMOS from IO34 through 82 Ω; 10 kΩ pull-up to 3V3 on the MCU side |
| 8 | 1 | `DIG_GND` | return | = the main board's ground (PWR_GND) at J-UMB via NT-DIG; CS's pair partner |

Twisted pairs (T568B, by contact): (1,2) (3,6) (4,5) (7,8) = by conductor: (8,7) (6,3) (5,4) (2,1). Every conductor keeps its intended partner.
No MISO, no presence line, no shield, no -12 V, no spare. Eight of eight used.

---

## 1. Connector, conductor map, cable

### 1.1 The pin map (settled)
- `umbilical-pinmap` value: `"1,2 BREATH/AGND | 3,6 +12V/PWR_GND | 4,5 SCLK/MOSI | 7,8 CS/DIG_GND"`, status settled, owner ADR 0004 — `config/figures.yaml:384-388`. Table form: `docs/decisions/0004-cv-interface-module.md:1004-1007`; conductor budget `0004:100-104`.
- Exact per-pin order (instrument drawings): 1 BREATH, 2 AGND, 3 +12V, 6 PWR_GND, 4 SCLK, 5 MOSI, 7 CS, 8 DIG_GND — `hardware/carrier/carrier.md:59-60`, `carrier.md:269-272`.
- Supersession: the earlier pairing (SCLK/DIG_GND, MOSI/CS) was revised 2026-09-21; SCLK and CS swapped (`0004:1006-1007` and following paragraphs). Old spellings are forbidden patterns (`figures.yaml:390`).
- Why: CS needs the ground partner (it frames the word; with no MISO a mis-frame is unreadable and sticky). SCLK+MOSI share a pair; their mutual coupling is closed at the receiver (`figures.yaml:389`). The power pair sits between the analog pair and the digital pairs (`0004`, "The power pair still guards the analog pair").

### 1.2 Contact vs conductor: contact = 9 - N (ADR 0021 amendment 2026-11-22)
- "Each etherCON carries conductor N of `umbilical-pinmap` on its contact 9 − N" — `docs/decisions/0021-pcb-mount-ethercon.md:683-692` (decision 1), `figures.yaml:391` (`contacts:` field), `hardware/interfaces/spi-link/spi-link.md:97-107`.
- Reason: seen from the tail the etherCON's contact 1 is on the left and J-UMB pin 1 on the right; the adapter's eight tracks run straight, so the reversal is in the numbering. The cable is straight contact-to-contact, so **the module's etherCON carries the same reversed order and the module board must wire contact 9 − N to conductor N's net** (`spi-link.md:103-105`; `0021` "What this changes": module sheet J3 is wired reversed, its copper was not re-laid because "We're going to completely relay out the module").
- Authoritative netlist (exported): `hardware/interfaces/spi-link/netlist.yaml:100-148`:
  - `BREATH_SENSE`: J-UMB.1, J-UMB-INST.8, J-UMB-MOD.8
  - `AGND_SENSE`: J-UMB.2, INST.7, MOD.7
  - `UMBILICAL_POS12`: J-UMB.3, INST.6, MOD.6
  - `SCLK`: J-UMB.4, INST.5, MOD.5
  - `MOSI`: J-UMB.5, INST.4, MOD.4
  - `PWR_GND`: J-UMB.6, INST.3, MOD.3
  - `CS_MOD`: J-UMB.7, INST.2, MOD.2
  - `DIG_GND`: J-UMB.8, INST.1, MOD.1
- `tools/kicad.py check` holds every board's connector (incl. the module's etherCON against `J-UMB-MOD`) to this sheet (`spi-link.md:77-81`). A new module board must keep `J-UMB-MOD`'s pin-to-net map or the check fails.
- Pairs: the four twisted pairs of contacts mirror onto themselves, so each conductor's partner is unchanged (`figures.yaml:391`, `0021:691-692`).
- Stale-wording trap [inferred]: any module-side text saying "etherCON pin N = J-UMB pin N" is forbidden (`figures.yaml:390`); `power-entry-instrument.md`/`dig-gnd-topology` still say "the etherCON's pin 6 / pins 6 and 8" meaning CONDUCTORS 6 and 8 (`figures.yaml:392` false_positive_note_3 says conductor numbers on instrument pages are right).

### 1.3 Connectors
- Instrument: `J-UMBILICAL-INST`, Neutrik **NE8FAV** (etherCON A-series, vertical PCB, THT), soldered to `PCB-UMB-ADAPTER` behind the tail cap; rated **1.5 A per contact**, <=57 V, >1000 mating cycles; mates with "NE8MC* or any standard RJ45 plug" — `hardware/interfaces/spi-link/bom.csv` row `J-UMBILICAL-INST`.
- Adapter -> main board: `J-UMB-SKT` (Sullins NPPC081KFXC-RC SMT socket) on the adapter; `J-UMB` (1x8 2.54 mm right-angle header, hanxia HX PZ2.54-1x8P WZ, 3 A/pin) on the main board; one mated contact per conductor, no cable inside the body — `spi-link.md:88-95`, `spi-link/bom.csv` rows `J-UMB`, `J-UMB-SKT`, `PCB-UMB-ADAPTER`.
- Module (current design, same part): `J-UMBILICAL` = NE8FAV soldered into the module main board, ADR 0023 — `hardware/bom.csv:99`.
- Current-rating rule: the +12 V/PWR_GND path must be rated above the module's current-limit TRIP, not just typical draw; the etherCON's 1.5 A contact is the limiting element (`spi-link.md:117-122`, `carrier.md:486-493`). **A new module must keep its worst-case sustained delivery under 1.5 A** [inferred from that rule].

### 1.4 Shell / shield / G tab
- etherCON housings are plastic, "Isolated to panel ground" [ds]; the G (shield) tab is on **no net** at the instrument ("goes nowhere") — `spi-link/netlist.yaml:70-71`, `spi-link/bom.csv` row `PCB-UMB-ADAPTER`, `hardware/boards/umb-adapter/README.md` (head), ADR 0027 "What it is not" (`0027:177-179`).
- No conductor of the umbilical is a shield.

### 1.5 Cable (`CABLE-UMB`) — status OPEN
- Row: "Cat5e patch lead, STRANDED, ~2m, UTP or STP", RJ45 both ends, qty 2, status `open` — `hardware/bom.csv:236` (source row is in `hardware/unplaced.csv`).
- Straight-through is mandatory; stranded, never solid core (`0004:959-966`). It is a consumable.
- **Gauge is open**: three derivations assume 24 AWG; a stranded patch lead is commonly 26/28 AWG at 1.6-2.6x the resistance; decided by reading the jacket or measuring at E6 (`bom.csv:236`). Sims sweep to 28 AWG (`power-entry-instrument/sim/README.md`, intro).
- Cable-side shell `J-UMBILICAL-CABLE`: NE8MC is discontinued, NE8MX successor adds a 4.5 mm lower bound on cable OD; variant TBD, and whether NE8MX latches in the NE8FAV is unconfirmed — `hardware/bom.csv:221`.
- Electrical model used in sims: Belden 1752A, 100 ± 12 Ω, 70 % velocity, 90 Ω/km (`interfaces/spi-link/sim/README.md`, intro). ADR 0005 round trip ~0.34 Ω at 24 AWG (`0005:98-101`); breath pair ~200 pF (`0003:451`).
- **DISAGREEMENT (both live):** ADR 0004 says "Shielded (STP/FTP) preferred" (`0004:963-966`); the BOM row says "A SHIELD BUYS NOTHING HERE: neither etherCON terminates it" (`bom.csv:236`), consistent with ADR 0027 (`0027:177`). Newer statements (BOM row citing ADR 0027, 2026-09-30) say UTP and STP serve alike.

### 1.6 Wrong-lead hazards the instrument is built to survive
- Rollover/console lead (3<->6): reverse polarity. `D-REVSHUNT` SS34 (DO-214AB/SMC), cathode to +12 V, at J-UMB ahead of Q-INRUSH and L-BUCK-IN; it conducts hard and relies on **the module's switch seeing a short and latching off** — `0004:973`, `power-entry-instrument.md:72-75`, `power-entry-instrument/bom.csv` row `D-REVSHUNT`.
- 10/100 crossover ((1,2)<->(3,6)): +12 V onto the breath buffer output — designed safe: buffer runs from +12 V; R1 1 kΩ dissipates 139 mW in a 0.66 W part; module-side 10 kΩ + BAV99 bound the rest (`0004:974`, `breath-sense-link.md:633-640`, `breath-sense-link/bom.csv` row `R-SER-BREATH-INST`). **The new module's breath input must also survive/behave with 12 V and with PWR_GND on that pair, and its +12 V output must survive being connected to a ~1 kΩ source** [inferred].

---

## 2. Power the instrument takes

### 2.1 Topology at the instrument (frozen hardware)
Drawing and prose: `hardware/carrier/power-entry-instrument/power-entry-instrument.md:42-67`, `:190-229`.
- `UMBILICAL_POS12` (J-UMB pin 3) -> `D-REVSHUNT` SS34 + `D-TVS-PWR` SMAJ15A across the pair (to PWR_GND) -> `Q-INRUSH` AO3401A P-FET (source at connector, drain = `INST_POS12`).
- On `INST_POS12` (one node, `hardware/nets.yaml:473-486`): `C-STRIP-BULK` 2 x 220 µF 25 V polymer; the LED row (13 x WS2815B-V1, each with 100 nF) direct; REF5050 (via 330 Ω + 15 V zener) and OPA2197 V+; `L-BUCK-IN` 22 µH -> `C-BUCK-IN` 100 µF electrolytic -> `U-BUCK` R-78E5.0-1.0 (12 V -> 5 V, 1 A, ~330 kHz) -> ideal-diode OR (`U-USBOR` LM74700-Q1 + `Q-USBOR`) -> `INST_5V_A` -> Matrix (ESP32-S3) 5 V pin; the Matrix's own LDO makes the only 3V3.
- Total capacitance behind Q-INRUSH ≈ 541 µF (`power-entry-instrument.md:234-235`).
- **No fuse and no power switch on the instrument** (`power-entry-instrument.md:77-78`, `0005:261-266`, `0005` "There is no power switch on the instrument"). The current limit and the on/off switch are the module's job.

### 2.2 Voltage: nominal and what the instrument tolerates
- Nominal: +12 V. As currently fed: U-ISO's 12 V ±~3.1 % less load switch, cable and Q-INRUSH ≈ **11.8 V arriving** (`0005:104-108`, `power-entry-instrument.md:105-109`). (ADR 0005's older "~11.4 V" row subtracts a Schottky no longer in the path; amended 2026-10-01.)
- Upper limits on `INST_POS12` (lowest rating first):
  - **13.5 V** absolute max — WS2815B-V1 VDD; nothing on the instrument clamps below this (`power-entry-instrument.md:305-319`). Owner accepted the unclamped 13.5-16.7 V band 2026-10-01 (`0027:322-331`).
  - `D-TVS-PWR` SMAJ15A: 15 V standoff, 16.7 V min breakdown, clamps up to 24.4 V at rated pulse (`power-entry-instrument.md:249`, `:309-310`; `breath-excitation-reference.md:133-136`).
  - REF5050 VIN abs max 18 V, protected by R-REF-IN 330 Ω + 15 V zener (`breath-excitation-reference.md:133-155`). OPA2197 abs max 40 V. Q-INRUSH V_DS −30 V, V_GS ±12 V (gate sits at half the input) (`power-entry-instrument.md:246-251`).
  - Sim with supply at +3.1 %: INST_POS12 peaks 12.20-12.34 V; hot-plug ring at J-UMB peaks **14.69 V**, 0.31 V under the TVS standoff — "the thinnest margin in this suite" (`power-entry-instrument/sim/README.md`, table rows `supply-hot-plug`, `led-pwm`). **A module supply set higher than ~12.4 V would eat that margin** [inferred].
- Lower limits:
  - R-78E5.0-1.0 minimum input **8 V** (not the 7 V on its features line) (`power-entry-instrument/bom.csv` row `U-BUCK`). Sim: buck input never below 10.70 V even with LED PWM + Matrix swinging (`sim/README.md`, `led-pwm-matrix`).
  - REF5050 needs VIN ≥ 5.2 V; it sees INST_POS12 − 0.40 V (`breath-excitation-reference.md:147-149`).
  - Breath buffer (OPA2197 on INST_POS12) must reach 4.86 V + headroom; LED row wants 12 V [inferred: practical floor is set by the WS2815's 12 V nominal and the LT1641 `ON` turn-off, 9.33-9.90 V in the current module, `umbilical-load-switch.md:452`].
  - No explicit "accepted input range" line exists in the corpus; the above ratings are what bound it [inferred].

### 2.3 Current
- `umbilical-current` = **359 mA** typical play, status **blocked** on E6; it is an upper bound (includes the deleted display board) — `config/figures.yaml:778-786`. Derivation: 226 mA x 5 V /(0.9 x 11.4 V) + 248 mA = 358.1 mA.
- ADR 0005 load table (`0005:189-193`; all rows are upper bounds, none measured):
  - Quiescent (booted, LEDs blanked): 180 mA @5 V, 123 mA @12 V direct, **212 mA** umbilical
  - Typical play: 226 / 248 / **359 mA** (4.1 W)
  - Clamp-legal worst (lighting budget spent on the matrix): 928 / 119 / **579 mA** (6.5 W)
  - Clamp fails, strip-era latched full white: **~1522 mA** (strip-era bound; with 13 LEDs a latched row is far less, `0005` amendment 2026-09-30)
  - DISAGREEMENT inside ADR 0005: the table says clamp-legal worst 579 mA; `0005:352` says "clamp-legal worst case of ~630 mA plus ramp current". Both live.
- `led-row-current` = **170-195 mA** full white, 13 x WS2815B-V1 on 12 V, status blocked on E6; blanked ~26 mA (<2 mA each) — `figures.yaml:789-799`. Per LED max 15 mA (0.18 W/12 V). PWM "scan" ~2 kHz, refresh ~4 kHz, whole row switches its current at that rate (`power-entry-instrument.md:491-496`); sims use up to 0.367 A swing (`:506`).
- Constant-power part: the buck draws ~1.26 W in at typical play (negative input resistance ≈ −103 Ω) (`power-entry-instrument.md:100-103`). 5 V rail bottom-up worst ≈ 0.82 A of the buck's 1 A (`:144-151`).
- Instrument analog block on 12 V: ~13 mA (REF5050 ~1 mA + OPA2197 2 x ~1 mA + sensor 10 mA) (`breath-sense-link.md:573`).
- Since ADR 0027 this current comes from an isolated converter; the rack sees ~0.22 A on each of ±12 V typical (`figures.yaml:785` rack_note) — module-side, will be redesigned.

### 2.4 Inrush / hot-plug (instrument-side, frozen)
`power-entry-instrument.md:190-303`, sims `power-entry-instrument/sim/README.md`.
- Q-INRUSH is a Miller-integrator inrush limiter: gate divider R-INRUSH-GS/G 1 MΩ/1 MΩ, C-INRUSH-GS 1 µF, C-INRUSH-GD 22 nF + R-INRUSH-GD 22 Ω, D-INRUSH-RST 1N4148W.
- At plug-in the node on the cable side holds **nothing that stores charge** (only D-REVSHUNT, D-TVS-PWR capacitance and the gate network) (`nets.yaml:469-471`).
- Delay ≈ 0.15 s before the ramp; ramp ≈ 400 V/s -> ≈ 0.22 A charging 541 µF, ~30 ms by arithmetic, **~50 ms 10-90 %** in sim; instrument up in **93-183 ms** after a hot-plug; cold start 108-238 ms (`power-entry-instrument.md:240-257`, `sim/README.md` rows `cold-start`, `hot-plug`).
- Source peak current on hot-plug: `hotplug-iso-ocp` = **0.49-0.54 A** at every corner (`figures.yaml:734-740`). (The whole-system deck reports 0.33-0.34 A peak — `interfaces/system/sim/README.md:169,212-213`; different deck, both far under limit.)
- When on: V_GS = −V_in/2; R_DS(on) ≤ 60 mΩ -> ~22 mV at 0.36 A, 66 mV at 1.10 A (`power-entry-instrument.md:246-248`).
- Plug ring at J-UMB: damped by R-INRUSH-GD to 14.2-14.3 V nominal supply, 14.69 V at +3.1 % (`:264-267`, sim README).
- **Recorded hazard — quick replug:** a replug within tens of ms (bulk still charged, Q-INRUSH still enhanced) is a hot-plug WITHOUT the limiter: 541 µF straight onto the source through the cable. At 30 ms the present module's converter reaches its 1.84 A OCP threshold for 0.1-0.45 ms; at 200 ms it is clean (`power-entry-instrument.md:275-283`, `0027` Consequences A4-9). E6 decides. **The new module's supply/limiter must tolerate this un-limited replug** (the instrument cannot fix it).
- Without Q-INRUSH every hot-plug hit the source's current limit for >100 µs; that is why it is at the instrument (`sim/README.md`, "What it says that the page does not").

### 2.5 What the instrument assumes of the module's supply
- **A current limit at the source, ~1.0 A nominal** (present part: LT1641-1, R-ILIM 50 mΩ -> 0.78 / 0.94 / 1.10 A; foldback floor 240 mA at V_out = 0) — `0005:310`, `0005:338-339`, `umbilical-load-switch.md:54-63`. The instrument's only protection against its own internal short is this limit ("There is no fuse... The current limit is at the module", `power-entry-instrument.md:77-78`).
- **Latch-off, not auto-retry.** "`-1` latches off and `-2` auto-retries, and auto-retry into a persistent fault reproduces the oscillating-protection behaviour this design exists to avoid" (`0005` "The part is not a TPS2553" section). D-REVSHUNT relies on the latch ("the load switch becomes the fuse"). Restored by cycling the panel toggle (`umbilical-load-switch.md:438-441`, `:469-474`).
- **A panel power switch at the module** is the instrument's only on/off (`0005` "There is no power switch on the instrument"). Module-on/instrument-off is the NORMAL idle state (`0004` "The module's normal off state").
- **A programmed start ramp and a fault timer longer than the start.** Present values: `loadswitch-gate-cap` 82 nF -> 49-197 ms ramp (98 ms typ) (`figures.yaml:570-573`); `loadswitch-timer` 10 µF, 95.6 ms worst-case timer vs a 47.5 ms current-limited start with Q-INRUSH failed short (`umbilical-load-switch.md:252-306`). With Q-INRUSH working the switch never enters current limit on cold start, hot-plug or late replug (`power-entry-instrument/sim/README.md`, TIMER paragraph).
- Limit window: must sit above clamp-legal worst (~0.58-0.63 A + ramp current) and below the etherCON's 1.5 A contact (`0005:349-356`).
- **The supply should be galvanically isolated from the rack 0 V, or otherwise keep the instrument's breath-/LED-correlated return current out of the rack ground** — ADR 0027's whole purpose (pitch error < 0.01 cents). "The instrument must have no other path to the rack's ground" (`0027:217`). This is a module-side decision, but the instrument's ground scheme (PWR_GND = DIG_GND at the instrument, section 3) is built around it.
- Regulation assumed in sims: 12 V ±3.1 %, 50 mV p-p ripple (RPA20) (`hardware/module/power-entry/power-entry.md:220`).

### 2.6 Ripple / noise requirements
- No explicit ripple spec on the 12 V feed is stated anywhere in the corpus [searched]. What exists:
  - The buck's input LC (22 µH / 100 µF, f0 3.39 kHz) is damped by C-BUCK-IN's ESR; `instrument-input-z-margin` = 55x worst / 159x nominal (peak 0.65 Ω at 4.0 kHz) with the cable and present source behind it (`figures.yaml:727-732`). A source with a very different output impedance changes this sim [inferred].
  - The breath sensor's excitation is a REF5050 off INST_POS12 (not ratiometric to the rail), so rail ripple reaches breath only through REF5050/OPA2197 PSRR (`0005:63-71`, `breath-excitation-reference.md`).
  - The instrument is itself a noise SOURCE on the feed: LED row PWM 2-4 kHz up to 0.195-0.367 A swing; INST_POS12 ripple 17-145 mV p-p (`power-entry-instrument/sim/README.md`, `led-pwm`). The module must keep that off its CVs (`led-pwm-rail-ripple`, `led-pwm-pitch`, `figures.yaml:742-809`).

### 2.7 USB attached (bench OR)
- The Matrix's own USB-C VBUS feeds its `VCC_5V` through its on-board D1 (B5819WS); the buck feeds the same rail through the ideal-diode OR `U-USBOR`/`Q-USBOR` (LM74700-Q1 + DMN3404L, replaces the old D-USBOR SS14 since 2026-10-05, #39) — `power-entry-instrument.md:339-417`.
- Sim: no back-feed either way (<1 nA into the buck, 1.2 µA into the host); **VBUS cannot reach the buck's input or INST_POS12, so nothing is back-fed onto the umbilical** (`:348-349`, table `or-both`).
- **On USB alone: MCU, matrix and keys only. No 12 V -> no breath sensor, no reference, no LED row; BREATH_SENSE is not driven with a valid signal** (`:321-335`). SPI still runs if firmware runs [inferred] — pads drive SCLK/MOSI/CS into the cable at 3.3 V.
- Rack + USB together: load share on the 5 V rail is uncontrolled; firmware caps the matrix (~120 mA) while a USB host is attached (`:157-176`, `firmware/README.md:242-259`).
- Ground: a USB lead to a computer while the umbilical is in joins the isolated return to mains earth — bench only (`0027:217-225`). Since issue #37 there is no external USB; the Matrix's USB-C is reachable only with the lid off. MIDI out (TRS) joins no ground.

---

## 3. Grounds at the instrument end

- **`PWR_GND`** (conductor 6): the main board's layer-2 plane, one unbroken plane from J-UMB to the mouth end; the whole board's return; the bottom plate and the aluminium key plate bond to it, never to AGND (`power-entry-instrument.md:421-460`, `nets.yaml:488-513`).
- **`DIG_GND`** (conductor 8): tied to PWR_GND **at J-UMB** by `NT-DIG` (a KiCad net tie, copper only) — owner 2026-09-26, ADR 0018 decision 5 (`0018:55`), `spi-link.md:123-135`, `carrier/netlist.yaml:114-119,204-206,280`. So at the instrument, conductors 6 and 8 are one node. SPI lines are routed over the unbroken plane so each edge returns under its trace to pin 8.
- **`AGND_INST`**: an island on layer 2 under the analog block only (sensor, REF5050, U-BUF, ADC divider, C-AA-ADC, analog side of U-ADC), joined to PWR_GND at ONE tie `NT-AGND`, placed **under U-ADC** (not at the connector) (`power-entry-instrument.md:436-450`, bom row `NT-AGND`). ~13 mA of analog return flows across the island to that tie.
- **`AGND_SENSE`** (conductor 2): = AGND_INST through R1b 1 kΩ. Taken near the sensor's own GND pin (as laid out, at U-BUF's ground pin beside the sensor — tens of µV fixed offset) and run as a pair with BREATH_SENSE the length of the board (`breath-sense-link.md:161-181`). It carries no power current; any island-to-plane voltage is common-mode to the pair and "is the module in-amp's to reject" (`power-entry-instrument.md:451-456`).
- Clamps (D-TVS-PWR, D-REVSHUNT, U-TVS-SPI, both D-TVS-BREATH) all return to the PWR_GND plane at the connector, never to the island (`power-entry-instrument.md:457-459`).
- Consequences the module must respect:
  - Because 6 and 8 are tied at the instrument, **about half the instrument's supply return comes back on conductor 8** if the module also ties them; the instrument's ground then sits above the module's by I·R of the two in parallel: ~32 mV typical at 24 AWG, ~0.26 V worst (1.10 A, 28 AWG) (`spi-link.md:194-203`). The SPI receiver's thresholds must tolerate that ground offset; so must the breath receiver's common-mode range (AGND_SENSE arrives offset by the same amount relative to module ground) [second half inferred].
  - **`AGND_SENSE` must not be merged with any module ground** ("DO NOT MERGE IT WITH AGND_MOD", `nets.yaml:401-410`). Only a high-value bias return (present design: 1 MΩ each leg) may connect the pair to module analog ground.
- What the instrument documentation assumes of the module end — `dig-gnd-topology` (`figures.yaml:613-622`, settled, owner `module/power-entry`): one star at the Eurorack power header's ground pins (BUS_GND); AGND_MOD and DIG_GND each tie there through their own net tie; PWR_GND is the isolated return, joined to DIG_GND **at the module's etherCON** (`NT-UMB-MOD`, the mirror of NT-DIG) and reaching the star only through DIG_GND; no AGND_MOD-DIG_GND bridge under the DAC. This is a MODULE decision and is free to change in the redesign; the instrument side only fixes that 6 and 8 are common at its end and that pin 2 is a sense leg.

---

## 4. SPI

### 4.1 Fixed by controller HARDWARE (cannot change)
- **Signals: SCLK, MOSI, CS_MOD only. No MISO** on the umbilical (IO37 MISO serves the on-board MCP3202 only) — `spi-link.md:43-49`, `carrier.md:269-279`. Write-only link; nothing can be read back from the module. No LDAC/CLR/reset/second chip-select line exists.
- **Driver: the ESP32-S3's own GPIO pads** (Waveshare ESP32-S3-Matrix): SCLK = IO35, MOSI = IO36, CS_MOD = IO34 — `carrier.md:269-271`, `firmware/README.md:108-110`, `carrier/netlist.yaml:236-253`. There is NO buffer/driver IC on the instrument side. **3.3 V CMOS levels** (V_OH ~3.3 V unloaded).
  - Pad output resistance 17 Ω (strongest drive) to 35 Ω (default); edges 1-3 ns (unpublished, swept) (`spi-link.md:238-240`, `spi-link/sim/sims.yaml:34-35`).
  - SPI2 runs through the GPIO matrix (IO35/IO36 are swapped vs the IO_MUX FSPI set); irrelevant at 2 MHz (`spi-link.md:308-319`).
- **Series/source termination: `R-SPI-SER` x3 = 82 Ω 1 %** pulse-proof 1206 (Vishay CRCW120682R0FKEAHP), one in each line at the driving end — `spi-series-r`, `figures.yaml:363-368`; `spi-link.md:213-256`. Source impedance seen by the line = 99-117 Ω against the cable's 88-112 Ω. First step at the far end: rising 3.04-3.32 V, falling 0.00-0.26 V (into a high-impedance, unterminated receiver). Superseded values: 220 Ω, then 100 Ω.
- `U-TVS-SPI` SP0504BAHTG (30 pF/channel) on the **pad side** of R-SPI-SER, to PWR_GND (`spi-link.md:155-156`, bom row).
- `R-CS-PULL-INST` 10 kΩ from IO34 to the Matrix's 3V3, on the MCU side of the 82 Ω: holds CS high while the ESP32 resets/boots (IO34 has no pull at reset; not a strapping pin) (`spi-link.md:368-378`, `carrier.md:273`). **There are no pulls on SCLK or MOSI at the instrument**: during reset/boot or when unpowered they float at the instrument end — the module must define them [inferred from `spi-link.md:346-362` and the bom, where all SCLK/MOSI pulls are module rows].
- The same SCLK/MOSI pads also drive the on-board MCP3202 (through R-ADC-SER 47 Ω, after the split), so **SCLK and MOSI toggle on the umbilical during every ADC read with CS_MOD high** (24 clocks at 0.9 MHz per pass) (`carrier.md:276-279`, `breath-adc.md:254-271`). The module must ignore clocks while CS is high.
- Return: DIG_GND on conductor 8 (pair partner of CS); SCLK/MOSI share pair 4/5 with each other and return on other pairs (`spi-link/sim/README.md`, "The cable is two different lines").
- Minimal internal inconsistency to know: `spi-link.md:377` says IO34 is J-MCU pin 7 and 3V3 pin 15 (matches `carrier.md:440-443` and `carrier/netlist.yaml:125-126`); `spi-link.md:429-430` still says "pin 13 (3V3) is beside pin 14 (IO34)" — stale old pin order. Does not affect the umbilical.

### 4.2 Fixed by firmware/config (cheap to change — no firmware exists yet)
`firmware/README.md:14-15`: "Nothing here yet". Everything below is a written requirement, not code.
- **SPI mode 1** (CPOL 0, CPHA 1), **2 MHz**, **one 32-bit frame per transaction, six frames per pass**, pass rate **4 kHz** (250 µs) — `firmware/README.md:119-122`, `latency-budget.md:181-210`, `loop-budget` `figures.yaml:749-753` (186-227 µs of 250 µs). Mode 1 because the DAC8568 clocks DIN on SCLK's falling edge.
- CS timing contract at the pads (exists because of the present module's RC + Schmitt receiver): CS falls no later than SCLK's first rising edge; stays low ≥ 250 ns after the last falling edge; high ≥ 250 ns between frames (`firmware/README.md:123-138`, `spi-link.md:176-192`). A different receiver changes what is needed, but firmware can supply similar margins.
- Polling transactions on an acquired bus (interrupt-driven does not close at 4 kHz) (`firmware/README.md:152-154`).
- **Statelessness rule: refresh all six DAC words every pass; refresh control registers (internal-reference enable, clear-code) periodically; never write-on-change** (`firmware/README.md:51-55`, `:155-157`, `:83-91`).
- Fix IO35/IO36 drive strength at the default or below (`firmware/README.md:116-118`).
- No LED update during an ADC transaction (`firmware/README.md:112-115`).
- Budget headroom for change: SPI2 carries 6 x 32 bits @ 2 MHz (96 µs) + ADC 26.7 µs + 9 µs/transaction; ~23-64 µs spare per pass. More/longer frames or a slower clock eat it; 8 kHz does not close (`latency-budget.md:187-210`). ADR 0004: payload needs ≥1.5 MHz, 2 MHz specified (`0004` "What goes over the cable").
- Clock ceiling [inferred]: the 82 Ω source-matched link was simulated only at 2 MHz with the present receiver; E11 is the bench gate ("SPI over the umbilical at length", `latency-budget.md:163,167`).

### 4.3 What DAC the documents assume
- **DAC8568, C grade, `DAC8568ICPW(R)`** (octal 16-bit, internal 2.5 V reference x2 = 5.000 V full scale, zero-scale power-on reset; C grade needs AVDD 5.0-5.5 V) — ADR 0006 (`0006:207`, "Resolved: what the outputs do at power-on"), `hardware/module/dac8568/bom.csv` row `U-DAC`.
- **Channel allocation (ADR 0006, `0006:13-17`):** Pitch = DAC ch 1 (−2 to +7 V, 1 V/oct); Mod 1-4 = DAC ch 2-5 (±10 V at the op-amp, `Vout = 4·Vdac − 3·V_ref`); ch 6 = spare (was breath ambient-zero, deleted); ch 7 = shared mod offset reference **3.3333 V** (`mod-reference`, `figures.yaml:416-418`), refreshed every pass (`0006:306`); "six of eight channels used, two spare". **Breath is NOT a DAC channel.** Whether "ch 1" means DAC8568 channel A or B (0- vs 1-indexed) is not stated anywhere I read [open].
- **Frame:** 32-bit DAC8568 frame; the documents name the *contents* only: frames carry data words plus the software-reset, clear-code register and internal-reference-enable commands (`spi-link.md:362-366`). **No command bytes/hex words are written anywhere in firmware/ or config/** [searched firmware/README.md, config/, dac8568.md].
- **LDAC:** strapped to GND by a 0 Ω (`R-LDAC`) — synchronous update on each write; no LDAC line from the instrument (`hardware/module/dac8568/dac8568.md:22`, `dac8568/notes.md:22-32`).
- **CLR:** not driven by anything; pulled inactive (high) by R-CLR-PU, hand-assert pad LK-CLR; "nothing drives it" (`dac8568.md:21`, `breath-sense-link.md:64`). The DAC's own power-on reset is the only clear in normal use (`firmware/README.md:72-81`).
- **Internal reference is disabled at power-on** and needs an explicit enable write at boot; until then all outputs are 0 V (`0006:861`, `0006` power-on table).
- **Update rate:** all six words every 250 µs (4 kHz); pitch additionally "immediately on note change" (`0006` "Channels do not share an update rate"). Mod reconstruction corner ~1.94 kHz, pitch ~15.9 kHz (`latency-budget.md:70`).
- Firmware defaults: mod/breath ranges default 0-8 V, bipolar opt-in (`0006` "Firmware defaults and bring-up rules").
- **All of 4.3 is firmware/config + module hardware. None of it is fixed by the controller's boards.** A different DAC (different frame length, mode, channel count) is a firmware change, subject to: write-only, three wires, 3.3 V levels through 82 Ω, and the loop budget.

### 4.4 What the present module receiver looks like (for reference; module half, to be rewritten)
- Pulls at the cable node: SCLK and MOSI 10 kΩ down; CS 100 kΩ up to LOGIC_5V (`R-CS-PULL-MOD`); weak on purpose: with the instrument plugged in but unpowered a stronger pull-up to 5 V drives current through the ESP32's pad clamp (10 kΩ -> 430 µA; 100 kΩ -> 45 µA into the dead 3V3 via the 10 kΩ) (`spi-link.md:368-413`). **Any new module pull-up on CS above 3.3 V must stay weak for this reason; the ESP32 pad is not 5 V tolerant** [second clause from `0003` "The ADC stays on 3.3 V"].
- Link states table (unplugged / plugged-instrument-off / booting / running): `spi-link.md:397-402`. Booting node = 3.45 V with ≤17 µA into the pad clamp.
- Receiver: 74AHCT14 Schmitt (TTL thresholds, V_T+ 0.9-2.1 V, V_T− 0.5-1.7 V) behind an RC per line, then 74AHCT125 on the DAC's rail (`spi-link.md:160-171`). Why: `cs-fall-reentry` (0.10 V re-entry past TTL V_IL at the bare cable node at the worst corner) and `spi-pair-crosstalk` (SCLK->MOSI glitch 0.21-0.33 V at the Schmitt input; **1.21 V at the bare cable node**; a Schmitt without the RC still fails) — `figures.yaml:676-687`, `spi-link/sim/README.md` table. **These are properties of the frozen instrument end + cable; any new receiver must be TTL-/3.3 V-threshold compatible, have hysteresis and filtering on all three lines, and reject a ~20 ns ~1.2 V glitch on MOSI coincident with SCLK edges.**
- Hot-plug: SCLK/MOSI spike to 1.2-1.3 V at the receiver as contacts make; a low-threshold part may clock one bit; harmless because CS then rises (`spi-link.md:415-424`, `system/sim/README.md:169`).

---

## 5. Breath

### 5.1 Sensor and excitation (all instrument-local)
- Sensor: **MPXV4006DP** (0-6 kPa gauge, case 1351-01), soldered at the main board's mouth end (`breath-sense-link.md:54`, `:102-117`). Fallback MPXV7007DP is documented but NOT fitted (`:260-496`).
- Excitation `VS` = **5.000 V from a REF5050IDR** (±0.05 %, 3 ppm/°C) buffered by half an OPA2197 through R-ISO-REF 37.4 Ω with dual feedback, all powered from `INST_POS12` — `breath-excitation-reference.md:9-11`, `:121-129`, `carrier.md:112-130`. **Nothing is sent from the module as a reference; the signal is ratiometric only to the instrument's own REF5050.** The module receives an absolute voltage.
- Transfer function: `Vout = VS x (0.1533·P + 0.053)`; slope `breath-sensor-slope` = **0.7665 V/kPa** at VS = 5 V (`figures.yaml:136-141`).
- `sensor-full-scale` = **4.86 V** at 6 kPa (4.864); **pedestal 0.265 V typical** at 0 kPa (NOT 0.2 V) (`figures.yaml:54-59`). Offset band per datasheet: V_off 0.152 / 0.265 / 0.378 V (`hardware/module/breath-receive-stage/breath-receive-stage.md:291-293`). Span 4.6 V typ.
- `breath-working-point` (pressure at a hard blow) is **DISPUTED**, candidates 2.8 kPa / 0-5 kPa / 3-4 kPa; decided by E2 (`figures.yaml:535-541`). 2.8 kPa -> 2.41 V at the buffer.
- Sensor response ~1.0 ms 10-90 % (family figure) (`breath-adc.md:181-184`); datasheet decoupling fitted: 1 µF + 10 nF on VS, 470 pF on VOUT ahead of the buffer (`breath-sense-link.md:183-193`).
- Zero shifts with mounting; must be zeroed after install (Note 5) (`breath-sense-link.md:116`, `:195-206`).

### 5.2 The signal on pair 1/2
- Driver: **`U-BUF` B = half an OPA2197 as a unity follower, V+ = INST_POS12 (~12 V), V− = AGND_INST** (`carrier.md:142-143`, `:527`; `0003` "The breath buffer moves to +12 V"). Output swing to within 125 mV of ground at 10 kΩ (`0003` same section).
- `BREATH_SENSE` (conductor 1) = buffer output through **R1 = 1 kΩ 1 %** (Panasonic ERJ-P08F1001V, 1206 anti-surge 0.66 W).
- `AGND_SENSE` (conductor 2) = AGND_INST (at the sensor/buffer ground) through **R1b = 1 kΩ 1 %**, same part (`breath-sense-link/bom.csv` row `R-SER-BREATH-INST`, `breath-sense-link.md:514-526`, `:604-605`). Both "unretrofittable".
- **Differential voltage (BREATH_SENSE − AGND_SENSE), open circuit: 0.265 V (0.152-0.378) at rest -> 4.86 V at 6 kPa; ~2.41 V at the 2.8 kPa candidate. Unipolar positive. Source impedance 1 kΩ per leg, balanced (2 kΩ differential).**
- Common mode relative to module ground: AGND_SENSE sits at the instrument's analog ground, which is offset from the module's by the PWR_GND/DIG_GND drop (tens of mV typ, up to ~0.26 V fault-level; `spi-link.md:194-203`) plus LED-PWM-rate components. ADR 0003 budget used 58.9 mV of PWR_GND drop at 350 mA (`breath-sense-link.md:534-536`).
- Clamps at J-UMB: `D-TVS-BREATH` x2 = PESD12VL1BA (12 V standoff, bidirectional, V(BR) ≥14.2 V, 19 pF typ at 0 V / ~13.7 pF at 4 V, 50 nA max leakage), one on each leg **to PWR_GND** (`breath-sense-link/bom.csv` row; `breath-sense-link/sim/README.md`). Changed from PESD12VS1UA (160 pF) by #32.
- **No filter capacitor at the instrument end** ("Do not add a cap at R-SER-BREATH-INST"; ADR 0003's "band-limit at both ends ~500 Hz" is superseded) — `breath-sense-link.md:582-587`, `0003` amendment 2026-10-04. Instrument-side bandwidth on the pair is therefore set by: the sensor (~350 Hz single-pole equivalent if 1 ms is one pole), the OPA2197 follower (wideband), 1 kΩ into the cable (~200 pF -> MHz) [last clause inferred from `0003:451`].
- Faults the pair is designed for: sustained +12 V on BREATH (crossover lead) -> R1 139 mW, survivable (`breath-sense-link.md:633-640`). An open R1 or broken conductor is **silent** — nothing detects it (`:649-657`).

### 5.3 Issue #32 (bandwidth raised to 1.5 kHz) — what changed on the instrument side
- Module: receive filter became a panel 3-way toggle 500 Hz / 1.5 kHz / WIDE (~10 kHz) (`0003` amendment 2026-10-04, `0004:1076+`). Module-side, will be redesigned.
- Instrument-side changes (all already in the frozen boards):
  1. `C-AA-ADC` -> 18 nF: the ADC anti-alias corner moved to **1.47 kHz** (was ~564 Hz with 47 nF); fixed, not switched (`breath-adc.md:81-88`, `:128-136`).
  2. `D-TVS-BREATH` -> low-capacitance PESD12VL1BA (above).
  3. Sample rate stays 4 kHz, one conversion per pass (`breath-adc.md:156-202`).
  4. The reference buffer's output impedance now matters up to 10 kHz (|Z_out| ≈ 3.7 Ω at 1.5 kHz, 26 Ω at 10 kHz); justified, not changed (`breath-excitation-reference.md:106-116`).
- Still no capacitor on the pair at the instrument.

### 5.4 What the instrument side expects the module's receiver to be
From `breath-sense-link.md:58-64`, `:600-717` (module-end section, moved verbatim; these parts are module-side and can change, but the instrument's R1/R1b/TVS choices were sized against them):
- **A true differential (instrumentation-amp) receiver sensing BREATH_SENSE − AGND_SENSE**; never referenced to local ground (`nets.yaml:401-410`; `latency-budget.md:168`).
- **High input impedance**: present design R2/R3 = 10 kΩ 0.1 % series each leg into an INA828 (GΩ inputs). The AGND leg must carry essentially no current.
- **A DC bias return for both inputs** to module analog ground: R4/R5 = 1 MΩ each (common-mode, not a differential shunt); without it the inputs float when unplugged and the amp saturates (`breath-sense-link.md:607`, `0005` withdrawn R-PD-BREATH note). The 1 MΩ pair against 11 kΩ per leg loads the signal by x0.9891 (`:624`) and sets the CMRR floor ~73 dB; R1b exists to balance R1 against that pair (60.2 dB without it) (`:663-679`).
- **Link CMRR requirement 58.5 dB** over the chosen band (DC to the mode's corner; WIDE: DC-7 kHz by owner decision) (`breath-sense-link.md:521-548`); achieved `breath-link-cmrr` = 71.7 dB worst case at 60 Hz (`figures.yaml:661-663`).
- **All band-limiting and RFI filtering at the receiver, ahead of the amplifier**: C_diff across the pair dominant (680 pF fixed -> ~10.1 kHz with 2 x 11 kΩ; +3.9 nF -> 1.57 kHz; +10 nF -> 495 Hz), C_cm 68 pF matched pair (±0.5 %) -> ~213 kHz common-mode poles (`breath-sense-link.md:608-612`, `:699-717`). The 1 kΩ at the instrument is part of each leg's 11 kΩ.
- Input protection: series 10 kΩ + BAV99 to ±12 V on both legs (`breath-receive-stage.md:75`); the pair can see +12 V/PWR_GND from a wrong lead.
- **Common-mode range**: no explicit number is stated for the receiver in what I read [searched `breath-receive-stage.md`]. Requirement implied: inputs sit 0…~5 V above AGND_SENSE, and AGND_SENSE sits within a few hundred mV of module ground in service; ±12 V-rail in-amp covers it [inferred].
- Present gain/zero (module, changeable): INA828 R_G 42.2 kΩ -> G 2.18483, effective 2.16106 after the bias divider; `inamp-full-scale` = **−9.94 V** (inverting sense; next stage inverts again) (`figures.yaml:25-30`); pedestal nulled at the in-amp REF by a buffered trimmer, `breath-zero-ref` = **0.573 V** typ, band 0.328-0.817 V (`figures.yaml:159-166`).
- With the instrument unplugged the present module's breath jack has no defined level (`0006` power-on table) — accepted.
- Noise delivered: `breath-jack-noise` (sensor-dominated; assumes a sensor noise no datasheet gives) (`figures.yaml:709-711`).
- DISAGREEMENT (both live): `firmware/README.md:93-95` says "the in-amp's `REF` pin is grounded rather than driven by a firmware zero"; `breath-receive-stage.md:309-320`, `breath-sense-link.md:60,614` and `figures.yaml:159-164` say REF is a buffered trimmer at ~0.573 V, "trimmed rather than grounded". The consistent reading is "not driven by firmware"; the word "grounded" in the firmware README is stale.

### 5.5 Does the instrument also digitise breath? Yes — a second, separate path
- The SAME buffer output node feeds (a) R1 -> the umbilical and (b) a divider R-ADCDIV 10 kΩ/15 kΩ (x0.600) + C-AA-ADC 18 nF (1.47 kHz, τ 108 µs) into **MCP3202 CH0** (12-bit SAR, VDD = VREF = the Matrix's 3V3 via 10 Ω/22 µF filter), read once per 250 µs pass at 0.9 MHz on SPI2 (`breath-adc.md:37-47`, `:81-88`, `carrier.md:142-158`). Rest ≈ 197 counts, full scale ≈ 3622, 2.8 kPa ≈ 1795.
- The divider loads the buffer with 25 kΩ, ahead of R1, so it does not unbalance the pair (`carrier.md:146`) [the "ahead of R1" consequence is inferred from the drawing].
- **The digital copy is NOT sent to the module as a breath CV.** "Breath never passes through the DAC" (`firmware/README.md:93-97`); "Breath output never digitised at all… The ADC exists for thresholds, note gating, mod routing and MIDI, not for the breath jack" (`latency-budget.md:181-185`); ADR 0006 freed DAC ch 6 (`0006:16`, "Channel 6 was freed deliberately").
- How the two relate:
  - Analog path -> module's breath jack (continuous, ~1.25-1.55 ms latency, shaped by panel GAIN/OFFSET/response/bandwidth).
  - Digital copy -> note gating/thresholds, the LED row and matrix display, MIDI, and **as a possible SOURCE for the four mod channels via the routing matrix** (so breath-derived CVs can leave on DAC ch 2-5, but that is a firmware routing choice, not a breath channel) (`firmware/README.md:346-347`, `latency-budget.md:35-37`).
  - Zero authority is split: firmware zeroes only its ADC copy (power-on capture, never leaves the instrument); the analog path is zeroed at the module (trimmer + panel OFFSET) (`0006` "Channel 6 was freed deliberately", `firmware/README.md:93-97`).
  - The digital copy is also the instrument's only 12 V-present sense (reads ~0 with INST_POS12 down) (`firmware/README.md:233-241`).
  - The instrument reads breath BEFORE the cable, so it cannot see a broken breath pair (`0004` "Why the module does not need to know").

---

## 6. Everything else crossing the umbilical / assumed of the module

Every net in `hardware/nets.yaml` with an end on the module AND an end on the instrument (lines 393-513): `BREATH_SENSE` (393-399), `AGND_SENSE` (401-410), `SCLK` (416-423), `MOSI` (425-431), `CS_MOD` (433-439), `DIG_GND` (441-453), `UMBILICAL_POS12` (455-471), `PWR_GND` (488-513). **That is all eight; there is nothing else.** Receivers named on the module side today: `module/breath-receive-stage` (breath pair), `module/digital-and-supervision` (SPI), `module/umbilical-load-switch` (driver of +12 V), `module/panel-led` (hangs on UMBILICAL_POS12), `module/power-entry` (origin of PWR_GND and DIG_GND). A redesign that renames/replaces those circuits must update `nets.yaml` drivers/receivers.

- **Presence detect: none.** Both schemes deleted; "+12 V on the umbilical is power and nothing else"; the module cannot tell whether an instrument is attached (every conductor is spoken for) (`0004` "There is no presence detect", `0004:100`, `power-entry-instrument.md:203-205`, `nets.yaml` retired `OE_MOD`).
- **Link supervision / watchdog: deleted and NOT restored** (owner 2026-09-30: "Assume the module will be operating with an umbilical attached to a controller") — `hardware/module/link-supervision/link-supervision.md` head; `0004` "A stuck CV is worse than a dead one". Consequence accepted: pull the umbilical (or hang the MCU above the loop) mid-note and the DAC holds its last values until the module toggle is cycled.
- **CLR on unplug: nothing happens.** CLR is tied inactive; only the DAC's own power-on reset (every rack power-up, which is also the instrument's power-up) or the hand link `LK-CLR` clears it (`dac8568.md:21`, `firmware/README.md:72-81`). Because nothing can be read back, firmware treats every DAC register as possibly reset at any time: the statelessness rule (`firmware/README.md:57-91`).
- **Boot/reset behaviour of the instrument as seen by the module:**
  - Instrument unpowered but plugged (module switch off, or before the ramp): ESP32 pads unpowered; CS line is 10 kΩ to a dead 3V3 rail; SCLK/MOSI are high-impedance with pad clamps to the dead rail. Do not source significant current into them.
  - Instrument powering: up 93-238 ms after 12 V is applied (section 2.4), then ESP32 boot. During reset/boot IO34/35/36 are high-impedance inputs; CS held at ~3.3 V by R-CS-PULL-INST (`spi-link.md:401`). First frames arrive only after firmware starts; firmware must then enable the DAC reference etc. (`0006:861`). At power-on the present DAC outputs sit at 0 V until then.
  - Firmware plans a Wi-Fi "configuration mode" boot in which the output loop does not run and "holds the DAC safe" (deferred; `firmware/README.md:356-376`). So the module can see long periods with a powered instrument and no SPI traffic [inferred].
- **Hot-plug of signals:** contact sequence is uncontrolled (RJ45); sims cover +12 V first and +12 V 1 ms late (`interfaces/system/sim/README.md:58`). Breath jack shows a ~76 mV transient; SCLK/MOSI 1.2-1.3 V spikes (`:169`).
- **ESD/handling:** instrument clamps on all eight conductors at J-UMB (D-TVS-PWR, U-TVS-SPI x3, D-TVS-BREATH x2; PWR_GND/DIG_GND are the plane).
- **Panel LED** on the module hangs on UMBILICAL_POS12 (lit while the switch delivers) — module-side convention (`umbilical-load-switch.md:25`).
- **MIDI out, service UART, USB**: do not cross the umbilical. MIDI is a TRS jack on the instrument (opto-isolated at the receiver, joins no ground) (`firmware/README.md:378-384`, `0027:221-225`).
- **Radio:** off whenever the output loop runs (`firmware/README.md:46-50`). (`latency-budget.md:18,258` still says "WiFi and BLE are never started" — older wording; ADR 0015 amendment 2026-10-04 allows Wi-Fi in configuration mode only.)
- **Bench milestones that gate this interface:** E6 (current, trip, replug), E9 (ADC ripple), E11 (SPI on the real cable; breath clean with LEDs/matrix exercised), E2 (breath working point).

---

## 7. Files: frozen controller end vs interface files with a module half

### 7.1 Controller end — FROZEN (describe boards about to be ordered)
Boards (`hardware/boards/`): `main-board/`, `key-board-lh/`, `key-board-rh/`, `matrix-carrier/`, `umb-adapter/` (the five controller boards; each has `fab/`).
Circuits placed on them:
- `hardware/carrier/carrier.md`, `carrier/netlist.yaml`, `carrier/bom.csv`, `carrier.kicad_sch` — J-MCU, SPI egress (R-SPI-SER, U-TVS-SPI, R-CS-PULL-INST, NT-DIG)
- `hardware/carrier/power-entry-instrument/**` — D-REVSHUNT, D-TVS-PWR, Q-INRUSH, buck, USB OR, grounds (§2)
- `hardware/carrier/breath-excitation-reference/**` — REF5050, U-BUF
- `hardware/carrier/breath-adc/**` — divider, MCP3202
- `hardware/carrier/led-strip-drive/**`, `midi-out/**`, `service-uart/**`
- `hardware/cluster/**`, `hardware/interfaces/key-chain-loom/**` (entirely instrument-internal)
- `config/body.yaml`, `config/key-layout.yaml` (mechanical/keys)
- Instrument-side ADRs: 0001, 0002, 0003 (sensor/instrument half), 0005 (instrument half), 0007-0010, 0014-0022, 0025, 0028-0031.
Note: their sims (`power-entry-instrument/sim`, `breath-adc/sim`) import module-side netlists/params (load switch, U-ISO, C-ISO-OUT) — the instrument hardware is frozen but those sim decks will need new module models (`power-entry-instrument/sim/README.md`, intro).

### 7.2 Interface files with a MODULE HALF that will need rewriting
- `hardware/interfaces/spi-link/spi-link.md` — instrument half frozen (the connector section, "From the instrument end"); module half to rewrite: Interfaces rows for `SCLK_DAC/DIN/SYNC`, `DAC AVDD`, `LOGIC_5V`, `OE_MOD`; "Simulated" (U-RX-MOD), "From the module end", "Pulls on both sides of the buffer", "`CS_MOD`'s two pulls" (R-CS-PULL-MOD half).
  - `spi-link/bom.csv`: module rows `R-SPI-PULL`, `R-CS-PULL-MOD`; controller rows stay.
  - `spi-link/spi-link.kicad_sch` + exported `netlist.yaml`: `J-UMB-MOD` stays as the contract (contact 9−N); its BOM row `J-UMBILICAL` is `module/power-entry`'s.
  - `spi-link/sim/**`: decks read `module/digital-and-supervision` parts by row; figures `cs-fall-reentry`, `spi-pair-crosstalk` are stated at U-RX-MOD's input.
- `hardware/interfaces/breath-sense-link/breath-sense-link.md` — instrument half frozen (Mounting, "From the instrument end", fallback's instrument part); module half to rewrite: Interfaces rows R2/R3/C_diff/C_cm/R4/R5, in-amp output, REF, AGND_MOD, ±12 V; "From the module end" (Component values, gain derivation); the fallback section's module steps (R-ZERO-TOP).
  - `breath-sense-link/bom.csv`: module row `R-SER-BREATH`.
  - `breath-sense-link/sim/**` and `fallback-mpxv7007/sim/**`: use the receive stage's deck and TI INA828 model.
  - Owns `inamp-full-scale` (a module-end figure derived from instrument parts).
- `hardware/interfaces/system/sim/**` — whole-system deck built from every circuit's netlist; owns `led-pwm-pitch`.
- `hardware/interfaces/README.md` — names the 74AHCT125 and in-amp; its last paragraph ("has not been run") is already stale against `breath-sense-link.md:721-728`.
- `hardware/nets.yaml` — the UMBILICAL block (393-513) keeps its nets; drivers/receivers/origins naming `module/*` circuits, and the whole MODULE blocks (515-703), change.
- `config/figures.yaml` — module-owned or module-derived figures that the instrument pages cite: `dig-gnd-topology`, `inamp-full-scale`, `breath-zero-ref`, `breath-link-cmrr`, `cs-fall-reentry`, `spi-pair-crosstalk`, `hotplug-iso-ocp`, `instrument-input-z-margin`, `loadswitch-*`, `led-pwm-*`, `dac-rail`, `mod-reference`, `breath-jack-noise`, `umbilical-current`'s rack_note. Instrument-owned and unaffected: `umbilical-pinmap`, `spi-series-r`, `sensor-full-scale`, `breath-sensor-slope`, `led-row-current`, `loop-budget`.
- Entirely module (replace): `hardware/module/**`, `hardware/boards/module-main|module-jack|module-iso/`, `config/module.yaml`, ADRs 0004 (module parts), 0006 (module parts), 0023, 0024, 0026, 0027.
- Instrument pages that CITE module parts by name (text will go stale, hardware will not): `power-entry-instrument.md` (LT1641-1, R-ILIM, U-ISO/RPA20, C-GATE-LOADSW, NT-UMB-MOD), `carrier.md:486-493` (R-ILIM), `spi-link/bom.csv` rows `J-UMB`/`R-CS-PULL-INST` (R-ILIM, R-CS-PULL-MOD, U-RX-MOD), `power-entry-instrument/bom.csv` row `D-REVSHUNT` (LT1641-1), `firmware/README.md` (DAC8568, U-RX-MOD timing, LK-CLR, TRIM-BREATH-ZERO), `docs/reference/latency-budget.md` (receive filter, DAC frame count).

---

## 8. Disagreements and open items found (both sides cited)

1. Cable shield: `0004:963` "Shielded preferred" vs `bom.csv:236` + `0027:177` "a shield buys nothing; G tabs on no net".
2. In-amp REF: `firmware/README.md:94` "grounded" vs `breath-receive-stage.md:309` / `figures.yaml:159-164` "trimmed, 0.573 V".
3. Clamp-legal worst umbilical current: `0005:192` 579 mA vs `0005:352` "~630 mA plus ramp current".
4. Hot-plug source peak: 0.49-0.54 A (`figures.yaml:736`) vs 0.33-0.34 A (`interfaces/system/sim/README.md:169,213`) — different decks.
5. J-MCU pin numbers for IO34/3V3 inside `spi-link.md`: line 377 (pin 7 / pin 15, current) vs lines 429-430 (pin 14 / pin 13, old order).
6. Arriving voltage: ADR 0005's table 11.4 V (`0005:101`) vs amended 11.8 V (`0005:106`); `umbilical-current`'s derivation still uses 11.4 V (conservative, `figures.yaml:784`).
7. Radio: `latency-budget.md:18,258` "never started" vs `firmware/README.md:46-50` "configuration mode only".
8. Q-INRUSH ramp: arithmetic 0.22 A/~30 ms (`power-entry-instrument.md:245`) vs sim ~50 ms (`:257`) vs BOM "~0.23 A for ~50 ms, 1.7 W" vs page "1.8 W" vs sim 1.75 W — same thing at different rounding.
9. `nets.yaml:356` says TP2 is not used since 2026-10-03; `power-entry-instrument.md:32` still says "onto the dev board's 5 V pad and TP2". Instrument-internal.
10. Open (not disagreements): cable gauge (E6); cable shell variant; `umbilical-current` and `led-row-current` blocked on E6; `breath-working-point` disputed until E2; DAC channel numbering base (A=1?) unstated; no DAC command words written anywhere; no explicit 12 V input range or ripple spec for the instrument; no stated receiver common-mode range.
