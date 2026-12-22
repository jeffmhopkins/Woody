# P2 — DAC and analog signal-chain parts research

Research date: 2026-12-22. All stock and price figures were read on that date.

## How to read this report

Provenance tags on every figure:

| tag | meaning |
|---|---|
| `[ds p.N]` | read from the banked datasheet PDF in `/tmp/parts/ds/`, PDF page N (file named in §8) |
| `[lcsc]` | live LCSC product API `https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C-number>` — stock and USD price ladder |
| `[jlc]` | live JLCPCB parts-library API (`jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2`) — JLC assembly stock; every part below is "expand" (extended) library unless marked basic |
| `[dk]` | DigiKey product page `https://www.digikey.com/en/products/result?keywords=<MPN>` read through a page-to-text fetcher. DigiKey blocks direct download, so these are single-source and were not cross-checked against Mouser (Mouser returned 503/blocked) |
| `[calc]` | my arithmetic, shown |
| `[web-snippet]` | a search-engine summary of a page I could not open; weak |
| `[from memory]` | not verified today |

Prices are USD, quantity 10 unless the ladder starts higher (then the first break is given as `@N`).

**BLOCKED downloads (exact URLs, nothing fabricated):**

- `https://www.analog.com/media/en/technical-documentation/data-sheets/AD633.pdf` and every other `analog.com/media/...` PDF (AD5672R_5676R, AD5686R_5685R_5684R, LT5400, MAX5318, AD8421, AD8226, AD8422, 1761sff, ADP7118, AD835, AD734): HTTP/2 stream reset / empty reply through the proxy. **Worked around** by taking the copy LCSC hosts for the same part (`lcscmirror_adi_*.pdf`). Two of those mirror copies (AD8421 Rev. 0, AD8226 Rev. C) are ADI's **Chinese-language** editions; the tables are numerically readable but they may not be the latest revision. LT1761, ADP7118, AD734 datasheets were **not** obtained — figures for those three are `[from memory]`.
- `https://assets.nexperia.com/documents/data-sheet/BAV199.pdf`, `.../BAT54_SER.pdf`, `.../74LVC3G17.pdf`: "Access Denied" (Akamai). Worked around with LCSC mirror copies.
- TI E2E forum threads (`e2e.ti.com/.../848801/dac60508-vout-max-with-internal-vref-1-and-x2-gain-with-vdd-5v`, `.../1351026/dac80508-questions-about-the-datasheet`, `.../844638/dac8568-dac80508-setting-div-1-gain-1-are-not-recommended-why`): HTTP 403. Only search snippets seen. This matters for the open question in §1.4.
- DigiKey, Mouser, Octopart, Findchips (JS-rendered), TrustedParts, Newark, TME: direct fetch blocked. DigiKey was readable only through the text fetcher.

---

## 0. Recommendations at a glance

| role | pick | LCSC | JLC stock | LCSC stock | price | DigiKey |
|---|---|---|---|---|---|---|
| DAC | **TI DAC80508MRTER** (WQFN-16 3×3, midscale reset, SDO pin) | C2679529 | 3000 | 3000 | $19.59 @1, $18.71 @30 | 0 in stock, 26 wk; the -RTET small reel shows 427 |
| pitch gain/offset network | **TI RES21A10DDFR** (10 kΩ:10 kΩ ×2, SOT-23-THIN-8) — or RES11A10DDFR (1 kΩ:1 kΩ) with a buffered reference | C52995515 / C52119176 | 29 / 184 | 29 / 184 | $3.34 / $2.62 | 2,797 / 2,264 |
| pitch op-amp (dual) | **TI OPA2192IDR** (SOIC-8) | C110074 | 9,183 | 5,337 | $0.96 | 0 (DGK also 0, restock 2027-06) |
| general quad | **TI OPA4197IDR** (SOIC-14) for precision; **TL074HIDR / TL074HIPWR** for the ±10 V mod outputs | C2058532; C2878713 / C4370424 | 4,163; 9,492 / 12,592 | 2,742; 9,330 / 12,592 | $2.84; $0.27@5 / $0.25 | 4,523; not checked |
| instrumentation amp | **TI INA821** (pin-compatible alternates AD8226ARZ-R7, AD8422ARZ-R7, AD8421ARZ-R7, INA826AIDR) | INA821IDGKR C2870200; AD8226ARZ-R7 C34250 | 471; 3,187 | 471; 3,089 | $5.98; $2.81 | 0; 0 (48 wk) |
| multiplier | **ADI AD633ARZ-R7 / AD633JRZ-R7** (SOIC-8) — supply is thin, see §5 | C77810 / C412448 | 76 / 59 | 74 / 59 | $26.35@1 / $16.59 | 0 / 0 (33–34 wk) |
| DAC AVDD regulator | **TI TPS7A4901DGNR** set to ≈5.25 V (see §1.4 for why not a fixed 5.0 V) | C16430 | 29,726 | 29,513 | $1.41 | 247 |
| 3.3 V LDO | **TI TLV73333PDBVR** | C134139 | 55,217 | 55,215 | $0.096@5 | 19,066 |
| triple Schmitt buffer | **TI SN74LVC3G17DCUR** | C68245 | 14,350 | 2,900 | $0.38@5 | page gave price only |
| SPI line ESD | **TI TPD4E1U06DBVR** (SOT-23-6) | C124691 | 11,797 | 11,795 | $0.36@5 | not checked |
| low-leak analog clamp | **onsemi BAV199LT1G** to the rails; optional TI TPD2E001 | C145516; C89411 | 400,945; 6,489 | 400,940; 6,400 | $0.028@20; $0.37@5 | not checked |
| Schottky pair | **Nexperia BAT54S,215** | C47546 | 365,876 | 361,100 | $0.019@20 | not checked |
| 3-position slide | **SHOU HAN SK13D07VG5** (THT right-angle SP3T) or **MSK13C02** (SMD side-actuated SP3T) — silver contacts, see §6.7 | C393948 / C2681567 | 21,995 / 26,266 | 21,980 / 26,265 | $0.041@20 / $0.118@5 | n/a |

Three findings that change the design, not just the BOM:

1. **DAC80508 with the 2.5 V internal reference and ×2 gain needs AVDD ≥ 2 × VREF**, i.e. ≥ 5.0 V nominal and ≥ 5.01 V at the reference's upper limit. A fixed 5.0 V LDO at −1 % is outside the recommended operating conditions, and the datasheet says a violation raises a reference alarm that **drives every output to 0 V**. §1.4.
2. **With a 1 kΩ:1 kΩ network returned to the DAC's REF pin, the REF pin sees ±2.5 mA that varies with code**; at the datasheet's 100 µV/mA load regulation that is ±250 µV ≈ ±0.3 cent of code-dependent error. Use the 10 kΩ RES21A or buffer REF. §2.3.
3. **DigiKey is not a working fallback today for most of this list** (0 stock on DAC80508 reels, DAC8568ICPWR, OPA2192, OPA2197, INA821, INA828, AD8226, AD633; lead times 26–48 weeks). LCSC/JLC is where the stock is.

---

## 1. DAC

### 1.1 TI DAC80508 — datasheet facts

File `ti_dac80508.pdf`, SLASEL1D (June 2017, revised August 2018; package addendum dated 10-Nov-2025). URL `https://www.ti.com/lit/ds/symlink/dac80508.pdf`.

**Static accuracy** (all at −40…125 °C, VDD 2.7–5.5 V, outputs unloaded, end-point fit between codes 256 and 65280) `[ds p.7]`:

| parameter | typ | max | note |
|---|---|---|---|
| INL | ±0.5 LSB | ±1 LSB | DAC80508; **one grade only**, no A/B/C split |
| DNL | ±0.5 LSB | ±1 LSB | specified 16-bit monotonic |
| TUE | ±0.05 %FSR | ±0.1 %FSR | all gains |
| offset error | ±0.75 mV | ±1.5 mV | DAC80508, WQFN and DSBGA alike, all gains |
| zero-code error | 0.5 mV | 1.5 mV | |
| gain error | ±0.05 %FSR | ±0.1 %FSR | |
| full-scale error | ±0.05 %FSR | ±0.1 %FSR | |
| offset drift | ±1 µV/°C | — | typ only |
| zero-code drift | ±2 µV/°C | — | typ only |
| gain drift | ±1 ppm FSR/°C | — | typ only |
| full-scale drift | ±2 ppm FSR/°C | — | typ only |
| output drift over time | 20 ppm FSR | — | 1600 h, 25 °C, midscale |

**Package difference:** there is none for the 16-bit part. The only package-dependent row is *offset error of the DAC70508/DAC60508 in DSBGA at gain 1 and ½* (±2.5 mV max instead of ±1.5 mV) `[ds p.7]`. The reference rows differ by **resolution**, not package (next table).

**Internal reference** `[ds p.9]`:

| parameter | value |
|---|---|
| VREFOUT at 25 °C | 2.495 / 2.5 / 2.505 V (±5 mV = ±0.2 %) |
| drift, DAC80508 | 2 typ / 5 max ppm/°C |
| drift, DAC70508 and DAC60508 | 5 typ / 8 max ppm/°C |
| output impedance | 0.1 Ω typ |
| noise 0.1–10 Hz | 15 µVpp typ |
| noise density, 10 kHz, 10 nF load | 130 nV/√Hz typ |
| **load current** | **±5 mA** (source and sink) |
| load regulation | 100 µV/mA typ |
| line regulation | 20 µV/V typ |
| drift over time | 4.8 ppm, 1600 h |
| thermal hysteresis | 50 ppm first cycle (DAC80508), 18 ppm additional cycles |

REF is pin 1 (WQFN) / C1 (DSBGA), an I/O: reference output by default, input if the internal reference is disabled `[ds p.5]`. "The internal reference is externally available at the REF pin. A minimum 150 nF capacitor is recommended between the reference output and GND" `[ds p.23]`. So **yes, it can source or sink up to 5 mA for external use**, at a cost of 100 µV per mA.

**Gain and reference divider** `[ds p.21–23, p.34]`: `VOUT = (CODE / 2^n) × (VREF / DIV) × GAIN`. `BUFFx-GAIN` is **per channel** (GAIN register bits 7:0, 1 = ×2). `REFDIV-EN` is **global** (GAIN register bit 8, 1 = ÷2). Table 1:

| DIV | GAIN | range | |
|---|---|---|---|
| ÷2 | ×1 | 0 … ½ VREF | |
| ÷1 | ×1 | — | **"Not recommended"** |
| ÷2 | ×2 | 0 … VREF | |
| ÷1 | ×2 | 0 … 2 × VREF | the 0–5 V case |

**Outputs** `[ds p.8]`: headroom to either rail 4 mV unloaded, 0.15 V at ±5 mA, 0.3 V at ±10 mA, 0.5 V at ±20 mA; short-circuit 30 mA (to GND) / 35 mA (to VDD); load regulation 85 µV/mA; DC output impedance 0.085 Ω at midscale. Max capacitive load 2 nF with no resistive load, 10 nF with 2 kΩ (by design, not production tested). Settling 5 µs to ±2 LSB (¼↔¾ scale, gain 2); slew 1.8 V/µs.

**Noise and glitch** `[ds p.8]`: 14 µVpp 0.1–10 Hz (midscale, gain 2); 78 nV/√Hz at 1 kHz and 74 nV/√Hz at 10 kHz (midscale, gain 2); code-change glitch 4 nV·s (1 LSB at major carry); channel-to-channel DC crosstalk 5 µV (adjacent at full scale), 10 µV (all others at full scale); digital feedthrough 0.1 nV·s; power-up glitch 25 mV.

**Logic** `[ds p.6, p.9]`: VIO 1.7–5.5 V, independent of VDD. VIH = 0.7 × VIO, VIL = 0.3 × VIO → **at VIO = 3.3 V: VIH ≥ 2.31 V, VIL ≤ 0.99 V** `[calc]`. Input current ±2 µA, pin capacitance 2 pF. Digital pins abs-max VIO + 0.3 V `[ds p.6]` — so the cable-side inputs must not be driven while VIO is down unless something limits the current (abs-max input current ±10 mA).

**Supply** `[ds p.6, p.9]`: VDD 2.7–5.5 V (abs max 6 V). IDD 5 typ / 6 max mA with internal reference on, gain 1, full scale, unloaded; 4.5 / 5.5 mA reference off; 15 µA power-down. IIO 2 typ / 3 max µA. No supply sequencing required `[ds p.40]`.

**Power-on reset and variants** `[ds p.4, p.24, p.34]`:

| variant | DAC registers at POR | BUFF-GAIN at POR | pin 15 |
|---|---|---|---|
| DAC80508**Z** | 0x0000 (zero scale) | 0 → ×1 | SDO/ALARM |
| DAC80508**ZC** | 0x0000 | 0 → ×1 | CLR input |
| DAC80508**M** | 0x8000 (midscale) | 1 → ×2 | SDO/ALARM |
| DAC80508**MC** | 0x8000 | 1 → ×2 | CLR input |

POR needs VDD or VIO below its low threshold for ≥ 100 µs — read off Figures 62/63: **VDD below 1.2 V** (1.2–2.2 V is "undefined", above 2.2 V no reset) or **VIO below 0.7 V** (0.7–1.5 V undefined). A brown-out that only dips AVDD to, say, 2 V may or may not reset the part — another reason to re-send the configuration frames; after supplies are up, wait **250 µs** (tRSTDLYPOR max) before the first write `[ds p.24, p.28]`.

The **M variant is the better fit for a write-only link**: it wakes with gain already ×2 and code at midscale, so a module whose controller never talks puts 2.5 V on every DAC pin — 0 V on a bipolar ±10 V stage — instead of −10 V. `[calc from the table above]`

`REFDIV-EN`'s reset value is printed as "0/1" `[ds p.34]` and the transfer-function text says DIV is "set to 1 by default" (÷1) `[ds p.21]`. The table does not say which variant gets which, so **do not rely on the default — write the GAIN register every time.**

**Orderable part numbers** (all "Active / Production" in the 10-Nov-2025 addendum `[ds p.46]`):

| MPN | package | reel |
|---|---|---|
| DAC80508ZRTER / ZRTET | WQFN-16 RTE 3×3 mm, 0.5 mm pitch, thermal pad | 3000 / 250 |
| DAC80508MRTER / MRTET | WQFN-16 RTE | 3000 / 250 |
| DAC80508ZCRTER / ZCRTET | WQFN-16 RTE, CLR pin | 3000 / 250 |
| DAC80508MCRTER / MCRTET | WQFN-16 RTE, CLR pin | 3000 / 250 |
| DAC80508ZYZFR / ZYZFT, MYZFR / MYZFT, ZCYZFR / ZCYZFT, MCYZFR / MCYZFT | DSBGA-16 YZF 2.4×2.4 mm | 3000 / 250 |

WQFN is MSL-2, NiPdAu; DSBGA is MSL-1, SnAgCu. Use the RTE: a 0.5 mm-pitch QFN with a ground pad is routine for JLC; the 16-ball WCSP is not worth it.

### 1.2 SPI format and the exact start-up writes

`[ds p.25–28, p.30–35]`

- **Frame:** 24 bits, MSB first: `R/W` (bit 23, 0 = write), 3 reserved zeros, `A[3:0]`, `D[15:0]`. 32 bits only if CRC is enabled.
- **Clocking:** SDI is latched on the **falling** SCLK edge; CS low frames the access; the command is executed on the CS **rising** edge. That is SPI mode 1 (CPOL = 0, CPHA = 1) `[calc from the timing diagram]`; mode 2 also satisfies it.
- If CS rises with fewer than 24 falling edges, the frame is **ignored**; with more, only the **last 24 bits** count. Useful on a cable: a truncated frame cannot write garbage.
- **Timing** (VIO 2.7–5.5 V, write): fSCLK ≤ 50 MHz, SCLK high/low ≥ 9 ns, SDI setup 5 ns / hold 10 ns, CS-to-first-falling-edge 13 ns, last-falling-edge-to-CS-high 10 ns, CS high ≥ 15 ns, ≥ 1 µs between DAC output updates. At 2 MHz all of these have two orders of margin `[calc: 250 ns half-period vs 9 ns]`.
- **SDO is not needed.** It only carries read-back and daisy-chain data. With pin 15 unconnected it still drives while CS is low unless `DSDO` = 1.
- **CRC is off by default** (`CRC-EN` reset 0).
- **No LDAC pin exists.** LDAC is a bit (TRIGGER register bit 4) and only matters for channels whose `SYNC-EN` bit is 1.
- **Read-back** is possible (returns the DAC *buffer* register, on the frame after the read command) but needs SDO; not used here.

Register reset state `[ds p.30]`: SYNC = 0xFF00, CONFIG = 0x0000, GAIN = variant-dependent, TRIGGER = 0x0000, DACn = 0x0000 (Z) or 0x8000 (M).

What that reset state already gives you:

| wanted | register state that provides it | default? |
|---|---|---|
| internal reference on | CONFIG bit 8 `REF-PWDWN` = 0 | **yes** |
| all channels powered | CONFIG bits 7:0 = 0 | **yes** |
| CRC off | CONFIG bit 11 = 0 | **yes** |
| outputs update on CS rising edge, no LDAC | SYNC bits 7:0 `DACx-SYNC-EN` = 0 ("asynchronous mode") | **yes** |
| gain ×2 on all channels | GAIN bits 7:0 = 0xFF | yes on M/MC, **no on Z/ZC** |
| reference not divided | GAIN bit 8 `REFDIV-EN` = 0 | ambiguous in the datasheet |

Writes after power-up (≥ 250 µs after VDD and VIO are valid):

| # | 24-bit frame | register | effect | needed? |
|---|---|---|---|---|
| 1 | `0x04 0x00 0xFF` | GAIN (addr 0x4) | REFDIV off, all eight buffers ×2 → 0–5 V | **required** (the only mandatory one) |
| 2 | `0x03 0x02 0x00` | CONFIG (addr 0x3) | `DSDO` = 1: tri-state the unused SDO pin; reference on, CRC off, all DACs on | recommended — stops an unloaded push-pull pin toggling next to the analog pins |
| 3 | `0x02 0x00 0x00` | SYNC (addr 0x2) | all channels asynchronous, broadcast disabled | optional — restates the default and disarms the BRDCAST register against a corrupted frame |
| 4… | `0x08…0x0F`, data | DAC0…DAC7 | codes | — |

Because the link is write-only and 2 m long, the controller cannot see a module-side brown-out. Frames 1–3 are idempotent: **re-send them periodically** (e.g. once a second) rather than once at boot. `[my recommendation]`

A software reset exists (`0x05 0x00 0x0A`, TRIGGER.SOFT-RESET = 1010b) `[ds p.24, p.34]`.

### 1.3 What the DAC contributes to pitch error

Assume DAC at 0–5 V followed by an exact ×2 stage with −VREF offset (−2.5…+7.5 V, 10 V span). 1 cent = 0.8333 mV at 1 V/octave. All `[calc]` from §1.1:

| term | at the DAC pin | at the pitch jack | in cents | removable by calibration? |
|---|---|---|---|---|
| 1 LSB | 76.3 µV (5 V / 65536) | 152.6 µV | 0.18 | — (resolution) |
| INL max ±1 LSB | ±76 µV | ±153 µV | **±0.18** | no (would need a per-code table) |
| INL typ ±0.5 LSB | ±38 µV | ±76 µV | ±0.09 | no |
| offset max ±1.5 mV | ±1.5 mV | ±3 mV | ±3.6 | yes |
| gain error max ±0.1 %FSR | ±5 mV at full scale | ±10 mV | ±12 at the top | yes |
| reference initial ±0.2 % | — | scale ±0.2 % | ±2.4 per octave | yes |
| reference drift 5 ppm/°C max (2 typ) | — | 37.5 µV/°C at +7.5 V | 0.045 /°C max (0.018 typ) at the top | no |
| noise 0.1–10 Hz | 14 µVpp | 28 µVpp | 0.034 pp | no |

So sub-cent is met by the DAC **only with a two-point (offset and scale) calibration per unit**, after which the residue is INL (≤ 0.18 cent) plus drift (≈ 0.5 cent across ±10 °C at the very top of the range, worst case). Reflow shifts the reference (Figures 60/61, `[ds p.23]`), so calibrate after assembly.

### 1.4 The AVDD headroom rule — a real constraint

Recommended operating conditions, reference input `[ds p.6]`:

| VDD | divider | VREFIN min | VREFIN max |
|---|---|---|---|
| 2.7–3.3 V | disabled | 1.2 V | (VDD − 0.2) / 2 |
| 2.7–3.3 V | enabled | 2.4 V | VDD − 0.2 |
| 3.3–5.5 V | **disabled** | 1.2 V | **VDD / 2** |
| 3.3–5.5 V | enabled | 2.4 V | VDD |

With the internal 2.5 V reference and the divider disabled (the ×2, 0–5 V configuration): **VDD ≥ 2 × VREF = 5.00 V nominal; 5.01 V when the reference sits at its 2.505 V maximum** `[calc]`. The upper bound is 5.5 V (abs max 6 V).

Consequence stated by the datasheet `[ds p.23]`: "Improper configuration of the reference divider issues a reference alarm condition. In this case, the reference buffer is shut down, and all the DAC outputs go to 0 V." The DAC registers survive and the outputs return when the condition clears. The status bit `REF-ALM` "reads 1 when the difference between VREF/DIV and VDD is below the required minimum analog threshold" `[ds p.35]` — **the threshold itself is not given a number anywhere in the datasheet.**

What this means for a 5.0 V LDO `[calc]`:

| regulator | output range | meets VDD ≥ 5.01 V? |
|---|---|---|
| fixed 5.0 V, ±1 % (LP2985A-50, TPS70950) | 4.95–5.05 V | **no** at the low end |
| fixed 5.0 V, ±2 % (MIC5225-5.0 over temperature) | 4.90–5.10 V | **no** |
| adjustable set to 5.25 V, ±1.5 % reference + 0.1 % resistors | ≈ 5.16–5.34 V | yes, and under 5.5 V |

`[web-snippet]` A TI E2E reply (thread 848801, not opened — 403) is summarised by the search engine as saying operation over 0 V…VDD is fine if VDD is above 4.75 V, and another reply assumes a 5.5 V supply for the 5 V range. That suggests the real alarm threshold has margin below 5.0 V, **but it is a forum remark I could not read, against a datasheet limit I could.** Treat the trip point as `open — decided by a bench sweep of AVDD on the first board, or by a TI answer`.

Three ways out, in my order of preference:

1. **Run AVDD at ≈ 5.25 V** from an adjustable low-noise LDO (TPS7A4901, §6.1). Costs two resistors. Also buys output headroom: at exactly 5.0 V the top codes clip (4 mV headroom unloaded, more under load) `[ds p.8]`.
2. Keep 5.0 V and use REFDIV = 1 with gain ×2 → 0–2.5 V outputs (legal at any VDD ≥ 2.7 V). The downstream gains double, so DAC noise, offset and drift count twice as much at the jack.
3. Use a DAC whose rule is looser (AD5676R: VDD ≥ VREF + 1.5 V = 4.0 V for gain 2, `lcscmirror_adi_AD5676R.pdf` `[ds p.5]`) — but see availability below.

### 1.5 Stock and price

| MPN | LCSC | JLC stock `[jlc]` | LCSC stock `[lcsc]` | price `[lcsc]` | DigiKey `[dk]` |
|---|---|---|---|---|---|
| **DAC80508MRTER** | C2679529 | 3000 | 3000 | $19.59 @1, $18.71 @30 | "In-Stock: 0", no restock date ("market conditions"), 26 wk; $19.42 @10 |
| DAC80508MRTET | C2679540 | 6 | 0 | $20.02 | 427 in stock; $24.10 @10 |
| DAC80508MCRTET | C2679539 | 41 | 28 | $18.53 | not checked |
| DAC80508ZRTER | C2679499 | 1 | 1 | $20.74 @1 | 0; $16.28 @10 |
| DAC80508ZRTET | C2863226 | 22 | 14 | $29.69 @1 | 0; 236 expected 2027-02-03 |
| DAC80508ZCRTER | C2679498 | 7 | 2 | $21.70 @1 | not checked |
| DAC80508ZCYZFT (DSBGA) | C2679538 | 18 | 18 | $19.18 | not checked |

The MRTER stock figure is exactly one 3000-piece reel at both LCSC and JLC — i.e. one lot. It is ample for this project but it is a single lot, not a flowing supply; the DigiKey fallback for the same MPN is empty. Lifecycle: Active.

### 1.6 Comparison

1 LSB of INL is 0.18 cent at the pitch jack for every 16-bit, 5 V-full-scale part below `[calc §1.3]`.

| part | ch / bits | INL (16-bit) typ / max | INL at pitch jack, max | offset max | gain err max | internal ref | ref drift typ / max | logic supply | 5 V range needs | package | LCSC best line (stock, price) | DigiKey |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **DAC80508** | 8 / 16 | ±0.5 / **±1 LSB** | ±0.18 cent | ±1.5 mV | ±0.1 % | 2.5 V ±5 mV | 2 / 5 ppm/°C | **separate VIO 1.7–5.5 V** | VDD ≥ 2 VREF | WQFN-16 3×3 | C2679529: 3000, $19.59 | 0 (reel); 427 (RTET) |
| DAC70508 | 8 / 14 | ±0.5 / ±1 LSB(14) | ±0.73 cent `[calc: 1 LSB14 = 610 µV at jack]` | ±1.5 mV | ±0.14 % | 2.5 V | 5 / 8 | VIO | same | WQFN-16 | C2679508 MRTER: 237, $20.48 | not checked |
| DAC60508 | 8 / 12 | ±0.5 / ±1 LSB(12) | ±2.9 cent `[calc]` | ±1.5 mV | ±0.14 % | 2.5 V | 5 / 8 | VIO | same | WQFN-16 | C2679476 ZRTER: 1002, $9.55 | not checked |
| DAC8568C (previous choice) | 8 / 16 | ±4 / **±12 LSB** | ±2.2 cent | ±4 mV | ±0.15 % | 2.5 V ±0.1 % | 2 / 5 (C/D grade) | **none — VIH = 0.625 × AVDD = 3.13 V at 5 V** | C/D grade: AVDD 5.0–5.5 V | TSSOP-16 | C524819 ICPWR: 1319, $22.02 | 0, 26 wk |
| AD5676R (B grade) | 8 / 16 | ±1.8 / ±3 LSB | ±0.55 cent | ±2 mV (B) | ±0.12 % (B) | 2.5 V ±2.5 mV | 2 / 5 | separate VLOGIC 1.62–5.5 V | **VDD ≥ VREF + 1.5 V** | TSSOP-20 / LFCSP-20 | C515876 BRUZ-REEL7: 13, **$67.93** | not checked |
| AD5676R (A grade) | 8 / 16 | ±1.8 / ±8 LSB | ±1.5 cent | ±6 mV | ±0.24 % | 2.5 V | 5 max | VLOGIC | same | TSSOP-20 | none seen in stock | not checked |
| AD5686R | **4** / 16 | A: ±2 / ±8, B: ±1 / ±2 LSB | B: ±0.37 cent | B: ±1.5 mV | — | 2.5 V | 2 / 5 `[from memory]` | VLOGIC | — | TSSOP-16 | C650108 ARUZ-RL7: 180, $24.94; C578276 BRUZ: 14, $28.02 | not checked |
| MAX5318 | **1** / 18 | ±0.5 / ±2 LSB(18) | far below 0.1 cent | — | — | **none** (external ref, buffer only) | — | — | — | TSSOP-24 | C1554573: **0**, $29.66 | not checked |

Sources: DAC8568 `ti_dac8568.pdf` SBAS430F `[ds p.5–7]`; AD5676R `lcscmirror_adi_AD5676R.pdf` Rev. D `[ds p.4–7, p.35]`; AD5686R `lcscmirror_adi_AD5686R.pdf` Rev. E `[ds p.3]`; MAX5318 `lcscmirror_adi_MAX5318.pdf` 19-6465 Rev 0 `[ds p.2]`.

Two entries in the brief do not fit the socket at all: **AD5686R is a quad** (four channels, so two would be needed) and **MAX5318 is a single-channel 18-bit DAC with no internal reference**.

**Verdict.**

- *Pitch accuracy:* DAC80508 is the best 8-channel part here by a wide margin — INL max is 12× tighter than the DAC8568C's and 3× tighter than the AD5676R B grade's. Only the single-channel MAX5318 beats it, and that is a different architecture (plus a separate 8-channel DAC, plus a reference).
- *Availability:* at LCSC/JLC, DAC80508MRTER (3000) > DAC8568ICPWR (1319) >> everything from ADI. At DigiKey nothing 16-bit and 8-channel is on the shelf in reel form; DAC80508MRTET (427) is the only immediate fallback found.
- *Interface:* DAC80508's VIO pin removes the DAC8568's real problem — a 3.3 V source cannot guarantee 3.13 V VIH after a cable and a series resistor.
- **DAC80508MRTER is the choice on both axes.** The cost is the WQFN package and the AVDD rule in §1.4.

---

## 2. Precision matched network for the pitch stage

### 2.1 Candidates

| family | what it is | ratios / values | ratio tolerance | ratio tempco (tracking) | abs. tol / abs. TCR | voltage | package | source |
|---|---|---|---|---|---|---|---|---|
| **TI RES11A** | 2 matched dividers, RIN = **1 kΩ**, RG = ratio × 1 kΩ | 1, 1.5, 1.667, 2, 2.5, 3, 4, 5, 9, 10 (RES11A10/15/16/20/25/30/40/50/90/00) | ±500 ppm max (±0.05 %); typ ±40…117 ppm; divider-to-divider match ±1000 ppm max, typ ±29…89 ppm | **±2 ppm/°C max, ±0.2 typ**; matching TC ±0.05 typ | ±12 % max (±2 typ); 18 ppm/°C typ | sustained per divider (10 yr, 25 °C): 17.9 V for ×1, 13.4 V for ×2, 22.4 V for ×4; ±85 V any pin to substrate | SOT-23-THIN-8 (DDF), 2.9×2.8 mm | `ti_res11a.pdf` SLPS785A (Oct 2025) `[ds p.1, 4–7]` |
| **TI RES21A** | same, RIN = **10 kΩ** | same ratio list; **RES21A15, RES21A20, RES21A30 and RES21A50 are footnoted "Preview information"** — not released; released: RES21A10, 16, 25, 40, 90, 00 | ±500 ppm max | ±2 ppm/°C max, ±0.2 typ | ±12 % | ±85 V sustained for ×1 and ×4 | SOT-23-THIN-8 | `ti_res21a.pdf` SLVSK86 (Nov 2025) `[ds p.1, 5–7]` |
| **ADI LT5400** | 4 resistors, two matched pairs | -1: 10k/10k; -2: 100k/100k; -3: 10k/100k; -4: 1k/1k; -5: 1M/1M; -6: 1k/5k; -7: 1.25k/5k; -8: 1k/9k | A grade ±0.01 %, B grade ±0.025 % (any resistor to any other) | ±0.2 typ / **±1 ppm/°C max** | abs. TCR 8 typ, −10…+25 ppm/°C | ±75 V operating | MSOP-8 with exposed pad | `lcscmirror_adi_LT5400.pdf` `[ds p.1, 2, 4]` |
| Vishay ACAS 0606 / 0612 AT | 2 or 4 isolated thin-film resistors, convex chip array | any pair 47 Ω–150 kΩ, ratio up to 1:100 | ±0.05 % relative | ±15 / ±10 / **±5 ppm/K** (grade S / T / U) | ±0.1 %; ±25 / 15 / 10 ppm/K | 100 V | 0606 (2×0603) or 0612 (4×0603) | `vishay_acas.pdf` doc 28770 (Jun 2026) `[ds p.1–2]` |
| Vishay MPM | 2-resistor divider | stocked ratios 1:1 … 100:1 | ±0.01 % … ±0.5 % by code | ±2 ppm/°C **typ** | ±0.05…1 %; ±25 ppm/°C | 100 V | SOT-23 | `vishay_mpm.pdf` doc 60001 (Nov 2026) `[ds p.1–2]` |
| Vishay ORN | 4 isolated (ORNTA) or divider (ORNV) | 1k…100k equal values and decade/‑ratio sets | ±0.01 % … ±0.5 % | ±5 ppm/°C | ±0.05…1 %; ±25 ppm/°C | 100 V | SOIC-8 | `vishay_orn.pdf` doc 60005 (Aug 2026) `[ds p.1–2]` |
| Vishay MORN | 4 isolated | as ORN | to ±0.01 % | ±1 typ / ±2 max ppm/°C | ±25 ppm/°C | 50 V | MSOP-8 | `lcscmirror_vishay_MORNTA.pdf` doc 60129 `[ds p.1]` |
| Susumu RM (RM2012 / RM3216) | 2-element thin-film chip network | standard R1/R2 pairings table | relative to ±0.01 % | relative to ±1 ppm/°C | per code | — | 0805 / 1206, 4 terminals | `susumu_rm_series.pdf` `[ds p.1]` |

### 2.2 Stock and price

| MPN | LCSC | JLC / LCSC stock | price @10 | DigiKey `[dk]` |
|---|---|---|---|---|
| **RES21A10DDFR** (10k:10k ×2) | C52995515 | 29 / 29 | $3.34 | 2,797; $2.04 @10 |
| RES21A40DDFR (10k:40k) | C52995512 | 88 / 88 | $2.73 | not checked |
| RES21A25DDFR | C52995513 | 34 / 34 | $2.10 | not checked |
| **RES11A10DDFR** (1k:1k ×2) | C52119176 | 184 / 184 | $2.62 | 2,264; $2.42 @10 |
| RES11A20DDFR (1k:2k) | C52119173 | 1012 / 993 | $1.91 | not checked |
| RES11A40DDFR (1k:4k) | C30116106 | 2108 / 2011 | $1.91 | 1,879; $2.42 @10 |
| RES11A30 / 50 / 90 / 00 / 16 / 25 | C52119171 / 170 / 169 / 177 / 174 / 172 | 80 / 101–123 / 25 / 16 / 6 / 7 | $2.09–3.37 | not checked |
| LT5400BCMS8E-1#PBF (10k, 0.025 %) | C879527 | 18 / 12 | $11.46 | 3,024 (+350 factory); $11.17 @10 |
| LT5400ACMS8E-1#PBF (10k, 0.01 %) | C1358199 | 111 / 78 | $15.81 | not checked |
| LT5400BCMS8E-7#PBF (1.25k/5k) | C1358270 | 26 / 26 | $13.92 | not checked |
| ACASA1001S1001P1AT (4×1k, ±0.05 %, ±15 ppm/K rel.) | C2654044 / C2654046 (P100) | 25 / 147 | $1.04 / $1.00 | not checked |
| ACASA1001U1001P1AT (4×1k, ±5 ppm/K rel.) | C1731577 | 1702 / 1608 | $2.55 | not checked |
| MPMT1003AT1 (SOT-23 divider) | C2654068 | 141 / 141 | $2.53 | not checked |
| MORNTA1001AT5 (4×1k MSOP-8) | C1731057 | 50 / 50 | $3.47 | not checked |
| ORNTA… , ORNV… | many | **0** in almost every line | — | not checked |
| Susumu RM3216… | C5725681 etc. | **0** | — | not checked |

Lifecycle: all Active/normal in the LCSC record. RES11A is a 2023 part and RES21A a November 2025 part; both are in full production per their addenda.

### 2.3 Fit to the pitch stage

The stage is non-inverting: `Vout = Vdac × (1 + RG/RIN) − VREF × (RG/RIN)`. With RG/RIN = 1: `Vout = 2 Vdac − VREF` → −2.5…+7.5 V. That needs **one 1:1 divider** — half of an RES11A10 or RES21A10. The second half is free (e.g. a ÷2 for an auxiliary reference or the INA's REF pin).

- **Gain error from the ratio:** ±0.05 % on RG/RIN → ±0.025 % on a gain of 2 `[calc: d(1+k)/(1+k) = dk/2 at k = 1]` → ±2.5 mV at 10 V ≈ ±3 cents at the top, removed by the same two-point calibration the DAC needs anyway.
- **Gain drift:** ±2 ppm/°C max on the ratio → ±1 ppm/°C on the gain → 7.5 µV/°C at +7.5 V = 0.009 cent/°C max `[calc]`. Negligible next to the reference's 5 ppm/°C.
- **Reference loading — the trap.** RIN returns to VREF and carries `(VREF − Vdac)/RIN`. With **1 kΩ** that is −2.5…+2.5 mA depending on code; at 100 µV/mA `[ds DAC80508 p.9]` the REF pin moves ±250 µV, and because the DAC ladder runs from that same pin, the error is code-dependent: ≈ ±0.3 cent of nonlinearity `[calc: 250 µV × ~1 (offset term) ≈ 0.3 cent]`, larger than the DAC's own INL. It is also half of the pin's ±5 mA rating. With **10 kΩ** (RES21A10) the current is ±0.25 mA → ±25 µV → ±0.03 cent.
- **Noise:** 10 kΩ ∥ 10 kΩ = 5 kΩ source → 9 nV/√Hz, below the DAC's 78 nV/√Hz. No penalty. `[calc]`
- **Voltage:** worst case 5 V across RG and 2.5 V across RIN; far inside either part's rating.

### 2.4 Recommendation

**RES21A10DDFR** (C52995515). 10 kΩ keeps the REF pin honest without an extra buffer, ±2 ppm/°C max tracking is guaranteed (not typical), and it is a third of the LT5400's price. Stock at LCSC is thin (29) — buy for the whole build at once. DigiKey has 2,797.

If the 29 are gone: **RES11A10DDFR** (184 at LCSC, 2,264 at DigiKey) on the **same footprint and pinout**, plus an op-amp follower on REF (a spare OPA2192 half). Laying out the follower position as a 0 Ω-bypassable option makes both parts usable.

LT5400BCMS8E-1 is the performance ceiling (±1 ppm/°C max, 0.025 %) and has real DigiKey stock, but at $11 it buys nothing the calibration does not already remove. ACAS is the cheap fallback; its ±5 ppm/K grade is 2.5× looser and ±15 ppm/K (the grade with stock in quantity at $1) would cost 0.06 cent/°C at the top — still acceptable `[calc: 7.5 ppm/°C gain × 7.5 V = 56 µV/°C]`.

---

## 3. Op-amps

### 3.1 Datasheet figures

Swing columns are "from rail"; at ±11.4 V supplies subtract from 11.4 V `[calc]`.

| part | Vos typ / max | drift typ / max | noise | swing, RL = 10 kΩ (typ / max) | swing, 2 kΩ | Isc | Iq / amp | GBW, SR | input range | source |
|---|---|---|---|---|---|---|---|---|---|---|
| **OPAx192** | ±5 / **±25 µV** (±8 / ±50 µV 0–85 °C) | D pkg: ±0.1 / **±0.5 µV/°C** (0–85 °C), ±0.15 / ±0.8 full range; DGK, DBV, PW: ±0.1 / ±0.8 and ±0.2 / ±1.0 | 5.5 nV/√Hz @1 kHz, 1.3 µVpp | 95 / **110 mV** → ±11.29 V | 430 / 500 mV → ±10.9 V | ±65 mA | 1 typ / 1.2 max mA | 10 MHz, 20 V/µs | rail-to-rail, (V−)−0.1 … (V+)+0.1 | `ti_opa2192.pdf` SBOS620E `[ds p.8–9]` |
| **OPAx197** | ±25 / **±100 µV** | ±0.5 / **±2.5 µV/°C** | 5.5 nV/√Hz, 1.3 µVpp | 95 / **125 mV** → ±11.27 V | 430 / 500 mV | ±65 mA | 1 typ / 1.3 max mA | 10 MHz, 20 V/µs | rail-to-rail | `ti_opa2197.pdf` SBOS737C `[ds p.7–8]` |
| OPAx172 | ±0.2 / ±1 mV | ±0.3 / ±1.5 µV/°C (OPA172, OPA4172); OPA2172 max ±1.8 | 7 nV/√Hz, 2.5 µVpp | 70 / 90 mV (at 36 V) | 330 / 400 mV | ±75 mA | 1.6 / 1.8 mA | 10 MHz, 10 V/µs | (V−)−0.1 … **(V+)−2 V** (not RR input) | `ti_opa2172.pdf` SBOS618I `[ds p.9–10]` |
| OPA2210 | ±5 / ±35 µV | ±0.1 / ±0.5 µV/°C | **2.25 nV/√Hz** @100 Hz, 0.09 µVpp | 200 mV (specified as (V±) ∓ 0.2 V) | 600 mV at 600 Ω | ±65 mA | 2.2 / 2.5 mA | 18 MHz, 6.4 V/µs | (V−)+1.5 … (V+)−1.5 | `ti_opa2210.pdf` SBOS924J (rev. Dec 2026) `[ds p.5, 7–8]` |
| TL074H | ±1 / ±4 mV | ±2 µV/°C typ | 37 nV/√Hz @1 kHz, 9.2 µVpp | 115 / 210 mV (pos), 105 / 215 mV (neg) at 40 V | 520 / 965, 500 / 1030 mV | ±26 mA | 1.13 mA typ | 5.25 MHz, 20 V/µs | **(V−)+1.5 … (V+)** | `ti_tl074h.pdf` SLOS080W (Jul 2025) `[ds p.13–14]` |
| LM4562 | ±0.1 / ±0.7 mV | 0.2 µV/°C typ | 2.7 nV/√Hz | **not rail-to-rail**: ±14.0 V typ at ±15 V into 2 kΩ, ±14.1 into 10 kΩ → ≈ 0.9–1.0 V from each rail | ±13.6 typ / ±12.5 min at 600 Ω | +53 / −42 mA | 5 mA/amp (10 typ, 12 max total) | — | (V±) ∓ 2.0 V min | `ti_lm4562.pdf` SNAS326K `[ds p.3]` |

**Reaching ±10.5 V into 10 kΩ on ±11.4 V** `[calc]`: OPAx192 ±11.29 V, OPAx197 ±11.27 V, OPAx172 ≈ ±11.3 V, OPA2210 ±11.2 V, TL074H ≈ ±11.19 V (max-column) — all pass. **LM4562 reaches about ±10.4–10.5 V typical, with no margin and no guaranteed figure at this supply — reject**, also for its 72 nA max bias current and 5 mA per amplifier.

**OPAx197 specifics asked for** (`ti_opa2197.pdf`):

- Packages `[ds p.1]`: single in SOIC-8, SOT-23-5, VSSOP-8; dual in SOIC-8, VSSOP-8; **quad in SOIC-14 (D) and TSSOP-14 (PW)** — both confirmed.
- Output short circuit: "Continuous", footnote "Short-circuit to ground, one amplifier per package" `[ds p.5]`. So **an indefinite short of one output to ground is allowed**; with several outputs shorted at once the note about keeping the junction below 125 °C applies `[ds p.7 note 1]` and the 140 °C thermal shutdown is the backstop `[ds p.8]`. Isc ±65 mA typ. For jack outputs, a series resistor inside the feedback loop is still the right design.
- Input differential voltage: abs max **(V+) − (V−) + 0.2 V** `[ds p.5]` — i.e. no back-to-back input clamp diodes; the inputs can sit a full supply apart (the "differential input-voltage range to supply rail" feature, p.1). Common-mode abs max (V−) − 0.5 … (V+) + 0.5 V; input current ±10 mA.
- Capacitive load: "up to 1 nF" (p.1); characterised by overshoot-versus-CL curves with RISO = 0 / 25 / 50 Ω (Figures 27–28 `[ds p.16]`, application text recommends a 10–20 Ω isolation resistor). **No phase-margin number is tabulated** for OPAx197 or OPAx192; open-loop output impedance is 375 Ω at 1 MHz `[ds p.8]`.
- Bias current: ±5 typ / ±20 pA max at 25 °C; over temperature ±5 nA max, **±15 nA max for the PW (TSSOP) package** `[ds p.7]`.
- Input crossover: the offset is specified separately for VCM < (V+) − 3 V and VCM > (V+) − 1.5 V, with the band between left to typical curves `[ds p.7]`. On +11.4 V that band is **+8.4…+9.9 V** `[calc]`. The pitch stage's inputs sit at 0–5 V, well clear. A unity follower carrying +10 V would pass through it — harmless for a modulation CV, worth knowing for anything precise.

OPAx192 has the same abs-max table, the same short-circuit statement `[ds p.6]`, the same crossover structure and the same package list (quad in SOIC-14 and TSSOP-14, `[ds p.1]`).

TL074H: output short-circuit "Continuous … to ground, one amplifier per package" `[ds p.11]`. Its input range stops 1.5 V above the negative rail — on −11.4 V that is −9.9 V `[calc]`, so **do not use it as a unity follower for a −10 V signal; use it inverting** (inputs at a fixed potential).

### 3.2 Stock and price

| MPN | package | LCSC | JLC / LCSC stock | price @10 | DigiKey `[dk]` |
|---|---|---|---|---|---|
| **OPA2192IDR** | SOIC-8 | C110074 | 9,183 / 5,337 | **$0.96** | 0; $4.86 @10; 26 wk |
| OPA2192IDGKR | VSSOP-8 | C2876419 | 24,526 / 23,508 | $1.72 | 0; 2,500 expected 2027-06-10 |
| OPA4192IDR | SOIC-14 | C2057908 | 1,252 / 1,252 | $2.68 | 189; $7.86 @10 |
| OPA4192IPWR | TSSOP-14 | C2057935 | 78 / 0 | $9.64 | not checked |
| OPA2197IDR | SOIC-8 | C139363 | 583 / 0 | $1.23 | 0; $2.72 @10 |
| OPA2197IDGKR | VSSOP-8 | C2867268 | 142 / 136 | $3.17 | 0; 2,500 expected 2027-03-03 |
| **OPA4197IDR** | SOIC-14 | C2058532 | 4,163 / 2,742 | $2.84 | **4,523**; $4.09 @10 |
| OPA4197IPWR | TSSOP-14 | C2057327 | 358 / 358 | $9.62 | 0 |
| OPA2172IDR | SOIC-8 | C545167 | 2,340 / 2,248 | $2.06 | not checked |
| OPA4172IDR | SOIC-14 | C2057383 | 793 / 766 | $1.95 | not checked |
| OPA4172IPWR | TSSOP-14 | C1849436 | — / 1,162 | $2.70 | not checked |
| OPA2210IDRGR | WSON-8 3×3 | C2866278 | 2,775 / 2,775 | $3.70 | not checked |
| **TL074HIDR** | SOIC-14 | C2878713 | 9,492 / 9,330 | $0.27 @5 | not checked |
| **TL074HIPWR** | TSSOP-14 | C4370424 | 12,592 / 12,592 | $0.25 | not checked |
| TL072HIDR | SOIC-8 | C4370389 | 21,594 / 14,095 | $0.21 @5 | not checked |
| LM4562MAX/NOPB | SOIC-8 | C57367 | 2,381 / 1,577 | $1.66 | not checked |

All Active. Third-party "equivalents" appear in the same searches (Tokmas "OPA4197IPWR(TOKMAS)" C48586493, HTCSEMI, COSINE, RUNIC); they are different silicon under a similar name and are not recommended for the pitch path.

The TSSOP-14 versions of both precision quads are scarce and three times the price of the SOIC-14 — **plan on SOIC-14 for a precision quad.**

### 3.3 Recommendation

- **Dual (pitch stage, reference buffer): OPA2192IDR.** ±25 µV max offset is 0.03 cent; ±0.5 µV/°C max (D package, 0–85 °C) is 0.0006 cent/°C. It is also the cheapest precision part on the list at LCSC and the deepest in stock. `[calc]`
- **Quad: OPA4197IDR (SOIC-14)** where precision matters and four are wanted in one package — it is the one precision quad with stock at both LCSC (2,742) and DigiKey (4,523). ±100 µV / ±2.5 µV/°C max.
- **Quad for the four ±10 V modulation outputs: TL074HIDR or TL074HIPWR**, in an inverting stage. ±4 mV max offset is 0.02 % of a 20 V span and is absorbed by the same per-channel calibration; it costs a tenth of the OPA4197 and is the most available part in this report.

---

## 4. Instrumentation amplifier

Requirement restated: G = 1…2, ±11.4 V supplies, input 0.2–4.9 V with 1 kΩ in each leg, REF driven by an op-amp.

| part | CMRR at G = 1, DC–60 Hz, **min** | input operating range | → at ±11.4 V `[calc]` | Vos in / out, max | noise eNI / eNO (1 kHz) | input protection | Ib | BW (G = 1) | Iq | swing (10 kΩ) | source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **INA821** | **92 dB** (typ 105) | (V−)+2 … (V+)−2 | −9.4 … +9.4 V | 35 µV (D, DRG; 40 DGK) / 350 µV | 7 / 65 nV/√Hz | **±40 V** overvoltage range | 0.15 typ / 0.5 nA | 4.7 MHz | 600 / 650 µA | (V+) − 0.15 V | `ti_ina821.pdf` SBOS893D `[ds p.6–7]` |
| INA828 | 90 dB (typ 100) | (V−)+2 … (V+)−2 | −9.4 … +9.4 V | 50 µV (at G = 100) / 250 µV | 7 `[from the related-products table]` / — ; 0.14 µVpp in, 7.7 µVpp out | ±40 V | 0.15 / 0.6 nA | 2.0 MHz | 600 / 650 µA | (V±) ∓ 0.15 V | `ti_ina828.pdf` SBOS792A `[ds p.5–6]` |
| INA826 | 84 dB (typ 95) | **V− … (V+)−1** | −11.4 … +10.4 V | 150 µV / 700 µV | — / 110 typ (115 max) | ±40 V | 35 / 65 nA | 1 MHz | 200 / 250 µA | (V−)+0.1, (V+)−0.15 V | `ti_ina826.pdf` SBOS562G `[ds p.6–7]` |
| INA849 | 92 dB (typ 110) | (V−)+2.5 … (V+)−2.5 | −8.9 … +8.9 V | 35 µV / 500 µV | **1** / 45 | **none** — inputs limited to the rails ±0.5 V, 10 mA | 20 nA typ | 28 MHz | **6.2 typ / 6.6 max mA** (≈ 200 mW at ±15 V) | (V±) ∓ 0.15 V | `ti_ina849.pdf` `[ds p.4–6, p.19]` |
| AD8226 (A grade) | 86 dB (B: 90) | −VS − 0.1 … +VS − 0.8 | −11.5 … +10.6 V | 100 µV / 600 µV (B: 50 / 400) | 22 / 120 | to **+VS − 40 V / −VS + 40 V** | 20–27 nA `[from memory]` | ≈ 1.5 MHz `[from memory]` | 350 / 425 µA | −VS+0.4, +VS−0.7 V (10 kΩ); short-circuit only 13 mA | `lcscmirror_adi_AD8226.pdf` Rev. C, Chinese edition `[ds p.3–4]` |
| AD8421 (A grade) | 86 dB (typ 94), with 1 kΩ source imbalance | −VS+2.3 … +VS−1.8 | −9.1 … +9.6 V | 60 / 350 µV `[from memory]` | **3** / 60 | 40 V from opposite rail `[from memory]` | 1 nA class `[from memory]` | 10 MHz | **2 / 2.3 mA** | −VS+1.2, +VS−1.6 V | `lcscmirror_adi_AD8421.pdf` Rev. 0, Chinese edition `[ds p.3–4]` |
| AD8422 (A grade) | 86 dB (typ 94), with 1 kΩ source imbalance | −VS+1.2 … +VS−1.5 | −10.2 … +9.9 V | 60 µV / 300 µV (B: 25 / 150) | 8 / 80 | "40 V from opposite supply" | 0.5 typ / 1 nA (B: 0.2 / 0.5) | 2.2 MHz | 338 / 368 µA | (V±) ∓ 0.2 V | `lcscmirror_adi_AD8422.pdf` Rev. C `[ds p.1, 3–4]` |

Every part's input range comfortably contains 0.2–4.9 V on ±11.4 V. With G ≤ 2 and the output inside ±10 V, none of the input-stage headroom diagrams are approached `[calc; the Vcm-vs-Vout figures (INA821 Figs 51–54, INA828 Figs 48–51, INA826 Figs 41–44) were not individually read]`.

Source resistance: 1 kΩ per leg is harmless to all of them for DC (worst case INA826 65 nA × 1 kΩ = 65 µV; the offset *current* is what matters if the legs match: 5 nA max → 5 µV) `[calc]`. For AC common-mode, the 1 kΩ legs against the input capacitance mismatch is the limit, not the amplifier.

**Pinout.** INA821, INA826, AD8226 (and AD8421 / AD8422 `[from memory]`) share one footprint: 1 = −IN, 2–3 = RG, 4 = +IN, 5 = −VS, 6 = REF, 7 = OUT, 8 = +VS `[ds INA821 p.4, INA826 p.4, AD8226 p.1]`. **INA828 is different** (RG on 1 and 8, −IN 2, +IN 3, −VS 4, REF 5, OUT 6, +VS 7 `[ds p.3]`, the INA128/AD620 arrangement) and cannot be a drop-in alternate for the others.

Gain equations: INA821 G = 1 + 49.4 kΩ/RG; INA826 the same form `[from memory: 49.4 kΩ]`; INA828 1 + 50 kΩ/RG; AD8226 1 + 49.4 kΩ/RG; AD8421 1 + 9.9 kΩ/RG. Note AD8421's different constant if it is fitted as an alternate at G = 2.

### Stock and price

| MPN | package | LCSC | JLC / LCSC stock | price @10 | DigiKey `[dk]` |
|---|---|---|---|---|---|
| INA821IDR | SOIC-8 | C2060822 | 18 / 18 | $2.22 | product page not reached; list price $7.00 |
| **INA821IDGKR** | VSSOP-8 | C2870200 | 471 / 471 | $5.98 | 0; $5.08 @10; 26 wk |
| INA828IDR | SOIC-8 | C544342 | 1,286 / 1,128 | $2.41 | 0; $4.95 @10 |
| INA826AIDR | SOIC-8 | C38433 | 85 / 85 | $1.20 | not checked |
| INA826AIDGKR | VSSOP-8 | C51631 | — / 107 | $25.12 (anomalous) | not checked |
| INA849DGKR | VSSOP-8 | C4370731 | — / 7,006 | $4.31 | not checked |
| **AD8226ARZ-R7** | SOIC-8 | C34250 | 3,187 / 3,089 | $2.81 | 0; $3.18 @10; 48 wk |
| AD8226BRZ | SOIC-8 | C578657 | — / 48 | $5.83 | not checked |
| AD8422ARZ-R7 | SOIC-8 | C49482 | 2,307 / 2,307 | $6.62 | **383** (+139,000 factory); $6.49 @10 |
| AD8421ARZ-R7 | SOIC-8 | C392903 | 2,567 / 2,567 | $5.38 | not checked |

### Recommendation

**INA821** on the common SOIC-8/VSSOP-8 pinout: best guaranteed G = 1 CMRR of the protected parts (92 dB min), ±40 V input protection, sub-nA bias, rail-to-rail output. The only part of it with stock is the VSSOP-8 (**INA821IDGKR**, 471 at LCSC, $5.98).

Because the footprint is shared, the practical plan is a **SOIC-8 footprint populated with AD8226ARZ-R7** (3,089 at LCSC, $2.81, 86 dB min CMRR, same ±40 V-class protection, input range that includes the negative rail) **with INA821IDR as the preferred fit when it can be bought**, and AD8422ARZ-R7 as the fallback that DigiKey actually has (383). The CMRR difference (92 vs 86 dB) is 25 vs 50 µV per volt of common-mode `[calc]`; whether that matters depends on how much common-mode the 2 m cable really carries.

Not INA849 (no input protection, 6 mA), not AD8421 (2 mA, more input headroom needed, different gain constant) — both are low-noise parts solving a problem this node does not have. Not INA828 unless the footprint is committed to it alone.

---

## 5. Analog multiplier — AD633

File `lcscmirror_adi_AD633.pdf`, Rev. K (3/2015), 20 pages. In the extracted table a superscript "1" (the "tested on all production units" footnote) prints as a trailing digit; the values below have it removed (e.g. the table's "±21" is ±2 with note 1).

### 5.1 Datasheet facts

Specifications at 25 °C, **VS = ±15 V**, RL ≥ 2 kΩ; one column for both **AD633J and AD633A** — the grades differ only in temperature range `[ds p.3–4]`.

| parameter | typ | max | |
|---|---|---|---|
| transfer function | `W = (X1 − X2)(Y1 − Y2) / 10 V + Z` | | `[ds p.3]` |
| total error, −10 V ≤ X, Y ≤ +10 V | ±1 % FS | **±2 % FS** | i.e. ±200 mV of a 10 V full scale |
| total error, TMIN–TMAX | ±3 % FS | — | |
| scale-factor error (SF = 10.00 V) | ±0.25 % FS | — | |
| supply rejection, ±14…±16 V | ±0.01 % FS | — | |
| nonlinearity X (X = ±10 V, Y = +10 V) | ±0.4 % FS | ±1 % FS | |
| nonlinearity Y (Y = ±10 V, X = +10 V) | ±0.1 % FS | ±0.4 % FS | **Y is the more linear input** |
| X feedthrough (Y nulled, X = ±10 V) | ±0.3 % FS | ±1 % FS | |
| Y feedthrough (X nulled, Y = ±10 V) | ±0.1 % FS | ±0.4 % FS | |
| output offset voltage | ±5 mV | **±50 mV** | allow ≈ 0.5 ms after power-on |
| X, Y input offset voltage | ±5 mV | ±30 mV | |
| input CMRR, VCM = ±10 V, 50 Hz | 80 dB | 60 dB min | |
| input bias current (X, Y, Z) | 0.8 µA | 2.0 µA | |
| differential input resistance | 10 MΩ | — | |
| signal voltage range, differential and common-mode | — | ±10 V | at ±15 V supplies |
| output voltage swing | — | ±11 V min | at ±15 V supplies, RL ≥ 2 kΩ |
| output short-circuit current | 30 mA | 40 mA | duration: indefinite `[ds p.4]` |
| small-signal bandwidth (0.1 V rms) | 1 MHz | — | |
| slew rate | 20 V/µs | — | |
| noise spectral density | 0.8 µV/√Hz | — | |
| noise 10 Hz–10 kHz | 90 µV rms | — | 1 mV rms to 5 MHz |
| supply: rated performance | ±15 V | | |
| **supply: operating range** | **±8 V min** | **±18 V max** | also stated on p.1 |
| quiescent current | 4 mA | 6 mA | |
| abs max supply | — | ±18 V | so the operating maximum **is** the absolute maximum |
| abs max input | — | ±18 V, and "for supply voltages less than ±18 V, the absolute maximum input voltage is equal to the supply voltage" | `[ds p.4]` |
| temperature | AD633J 0…70 °C; AD633A −40…+85 °C | | |

**The SOIC-8 pinout is not the DIP pinout** `[ds p.5]`: SOIC (JR/AR) is 1 = Y1, 2 = Y2, 3 = −VS, 4 = Z, 5 = W, 6 = +VS, 7 = X1, 8 = X2. The DIP is 1 = X1, 2 = X2, 3 = Y1, 4 = Y2, 5 = −VS, 6 = Z, 7 = W, 8 = +VS. A footprint drawn from the DIP diagram will be wrong.

### 5.2 Range at ±12 V and ±11.4 V

The only data is **Figure 6, "Input and Output Signal Ranges vs. Supply Voltages"** `[ds p.6]` — a typical curve, two straight lines, read off the rendered page (my reading error ≈ ±0.2 V):

- output (RL ≥ 2 kΩ): ≈ 5.2 V at ±8 V, ≈ 9.5 V at ±12 V, 14 V at ±16 V → slope ≈ 1.1 V/V
- all inputs: 4 V at ≈ ±8.6 V, ≈ 8.4 V at ±12 V, flat at 12 V above ≈ ±14.8 V → slope ≈ 1.29 V/V

| supply | usable input (typ) | output swing (typ) | margin over a ±5.5 V signal `[calc]` |
|---|---|---|---|
| ±15 V | ±12 V (spec ±10 V) | ≈ ±12.9 V (spec ±11 V min) | — |
| ±12.0 V | ≈ ±8.4 V | ≈ ±9.5 V | 2.9 V in, 4.0 V out |
| **±11.4 V** | **≈ ±7.6 V** | **≈ ±8.9 V** | **2.1 V in, 3.4 V out** |
| ±10.8 V (−10 % rail) | ≈ ±6.8 V | ≈ ±8.2 V | 1.3 V in |

**Yes: ±5.5 V on X, Y and Z is inside the linear range at ±11.4 V, by about 2 V on the inputs — on a typical curve.** Nothing in the datasheet guarantees a range below ±15 V, and the accuracy table (2 % total error, 50 mV offset) is only stated at ±15 V. Design consequences:

- With X and Y limited to ±5.5 V the product term is only ±5.5 × 5.5 / 10 = **±3.03 V** `[calc]`. The fixed errors do not shrink with it: ±50 mV max output offset is 1.7 % of 3 V and ±200 mV max total error is 6.6 % `[calc]`. Plan an offset trim (datasheet Figure 11 `[ds p.7]`) or a firmware calibration of the stage, and put make-up gain after it or use the W→Z feedback divider of Figure 17 ("variable scale factor") to raise the scale.
- Put the signal that must be clean on **Y** (0.4 % max nonlinearity) and the control on X (1 % max).
- Bias current 2 µA max into any impedance: 2 mV per kΩ of source resistance `[calc]`. Drive X, Y and Z from op-amp outputs or ≤ 1 kΩ.
- 0.8 µV/√Hz is 20–40 dB noisier than everything else in the chain.

### 5.3 Stock, price, lifecycle

| MPN | package / grade | LCSC | JLC / LCSC stock | price | DigiKey `[dk]` |
|---|---|---|---|---|---|
| AD633JRZ-R7 | SOIC-8, 0–70 °C | C412448 | 59 / 59 | $16.59 @10 ($17.37 @1) | **0**; $14.26 @10; 33 wk |
| AD633ARZ-R7 | SOIC-8, −40–85 °C | C77810 | 76 / 74 | $26.35 @1, $22.35 @30 | **0**; $14.26 @10; 34 wk |
| AD633ARZ | SOIC-8 tube | C431243 | 34 / 10 | $26.76 @1 | not read |
| AD633JRZ | SOIC-8 tube | C24032 | 6 / 3 | $24.61 @10 | page listed at $17.95, stock not shown |
| AD633JRZ-RL / ARZ-RL | SOIC-8, 2500 reel | C650392 / C650391 | 0 / 0 | — | not checked |
| AD633JNZ / ANZ | PDIP-8 | C12616 / C578355 | 13 / 9; 0 | $35.73 | not checked |

Lifecycle: Active at DigiKey and "normal" at LCSC; **no clone or second source appears in the JLC library** under "AD633" or "analog multiplier" (all eleven hits are ADI). `[jlc]` Total stock found today across every SOIC line is roughly 175 pieces at JLC and none at DigiKey. **This is the supply risk of the whole list**: an active but thinly stocked, single-source part with a 33-week lead time. Secure the build quantity before committing the layout.

### 5.4 Alternatives

| part | why it does or does not replace AD633 | stock |
|---|---|---|
| ADI **AD835** | ±5 V supply only, ±1 V full scale, 250 MHz; needs its own ±5 V rails and 10:1 scaling each side. No. `lcscmirror_adi_AD835.pdf` `[ds p.1, 3]` | C578708 AD835ARZ-REEL7: 1,145, $19.74 |
| TI **MPY634KU** | true ±10 V four-quadrant, 10 MHz, better accuracy grades (K: ±1 % untrimmed class) `ti_mpy634.pdf` `[ds p.1–3]`; SOIC-16 wide; has the same ±15 V-rated range question | C1523457: 148, **$52.66** |
| ADI AD734 | 10 MHz, 0.1 % class `[from memory]`; DIP only in stock | C514236 AD734ANZ: 4, $43.40 |
| ADI AD534, MLT04 | TO-100 / DIP, mostly "stop_product" at LCSC | 0 |
| TI **LM13700MX/NOPB** (dual OTA) | two-quadrant gain cell, the classic Eurorack VCA; needs linearising and a V-to-I for the control, ~1 % THD class untrimmed `[from memory]` | C174050: 5,171, $0.69 |
| onsemi MC1496 | balanced modulator, four-quadrant but uncalibrated; needs level shifting | C7295: 6,001, $0.23 @50 |
| SSI2164 / V2164, THAT2180 | log-control VCAs — the audio-grade answer | none stocked at JLC |
| do it in the DAC | if one multiplicand is something the controller already knows, the product can be computed and sent on a spare DAC80508 channel; if one is a control voltage, a multiplying DAC (e.g. DAC8830-class with the signal on its reference) gives a 16-bit-linear two-quadrant multiply | DAC8830IDR C390085: 1,795, $7.96 |

No in-production part is a *better drop-in* than the AD633 for a ±10 V-class four-quadrant multiply at this supply; the alternatives are architectural. If the function is two-quadrant (signal × unipolar control), an LM13700 or a spare DAC channel removes the dependency on the scarcest part in the BOM.

---

## 6. Small parts

### 6.1 5 V regulator for the DAC and analog rail (input up to 13 V)

| MPN | Vin max (operating / abs) | Iout | accuracy | noise | package | LCSC | JLC / LCSC stock | price | DigiKey `[dk]` | source |
|---|---|---|---|---|---|---|---|---|---|---|
| **TPS7A4901DGNR** (adjustable 1.194–33 V) | 36 V / 36 V | 150 mA | VREF 1.176 / 1.188 / 1.212 V (≈ −1.0 / +2.0 %) | **15.4 µVrms** 10 Hz–100 kHz, 72 dB PSRR | HVSSOP-8 with pad | C16430 | 29,726 / 29,513 | $1.41 | 247; $2.77 @10 | `ti_tps7a49.pdf` SBVS121E `[ds p.1, 5–6]` |
| **LP2985A-50DBVR** | 16 V (new chip abs 18 V; legacy abs 16 V) | 150 mA | ±1 % (A grade); new chip ±0.5 % typ, ±1 % over load and temperature | 30 µVrms with 10 nF bypass | SOT-23-5 | C109382 | 16,063 / 16,060 | $0.28 @5 | product page not reached; list $0.56 | `ti_lp2985.pdf` SLVS522S (May 2025) `[ds p.1, 4]` |
| LP2985-50DBVR (standard grade) | as above | 150 mA | ±1.5 % (legacy) | 30 µVrms | SOT-23-5 | C74511 | 11,763 / 10,020 | $0.32 @5 | not checked | same |
| TPS70950DBVR | 30 V / 32 V | 150 mA | ±1 % (VOUT ≥ 3.3 V), "2 % over temperature" on p.1 | **190 µVrms** | SOT-23-5 | C96028 | 9,621 / 8,725 | $0.50 | not checked | `ti_tps709.pdf` SBVS186H `[ds p.1, 5]` |
| TPS7A2550DRVR | 18 V / 20 V | 300 mA | 1 % | not read | WSON-6 2×2 | C2876265 | 1 / **0** | $1.44 | not checked | `ti_tps7a25.pdf` SBVS372C `[ds p.1, 4]` |
| MIC5225-5.0YM5 | 16 V | 150 mA | ±1 % at 25 °C, ±2 % over temperature | not specified as low-noise | SOT-23-5 | genuine Microchip: **not in the JLC library**; only third-party "MIC5225-5.0YM5-TR-MS" (MSKSEMI) C55079763 | 2,745 | $0.39 @5 | not checked | `mchp_mic5225.pdf` `[ds p.1, 3]` |
| LT1761ES5-5#TRPBF | 20 V `[from memory]` | 100 mA `[from memory]` | — | 20 µVrms with bypass `[from memory]` | TSOT-23-5 | C655160 | 2,264 / 2,264 | $3.92 | not checked | datasheet BLOCKED |
| ADP7118AUJZ-R7 (adjustable) | 20 V `[from memory]` | 200 mA `[from memory]` | — | 11 µVrms `[from memory]` | TSOT-5 | C514355 | 2,023 / 2,023 | $2.18 | not checked | datasheet BLOCKED |
| L78L05ACD13TR / 78L05G-AB3-R | 30 V | 100 mA | ±5 % | ~40 µV `[from memory]` | SOIC-8 / SOT-89 (the UTC SOT-89 C71136 is a JLC **basic** part) | C7543 / C71136 | 300,741 / 283,993 | $0.065 / $0.078 | — | not banked |

**Recommendation: TPS7A4901DGNR set to ≈ 5.25 V.** It is the only way on this list to satisfy §1.4 with margin (a fixed 5.0 V part cannot), it is the quietest part with real stock, and 36 V input rating is three times the worst input. Divider: `VOUT = VFB × (1 + R1/R2)` with VFB = 1.185 V typ `[ds p.6]`; e.g. R1 = 34.0 kΩ, R2 = 10.0 kΩ → 5.21 V nominal, ≈ 5.16…5.33 V over the reference tolerance and 0.1 % resistors `[calc: 1.176 × 4.40 = 5.17; 1.212 × 4.40 = 5.33]`. That stays between the 5.01 V floor and the 5.5 V ceiling.

If a fixed SOT-23-5 part is preferred and the DAC is run in the 0–2.5 V configuration instead: **LP2985A-50DBVR** — 16 V rating meets the "≥ 16 V" request exactly for the legacy die and 18 V abs max for the new die; 13 V in leaves 3 V. (TPS70950 has more voltage margin but 190 µVrms of noise; MIC5225 is not genuinely available.)

Dissipation at 13 V in, 5.25 V out, ≈ 15 mA (DAC 6 mA + reference loads + logic): 0.12 W `[calc]` — fine for either package.

### 6.2 3.3 V from 5 V

| MPN | Vin max | Iout | accuracy | package | LCSC | JLC / LCSC stock | price | DigiKey `[dk]` |
|---|---|---|---|---|---|---|---|---|
| **TLV73333PDBVR** | 5.5 V (abs 6.0 V) | 300 mA | 1 % typ, 1.4 % max; stable with or without output capacitor | SOT-23-5 | C134139 | 55,217 / 55,215 | $0.096 @5 | 19,066; $0.125 @10 |
| LP5907MFX-3.3/NOPB | 5.5 V (abs 6 V) | 250 mA | ±2 %; < 6.5 µVrms; 82 dB PSRR at 1 kHz | SOT-23-5 | C80670 | 36,245 / 32,315 | $0.16 @5 | not checked |
| XC6206P332MR-G (Torex) | 6 V `[from memory]` | 200 mA `[from memory]` | ±2 % `[from memory]` | SOT-23-3 | C5446 (JLC **basic**) | 962,953 / 693,115 | $0.13 @5 | not checked |

Sources: `ti_tlv733p.pdf` SBVS235C `[ds p.1, 5]`; `ti_lp5907.pdf` SNVS798Q `[ds p.1, 4]`.

**TLV73333PDBVR.** If the 5 V rail is raised to 5.25 V (§6.1) it is still inside the 5.5 V operating limit with the 5.33 V worst case `[calc]`, but only just — **0.17 V of margin**. If that is uncomfortable, feed the 3.3 V regulator from the +12 V side with a second LP2985-33DBVR (16 V rated) instead; the load is microamps (DAC IIO 3 µA max plus the Schmitt buffer).

### 6.3 Triple Schmitt-trigger buffer at 3.3 V

Thresholds, TI SN74LVC3G17 (`ti_sn74lvc3g17.pdf` `[ds p.5]`, −40…125 °C columns identical to −40…85 °C):

| VCC | VT+ min / max | VT− min / max | hysteresis min / max |
|---|---|---|---|
| 2.3 V | 1.11 / 1.56 V | 0.58 / 0.87 V | 0.48 / 0.77 V |
| **3.0 V** | **1.50 / 1.87 V** | **0.84 / 1.14 V** | **0.56 / 0.87 V** |
| 4.5 V | 2.16 / 2.74 V | 1.41 / 1.79 V | 0.71 / 1.04 V |

There is no 3.3 V row; 3.3 V sits between the 3.0 V and 4.5 V rows. Interpolating linearly gives VT+ ≈ 1.63–2.04 V, VT− ≈ 0.95–1.27 V, hysteresis ≥ ≈ 0.59 V `[calc — interpolation, not a datasheet figure]`. Inputs tolerate 5.5 V regardless of VCC, and Ioff (partial power-down) is specified, so a powered cable into an unpowered module is safe for this part `[ds p.1, p.5]`.

Nexperia 74LVC3G17 (`lcscmirror_nexperia_74LVC3G17.pdf` Rev. 15, Aug 2023 `[ds p.6]`), at VCC = 3.0 V, −40…85 °C: VT+ 1.30 / 1.76 / 2.20 V; VT− 0.60 / 1.04 / 1.50 V; **VH 0.40 / 0.73 / 1.20 V** (min / typ / max). The Nexperia limits are looser than TI's; both exceed the 0.3 V requirement.

| MPN | package | LCSC | JLC / LCSC stock | price | DigiKey `[dk]` |
|---|---|---|---|---|---|
| **SN74LVC3G17DCUR** | VSSOP-8 (US8), 0.5 mm pitch, 2.3×2.0 mm | C68245 | 14,350 / 2,900 | $0.38 @5 | list $0.49; stock not shown on the page read |
| 74LVC3G17DC,125 (Nexperia) | VSSOP-8 | C458193 | — / 2,386 | $0.65 | not checked |
| 74LVC3G17DP,125 (Nexperia) | TSSOP-8, 0.65 mm pitch | C282359 | 906 / 906 | $0.62 | not checked |
| SN74LVC2G17DBVR + SN74LVC1G17DBVR | SOT-23-6 + SOT-23-5 | C10429 + (TI SOT-23-5 not found in stock; SN74LVC1G17DCKR SC-70 is C10425) | 63,293 + 11,260 (DCK) | $0.18 + $0.13 | not checked |
| 74LVC2G17GW,125 (Nexperia) | SOT-363 | C80500 | — / 80,535 | $0.074 @5 | not checked |

**SN74LVC3G17DCUR.** One package, tightest guaranteed hysteresis, 14 k at JLC. The 2G17 + 1G17 pair is the fallback with enormous stock and easier 0.95 mm-pitch soldering.

### 6.4 ESD array for the three 3.3 V SPI lines on the cable

| MPN | type | VRWM / VBR | C per line | leakage | IEC 61000-4-2 contact | package | LCSC | JLC / LCSC stock | price | source |
|---|---|---|---|---|---|---|---|---|---|---|
| **TPD4E1U06DBVR** | 4 unidirectional TVS to GND, no VCC pin | 5.5 V / 6.5 V min | 0.8 typ / 1 pF max | 10 nA max | ±15 kV | SOT-23-6 | C124691 | 11,797 / 11,795 | $0.36 @5 | `ti_tpd4e1u06.pdf` `[ds p.1, 5]` |
| TPD4E1U06DCKR | same | same | same | same | same | SC-70-6 | C194628 | 21,477 / 13,310 | $0.34 @5 | same |
| TPD4E05U06DQAR | 4 unidirectional TVS, flow-through | 5.5 V / 6.5–8.5 V | 0.42–0.5 pF | 0.01 typ / 10 nA max at 2.5 V | ±12 kV | USON-10 2.5×1.0 | C138714 | 50,420 / 27,115 | $0.10 @5 | `ti_tpd4e05u06.pdf` `[ds p.1, 6–7]` |
| TPD4E001DBVR | 4 rail-to-rail diode clamps + VCC TVS | VCC 0.9–5.5 V; VBR 11 V | 1.5 pF | **1 nA max** | ±8 kV | SOT-23-6 | C465736 | 4,984 / 4,600 | $0.37 @5 | `ti_tpd4e001.pdf` SLLS682P `[ds p.1, 5]`; DigiKey 2,236 `[dk]` |
| USBLC6-2SC6 (ST) | 2 lines + VBUS | — | 3.5 pF `[from memory]` | — | ±15 kV `[from memory]` | SOT-23-6 | C7519 | 37,779 / 34,275 | $0.16 @5 | not banked |
| SRV05-4.TCT (Semtech) | 4 lines rail-clamp + TVS | 5 V | 3.5 pF `[from memory]` | — | — | SOT-23-6 | C13612 | 25,953 / 25,950 | $0.16 @5 | not banked |

**TPD4E1U06DBVR.** At 2 MHz behind 82 Ω, capacitance is irrelevant (even 10 pF gives a 0.8 ns time constant `[calc]`), so choose on topology: it is a plain TVS-to-ground with **no VCC pin**, so a live cable cannot back-feed the module's 3.3 V rail through a clamp diode — which TPD4E001, SRV05-4 and USBLC6 all can. SOT-23-6 is easy to place at the connector. One spare channel.

### 6.5 Protection for a 0–5 V analog pair that must not leak

| MPN | type | leakage | C | working range | package | LCSC | JLC / LCSC stock | price | source |
|---|---|---|---|---|---|---|---|---|---|
| **BAV199** (as rail clamps) | dual series low-leakage diode | **3 pA typ, 5 nA max at 75 V, 25 °C**; 3 nA typ / 80 nA max at 150 °C | 2 pF typ | any rails | SOT-23 | onsemi BAV199LT1G C145516; Nexperia BAV199,215 C40919 | 400,945 / 400,940; 37,035 / 37,040 | $0.028 @20; $0.036 @20 | `lcscmirror_nexperia_BAV199.pdf` `[ds p.1, 3]` |
| TPD2E001DZDR / DRLR | 2 rail-to-rail clamps + VCC TVS | **±1 nA max** (VIO = GND…VCC) | 1.5 pF | VCC up to 5.5 V | SOT-143 / SOT-553 | C89411 / C150526 | 6,489 / 6,400; 5,886 / 5,925 | $0.37 / $0.34 @5 | `ti_tpd2e001.pdf` SLLS684I `[ds p.1, 5]` |
| TPD4E05U06 / TPD4E1U06 (one or two channels) | TVS to GND | 10 nA max (0.01 nA typ at 2.5 V) | 0.5 / 0.8 pF | VRWM 5.5 V — only 0.6 V above a 4.9 V signal | see §6.4 | | | | |
| **TPD1E10B06** (true bidirectional) | back-to-back TVS | **100 nA max** at 5 V | 12 pF | ±5.5 V VRWM, ±6 V breakdown min | X1SON-2 0402 / SOT-5X3 | DPYR C48260; DYAR C3712135 | 406 / 60; 11,986 / 5,745 | $0.06 @20; $0.18 @5 | `ti_tpd1e10b06.pdf` `[ds p.1, 5]` |
| PESD5V0S1BL,315 (Nexperia, bidirectional) | TVS | not read — typically tens of nA `[from memory]` | ~35 pF `[from memory]` | 5 V | DFN1006-2 | C84374 | 53,917 / 53,900 | $0.033 @20 | not banked |
| ESD321 | unidirectional TVS | 0.1 typ / 10 nA max | 0.9 pF | **VRWM only 3.6 V** — too low for 5 V | 0402 | — | — | — | `ti_esd321.pdf` `[ds p.1, 5]` |

A *bidirectional TVS* that is also pA-class does not exist on this list: the true bidirectional parts leak 100 nA max and carry 12–35 pF. **The low-leakage answer is BAV199 clamps to the rails behind the series resistance**, which is the classic arrangement: 3 pA typical, 2 pF, any clamp voltage. With 1 kΩ already in each leg and an instrumentation amplifier rated ±40 V at its inputs (§4), the BAV199s are a second line, and the node can also be clamped to the ±11.4 V rails rather than to 0/5 V so that the diodes never see forward bias in normal operation. Use **BAV199LT1G** (C145516). If an IEC-rated part is wanted at the connector as well, TPD2E001 (1 nA max) tied to the 5 V rail is the lowest-leakage choice; note it will clip anything above its VCC.

BAV199 note: the two diodes are in series (anode–cathode common on pin 3), which is exactly the rail-to-rail clamp connection; each has VF ≤ 0.9 V at 1 mA `[ds p.3]`.

### 6.6 BAT54S

Nexperia **BAT54S,215** (C47546): dual series Schottky, SOT-23, 30 V; VF ≤ 800 mV at 100 mA; **reverse current ≤ 2 µA at 25 V** `lcscmirror_nexperia_BAT54S.pdf` `[ds p.1, 3]`. JLC 365,876 / LCSC 361,100; $0.019 @20. Alternates: onsemi BAT54SLT1G C19726 (114,787 / 108,500, $0.016), LRC LBAT54SLT1G C12765 (343,734), JSCJ "BAT54S KL4" C8592 (224,278). Its µA-class leakage is why it is the clamp for supply and logic nodes and **not** for the analog pair in §6.5.

### 6.7 Three-position slide switch at the board edge

| MPN | circuit | mounting | rating | contacts | size | LCSC | JLC / LCSC stock | price | source |
|---|---|---|---|---|---|---|---|---|---|
| **SK13D07VG5** (SHOU HAN) | SP3T | THT **right-angle** (side-actuated), 5 mm lever | 50 V DC 300 mA; contact resistance ≤ 50 mΩ | brass | 12.8 × 4.7 × 4.5 mm | C393948 | 21,995 / 21,980 | $0.041 @20 | LCSC parameters + `lcscmirror_shouhan_SK13D07VG5.pdf` `[ds p.1]` |
| SK13D07VG2 / VG3 (shorter levers) | SP3T | THT right-angle | same | brass | — | C2681579 / C2681580 | 3,017 / 703 | $0.033 @20 | LCSC parameters |
| SK13D07L3B (XKB) | LCSC lists it as SPDT — **parameter conflicts with the "13" in the name; verify before use** | THT | 50 V 300 mA | phosphor bronze | 12.8 × 4.4 mm | C480351 | 17,148 / 17,145 | $0.11 @5 | LCSC parameters |
| **MSK13C02** (SHOU HAN) | SP3T | **SMD right-angle** (side-actuated), 1.4 mm high | 12 V DC 50 mA; ≤ 100 mΩ | beryllium bronze | 9.6 × 2.8 × 1.4 mm | C2681567 | 26,266 / 26,265 | $0.12 @5 | LCSC parameters + `lcscmirror_shouhan_MSK13C02.pdf` `[ds p.1]` |
| SS13D07VG4 (SHOU HAN) | SP3T | THT **vertical** | 50 V 300 mA | phosphor bronze | 12.8 × 4.4 × 8.7 mm | C2681578 | — / 28,360 | $0.039 @20 | LCSC parameters |
| OS103011MS8QP1 (C&K) | SP3T | THT (LCSC: "through hole"; the right-angle OS variant is the `MA` code `[from memory]`) | 0.1 A at 12 V DC | **copper alloy / brass, silver plated** | 12.6 × 4.3 × 8 mm | C221831 | 382 / 382 | $1.44 | `lcscmirror_ck_OS103011MS8QP1.pdf` `[ds p.1–2]` |
| JS203011SCQN (C&K) | **DP3T** | SMD vertical | 6 V DC 0.3 A; ≤ 70 mΩ | copper alloy, **silver plated** | 13 × 3.6 × 5.5 mm | C2799350 | 1,575 / 1,185 | $0.89 | `lcscmirror_ck_JS203011SCQN.pdf` `[ds p.1]` |
| SSSS213202 (Alps) | LCSC lists SPDT — not confirmed as 3-position | SMD | 6 V 300 mA | — | 8.5 × 3.5 mm | C115375 | 2,755 / 819 | $0.38 | LCSC parameters only |

All of these are **SP3T with one common and three throws (ON–ON–ON)**. An ON–OFF–ON function is the same switch with the centre throw left unconnected.

**Pick:** SK13D07VG5 for a through-hole right-angle part standing at the board edge (mechanically the strongest, deepest stock), or MSK13C02 if it must be SMD and low-profile.

**Caveat that the BOM cannot fix:** every 3-position slide switch found in stock has **silver-plated or bare brass/bronze contacts; none is gold.** These are rated for 50–300 mA and specify contact resistance at 100 mA. Switching small-signal capacitors means microamp-level, dry-circuit duty, where silver sulphide films are the known failure mode. The C&K parts are no better here (silver plated per their own datasheets). Options: accept it where the switched node is driven hard by an op-amp and a few hundred mΩ of drift is harmless; or use the slide switch only to set a logic level and do the capacitor switching with an analog switch IC. Marked `open — decided by how much contact resistance the switched node tolerates`.

---

## 7. Things I could not establish

| item | status | what decides it |
|---|---|---|
| DAC80508 REF-ALM trip voltage (how far below 5.0 V AVDD the ×2 / 2.5 V configuration keeps working) | not in the datasheet; forum threads blocked | bench sweep of AVDD, or run AVDD at 5.25 V and never need to know |
| DAC80508 `REFDIV-EN` reset value per variant ("0/1" in Table 13) | ambiguous | irrelevant if GAIN is always written |
| Whether SLASEL1D is still the newest DAC80508 revision | the `symlink` URL served it today with a Nov 2025 addendum | TI product page |
| AD633 guaranteed range below ±15 V | none exists; Figure 6 is typical | bench check at ±10.8 V rails with ±5.5 V inputs |
| DigiKey stock for the parts marked "not checked" | not fetched | re-query before ordering |
| Mouser stock for everything | blocked | — |
| LT1761, ADP7118, AD734, AD8421/AD8226 secondary figures | `[from memory]` or Chinese-edition datasheets | fetch the ADI PDFs from a network that can reach analog.com |
| INA Vcm-versus-Vout headroom plots at ±11.4 V | not read (table limits only) | read Figures 51–54 (INA821) if G or output range grows |
| Contact material fit of the slide switches | all silver/brass | see §6.7 |

---

## 8. Datasheets saved

All in `/tmp/parts/ds/`. `ti_*` files came straight from ti.com. `lcscmirror_*` files are the copies LCSC serves for the named part, used because the manufacturer's server was unreachable; they are the manufacturer's documents but **not necessarily the latest revision**. `ti_opa2197.pdf` also covers OPA197/OPA4197, `ti_opa2192.pdf` covers OPA192/OPA4192, `ti_dac80508.pdf` covers DAC70508/DAC60508, `ti_opa2172.pdf` covers OPA172/OPA4172, `ti_tl074h.pdf` covers the whole TL07x family.

Other files in that directory were written by other research tasks and are not listed here.

| file (in /tmp/parts/ds/) | bytes | pages | sha256 | source URL |
|---|---|---|---|---|
| `lcscmirror_adi_AD5676R.pdf` | 911157 | 35 | `8a157520f655cbaa902388671e51ab5f608c235f77fc2e34e90e1a7a89a1185c` | https://datasheet.lcsc.com/datasheet/pdf/887062a576c8f5975b4dfff0e995192d.pdf?productCode=C515876 |
| `lcscmirror_adi_AD5686R.pdf` | 1032460 | 31 | `ec441b37f028d60d88eec2be343e737ed93d13720500022765871923a85e4099` | https://datasheet.lcsc.com/datasheet/pdf/d57afea03e2ad4412e83dc33d0ff5718.pdf?productCode=C650108 |
| `lcscmirror_adi_AD633.pdf` | 1803686 | 20 | `051b79ca24f7e98749c27207ca7fb29e2800a47d0e57f78252c603813c52a2aa` | https://datasheet.lcsc.com/datasheet/pdf/8e9f097b1f27d148057d267860004f66.pdf?productCode=C412448 |
| `lcscmirror_adi_AD8226.pdf` | 707496 | 28 | `75fa858b228d05875c49d2469273491184dc767c1668a3167b34305fe03db571` | https://datasheet.lcsc.com/datasheet/pdf/3b71211be152c12003a0884aba9cf1eb.pdf?productCode=C34250 |
| `lcscmirror_adi_AD835.pdf` | 259438 | 14 | `9467874374ea88a8a3ef35b00f2cf10808da4ec92856970eb705089ff841b96e` | https://datasheet.lcsc.com/datasheet/pdf/8aad07233adfdc4604bd1f14d2c1be0d.pdf?productCode=C578708 |
| `lcscmirror_adi_AD8421.pdf` | 815953 | 28 | `cee2fa8289e5925e7e91c3860c3914ce4e763fa8f61b04884a203833fed36b2f` | https://datasheet.lcsc.com/datasheet/pdf/144c1077bee0f4b36a757a5149f2ae24.pdf?productCode=C392903 |
| `lcscmirror_adi_AD8422.pdf` | 2060991 | 28 | `818298826bdcaa0dcb6520781c37aad9ad3cb40a1809afd33944681ad192c681` | https://datasheet.lcsc.com/datasheet/pdf/fd20ad5ef34f60fe730980603ba0a47c.pdf?productCode=C49482 |
| `lcscmirror_adi_LT5400.pdf` | 250159 | 12 | `def92273a951c7be7a7c2a7f54eadde565dcf9657f9893ab9bf8f3036e41817b` | https://datasheet.lcsc.com/datasheet/pdf/d867c4a8d70bd8b69a551e8bc6722746.pdf?productCode=C879527 |
| `lcscmirror_adi_MAX5318.pdf` | 4359394 | 41 | `ea1dc96c2bf048661a7d67e93065f8f5277061ad64b34be18a5fc8e6a00e508d` | https://datasheet.lcsc.com/datasheet/pdf/591e4b35825c00003d58059a6cd2853d.pdf?productCode=C1554573 |
| `lcscmirror_alps_SSSS213202.pdf` | 553239 | 5 | `e1a2671b25f523a8283c6835f94faf2829e2c14c4f4b5695eac42015abe487da` | LCSC datasheet mirror, pdfUrl field of https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C-number of that part> |
| `lcscmirror_ck_JS203011SCQN.pdf` | 1588703 | 14 | `10dd6678b12c8e21a9b8be814e64380f671571d0ecbfa9ff99612bff6987e474` | LCSC datasheet mirror, pdfUrl field of https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C-number of that part> |
| `lcscmirror_ck_OS103011MS8QP1.pdf` | 3454943 | 7 | `96f8f741dec9336a05c73ffc78116f4aefba9c876e170b26f01505c80eb3cbc7` | LCSC datasheet mirror, pdfUrl field of https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C-number of that part> |
| `lcscmirror_nexperia_74LVC3G17.pdf` | 284177 | 17 | `04dcefb526e9ebe0b3e18f4c77e883a1ab268032dc3164b090441994c18158d5` | https://datasheet.lcsc.com/datasheet/pdf/febc6516d9eef6f4bdd7dd19112d3664.pdf?productCode=C458193 |
| `lcscmirror_nexperia_BAT54S.pdf` | 212253 | 9 | `0baaac4f52b05b5d41932c445eb8dddc636e464b1f717d11ee41b27ba1202fe7` | https://datasheet.lcsc.com/datasheet/pdf/3fa70e0d1f2c320a83604c0e0e47ce24.pdf?productCode=C47546 |
| `lcscmirror_nexperia_BAV199.pdf` | 208552 | 10 | `c09cdf672eb4274e137efcf7a0d4e34fc8de099a975cfe8efa3a5a3c560cdf81` | https://datasheet.lcsc.com/datasheet/pdf/ee468f529f7f0290ab6d8e07859261a3.pdf?productCode=C40919 |
| `lcscmirror_shouhan_MSK13C02.pdf` | 787460 | 4 | `8e893ab9bdba4d93b28b60cf8d4ac1c4615afb10a0e3ca4f745019a238b83d50` | LCSC datasheet mirror, pdfUrl field of https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C-number of that part> |
| `lcscmirror_shouhan_SK13D07VG5.pdf` | 1215694 | 4 | `5687a122e4f832a7cdfbfc8c82545dff0cbb32f09a3a813efbb67c3f38c0b8ad` | LCSC datasheet mirror, pdfUrl field of https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C-number of that part> |
| `lcscmirror_shouhan_SS13D07VG4.pdf` | 564407 | 4 | `8124fe3b9411cb2f4fd1ae0dde057584314d3afe966a04e8bfbfd590895ad295` | LCSC datasheet mirror, pdfUrl field of https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C-number of that part> |
| `lcscmirror_vishay_ACASA.pdf` | 151681 | 9 | `b98d819bbf63b4406bb5533683571499670f8c289dbe5ca415541e597a76de48` | https://datasheet.lcsc.com/datasheet/pdf/a157b13a77ec6bb8d68b3e417d716c2f.pdf?productCode=C1513443 |
| `lcscmirror_vishay_MORNTA.pdf` | 93326 | 4 | `2c40d064794d320c458704b81deec3168a876364de5c6f442516e5e79f92cd12` | https://datasheet.lcsc.com/datasheet/pdf/cb9db7db273b1442eda96eddefa46866.pdf?productCode=C1731057 |
| `lcscmirror_vishay_MPMT.pdf` | 100191 | 3 | `c10b90b5b0a94aa0b918bdb60f18daf39c050c3a71cd9585971019588aa9a64c` | https://datasheet.lcsc.com/datasheet/pdf/baf57508f04a7b18933d4c6edc2af88f.pdf?productCode=C2654068 |
| `lcscmirror_xkb_SK13D07L3B.pdf` | 126407 | 1 | `b63d01241351e13dff7faa5ef07fba93a88ace24815fb58e313810bdd3c768b1` | LCSC datasheet mirror, pdfUrl field of https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=<C-number of that part> |
| `mchp_mic5225.pdf` | 220884 | 9 | `88f7031171a8d79f88594d386afd74e99d0b0d0bac62b0b45a653b6de1217c21` | https://ww1.microchip.com/downloads/en/DeviceDoc/mic5225.pdf |
| `susumu_rm_series.pdf` | 1004705 | 8 | `354de18056ea5515e41df34670609b73eec47180a7ff149df325320b1f6ad6b6` | https://www.susumu.co.jp/common/pdf/n_catalog_partition02_en.pdf |
| `ti_dac80508.pdf` | 5169528 | 59 | `a4a910a06ce5fec959f483a8688a248514f76b704d1a4a86e472bdf191ff6eb1` | https://www.ti.com/lit/ds/symlink/dac80508.pdf |
| `ti_dac8568.pdf` | 2074122 | 72 | `d1ab4f63d58b4e3b7871dfa0b83fe379b8ae7313d645758bc1bf06a2e37a4455` | https://www.ti.com/lit/ds/symlink/dac8568.pdf |
| `ti_esd321.pdf` | 1676499 | 25 | `a1483d13a4f0a3f46225b11d34eb42e86f72b68c8c9d7cc7753a3c72315475da` | https://www.ti.com/lit/ds/symlink/esd321.pdf |
| `ti_ina821.pdf` | 2475486 | 50 | `75c8413a0d14ec22ec826acd22159a69c0ad817855b2d9762fce30a569273b6f` | https://www.ti.com/lit/ds/symlink/ina821.pdf |
| `ti_ina826.pdf` | 2368601 | 51 | `97e81df831a52767c13ac76d4060799b341ae97d2da0088029249eaa3b828146` | https://www.ti.com/lit/ds/symlink/ina826.pdf |
| `ti_ina828.pdf` | 1763556 | 40 | `6f3ae5a81e3d3eb9d06727eb286fa89a7f6512b857b034ec92e9719ef56995e5` | https://www.ti.com/lit/ds/symlink/ina828.pdf |
| `ti_ina849.pdf` | 2944493 | 38 | `62752729f516c9f484ce52cac5b8254bd1fc66fdd17270f1ee83f32497cad943` | https://www.ti.com/lit/ds/symlink/ina849.pdf |
| `ti_lm4562.pdf` | 1325006 | 43 | `7a5540b028577b5d272ec56d8cbef28020ec039d9620205dfede3e5f7727e5c8` | https://www.ti.com/lit/ds/symlink/lm4562.pdf |
| `ti_lp2985.pdf` | 10385978 | 43 | `29a9758cb28a12c1990cb8dba96cb792554906f00fe625aa310bc6cd6ea3f26f` | https://www.ti.com/lit/ds/symlink/lp2985.pdf |
| `ti_lp5907.pdf` | 2134720 | 52 | `f5deda2f0cd6f251622fa0fbb57fd0ddff831b797f96b9a0a53ed35059e1c4ba` | https://www.ti.com/lit/ds/symlink/lp5907.pdf |
| `ti_mpy634.pdf` | 1068889 | 19 | `ab3b2af4bd1bc713b3fc2b38594553bba3fda32f3db56cb6703a4b62ca9234bc` | https://www.ti.com/lit/ds/symlink/mpy634.pdf |
| `ti_opa2172.pdf` | 4417728 | 61 | `a7b0b0c3baf02b2aba1423eb7c300f68c874628b869c5cde4ea85c98d091ec82` | https://www.ti.com/lit/ds/symlink/opa2172.pdf |
| `ti_opa2192.pdf` | 3340107 | 61 | `3c01472f1a6a157c7503f5a07083d19359bd7641bc0971f60aafd572141a87f0` | https://www.ti.com/lit/ds/symlink/opa2192.pdf |
| `ti_opa2197.pdf` | 2174683 | 56 | `27653a7d5e965cbb2d23f7998919ebd774efd5cd3e126b8f0881469ae91166fd` | https://www.ti.com/lit/ds/symlink/opa2197.pdf |
| `ti_opa2210.pdf` | 2670602 | 46 | `dd16dda789ca9d69058707cb99022d94b16c2505f9ba301e3e57250611a51dc0` | https://www.ti.com/lit/ds/symlink/opa2210.pdf |
| `ti_res11a.pdf` | 5132848 | 56 | `4fd07aedeabefea04a2f27c89c3b1b0e631bb06c11c2669b3390a0f7b4e3a6f2` | https://www.ti.com/lit/ds/symlink/res11a.pdf |
| `ti_res21a.pdf` | 5281848 | 50 | `0f484f61d081017a527e29f23033ab437476ea9fc99fab5dc60e3f208192ded6` | https://www.ti.com/lit/ds/symlink/res21a.pdf |
| `ti_sn74lvc1g17.pdf` | 3016224 | 53 | `008258178704e94bd61b81ca2bf082cc16c0ba765e1afaab6a1019812e1b27b9` | https://www.ti.com/lit/ds/symlink/sn74lvc1g17.pdf |
| `ti_sn74lvc2g17.pdf` | 2494476 | 41 | `74b10a9dcc8d1e11ff298cca990e80cb82a74eeba86423efeec241ac24f10156` | https://www.ti.com/lit/ds/symlink/sn74lvc2g17.pdf |
| `ti_sn74lvc3g17.pdf` | 851618 | 27 | `bcb966e7fbb682bb7f330c544326e32865abd9eb87c5ce7b6606f3447cb4a84c` | https://www.ti.com/lit/ds/symlink/sn74lvc3g17.pdf |
| `ti_tl074h.pdf` | 6081377 | 89 | `fe3d275e497ff4d08cb4f3e5e32f762ae8bd12fd6065e085ad69916265a58f9a` | https://www.ti.com/lit/ds/symlink/tl074h.pdf |
| `ti_tlv733p.pdf` | 1064412 | 39 | `5af1ef361f574c01de9c5fa6d890a2f191894ab3cecd9183d2000d97df4ea77c` | https://www.ti.com/lit/ds/symlink/tlv733p.pdf |
| `ti_tlv761.pdf` | 1768484 | 32 | `fb909a9169d6d47910d08fd616819596930f15782d7f21eee9d6954065f960da` | https://www.ti.com/lit/ds/symlink/tlv761.pdf |
| `ti_tpd1e10b06.pdf` | 2368946 | 33 | `62f83175c720f1b81789501a5b895f9ea5817647bf5bd639ee39bfbfebb43db3` | https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf |
| `ti_tpd2e001.pdf` | 1799962 | 27 | `b648c5d12f3e5b48c4b8ce3a9c4d5c4f1d40abb084d097e88465ba2f48d98d79` | https://www.ti.com/lit/ds/symlink/tpd2e001.pdf |
| `ti_tpd2e2u06.pdf` | 785929 | 23 | `a133b86ea3d3c3d34667339b92d3b5e98d541d10e9775d63e7cdfa153794f4ed` | https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf |
| `ti_tpd4e001.pdf` | 1493613 | 32 | `e10f97586a1aa314c9e379a2afa0e8ce2c00e3428f53497b81164d52e121b677` | https://www.ti.com/lit/ds/symlink/tpd4e001.pdf |
| `ti_tpd4e05u06.pdf` | 2800803 | 39 | `798ab5d3cf58d18abb1de446de304b402e794f10dbdba0d04bc40ea256002df8` | https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf |
| `ti_tpd4e1u06.pdf` | 1301015 | 27 | `660abb5e6cedbf35e16ec865510f0e628dd2c101ff5de20bcf1500d035553909` | https://www.ti.com/lit/ds/symlink/tpd4e1u06.pdf |
| `ti_tps709.pdf` | 2270319 | 43 | `79ca23bb0ca882fe1b126f13b7e416ff3e200b0108520e01554da85c473a3d67` | https://www.ti.com/lit/ds/symlink/tps709.pdf |
| `ti_tps7a20.pdf` | 8987733 | 63 | `c01cf6ec61df34b6f42d989b25dd16a5aa8c0d080a528a900bdaa1a062158554` | https://www.ti.com/lit/ds/symlink/tps7a20.pdf |
| `ti_tps7a25.pdf` | 3705580 | 37 | `2a155d346aee934461ad3f6660ce4b4e2d66ee09932524f86d131252aeaa1aca` | https://www.ti.com/lit/ds/symlink/tps7a25.pdf |
| `ti_tps7a49.pdf` | 1850802 | 39 | `f98168c5f4fc333de504673864ed21a04ac1ca2b022c202fccda4a6063a7322c` | https://www.ti.com/lit/ds/symlink/tps7a49.pdf |
| `vishay_acas.pdf` | 158486 | 9 | `865f220b43c1ade279426dc38d393b0b5365e4a752f246f86b73ab35c01fc43a` | https://www.vishay.com/docs/28770/acasat.pdf |
| `vishay_mpm.pdf` | 119298 | 4 | `5483e89f52aa25304843cde4c8b51478fd197b59e6c316e48bb9a6b8e65e0609` | https://www.vishay.com/docs/60001/mpm.pdf |
| `vishay_orn.pdf` | 130946 | 4 | `06cd0934defe357fbc4a7c10dfcfeb901cd063abdc5dbc3bc76abbc8e9fa2b74` | https://www.vishay.com/docs/60005/orn.pdf |
