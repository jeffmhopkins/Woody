# P1 — Isolated 24 V → 12 V DC/DC module (replacement for RECOM RPA20-2412SAW)

Research date 2026-12-22. Provenance tags: `[ds]` = read from the banked datasheet named (page given),
`[graph]` = read off a datasheet/app-note curve by eye (±1 %), `[web]` = distributor page fetched today,
`[calc]` = arithmetic shown, `[from memory]` = not verified today.

## 0. Bottom line

| | Part | Why |
|---|---|---|
| **First choice (meets every hard requirement with datasheet-guaranteed limits)** | **Traco THL 15-2412WI** — 1"×1"×0.4", 9–36 V in, 12 V / 1.25 A | OCP **130–180 %** stated as a range, so minimum 1.625 A, above the 1.10 A fuse maximum with the existing fuse window. Cap load 870 µF. 12 mA no-load. Internal EN 55032 class A conducted filter. Shielded Al case. DigiKey 124 in stock, $30.90, Active. |
| **Drop-in second source (same pad pattern and pin functions)** | **Traco THN 15-2412WI** — 1"×1"×0.4", 12 V / 1.3 A | OCP 135–204 % (min 1.755 A), cap load 1000 µF, Ciso ≤1000 pF. DigiKey 100 + 2,660 factory, Sager 1,503. Penalty: 45 mA no-load (about 1.1 W) and $42.47. |
| **Space-optimised alternative (one third the board area), with caveats** | **Traco TMR 12-2412WI** SIP-8 (22.0 × 9.6 × 12.0 mm), 12 V / 1.0 A; drop-in **TMR 9-2412WI**; RECOM **RS12-2412SZ** fits a union footprint | Needs the fuse window moved to 0.70–0.95 A. OCP is given only as "160 % typ." (no minimum). **DigiKey stock is 0 today** (10 due 2027-01-18); Sager 17. See §4. |

Mouser could not be checked (bot wall, §7). LCSC carries none of the Traco/RECOM parts in useful quantity; the only
LCSC-stocked family is Mornsun, which fails on other grounds (§3).

## 1. A criterion worth adding to the brief

The brief requires *OCP minimum > fuse maximum trip*. A second condition falls out of the same numbers:
**the converter's rated output current should also be ≥ the fuse's maximum trip**, otherwise there is a band where
the load exceeds the converter's rating and neither protection acts.

| Rated Iout | Fuse window 0.78–1.10 A | Fuse window 0.70–0.95 A |
|---|---|---|
| 0.75 A (9 W) | unprotected overload band 0.75–1.10 A | unprotected band 0.75–0.95 A |
| 0.83 A (10 W) | band 0.83–1.10 A | band 0.83–0.95 A |
| 1.00 A (12 W) | band 1.00–1.10 A | **clean** |
| 1.25 / 1.30 A (15 W) | **clean** | **clean** |

So 15 W parts work with the fuse as it is; 12 W parts need the lower window; 9–10 W parts are never clean.

Only Traco's 15 W / 20 W parts and Mornsun state an OCP **minimum**. Every SIP-8 part and every RECOM part gives
"typ." only — for those the requirement cannot be shown from the datasheet and needs a bench measurement.

## 2. Candidate table (24 V in / 12 V out models)

All: single output, no minimum load, continuous short-circuit protection with auto-recovery, functional insulation,
remote pin referenced to −Vin.

| | **THL 15-2412WI** | **THN 15-2412WI** | **THN 15-2412N** | **TMR 12-2412WI** | **TMR 9-2412WI** | **RS12-2412SZ** | **REC10K-2412SAW/H2** | **REC20K-2412SZ** |
|---|---|---|---|---|---|---|---|---|
| Maker / datasheet rev | Traco, 2026-10-08 | Traco, 2026-10-08 | Traco, 2026-10-08 | Traco, 2026-10-08 | Traco, 2026-10-08 | RECOM, 1/2020 | RECOM, 2-2025 | RECOM, 3-2025 |
| Package | 1"×1" 6-pin | 1"×1" 6-pin | 1"×1" 6-pin | SIP-8 | SIP-8 | SIP-8 | 1"×1" 6-pin | 1"×1" 6-pin |
| Input range | 9–36 V (p1) | 9–36 V (p1) | 18–36 V (p1); UVLO 15.5/16/17.5 V (p2) | 9–36 V (p1); UVLO 6.2/7.2/8.2 V (p2) | 9–36 V (p1) | 9–36 V; UVLO 7.5 V (p2) | 9–36 V; UVLO on 8–9 V (p2) | 9–36 V (p2) |
| Rated Iout | 1.25 A (p1) | 1.30 A (p1) | 1.30 A (p1) | 1.00 A (p1) | 0.75 A (p1) | 1.00 A (p1) | 0.833 A (p1) | 1.667 A (p1) |
| Efficiency, full load | 88 % typ (p1) | 87 % (p1) | 89 % (p1) | 89 % (p1) | 88 % (p1) | 88 % (p1) | 86 % (p1) | 87 % (p1) |
| Efficiency at 24 V in, 20 / 30 / 50 % load `[graph]` | 83.5 / 86.5 / 88 % (curves p5) | not read | not read | 84 / 86 / 88 % (curves p25) | 82 / 86 / 87.5 % (curves p4) | graph present (p2), not read | graph present (p3), not read | graph present (p3), not read |
| No-load input current | 12 mA typ (p2) | **45 mA typ** (p2) | 8 mA typ (p2) | 6 mA typ (p2) | 7 mA typ (p2) | 7 mA (p2) | 5 mA (p2) | 5 typ / 11 max mA (p2) |
| Switching frequency | 310–385 kHz, 330 typ, PWM (p3) | 360–440 kHz, 400 typ, PWM (p3) | 300 kHz ±10 %, PWM (p4) | 460 kHz typ, PWM (p4) | 400 kHz typ, PWM (p3) | 470–500 kHz (p2) | 350 kHz (p2) | 265 kHz (p2) |
| Topology | not stated | flyback (p3) | flyback (p4) | flyback (p4) | flyback (p3) | planar transformer (p1) | — | — |
| **OCP threshold** | **130–180 %, 150 typ → 1.63–2.25 A** (p2) | **135–204 % → 1.76–2.65 A** (p2) | **120–190 % → 1.56–2.47 A** (p2) | 160 % typ → 1.6 A; **no min** (p3) | 180 % typ → 1.35 A; **no min** (p3) | 150 % typ → 1.5 A; **no min** (p5) | 150 % → 1.25 A; **no min** (p6) | "230 % max" → ≤3.8 A; **no min** (p6) |
| OCP mode | not stated | not stated | not stated | not stated | not stated | not stated | hiccup (SCP) (p6) | hiccup (SCP) (p6) |
| Max capacitive load | 870 µF (p2) | 1000 µF (p2) | 600 µF (p2) | 680 µF (p3) | **560 µF** (p2) | 1000 µF (p1) | **470 µF** (p1) | 4000 µF (p1) |
| Isolation test | 1.5 kVDC 60 s; 1 kV to case (p3) | 1.6 kVDC; 1 kV to case (p3) | 1.6 kVDC; 1 kV to case (p4) | 1.6 kVDC; 1 kV to case (p4) | 1.6 kVDC; 1 kV to case (p3) | 3 kVDC; 1.5 kV to case (p5) | 1.6 kVDC (p6) | 2 kVDC (p6) |
| **Barrier capacitance** | 1500 pF max (p3) | 1000 pF max (p3) | 2000 pF max (p4) | 600 pF max (p4) | **50 pF max** (p4) | 2200 pF typ (p5) | 1000 pF typ (p6) | 2000 pF typ (p6) |
| Output ripple (20 MHz) | 100 mVp-p max w/ 1 µF (p2) | 100 mVp-p typ w/ 1 µF ‖ 10 µF (p2) | 100 mVp-p typ w/ 1 µF (p2) | 75 mVp-p typ w/ 1 µF (p3) | 75 mVp-p typ w/ 1 µF (p2) | 50 mVp-p w/ 10 µF (p2) | 100 mVp-p (p2) | 100 mVp-p (p2) |
| Remote pin | pin 6; ON = open or 3.5–12 V; OFF = 0–1.2 V / short (p3) | pin 6; ON = open or 3.0–15 V; OFF = 0–1.2 V (p3) | pin 6; same as THN WI (p4) | pin 3; **ON = open or 0–1.2 V; OFF = 3–12 V** (p4) | pin 3; **ON = open or 0–0.5 V; OFF = 3–12 V** (p3) | pin 3; ON = open or 3.5–15 V; OFF = 0–1.2 V (p2) | pin 3; ON = open or 2.5–12 V; OFF <0.5 V (p2) | pin 3; ON = open or 2.5–12 V; OFF <0.8 V (p2) |
| Start-up time | 30 ms max (p2) | 30 ms max (p2) | 30 typ / 40 max ms (p2) | 50 typ / 75 max ms (p3) | 50 ms typ (p3) | 15 ms power-up, 7 ms CTRL (p2) | 15 typ / 20 max ms (p2) | 20 typ / 50 max ms (p2) |
| Operating temp / derating | −40…+90 °C; no derating to +70 °C (p1, p3) | −40…+85 °C; 2.5 %/K above 60 °C (p3) | −40…+88 °C; no derating to +70 °C (p1, p4) | −40…+85 °C; about 55 °C (1-layer) / 65 °C (2-layer) without derating (p4) | −40…+85 °C; no derating to +60 °C (p1) | −40 °C…; 19.7 K/W natural convection, Tcase 105 °C (p5) | −40…+100 °C with derating (p6) | −40…+105 °C with derating (p6) |
| Thermal impedance | 18.2 K/W (p4) | 18.2 K/W (p4) | 17.0 K/W (p4) | 24.0 K/W (p5) | not given | 19.7 K/W (p5) | — | — |
| Case | Al alloy, black anodised, FR4 base, "shielded" (p1, p4) | Cu, Ni-plated, FR4 base, "shielded metal case with isolated baseplate" (p1, p4) | Cu, FR4 base (p4) | Cu, case pins (p4, p5) | Cu, case pins (p4) | metal, case pins (p7, p8) | **plastic** (p9) | **plastic** (p9) |
| Size L×W×H | 25.4 × 25.4 × 10.2 mm (p4) | 25.4 × 25.4 × 10.16 mm (p1, p4) | 25.4 × 25.4 × 10.16 mm | 22.0 × 9.6 × 12.0 mm (p5) | 21.8 × 9.6 × 11.2 mm (p5) | 21.8 × 9.6 × 12.1 mm (p7) | 25.4 × 25.4 × 10.2 mm | 25.4 × 25.4 × 10.2 mm |
| Pins | Ø1.0 mm, ~6.0 mm long; rows 20.32 mm apart; input row 5.08 + 7.62, output row 10.16 + 10.16 (p4) | Ø1.0 mm, 5.6 mm long; same grid (p4) | same as THN WI (p5) | 0.50 × 0.40 mm, 4.1 mm long, 2.54 mm pitch, pins 1,2,3,6,7,8 + case 9,12 + stand-off 10,11 (p5) | 0.50 × 0.25 mm, 4.1 mm long; same positions as TMR 12WI (p5) | 0.50 × 0.25 mm, 3.5 mm long, 2.54 mm pitch, pins 1,2,3,5,6,7,8 + case 9,10; rec. holes 1.1 mm (p8) | Ø1.0 mm holes; 1"×1" grid (p9) | 1"×1" grid (p9) |
| Pinout | 1 +Vin, 2 −Vin, 3 +Vout, 4 Trim, 5 −Vout, 6 Remote | identical to THL | identical to THL | 1 −Vin, 2 +Vin, 3 Remote, 6 +Vout, 7 −Vout, 8 NC | identical to TMR 12WI | 1 −Vin, 2 +Vin, 3 CTRL, 5 Trim, 6 +Vout, 7 −Vout, 8 NC | 1 +Vin, 2 −Vin, 3 CTRL, 4 −Vout, 5 Trim, 6 +Vout | same as REC10K |
| Weight | 15 g | 15 g | 16.5 g | 7.2 g | 5.9 g | 8.5 g | 15 g | 18 g |
| Safety / EMC | UL/IEC/EN 62368-1; class A conducted **internal**, class B with ext. filter (p3) | 62368-1; class A and B both need ext. filter (p3) | 62368-1; class A internal (p3) | 62368-1; class A/B with ext. filter (p3) | 62368-1 + 60950-1; class A/B with ext. filter (p3) | 62368-1 CB; class A/B with ext. filter (p7) | 62368-1; class B with ext. filter (p8) | 62368-1; class A/B with ext. filter (p8) |

Dropped after reading the datasheet:

| Part | Reason | Source |
|---|---|---|
| Mean Well SKMW15F-12 (1"×1", 1.25 A) | Max capacitive load **220 µF**. Also 30 mA no-load, Ciso 1200 pF typ. Overload "110–220 % rated power". DigiKey 228, $21.75, Active. | `meanwell-skmw15.pdf` p2–3; DigiKey `[web]` |
| Mornsun URB2412S-10WR3 (SIP-8, 0.833 A) | OCP **110 / 160 / 230 %** → minimum 0.92 A, below either fuse window's maximum. **Switching frequency is reduced below 50 % load** (the whole operating range here). Plastic case. DigiKey lists it "Not For New Designs", 0 stock. LCSC 843 @ $5.47. | `mornsun-urb_s-10wr3.pdf` p1–3 (rev 2025.12.05); DigiKey / findchips `[web]` |
| Mornsun URB2412YMD-10WR3 (1"×1", 0.833 A) | OCP 110 / 140 / 190 % → min 0.92 A; frequency reduction below 50 % load. DigiKey "Not For New Designs". LCSC 794. | `mornsun-urb_ymd-10wr3-official.pdf` p3 (rev 2026.09.17) |
| Mornsun URB2412YMD-15WR3 (1"×1", 1.25 A, Al case, 11.7 mm high) | Electrically passes (OCP 110 / 150 / 190 % → min 1.375 A; 1000 µF; 6 mA no-load) but **frequency is reduced below 50 % load**, Ciso 2000 pF typ. Only LCSC-stocked option that passes: LCSC C5369768, 118 + 49 in stock @ ~$5.9. Worth keeping as an emergency fit on the 1"×1" footprint only. | `mornsun-urb_ymd-15wr3.pdf` p1–3 (rev 2026.09.02); findchips `[web]` |
| XP JTD1524S12 | 40.6 × 25.4 mm (1.6"×1"), not 1"×1"; Ciso 2000 pF. | `xp-jtd15.pdf` p1, p3 |
| RECOM RP15-2412SAW/P (1"×1", 1.3 A) | $67–70; /P variant 0 stock at RECOM, Sager, Newark, TME. | `recom-rp15-aw.pdf`; findchips `[web]` |
| RECOM RP10-2412SAW | DigiKey "Not Available". 430 µF cap load. | `recom-rp10-aw.pdf` p1; DigiKey `[web]` |
| RECOM RP12 / RP08, Traco TEN 8WI (DIP-24, 31.8 × 20.3 mm) | Larger than 1"×1" with less current; cap load 288–430 µF. | datasheets p1 |
| Traco THL 10-2412WI | Max cap load 150 µF; OCP ">110 %". | `traco-thl10wi.pdf` p2 |
| Traco TEN 12-2412 | 2"×1"; 84 %; foldback limit. | `traco-ten12wi.pdf` |
| Traco THN 20-2412WI | Passes (OCP 125–190 %, 850 µF, 8 mA no-load, class A internal) but $55.26 and Ciso 1500 pF; same footprint as THL/THN 15. A third source on the 1"×1" pads. | `traco-thn20wi.pdf` p1–3 |

Existence check on the SIP-8 names in the brief:

- **Traco TMR 9WI and TMR 12WI**: both exist with a 24 V → 12 V model (table above).
- **RECOM RS12**: exists, `RS12-2412SZ`, 12 W. (RS6 is the 6 W version on the same pinout — `recom-rs6.pdf`.) "RSH" not checked.
- **Mornsun URB_S-10WR3**: exists, 10 W.
- **Mean Well**: SPBW06F-12 is 6 W / 0.5 A (`meanwell-spbw06.pdf`) — too small. No 9–12 W 4:1 SIP-8 found; SPB09 datasheet URL returned 404.
- **CUI/Bel PQMC, PYBE15**: datasheet hosts returned HTML, not PDF (BLOCKED, §7). DigiKey search for `PYBE15-Q24-S12` returned no results `[web]`. Not evaluated.
- **XP Power SIP-8 at 9–12 W**: none verified; `SF_JTE10.pdf` returned HTML.

## 3. Stock and price today (2026-12-22)

| MPN | DigiKey `[web]` | Other distributors (findchips.com `[web]`) | LCSC |
|---|---|---|---|
| THL 15-2412WI | 1951-3322-ND, **124**, $30.90, Active, 19 wk lead | Newark 25 ($29.37), TME 24 ($25.69), Sager 0, RS 0 | not listed in JLC catalogue search |
| THN 15-2412WI | 1951-2580-ND, **100** + 2,660 factory, $42.47 (10+: $40.23), Active | Sager 1,503 ($42.20), Newark 174, TME 9 | C5960605, 3 pcs, $56.83 |
| THN 15-2412N | 1951-3281-ND, **694**, $42.76, Active | Sager 940 ($37.20), Newark 12 | — |
| TMR 12-2412WI | 1951-TMR12-2412WI-ND, **0** (10 expected 2027-01-18), $35.34, Active | Sager 17 ($33.00), Newark 0, TME 0, RS 0 | — |
| TMR 9-2412WI | 1951-1803-ND, **360**, $45.74, Active | Sager 1,875 ($38.50), Newark 0, RS 0 | C6286892, 3 pcs, $60.87 |
| RS12-2412SZ | 945-RS12-2412SZ-ND, **3** + 132 factory, $37.97, Active | RECOM direct 211 ($37.97), Sager 64 ($36.50), Newark 0 | — |
| REC10K-2412SAW/H2 | 945-REC10K-2412SAW/H2-ND, **387** + 990 factory, $14.45, Active, 16 wk | RECOM direct 453, TME 6 ($10.46) | — |
| REC20K-2412SZ | 945-REC20K-2412SZ-ND, **768** + 72 factory, $21.76, Active | RECOM direct 693, TME 0 | — |
| THN 20-2412WI | $55.26; stock not shown on fetched page | Sager 659, Newark 3 | — |
| SKMW15F-12 | 1866-SKMW15F-12-ND, 228, $21.75, Active | all 0 | — |
| URB2412YMD-15WR3 | not checked | — | C5369768 (also C26159233, C53454422); LCSC 118 + 49 @ ~$5.9 |

**Mouser: BLOCKED** for every part (HTTP 403 to curl, 503 to the fetch tool, on `www.mouser.com`, `eu.mouser.com`,
`mouser.de`, `mouser.co.uk`). Not checked; do not read the table as "Mouser has none".
LCSC's own search API returned "Access Denied"; LCSC figures are from findchips' LCSC rows and LCSC part numbers from
`jlcsearch.tscircuit.com` (a JLCPCB-catalogue mirror — its stock figures are JLC's, so only the C-numbers are used above).

## 4. Fit against the requirements

Load: 0.21 A idle, 0.36 A typical, 0.63 A worst case, fuse 0.78–1.10 A (movable to 0.70–0.95 A), 540 µF behind an inrush limiter.

| | THL 15-2412WI | THN 15-2412WI | TMR 12-2412WI | TMR 9-2412WI | RS12-2412SZ |
|---|---|---|---|---|---|
| Load fraction idle / typ / worst `[calc]` | 17 / 29 / 50 % | 16 / 28 / 48 % | 21 / 36 / 63 % | 28 / 48 / 84 % | 21 / 36 / 63 % |
| Rated Iout ≥ fuse max | yes (1.25 ≥ 1.10) | yes | only with 0.95 A window | no | only with 0.95 A window |
| OCP min > fuse max | **yes, 1.625 A guaranteed** | **yes, 1.755 A guaranteed** | typ 1.6 A; min not stated. Would need −31 % to reach 1.10 A, −41 % to reach 0.95 A `[calc]` | typ 1.35 A; −19 % reaches 1.10 A, −30 % reaches 0.95 A `[calc]` | typ 1.5 A; −27 % reaches 1.10 A |
| Cap load vs 540 µF | 870 µF, 1.6× | 1000 µF, 1.9× | 680 µF, 1.26× | 560 µF, 1.04× — inside a ±20 % capacitor tolerance | 1000 µF, 1.9× |
| Board area `[calc]` | 645 mm² | 645 mm² | 211 mm² | 209 mm² | 209 mm² |
| Height above board | 10.2 mm | 10.2 mm | 12.0 mm | 11.2 mm | 12.1 mm |
| In stock at DigiKey today | 124 | 100 | **0** | 360 | 3 |

Notes:

- The datasheet "max capacitive load" figure is for the converter starting into that capacitance. Switching 540 µF onto
  an already-running converter is governed by the inrush limiter's current against the OCP threshold, not by this figure;
  it still indicates how much loop margin each part has. The TMR 9WI has none to spare.
- Dissipation at worst case, TMR 12-2412WI: about 1.0 W at 60 % load (curves p25 `[graph]`) × 24 K/W = 24 K rise `[calc]`.
  THL 15 at 50 % load: 7.6 W / 0.88 − 7.6 = 1.0 W × 18.2 K/W = 19 K `[calc]`.
- Barrier capacitance is where the parts differ most for an audio instrument on a 2 m cable: TMR 9WI ≤50 pF,
  TMR 12WI ≤600 pF, THN 15WI ≤1000 pF, THL 15WI ≤1500 pF, RS12 2200 pF typ. The outgoing RPA20-2412SAW is 1100 pF typ
  (`recom-rpa20-aw.pdf` p5, rev 10/2026), so THN 15WI is equal to it and THL 15WI is about 1.4× worse at the limit.
  If common-mode noise on the cable was marginal with the old part, prefer THN 15-2412WI or the SIP-8 route.
- All shortlisted parts are fixed-frequency PWM per their datasheets. Only the Mornsun parts state a frequency
  reduction at light load.

### Pin compatibility

- **THL 15WI ↔ THN 15WI ↔ THN 15N ↔ THN 20WI**: same pin numbering, functions and coordinates (compared drawings,
  THL p4 / THN 15WI p4 / THN 15N p5). Remote logic is the same (open or high = ON). True drop-ins. Pin length differs
  (6.0 vs 5.6 mm).
- **REC10K / REC20K / Mornsun YMD** use the same 1"×1" grid with the three input-side pins as +Vin, −Vin, CTRL and the
  three output-side pins as +Vout, Trim, −Vout, but number them differently and the datasheet text extraction did not
  give me their coordinates. **Check the drawings before treating them as fits on the Traco pads** — in particular the
  order of −Vout / Trim / +Vout along the output row.
- **TMR 12WI ↔ TMR 9WI**: identical pin positions, including case pins 9/12 and stand-offs 10/11 (10.60 mm apart,
  either side of the pin row). Same remote polarity. True drop-ins.
- **RS12 on a TMR footprint**: pins 1, 2, 3, 6, 7, 8 coincide. RS12 adds pin 5 (Trim) and puts its two case pins
  elsewhere (both on one side of the row). A union footprint (extra hole at position 5, both sets of case holes) takes
  either. **CTRL polarity is opposite**: Traco is high = OFF, RECOM is low = OFF. Leaving the pin open gives ON on both.
  Traco says "case pins should not be connected to any circuit"; RECOM says not to use thermal reliefs on them.

### KiCad standard library (`Converter_DCDC.pretty`, GitLab master, listed today)

None of the shortlisted parts has an exact footprint. Nearest:

- `Converter_DCDC_TRACO_TMR8-xxxxWI_THT` — seven in-line pads (1, 2, 3, 5, 6, 7, 8) at 2.54 mm pitch, 1.1 mm drill, no
  case or stand-off pads. Electrically right for RS12 and for TMR 9WI/12WI (pad 5 unused); the case-pin holes must be added.
- `Converter_DCDC_TRACO_THN20-xxxxUIR_THT` / `THN10-xxxxUIR` — 1"×1" but a **7-pad** pattern (4 + 3). Not usable for the
  6-pin THL/THN 15.
- `Converter_DCDC_XP_POWER_JTDxxxxxxx_THT` exists but that part is 1.6"×1".

A 6-pin 1"×1" footprint has to be drawn from the THL 15WI datasheet p4.

## 5. Manufacturer input-filter recommendations

| Part | Class A | Class B | Source |
|---|---|---|---|
| THL 15-24xxWI | Conducted: none needed (internal). Radiated: L1 = 0.4 mH CM choke Würth 7448014501, C1/C2 = 4.7 µF 50 V 1210 X7R, C3/C4 = 330 pF 2 kV 1206 (Y-caps across the barrier) | L1 = 0.5 mH CM choke Würth 7448013501, C1/C2 = 4.7 µF 50 V 1210, C3/C4 = 330 pF 2 kV 1206 | `traco-thl15wi-emc.pdf` p1–2 |
| THN 15-24xxWI | C1 = C2 = 6.8 µF 50 V 1812, C3 = C4 = 470 pF 2 kV 1808 (no inductor) | same plus L1 = 325 µH CM choke TCK-050 | `traco-thn15wi-emc.pdf` p1–2 |
| THN 15-24xxN | none needed | C1 = 4.7 µF 50 V 1206, L1 = 1.1 µH TCK-078, C5/C6 = 680 pF 3 kV 1808 | `traco-thn15n-emc.pdf` p1 |
| TMR 12-241xWI | C1 = 4.7 µF 50 V 1210, L1 = 10 µH TCK-172, barrier caps 220–680 pF 3 kV 1808 (table columns merged in extraction — read p1 before copying values) | C1/C2 = 10 µF 50 V 1210, L1 = 10 µH TCK-172, C4 = 2200 pF 3 kV, C5 = 470 pF 3 kV 1808 | `traco-tmr12wi-emc.pdf` p1–2 |
| TMR 9-241xWI | C1 = 10 µF 50 V 1210, L1 = 3.3 µH TCK-108, C3/C4 = 1000 pF 2 kV 1206 | C1–C3 = 10 µF 50 V 1210, L1 = 16.1 µH TCK-138, L2 = 10 µH 2.3 A TCK-116, C4/C5 = 220 pF 2 kV | `traco-tmr9wi-emc.pdf` p1–2 |
| RS12-2412SZ | C2 = 10 µF, L1 = 18 µH (RLS-186), C3/C4 = 1 nF | C1 = C2 = 10 µF, L1 = 18 µH, CMC1 = 11 µH, C3/C4 = 2.2 nF | `recom-rs12.pdf` p7 |
| REC10K-2412SAW/H2 | not given | C1–C3 = 10 µF, L1 = 33 µH, CMC1 = 5 µH, C4/C5 = 4.7 nF | `recom-rec10k-aw.pdf` p8 |
| REC20K-2412SZ | C1 = 150 µF, L1 = 22 µH, C2 = 10 µF, C3 = 47 µF, C4/C5 = 4.7 nF | adds CMC1 = 120 µH | `recom-rec20k-z.pdf` p8 |

Observation: no manufacturer asks for more than 0.5 mH of common-mode inductance, and the differential inductors are
1–33 µH. The old 1 mH / 17.8 mm through-hole choke is larger than any of these recommendations.

## 6. Small SMD common-mode chokes for ≤0.5 A at 24 V

Input current for sizing `[calc]`: worst case 0.63 A × 12 V / 0.87 / 21.5 V = 0.40 A; at the fuse's 1.10 A limit, 0.71 A.

| Part | L / Z | Rated current, DCR | Size | LCSC no. | Stock | Source |
|---|---|---|---|---|---|---|
| **Bourns SRF0905-102Y** | 1 mH ±50 % (100 kHz); ≥1.5 kΩ over 1–15 MHz | 0.8 A, 0.31 Ω max per winding, 80 VDC | 9.2 × 6.0 × 5.0 mm | C2651138 | 1,822 (JLC catalogue), $1.43 | `bourns-srf0905.pdf` p1; jlcsearch `[web]` |
| Bourns SRF0905-501Y (same pads) | 500 µH; ≥1 kΩ over 1–20 MHz | 1.0 A, 0.15 Ω | 9.2 × 6.0 × 5.0 mm | C2651139 | 1,625, $1.04 | same |
| Bourns SRF0905-471Y (same pads) | 470 µH; ≥1 kΩ over 2–20 MHz | 1.1 A, 0.14 Ω | same | C2651142 | 1,598, $1.12 | same |
| **TDK ACM4520-142-2P-T000** | 1.4 kΩ @ 100 MHz (inductance not listed) | 1.7 A, 80 mΩ, 50 V | 4.7 × 4.5 mm | C76579 | 14,857, $0.73 | jlcsearch listing `[web]`; TDK datasheet BLOCKED |
| **Würth WE-SL2 744227S** | 51 µH @ 1 kHz; 5.5 kΩ @ 30 MHz | 1.0 A, 160 mΩ | 9.2 × 6.0 mm (same pads as SRF0905 `[from memory]`) | C2651119 | 2,391, $1.93 | jlcsearch listing `[web]`; Würth datasheet BLOCKED |

- The direct replacement for the old 1 mH choke is **SRF0905-102Y**: same inductance, 0.8 A against 0.40 A worst case
  (0.71 A at fuse limit), about one sixth the footprint. It adds 2 × 0.31 Ω = 0.62 Ω in series, about 0.25 V at 0.40 A `[calc]`.
  The 470/500 µH versions halve that and match what Traco asks for (0.4–0.5 mH for THL 15WI class A/B).
- ACM4520 is the smallest and best stocked, but it is a 100 MHz part: little impedance at the 330–460 kHz fundamental
  and its first harmonics. Good for the radiated band, not a substitute for the 1 mH part on conducted noise.
- WE-CNSW (0805/1206 signal-line) was not pursued: 0.2–0.4 A class `[from memory]`, too small for 0.71 A.
- Würth WE-SL2 values with higher inductance (744222–744229) returned nothing in the JLC catalogue search.
- Stock figures in this section are from the JLCPCB catalogue mirror, not LCSC's storefront.

## 7. Datasheets banked in `/tmp/parts/ds/` and gaps

Relied on (SHA-256 prefix, source URL):

| File | SHA-256 (first 16) | URL |
|---|---|---|
| traco-thl15wi.pdf | 568326196a7006ce | https://www.tracopower.com/sites/default/files/products/datasheets/thl15wi_datasheet.pdf |
| traco-thl15wi-emc.pdf | 8feea7daae03a789 | https://www.tracopower.com/sites/default/files/products/application_notes/thl15wi_emc_consideration.pdf |
| traco-thl15wi-curves.pdf | 067fce6e6c1e2c12 | …/application_notes/thl15wi_characteristic_curves.pdf |
| traco-thn15wi.pdf | 8cf3bf61b3a98ffd | …/datasheets/thn15wi_datasheet.pdf |
| traco-thn15wi-emc.pdf | 4628f783a8b6b60b | …/application_notes/thn15wi_emc_consideration.pdf |
| traco-thn15n.pdf | 66010b115e0e394b | …/datasheets/thn15n_datasheet.pdf |
| traco-thn15n-emc.pdf | 8e3e1b00355430ac | …/application_notes/thn15n_emc_consideration.pdf |
| traco-thn20wi.pdf | 665f12b433efda08 | …/datasheets/thn20wi_datasheet.pdf |
| traco-tmr12wi.pdf | e47900d124081bb8 | …/datasheets/tmr12wi_datasheet.pdf |
| traco-tmr12wi-emc.pdf | 727ca7fc831de61f | …/application_notes/tmr12wi_emc_consideration.pdf |
| traco-tmr12wi-curves.pdf | ed055fdf9db063cf | …/application_notes/tmr12wi_characteristic_curves.pdf (13 MB) |
| traco-tmr9wi.pdf | 8cd9f9c19fcf2d44 | …/datasheets/tmr9wi_datasheet.pdf |
| traco-tmr9wi-emc.pdf | 9c022309b4d019d3 | …/application_notes/tmr9wi_emc_consideration.pdf |
| traco-tmr9wi-curves.pdf | a5bb320500af4888 | …/application_notes/tmr9wi_characteristic_curves.pdf |
| recom-rs12.pdf | dea115a72cb3b9de | https://recom-power.com/pdf/Econoline/RS12.pdf |
| recom-rec10k-aw.pdf | 5d9d570b81faed13 | https://recom-power.com/pdf/Econoline/REC10K-AW.pdf |
| recom-rec20k-z.pdf | 79d4aa4416cbd9f5 | https://recom-power.com/pdf/Econoline/REC20K-Z.pdf |
| recom-rpa20-aw.pdf | f077632fc1e5deea | https://recom-power.com/pdf/Powerline_DC-DC/RPA20-AW.pdf (outgoing part, baseline) |
| recom-rp15-aw.pdf, recom-rp10-aw.pdf, recom-rp12-aw.pdf, recom-rp08-aw.pdf, recom-rp15-fw.pdf, recom-rs6.pdf | c851c427…, 75a6dd0b…, 28217363…, bb3b01b9…, de21bd99…, 1e651675… | https://recom-power.com/pdf/Powerline_DC-DC/<name>.pdf, …/Econoline/RS6.pdf |
| meanwell-skmw15.pdf | b801b9e28facff0f | https://www.meanwell.com/upload/pdf/SKMW15/SKMW15,DKMW15-spec.pdf |
| meanwell-spbw06.pdf, meanwell-skmw20.pdf, meanwell-skm15.pdf | a46ba86b…, 34570b6c…, 1be8f857… | https://www.meanwell.com/upload/pdf/<series>/… |
| mornsun-urb_s-10wr3.pdf | f7f29ee34300df53 | https://www.mornsun-power.com/public/uploads/pdf/URB_S-10WR3.pdf |
| mornsun-urb_ymd-10wr3-official.pdf | 93b71754927db64a | https://www.mornsun-power.com/public/uploads/pdf/URB_YMD-10WR3.pdf |
| mornsun-urb_ymd-15wr3.pdf | a1d5c4cc32bce8f7 | https://www.mornsun-power.com/public/uploads/pdf/URB_YMD-15WR3.pdf |
| xp-jtd15.pdf | cb2b6478e871f305 | https://www.xppower.com/portals/0/pdfs/SF_JTD15.pdf |
| bourns-srf0905.pdf | 4a9d164841d5aaec | https://www.bourns.com/docs/product-datasheets/srf0905.pdf |
| traco-ten8wi / ten10 / ten12wi / thl10wi / thm10wi / thn10wir / tmr6wi .pdf | (in directory) | …/datasheets/<series>_datasheet.pdf — read only to reject |

`mornsun-urb_ymd-10wr3.pdf` (e61a57ca…) is a third-party copy from mantech.co.za; the `-official` file supersedes it.

**BLOCKED — not obtained, nothing fabricated:**

| What | URL tried | Result |
|---|---|---|
| TDK ACM4520 datasheet | https://product.tdk.com/system/files/dam/doc/product/emc/emc/cmf_cmc/catalog/cmf_commercial_power_acm4520_en.pdf | Access Denied (also ACM7060 equivalent, and https://www.lcsc.com/datasheet/C76579.pdf returned HTML) |
| Würth WE-SL2 744227 / 744227S datasheet | https://www.we-online.com/components/products/datasheet/744227.pdf, …/744227S.pdf, https://www.we-online.com/catalog/datasheet/744227.pdf | Access Denied |
| CUI/Bel PYBE15, PQMC3 | https://www.cui.com/product/resource/pybe15.pdf, https://www.belfuse.com/resources/datasheets/cui/pybe15.pdf, …/pqmc3.pdf | HTML page, no PDF |
| XP JTE10 | https://www.xppower.com/portals/0/pdfs/SF_JTE10.pdf | HTML page |
| Mean Well SPB09, SKMW10 | https://www.meanwell.com/upload/pdf/SPB09/SPB09,DPB09-spec.pdf (and SKMW10 equivalent) | 404 |
| RECOM REC15K | https://recom-power.com/pdf/Econoline/REC15K-AW.pdf, …/REC15K.pdf | 404 page — series name was a guess |
| Mouser stock, all parts | https://www.mouser.com/c/?q=<MPN> and regional domains | 403 / 503 bot wall |
| LCSC storefront search | https://wmsc.lcsc.com/ftps/wm/search/global?keyword=<MPN> | Access Denied |
| Octopart | https://octopart.com/search?q=<MPN> | 403 |

## 8. Things I did not verify

- The premise that RPA20-2412SAW is end-of-life. Its datasheet is still served (rev 10/2026) and DigiKey still shows a
  price ($53.19); the fetched DigiKey page did not show a status field. I took EOL as given.
- OCP **mode** (hiccup vs constant-current vs foldback) for any Traco part or RS12: their datasheets say only
  "continuous, automatic recovery". This decides how the converter behaves while the 540 µF bank charges; measure it.
- OCP minimum for TMR 12WI, TMR 9WI, RS12, REC10K, REC20K: not published.
- Efficiency at 30–50 % load for THN 15WI, THN 15N, RS12, REC10K, REC20K: curves exist in the banked files but I did
  not read them.
- Pad coordinates of REC10K / REC20K / Mornsun YMD against the Traco 1"×1" grid.
- Traco TMR 12WI class A filter table: column alignment was lost in text extraction; values quoted for class B are
  unambiguous, class A needs a look at the PDF.
- Whether Mouser has TMR 12-2412WI on the shelf. If it does, the availability objection to the SIP-8 route weakens.
