# P3 — 12 V umbilical eFuse / protected load switch (replacement for LT1641-1 + FET + Rsense)

Date of research: 2026-12-22. Provenance tags: `[ds:<file> pN]` = read from the banked PDF in
`/tmp/parts/ds/`, page N; `[jlc]` = JLCPCB parts-library API queried today (same C-numbers and
stock pool as LCSC for assembly; prices are the JLC assembly-library price at qty 10–29, USD);
`[dk]` = digikey.com search page fetched today; `[calc]` = arithmetic shown; `[plot]` = read off a
log-scale datasheet figure by eye (trust to a factor of ~2); `[from memory]` = not verified.

## 0. Answer in brief

| | First choice | Fallback | Timed-latch alternative |
|---|---|---|---|
| MPN | **TPS26600PWPR** (TI, HTSSOP-16) | **TPS259630DDAR** (TI, SO-8 PowerPAD) | TPS16413DRCR (TI, VSON-10 3x3) |
| LCSC / JLC | C544399, 6,308 pcs, $1.26 | C2155776, 3,803 pcs, $0.70 | C22434699, 891 pcs, $1.64 |
| Latch-off | MODE pin = 402 kΩ to RTN | "0" suffix = latch | "3" suffix = latch |
| I-limit at ~0.9 A | 0.857 / 0.902 / 0.947 A | 0.846 / 0.897 / 0.938 A | 0.83 / 0.895 / 0.94 A |
| What ends an overload | thermal shutdown only | thermal shutdown only | timer (2 x t_IDLY) or thermal |
| LED "delivering" | FLT doubles as PGOOD: yes | no — hang LED on OUT | FLT: fault only; LED on OUT |
| Accurate UVLO | yes (1.19 V / 1.10 V) | yes (1.20 V / 1.10 V) | **no** (EN 0.59–1.2 V) |
| Abs max | 62 V | 21 V | 42 V |

The old LT1641-1 circuit gave 0.78 / 0.94 / 1.10 A (±17 %); all three are about ±5–7 %.

One behavioural difference from the LT1641-1 that must be a conscious decision: **TPS26600 and
TPS259630 have no fault timer.** They limit current indefinitely and latch off only when the die
reaches ~157 °C. A dead short latches in tens to hundreds of ms; a *mild* overload (output sagging
less than ~3 V) is limited forever and never latches. TPS26600 at least reports it (FLT low after
875 µs, so the LED goes out). If "limit, then always latch within a fixed time" is a hard
requirement, the parts that do that are TPS16413 (adjustable) and TPS26620/TPS26624 (fixed 512 ms,
but limit tops out at 0.88 A and R_ON is ~0.48 Ω) — see §3.

## 1. Stock and lifecycle snapshot (2026-12-22)

| MPN | Package | JLC/LCSC C# | JLC stock | $ @10 | DigiKey | Status |
|---|---|---|---|---|---|---|
| TPS26600PWPR | HTSSOP-16 | C544399 | 6,308 | 1.262 | PWPR: 0 in stock, 2,000 due 30-Dec-2026; **PWPT: 3,999** ($3.66 @10) | Active, 26 wk std lead |
| TPS26600RHFR | VQFN-24 | C2155767 | 993 | 2.82 | not checked | — |
| TPS26601PWPR (CB+latch) | HTSSOP-16 | C9900341404 placeholder | 0 | — | "no results" | — |
| TPS259630DDAR | SO-8 PowerPAD | C2155776 | 3,803 | 0.704 | DDAR: 0 in stock ($0.77 @10); **DDAT: 40,270** ($0.87 @10) | Active, 26 wk |
| TPS259620DDAR (latch, OV clamp) | SO-8 PowerPAD | C2155773 | 169 | 0.77 | not checked | — |
| TPS259631DDAR (auto-retry) | SO-8 PowerPAD | C2155778 | 2,217 | 0.70 | not checked | — |
| TPS16413DRCR (I-limit, latch) | VSON-10 | C22434699 | 891 | 1.64 | 3,374 ($1.93 @10) | Active, 26 wk |
| TPS16417DRCR (latch, no IN-OUT short det.) | VSON-10 | C35818048 | 39 | 4.08 | not checked | — |
| TPS16416DRCR / TPS16412DRCR (auto-retry) | VSON-10 | C22433503 / C7471768 | 6,529 / 3,921 | 1.24 / 1.94 | not checked | — |
| TPS26624DRCR (latch) | SON-10 | C1879891 | 980 | 3.66 | 3,903 ($2.28 @10) | Active, 26 wk |
| TPS26620DRCR (latch) | SON-10 | C1848361 | 49 | 2.79 | not checked | — |
| TPS26625DRCR / TPS26621DRCR (auto-retry) | SON-10 | C2862873 / C1848341 | 7,670 / 2,963 | 1.70 / 1.09 | not checked | — |
| TPS259474LRPWR (CB, latch) | VQFN-10 2x2 | C2864845 | 4,874 | 1.16 | not checked | — |
| TPS259470LRPWR (I-limit, latch) | VQFN-10 2x2 | C3662793 | 1 | 11.58 | not checked | — |
| TPS2421-1DDAR | SO-8 PowerPAD | C202227 | 42 | 1.92 | not checked | — |
| STEF12PUR / STEF12SGR | DFN-10 / TSOT-8 | C2155726 / C5199070 | 0 / 0 | — | not checked | — |
| STEF01FTR | HTSSOP-14 | C2155721 | 211 | 2.67 | not checked | — |
| NIS5132MN1TXG (latch) | DFN-10 | C260429 | 11 | 0.77 | not checked | datasheet banner reads "Active, Not Rec…" |
| MAX17608ATC+T | TDFN-12 | C2155884 | 68 | 3.94 | not checked | — |
| MAX17523ATE+ | TQFN-16 | C1574927 | 0 | — | not checked | — |
| MP5016HGQH-Z | QFN-10 1.5x2 | C3037612 | 547 | 1.29 | not checked | — |
| RT1720GF | MSOP-10 | C147997 | 2,791 | 1.08 | not checked | — |
| LT1641-1 (the part being replaced) | SO-8 | C664552 etc. | ≤10 | 8–12 | — | confirms the availability problem |

Sources: `[jlc]` POST `https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList`
(keyword = MPN family); `[dk]` `https://www.digikey.com/en/products/result?keywords=<MPN>`.
All TI parts above are in the JLC "expand" (extended) library, none is a basic part.
TI product page `https://www.ti.com/product/TPS2596` shows ACTIVE.

## 2. Serious candidates — datasheet figures

### 2.1 Comparison table

| | TPS26600 | TPS259630 | TPS16413 | TPS26624 / TPS26620 | TPS259470L / 474L |
|---|---|---|---|---|---|
| Datasheet (banked) | `tps2660.pdf` SLVSDG2G | `tps2596.pdf` SLVSET8A | `tps1641.pdf` SLVSGF4C | `tps2662.pdf` SLVSDT4F | `tps25947.pdf` SLVSFC9C |
| Latch-off selection | MODE = 402 kΩ to RTN: current limit + latch (p8, p22, p27). TPS26601 + MODE open = 4 ms circuit breaker + latch | TPS2596x**0** = latch, x1 = auto-retry (p3) | TPS1641**3**/**7** = latch, 2/6 = auto-retry (p4) | 2662**0/2/4** latch, 1/3/5 auto-retry (p4) | suffix **L** latch, **A** retry (p4) |
| V_IN operating / abs max | 4.2–60 V / 62 V, −60 V reverse (p1, p6) | 2.7–19 V / 21 V (22 V at 25 °C) (p5) | 2.7–40 V / 42 V; OUT −1 V (p6) | 4.5–57 V / 62 V (p5) | 2.7–23 V / 28 V (p1, p7) |
| R_DS(on) | 150 mΩ typ, 250 max over temp, back-to-back FETs (p8) | 89 mΩ typ, 131 max (p7) | 153 mΩ typ, 260 max (p8) | **478 mΩ typ**, 800 max (p7) | 28 mΩ typ |
| I-limit range | 0.1–2.23 A | 0.125–2 A | 0.03–1.8 A | 0.025–**0.88 A** (R_ILIM ≥ 7.5 kΩ) | 0.5–5.5 A |
| Set formula | I_OL = 12 / R_ILIM[kΩ] (p22) | R_ILM[Ω] = 903 / (I_LIM − 0.0112) (p22, p28) | I_LIM = 0.984 A × 10 kΩ / R_ILIM (p17) | I_OL = 6.636 / R_ILIM[kΩ] (p21) | — |
| Tested accuracy near 0.9 A | R = 12 kΩ: 0.95 / 1.00 / 1.05 A, −40…125 °C (p7) | R = 909 Ω: 0.949 / 1.005 / 1.051 A, −40…125 °C (p6) | R = 10 kΩ: 0.918 / 0.987 / 1.035 A, −40…85 °C (p8) | R = 7.5 kΩ: 0.83 / 0.88 / 0.91 A (p7) | R = 3.32 kΩ: 0.850 / 1.007 / 1.150 A (p9) |
| Overload behaviour | Regulates at I_OL; FLT low after 875 µs; no timer; off at T_J = 157 °C; latched until SHDN toggled or V_IN < POR (3.7 V) (p22) | Regulates at I_LIM; FLT **not** asserted in limit; off at 157 °C; latched until EN < V_SD (0.53–1.05 V) or V_IN < 2.42 V (p22–25) | Passes up to I_OCP for t_IDLY (6.5 ms per 12 nF), then limits to I_LIM for max 2 × t_IDLY, then off + latch; FLT low after timeout; reset needs EN low > 24 ms (p9, p17–22) | Regulates at I_OL for max t_CL = 512 ms (+ dVdT term), then off + latch; reset by SHDN **or UVLO** or V_IN (p8, p21) | 470x: limit then thermal; 474x: no limiting, ITIMER then breaker opens |
| Fast trip | 1.87 × I_OL + 0.015 A, 250 ns; FET held off a few µs then restarts into current limit (p8, p9, p23) | fast clamp at 1.5 × I_LIM, t_SC 5 µs typ; FET is not turned off, it regulates down (p8, p23) | fast trip 1.9 × I_OCP, 5.65 µs; hard SCP 6.7 A, 280 ns; text says "turns off the FET", recovery not described (p8, p9, p20) | fixed 1.6 A, ~1.5 µs (p7–8) | 3 × I_LIM scalable + 22 A fixed, 500 ns (p9) |
| Soft start | t_dVdT = 8 × 10³ × V_IN × C_dVdT (p21); I = 4.7 µA, gain 24.6 (p7) | C_dVdt[pF] = 42000 / SR[mV/µs] (p22); I = 2.11 µA, gain 20.93 (p7) | SR = 2 µA × 50 / C_dVdT (p8, p16–17) | t_dVdT = 20.5 × 10³ × V_IN × C_dVdT (p20) | dVdt pin |
| EN / UVLO | UVLO pin 1.19 V rise (1.175–1.225), 1.10 V fall (1.08–1.125), pin rated 62 V; UVLO pin < 0.2 V selects internal 14.9 V threshold. Separate SHDN pin (int. pull-up, falling thr. 0.55–0.94 V) (p7) | EN/UVLO 1.20 V rise (1.18–1.22), 1.10 V fall (1.08–1.13); pin abs max 7 V, recommended ≤ 6 V (p5, p7) | EN/SHDN logic only: rise ≤ 1.2 V, fall ≥ 0.59 V, int. pull-up to ~4.9 V, max 5.5 V (p6–7) | UVLO 1.20 / 1.10 V; SHDN pin (p6) | 1.20 / 1.09 V |
| OVP | adjustable OVP cut-off (1.19 V), OVP pin to RTN = internal 32.6 V (p7) | adjustable OVLO 1.20 V, 1.3 µs; pin must not float, recommended 0.5–2 V (p5, p7) | OVP comparator 1.53 V (p7) | adjustable OVP | OVLO or OV clamp |
| PG / FLT | FLT open-drain active-low, 62 V rated, 85 Ω, ≤ 10 mA. Internal PGOOD is OR'd into FLT: low during ramp until FET fully enhanced, low in UVLO / OVP / overload / reverse current / TSD / shutdown (p8, p24) | FLT open-drain active-low, **7 V max**, asserts only on TSD, OVLO, ILM short (Table 3, p25). No PG | FLT open-drain, 67 V rated, keep < 3 mA; low on OVP, TSD, after limit timeout, IN-OUT short (p21–22). No PG | FLT with PGOOD OR'd in, same scheme as TPS2660 (p22) | 470x: FLT; 472x/474x: PG + PGTH |
| Reverse current | blocked (back-to-back FETs; off at V_IN − V_OUT < −10 mV, on again at +96 mV) (p8) | not blocked | not blocked | blocked | blocked |
| θ_JA | 38.6 °C/W (p6) | 52.7 °C/W pad soldered (p6) | 43.7 °C/W (p7) | — | — |
| Package | HTSSOP-16 PowerPAD (also VQFN-24) | SO-8 PowerPAD (DDA) | VSON-10 3x3 (DRC) | VSON-10 3x3 (DRC) | VQFN-HR 2x2 |

### 2.2 Guaranteed current limit at the 0.9 A setting

No datasheet tests exactly 0.9 A; these scale the nearest tested row by the same percentage `[calc]`.
Add ±1 % for the setting resistor.

| Part | R set | min | typ | max | basis |
|---|---|---|---|---|---|
| LT1641-1 + Rsense (old) | — | 0.78 | 0.94 | 1.10 | as given in the brief |
| TPS26600 | 13.3 kΩ | 0.857 | 0.902 | 0.947 | 12/13.3 = 0.902; ±5 % row at 12 kΩ |
| TPS259630 | 1.02 kΩ | 0.846 | 0.897 | 0.938 | 903/1020 + 0.0112 = 0.897; −5.6/+4.6 % row at 909 Ω. Datasheet also quotes ±10.4 % across the whole range, i.e. 0.80–0.99 A as the pessimistic bound |
| TPS16413 | 11.0 kΩ | 0.83 | 0.895 | 0.94 | 9.84/11.0 = 0.895; −7/+4.9 % row at 10 kΩ, −40…85 °C only |
| TPS26624 | 7.5 kΩ | 0.83 | 0.88 | 0.91 | tested row, this is the device maximum |

### 2.3 Rejected, one line each

- **TPS25947xx** — ±15 % at 1 A (0.850/1.007/1.150, p9), worse than the others; the latch + active-limit variant (470L) has 1 pc at JLC; the stocked latch variant (474L) is a circuit breaker that does not limit, so a re-plug into 540 µF trips it.
- **TPS25940, TPS1663x, TPS2663x** — minimum limit 0.6 A at ±7–8 % (TPS1663 p8: 0.54/0.6/0.66 at 30 kΩ), so 0.9 A is near the bottom of range; JLC stock 0–60 for TPS16630, 1–59 for non-automotive TPS25940.
- **TPS2420 / TPS2421-1** — the functional twin of LT1641-1 (fault timer + latch + PG), but fault current minimum is 1 A at 0.8–1.2 A and the hard limit is 1.1–2.4 A (`tps2421-1.pdf` EC table); 42–57 pcs at JLC.
- **TPS24750** — 12 A class, 7 x 3.5 mm QFN, 59 pcs. Wrong scale.
- **TPS2640x** — same core as TPS2660 at 42 V; TPS26400RHFR is $28 at JLC, PWPR 0 stock. No reason to prefer it.
- **TPS2595xx** — 0.5–4 A, 18 V max / 20 V abs; less accurate at 1 A than TPS2596 and less headroom. TPS259570DSGR (4,023 pcs) is a possible emergency substitute only.
- **STEF12** — R_LIM = 95 / I, limit specified only at 4.4 A with ±25 % (`stef12.pdf` p5); zero JLC stock.
- **STEF01** — 8–48 V, PG, latch/retry pin, but limit specified at 4 A ±20 % with foldback (`stef01.pdf`); 211 pcs.
- **NIS5132 / NIS5112** — datasheet front page carries an "Active, Not Rec…" banner (`nis5132.pdf` p1); limit 2.75/3.44/4.25 A at the tested point; 11–101 pcs.
- **MAX17608 / MAX17523 / MAX14571** — functionally good `[from memory]` (1 A class, selectable latch/retry/continuous), but 68 / 0 pcs at JLC. Datasheets **BLOCKED**: `https://www.analog.com/media/en/technical-documentation/data-sheets/MAX17608-MAX17610.pdf` and `.../MAX17523.pdf` returned no connection through the proxy (curl exit, HTTP 000). Nothing in this report relies on them.
- **RT1720** — Richtek product page says external N-MOSFET controller with auto-retry, i.e. not an integrated switch and not latching (`https://www.richtek.com/Products/Protection%20IC/Hot%20Swap%20Controller/RT1720`). Datasheet PDF **BLOCKED** (`https://www.richtek.com/assets/product_file/RT1720/DS1720-02.pdf` returns HTML).
- **MP5016** — 547 pcs of one variant, 1.5 x 2 mm QFN; datasheet **BLOCKED** (`https://www.monolithicpower.com/en/documentview/productdocument/index/version/2/document_type/Datasheet/lang/en/sku/MP5016/` returns HTML). Not evaluated.
- **LTC4365, AP22653, SY628x** — not evaluated in depth: LTC4365 is a UV/OV/reverse controller with no current limit, and the other two are 5 V USB-class switches `[from memory]`.

## 3. Recommendation

### First choice: TPS26600PWPR, MODE = 402 kΩ (current limit + thermal latch)

Why: best stocked at JLC of the latch-capable parts; 62 V rating makes cable kick and ESD a
non-issue; 250 ns fast trip that then restarts into current limit is exactly the wanted hot-plug
behaviour; FLT is a combined fault/power-good so the panel LED can mean "delivering"; UVLO pin is
accurate and survives 60 V. Costs: HTSSOP-16 instead of SO-8, 150 mΩ (54 mV at 0.36 A, 95 mV at
0.63 A `[calc]`), and no fault timer.

Component values `[calc]` from `tps2660.pdf`:

| Function | Value | Result |
|---|---|---|
| R_ILIM (ILIM → RTN) | 13.3 kΩ 1 % | 0.902 A typ, 0.857–0.947 A; fast trip 1.87 × 0.902 + 0.015 = 1.70 A |
| C_dVdT (dVdT → RTN) | 560 nF X7R | 8e3 × 12 × 560e-9 = 53.8 ms (470 nF → 45 ms). Inrush into 540 µF = 540e-6 × 12 / 0.0538 = 0.12 A |
| UVLO divider | 154 kΩ (IN → UVLO), 20.0 kΩ (UVLO → RTN) | on 1.19 × 8.70 = 10.35 V (10.2–10.7), off 1.10 × 8.70 = 9.57 V (9.4–9.8). 150 kΩ instead gives 10.12 / 9.35 V |
| MODE | 402 kΩ to RTN | current limiting with latch-off |
| OVP | tie to RTN | internal 32.6 V cut-off (inactive at 12 V). Or make the divider three resistors for ~15 V |
| Toggle → SHDN | toggle in series with 47 kΩ from IN to SHDN, 22 kΩ SHDN → RTN | closed: 12 × 22/69 = 3.8 V = run. Open: 22 kΩ × 10 µA pull-up = 0.22 V < 0.55 V = shutdown, **and this is what resets the latch** |
| LED | OUT → 4.7 kΩ → LED → GND, with FLT tied to the LED anode | FLT low (≤ 160 Ω) shunts the LED to ~0.4 V. Lit only when OUT is up and no fault. FLT sinks 2.5 mA (limit 10 mA) |
| C_IN | 10 µF 25 V X7R + 100 nF at the pins | supplies the sub-µs fast-trip peak so the brick never sees it |
| C_OUT | 1 µF to 4.7 µF 25 V X7R at the pin | datasheet test condition is 1 µF |
| Output clamp | Schottky OUT → RTN, cathode to OUT: SS14 (C2480, JLC basic) or B5819W (C8598, basic) | OUT abs min is −0.3 V; datasheet §11.1 (p38) asks for it |
| TVS | optional. SMAJ15A (C113958, 81k pcs) at the cable jack for ESD | not needed for the 62 V device rating itself |
| RTN | tie to GND | reverse-polarity feature unused |
| IMON | leave open, or resistor to RTN as a test point | — |

**The toggle cannot go in the UVLO divider on this part.** The datasheet lists only two latch
resets: SHDN toggled, or V_IN below POR (p22). Pulling UVLO low turns the output off but is not
listed as clearing a latched fault. Hence the SHDN divider above, which keeps the requested sense
(switch open = OFF) and costs two resistors. The UVLO divider stays permanently on V_IN.

### Fallback: TPS259630DDAR (latch-off, adjustable OVLO)

Why: cheapest, SO-8 with pad, 40k at DigiKey, tightest tested limit, and the toggle works in the
divider top leg exactly as specified (EN at 0 V is below V_SD, which is the documented latch
reset, p25). Costs: 21 V abs max so the input TVS is not optional; FLT says nothing during current
limiting and is a 7 V pin; no power-good, so **the LED simply hangs on OUT**; short-circuit
response is a 5 µs clamp rather than a 250 ns trip.

| Function | Value | Result |
|---|---|---|
| R_ILM | 1.02 kΩ 1 % | 0.897 A typ (1.00 kΩ → 0.914 A) |
| C_dVdt | 180 nF, ≥ 6.3 V | SR = 42000 / 180000 = 0.233 mV/µs → 12 V in 51 ms. The datasheet only tabulates up to 3.3 nF and its example uses 22 nF; 180 nF is an extrapolation of the same formula — check on the bench |
| Divider with toggle in top leg | IN → toggle → 221 kΩ → EN/UVLO → 9.31 kΩ → OVLO → 20.0 kΩ → GND | UVLO on 1.2 × 250.3/29.31 = 10.25 V, off 9.39 V; OVLO 1.2 × 250.3/20 = 15.0 V; EN at 12.6 V = 1.48 V (limit 6 V); OVLO pin at 12 V = 0.96 V. Toggle open → EN = 0 V → off and latch cleared |
| FLT | leave open (or pull up to ≤ 6 V) | only reports thermal shutdown / OVLO |
| LED | OUT → resistor → LED → GND | — |
| C_IN | 10 µF 25 V + 100 nF | — |
| Input TVS | SMBJ13A (C353394) or SMAJ13A, IN → GND | 13 V stand-off is above the 12.6 V rail maximum; keeps IN under 21 V |
| C_OUT + Schottky | 1–4.7 µF + SS14 OUT → GND | datasheet layout section (p36) recommends the Schottky for inductive loads |

The requested 10.2 V on / 9.6 V off pair cannot both be met with a plain divider on either part:
the comparator's own ratio is 1.10/1.20 (0.917) or 1.10/1.19 (0.924), the request is 0.941. The
values above put "on" near 10.2–10.35 V and let "off" fall at 9.4–9.6 V.

### If a fixed-time latch is required: TPS16413DRCR

R_ILIM 11.0 kΩ (0.895 A); R_IOCP 13.7 kΩ (2.25 × 7.32 / 13.7 = 1.20 A, fast trip 2.3 A);
C_IDLY 22 nF (11.9 ms blanking, then up to 24 ms at I_LIM, then latch — a discharged 540 µF takes
7.2 ms at 0.9 A); C_dVdT 390 nF (2 µA × 50 / 390 nF = 256 V/s → 47 ms). Toggle from EN/SHDN to GND
(closed = OFF, internal pull-up; must stay low > 24 ms to reset). Gives up: accurate UVLO, deep JLC
stock of the latch variant (891), and the datasheet does not say whether the device restarts into
current limit after a fast trip — that decides whether a re-plug latches it, and needs a bench test
or a TI E2E answer before committing.

## 4. Hot-plug of a discharged 540 µF, and the brick interaction

Numbers `[calc]` unless tagged.

- **Energy.** Charging C through a current limiter dissipates ½CV² in the switch regardless of the
  limit: 0.5 × 540e-6 × 12² = 39 mJ. At 0.9 A it takes 540e-6 × 12 / 0.9 = 7.2 ms; the dissipation
  starts at 10.8 W and falls linearly, 5.4 W average.
- **TPS259630** thermal-shutdown time `[plot, tps2596.pdf Fig 55 p30]`: at ~10.8 W about 15 ms at
  27 °C ambient, about 6 ms at 85 °C, about 200 ms at −40 °C. At 5.4 W: over 1 s at 27 °C, roughly
  100–200 ms at 85 °C. So the 7.2 ms re-plug event passes with more than 10× margin, and a dead
  short at room temperature is limited for ~15 ms and then latches.
- **TPS26600** `[plot, tps2660.pdf Fig 55 p32]`: at ~10 W roughly 100–300 ms at 25 °C and a few
  tens of ms at 85 °C. Re-plug passes easily; a dead short latches in a fraction of a second. FLT
  drops within 875 µs either way, so the LED blinks off for ~7 ms on a re-plug.
- **Both parts shut themselves off; neither relies on the brick.** Thermal shutdown is the
  device's own SOA protection, which is why TI specifies time-to-TSD curves instead of an SOA.
- **Mild overloads do not latch.** Steady-state dissipation needed to reach 157 °C from 25 °C is
  (157 − 25) / 38.6 = 3.4 W for TPS26600 and 132 / 52.7 = 2.5 W for TPS259630, i.e. the output has
  to sag about 3.8 V or 2.8 V at 0.9 A. Below that the part sits in limit indefinitely, hot but
  within rating. Board copper area moves these figures.
- **Brick hiccup.** The maximum limit (0.947 A / 0.938 A, plus 1 % resistor) is below the rating of
  even the 1.0 A brick, so the brick's hiccup OCP should never be the thing that responds —
  provided the instrument is the only significant load on that rail. If other loads share the
  isolated 12 V, it is the sum that must stay under the brick's OCP. The sub-µs fast-trip peak is
  supplied by C_IN, not the brick.
- **The one interaction worth knowing:** if the brick ever does collapse the rail, V_IN falling
  below the eFuse POR (3.7 V for TPS26600, 2.42 V for TPS259630) clears a latched fault, and the
  eFuse restarts with a normal soft start when the rail returns above UVLO. A latched fault
  therefore survives a toggle-less brown-out only down to those voltages.
- **Normal start.** 0.12–0.13 A ramp current plus load; the far-end limiter's own 0.5 A inrush
  still fits under 0.86 A minimum limit. Start-up dissipation ½ × 12 × 0.13 = 0.8 W for 50 ms.
- **Cable kick.** 2 m of pair is of order 1–2 µH `[from memory]`; at the 1.7 A fast-trip level that
  is ½LI² ≈ 3 µJ, and into a 1 µF output capacitor it would swing ~2 V negative without a diode
  (I × √(L/C)). The Schottky from OUT to GND absorbs it. Unplugging under load stores well under
  1 µJ. The TPS2596 5 µs short response lets the cable current rise further before it clamps
  (bounded by 12 V over the loop resistance); it is "internally limited" per the datasheet but this
  is the item to scope on the bench if the fallback is used.

## 5. Datasheets banked in `/tmp/parts/ds/`

| File | Source URL | SHA-256 (first 16) |
|---|---|---|
| tps2660.pdf | https://www.ti.com/lit/ds/symlink/tps2660.pdf | b781cbce51984715 |
| tps2596.pdf | https://www.ti.com/lit/ds/symlink/tps2596.pdf | 66f6bae4494f7bfe |
| tps1641.pdf | https://www.ti.com/lit/ds/symlink/tps1641.pdf | 3791e8cc9ee557bb |
| tps2662.pdf | https://www.ti.com/lit/ds/symlink/tps2662.pdf | ff038eaa557fb618 |
| tps25947.pdf | https://www.ti.com/lit/ds/symlink/tps25947.pdf | 8f96de3899030916 |
| tps1663.pdf | https://www.ti.com/lit/ds/symlink/tps1663.pdf | 8f91a0db2daf2da3 |
| tps25940.pdf | https://www.ti.com/lit/ds/symlink/tps25940.pdf | 9db4dc76b1040251 |
| tps2420.pdf | https://www.ti.com/lit/ds/symlink/tps2420.pdf | dbacbdb302ab1525 |
| tps2421-1.pdf | https://www.ti.com/lit/ds/symlink/tps2421-1.pdf | ab2cf03f01620f54 |
| tps24750.pdf | https://www.ti.com/lit/ds/symlink/tps24750.pdf | 7b9513d1185c74c9 |
| stef12.pdf | https://www.st.com/resource/en/datasheet/stef12.pdf | a739297118866439 |
| stef01.pdf | https://www.st.com/resource/en/datasheet/stef01.pdf | 1da7a119390fae2a |
| nis5132.pdf | https://www.onsemi.com/pdf/datasheet/nis5132-d.pdf | a73482abc3145f7f |

Also downloaded but only skimmed: tps2640, tps2663, tps25982, tps25925, tps2597, tps25948,
tps25961, tps25981, tps2595, tps2553, tps2661 (same TI symlink URL pattern).
BLOCKED: MAX17608, MAX17523, MAX14571 (analog.com), RT1720 (richtek.com), MP5016
(monolithicpower.com), NIS5112 (onsemi.com returned HTML) — URLs in §2.3.

## 6. Open items

1. `tps2596.pdf` as served today is revision A (August 2019). Page numbers refer to that file.
2. Thermal-shutdown times are read off log plots by eye; treat as order-of-magnitude.
3. Limit accuracy at 0.9 A is scaled from the 1 A test rows, not a tested point.
4. TPS26600: the claim that UVLO does not reset the latch is from the two reset conditions the
   datasheet lists (p22); the sister part TPS2662 explicitly adds UVLO to its list (p21) and TPS2660
   does not. A bench check could show UVLO works too, but do not design on it.
5. TPS26600PWPR was out of stock at DigiKey today (PWPT, the small reel, had 3,999); JLC had 6,308.
6. DigiKey figures for TPS259630DDAR came from a search-result page that showed 0 in stock for the
   reel part and 40,270 for DDAT; the two are the same silicon in different reel sizes.
