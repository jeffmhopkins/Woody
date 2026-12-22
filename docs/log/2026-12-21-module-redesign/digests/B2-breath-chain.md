# B2 — The module's analog breath chain: what it must do, and why the old design is what it is

Digest of the repo at `e00c420d` (2026-11-24). Sources read: `docs/decisions/0003-breath-sensing-path.md`
(all), `hardware/interfaces/breath-sense-link/**`, `hardware/module/breath-receive-stage/**`,
`hardware/module/breath-output-stage/**`, `hardware/module/breath-response-shaper/**`,
`hardware/module/panel/panel.md`, the breath entries of `config/figures.yaml`, GitHub issue #32 and its one
comment, `ROADMAP.md` (E2/E10/E11/M8 rows), plus the breath passages of ADR 0004, 0006, 0024, 0026 that those
pages cite. `docs/review/`, `docs/log/`, `docs/research/` were NOT read.

Conventions: "ADR 0003 §X" = section heading in `docs/decisions/0003-breath-sensing-path.md`. `RX` = `hardware/module/breath-receive-stage/breath-receive-stage.md`. `LINK` =
`hardware/interfaces/breath-sense-link/breath-sense-link.md`. `OUT` = `hardware/module/breath-output-stage/breath-output-stage.md`.
`SHAPER` = `hardware/module/breath-response-shaper/breath-response-shaper.md`. `[inferred]` marks my own inference.

---

## 0. The chain in one picture (old design, current state)

```
INSTRUMENT (frozen)                                 2 m Cat5        MODULE (to be redesigned)
MPXV4006DP -> 1/2 OPA2197 follower (+12 V single supply) -> R1 1k ---- pin 1 BREATH_SENSE -> R3 10k 0.1% -> IN-
   VS = REF5050 5.000 V, buffered                                                                 BAV99 clamps to +-12 V, both legs
analog star (sensor GND pin) ------------------------------> R1b 1k -- pin 2 AGND_SENSE  -> R2 10k 0.1% -> IN+
TVS PESD12VL1BA on each leg to PWR_GND at J-UMB                                  C_cm 68 pF x2 (matched) to AGND_MOD
                                                                                  C_diff 680 pF fixed (+3.9 nF, +10 nF via TMUX6112)
                                                                                  R4, R5 1 M to AGND_MOD (bias return)
INA828, R_G 42.2k (G 2.185 raw, 2.16106 effective), REF = buffered TRIM-BREATH-ZERO (0..+1.0 V from DAC_AVDD)
   Vout = -2.16106*(BREATH - AGND) + V_REF : 0 V at rest, -9.94 V at 6 kPa
-> RESPONSE SHAPER (U-RESP OPA2197: /2 inverting with diode branch on POT-RESP wiper, then x2 inverting; x1 at centre click)
-> POT-GAIN 50k lin + R-GAIN-FLOOR 7.15k (0.125..1.0), buffered -> R-IN 10k -> inverting summer R-FB 40.2k (x4.02)
   + POT-OFFSET 10k lin (DAC_AVDD .. AGND) via R-OFF 21.0k ; fixed -12 V leg 2 x 47.5k with 1 uF to AGND at the midpoint
-> BAV99 jack clamp -> R-OUT-PROT 1k -> C-OUT-BREATH 10 nF -> BREATH jack (PJ398SM)
   summer output also -> 100k/10k divider -> U-REF-BUF B + MMBT3904 current sink -> LED-BREATH
```
(RX §The circuit; OUT §The circuit; SHAPER drawing.)

Polarity: breath on IN−, so the in-amp output goes NEGATIVE with breath; the shaper is net non-inverting; the
output summer inverts, so the jack goes POSITIVE with breath (RX §`REF` carries a trimmer; SHAPER §Settled before
layout, "Polarity, end to end"; `breath-receive-stage/notes.md` §The polarity question).

---

## 1. The signal arriving on umbilical pair 1/2

### 1.1 What it is

| Property | Value | Source |
|---|---|---|
| Conductors | `J-UMB` pin 1 = `BREATH_SENSE`, pin 2 = `AGND_SENSE`, one twisted pair (T568B pair 1/2) | LINK §Interfaces, §The sheet; ADR 0004 line ~1004 |
| Sensor | MPXV4006DP, 0–6 kPa, ratiometric: `Vout = VS × (0.1533·P + 0.053)`, VS = 5.000 V (REF5050IDR buffered by ½ OPA2197) | ADR 0003 §Sensor, §The sensor runs from a precision reference; `sensor-full-scale` |
| Slope | 0.7665 V/kPa at VS = 5 V | `breath-sensor-slope` |
| Rest level (pedestal) | **0.265 V typical; spec band 0.152 / 0.265 / 0.378 V** (datasheet `V_off` min/typ/max, p.4) | `sensor-full-scale`; RX §`REF` carries a trimmer |
| Full scale (6 kPa) | **4.86 V** (4.864); span 4.6 V | `sensor-full-scale` |
| Realistic playing top | `breath-working-point` is **DISPUTED**: candidates 2.8 kPa (sensor 2.411 V), "0–5 kPa", 3–4 kPa. Decided by ROADMAP E2 (manometer teed at P1). All module numbers are computed at the 2.8 kPa candidate | `config/figures.yaml` `breath-working-point`; OUT §What it has to do |
| Driver | ½ OPA2197 follower on single +12 V (`INST_POS12`/`AGND_INST`), so the signal is unipolar positive w.r.t. `AGND_SENSE` | ADR 0003 §The breath buffer moves to +12 V |
| Source impedance | **1 kΩ 1 % in EACH leg** (R1 in the signal leg, R1b in the return leg; Panasonic ERJ-P08F1001V anti-surge 1206, 0.66 W). The return leg is the sensor's own GND pin through R1b, not a low-impedance ground | LINK §Component values, §`R1` is a 1206, and it has a twin; LINK bom `R-SER-BREATH-INST` |
| Shunt at instrument connector | PESD12VL1BA TVS on each leg to `PWR_GND`: 19 pF typ at 0 V, ~13.7 pF at 4 V, 50 nA max leakage at 12 V. The two legs sit at different bias so their capacitances never match | LINK bom `D-TVS-BREATH`; `breath-sense-link/sim/README.md` |
| Instrument-side filtering | **None across the pair.** Only 470 pF on the sensor's `VOUT` ahead of the buffer (NXP Figure 3). "Do not add a cap at `R-SER-BREATH-INST`" | LINK §NXP's Figure 3; LINK §Two things this drawing settles, point 2 |
| Cable capacitance | ~200 pF assumed for 2 m | ADR 0003 §Impedance and bandwidth are non-problems |
| Common mode | `AGND_SENSE` carries no power current. The module's ground differs from instrument ground by the power-return drop on `PWR_GND`: ADR 0003's table gives 16.8 / 33.7 / 58.9 mV at 100 / 200 / 350 mA through 0.168 Ω (2 m of 24 AWG); it moves with LED animation. Since ADR 0027 the instrument's supply is isolated (`U-ISO`), which I did not read [the residual is cited in OUT as 9.7 mV of rail movement at the header] | ADR 0003 §The failure mode is a shared conductor; OUT §Why −12 V is acceptable |
| Required link CMRR | **58.5 dB** from DC to the top of the selected band. Its derivation "is not in the corpus"; LINK says a review reconstructed it as 58.9 mV held to 1 LSB of 10 V/16 bit at the in-amp output | LINK §Two parts this drawing was missing |
| Sensor bandwidth | Datasheet family figure 1.0 ms 10–90 % response (from the MPXV7007DP sheet; the MPXV4006DP sheet states none). Old ADR text: "~159 Hz of real bandwidth"; the 2026-10-04 amendment models it as one pole τ = 455 µs, 350 Hz. Small-signal speed is unmeasured — E2 | ADR 0003 §Amendment 2026-10-04 "On the owner's small-signal point" |
| Sensor noise | **No datasheet figure.** Sim assumes NXP AN1646 (measured on MPX5006): 3.70 µV/√Hz white at the sensor, called an upper bound in the breath band. E11 measures | `breath-output-stage/sim/README.md` §noise; `breath-jack-noise` `conditional_on` |
| Sensor accuracy / drift | ±2.46 % V_FSS with auto-zero and within ±5 °C of the zero temperature; ±5.0 % without. No `TcOffset` value in the datasheet; the old "0.5 mV/K" is unsourced | RX §Commissioning "The zero afterwards is the sensor's"; LINK bom `U-BREATH` |
| Acoustic content | Tube pipe modes at 214 Hz (open) / 429 Hz (mouth sealed) and odd harmonics near 640 Hz, 1.07 kHz, 1.5 kHz; damped only by the PTFE restrictor. Since #36 the external tube is the player's and its length is not a design figure | ADR 0003 §The cost…; §Amendment 2026-10-04 (#32) and (#36) |
| Instrument absent | Pair floats; module must give its in-amp inputs a DC path (the 2 × 1 MΩ) | ADR 0003 §"The pulldown is deleted…" |
| Faults the pair must survive | Sustained +12 V on `BREATH_SENSE` (designed-safe: buffer runs from +12 V; R1 dissipates 139 mW); 10/100 crossover cable puts BREATH/AGND onto +12 V/PWR_GND | ADR 0003 §The breath buffer moves to +12 V; ADR 0004 lines ~974–986 |

### 1.2 The fallback sensor changes the arriving signal (not fitted)

If no MPXV4006DP can be bought, the MPXV7007DP is fitted with an offset-and-gain stage at the instrument buffer.
The arriving signal then has the **same slope (0.7662 V/kPa)** but a **0.660 V pedestal (band 0.197–1.123 V)** and
5.257 V at 6 kPa (4.80–5.72 V). The module change is `R-ZERO-TOP` 42.2k → 8.25k so the zero trimmer reaches 2.65 V
worst case (null needed 0.43–2.43 V, 1.427 V typical). Everything after the in-amp is unchanged. Owner,
2026-10-03: "Buy now + study fallback" (ADR 0003 §Sensor amendment; LINK §Fallback: MPXV7007DP).
**A redesigned module should give its zero trim at least 0 → ~2.7 V of reach at `REF`-equivalent if it wants the
fallback to stay a resistor change [inferred].**

### 1.3 Why the path is analog end to end

- **The reason recorded in ADR 0003 is steps, not latency.** ADR 0003 §Breath output is analog, sent
  differentially: "Breath is the one channel where output steppiness reaches the ear: it modulates continuously,
  usually into a VCA, so staircase ripple becomes amplitude modulation… **So the breath CV never gets digitised on
  its way to the jack.**… Zero steps, by construction, at any rate."
- **Latency is explicitly NOT the reason.** ADR 0003 §The latency budget: the transducer dominates (~1 ms); "Going
  fully analog would save roughly 400 µs against a 1 ms floor." §Context: "The initial instinct was to keep breath
  analog end to end… on the grounds that digitising would cost resolution and speed" — the ADR then argues that
  ground is weak, and keeps analog for the steppiness reason.
- **Side benefit:** the SPI link drops from ~6.8 MHz to 2 MHz, cancelling RS-485 and the sub-10 µs DAC settling
  requirement (ADR 0003 §It pays for itself on the digital link).
- **Attribution:** I found **no dated owner quote** in the files read saying "keep breath analog". The ADR
  attributes the "initial instinct" to nobody by name; treat "analog end to end" as an Accepted-ADR decision, not a
  quoted owner statement. [inferred: the instinct is the owner's.]
- **Internal tension in ADR 0003 (both live):** its `## Decision` still reads "Analog sensor → fast external SAR
  ADC → firmware → DAC → analog scaling → jack", while the later section says breath never passes the DAC. The
  later section, ADR 0006 line 20 ("Breath never enters the digital path on its way out") and every hardware page
  agree on analog. ADR 0006 §Breath knobs still says "Firmware still shapes the response curve upstream of the DAC"
  — true only for the digital copy.
- **What analog gives up:** firmware curve shaping and firmware ambient-zero on the jack (ADR 0003 §What the
  analog path gives up). The curve was later restored in analog by `POT-RESP`.
- **One zero authority per representation:** the jack is zeroed by a commissioning trimmer plus the panel OFFSET
  knob; firmware zeroes only its own ADC copy. A DAC-driven `REF` (old DAC ch 6) was deleted because firmware
  "was correcting a signal it cannot measure" (ADR 0003 §Ambient zeroing).

---

## 2. The transfer function the module must realise

### 2.1 Stage by stage (nominal, old design)

| Point | Rest | 2.8 kPa "hard blow" candidate | 6 kPa | Source |
|---|---|---|---|---|
| Sensor / pair differential | 0.265 V | 2.411 V | 4.864 V | OUT §What it has to do |
| In-amp output (pedestal nulled) | 0.00 V | **−4.64 V** | **−9.94 V** (`inamp-full-scale`) | same; `inamp-full-scale` |
| `BREATH_SHAPED`, curve at centre | 0.00 V | −4.63 V (×0.998) | ×0.991 | SHAPER sim README |
| Jack, GAIN at noon (2.156×), OFFSET at its zero | ~0 V | **9.96 V** | clips (from in-amp −5.56 V, 1.20× a hard blow) | `breath-output-stage/sim/README.md` `chain-centre` |

In-amp: `Vout = −2.16106·(V_BREATH − V_AGND) + V_REF`. Raw `G = 1 + 50k/42.2k = 2.18483`; ×`1M/(1M+11k)` =
**2.16106 effective**. Using the raw gain is "the recorded way to get this wrong" (`inamp-full-scale`; RX bom
`U-DIFFRX`). Gain sized so 4.6 V of sensor span → 9.94 V; the 0.6 % shortfall is left to the GAIN knob (LINK §The
gain, derived).

Sensor-to-jack gain as commissioned: ×4.66 (2.16106 × 2.156) → **about 3.57 V/kPa at the jack** [calc: 0.7665 × 4.66].

### 2.2 GAIN pot

- **Range 0.5× to 4×** (simulated 0.503× / 2.156× at noon / 4.020×) applied to the in-amp output (OUT §What it has
  to do; sim `gain`). ADR 0006 line 14: "GAIN 0.5–4×, OFFSET ±5 V".
- Implementation: 50 kΩ **linear** pot as an attenuator with `R-GAIN-FLOOR` 7.15 kΩ under it (0.125…1.000),
  **wiper buffered** by ½ OPA2197, then a fixed ×4.02 inverting summer. Not a feedback rheostat — that couples
  gain and offset (OUT §Gain).
- Floor at 0.5× is deliberate: "Without it the knob reaches zero gain, which is a mute nobody asked for."
- Linear taper is deliberate: gain is linear in rotation; the working gain 2.16× lands at p = 0.47 (noon). A log
  track would put it three-quarters round (OUT §Settled 2026-09-30).
- **Order is gain first, then offset** (ADR 0006 §Breath knobs are analog) — and the pedestal must be nulled ahead
  of the gain pot or the knobs interact (RX §Why `REF` is trimmed rather than grounded; the Yamaha WX5 manual is
  cited as a shipping example of the interaction).

### 2.3 OFFSET pot

- **Bipolar, nominally ±5 V at the jack, clockwise positive**: −4.89 V full CCW, +5.06 V full CW (sim −4.88 /
  +5.03), **+0.61 V at mechanical centre**, and **true 0 V about 19° counter-clockwise of centre** (p = 0.432 of
  280°) (OUT §Offset table; sim `offset`).
- **Centre is NOT zero in the old design**, because the 10 kΩ wiper is unbuffered (2.5 kΩ source at centre in
  series with `R-OFF` 21.0 kΩ). Therefore **`POT-OFFSET` has no centre detent** ("A centre detent would therefore
  click ~19° away from actual zero, which is worse than no detent"). A detent would need the wiper buffered first.
- **Live disagreement:** the BOM row's *description* is "Panel breath OFFSET - bipolar, zero at centre" while its
  *notes* say "THE WIPER IS UNBUFFERED AND ITS TRUE ZERO IS NOT AT CENTRE" (`breath-output-stage/bom.csv`
  `POT-OFFSET`). ADR 0006's summary table says "offsettable ±5 V". The page (OUT) owns the number: zero is off
  centre.
- The printed panel has "no scales but OFFSET's − and +" (panel.md §The layout, ADR 0026); the `+` is at the CW end
  stop. The ends were swapped on 2026-10-01 to make that true.
- Sources: positive leg from `DAC_AVDD` (`dac-rail`, 5.23 V nominal, 5.11–5.35 V) through the pot; fixed negative
  leg from −12 V (2 × 47.5 kΩ, RC-filtered at 6.7 Hz). Deliberately NOT from the DAC's `VREFOUT` (disabled until
  firmware enables it — the jack would step) (OUT §Offset; RX §The downstream stage).
- Tolerances: 1 % resistors and the rail window move each point by up to ±0.8 V; the −12 V rail's 10.8–12.6 V range
  moves the rest level −0.54 to +0.22 V. "Which the knob absorbs." (sim `offset`, `offset-supply`).
- Why ±5 V: "a breath CV that can rest anywhere in a ±5 V window drives bipolar modulation inputs and inverted
  envelopes, not just a VCA" (OUT §What it has to do).

### 2.4 Output range at the jack

- **Nominal design span 0–10 V** for rest → hard blow at the commissioned gain (ADR 0006 line 14: "0–10V,
  offsettable ±5 V"). ADR 0006 line ~865 also says "Default every mod and breath range to 0–8 V" (not read in
  full).
- **Hard limits are the op-amp rails:** clip at +11.89 V on ideal ±12 V; "about ±11.5 V" on the module's real rails
  (a Schottky drop lower). "A *rail* clip with no soft region… a wall rather than compression" (OUT §Headroom; sim
  `clip`). Gain 4× with offset +5 V asks for +23 V.
- **Negative is reachable** (offset to −4.89 V at rest).
- Output impedance 1 kΩ (`R-OUT-PROT`, ≥500 mW 1206, "specify 0.66–1 W", ERJ-P08 class) — feedback is taken from
  the op-amp side, so the jack is 1 % low into 100 kΩ. `C-OUT-BREATH` 10 nF C0G on the jack side (15.9 kHz).
  `D-JACK-CLAMP` BAV99 to ±12 V on the op-amp side of the 1 kΩ (limits back-powering to 7.6 mA/jack) (OUT §Values;
  `hardware/bom.csv` `R-OUT-PROT`, `D-JACK-CLAMP`).
- Stability: no overshoot into a module input or passive mults; phase margin 95.4–95.6° (sim `step-mult`, `loop`).
- **Instrument absent:** the jack is NOT defined. In-amp rests at `V_REF` (0.573 V typ), so the jack sits at the
  OFFSET position less 0.29–2.3 V depending on GAIN (up to 3.3 V with `REF` at the top of the band); "up to about
  7 V of standing breath CV… about 8 V with `REF` at the band's top". Accepted in ADR 0006 (lines 238–280) rather
  than add a mute relay.

### 2.5 CURVE pot (`POT-RESP`, panel legend "curve")

- **CCW = compressive "logarithmic", centre click = linear, CW = expansive "exponential"** (SHAPER heading and
  body; `POT-RESP` BOM row).
- **It has a centre detent** — the one pot on the panel that does. Alpha RV09AF-40-25B-B50K-0C (0C = centre click).
- **The law is a soft single-breakpoint diode shaper, not a true exp/log** (SHAPER §What this is, stated
  honestly): "*flat, then bend*". A matched log/antilog pair was considered and "Not recommended".
- Topology: in-amp output → inverting ÷2 stage (`R-RESP-IN` 20k, `R-RESP-FB` 10k). A 50 kΩ linear pot spans
  `+V_in/2` (2 × 10k divider) and the stage's own output `−V_in/2`; its wiper feeds antiparallel 1N4448W diodes in
  series with `R-RESP` 2.7 kΩ + `TRIM-RESP` 10 kΩ into the virtual ground. Wiper = 0 V at centre for any input →
  no diode current → linear. CW injects extra *input* current (expansive); CCW extra *feedback* current
  (compressive). Then a ×2 inverting restore (`R-RESTORE-IN` 10k, `R-RESTORE-FB` 20k) (SHAPER drawing; §Settled).
- Knee: ÷2 scaling puts the ~0.6 V diode knee at about a quarter of a hard blow. ÷10 was tried and "the control
  does NOTHING until you overblow."
- **Simulated law as netlisted** (ratio `BREATH_SHAPED` / in-amp, trimmed 22 °C, run 27 °C)
  (`breath-response-shaper/sim/README.md`):

  | In-amp | CW (exp) | Centre | CCW (log) |
  |---|---|---|---|
  | pp 1.00 V | 1.12 | 1.000 | 0.82 |
  | mp 2.50 V | 1.42 | 1.000 | 0.59 |
  | mf 3.50 V | 1.50 | 1.000 | 0.53 |
  | hard blow 4.64 V | **1.55** | 0.998 | 0.49 |
  | full scale 9.94 V | clipped at −11.95 V | 0.991 | 0.42 |

  (SHAPER prose says "×0.83 at pp" for CCW; the sim README table says 0.82 — and `shaper-exp-gain`'s forbidden list
  contains "(×0.82 at *pp*". Minor live disagreement between page and sim README.)
- **The knob changes level as well as shape.** At fixed GAIN, CW is louder everywhere, CCW quieter (SHAPER).
- **The centre null is not exact as built:** the 5 kΩ divider is loaded by the pot, so the true null is ~5 % of
  rotation (≈14°) clockwise of the click; at the click the stage is linear within 0.4 % over real playing, 1.5 % at
  full scale.
- **Shaper's own clip (exp end):** `BREATH_SHAPED` rails from an in-amp output of −7.29 V nominal / −7.21 V worst
  (`shaper-exp-gain`), i.e. ~1.55× a hard blow, about three-quarters of the sensor's range.
- **Whole-chain clip after commissioning (`breath-chain-curve-clip`):** with GAIN left at noon, curve fully CW
  clips the jack from an in-amp output of −3.66 V = **0.79× a hard blow — inside real playing**; centre from
  −5.54 V (1.19×); CCW never, hard blow reaches 4.90 V. (The sim README table prints −3.67 V / −5.56 V / 4.87 V —
  the figure and its owner README differ in the last digit.) Interim instruction: "re-set GAIN after moving the
  curve knob." **Open with the owner (A1-1).**
- Panel art: no end marks on the curve knob yet; a word at the end stop overlaps the 14 mm knob budget
  (`config/module.yaml` line ~1000; panel.md "Open: curve's end marks").

### 2.6 Pot parts (they are on the kept panel)

| Ref | Part | Value / taper | Detent | Shaft | Notes |
|---|---|---|---|---|---|
| `POT-GAIN` | Song Huei **R0904N-B50K L-25 KC** | 50 kΩ linear (B) | none | 25 mm, KC = 18-tooth knurled 6 mm (T18) | bought from Thonk; hand-placed |
| `POT-OFFSET` | Song Huei **R0904N-B10K L-25 KC** | 10 kΩ linear | **none** (zero is off-centre) | same | |
| `POT-RESP` | Alpha **RV09AF-40-25B-B50K-0C** | 50 kΩ linear | **centre click** (0C) | 25B = 18-tooth | on the R0904N footprint; click halves rotational life (5000 vs 10000 cycles) |
| `KNOB-BREATH` ×3 | Davies 1900h clone, T18 (Thonk), black | 12 mm base, 16 mm tall; **14 mm max diameter** | | | status `candidate` |

Family facts (`breath-output-stage/bom.csv` `POT-GAIN`, which owns the order-code traps): 9 mm vertical
through-hole, snap-in; 280° ± 10° electrical rotation; body 9.7 mm wide, 5.0 mm pin pitch, 10.6 mm lug span,
7.0 mm offset. Traps: (1) Alpha RV09**A**/RV09**B** is rotation angle (280° vs 300°), not taper; (2) centre detent
is Alpha suffix 0C — Song Huei lists a centre click in its spec but has no order code for it, hence the one Alpha;
(3) Song Huei KC / Alpha B = 18-tooth, Song Huei KQ / Alpha K = 40-tooth; (4) three pots across 50.50 mm (10HP)
with 3 mm gaps forces ≤14 mm knobs. `POT-RESP`'s track tolerance is not on the RV09 sheet; the sim assumes ±20 %.
Panel order left to right: gain, offset, curve (`config/module.yaml` line ~760; ADR 0026 point 7).

### 2.7 Every trimmer in the breath chain

There are **two** breath trimmers. `TRIM-OFFSET` is the PITCH stage's (RX's table: "Pitch | `TRIM-OFFSET`, set
once") and `TRIM-GAIN` does not appear in any breath file I read — there is **no breath gain trimmer**; span is
fitted by the panel GAIN knob. The former `TRIM-DAC-RAIL` is deleted (LT3042 "needs no adjustment", owner
2026-10-01, `dac-rail`).

**`TRIM-BREATH-ZERO`** — Bourns 3296X-1-103LF, 10 kΩ 25-turn cermet, side adjust, with `R-ZERO-TOP` 42.2 kΩ 1 %
above it from `DAC_AVDD`, wiper buffered by ½ OPA2197 (`U-REF-BUF` A) into the INA828 `REF` pin.
- *Nulls:* the sensor's zero-pressure pedestal (plus fixed link offsets: TVS leakage 0.11 mV, analog-return drop
  tens of µV, switch leakage 2 µV) so the in-amp output is 0 V at rest.
- *Setting:* `breath-zero-ref` = **0.573 V** for a typical part (0.265 × 2.16106); needed range **0.328–0.817 V**
  over the pedestal band. Trimmer range **0 → +1.0 V** (0.996 V top; 0.914 V with the track 10 % low). ~40 mV/turn.
  An earlier 0–0.6 V range could not null a top-of-band sensor.
- *Why ahead of the gain pot:* with `REF` grounded the pedestal is multiplied by GAIN — trim to zero at unity, turn
  to 2.4×, the jack idles ~+0.6 V into a VCA. Nulling first makes GAIN and OFFSET independent.
- *Why buffered:* INA828 datasheet §8.1 — keep `REF` source impedance **below 5 Ω**; impedance there degrades CMRR
  one-for-one.
- *Why from `DAC_AVDD`, not `VREFOUT`:* `VREFOUT` is off until firmware writes an enable; the rail is up whenever
  +12 V is. Cost: `DAC_AVDD`'s LT3042 SET-pin noise is the largest electronic noise term at the jack in the 500 Hz
  mode (8.0 µV rms, via this trimmer and via `POT-OFFSET`).
- *When:* once at build, first step, room temperature, no breath. Re-null after any sensor swap.
  (RX §`REF` carries a trimmer, §Commissioning; `breath-receive-stage/bom.csv` `TRIM-BREATH-ZERO`, `R-ZERO-TOP`.)

**`TRIM-RESP`** — Bourns 3296X-1-103LF, 10 kΩ ±10 % sealed 25-turn, side adjust, in series with `R-RESP` 2.7 kΩ,
wiper strapped to its CCW end.
- *Sets:* the shaper's gain at the fully-exponential end to **1.55× at a hard blow** (`shaper-exp-gain`).
- *Why a trimmer:* the owner's floor is ≥1.5× there; diode spread, 1 % resistors, the pot's track and temperature
  move it more than any fixed value's margin (best fixed value fell under 1.5× below ~20 °C). Trimmed at 15–30 °C
  it holds ≥1.52× at 0 °C and ≤1.58× at 40 °C. Ends up between 0.77 and 4.62 kΩ of track.
- *Fail-safe:* clockwise = more gain (panel knob's sense); open wiper = whole track in series = gentler curve
  (1.24–1.45×), never runaway. CW end: ≥1.57×, shaper clip still ≥1.33× a hard blow.
- *Procedure:* `POT-RESP` fully CW; instrument unplugged; drive the breath pair from a bench supply until the
  in-amp reads −4.64 V; turn until `BREATH_SHAPED` = 1.55 × that (U-RESP pin 7).
  (SHAPER §Settled before layout, §Commissioning; `breath-response-shaper/bom.csv`.)

**Commissioning order** (OUT §Settled 2026-09-30; ROADMAP E10): `TRIM-BREATH-ZERO` → `TRIM-RESP` → panel GAIN (curve
at centre click) → panel OFFSET. "Commission with a meter on the jack, not the display."

**Trimmer access** (owner, 2026-10-04, ADR 0024 amendment): all trimmers are side-adjust 3296X at the main board's
side edge, set with the module out of the rack. **Live disagreement:** `config/module.yaml` (~lines 323–331) still
models `TRIM-RESP` as a Bourns 3224W top-adjust SMD part "on the rear face and adjusted from behind", and
`hardware/boards/module-main/README.md` line 83 says "the four trimmers on the rear". The BOM, SHAPER page and ADR
0024 say 3296X side-adjust.

---

## 3. Bandwidth and filtering

### 3.1 History

| When | Module receive filter | Jack RC | Source |
|---|---|---|---|
| ADR 0006 originally | "~2 kHz for breath" | — | ADR 0006 line ~853 (superseded) |
| until 2026-10-04 | one fixed pole **~459 Hz**: `C_diff` 15 nF + `C_cm` 1.5 nF ×2 against 2 × 11 kΩ | 1 kΩ + 330 nF film ≈ **480 Hz** (a second pole) | `breath-sense-link/notes.md`; `breath-receive-stage/notes.md` |
| 2026-10-04 (#32), step 1 | owner raises the band-limit to 1.5 kHz | | issue #32 body |
| 2026-10-04 (#32), step 2 | switchable: **495 Hz / 1.57 kHz / 10.1 kHz** (sim 493 / 1555 / 10 090 Hz) | 1 kΩ + 10 nF C0G = **15.9 kHz**, no longer a band-limit | RX §The bandwidth toggle; ADR 0003 §Amendment 2026-10-04 |

Why the old values could not stay: with 1.5 nF `C_cm` the 1.5 kHz mode's worst-corner CMRR fell to ~53.6 dB (below
58.5), and WIDE could not exceed 9.6 kHz even with no `C_diff`. So `C_cm` went 1.5 nF → 68 pF (still a matched
pair) and fixed `C_diff` 15 nF → 680 pF. Cost: common-mode energy from ~70 kHz to 1 MHz now reaches the in-amp
less filtered (common-mode pole ~213 kHz) (RX §Why the common-mode capacitors had to shrink).

Instrument side (frozen): its own ADC copy is fixed at 1.47 kHz (`C-AA-ADC`), sample rate stays 4 kHz (ADR 0003
amendment). **Disagreement:** issue #32's comment says "The controller's ADC filter stays a single 1.5 kHz corner,
**with the sample rate raised**"; ADR 0003 says "the sample rate stays 4 kHz". The ADR is the corpus; the issue
comment is older.

### 3.2 The toggle circuit (old design)

- Only `C_diff` is switched. Fixed 680 pF (C0G) always across the in-amp inputs = WIDE and the RF filter in every
  mode. TMUX6112 quad SPST (`U-BW-SW`, ±12 V supplies) adds 3.9 nF (BW1: 1.5 kHz and 500 Hz) and 10 nF (BW0: 500 Hz
  only), each switched **at both ends** so switch pin capacitance loads both legs alike.
- `SW-BREATH-BW`: NKK **M2024SD4G01**, ON-ON-ON double pole, gold contacts, carries DC only (~0.8 mA per line from
  +12 V via 4.7 kΩ, 10 kΩ pull-downs, 100 kΩ/100 nF 10 ms filters into SEL pins). Thermometer code: lever
  **left = 500 Hz** (BW0+BW1), **centre = 1.5 kHz** (BW1), **right = WIDE** (neither). The analog pair never leaves
  the board.
- `R_ON` 120 Ω typ / 210 Ω max in series with a switched cap: zero at 97 kHz, irrelevant. Charge injection 0.6 pC
  (<1 mV momentary when the lever moves). Leakage 0.14 nA to 85 °C → 2 µV.
- Filter is ahead of the in-amp, not after, to stop RF rectification and slewing on out-of-band energy (LINK §Why
  the filter is ahead of the in-amp). (That text still cites "a 2.4 GHz radio two metres away"; ROADMAP E11 says
  "there is no radio (ADR 0015)".)
  (RX §The bandwidth toggle.)

### 3.3 `LED-BREATH` circuit (old design)

`BREATH_OUT` (summer output, inside its loop) → 100k/10k divider → `U-REF-BUF` B (+) → 1 kΩ → 1N4448W → MMBT3904
base; emitter on 180 Ω sense to AGND; LED anode from +12 V via 1 kΩ 1206; LED = Dialight 605-2211-110F green in a
chrome M5 panel housing (same part as `LED-PANEL`) via `J-LED-BREATH` (JST B2B-XH-A). **0.505 mA per volt at the
jack**: 5.05 mA at 10 V, 6.0 mA cap at the clip, dark at ≤0 V. It follows the *jack*, so a positive OFFSET lights it
at rest. Simulated: moves the jack <1 µV; 2.6 % overshoot (RX §The breath LED; sim `led`).

### 3.4 Every owner statement about the bandwidth, the toggle and the LED (exact, with where recorded)

All dated **2026-10-04**, "in the working chat", issue #32.

| # | Owner's words (exactly as the corpus quotes them) | Recorded in |
|---|---|---|
| 1 | *"Let's go ahead and just put the filter to 1.5 khz"* | issue #32 body; ADR 0003 §Amendment 2026-10-04; ADR 0004 §Amendment 2026-10-04; RX §The bandwidth toggle; `breath-sense-link/notes.md` |
| 2 | Selector: *"Panel 3-way toggle"* | ADR 0003, ADR 0004, RX, panel.md Interfaces row, `SW-BREATH-BW` BOM row, receive sim README |
| 3 | Modes: *"500 Hz / 1.5 kHz / wide"* — "wide at about 10 kHz and keeping the RF and switching-hash filtering ahead of the in-amp" (the second half is the corpus's paraphrase, not in quotation marks) | same places. Issue #32 comment words it "**500 Hz / 1.5 kHz / wide (~10 kHz, keeping RF protection)**" |
| 4 | Throw direction: *"full left being 500 full right being wide is the intuitive placement because it matches the on off of the power switch"* | RX §The bandwidth toggle; panel.md §Two parts waiting; `SW-BREATH-BW` BOM row; the sheet's `Note` field. Both pages cite "ADR 0024 point 18" — **I could not find a point 18 in ADR 0024** (its numbered points end at 16 by grep); the quote is not in `docs/decisions/` at all |
| 5 | The LED — **NOT a verbatim quote anywhere.** Paraphrases only: "They added a second panel LED whose brightness follows the breath CV, on the other side of the power toggle from the power LED." (ADR 0003); "a second LED, on the other side of the power toggle from the power LED, whose brightness follows the breath CV" (ADR 0004); "the owner placed it — *in the toggle row, on the other side of `SW-POWER` from `LED-PANEL`*" (panel.md, italic but not in quote marks); "BRIGHTNESS FOLLOWS THE BREATH CV AT THE JACK (owner, 2026-10-04, #32), dark at 0 V and below" (BOM `LED-BREATH`). Legend "**BREATH**" (panel.md) — not attributed to the owner | as listed |
| 6 | Owner's reasons for 1.5 kHz — explicitly "paraphrased, not quoted": must track growl and flutter-tongue; already plays this sensor on a previous instrument and it responds well; reads the 1.0 ms as a full-scale figure where gestures are 20–30 % modulations | ADR 0003 and ADR 0004 amendments |
| 7 | WIDE CMRR — offered *"Keep wide at ~10 kHz and only require the target up to ~7 kHz. No parts change."*, chose **"Keep 10 kHz, accept"** | ADR 0003 §The owner's three answers (1); ADR 0004; RX §Decided; receive sim README |
| 8 | TVS — offered *"The end-to-end simulation holds the output jack within limits in the 500 Hz mode. In wide mode it's about 4× better with a lower-capacitance diode, so take that too if wide stays at 10 kHz."*, chose **"Accept (Recommended)"** | ADR 0003 (2); link sim README; `D-TVS-BREATH` BOM row |
| 9 | −12 V offset-leg filter — chose **"Add RC filter (Recommended)"** | ADR 0003 (3); OUT §Why −12 V is acceptable; BOM rows |
| 10 | Slow drift from that filter — offered *"1.6 mV slow step only when the LED pattern changes; far below anything audible or musically meaningful. Record it as a known figure and keep the ripple-only measure."*, chose **"Accept, record it (Recommended)"** | ADR 0003 (4) |
| 11 | Trimmers — offered *"Swap to side-adjust trimmers at the main board's edge, set from the side with the module out of the rack. No cut-outs, no stack change, but you can't touch them with the module mounted."*, chose **"Side-adjust trimmers"**; reason *"I don't have rear access to the rack anyway so I'm taking it out of the rack to do. The calibration is exactly the right call"* | ADR 0024 lines 311–317 |

Items 7–10 are multiple-choice selections; the quoted strings are option labels the owner picked.

### 3.5 Exact state of `SW-BREATH-BW` and `LED-BREATH`

| Where | State |
|---|---|
| Owner decision | Made 2026-10-04 (above). Issue #32 is **still open**, label `status: in progress` |
| ADRs | In ADR 0003 and ADR 0004 amendments of 2026-10-04. **ADR 0024 (panel layout) is explicitly "not amended here"**; ADR 0026 (graphics) not amended |
| BOM | **Yes.** `hardware/module/breath-receive-stage/bom.csv` has `SW-BREATH-BW`, `U-BW-SW`, `C-DIFF-BW-1K5`, `C-DIFF-BW-500`, `R-BW-COM`, `R-BW-PD`, `R-BW-FILT`, `C-BW-FILT`, `LED-BREATH`, `J-LED-BREATH`, `CBL-LED-BREATH`, `Q-LEDB`, `D-LEDB`, `R-LEDB-*`; all `selected`; merged into `hardware/bom.csv` (e.g. line 160). `SW-BREATH-BW`: "Stock for this order code not yet checked" |
| Circuit sheet / netlist | **Yes.** On `breath-receive-stage.kicad_sch` and its exported `netlist.yaml` |
| Board schematic netlist | **Yes.** `hardware/boards/module-main/board-netlist.yaml`: `SW2` = SW-BREATH-BW, `U16` = U-BW-SW, `D18` = LED-BREATH, plus J-LED-BREATH, Q-LEDB |
| Board layout (`module-main.kicad_pcb`) | **No.** The PCB holds only `SW1`, `U1`–`U13` and `U15`, `D1`–`D15`; no `SW2`, `U16`, `D18` (grep of Reference properties). The old layout predates #32 |
| `config/module.yaml` | **No.** No entry for either part. panel.md: "nothing in `config/module.yaml` has moved for it" |
| Panel CAD / DXF / art (`mechanical/module/**`) | **No.** No file under `mechanical/` or `config/` names either part. panel.md: "on the receive stage's sheet and in the BOM, and on no drawing of the panel yet"; Interfaces rows say "**Added 2026-10-04 (#32), not yet in the layout.**" |
| Sims | Yes: receive `cmrr-500/-1k5/-wide`, link `with-tvs-*`, output-stage `noise[bw=…]`, `led`, `interfaces/system/sim` |
| ROADMAP | E10 tests the toggle in each position and the LED "dark at rest and tracking the jack"; E11 tests WIDE |
| Datasheets | `datasheets/.manifest-R54-breath-bandwidth.csv` (TMUX6112, NKK Series M, PESD12VL1BA, MMBT3904) |

What the panel work needs (panel.md §Two parts waiting for the layout):
- `LED-BREATH`: same hole as `LED-PANEL` (`led.hole_d`; BOM says D5.2 hole, M5×0.5 nut), in the toggle row on the
  far side of `SW-POWER` from `LED-PANEL` (i.e. to the right, since `LED-PANEL` is left of the toggle [inferred]).
- `SW-BREATH-BW`: same hole as `SW-POWER` (`panel-toggle-hole`: 6.5 mm with a 5.8 mm D-flat, flat on the LEFT), one
  front nut, but a double-pole body **12.7 mm across** (vs 7.9), 9.4 mm behind the bushing, lug rows 4.8 mm apart;
  body is deeper than the gap to the jack board so it must sit below the jack board's bottom edge. "Where in the
  toggle row it sits is the re-layout's." No position words on the panel.
- **Conflict for the "keep only the front panel" brief:** the kept panel art/DXF does not have these two holes, and
  the task brief's panel list (3 pots, 6 jacks, power toggle, LED, etherCON) omits them. The owner asked for both;
  adding them changes the panel. Needs an owner decision [inferred].

---

## 4. Error budget, noise, in-amp, CMRR, CLR, overload, protection

### 4.1 Noise at the jack (`breath-jack-noise`; `breath-output-stage/sim/README.md`)

Commissioned setting (curve centre, GAIN noon, OFFSET at zero), rest ≈ hard blow:

| Mode | Control band (1 Hz → link pole), rms | 20 Hz–20 kHz, rms | Electronics alone (control band, rest / hard blow) |
|---|---|---|---|
| 500 Hz | **0.326 mV** (−89.7 dB of 10 V, ~2.2 mV p-p) | 0.466 mV (−86.6 dB) | 10.2 / 11.8 µV |
| 1.5 kHz | **0.579 mV** (−84.8 dB) | 0.806 mV (−81.9 dB) | 12.7 / 16.6 µV |
| WIDE | **1.45 mV** (−76.8 dB) | 1.63 mV (−75.8 dB) | 23.9 / 35.9 µV |

- "**So the jack's noise is the sensor's.**" Electronics < 1/10 of it in the control band. All on an *assumed*
  sensor noise (3.70 µV/√Hz). Density at the jack 16.7 µV/√Hz at 100 Hz.
- Per-stage electronics, 500 Hz mode, hard blow (µV rms at jack): `DAC_AVDD` (LT3042 SET noise via the zero trimmer
  and `POT-OFFSET`, in phase) **8.0**; `VS` (REF5050) via the sensor ratio 6.1; receive stage (INA828, R_G, R2–R5)
  4.6; shaper 3.0; output stage + 100 kΩ load 2.8; instrument buffer 1.1; zero trimmer/buffer 0.7; R1/R1b 0.5;
  total 11.8. In WIDE: 8.1 / 26.9 / 16.5 / 10.4 / 9.9 / 2.4 / 2.2 / 2.2; total 35.9.
- **No page sets a noise limit.** The figure offers −80 dB of 10 V in the audio band as an *example*: 500 Hz clears
  it by 6.6 dB, 1.5 kHz by 1.9 dB, **WIDE misses by 4.2 dB**. "A limit is the owner's."
- The audio-band figure rose in every mode when the jack RC moved from 480 Hz to 15.9 kHz.
- Sim caveats: TI's "noiseless" resistors are not noiseless in ngspice 42; the chain has no joined operating point
  and is cut at the INA828 output and recombined.

### 4.2 DC / zero budget

- **The zero budget is the sensor's.** ±2.46 % V_FSS (auto-zeroed, within ±5 °C) → **±0.53 V at the jack** at ×4.66;
  ±5.0 % → ±1.07 V. "Every electronic term after the sensor comes to under 3 mV at the jack over 20 K" (attributed
  to pre-layout review A1 — an agent conclusion). Nothing auto-zeroes the analog path. ROADMAP E2 pass threshold:
  jack at rest stays inside ±0.53 V across a 20-minute warm-up, trimmed cold; remedy is lower GAIN or re-trim warm
  (RX §Commissioning; ROADMAP line 197).
- **Stale claim in the owner ADR:** ADR 0003 §Ambient zeroing still says the sensor offset "drifts roughly
  0.5 mV/K, so a 20 K interior rise moves the jack about 23 mV out of 10 V — 0.23 %". RX says "nothing supports that
  figure". Both are live.
- Gain: INA828 with 0.1 % R_G; 1 MΩ/11 kΩ divider (×0.9891); summer 4.02 from 1 % parts; shaper +1 within ±2 % at
  the detent (0.978–1.020). All absorbed by GAIN — "linear and repeatable" is the only requirement on non-pitch
  outputs (ADR 0006 §Calibration effort).
- Ratiometric: a 1 % move of sensor VS would be 52 mV at the jack — hence REF5050 (instrument side, frozen).
- −12 V rail into the offset leg: DC sensitivity 40.2k/95.0k = 0.423 V/V; at 10 Hz 0.233 V/V → 2.26 mV for 9.7 mV
  of rail movement; LED-row PWM (2–4 kHz) 0.087 mV p-p worst after the RC (bar 1 mV; was 1.14 mV without it); slow
  step 0.72 mV nominal / 1.58 mV worst when the LED pattern changes — recorded, accepted (OUT; ADR 0003 answers 3–4).
- Shared-ground error if `AGND_SENSE` carried the analog supply return: 13 mA × 0.168 Ω × 2.185 = 4.8 mV — avoided
  by sense-only `AGND_SENSE` (LINK §Two things this drawing settles).
- SCLK → BREATH crosstalk on the cable: 57 nV at the jack (ADR 0004 line ~1060).
- LED driver loading: <1 µV.

### 4.3 The in-amp: INA828 (`U-DIFFRX`, INA828IDR, SOIC-8)

Why an instrumentation amp at all (ADR 0003 §"But the receiver is a true instrumentation amplifier"):
- A difference amp's CMRR is set by source-impedance balance: TI says 10 Ω mismatch drops the INA134 to ~74 dB; the
  old protection resistor + pulldown left "roughly 19–34 dB against the 60 dB the scheme needs".
- Buffered gigaohm inputs make source impedance (nearly) irrelevant, so protection resistors can be 10 kΩ.
- It absorbs the ~2.13× scaling stage.
- Real DC offset/drift specs (INA134 is an AC-characterised audio part).
- Full differential drive was considered and rejected (6 dB, needs a driver in the instrument).

Why the INA828 specifically — the corpus gives only this (`breath-receive-stage/notes.md` §What this settles):
"**INA828** — the E96 value lands cleanly and its lower bandwidth suits a 500 Hz channel." No comparison table with
other in-amps in the files read. Other facts on its BOM row: integrated RFI filter, −3 dB at 53 MHz; EMIRR worst
cases 48 dB differential at 400 MHz and 51 dB common-mode at 1.8 GHz; "TI does not claim the internal filter is
sufficient on its own"; `REF` source impedance < 5 Ω; internal 40 kΩ difference-amp resistors; gain equation
`1 + 50k/R_G`. Supply is not what limits CMRR (114.8 dB at 60 Hz with rails at 10.8/12.6 V).
[inferred: "lower bandwidth suits a 500 Hz channel" predates the 10 kHz WIDE mode and was not re-argued.]

### 4.4 CMRR and its dependence on the instrument-side resistors

Requirement 58.5 dB over each mode's band. Results (`breath-receive-stage/sim/README.md`; `breath-link-cmrr`),
worst of 1025 tolerance corners per mode:

| Mode | Simulated corner | Worst CMRR in band |
|---|---|---|
| 500 Hz | 493 Hz | 71.0 dB (71.7 dB at 50/60 Hz and DC) |
| 1.5 kHz | 1555 Hz | 68.3 dB (68.1 at 1.5 kHz) |
| WIDE | 10.09 kHz | ≥58.5 dB over DC–7 kHz (crosses at 7.40 kHz); **56.0 dB at 10 kHz — recorded, not passed** |

What sets it:
- **DC/LF floor ≈ 73 dB from the 2 × 1 MΩ bias pair** (1 % parts) working against 11 kΩ per leg. The bias pair
  turns source-impedance imbalance into differential error, so the in-amp does NOT make the instrument resistors
  irrelevant.
- **R1 without R1b:** `|1M/1.011M − 1M/1.010M| = 9.79e-4 → 60.2 dB` nominal, 58.2 dB worst — below the requirement.
  **R1b (the twin 1 kΩ in the return leg, in the frozen instrument) buys ~13.5 dB** worst case (58.2 → 71.7 dB).
- **A redesign that lowers the bias resistors or raises module series R re-weights this [inferred]:** the error
  term scales as (leg-resistance mismatch)/(bias resistance). The instrument's R1/R1b are 1 % (up to 20 Ω
  mismatch) and fixed; the module's 10 kΩ are 0.1 % (up to 20 Ω mismatch).
- **Top of band:** set by `C_cm` mismatch (matched ±0.5 % about the pair mean — bought ±1 % and hand-matched on an
  LCR meter) plus the TMUX6112's pin-capacitance mismatch (datasheet silent; sim assumes ±10 % per leg). `C_cm` at
  ±5 % gives 62.1 dB at 1.5 kHz. Conversion rises in proportion to frequency.
- **TVS mismatch** (instrument side, frozen: 19 pF parts at different bias behind 1 kΩ) converts `PWR_GND` noise:
  `PWR_GND` → in-amp output worst corner 6.7e-5 (500 Hz), 2.1e-4 (1.5 kHz), 1.09e-3 (WIDE DC–7 kHz, accepted, a
  hair over −60 dB), 1.38e-3 (WIDE to 10 kHz), 1.7–2.4e-3 out of band (~70 kHz–1 MHz, recorded). CMRR at 50/60 Hz
  with TVS: 92.4 dB worst (only R1/R1b varied there).
- `C_diff` = 10 × `C_cm` so that `C_cm` mismatch is divided down above the differential corner. Never a
  single-ended cap on one leg (≈15 dB at 100 Hz).
- `REF` must be driven hard (<5 Ω).
- All of this is "a screen, not a spec": no layout asymmetry, clamp diodes and cable resistance left out. E11
  measures the pair in WIDE.

### 4.5 `inamp-full-scale`

`config/figures.yaml`: **−9.94 V**, settled, owner `breath-sense-link.md`. `G = 1 + 50k/42.2k = 2.18483; ×
1M/(1M+11k) = 2.16106 effective; × 4.6 V sensor span = 9.941 V`. Forbidden: −9.6 V (derived from nothing), −10.05 V
(raw gain, divider omitted). Derived from the *span*, so it survived the pedestal correction. With the fallback
sensor it does not move (−9.934 V nominal).

### 4.6 What `CLR` does to breath

**Nothing.** `CLR` reaches the DAC8568 channels; breath touches none of them; `REF` comes from a trimmer off the DAC
*rail*, not a DAC channel. Surviving sources of `CLR` are the DAC's power-on reset and the hand-asserted `LK-CLR`
pad (the 74HC123 frame watchdog is deleted). LINK Interfaces: "`CLR` — Reaches no part of this circuit… nothing
drives it." Pulling the umbilical mid-note: breath "parks quietly" at OFFSET less the `REF` term (§2.4), while pitch
and mods hold their last value indefinitely — accepted (RX §What the jack does on a `CLR`; ROADMAP E10). There is no
presence detect on the pair (the LM311 was deleted because its threshold sat inside the breath signal's range); an
open R1 is silent.

### 4.7 Overload / clip

- Jack: hard rail clip, +11.89 V ideal, ~±11.5 V real. With rails at 10.8 V/−12.6 V the commissioned chain clips
  from in-amp −4.88 V (1.05× a hard blow) vs −5.56 V (1.20×) at ±12 V.
- Shaper: `BREATH_SHAPED` rails at −11.95 V at the exp end from in-amp −7.29 V; linear and log never clip there.
- Curve CW at commissioned GAIN: jack clips at 0.79× a hard blow (§2.5).
- In-amp: reaches −9.94 V at 6 kPa on ±12 V rails; a top-of-band sensor on the fallback reaches 5.72 V in → about
  −9.95 V after null [inferred from LINK sim table "6 kPa within 1 %"]. The sensor itself tolerates 24 kPa; its
  output saturates near VS [inferred] so the in-amp cannot be driven much past −10.5 V by pressure alone.
- At WIDE noise is 1.45 mV rms; at clip the residual is 8–16 µV.

### 4.8 Protection of the pair against hot-plug / ESD / faults

Instrument end (frozen):
- `D-TVS-BREATH` ×2, PESD12VL1BA,115 (Nexperia, SOD-323, bidirectional, VRWM 12 V, V(BR) ≥14.2 V), one per leg to
  `PWR_GND` at `J-UMB`. 12 V standoff, not 5 V, because a sustained +12 V fault must not conduct.
- R1/R1b 1 kΩ anti-surge 1206 behind them.

Module end (old design):
- `R-SER-BREATH` ×2: 10 kΩ 0.1 % thin film 0805, one per leg, first thing after the connector.
- `D-CLAMP-BREATH` ×2: BAV99 (SOT-23) from each leg to ±12 V, **behind** the 10 kΩ, at the in-amp inputs.
- Then `C_cm`/`C_diff`, the TMUX6112 (whose analog range is its ±12 V supplies, protected by the same clamps), the
  INA828's own RFI filter and inputs.
- **There is no TVS on the breath pair at the module's connector in the files I read** — module-side ESD energy is
  taken by the 10 kΩ 0805 thin-film resistors and the BAV99s. No surge/pulse rating is argued for the 0.1 %
  thin-film parts, and the BAV99s dump into the ±12 V rails. [inferred weakness; `module/power-entry` and
  `interfaces/spi-link` were not read and may add connector-level parts.]
- Fault currents: +12 V on the pair → (12 − rail)/10 kΩ, ~0; crossover cable (pair onto +12 V/PWR_GND) "covered by
  design… BAV99 bound the rest" (ADR 0004 ~983–986). Unpowered module with a live instrument: up to 4.86 V through
  1 k + 10 k into the BAV99 → +12 V rail, ~0.4 mA [calc, inferred].
- Jack side: BAV99 to ±12 V on the op-amp side of the 1 kΩ; `R-OUT-PROT` rated for output-to-output patching
  (322 mW case).
- The INA828's own input over-voltage rating is not quoted anywhere in these files.

---

## 5. Owner decisions on the breath path — "owner said" vs "review/agent concluded"

### 5.1 Owner said (dated, quoted where the corpus quotes)

| Date | Statement | File | Constrains |
|---|---|---|---|
| 2026-09-30 | *"need 1.5x gain"* — at least 1.5× at a hard blow at the curve knob's fully-exponential end | SHAPER §Settled before layout; shaper sim README; `shaper-exp-gain`; `R-RESP` BOM row | Minimum strength of the exp end; drove `TRIM-RESP` and the 1.55× target |
| 2026-09-30 | *"Replace response with curve"* — the third knob's legend is `curve` | ADR 0026 point 7; `config/module.yaml` ~984; panel.md | Panel legend; kept panel |
| 2026-09-30 | Power toggle throws left–right *"to avoid inadvertent triggering"*; nothing the player must reach under the umbilical | panel.md §The layout; ADR 0024 points 11–12 | Panel; sets the convention the BW toggle copies |
| 2026-10-01 | *"with trimmer again?"* — the shaper's diode branch is trimmed (answering pre-layout review A1-3) | SHAPER §Settled; `shaper-exp-gain` | `TRIM-RESP` exists; 1N4448W bought, not 1N4148W |
| 2026-10-01 | `DAC_AVDD` from "a precision-set LDO that needs no adjustment" (LT3042, 5.23 V), no clamp for an open R-SET; reverted an anti-sulfur resistor: *"no need for these specialized parts bifurcation"* | `dac-rail` | The rail the breath zero and offset are derived from; no rail trimmer |
| 2026-10-01 | NXP Figure 3 decoupling fitted at the sensor (1.0 µF, 0.01 µF, 470 pF) — recorded as "(owner)" without a quote | LINK §NXP's Figure 3; `U-BREATH` BOM row | Instrument side (frozen) |
| 2026-10-01 | *"swap the breath and pitch Jack locations"* and *"swap mod 2 and 3 position"* | `config/module.yaml` ~766 | Jack order on the kept panel: BREATH top-left |
| 2026-10-03 | **"Tighten cap matching"** — `C-CM-BREATH` bought as a hand-matched pair (±0.5 % of mean) (#5 finding 5) | LINK; receive sim README; `C-CM-BREATH` row | The link must hold 58.5 dB across the whole band, not just at mains |
| 2026-10-03 | **"Buy now + study fallback"** — stay on MPXV4006DP, buy stock, keep the MPXV7007DP ready | ADR 0003 §Sensor amendment; LINK §Fallback | Module zero-trim range should accommodate the fallback |
| 2026-10-03 | Anti-surge R1/R1b (ERJ-P08), "(owner, 2026-10-03, D3)" — no quote | `R-SER-BREATH-INST` row; LINK §Component values | Instrument side (frozen): source R is 1 kΩ 1 % each leg |
| 2026-10-04 | Items 1–11 of §3.4: 1.5 kHz; 3-way panel toggle 500 Hz / 1.5 kHz / wide; left = 500, right = wide; breath LED opposite the power LED following the CV; WIDE CMRR band DC–7 kHz ("Keep 10 kHz, accept"); low-cap TVS ("Accept (Recommended)"); −12 V leg RC ("Add RC filter (Recommended)"); slow LED-pattern drift ("Accept, record it (Recommended)"); "Side-adjust trimmers" | §3.4 | Bandwidth modes; panel additions; accepted figures; trimmer access |
| 2026-10-04 / -05 | Inlet barb and "no trap, one clear tube" (#36): *"Don't worry about the length and the sound does not get attenuated like this being the filter like you could totally speak into a tube and have full audio quality go through the tube sound pressure that's silly"*; *"I think we should remove it from the inside and it's okay to kind of have a longer tube that loops around I think. Also it's not a diffusion risk because it'll be clear"* | ADR 0003 §Amendments (#36) | Instrument side; signals the owner's view that the pneumatic path is wideband |

Undated / unquoted but stated as settled preference: "No bite or lip sensor. Settled early and unchanged." (ADR
0003 §The mouthpiece); the player vents round the corners of the mouth and circular-breathes (ADR 0003 §The closed
tube is correct).

**Not found as owner statements (in the files read):** the GAIN range 0.5–4×, the ±5 V OFFSET range, 0–10 V at the
jack, the choice of INA828, linear taper on GAIN, no detent on OFFSET, the centre detent on CURVE, the −80 dB noise
example, the 58.5 dB CMRR requirement, the ±0.53 V drift threshold. These are ADR/page/agent decisions. The curve
control itself is described as "Requested after the review wave, and independently asked for by it" (SHAPER intro)
— requester not named; [inferred: the owner].

### 5.2 A review or agent concluded (not owner)

- Analog-to-the-jack because of staircase ripple into a VCA; latency saving only ~400 µs (ADR 0003).
- In-amp, not difference amp; INA828 "E96 value lands cleanly" (ADR 0003; RX notes).
- Breath on IN− with a positive `REF`; survives on the downstream inverting topology after its first justification
  (unipolar DAC) was deleted (`breath-receive-stage/notes.md`).
- `REF` trimmed not grounded; buffered; from the DAC rail not `VREFOUT` (RX).
- 2 × 1 MΩ bias return replacing a 100 kΩ differential pulldown (ADR 0003; cold review).
- `R1b` buys ~13 dB, not "fifty times" — a two-page disagreement **closed 2026-09-30 by simulation** (LINK §Where the
  two ends disagree).
- 58.5 dB requirement reconstructed by the 2026-09-21 pre-merge review (LINK).
- Buffered attenuator + fixed ×4; unbuffered OFFSET wiper is "feel, not error"; no detent (OUT; review A5).
- 10HP panel, ≤14 mm knobs (review B1; panel.md).
- Response control ranked a High finding by review B6 (ADDAC310, NuEVI comparisons) (SHAPER intro).
- "Every electronic term after the sensor comes to under 3 mV at the jack over 20 K" (pre-layout review A1).
- Noise total and the missing noise limit (pre-layout review A1-16).
- The curve-knob clip at commissioned gain (A1-1) — put to the owner, **unanswered**.
- The paragraph in ADR 0003 assessing the owner's small-signal premise ("If the response were linear… a smaller
  modulation would not be faster") is the agent's analysis; it defers to E2.

---

## 6. Known weaknesses, open questions, disagreements, TBDs

**Open with the owner**
1. **A1-1 — curve knob vs commissioning.** Turning CURVE fully CW after commissioning clips the jack at 0.79× a
   hard blow. Options (commission at another curve setting, or rescale the stage) are in
   `docs/review/2026-10-01-pre-layout-review/VERIFIED-F1.md` (not read). Interim: re-set GAIN after moving the
   curve (OUT §Headroom; `breath-chain-curve-clip` `open`).
2. **Noise limit at the jack** — none set; WIDE misses the example −80 dB by 4.2 dB (`breath-jack-noise` `open`).
3. **Panel position of `SW-BREATH-BW` and `LED-BREATH`**, and whether the "kept" panel gains them (§3.5).
4. **Curve knob end marks** on the panel art (words overlap the knob budget).
5. How strong "fully exponential" should feel — E10, floor 1.5×.

**Decided by a bench test not yet run**
6. `breath-working-point` (DISPUTED; E2). Every "hard blow" number (−4.64 V, noon gain 2.156×, 1.55× target, clip
   margins, trimmer range) is conditional on the 2.8 kPa candidate. At 3–4 kPa, noon gain becomes 2.01–1.51× and the
   shaper's nominal clip is within 5 % of a hard blow.
7. Sensor small-signal response time (the owner's premise for 1.5 kHz) — E2.
8. Sensor noise — E11 scope of the jack.
9. Sensor zero drift with warm-up — E2 log, pass ±0.53 V; M8 soak.
10. Tube pipe modes (214/429 Hz and odd harmonics) now pass in 1.5 kHz and WIDE; only the PTFE restrictor damps
    them — E2 ring-down. The external tube length is the player's.
11. Link CMRR in WIDE on the real cable, and the TMUX6112's unstated channel match — E11.
12. How the linear GAIN taper feels — E10.

**Design weaknesses recorded in the corpus**
13. OFFSET zero is ~19° CCW of centre; centre gives +0.61 V; no detent possible without buffering the wiper.
14. CURVE centre null is ~14° off the click (divider loading); curve is a single soft breakpoint; level changes
    with shape; exp-end gain is temperature-dependent (diode) and needs a trimmer.
15. Hard rail clip, no soft region; gain × offset can ask for +23 V.
16. Breath jack has no defined level with the instrument absent (up to ~7–8 V standing).
17. Nothing reports a broken breath conductor (no presence detect).
18. Common-mode energy 70 kHz–1 MHz reaches the in-amp less filtered since `C_cm` went to 68 pF; WIDE's top 3 kHz
    is below the CMRR requirement; WIDE's `PWR_GND` feed-through slightly over −60 dB.
19. `C-CM-BREATH` needs hand-matching from one reel on an LCR meter (buy ≥10) — a build burden.
20. Offset leg hangs on the raw −12 V rail (not quiet since ADR 0027) and needed an RC; rest level moves −0.54 to
    +0.22 V with the rail's tolerance.
21. The `DAC_AVDD` rail's noise is the largest electronic noise term; breath zero and offset both depend on a rail
    whose name suggests the DAC.
22. ADR 0003's OPA2197 swing-to-rail argument for the instrument buffer is flagged "Re-argue it against the load,
    or drop the claim" (instrument side).
23. Sensor supply risk (ST transfer, thin stock, 99-week lead) and moisture — sensor is a wear part.
24. Module-side ESD on the pair rests on 10 kΩ 0805 thin film + BAV99 to rails [inferred, §4.8].

**Live disagreements between documents**
- **R1b's value: closed.** "fifty times" (receive page) vs "about 13 dB" (carrier page) — settled 2026-09-30 by
  sim at ~13.5 dB (LINK §Where the two ends disagree — closed). LINK still carries both statements as record, and
  its text "What `R1b` buys back is about 13.5 dB… not the 34 dB" is the live one.
- ADR 0003 `## Decision` (digital path to the jack) vs its later analog section (§1.3).
- ADR 0003 "0.5 mV/K → 23 mV" vs RX "nothing supports that figure" (§4.2).
- ADR 0003 §Impedance and bandwidth: "~159 Hz of real bandwidth", "Band-limit at both ends, around 500 Hz", "58 dB at
  500 kHz" — superseded by its own 2026-10-04 amendment but still in the body. `U-BREATH` BOM row still says "~1ms
  response = ~159Hz corner".
- Issue #32 comment "sample rate raised" vs ADR 0003 "the sample rate stays 4 kHz".
- `POT-OFFSET` BOM description "zero at centre" vs its notes and OUT.
- Spare op-amp halves: `U-OPA-PITCH` row and OUT say **one** spare (`U-MOD-C` B; `U-REF-BUF` B drives the LED).
  `U-RESP` row says "two spare halves (U-REF-BUF B, U-MOD-C B)"; `POT-OFFSET` row says "a spare half exists:
  U-REF-BUF B"; RX §Why `REF` is trimmed says the buffer "costs the last spare OPA2197 half". The first is current.
- `TRIM-RESP`: 3296X side-adjust (BOM, SHAPER, ADR 0024) vs 3224W top-adjust on the rear (`config/module.yaml`,
  module-main README).
- "ADR 0024 point 18" cited by RX and panel.md; not found in ADR 0024.
- `breath-chain-curve-clip` (−3.66 V, −5.54 V, 4.90 V) vs its owner README's table (−3.67 V, −5.56 V, 4.87 V).
- SHAPER "×0.83 at pp" vs sim README 0.82.
- LINK §Why the filter is ahead: "a 2.4 GHz radio two metres away" vs ROADMAP E11 "there is no radio (ADR 0015)".
- LINK Interfaces says the in-amp output goes "Into the panel GAIN/OFFSET stage"; RX says into the response shaper
  first. RX is current.
- RX §Commissioning lists 3 steps (no `TRIM-RESP`); OUT and ROADMAP list 4.
- LINK §The gain derived: "jack span 9.94 V" is really the in-amp span.

---

## 7. Old parts list (from the four `bom.csv` fragments)

No row carries `status` other than `selected` except `KNOB-BREATH` (`candidate`, master BOM). "Avail." notes are
exactly what the rows say; blank = nothing stated.

### 7.1 `hardware/interfaces/breath-sense-link/bom.csv` (instrument side unless noted — frozen)

| Ref | Qty | Part / MPN | Mfr | Pkg | Avail. / flags |
|---|---|---|---|---|---|
| `U-BREATH` | 2 | MPXV4006DP | STMicroelectronics (ex-NXP) | case 1351-01 SMT gull-wing | **Supply risk.** 2026-10-03: DigiKey 0 stock, 125 due 2027-01-04, 99-week lead, $31.27; LCSC C5190605 3 pcs at $24.53; Maritex 92 at $43.62; Avnet/Newark/ST 0. Never a broker (counterfeits). Fallback MPXV7007DP (ST direct had 997) |
| `R-SER-BREATH-INST` (R1, R1b) | 2 | ERJ-P08F1001V, 1 kΩ 1 % 0.66 W anti-surge | Panasonic | 1206 | LCSC C4261071, JLC 4,299 (2026-10-03). Unretrofittable |
| `D-TVS-BREATH` | 2 | PESD12VL1BA,115 | Nexperia | SOD-323 | LCSC C38558 |
| `R-SER-BREATH` (R2, R3) — **module** | 2 | 10 kΩ 0.1 % thin film | — (no MPN) | 0805 | |
| `C-SENSOR-VS-BULK` | 1 | CL21B105KBFNNNE, 1 µF X7R 50 V | Samsung | 0805 | LCSC C28323 |
| `C-SENSOR-VS-HF` | 1 | CL21C103JBFNNNE, 10 nF C0G 50 V | Samsung | 0805 | LCSC C27071 |
| `C-SENSOR-OUT` | 1 | CC0805JRNPOYBN471, 470 pF C0G | Yageo | 0805 | LCSC C277525 |

### 7.2 `hardware/module/breath-receive-stage/bom.csv`

| Ref | Qty | Part / MPN | Mfr | Pkg | Avail. / flags |
|---|---|---|---|---|---|
| `U-OPA-PITCH` | 6 (module-wide; breath uses U-REF-BUF A/B and the two output-stage halves) | OPA2197 (order code on `U-RESP`: OPA2197IDR) | TI | SOIC-8 | Zo 375 Ω, 1 nF max C load, GBW 10 MHz, SR 20 V/µs |
| `U-DIFFRX` | 1 | INA828IDR | TI | SOIC-8 | |
| `R-GAIN-INAMP` | 1 | 42.2 kΩ 0.1 % thin film | — | 0805 | |
| `R-BIAS-INAMP` (R4, R5) — row lives in `hardware/module/pitch-stage/bom.csv`, not in any breath fragment, though the parts are on the breath-receive sheet | 2 | 1 MΩ 1 % | — | 0805 | no MPN |
| `TRIM-BREATH-ZERO` | 1 | 3296X-1-103LF, 10 kΩ 25-turn side adjust | Bourns | THT | LCSC C111776; hand assembly |
| `R-ZERO-TOP` | 1 | 0805W8F4222T5E, 42.2 kΩ 1 % | UNI-ROYAL | 0805 | LCSC C17686 |
| `D-CLAMP-BREATH` | 2 | BAV99 | — | SOT-23 | |
| `C-DIFF-BREATH` | 1 | CC0805JRNPO9BN681, 680 pF C0G | Yageo | 0805 | LCSC C107121 |
| `C-CM-BREATH` | 2 (buy ≥10 to pair) | CC0805FRNPO9BN680, 68 pF C0G 1 %, hand-matched ±0.5 % | Yageo | 0805 | LCSC C541517; hand-fitted after measuring |
| `C-DIFF-BW-1K5` | 1 | GRM2165C1H392JA01D, 3.9 nF C0G | Murata | 0805 | LCSC C97901 |
| `C-DIFF-BW-500` | 1 | C2012C0G1H103JT000N, 10 nF C0G | TDK | 0805 | LCSC C76626 |
| `U-BW-SW` | 1 | TMUX6112PWR | TI | TSSOP-16 | LCSC C2673384 |
| `SW-BREATH-BW` | 1 | NKK M2024SD4G01 | NKK | panel, solder lug | **"Stock for this order code not yet checked"** |
| `R-BW-COM` | 1 | 0805W8F4701T5E, 4.7 kΩ 1 % | UNI-ROYAL | 0805 | LCSC C17673 |
| `R-BW-PD` | 2 | 0805W8F1002T5E, 10 kΩ 1 % | UNI-ROYAL | 0805 | LCSC C17414 |
| `R-BW-FILT` | 2 | 0805W8F1003T5E, 100 kΩ 1 % | UNI-ROYAL | 0805 | LCSC C149504 |
| `C-BW-FILT` | 2 | CC0805KRX7R9BB104, 100 nF X7R 50 V | Yageo | 0805 | LCSC C49678 |
| `R-LEDB-TOP` | 1 | 0805W8F1003T5E, 100 kΩ | UNI-ROYAL | 0805 | LCSC C149504 |
| `R-LEDB-BOT` | 1 | 0805W8F1002T5E, 10 kΩ | UNI-ROYAL | 0805 | LCSC C17414 |
| `R-LEDB-BASE` | 1 | 0805W8F1001T5E, 1 kΩ | UNI-ROYAL | 0805 | LCSC C17513 |
| `D-LEDB` | 1 | 1N4448W-E3-08 | Vishay | SOD-123 | LCSC C3313020 |
| `Q-LEDB` | 1 | MMBT3904 | Changjiang (JSCJ) | SOT-23 | LCSC C20526 (basic) |
| `R-LEDB-SENSE` | 1 | 0805W8F1800T5E, 180 Ω | UNI-ROYAL | 0805 | LCSC C25270 |
| `R-LEDB-A` | 1 | 1206W4F1001T5E, 1 kΩ | UNI-ROYAL | 1206 | LCSC C4410 |
| `J-LED-BREATH` | 1 | B2B-XH-A(LF)(SN) | JST | THT 2.5 mm | LCSC C158012 |
| `LED-BREATH` | 1 | 605-2211-110F, green 3 mm in chrome M5 housing | Dialight | panel, D5.2 hole | |
| `CBL-LED-BREATH` | 1 | XHP-2 + 2 × SXH-001T-P0.6, 26 AWG | JST | hand-built | LCSC C144401, C140573 |

### 7.3 `hardware/module/breath-output-stage/bom.csv`

| Ref | Qty | Part / MPN | Mfr | Pkg | Avail. / flags |
|---|---|---|---|---|---|
| `POT-GAIN` | 1 | R0904N-B50K L-25 KC | Song Huei | 9 mm vertical THT | bought from Thonk; hand-placed |
| `POT-OFFSET` | 1 | R0904N-B10K L-25 KC | Song Huei | 9 mm vertical THT | |
| `R-GAIN-FLOOR` | 1 | 7.15 kΩ 1 % | — | 0805 | no MPN |
| `R-BREATH-IN` | 1 | 10 kΩ 1 % | — | 0805 | no MPN |
| `R-BREATH-FB` | 1 | 40.2 kΩ 1 % | — | 0805 | no MPN |
| `R-BREATH-OFF` | 1 | 21.0 kΩ 1 % | — | 0805 | no MPN |
| `R-BREATH-OFFNEG` (-A, -B) | 2 | 0805W8F4752T5E, 47.5 kΩ 1 % | (UNI-ROYAL by MPN) | 0805 | LCSC C26011 |
| `C-BREATH-OFFNEG` | 1 | CL31B105KBHNNNE, 1 µF X7R 50 V | Samsung | 1206 | LCSC C1848 (basic) |
| `C-OUT-BREATH` | 1 | GRM3195C1H103JA01D, 10 nF C0G | Murata | 1206 | LCSC C97928 |
| (board-level, master BOM) `R-OUT-PROT` | 1 of 6 | 1 kΩ 1 % ≥500 mW ("specify 0.66–1 W", ERJ-P08 class) | — | 1206 | |
| (board-level) `D-JACK-CLAMP` | 1 of 6 | BAV99 | — | SOT-23 | |
| (board-level) `J-CV` | 1 of 6 | PJ398SM (Thonkiconn) | — | THT | |
| (master BOM) `KNOB-BREATH` | 3 | Davies 1900h clone, T18, black (Thonk) | — | — | `candidate` |

### 7.4 `hardware/module/breath-response-shaper/bom.csv`

| Ref | Qty | Part / MPN | Mfr | Pkg | Avail. / flags |
|---|---|---|---|---|---|
| `U-RESP` | 1 | OPA2197IDR | TI | SOIC-8 | LCSC C139363 |
| `POT-RESP` | 1 | RV09AF-40-25B-B50K-0C | Alpha | 9 mm vertical THT (R0904N footprint) | |
| `D-RESP` | 2 | 1N4448W-E3-08 (NOT 1N4148W; NOT Diotec's SOD-123F) | Vishay | SOD-123 | LCSC C3313020; no vendor SPICE model banked |
| `R-RESP` | 1 | 0805W8F2701T5E, 2.7 kΩ 1 % | UNI-ROYAL | 0805 [package column holds description text — a CSV slip] | LCSC C17530 |
| `TRIM-RESP` | 1 | 3296X-1-103LF, 10 kΩ ±10 % sealed 25-turn | Bourns | THT side adjust | LCSC C111776; hand assembly |
| `R-RESP-DIV` | 2 | 0805W8F1002T5E, 10 kΩ 1 % | — | 0805 | LCSC C17414 |
| `R-RESP-FB` | 1 | 0805W8F1002T5E, 10 kΩ 1 % | — | 0805 | LCSC C17414 |
| `R-RESP-IN` | 1 | 0805W8F2002T5E, 20 kΩ 1 % | — | 0805 | LCSC C4328 |
| `R-RESTORE-IN` | 1 | 0805W8F1002T5E, 10 kΩ 1 % | UNI-ROYAL | 0805 | LCSC C17414 |
| `R-RESTORE-FB` | 1 | 0805W8F2002T5E, 20 kΩ 1 % | UNI-ROYAL | 0805 | LCSC C4328 |

### 7.5 Parts that stay with the kept panel (breath)

`POT-GAIN`, `POT-OFFSET`, `POT-RESP` (positions, footprints, tapers, the one detent), `KNOB-BREATH` ×3, the BREATH
jack `J-CV-BREATH` (top-left of the jack block), and — if the owner's 2026-10-04 additions are honoured —
`SW-BREATH-BW` (NKK M2024, D-flat hole) and `LED-BREATH` (Dialight 605-2211-110F, M5 hole), neither yet cut into
the panel.

---

## 8. Requirements a redesign inherits (my condensation; each traces to the sections above) [inferred as a list]

1. Input: differential, 1 kΩ per leg source, 0.265 V (0.152–0.378 V) to 4.86 V on a floating-when-unplugged pair;
   ~0.2–1.1 V pedestal and up to 5.72 V if the fallback sensor is ever fitted. Sense against `AGND_SENSE`, never
   local ground. Give the inputs a DC bias return; unplugged must not rail.
2. No digitisation and no DAC/firmware dependence in the path; `CLR` and `VREFOUT` must not touch it.
3. Pedestal nulled ahead of the gain control by a set-once trim covering the whole spec band.
4. GAIN 0.5×–4× (of a 0→10 V-at-full-sensor-span reference), no mute at minimum, working point near noon.
5. OFFSET bipolar ≈ ±5 V, CW positive, independent of GAIN. (Old design's zero is 19° off centre — a known wart.)
6. CURVE: log ↔ linear at centre click ↔ exp, ≥1.5× at a hard blow at the exp end (owner), linear at the detent.
7. Jack nominally 0–10 V, capable of ±~11.5 V, 1 kΩ output, stable into mults.
8. Bandwidth selectable 500 Hz / 1.5 kHz / wide (~10 kHz) by a panel 3-way toggle, left = 500, right = wide; RF and
   switching-hash filtering ahead of the first active device in every mode; jack RC not a band-limit.
9. Breath LED whose brightness follows the jack CV, dark at ≤0 V, no error on the CV.
10. Link CMRR ≥58.5 dB DC → band top (WIDE: DC–7 kHz by owner acceptance), given 1 % 1 kΩ source resistors and
    mismatched 19 pF TVS capacitances at the far end.
11. Electronics noise well under the sensor's (old: 12–36 µV rms vs 0.33–1.45 mV).
12. Survive +12 V on either conductor, a crossover cable, hot-plug of a 2 m cable, and an unpowered module with a
    live instrument.
13. Trimmers side-adjust at the board edge, set once with the module out of the rack.
