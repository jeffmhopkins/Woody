# B3 — Module power, grounding and supervision: digest of the old design

Scope: the Eurorack module's power entry, the instrument's isolated supply, the load switch, the panel LED, link supervision, rails, grounds, rack budget. Read 2026-12-22 from the live corpus only (no `docs/review/`, `docs/log/`, `docs/research/`). The controller end is frozen; everything on the module side except the front panel is open for redesign.

Conventions: file paths are relative to `/home/user/Woody/`. `[inferred]` marks my own inference or arithmetic; everything else is the corpus's statement, cited by file and section. "Figure" means an entry in `config/figures.yaml`.

Short names used below:
- **PE** = `hardware/module/power-entry/power-entry.md`
- **LS** = `hardware/module/umbilical-load-switch/umbilical-load-switch.md`
- **PEI** = `hardware/carrier/power-entry-instrument/power-entry-instrument.md`
- **ADR 0005 / 0023 / 0024 / 0027** = `docs/decisions/0005-power-architecture.md`, `0023-module-ethercon-and-two-boards.md`, `0024-module-panel-layout-and-stack.md`, `0027-isolated-instrument-supply.md`

---

## 0. One-page picture

```
J-PWR-EURO (2x8, +5V/CV/Gate pins unused)
 +12V ─ PTC-POS12 ─ D1 ─ FB1 ─ C1 100µF ─┬─ MODULE ANALOG +12V (14 op-amp channels, INA828)
 │                                       ├─ U-REG-DAC LT3042 → DAC_AVDD 5.23 V (DAC8568, 74AHCT125)
 │                                       └─ U-REG-LOGIC ADP7118-5.0 → LOGIC_5V (74AHCT14 receiver)
 ├─ PTC-ISO ─ D2 ─ FB2 ─ L-ISO-IN 22µH ─ L-CM-ISO(1 mH CM) ─┐ ISO_VIN_POS
 │                         C2 100µF/50V + C-ISO-IN 4.7µF across 24 V │
 │                                              U-ISO 24 V→12 V isolated, 20 W
 │                         C-ISO-Y 22 nF: ISO_VIN_POS → PWR_GND      │
 -12V ─ D4 ─ FB4 ─────────────────── L-CM-ISO ─────────────┘ ISO_VIN_NEG
 └─ PTC-NEG12 ─ D3 ─ FB3 ─ C3 47µF ─ MODULE ANALOG −12V
 GND = BUS_GND star ─ NT-AGND-MOD ─ AGND_MOD ;  ─ NT-DIG-MOD ─ DIG_GND

U-ISO +Vo = ISO_POS12 ─ C-ISO-OUT 100µF ─ R-ILIM 50 mΩ ─ Q-LOADSW ─ UMBILICAL +12V (conductor 3)
                         LT1641-1 (ON divider with SW-POWER in top leg)      └─ R-LED-PANEL 2k2 ─ LED-PANEL ─ AGND_MOD
U-ISO 0V = PWR_GND (conductor 6) ─ NT-UMB-MOD at the etherCON ─ DIG_GND (conductor 8)
```
Source: PE *The circuit*; LS *The `ON` pin*; `hardware/module/panel-led/panel-led.md`.

---

## 1. The load — what the instrument draws at 12 V

### 1.1 Current, by state (ADR 0005, *The load table, measured against nothing yet*)

| State | 5 V rail | 12 V direct | Umbilical | Body heat |
|---|---|---|---|---|
| Quiescent (booted, radio off, LEDs blanked) | 180 mA | 123 mA | **212 mA** | 2.4 W |
| Typical play | 226 mA | 248 mA | **359 mA** | 4.1 W |
| Typical + WiFi (config mode, does not play) | 336 mA | 248 mA | **414 mA** | 4.7 W |
| Clamp-legal worst (whole lighting budget on the 5 V matrix) | 928 mA | 119 mA | **579 mA** | 6.5 W |
| Lighting clamp fails, strips latched full white (strip-era, upper bound) | 1023 mA | 1023 mA | **~1522 mA** | ~17 W |

- **None of it is measured.** Figure `umbilical-current` = 359 mA, `status: blocked` on an E6 current-probe measurement; it is an **upper bound** (it still includes the deleted display board's share; ADR 0005 note under the table; figure's `blocked_on`). Derivation: `226 mA × 5 V / (0.9 × 11.4 V) + 248 mA = 358.1 mA`.
- The strip rows are sized for 60/m tape that no longer exists: the lights are thirteen WS2815B-V1 on the instrument's main board, on 12 V direct (ADR 0005, *Amendment 2026-09-30 … ADR 0028* and *Amendment 2026-10-03*). A latched-white row now draws a fraction of the 1.5 A row.
- **Breath-following swing.** The LEDs follow breath. Figure `led-row-current` = **170–195 mA** at full white (13 × 0.18 W / 12 V upper; tape measurements lower), blanked ~26 mA; `status: blocked` on E6. ADR 0027 *Context* uses two swings: **0.195 A** (the LEDs) and **0.367 A** (quiescent → clamp-legal worst, 579 − 212).
- **LED PWM**: each WS2815B-V1 pulses at ~2 kHz scan / ~4 kHz refresh, in the audio band (ADR 0027 residual table; PE *The LED row's PWM*).
- **Live disagreement inside ADR 0005**: the table gives clamp-legal worst **579 mA**; the text in *Set the limit at 1.0 A* says the limit is "set from below by the clamp-legal worst case of **~630 mA** plus ramp current". Both are live. PE uses 0.58 A / 6.95 W.
- Constant-power nature: the 5 V branch is a buck (RECOM R-78E5.0-1.0, ~90 % at 12 V in, **8 V minimum input**), so that part of the load is a negative resistance, about −103 to −110 Ω at typical play (PEI *Derivations*).

### 1.2 Capacitance and inrush (PEI §1 and §1a; LS *What the start actually takes*)

- Instrument input as netlisted: `C-STRIP-BULK` 2 × 220 µF polymer (ESR 28 mΩ max each) + `C-BUCK-IN` 100 µF electrolytic + 13 × 100 nF ≈ **541 µF**. (LS quotes 540 µF.) Behind `L-BUCK-IN` 22 µH for the buck's share.
- **2.2 mF** is the bound the load switch was sized against; it "is in no netlist" (LS; `umbilical-load-switch/sim/README.md`). 4.1× the real value.
- **`Q-INRUSH`** (AO3401A P-FET, instrument side, frozen): source at the connector, Miller-ramped. On plug-in nothing that stores charge is on the connector side. Delay ~0.15 s, then ramp ~400 V/s → ~0.22 A charging, ~30 ms by arithmetic, ~50 ms 10–90 % in the sim; instrument up in **94–183 ms** (PEI §1a). The system deck gives 0.125 s (`hardware/interfaces/system/sim/README.md`, *Results*).
- At the connector the instrument has `D-REVSHUNT` (SS34, cathode to +12 V) and `D-TVS-PWR` (SMAJ15A: 15 V standoff, 16.7 V min breakdown, 24.4 V clamp). A rollover patch lead (pins 3/6 swapped) makes `D-REVSHUNT` conduct hard: **the module's load switch is the fuse** and must latch (PEI §1; `D-REVSHUNT` BOM row).
- No fuse, no power switch on the instrument (ADR 0005, *There is no power switch on the instrument*).

### 1.3 Hot-plug and replug (figure `hotplug-iso-ocp`; PEI §1a; PE *Protection*)

- Ordinary hot-plug into a running module: `U-ISO` peaks at **0.49–0.54 A** at all 65 corners, 3.4× under its 1.84 A minimum OCP; the load switch does not enter its limit; `VCC` at the load switch does not move. The system deck reports 0.33 A peak for the same event (`interfaces/system/sim/README.md`, *Results*) — two live numbers from two decks.
- **Recorded hazard — replug inside `Q-INRUSH`'s window** (bulk still charged, `Q-INRUSH` still on): `replug-early` (30 ms after unplug) reaches the converter's OCP threshold; at 3 ms it touches the threshold for ~2 µs; `replug-late` (200 ms) does not. The converter then hiccups, holding ~1.2 A per rail for 0.1–0.45 ms `[calc: 1.84 A × 12 V / 0.85 / 22.2 V]`, under `PTC-ISO`'s 1.5 A trip, "probably benign"; the hiccup pulls `ON` under its turn-off, which un-latches the LT1641-1 for a fresh start. **E6 scopes it.** (ADR 0027 *Consequences*, A4-9 amendment; PE *Protection*.)
- Before `Q-INRUSH` existed every hot-plug held `U-ISO` at its threshold for 114–157 µs; nine module-side and line-side fixes were tried and rejected (PEI §1a table). Notable: **a bigger `C-GATE-LOADSW` makes it worse**; a 5.1 V zener from the gate cap node to the output was the best module-side fix and still reached the threshold. The conclusion recorded: "nothing the LT1641 does can be fast enough when its FET is already on, and the module cannot tell whether an instrument is attached".
- The plug's ring: with `Q-INRUSH` off, cable inductance into the TVS capacitance peaks at 14.2 V worst corner with `R-INRUSH-GD` 22 Ω (PEI §1a).

### 1.4 Voltage window the instrument accepts

| Limit | Value | Source |
|---|---|---|
| Absolute maximum on `INST_POS12` | **13.5 V** (WS2815B-V1 `VDD`), lowest rating on the rail | PEI *The 13.5 V rating on this rail* |
| Unclamped gap | 13.5 V to 16.7 V (TVS min breakdown): nothing clamps it. Owner accepted, 2026-10-01 | ADR 0027, third amendment of 2026-10-01 |
| Nominal | `U-ISO`'s 12 V ± ~3.1 % → 11.64–12.37 V at the module; ~11.8 V arrives typical | PE table row *Output*; ADR 0005 amended 12 V row |
| Minimum for the buck | **8 V** (R-78E5.0-1.0 is 8–28 V; the "7 V" on its front page is the 3.3 V part's) | `U-BUCK` BOM row; LS |
| Load switch `PWRGD` release / `ON` turn-off (module side) | 10.49 V / 9.62 V typ | LS |
| LED row lights "smoothly on above 9 V" (model) | 9 V | `interfaces/system/sim/README.md` |
| REF5050 (5.000 V reference off +12 V, needs headroom) and OPA2197 V+ are on the same node | — | PEI §1 drawing |

### 1.5 Cable drop, 2 m of Cat5 (conductor 3 out, conductor 6 back)

- ADR 0005 (*Why 12 V goes up the umbilical*): 24 AWG, **round trip ~0.34 Ω**; 122 mV at 359 mA; plus ~60 mV (sense resistor/FET allowance) → **~11.8 V arrives** `[calc: 12 − 0.122 − 0.06]` (amended 2026-10-01; the old 400 mV Schottky term no longer applies because the feed is `U-ISO`'s output).
- Sims: `r_cable` = **0.18 Ω per conductor** (2 m at Belden 1752A's 90 Ω/km max, 24 AWG); the cable's gauge is **open** — 26–28 AWG is 1.6–2.6× (`carrier/power-entry-instrument/sim/sims.yaml` line 36).
- Conductors 6 (`PWR_GND`) and 8 (`DIG_GND`) are tied together at both ends (`NT-DIG` at the instrument, `NT-UMB-MOD` at the module), so the return is shared about half each on two conductors (PE *Grounding*). So the loop is 0.18 Ω out + ~0.09 Ω back ≈ 0.27 Ω at 24 AWG, i.e. ~97 mV at 359 mA, ~156 mV at 579 mA; up to ~0.7 Ω / ~250 mV typical at 28 AWG `[inferred]`.
- Umbilical map (figure `umbilical-pinmap`): `1,2 BREATH/AGND | 3,6 +12V/PWR_GND | 4,5 SCLK/MOSI | 7,8 CS/DIG_GND`. Numbers are conductors; each etherCON carries conductor N on contact 9 − N (owner, 2026-11-22). etherCON contact rating 1.5 A (ADR 0005, *Set the limit at 1.0 A*).

---

## 2. Why the instrument supply is isolated (ADR 0027)

### 2.1 The mechanism

Before 2026-09-30 the load switch took bus +12 V and the instrument's current returned on `PWR_GND` → the module's star → the power ribbon's ground conductors → the bus board → the PSU. That current follows breath (the lights follow breath). Every CV output is a voltage above the module's star, but the receiving VCO reads it against its own bus tap. The IR drop between the two is in series with the pitch CV. 1 cent = 0.833 mV at 1 V/oct. Because it tracks breath it "will not sound like noise — it will sound like an intentional feature that has gone wrong" (PE *The ground path this section dismisses is the real one*).

### 2.2 Numbers (ADR 0027 *Context*; sim `gnd-before` in `hardware/module/power-entry/sim/`)

| Breath swing | Receiver in the next slot | Receiver at the PSU end of a 0.25 m bus |
|---|---|---|
| 0.195 A | 4.2 cents | 11.2 cents |
| 0.367 A | 7.9 cents | 21.1 cents |

Model copper (`power-entry/sim/sims.yaml` params): ribbon ground 17 mΩ (six 28 AWG conductors, 0.3 m, plus IDC contacts); ribbon rail 50 mΩ; bus trace 31 mΩ (1 oz, 4 mm, 0.25 m); PSU 50 mΩ (10–200 mΩ swept, an assumption). Against figure `pitch-cents-budget` = 0.76 cents worst-case sum (0.45 RSS), which excludes this term by name.

Earlier estimates (three reviews, table kept in PE): ribbon 7.4 cents (24 on a flying bus), bus board 8–18 cents, cable shield ~7 cents (never applied: the etherCON shells are plastic and the G tab is on no net).

### 2.3 Options (ADR 0027 *Options*)

| | (a) isolated supply, input across +12/−12 — **chosen** | (b) ground-sense conductor | (c) constant instrument current (dummy load) |
|---|---|---|---|
| Residual, 0.195 A swing | < 10⁻⁷ cents in the model; < 0.01 with what the model omits | 0.23 cents next slot, **7.3 cents** at PSU end | 0.04–0.11 cents at 1 % balance |
| Residual, 0.367 A swing | same | 0.44 / **13.7 cents** | 0.08–0.21 cents |
| Removes bus-board term | yes | **no** | yes |
| Cost | ~0.95 W converter loss in the module; −12 V now carries the instrument | none, but non-standard and position-dependent | 2.3–4.4 W burned all the time inside the sealed wooden body (already 4.1 W) |

(b) "cannot work alone"; (c) works but puts heat where it is least wanted and pins rack draw at worst case. A fourth idea — moving `C1`/`C3` grounds to `BUS_GND` for the common-mode problem — was not listed alone because it takes current off `AGND_MOD` but not off the star (ADR 0027, first 2026-10-01 amendment).

Also rejected much earlier: sending 5 V up the cable (862 mA, ~290 mV cable drop, arrives ~4.7 V; and the LEDs need 12 V) — ADR 0005 *Why 12 V goes up the umbilical*; a local boost in the module (reintroduces switching noise) — ADR 0005 *Physics settles the output range*.

### 2.4 Residuals after isolation (ADR 0027 *What is left, and the residual*)

| Residual | Size |
|---|---|
| Breath-correlated current in the rack ground (model `gnd-isolated`) | < 3 × 10⁻⁸ cents; < 0.3 nA in the tie |
| The module's own CV output current (breath jack 0–10 V into 100 kΩ = 0.1 mA through 48 mΩ) | 4.8 µV → 0.006 cents |
| ±12 V rails at the header move 9.7 mV for a 0.195 A swing as the converter's input follows breath | OPA2197 at 3 µV/V worst → 29 nV → 0.00003 cents; LT3042 passes 1.0 µV to `DAC_AVDD` |
| Converter switching, 550 kHz | out of band behind the input filter; common-mode part: under 10 % crosses the star (§3) |
| LED PWM 2–4 kHz reflected onto the case's ±12 V | figure `led-pwm-rail-ripple`: **5.6 mV p-p worst at the header, 2.3 mV nominal**; pitch 0.00088 cents against the module's own ground. Against a receiver at the PSU end: figure `led-pwm-pitch` **0.0034 cents nominal, 0.011 worst** — over the section's own 0.01-cent line at the worst corner, still 50× under budget |
| Static: module's own ~50 mA analog current through ribbon ground, ~1 mV | constant; tuned out |

Headline claim: **residual breath-correlated pitch error under 0.01 cents**. All of it is simulation and arithmetic; **nothing is measured** — E6/E11 measure the pitch jack against a second module's ground with the lights sweeping.

Other consequences: the instrument must have no other path to rack ground (USB to a computer while the umbilical is in rejoins the loop — bench only; since issue #37 there is no external USB, and the MIDI out is opto-isolated at the receiver).

### 2.5 What the isolated converter must do — requirements for a replacement

Electrical context it sits in (PE *The instrument's supply*, table):

| Requirement | Value | Why |
|---|---|---|
| Input | Across rack +12 V and −12 V: 24.0 V nominal; **~23.4 V typical, ≥ 22.2 V** at its pins (both rails −5 %, less PTC, two Schottkys, bead, inductor). Bus maximum 12.6 V per rail → ~25.2 V `[inferred]` | Any 18–36 V or 9–36 V "24 V nominal" input range covers it. RPA20 had 13 V margin at the bottom |
| Output | 12 V regulated, floating; the old part gave ± 2.0 % accuracy, ± 0.2 % line, ± 0.1 % load, 0.02 %/K → ~± 3.1 % over 40 K | Must stay **below 13.5 V** (LED abs max) and comfortably above the load switch `ON` turn-on worst case 10.70 V and `PWRGD` release worst 10.93 V. OVP on the RPA20 started at 13.8 V — already above the LEDs' rating |
| Output power | Typical 4.3 W (0.36 A); clamp-legal worst ~6.95 W (0.58 A); overload held under the load switch's minimum trip 9.4 W (0.78 A); load-switch worst-case limit 13.2 W (1.10 A) for tens of ms | 20 W (1.67 A) was chosen so the converter's OCP sits **above** the load switch's 1.10 A worst trip. A 15 W part (1.25 A) would only clear 1.10 A if its OCP minimum is ≥ ~100 % `[inferred]` |
| OCP relative to the load switch | Converter OCP minimum must exceed the LT1641's **1.10 A** worst-case trip (R-ILIM 50 mΩ × 55 mV). RPA20: 110–160 % of 1.67 A → **1.84 A minimum**, hiccup | So the latching LT1641 "decides every start and every fault"; a converter hiccup alone would be auto-retry, the behaviour ADR 0005 rejected. A **published OCP minimum** was an explicit selection criterion: the RP20 successor publishes only "150 % typical", flagged as a delta to re-check |
| Capacitive load | Must start into `C-ISO-OUT` 100 µF (the instrument's ~541 µF is behind the load switch and `Q-INRUSH`). RPA20 max 1000 µF | PE BOM row `C-ISO-OUT` |
| Isolation capacitance | RPA20 **1100 pF typ**; RP20 1500 pF max. Lower is better: it is the source impedance of the 550 kHz common-mode current that `L-CM-ISO`/`C-ISO-Y` were sized against | ADR 0027 point 4 and amendments |
| Isolation voltage | 1.6 kVDC on the old part; **no safety isolation is claimed or needed** — `PWR_GND` is tied to module ground. The board gap is 2.0 mm "functional, not a safety rating" | `C-ISO-Y` BOM row; `hardware/boards/module-iso/README.md` |
| Switching frequency | RPA20 **550 kHz** fixed. The whole filter and the common-mode sim (`cm-loop` at 550 kHz, 1.65 MHz, 5.5 MHz) are tied to it; a different frequency re-opens both sims | PE *The input filter*, *The common mode* |
| Negative input resistance | −V²/P = 23.4² / 5.26 = **−104 Ω** at typical play; input filter must stay well inside it | PE *The input filter* |
| Efficiency at light load | ~81–82 % at 21 % load (24 V in); 88 % typ at full load. Loss ~0.95 W typical, ~1.25 W clamp-legal, ~1.5 W overload, ~1.85 W at 1.10 A | PE table |
| Quiescent input (toggle off — the converter is always on, the load switch is downstream) | 20 / 55 mA typ/max | PE table row *Toggle off* |
| Enable pin | None used: the plain part has **no CTRL pin, always on**. The toggle acts on the LT1641 only | PE; `U-ISO` BOM row |
| UVLO | on at 8/8.5/9 V, off at 7/7.5/8 V | `U-ISO` BOM row |
| Protections relied on | short-circuit continuous, self-recovering; OCP hiccup; OTP 110 °C; OVP from 13.8 V | PE *Protection*; ADR 0027 third amendment |
| Thermal | 12.5 K/W on a PCB in still air → ~+12 °C on its case at typical play | PE table |
| Input fuse | RECOM: "3 A slow blow" where input over-current protection is required → `PTC-ISO` | PE table |
| Transient response | 250 µs to recover from a 25 % load step (used in the LED PWM model) | `power-entry/sim/README.md` |
| Not published by RECOM (so estimated/open) | reflected input ripple current; common-mode current; input capacitance (4.7 µF assumed in sim) | PE; ADR 0027 |

**Every RPA20-2412SAW parameter the design leaned on** (datasheet `datasheets/discrete-and-power/RECOM-RPA20-AW.pdf`, pages as cited in the corpus): 9–36 V in, 24 V nominal, 50 V surge 100 ms (PD-1/2); 12 V at 1670 mA, 20 W (PD-1); UVLO thresholds (PD-2); quiescent 20/55 mA (PD-2); switching 550 kHz (PD-2); ripple 50 mV p-p (PD-2); efficiency 88 % typ full load and the 24 V-in efficiency and dissipation curves (PD-3); max capacitive load 1000 µF (PD-1); accuracy ± 2.0 %, line ± 0.2 %, load ± 0.1 %, tempco 0.02 %/K (PD-5); OCP 110–160 %, hiccup (PD-5); SCP continuous; OVP from 13.8 V (PD-5); OTP 110 °C (PD-5); isolation 1.6 kVDC and **1100 pF typ** (PD-5); recommended fuse 3 A slow blow (PD-5 Note 5); 12.5 K/W (PD-6); reference EN55032 Class A filter = fuse + 1 µH + 47 µF/50 V, no CM choke, no Y capacitor (PD-7); Trim pin left open for 12 V (PD-1 Note 2); no CTRL pin on the plain part.

**Mechanical**: 25.4 × 25.4 × **10.2 mm** body on **5.6 mm** pins, pin Ø 1.0 mm, DIP-style THT, five pins fitted (1, 2 input; 4, 5, 6 output row; columns 20.32 mm apart) — `config/module.yaml` `iso.body`, `iso.pin_l`, `iso.pins`; footprint `woody:Converter_DCDC_RECOM_RPA20-RP20-xxxxSAW_THT`. Mass ~20 g (`config/module.yaml` `iso_board.standoff_at` comment).

**Supply status** (ADR 0027 first amendment; `U-ISO` BOM row; all `[web]` dated 2026-09-30):
- RPA20-2412SAW: "NOT RECOMMENDED FOR NEW DESIGNS — LAST TIME BUY: 6TH JULY 2026" on every datasheet page; DigiKey Obsolete, 20 in stock then, $53.19. That last-time-buy date is now past.
- RP20-2412SAW (named successor, `datasheets/discrete-and-power/RECOM-RP20-AW.pdf` is banked): Active, 0 in stock then, 8 expected 16-Dec-2026, 11 weeks, $91.76. Same holes, pads 4 and 6 swap function (−Vout is pin 6, +Vout pin 4), no Trim pin, 9.9 mm tall, OLP 150 % typ **no minimum**, isolation capacitance 1500 pF max.
- MORNSUN URB2412YMD-15WR3 (the first choice, 15 W, same land pattern): DigiKey "not for new designs", one in stock; the part under that MPN at LCSC was another brand.

---

## 3. Input filter and common-mode choke

### 3.1 Parts and jobs (PE *The instrument's supply*; BOM fragment `hardware/module/power-entry/bom.csv`)

| Ref | Value / part | Job |
|---|---|---|
| `PTC-ISO` | Bourns MF-MSMF075/33X-2, 0.75 A hold / 1.5 A trip, 33 V, 0.11–0.40 Ω | Protects the rack from a fault in the converter or its input network (the load switch is on the output and cannot see it). One leg is enough: the branch is a series loop |
| `D2`, `D4` | 1N5817 (D4 cathode to the bus) | Reverse-ribbon blocking on both legs; keep the instrument's current off the analog rails' diodes |
| `FB2`, `FB4` | Laird MI1206K601R-10, 600 Ω nominal at 100 MHz, 1.5 A, DCR 0.080 Ω | HF. Under bias only ~440–480 Ω at 0.22 A and ~310 Ω at 0.37 A (figure `ferrite-bias-impedance`) |
| `L-ISO-IN` | 22 µH shielded, Sunlord SWPA6028S220MT, 6 × 6 × 2.8 mm, +12 V leg only | Differential L of the input filter |
| `L-CM-ISO` | Bourns PM3700-40-RC: 1.0 mH min, 4 A, 0.020 Ω/winding, leakage 3.9 µH typ, 20 dB 500 kHz–40 MHz, 500 Vrms between windings | Common-mode impedance between filter and converter pins; its leakage adds to `L-ISO-IN` |
| `C2` (`C-ISO-BULK`) | 100 µF 50 V electrolytic, Nichicon UCM1H101MCL1GS, 0.34 Ω at 100 kHz | Filter C **and the damping**: "must stay an electrolytic, never a ceramic" |
| `C-ISO-IN` | 4.7 µF 50 V X7R 1206 at the converter's input pins | Keeps the switching current in a short loop |
| `C-ISO-Y` | 22 nF 50 V C0G 0805, `ISO_VIN_POS` → `PWR_GND`, on the +12 V side so `PTC-ISO` covers a short | Returns the common-mode current beside the converter. "Never fit it larger without `L-CM-ISO`" |
| `C-ISO-OUT` | 100 µF 25 V electrolytic, Nichicon UCM1E101MCL1GS | Converter output capacitor and the reservoir for the first moments of a hot-plug |

50 V parts on the input because they sit across both rails (24 V).

### 3.2 Differential filter (PE *The input filter*; sim `iso-input-z`)

- Total L 25.9 µH (22 + 3.9), C 104.7 µF: `f₀` = 3.1 kHz, `Z₀` = 0.50 Ω; converter's −104 Ω is 200× `Z₀`.
- At 550 kHz: ~90 Ω of inductance against < 0.17 Ω of capacitor → **< 0.25 %** of reflected ripple reaches the rack by arithmetic; sim says **0.06 %** on the +12 V conductor (README: "under 1 %").
- Sim, as netlisted with diodes, beads, PTC, ribbon, PSU: impedance seen by the converter never exceeds **1.8 Ω** from 1 Hz to 2 MHz, largest at DC, no resonant peak — **58× or more** inside −104 Ω at every corner (README bar: "over 20×").
- **No gain in the audio band**: the loop is overdamped by `D2`, `D4`, `PTC-ISO` and the beads; from 1–10 kHz at most 75–76 % of the converter's input current reaches the rack. The 3.1 kHz corner sits right on the LED PWM band, which is why this was checked.

### 3.3 LED PWM through the filter (PE *The LED row's PWM*; sims `led-pwm*`)

- The instrument's bulk keeps half or more of the row's current (77 mA p-p of 169 reaches the converter at 2 kHz).
- Worst case (all thirteen in phase, half duty, 2 kHz, `C2` at highest ESR 1.33 Ω, 200 mΩ PSU): case rails **5.6 mV p-p at the header** (2.3 nominal), 4.5 mV at a neighbour's bus tap; module analog rails 1.7 mV (+12) and 2.7 mV (−12); `DAC_AVDD` 0.2 µV (80 dB assumed for the LT3042); pitch 0.00088 cents; mod 0.47 µV; breath 0.26 mV in PE's text — but `power-entry/sim/README.md` gives **0.087 mV p-p** after the #32 RC filter on the breath stage's −12 V leg (unfiltered 1.14 mV, over the bar). Report both; the README is the later one.
- What-if with no instrument bulk (`led-pwm-at-iso`): header reaches 14–18 mV with a 200 mΩ supply.
- System deck (`interfaces/system/sim`): header ±12 V 1.0 mV p-p nominal, 3.4 worst at 2 kHz; **15 mV p-p nominal, 32 worst for a 200 Hz light pattern**; pitch 0.033 cents p-p (0.067 worst) at 200 Hz; the instrument's ground moves 3.7 mV (13 worst) against the module's at PWM rate, up to 40 mV with a 200 Hz pattern.

### 3.4 Common mode (ADR 0027 amendments of 2026-10-01; PE *The common mode*; sims `cm-loop`, `cm-loop-y-1n`)

- Source: switching edges through the 1100 pF barrier capacitance.
- Without a choke the current had a low-impedance loop that bypasses `C-ISO-Y`: `PWR_GND` → `NT-UMB-MOD` → `DIG_GND` → `NT-DIG-MOD` → `BUS_GND` → `NT-AGND-MOD` → `AGND_MOD` → `C3` → `FB3` → `D3` → `PTC-NEG12` → `D4` → `FB4` → `ISO_VIN_NEG`, and in parallel out through the ribbon. As first netlisted with `C-ISO-Y` = 1 nF: 88–98 % crossed the star at 550 kHz, 12–43 % of it through `AGND_MOD`.
- Making `C-ISO-Y` bigger alone was worse: 10–47 nF put a series resonance on the fundamental or third harmonic (at 47 nF the star carried 3× the drive current).
- With `L-CM-ISO` and 22 nF: share crossing the star **0.6–5.4 % at 550 kHz, < 1.7 % at 1.65 MHz, < 0.2 % at 5.5 MHz, peak 5.9 % anywhere 500 kHz–30 MHz**, at every corner of core loss (500 Ω–3.6 kΩ per winding, an assumption — the datasheet gives only the 20 dB band), inductance ± 30 %, ribbon inductance 0.1–1 µH and `C-ISO-Y`. With 1 nF and the choke: 15–78 %. 10 nF left ~11 %.
- **Target: under 10 % of the converter's common-mode current across the star** — the corpus calls it "the owner's 10 %".
- Every copper parasitic is an estimate and the absolute current is unknown (RECOM does not publish it). E6 probes the star at 550 kHz.

### 3.5 Noise targets, collected

| Target | Value | Where |
|---|---|---|
| Breath-correlated pitch error | < 0.01 cents | ADR 0027 *What is left* |
| Common-mode share across the star | < 10 % from 500 kHz to 30 MHz | ADR 0027, second amendment of 2026-10-01 |
| Filter impedance against the converter's −V²/P | ≥ 20× inside | `power-entry/sim/README.md`, `iso-input-z` |
| 550 kHz input current reaching the rack | < 1 % | same |
| Case rails from LED PWM | under the review's 13 mV bound; recorded as `led-pwm-rail-ripple` | PE; sim `led-pwm` |
| Pitch from LED PWM | < 0.01 cents (2 kHz); < a tenth of `pitch-cents-budget` (200 Hz pattern, bursts) | sims |
| Breath jack from LED PWM | < 1 mV p-p (0.01 % of span); mod < 1 LSB | `power-entry/sim/README.md` |
| Pitch jack at power-on, power-off, with a tripped PTC | within 100 mV of 0 V | sims `as-netlisted`, `poweroff`, `ptc-tripped` |
| "No noise injected back into the rack" (E6 acceptance) | the ±12 V at 2–4 kHz with the LED row at mid brightness (predicted `led-pwm-rail-ripple`); the 550 kHz common mode on `AGND_MOD` against `BUS_GND`; a current probe on the star tie, under 10 % | `ROADMAP.md` E6 row (line 46) |

---

## 4. The load switch (LT1641-1) and the panel LED

### 4.1 What it must do (ADR 0005 *The module's toggle drives a current-limited load switch*; LS)

1. Sit on `ISO_POS12` (converter output), return on `PWR_GND`; feed `UMBILICAL +12V` (conductor 3).
2. **Ramp** a cold start so the toggle never takes inrush and the output rises under control.
3. **Limit current** so a crushed cable, a half-inserted connector, a rollover patch lead (via `D-REVSHUNT`) or a latched-white LED row cannot pull on the rack or exceed the etherCON's 1.5 A contact rating.
4. **Latch off** on a persistent fault; restored only by cycling the panel toggle (pulsing `ON` low) or interrupting power.
5. Be switched by `SW-POWER`, which carries signal current only (0.15 mA; gold contacts). It is the only power switch in the system; `SW-PWR-INST` was deleted because the instrument's buck has no enable and the LEDs are upstream of it.
6. Replace the instrument-end polyfuse, which was deleted (hold derates below typical play, sits downstream of the limiter, creeps into limiting).

### 4.2 Thresholds and values (LS; figures `loadswitch-timer`, `loadswitch-gate-cap`, `loadswitch-fb-divider`)

| Item | Value |
|---|---|
| `R-ILIM` | 50 mΩ 1 % 1 W (RALEC LR1206-21R050F4), fixed, not bench-selected |
| Current limit | sense 39 / 47 / 55 mV → **0.78 / 0.94 / 1.10 A** |
| Foldback floor at `V_FB` = 0 | 8 / 12 / 17 mV → 160 / 240 / 340 mA; linear to full limit at `V_FB` = 0.5 V |
| `FB` divider `R-FB-HI` / `R-FB-LO` | 35.7 kΩ / 5.11 kΩ. Full limit available from `V_OUT` = 3.99 V; `PWRGD` releases at 10.49 V (10.05–10.93), re-asserts at 9.85 V. The two points are locked at ratio 0.381 by the part. **`FB` must never be left open** (permanent 240 mA limit, latches on every start — the original bug) |
| `PWRGD` (pin 3) | **Unconnected** — a net with one endpoint in `umbilical-load-switch/netlist.yaml`. Open collector, low while `FB` is below threshold |
| `C-GATE-LOADSW` | 82 nF C0G (with `R-GATE-COMP` 1 kΩ in series to ground, `R-GATE-SER` 10 Ω to the gate). `I_GATE` 5/10/20 µA → ramp to 12 V in **197 / 98 / 49 ms**. The envelope is the specification (owner widened it 2026-09-30) |
| `C-TIMER-LOADSW` | 10 µF low-leakage (sheet MPN GRM32DR71E106KA12L, 1210 X7R 25 V). Pull-up 24/80/132 µA less 3 µA → fault time **587 / 160 / 95.6 ms** to 1.233 V. Datasheet minimum 1.5 nF |
| Sizing case | Hot-plug into 2.2 mF with `Q-INRUSH` absent/shorted: 47.5 ms all in current limit vs 95.6 ms worst timer = 2.01×; at the low corner of everything 64.4 ms vs 95.6 ms. On the real topology the `TIMER` stays at 0 V on cold start, hot-plug and late replug, 4.1 mV on a 30 ms replug |
| `ON` divider | `ISO_POS12` — `R-ON-HI` 68 kΩ — `SW-POWER` — `ON` — `R-ON-LO` 10 kΩ ∥ `C-ON-LOADSW` 100 nF — `PWR_GND`. Turns on at **10.24 V** (9.79–10.70), off at **9.62 V** (9.33–9.90). Toggle open = `ON` at 0 V = off. A lug shorted to the panel also reads off. 0.87 ms time constant debounces |
| `VCC` UVLO (part's own) | 7.5 / 8.3 / 8.8 V |
| `D-GATE-CLAMP` | 15 V zener MMSZ5245B gate-to-source; required by the datasheet for a logic-level FET (GATE rises to 18 V above `VCC`, FET `V_GS` ± 20 V) |
| `C-DECOUPLE` | 100 nF at `VCC` |
| Layout rules | Kelvin `SENSE` and `VCC` to `R-ILIM`'s pads; FET tab (drain) is `SENSE_NODE`, short to `R-ILIM` |
| Cold start | in current limit ~1.3 ms typical (10.1 ms at the fast-gate corner, 130 mV of timer); cold start alone takes 42 ms or more (PE *Start-up*) |

Every constant is LT1641-specific; ADR 0005 warns that LM5069 and LTC4210 are **not** interchangeable ("swapping the part discards all five values and silently re-opens the ramp arithmetic"). Modern one-chip 12 V eFuses (TPS2592Ax VSON-10, TPS27S100 HTSSOP+pad, STEF01 HTSSOP-14+pad) were rejected on a **package policy** that predates machine assembly (ADR 0005, *The part is not a TPS2553*) — note the design has since used an MSOP-10-EP (LT3042) machine-placed, so that policy is no longer applied consistently `[inferred]`. TPS2553 was rejected because it is a 2.5–6.5 V part.

The LT1641 model is behavioural (no SPICE model could be banked); the current-limit amplifier's dynamics are assumed. E6 decides (`umbilical-load-switch/sim/README.md`).

### 4.3 Why latch-off, not retry — and who decided

- Reason (ADR 0005; LS *`-1`, not `-2`*): auto-retry into a persistent fault is "the oscillating-protection behaviour this design exists to avoid", the same shape as the polyfuse thermal runaway of ADR 0014. The `-2` retries at 3.75 % duty into a short (`U-LOADSW` BOM row).
- **Provenance: this is a design/ADR conclusion, not a quoted owner decision.** The only owner statements touching it are "Buy 2–3 now" (2026-10-03, ADR 0005 — which keeps "the latching `-1`") and "Good to widen the spec" (2026-09-30, the ramp). I found no owner quote choosing latch over retry.
- Cost: a fault leaves the instrument dark until the toggle is cycled — which is the panel LED's reason to exist.

### 4.4 `Q-LOADSW`

Nexperia PSMN2R0-30YLE, LFPAK56, 30 V, chosen on **linear-mode SOA at `V_DS` = 12 V**, not `R_DS(on)` (3.5 mΩ max at 4.5 V gate). Worst cases: shorted output 12 V × 340 mA for up to 587 ms (4.1 W); hot-plug end of foldback 8 V × 1.10 A for ~42 ms (8.8 W). SOA at 12 V: ~26 A/10 ms, 12 A/100 ms, 5.5 A DC → 16× and 20× margin, ~10× derated to an 85 °C base. `C_rss` 474 pF moves the ramp 0.6 %. (LS *What sizes the FET*.)

### 4.5 Panel LED (`hardware/module/panel-led/panel-led.md`; ADR 0024 point 16)

- **"Lit means the load switch is delivering."** `R-LED-PANEL` 2.2 kΩ + `LED-PANEL` from `UMBILICAL +12V` to `AGND_MOD`. Dark = toggle off **or** the `-1` has latched. Lights as the output passes 2–3 V, so it also shows a slow start. 4.1–4.5 mA (3.8–4.8 over tolerances).
- It does **not** say the instrument is plugged in.
- Why the output and not `TIMER`/`GATE`/`PWRGD`: after a latch `GATE` is at ground and `TIMER` discharges to 0 V (no "latched" level); `PWRGD` would be lit for the fault and dark in normal running.
- Why not the analog +12 V (where it was until 2026-09-30): that rail is live whenever the rack is, so it could not show a latch (`panel-led/notes.md`).
- Its return goes to `AGND_MOD`, not `PWR_GND` — so ~4.2 mA of constant current crosses from the isolated domain through `NT-DIG-MOD` (PE *Grounding*). It follows breath by under 10 µA p-p (`panel-led/sim/README.md`).
- Part: Dialight 605-2211-110F panel-mount indicator (D5.2 hole, M5 nut), on a lead `CBL-LED-PANEL` (JST XHP-2) to `J-LED-PANEL` (JST B2B-XH-A) on the main board front face; pin 1 anode. Two banked catalogues disagree on the LED inside (2 V/15 mA/70 mcd vs 3 V/20 mA/900–1400 mcd). **This is a front-panel part and stays.**
- **Two later panel additions touch this subsystem** (ADR 0004, *Amendment, 2026-10-04 — breath's band-limit is a panel toggle (#32)*; owner, 2026-10-04): `SW-BREATH-BW`, a second NKK toggle of the same series and hole as `SW-POWER` (3-way, "500 Hz / 1.5 kHz / wide"), setting two DC control lines to an analog switch `U-BW-SW` (TMUX6112, on ±12 V per the `C-DECOUPLE` row); and `LED-BREATH`, a second panel LED on the other side of the power toggle whose brightness follows the breath CV, driven from the spare op-amp half. Their panel positions were left to "the module re-layout". Neither is in `module-own-draw`'s derivation as far as I can see — `LED-BREATH`'s current would be a breath-following load on the module's own analog rail and ground, which the figure and the ground-residual table do not account for `[inferred; check the panel and breath digests]`.

### 4.6 Link supervision — not fitted, by decision (`hardware/module/link-supervision/link-supervision.md`)

- No frame watchdog (74HC123) and no presence comparator (LM311); neither ever had a BOM row. `CLR` is tied inactive (`R-CLR-PU`, `LK-CLR` solder link for a hand assert); `OE_MOD` tied enabled.
- Owner, 2026-09-30: *"Assume the module will be operating with an umbilical attached to a controller."* — supervision is not restored.
- Accepted cost: **pull the umbilical (or latch the load switch, or lose instrument power) mid-note and the DAC holds the note until the module's toggle is flipped.** E10 still pulls it to record what the jacks do.
- Idle link state without an instrument is defined by pulls (`CS_MOD` pull-up, three DAC-side pulls), not by supervision.
- Why the watchdog went: it counted `CS` edges, so a firmware hang above the output loop never tripped it; four further problems (retrigger regime, undefined power-up state, software-defeasible clear, 99 ms timeout fighting calibration).
- Why presence detect went: the first version watched "+12 V on the umbilical", which is downstream of the module's own switch (reads present with nothing attached); the LM311 version had its threshold inside the breath signal's range, locked out standalone module bring-up, and failed toward "present".
- A costed route back exists on the page (restored comparator + 74AHCT14 inversion → `CLR`); reopening is an owner decision.
- With the instrument absent the breath jack does not sit at 0 V: system deck gives −1.32 V absent, −0.10 V at rest (`interfaces/system/sim/README.md`, *Results*); ADR 0005 says it follows the OFFSET knob within ± 5 V.

---

## 5. Rails inside the module

### 5.1 ±12 V entry (PE *The circuit*, *Three diodes*, *Fuses on the rails*)

- `J-PWR-EURO`: 2 × 8 shrouded keyed box header, XFCN BH254V-16P; −12 V is pin 1 / red stripe; six ground pins (3–8) all wired; pins 11–12 (+5 V) and 13–16 (CV, Gate) are pads on no net.
- Order on each analog rail: header → PTC → Schottky → bead → bulk. `PTC-POS12`/`PTC-NEG12`: Bourns MF-MSMF020/60-2, 0.20 A hold / 0.40 A trip at 23 °C (0.15 / 0.13 A hold at 50 / 60 °C), 0.40 Ω min → 13 mV at own draw; 6.0 Ω an hour after a trip → ≤ 0.19 V. 60 V rating because a rail-to-rail short puts 24 V across the pair.
- `D1` (+12) and `D3` (−12, **cathode to the bus**) 1N5817 DO-41 THT. `D3` was drawn reversed until 2026-09-30 (found by sim; the deck hard-codes its orientation).
- `FB1`, `FB3`: Laird MI1206K601R-10, ~580–614 Ω at tens of mA.
- Bulk: `C1` 100 µF on +12 V, `C3` 47 µF on −12 V, 25 V radial THT (sheet MPNs NXA25V100M6.3*11 and NXB25V47M5*11 — 6.3 × 11 and 5 × 11 mm `[inferred from the MPN]`). Deliberately unequal so both rails collapse at a similar rate at power-off (0.37 and 0.43 V/ms); sim `poweroff` holds the pitch jack within 77 mV of 0 V. 2–5× the surveyed Eurorack norm of 10–22 µF, kept on purpose.
- Why separate diodes per branch (figure `diode-split-rationale`): fault isolation and HF isolation only. The old "20 cents of pitch bend from shared-diode `V_f` modulation" claim is refuted: 120 mV of modulation reaches pitch as ≤ 0.00044 cents.
- Worst-case analog +12 V with a tripped-and-recovered PTC: ≈ 10.9 V (10.5 V with all six jacks shorted) — still above the breath output's 10 V swing and both LDOs' dropout.
- Reverse protection scope: a ±12 V swap (10-pin cable, one row off) is blocked by `D1`–`D4`. **A 16-pin cable reversed at an unkeyed bus header is not protected by anything** — the module's ground pins short the rack's +12 V to its +5 V and CV upstream of every fuse. Owner accepted 2026-10-01 (all six ground pins stay wired; mark the red stripe at both cable ends).

### 5.2 DAC rail — `U-REG-DAC` (figure `dac-rail`; PE *The DAC rail*)

- **LT3042EMSE#TRPBF**, MSOP-10 exposed pad. `DAC_AVDD = I_SET (100 µA) × R-SET-DAC (52.3 kΩ 0.1 % 25 ppm, Viking ARG05BTC5232, 0805)` = **5.23 V nominal, 5.11–5.35 V at every corner**, no trim. `C-SET-DAC` 100 nF **NP0** 1206 across it. `C-REG-IN`/`C-REG-OUT` 10 µF 50 V X7R 1206 (TDK CGA5L1X7R1H106K) plus 100 nF at `IN`. `EN/UV` and `PGFB` tied to `IN` (fast start-up off, deliberately), `PG` open, `ILIM` to ground.
- Window: **5.00 V hard floor** (DAC8568 C grade, internal 2.5 V reference × 2 needs AVDD ≥ 5 V to reach full scale), 5.50 V operating max, 6.0 V absolute max. The reason for a local rail is **headroom, not accuracy** — full scale is set by the DAC's internal reference; a bus +5 V at −5 % (4.75 V) could not reach it (ADR 0005 *The module's 5 V splits*).
- Loads: DAC8568 2.0 mA max, `POT-OFFSET` and `TRIM-BREATH-ZERO` dividers (ratiometric to this rail — breath CV, not pitch), `R-PULL-SYNC`, and **`U-LVL-MOD` (74AHCT125)** on its own branch from `C-REG-OUT`. ≈ 4.5 mA (9.0 mA ceiling); ≈ 8.2 mA from +12 V including the LT3042's ground current. 77 mW.
- `DAC_AVDD` also crosses to the jack board on `J-B2B-MOD` pin 12.
- Why the level shifter is on this rail (owner, 2026-10-01; ADR 0004 line ~255): `LOGIC_5V` comes up first and goes down last, so with the shifter on it the DAC's `SYNC` sat above `AVDD + 0.3 V` abs max for milliseconds at every power-up and -down.
- Start-up: `R-SET × C-SET` 5.2 ms; above 5.00 V in 14–21 ms; no overshoot.
- **Accepted failure**: an open `R-SET-DAC` drives the rail to 10.5–12.3 V, above the DAC's 6 V and the 74AHCT125's 7 V abs max. No clamp (a zener cannot be guaranteed between 5.35 V and 6.0 V at the LT3042's 220 mA limit). Mitigations are rules: place `R-SET-DAC` away from standoffs, connectors and edges, long axis along the board's long edge, inside a `SET` guard ring at `OUT` potential on both sides; and on the first build measure `DAC_AVDD` before `U-DAC` and `U-LVL-MOD` are fitted (ROADMAP E7).
- History: LM317LZ with a selected divider → a 50 Ω trimmer → LT3042, all by 2026-10-01. A Vishay anti-sulfur `R-SET-DAC` was fitted for hours and reverted by the owner.
- Open: `C-REG-DAC`'s capacitance at 12 V bias is from memory, no bias curve banked.

### 5.3 Logic 5 V — `U-REG-LOGIC` (PE *The logic 5 V*)

- **ADP7118AUJZ-5.0** (TSOT-5), from the protected analog +12 V, `EN` to `VIN`, `SENSE` to `VOUT`, ground on **`DIG_GND`**, `C-LOGIC-REG` 4.7 µF 50 V X7R 1206 in and out.
- Loads: `U-RX-MOD` (74AHCT14 SPI receiver) and `CS_MOD`'s pull-up `R-PULL-CS` only. ≈ 5.1 mA, 38 mW. Not the level shifter.
- The bus +5 V is **unused by owner decision** (2026-09-30). Consequence the corpus notes: with +5 V pins unconnected, a ±12 V-swapped ribbon has no unprotected rail to land on.
- Note: its supply current leaves the analog +12 V and returns via `DIG_GND` → `NT-DIG-MOD` → star: a few constant mA across the tie (PE *Grounding*).
- Stale text: ADR 0005 *The module's 5 V splits* still argues the bus +5 V is "a requirement, not an option" before its own amendment note reverses it; and README *Design scope* still says "The target rack has a generous supply and a regulated +5 V rail". The amendment is current.

### 5.4 3.3 V

There is **no 3.3 V rail on the module** in any file I read. The 3.3 V domain is the instrument's (the dev board's own regulator). The SPI lines arrive at 3.3 V levels and are received by the 5 V 74AHCT14 (inputs idle ~3.0–3.2 V, which costs `ΔI_CC` ~1.5 mA per input) — PE *The logic 5 V* table.

### 5.5 Module's own draw (figure `module-own-draw`)

**~32 mA on +12 V, ~20 mA on −12 V**, jacks open, converter and instrument excluded. `[calc]`: fourteen OPA2197 channels × 1.3 mA max = 18.2 mA both rails; INA828 0.85 mA both; +12 V only: DAC branch ~8.2 mA, logic regulator ~5.1 mA. ~92 mA on +12 V with all six jacks shorted through their 1 kΩ protection resistors. Supersedes an asserted 45/40 mA pair and a ~37 mA value. (ADR 0027 loosely says "~50 mA of analog current".)

---

## 6. Grounding (figure `dig-gnd-topology`; PE *Grounding — four layers, one star*)

### 6.1 The nets

| Net | What it is | Where it lives (old 4-layer main board) | How it reaches the star |
|---|---|---|---|
| `BUS_GND` | The star: `J-PWR-EURO`'s six ground pins. A net of power-entry only | at the header | — |
| `AGND_MOD` | Module analog ground: DAC8568 (its one `GND` pin), every op-amp, LT5400, trimmers, both LDOs' output grounds, `J-B2B-MOD`'s five ground pins, the jack board's only ground, the panel LED's cathode | layer-2 region under the analog block | `NT-AGND-MOD`, at the header, nowhere else |
| `DIG_GND` | SPI return, umbilical conductor 8 (CS's partner), `U-RX-MOD`, `U-REG-LOGIC`'s ground | layer-2 plane/island under the etherCON, receiver, logic regulator, level shifter, SPI traces | `NT-DIG-MOD`, at the header beside `NT-AGND-MOD` — "the isolated domain's only tie to the rack" |
| `PWR_GND` | The isolated return: converter 0V, load switch ground (timer, gate, FB, ON returns), `C-ISO-OUT`, umbilical conductor 6 | its own layer-4 copper from etherCON pin 6 to the converter and load switch; does not reach the header | `NT-UMB-MOD` joins it to `DIG_GND` **at the etherCON** between conductors 6 and 8; reaches the star only through `DIG_GND` |
| `ISO_VIN_NEG`, `ISO_FILT_NEG` | The converter's input return (the −12 V leg) — not a ground | iso board pours | — |
| `AGND` (no suffix) | Not a ground: an in-amp input (the breath reference conductor) | — | — |

All three net ties are copper only (KiCad net-tie footprints, `Assembly: none`).

### 6.2 Why each joins where it does

- **`NT-UMB-MOD` at the etherCON**: conductors 6 and 8 are tied at the instrument (`NT-DIG`, owner 2026-09-26, ADR 0018), so the instrument's return comes back about half on each. Tied at the connector, the half on conductor 8 steps straight across to `PWR_GND` and back to the converter: **no DC instrument current crosses the `DIG_GND` plane, the star or the ribbon.**
- **What `NT-DIG-MOD` carries**: only constant, module-owned current — the logic regulator's few mA one way and the panel LED's ~4.2 mA the other — plus SPI edge return currents.
- **No bridge between `AGND_MOD` and `DIG_GND` under the DAC** (the "obvious" mixed-signal layout): the DAC8568 datasheet (p.49) asks for an analog plane separate from digital ground "until they were connected at the power-entry point", and with a bridge half the instrument's return would have crossed the analog region. Since ADR 0027 that current no longer reaches the plane, but the rule stands. The DAC sits on the boundary with digital pins (1, 2, 15, 16) over `DIG_GND`.
- **One star at the header** because every CV is referenced to the bus ground a receiver sees.
- The level shifter `U-LVL-MOD`: live documents disagree on its ground region. PE's `DIG_GND` row says the plane is "under the etherCON, `U-LVL-MOD`, `U-REG-LOGIC`…"; the same page puts its supply on `DAC_AVDD` (an `AGND_MOD`-referenced rail). Check `hardware/module/digital-and-supervision/netlist.yaml` for which ground its pin and decoupler take.

### 6.3 The instrument end (frozen)

`NT-DIG` ties conductor 8 (`DIG_GND`) to the main board's `PWR_GND` at `J-UMB`. The instrument's `AGND_INST` island joins `PWR_GND` on a single tie (`NT-AGND`). The aluminium plates bond to `PWR_GND`. Since ADR 0027 the whole instrument floats on the converter's output, referenced to the module only through conductors 6/8 → `NT-UMB-MOD` → `DIG_GND` → `NT-DIG-MOD`. (PEI *Interfaces*, §1; `interfaces/system/sim/README.md` *What is modelled*.)

### 6.4 Standoffs, shells, panel

- Standoffs are metal (owner, 2026-09-30). Pads: **`AGND_MOD` on the jack board; no net on the main board; no net on both sides of the iso board** — plated ring with clearance from every plane. Any net on the main board would be a second inter-board tie (to `AGND_MOD` a loop round `J-B2B-MOD`'s ground pins; to `DIG_GND`/`PWR_GND` a second junction away from the star).
- The main board's two low mounts go to studs clinched in the panel (`MECH-PANEL-STANDOFF-MOD`), pads on no net, "so the panel is not a ground path either". The panel's own grounding is therefore whatever the jack bodies/nuts and rack rails give it `[inferred]` — not stated in the files I read.
- The etherCON shell is plastic; its G tab is on no net. No cable shield is assumed.
- Jack board: two layers, one ground (`AGND_MOD`) arriving on `J-B2B-MOD` pins 2, 5, 10, 13, 18.
- Iso board: no ground of its own; three pour regions (`PWR_GND`, `ISO_VIN_NEG`, `ISO_FILT_NEG`) with a 2.0 mm functional gap.

---

## 7. Rack budget

### 7.1 Current per rail, by state (PE *The instrument's supply* table and following paragraph; *Still open*)

Converter input per rail (equal on +12 V and −12 V):

| State | Converter out | Per rail |
|---|---|---|
| Toggle off (converter idling — it has no enable) | 0 | 20 mA typ / 55 mA max |
| Typical play | 4.3 W (0.36 A) | **~0.22 A** (0.225) |
| Clamp-legal worst | ~6.95 W (0.58 A) | **~0.37 A** at 22.2 V |
| Ordinary hot-plug peak | `hotplug-iso-ocp` | ~0.37 A |
| Overload held just under the 0.78 A minimum trip | 9.4 W | ~0.49 A |
| Early replug, load switch at 1.10 A | 13.2 W, tens of ms | ~0.68 A |
| Converter at its own OCP clamp (replug hazard) | 1.84 A | ~1.2 A for 0.1–0.45 ms |

Module totals:

| State | +12 V | −12 V | Source |
|---|---|---|---|
| Typical play | **~0.26 A** | **~0.24 A** | PE, stated |
| Clamp-legal worst | ~0.40 A | **~0.39 A** | −12 V stated in PE *Still open*; +12 V `[inferred: 0.37 + 0.032]` |
| Toggle off | ~52–87 mA | ~40–75 mA | `[inferred: own draw + converter quiescent]` |
| Before ADR 0027 (for comparison) | ~0.40 A | ~0.04 A | PE |
| +5 V | 0 | — | owner decision |

- Rack total rose by the converter's ~0.95 W loss; module dissipates ~1.05 W more (converter + `D2`/`D4`).
- **"Check the case's −12 V rating — many Eurorack supplies give −12 V less than +12 V."** Open, decided by the owner's supply, measured at E6. The case used for depth checks is an Intellijel Palette.
- Rack inrush: `C1` 100 µF, `C3` 47 µF, `C2` 100 µF across 24 V, `C-ISO-IN`, and the converter charging `C-ISO-OUT` at its own start — "a few percent of a typical case's total".

### 7.2 Header and fuses

- 2 × 8 A-100 header kept for cable commonality though +5 V is unused (owner). A 10-pin header would have been electrically sufficient; the 16-pin reversed-cable hazard was accepted with it.
- Fuse sizing: analog rails 0.20 A hold against 92 mA worst (+12 V, all jacks shorted); converter leg 0.75 A hold (0.56 / 0.49 A at 50 / 60 °C) against 0.37 A clamp-legal, 0.49 A overload (holds at 50 °C, may trip at 60 °C — "a fault state either way"), 0.68 A for tens of ms. All three are 1812 resettable PTCs ahead of their diodes (so they also carry the current if a diode fails short).

---

## 8. Owner decisions and quotes

### 8.1 The owner said (direct quotes as recorded in the corpus)

| Date | Quote | Recorded in | What it constrains |
|---|---|---|---|
| 2026-09-30 | "There needs to be another way to avoid the breath affecting pitch. This is unacceptable. We are powering the controller through the rack, there has to be a valid way to do this." | ADR 0027 *Status*; PE | Two requirements: breath must not move pitch; the controller is powered through the rack. The isolated-converter design was "chosen here" to meet them — the owner set the requirement, the ADR chose the method |
| 2026-09-30 | "I thought the point was to do a RECOM that was in stock." | ADR 0027 first amendment | Replaced the MORNSUN part with RPA20-2412SAW. Constraint: an in-stock part from a known maker |
| 2026-09-30 | "You're good to add the PTCs" | ADR 0027 point 5; PE *Fuses* | Three rail PTCs at the header |
| 2026-09-30 | "Create the 5v locally" and "We keep the standard header, we just don't use the 5 volt. This keeps commonality of all the Eurorack cable connectors." | ADR 0023 point 3; PE *The logic 5 V* | 2 × 8 header stays; bus +5 V unused; local 5 V |
| 2026-09-30 | "Four layer in the module board is fine." | PE *Grounding*; `dig-gnd-topology`; `PCB-MODULE` row | Permits (does not require) four layers on the main board |
| 2026-09-30 | "Metal standoffs." | ADR 0024 closing notes; PE *Grounding* | Standoff material; drove the pads-on-no-net rule |
| 2026-09-30 | "Good to widen the spec." | ADR 0005; LS; `loadswitch-gate-cap` | Ramp spec is the LT1641's guaranteed 49–197 ms envelope |
| 2026-09-30 | "Assume the module will be operating with an umbilical attached to a controller." | `link-supervision.md`; ADR 0004 line ~576 | No link supervision; a pulled cable holds the note |
| 2026-09-30 | "Don't worry about module depth." | ADR 0024 point 10; `mechanical/module/drc.echo` | Depth is reported, not a rule |
| 2026-09-30 | "Power switch should not be underneath the connector." | ADR 0024 point 11 | Panel: etherCON at the bottom, toggle row above (front panel — kept) |
| 2026-09-30 | "I think power switch should just go left to right and [not] up and down to avoid inadvertent triggering." | ADR 0024 point 12 | Toggle throws left–right, ON to the right (front panel — kept) |
| 2026-10-01 | A precision-set LDO that needs no adjustment (paraphrased in italics, not a verbatim quote) | ADR 0005; PE *The DAC rail*; `dac-rail` | LT3042, no trimmer on the DAC rail. Preceded the same day by "Can we just do trim pot to help?" (ADR 0004 line ~201), superseded |
| 2026-10-01 | "Good to accept them" | ADR 0005; PE *Its failures* | `dac-rail` nominal, and the open-`R-SET-DAC` failure accepted with no clamp |
| 2026-10-01 | "no need for these specialized parts bifurcation" | ADR 0005; PE; `dac-rail` note | Ordinary thin-film `R-SET-DAC`, no anti-sulfur part |
| 2026-10-01 | Chose option 1, a common-mode choke at the converter's input (choice recorded, no verbatim quote) | ADR 0027 second amendment | `L-CM-ISO` + 22 nF `C-ISO-Y`; "the owner's 10 %" across the star |
| 2026-10-01 | Accepts `INST_POS12` unclamped between 13.5 V and 16.7 V (recorded, no verbatim quote) | ADR 0027 third amendment; PEI | No crowbar / lower TVS |
| 2026-10-01 | Accepted the reversed-16-pin-cable hazard; all six ground pins stay wired (recorded, no quote) | PE *What the diodes protect against* | No part added |
| 2026-10-01 | Chose to run the 74AHCT125 from the DAC's own rail (recorded, no quote) | ADR 0004 line ~255; PE | Level shifter on `DAC_AVDD` |
| 2026-10-01 | Ferrite bead ordered as the Laird part through JLC Global Sourcing / consignment (recorded, no quote) | `FB-IN` BOM row | Keeps a part LCSC lists at 0 as machine-placed |
| 2026-10-01 | "This cut out seems extra. Can we not rectangle it out up higher?" | ADR 0024 point 15 | Jack board is a plain rectangle ending above the toggle row |
| 2026-10-01 | "Let's remove power led light pipe and do a panel mount led with connector to header." | ADR 0024 point 16 | Panel-mount LED on a lead to `J-LED-PANEL` |
| 2026-10-01 | "swap the breath and pitch Jack locations" | ADR 0024 point 13 | Panel layout (kept) |
| 2026-10-03 | "probably good to go to 3 pcbs if needed", then "3 boards for module is correct" | ADR 0023 point 2 amendment | Third board permitted for the isolated supply |
| 2026-10-03 | "the strict vertical/horizontal routing is completely unnecessary"; "I think maybe the horizontal vertical should only be used when required, and maybe even just in portions or sections of the board that is necessary" | `docs/reference/tooling.md` *The routing policy*; `module-iso/README.md` | Routing: short direct paths, 45° bends, pours, few vias; per-layer direction only regionally and with a stated reason; a power board may be drawn by hand |
| 2026-10-03 | "Buy 2–3 now" | ADR 0005; `U-LOADSW` row | LT1641-1 kept, bought ahead from DigiKey |
| 2026-10-04 | "Side-adjust trimmers"; "I don't have rear access to the rack anyway so I'm taking it out of the rack to do. The calibration is exactly the right call" | ADR 0024, *The calibration trimmers are side-adjust* | Trimmers at the main board's side edge; no rear access needed; removed the "below the rear trimmers" constraint on the iso board outline |
| 2026-10-04 | "Add RC filter (Recommended)" | `power-entry/sim/README.md`; ADR 0003 | RC on the breath stage's −12 V offset leg (rail ripple into the breath jack) |
| 2026-10-04 | "Accept, record it (Recommended)" | `interfaces/system/sim/README.md` | ~1.6 mV slow breath-jack step when the LED pattern changes is accepted |
| 2026-11-22 | "We're going to completely relay out the module so it doesn't matter." | `hardware/boards/module-main/README.md` *Status* | The main board was not re-routed for the new etherCON contact order (conductor N on contact 9 − N) — **the redesign must wire it that way** |
| 2026-09-26 | Tied conductor 8 to `PWR_GND` at the instrument (recorded) | `dig-gnd-topology` note; ADR 0018 | Frozen instrument-end fact the module grounding depends on |

### 8.2 A review, an agent or an ADR concluded (not owner quotes)

- Latch-off (`-1`) rather than auto-retry — ADR 0005 reasoning.
- LT1641 + external FET rather than an eFuse — ADR 0005, on a package policy.
- 1.0 A limit; deletion of the instrument-end polyfuse and of the instrument power switch — ADR 0005 after design review.
- The ground-path pitch error itself — found by three reviews (2026-09-21).
- The common-mode loop problem — pre-layout review A4-1; the review recommended the choke, the owner chose it.
- `Q-INRUSH` on the instrument rather than a module-side fix — sim-driven (PEI §1a).
- No bridge under the DAC; `NT-UMB-MOD` at the etherCON — PE, from the DAC datasheet and ADR 0027.
- Standoff pads on no net — PE, following from the owner's "metal".
- Unequal entry bulk (100/47 µF); separate diodes per branch; bead choice on bias curve — page derivations.
- Moving the converter to a third board — forced by routing failure, then confirmed by the owner.
- The −12 V rating warning, all E6/E11 test items.

---

## 9. Known weaknesses, open items, TBDs, layout pain

### 9.1 What made the boards hard to lay out

- **The converter on the main board** (`hardware/boards/module-iso/README.md` *Why a board of its own*; ADR 0023 point 2): its 25 mm body "put its pins, its 2 mm isolation gap and its `PWR_GND` return pour in the middle of the DAC's corner, where the DAC meets the mod channels. Twenty connections stayed unrouted there, and re-placing the corner first left more, not fewer."
- **Main board still not routed** (`module-main/README.md` *Status*, 2026-10-03): `pcb.py check` fails; **31 connections unrouted** (11 of them the DAC's: `DAC_CH1`–`CH5`, `DIN`, `SYNC`, `DAC_AVDD`; the rest in the pitch stage, the rails and `PWR_GND` at the etherCON), three shorts and two crossings in the load switch, five Kelvin/branch `connect_first` runs not laid. "The DAC corner is the hard part." Earlier attempts left 94 and 74 unrouted.
- **Rear face is full**: "every place between the NE8FAV's tails and the jack rows is taken by `U-ISO`, its filter, `L-CM-ISO`, `J-PWR-EURO` and `J-B2B-MOD`'s tails, so there is nowhere for a screw head" (ADR 0024 point 15) — which forced the two low mounts onto panel studs, and stopped a THT LED being used on the main board.
- **Tall parts**: converter 10.2 mm + 5.6 mm pins — too tall for the 7.7 mm gap between jack board and main board (stack depths 9 / 10.6 / 18.3 / 19.9 mm behind the panel's rear face); `L-CM-ISO` 21.6 mm over terminals, 17.78 mm body, **11.43 mm tall**, placed turned 45°.
- **Depth**: the deepest thing is the iso board's tallest part (`L-CM-ISO`) at **40.93 mm** behind the panel's rear face, 4.57 mm spare against the Intellijel Palette's 45.5 mm (42.93 mm from the front face); mated power socket with folded ribbon 38.8 mm (`mechanical/module/drc.echo`). Info only, by owner decision.
- **Three boards and two soldered-through headers**: `J-B2B-MOD` 2 × 10 and `J-B2B-ISO` 2 × 5 (pins 5–6 left open as the isolation gap, 14.2 mm pin length through an 8 mm gap). Soldered through both boards means the stack cannot be separated after assembly `[inferred]`.
- **Iso board gap budget**: 8 mm spacer, 4 mm of converter tails into it, ≤ 3 mm parts under it (SMD only).
- **CAD envelopes out of date**: the layout moved `L-CM-ISO`, `C-ISO-BULK`, `L-ISO-IN` and the bulk caps, so `config/module.yaml` `iso.filter` and `tall.at` "no longer describe where they are" and the CAD's clash and depth checks do not see them (`module-main/README.md` *Open*).
- **The etherCON contact order changed** (2026-11-22) after layout; parts round the connector are placed for the old order and "want mirroring".
- **Trimmers** became side-adjust (2026-10-04) but are still placed as rear top-adjust parts.
- Stale layout text: `module-main/README.md` *The layout (2026-10-02)* and the `U-ISO` BOM row still describe the converter on the main board's rear face; the README's own *Status* and ADR 0023 say it is on the iso board.

### 9.2 Electrical open items and unverified claims

| Item | State | Decided by |
|---|---|---|
| Everything in §1–§3 | **Simulation and arithmetic only; no bench data exists.** Behavioural models for the LT1641, LT3042, the converter; estimated rack copper and PSU | E6 / E11 |
| `umbilical-current`, `led-row-current`, `led-pwm-rail-ripple` | `status: blocked` | E6 current probe / scope |
| Converter supply | RPA20 EOL, last-time buy passed 2026-07-06; successor has no published OCP minimum and 1500 pF max barrier | "The order"; a redesign can pick fresh |
| Converter common-mode current magnitude | Unknown; RECOM does not publish | E6 probe on the star tie |
| `L-CM-ISO` core loss at 550 kHz | Unpublished; swept 500 Ω–3.6 kΩ | — |
| Replug inside `Q-INRUSH`'s window | Recorded hazard; converter hiccup un-latches the LT1641 | E6 |
| Case −12 V rating | Unchecked | Owner's supply, E6 |
| Converter failing high (13.5–16.7 V unclamped on the LED row) | Accepted by owner | — |
| Open `R-SET-DAC` → ~11 V on the DAC | Accepted by owner, with layout and first-build rules | — |
| Reversed 16-pin cable | Accepted by owner | — |
| No link supervision; held note on cable pull | Accepted by owner | — |
| Toggle off still leaves the converter idling (20/55 mA per rail) and the whole module live | Not discussed as a problem in the corpus; a consequence of no enable pin `[inferred]` | — |
| `C-REG-DAC` capacitance at 12 V bias | From memory | Bank the curve or measure |
| LT1641 current-limit loop dynamics | Assumed in the model | E6 |
| 1N5817 thermal margin (rating derates from a 90 °C lead; ~9 °C headroom at 1 A and 65 °C ambient under the datasheet's own mounting) | SS34 and 1N5822 banked as alternatives "if E6 measures hot". At the real ≤ 0.4 A this is far from binding `[inferred]` | E6 |
| `FB2`/`FB4` lose a quarter to half of nameplate impedance under bias | Row says "either restate FB2's requirement at its real operating current or make FB2 a physically larger part" | open |
| Umbilical cable gauge (`CABLE-UMB`) | Open: 24–28 AWG | purchase |
| LED brightness at ~4 mA (two catalogues differ > 10×) | Open | first build |
| Mask colour; `J-B2B-ISO` LCSC number; metal standoff part; panel spacer stock length | Open | owner / order / CAD |
| LS *Still open* — "damping the input LC … `L-BUCK-IN` (10–47 µH) … ~2 mF" | **Stale**: PEI has since fixed 22 µH, derived and simulated the margin (figure `instrument-input-z-margin`) | — |
| `R-FB-LO` BOM row | Carries stale "same blocker … search-index text" wording beside its set value | — |
| ADR 0005 | 579 mA (table) vs ~630 mA (text) for clamp-legal worst; hot-plug sizing text predates `Q-INRUSH` | — |
| PE vs its sim README | Breath-jack LED-PWM ripple 0.26 mV (page) vs 0.087 mV (README, after the #32 filter) | — |
| `hotplug-iso-ocp` 0.49–0.54 A vs system deck 0.33 A | Two decks, both live | — |

---

## 10. Old parts list (BOM fragments)

Sources: `hardware/module/power-entry/bom.csv`, `hardware/module/umbilical-load-switch/bom.csv`, `hardware/module/panel-led/bom.csv`, `hardware/module/bom.csv`; MPNs marked † are from the KiCad sheets' `MPN` fields, not the BOM rows. Stock and price notes are the corpus's `[web]` readings dated 2026-09-30 to 2026-10-03 — stale by now.

### 10.1 Power entry

| Ref | Part / MPN | Package / size | Qty | Availability and flags |
|---|---|---|---|---|
| `J-PWR-EURO` | XFCN BH254V-16P, 2 × 8 shrouded | THT 2.54 mm | 1 | LCSC C492443. Hand/THT |
| `J-UMBILICAL` | Neutrik NE8FAV etherCON, vertical PCB, rear mount | THT; sets main board depth | 1 | LCSC C368526. **Front-panel part — kept.** Panel ≤ 3 mm |
| `D-REVPOL` (`D1`–`D4`) | 1N5817 (1N5817-T †) | DO-41 THT | 4 | SS34 / 1N5822 banked as alternatives |
| `PTC-RAIL` (`PTC-POS12`, `PTC-NEG12`) | Bourns MF-MSMF020/60-2 | 1812 | 2 | LCSC C719178, 5790 in stock |
| `PTC-ISO` | Bourns MF-MSMF075/33X-2 | 1812 | 1 | LCSC C3760814, 2770 in stock |
| `FB-IN` (`FB1`–`FB4`) | Laird MI1206K601R-10 | 1206, 1.5 A | 4 | **LCSC C2441375 lists 0**; machine-placed via JLC Global Sourcing/consignment (owner). DigiKey 378 k. Second source Murata BLM31PG601SN1L (LCSC C16902), no bias curve |
| `C-BULK-RAIL` (`C1`, `C3`) | 100 µF / 47 µF 25 V electrolytic (NXA25V100M6.3*11, NXB25V47M5*11 †) | THT radial, ~6.3 × 11 and 5 × 11 mm `[inferred]` | 2 | tall parts ("tall cap", height tbd in the CAD) |
| `U-REG-DAC` | ADI LT3042EMSE#TRPBF | MSOP-10 exposed pad | 1 | LCSC C461518, JLC 3447 in stock. Machine-placed |
| `R-SET-DAC` | Viking ARG05BTC5232, 52.3 kΩ 0.1 % 25 ppm | 0805 | 1 | LCSC C2758300. Never a 1 % / thick-film substitute |
| `C-SET-DAC` | Walsin 1206N104J500CT, 100 nF 50 V NP0 | 1206 | 1 | LCSC C170182. NP0 only |
| `C-REG-DAC` | TDK CGA5L1X7R1H106KT0Y0N, 10 µF 50 V X7R | 1206 | 2 | LCSC C531431 |
| `U-REG-LOGIC` | ADI ADP7118AUJZ-5.0 (-R7 †) | TSOT-5 | 1 | LCSC C141943, 5932 in stock, $2.18 |
| `C-LOGIC-REG` | Yageo CC1206KKX7R9BB475, 4.7 µF 50 V X7R | 1206 | 2 | LCSC C132170 |
| `U-ISO` | **RECOM RPA20-2412SAW** (plain, no /P /N -HC) | THT module **25.4 × 25.4 × 10.2 mm, 5.6 mm pins**, ~20 g | 1 | **EOL, last-time buy 2026-07-06, DigiKey Obsolete** (20 in stock, $53.19, on 2026-09-30). Not at LCSC. Hand-soldered. Successor RP20-2412SAW $91.76, 11 weeks |
| `L-ISO-IN` | Sunlord SWPA6028S220MT, 22 µH ≥ 1 A | SMD 6.0 × 6.0 × 2.8 mm | 1 | LCSC C51349 (same part as the instrument's `L-BUCK-IN`) |
| `L-CM-ISO` | **Bourns PM3700-40-RC**, 1 mH CM, 4 A | SMD toroid, **21.6 mm over terminals, 17.78 mm body, 11.43 mm tall**; four 3.18 mm pads 21.59 mm apart; custom footprint | 1 | LCSC C2662215. The tallest/deepest part in the module |
| `C-ISO-BULK` (`C2`) | Nichicon UCM1H101MCL1GS, 100 µF 50 V | SMD can 6.3 × 7.7 mm | 1 | must be electrolytic |
| `C-ISO-IN` | Yageo CC1206KKX7R9BB475, 4.7 µF 50 V | 1206 | 1 | LCSC C132170 |
| `C-ISO-OUT` | Nichicon UCM1E101MCL1GS, 100 µF 25 V | SMD can 6.3 × 5.8 mm | 1 | LCSC C729678 |
| `C-ISO-Y` | Murata GRM21B5C1H223JA01L, 22 nF 50 V C0G | 0805 | 1 | LCSC C77069 |
| `NT-AGND-MOD`, `NT-DIG-MOD`, `NT-UMB-MOD` | net ties, copper only | — | 3 | nothing bought |

### 10.2 Load switch

| Ref | Part / MPN | Package | Qty | Availability and flags |
|---|---|---|---|---|
| `U-LOADSW` | **ADI LT1641-1IS8#PBF** (I grade, −40 to +85 °C) | SO-8 | 1 | In production per ADI. **Not at LCSC/JLC (C664552, 0) — hand-placed, distributor only.** DigiKey 253 at $9.38, factory lead 20 weeks (2026-10-03). Owner: buy 2–3 ahead |
| `Q-LOADSW` | Nexperia PSMN2R0-30YLE (,115 †) | LFPAK56 | 1 | LCSC C553247, 1379 in stock, $1.16 |
| `R-ILIM` | RALEC LR1206-21R050F4, 50 mΩ 1 % 1 W | 1206 | 1 | LCSC C154645 |
| `R-FB-HI` / `R-FB-LO` | 35.7 kΩ / 5.11 kΩ 1 % thin film (PTFR0805B35K7P9 †, RT0805BRD075K11L †) | 0805 | 1 + 1 | — |
| `R-GATE-SER` / `R-GATE-COMP` | 10 Ω / 1 kΩ (0805W8F100JT5E †, 0805W8F1001T5E †) | 0805 | 1 + 1 | — |
| `R-ON-HI` / `R-ON-LO` | 68 kΩ / 10 kΩ 1 %, UNI-ROYAL 0805W8F6802T5E / 0805W8F1002T5E | 0805 | 1 + 1 | LCSC C17801 / C17414 |
| `C-ON-LOADSW` | Yageo CC0805KRX7R9BB104, 100 nF 50 V | 0805 | 1 | LCSC C49678 |
| `C-GATE-LOADSW` | Murata GRM31C5C1H823JA01L, 82 nF 50 V C0G | 1206 | 1 | LCSC C97947 |
| `C-TIMER-LOADSW` | 10 µF low-leakage ≥ 16 V (GRM32DR71E106KA12L †) | 1210 ceramic (or THT radial) | 1 | low leakage is a buying requirement |
| `D-GATE-CLAMP` | onsemi MMSZ5245BT1G, 15 V | SOD-123 | 1 | LCSC C129730 |
| `C-DECOUPLE` | 100 nF 50 V X7R (shared row, 23 module-wide) | 0805 | 1 here | — |
| `SW-POWER` | **NKK M2011SD4G01** (SPST, gold contacts, D-flat bushing, solder lugs) | panel mount M6 × 0.75, wired | 1 | **Front-panel part — kept.** Hand-wired; both lugs to the main board. Gold, never silver |

### 10.3 Panel LED

| Ref | Part / MPN | Package | Qty | Flags |
|---|---|---|---|---|
| `LED-PANEL` | Dialight 605-2211-110F | panel mount, D5.2 hole, M5 nut | 1 | **Front-panel part — kept.** Mouser. Hand-wired |
| `R-LED-PANEL` | 2.2 kΩ 1 % | 0805 | 1 | — |
| `J-LED-PANEL` | JST B2B-XH-A(LF)(SN), 2-way | THT 2.5 mm | 1 | LCSC C158012 |
| `CBL-LED-PANEL` | JST XHP-2 + 2 × SXH-001T-P0.6, 26 AWG | hand-built lead | 1 | LCSC C144401 / C140573; needs the XH crimp tool |

### 10.4 Boards and hardware tied to this subsystem (`hardware/module/bom.csv`)

| Ref | What | Flags |
|---|---|---|
| `PCB-MODULE` | 4-layer 1.6 mm main board | not routed (§9.1) |
| `PCB-MODULE-JACK` | 2-layer 1.6 mm jack board, plain rectangle | — |
| `PCB-MODULE-ISO` | 2-layer 1.6 mm iso board, hand-drawn power layout, `pcb.py check` passes | — |
| `J-B2B-ISO` | Samtec TSW-105-09-G-D, 2 × 5 long-pin | LCSC number not looked up; hand-soldered through both boards |
| `MECH-STANDOFF-ISO` | M3 metal spacer, 8 mm stock, uncut | part not chosen (`status: open`) |
| `MECH-STANDOFF-MOD` | M3 metal spacer, 8 mm stock, faced to length | part not chosen (`status: open`) |

### 10.5 Hand-assembly summary

Hand-placed or hand-wired in the old design: `U-ISO` (THT module), `U-LOADSW` (not at LCSC), `D1`–`D4` (DO-41 THT), `C1`/`C3` (radial THT), `J-PWR-EURO`, `J-UMBILICAL`, `J-B2B-*`, `J-LED-PANEL`, `SW-POWER`, `LED-PANEL` and its lead; plus `U-DAC` and `U-LVL-MOD` on the first build only (fitted after `DAC_AVDD` is measured). Consignment: the four Laird beads.

---

## Files read

`docs/decisions/0005-power-architecture.md`, `0027-isolated-instrument-supply.md` (all amendments), `0023-module-ethercon-and-two-boards.md`, `0024-module-panel-layout-and-stack.md` (owner points 10–16 and closing notes), `0004-cv-interface-module.md` (grep for owner lines only); `hardware/module/power-entry/` (page, `bom.csv`, `sim/README.md`, `sim/sims.yaml` params; sheet MPN fields); `hardware/module/umbilical-load-switch/` (page, `notes.md`, `bom.csv`, `sim/README.md`, `netlist.yaml` for `PWRGD`); `hardware/module/panel-led/` (page, `notes.md`, `bom.csv`, `sim/README.md`); `hardware/module/link-supervision/` (page, `notes.md`); `hardware/boards/module-iso/README.md`; `hardware/boards/module-main/README.md`; `hardware/carrier/power-entry-instrument/power-entry-instrument.md` §1–§1a and `bom.csv` rows; `hardware/interfaces/system/sim/README.md`; `config/figures.yaml` (power/ground entries); `config/module.yaml` (`iso`, `iso_board`, `b2b_iso`); `mechanical/module/drc.echo` (depth and iso lines); `hardware/module/bom.csv` (board rows); `docs/reference/tooling.md` (*The routing policy*); `README.md` (*Design scope*); `ROADMAP.md` (E6 lines).

Not read in full (possible gaps): `power-entry/sim/results.yaml` and `sims.yaml` beyond the params; ADR 0004 beyond its owner lines; `hardware/module/digital-and-supervision/`; `hardware/module/module.md`; the `.kicad_sch`/`.kicad_pcb` files beyond MPN fields.
