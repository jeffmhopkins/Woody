# B1 — What the module's CV outputs must do (digest of the old design)

Scope read: `docs/decisions/0004-cv-interface-module.md`, `docs/decisions/0006-cv-channel-allocation.md`,
`hardware/module/{dac8568,pitch-stage,mod-channels,digital-and-supervision,link-supervision}/**` (pages, notes, bom, sim READMEs),
`hardware/module/module.md`, `hardware/module/power-entry/power-entry.md` (DAC rail, logic rail, fuses), all `hardware/module/*/bom.csv`
+ `hardware/module/bom.csv`, `hardware/boards/module-main/README.md`, `config/figures.yaml`, `docs/reference/latency-budget.md`,
`ROADMAP.md`, `firmware/README.md`. Owner quotes also pulled from ADRs 0005/0023/0024/0027 where they touch module electrics.
NOT read: `docs/review/`, `docs/log/`, `docs/research/`.

Conventions: "ADR4" = ADR 0004, "ADR6" = ADR 0006. `[inferred]` marks my inference. Everything else is quoted/paraphrased from the cited file.
Current state is reported; supersessions are noted where an old value is still easy to trip on.

---

## 0. One-page orientation

- Six jacks: BREATH, PITCH, MOD 1–4. Only FIVE come from the DAC (pitch + 4 mods). **Breath never passes through the DAC** — it is analog end-to-end, differential over the umbilical (ADR6 table + "Six jacks…"; ADR4 "The watchdog's scope…").
- DAC: one DAC8568 **C grade** (`DAC8568ICPWR`), internal 2.5 V ref ×2 → 0–5 V out, AVDD = `dac-rail` (5.23 V nom, 5.11–5.35 V all corners; hard window 5.00–5.50 V).
- DAC channel map (netlist `hardware/module/dac8568/netlist.yaml`): ch1=VOUTA → pitch; ch2–5=VOUTB–E → mod 1–4; ch7=VOUTG → shared mod reference 3.3333 V (`mod-reference`); **ch6 (VOUTF) and ch8 (VOUTH) spare, unconnected**.
- Pitch: `Vout = 2·Vdac − 2.500 V`, DAC window 0.25–4.75 V → −2…+7 V (9 octaves at 1 V/oct); full DAC span gives −2.5…+7.5 V (±600 cents firmware reserve).
- Mods: `Vout = 4·Vdac − 3·V_ref`, V_ref = 3.3333 V → ±10.000 V at the op-amp output, ±9.90 V at a jack into 100 kΩ (`mod-jack-range`).
- Module is "dumb": no processor, write-only SPI link (no MISO), no watchdog, no presence detect. Firmware refreshes all six DAC words every 250 µs pass.

---

## 1. Each output: range, scaling, accuracy

### 1.1 PITCH

| Requirement | Value | Source |
|---|---|---|
| Scaling | 1 V/oct | ADR6 decision table |
| Jack range | −2 V … +7 V from the DAC's *used* window 0.25–4.75 V; slope exactly 2.000, intercept −2.500 V | `pitch-stage.md` "It is a non-inverting amplifier…" |
| Full-code range | 0–5.000 V DAC → −2.500 … +7.500 V; the 0.5 V at each end of the DAC is **calibration headroom** (±600 cents of firmware offset authority), NOT a transposition limit. Also there because "the DAC8568 at AVDD = 5 V cannot reliably swing to its own supply" | ADR6 "Consequences elsewhere"; `pitch-stage.md` "Headroom" |
| Playable range used | fingering spans ~2.5–3 octaves inside the 9 V range; firmware may transpose freely (octave shift is firmware, an analog panel octave switch was considered and declined) | ADR6 "What the reserve is"; ADR4 "Considered and declined: an octave switch" |
| Resolution | 16-bit; 5 V/65536 = 76 µV at DAC ×2 = ~153 µV/LSB at the jack ≈ 0.18 cent `[inferred from ADR6 "153 µV/LSB on a 10 V span"]` | ADR6 "The cost" |
| Precision class | "Calibrated" — the only channel that must be musically accurate | ADR6 table; "Calibration effort concentrates on one channel" |
| Output filter | must be FAST: 10–20 kHz corner ("a soft filter on pitch CV is an audible glide on every note change"; portamento belongs in firmware). As built −3 dB at 12.2 kHz, −41 dB at 1 MHz | ADR6 "Why dedicating…"; latency-budget rule 5; `pitch-stage.md` |
| Update | 4 kHz loop plus "immediate update on note change" ("must not wait for its turn in a round-robin") | ADR6 "Channels do not share an update rate" |
| Power-on state | **0 V (a VCO's base note), not subsonic**, to DAC zero-code error: +8 mV max. Held ~1 s until firmware enables the reference. After the reference is enabled, a `CLR` parks pitch at **−2.500 V** | ADR6 power-on table; `pitch-stage.md` "Power-on is 0.000 V" |

**Drift budget — `pitch-cents-budget` = 0.76 cents worst-case linear sum, 0.45 cents RSS** (drift over 10 °C *after* trim, worst note in −2…+7 V; owner page `pitch-stage.md` "What limits accuracy, in order"; register `config/figures.yaml`). 1 mV = 1.2 cents. Every term:

| Term | Spec | Lever | Cents /10 °C |
|---|---|---|---|
| DAC internal reference | 5 ppm/°C max (C grade; A/B would be 25 max) | 7 V (pivots at 0 V) | **0.42** — largest, untrimmable |
| DAC gain tempco | ±1 ppm FSR/°C typ (no max published) | 10 V of jack span | 0.12 |
| DAC offset drift | ±0.5 µV/°C typ | ×2 | 0.012 |
| LT5400 ratio tracking | 0.2 ppm/°C typ, taken at 1 ppm/°C max | 2.25 V (ratio pivots at +2.5 V) | 0.027 |
| TRIM-GAIN vs R-GAIN-CTR | ~100 ppm/°C cermet on 100 Ω of 10 kΩ | 2.25 V | 0.034 |
| V_ref trim network | 25 ppm/°C thin film, ratios scaled by g/(1+g) and a(1−w) | ×1 (offset) | 0.06 |
| OPA2197 Vos drift, both halves | ±2.5 µV/°C max | follower ×1, stage ×2 | 0.09 |
| **Sum / RSS** | | | **0.76 / 0.45** |

NOT in the budget (scope field of the figure): static errors removed by trims + firmware (DAC INL ±4 LSB typ = 0.66 cents / ±12 LSB = 2.0 cents — ADR6 "division of labour"; initial offsets/ratios); ground-path terms from the instrument's supply current (was 5.7–7.2 cents module ground + ~4.8 cents rack bus, **removed at source by ADR 0027's isolated supply; <0.01 cents residual**); loads. Simulated LED-PWM-to-pitch coupling: `led-pwm-pitch` 0.0034 cents p-p nominal / 0.011 worst. Context for "how good is good enough": a well-compensated analog VCO drifts ~0.35 cents/K (ADR6 "What it costs, honestly").

Key design insight behind the budget (`pitch-stage.md` "Why the offset reference must be VREFOUT"): the −2.5 V offset is derived from the SAME `VREFOUT` node the DAC's full scale references, so reference drift δ scales the whole transfer `(1+δ)(2·Vdac − 2.5)` — a pure *gain* error (pivot 0 V), never an offset. Offset error of 1 mV = 1.2 cents on every note; gain error of 100 ppm = 0.24 cents at −2 V, 0.84 cents at +7 V. ADR6 "The offset reference is VREFOUT, buffered — not the rail": a divider off ±12 V would have put ~22 cents p-p of LED-correlated FM and 12.5 cents steps on pitch ("the only class of pitch error that moves while you play").

**Calibration procedure**
- Hardware first, firmware second (ADR6 "Pitch gets trim pots").
  1. E7 (ROADMAP): measure `DAC_AVDD` (pass 5.00–5.50 V; on first build BEFORE fitting U-DAC and U-LVL-MOD); raw codes → expected volts on all six channels; "DAC saturation vs AVDD" — raise top codes and find where they compress.
  2. E8: trim analog gain and offset. Procedure (`pitch-stage.md` "The trims still interact one way"): play highest note → adjust **gain**; play lowest note → adjust **offset**; repeat twice. Offset does not touch gain; gain touches offset (both come from k).
  3. E9: **multi-point** firmware table, ~one point per octave (11, like Yarns/O&C/PER|FORMER), stored in NVS with version + checksum in its own slot; verified against a real VCO by ear and frequency counter, "loaded the way it will be played". ADR6 "Firmware defaults": put the two-point anchors inside the musically used range, not at −2/+7 V. (ROADMAP E9 says the row once said "two-point" and was corrected to multi-point; ADR6 "Test equipment" still says "take the two-point fit with the meter, then verify" — read as: two-point trim, multi-point table.)
  4. E9 gates: pitch stability into worst-case cable capacitance (open, 100 kΩ, passive mult, short) — "A GATE, not a reassurance"; DC load sweep open/100k/50k/33k should show zero shift; pitch scoped while LEDs sweep (E6/E9, again at M8).
  5. Failure handling: blank/corrupt NVS → hard UNCALIBRATED indication (ROADMAP line ~224).
- Firmware also keeps a per-load affine `(gain, offset)` preset — "no longer load-bearing" since the jack-side tap; kept as a convenience (ADR6 "Adopted… Consequences").
- Calibration is done **with the module out of the rack**, trimmers side-adjust at the board edge (owner, 2026-10-04, ADR 0024).

**Trimmers that exist, and why** (all Bourns 3296X side-adjust, through-hole, hand-assembled)
- `TRIM-GAIN` 200 Ω (3296X-1-201LF, LCSC C111787), in series with LT5400 R2, CW end strapped to wiper (fails to known R, not open); centred by `R-GAIN-CTR` 100 Ω 0.1 % in series with R1 → ratio (R2+t)/(R1+100): **±1 % bipolar**, exactly 1 at mid-travel (sim: gain 1.990–2.010). Real authority ±0.86…±1.16 % because LT5400 B-grade absolute tolerance is ±15 %. Why: DAC gain error ±0.15 % FSR max is bipolar; ±1 % suffices because jack-side feedback removed the load divider the old ±5 % had to absorb.
- `TRIM-OFFSET` 10 k (3296X-1-103LF, LCSC C111776), across VREFOUT–AGND, wiper via `R-VREF-INJ` 22.1 k into the reference follower's (+) node against `R-VREF-SER` 1 k; follower gain 1.02 (`R-VREF-FB` 200 Ω / `R-VREF-GND` 10 k) → V_ref = 2.500 V at mid, **−60 / +50 mV** (−72 / +60 cents of intercept). Sits AHEAD of the buffer so it moves the intercept only, gain not at all. Its 10 k track to ground is also what holds the 3-state VREFOUT pin at 0 V while the DAC reference is disabled (power-on).
- History worth knowing (ADR6 "Why firmware alone was not enough"): the original two reasons for trimmers ("firmware has no offset authority", "ratio 9/5 not buildable") were BOTH withdrawn by the ADR itself; survey found **zero** trimmers on DAC-derived CV outputs in Yarns, Marbles, Stages, O&C, Sol, Befaco MIDI Thing, MTM Workshop Computer, PER|FORMER (all firmware tables; Mutable gets 1–2 cents with 1 % resistors). "The trimmers stay", shrunk. → For a redesign: trimmers are an agent/ADR conclusion, not an owner requirement; the owner's related decision is only *where* they are adjusted from (side, out of rack).
- "Two offset authorities in series would be a split-brain failure": trimmer is the offset authority for pitch; DAC ch7 is the offset authority for mods; neither group has both (ADR6).
- Other module trimmers (not CV-output): `TRIM-BREATH-ZERO` 10 k, `TRIM-RESP` 10 k. (A `TRIM-DAC-RAIL` existed for hours on 2026-10-01; deleted with the LM317L.)

**Output impedance / "loop tapped at the jack"**
- `R-OUT-PROT` 1 kΩ is in series with every output. On pitch the **DC feedback is tapped at the jack side** (R2 + TRIM-GAIN from the jack), so the 1 kΩ is inside the loop: DC output impedance ≈ 0, gain identical for any load from open to 2 kΩ (~1 ppm residual; sim `dc-transfer`). Before this, 1 kΩ into 100 kΩ cost −11.9 cents/octave (−23.5 into 50 kΩ) and a re-patch cost up to 58 cents at five octaves.
- AC loop: `C-FB-PITCH` 2.2 nF C0G **from op-amp OUTPUT to (−) input — NOT across R2** (across R2 = 18° phase margin with 2 m cable, <10° with four destinations). Handover 7.2 kHz. It is compensation, not a filter (shelf, max 6.02 dB). Tracked as `pitch-compensation`.
- `C-AA-PITCH` 10 nF C0G with `R-OPAMP-IN` 1 k = 15.9 kHz, ahead of the op-amp (the real reconstruction filter). `C-FILT-PITCH` 10 nF C0G at the jack (RF/glitch shunt; place at `J-B2B-MOD` pin 14). Dielectric rule: **C0G or film, never X7R** (X7R is piezoelectric → microphonic detuning; DC-bias moves the corner ~30 %).
- Phase margin 69° at every load (sim), BUT the AC sweep is blind to the DC/AC handover ringing:
  - octave step: <5 % overshoot with ≤2.2 nF extra on the jack; 6.2 % at 4.7 nF, 11 % at 10 nF, 20 % at 22 nF;
  - `pitch-mult-overshoot`: passive-mult PITCH to a MOD jack's 82 nF → **41.6 %** (5 semitones transient); to BREATH's 10 nF → 11.4 %. With the other output's own 1 kΩ also present: ~15 % and ~0.
  - jack shorted (every plug insertion): DC feedback is zero, amp rails; on release back within a cent in <0.2 ms with a several-volt click (to ~−8 V from −2 V; +10.4 V from +7 V). 0.15 W in R-OUT-PROT while shorted.
  - patched to another stiff output at a rail: loop FIGHTS it — 0.53 W (0.59 W worst corner) in R-OUT-PROT, over its ≥500 mW spec; op-amp 24 mA (limit 65). Owner accepted (see §4).
- ADR6 calls the jack tap "the highest-risk change in the module". Still open, decided by E9 bench.

**Load assumptions**
- Typical destination 100 kΩ (one VCO); 50 kΩ = two VCOs on a passive mult; 33 kΩ three. Pitch is load-independent by construction; advice "use a buffered mult for pitch" remains (ADR6 "What this costs").
- Cable: 2 m patch cable, 200–800 pF simulated.
- Survive short to ground and output-to-output patching (ADR4 "1 kΩ series resistors on every CV output").

### 1.2 MOD 1–4

| Requirement | Value | Source |
|---|---|---|
| Range | **bipolar −10…+10 V at the op-amp output**, using the DAC's full 0–5 V (0 V→−10, 2.5 V→0, 5 V→+10). At a jack into 100 kΩ: **±9.90 V nominal; worst-case span 19.77–19.83 V (−1.14/−0.84 %)** = `mod-jack-range` | ADR6 table + "Mod channels are bipolar"; `mod-channels.md` Tolerance |
| Why ±10 | "The point is not to *output* ±10 V routinely — it is to be **able** to"; unipolar 0–10 V would have permanently foreclosed ±5 V LFO / through-zero. Firmware selects per-channel range (0–5, 0–8, 0–10, ±5, ±2.5 V). **Default 0–8 V; bipolar is opt-in per channel** | ADR6 "Mod channels are bipolar", "Firmware defaults" |
| Resolution | 305 µV/LSB on 20 V (vs 153 µV on 10 V) — "irrelevant against anything a modulation CV drives" | ADR6 "The cost" |
| What they carry | Generic/assignable: per-channel source, scale, offset, curve, slew set in instrument configuration (routing matrix in NVS). Sources top out ~400 Hz (IMU etc.); a gate can be assigned to one | ADR6 Decision; firmware README "Data, not code" |
| Accuracy | "linear and repeatable, not musically accurate"; "Nobody's ear cares whether a modulation CV is 2 % off". No trimmer; firmware scaling only. As built: zero ±5.0 mV, span ±0.15 % at the op-amp output (0.1 % resistors); load term dominates at the jack (−0.99 % into 100 kΩ). On a pitch-like use: −11.9 cents/oct nominal (−13.7…−10.1) — "anything pitch-like belongs on channel 1" | ADR6; `mod-channels.md` |
| Filter | uniform ~2 kHz reconstruction: 1 kΩ × 82 nF C0G = **1.94 kHz**, on the jack side of R-OUT-PROT (feedback from op-amp output, so the 1 k isolates the cap). Reason: at 4 kHz update a 400 Hz signal's first ZOH image is at 3.6 kHz, −19.2 dB; a 15 kHz corner does nothing to it. Smoothing is software, per channel | ADR6 "Channels do not share an update rate" |
| Update rate | 4 kHz (2 kHz left a −12.6 dB image at 1.6 kHz) | ADR6 |
| Power-on / CLR | **0 V** (both terms zero because the offset is itself a DAC channel) to zero-code error −12…+16 mV; a brief ±0.12 V spike at AVDD arrival from the DAC's power-on glitch × stage gains (recorded) | ADR6 power-on table; `dac8568/sim/README.md` |
| Stability | no overshoot at any load incl. passive mults; 91.6° PM; crosstalk 0.1 mV between channels on a full-scale edge, V_ref node 2.2 mV transient | `mod-channels/sim/README.md` |
| Rail headroom | ±10 V does not clip with rails at 10.8 V (sim `range-supply`) | same |

Live disagreement to know about: ROADMAP E10 still says "Four mod channels trimmed" — ADR6 (amended 2026-10-01) says "'Trimmed' on Mod 1–4 meant firmware scaling; they carry no trimmer".

Open (`mod-channels.md` "Still open"): whether all four need ±10 V — "if E10 finds nothing in the rack wants bipolar on more than two of them, two channels could go unipolar 0–10 V". Not to change speculatively.

### 1.3 BREATH (for completeness — not a DAC output)
- 0–10 V nominal, "offsettable ±5 V"; panel GAIN 0.5–4× (noon ≈ 2.16× working gain), OFFSET −5…+5 V, CURVE (response shaper, centre detent). Order is gain first, then offset (ADR6 "Breath knobs are analog"). "Trimmed" class.
- Analog end-to-end by decision: "it is the one channel where output steps reach the ear" (ADR6). No DAC channel touches it; DAC ch6 used to drive an ambient-zero into the in-amp REF and was **deliberately freed** ("leaving it unclaimed is the point").
- Jack RC: 1 kΩ × 10 nF C0G = 15.9 kHz (only isolates the cable since #32); band-limit is a panel 3-way toggle ahead of the in-amp (495 Hz / 1.57 kHz / ~10 kHz).
- No defined power-on state: with the instrument absent it sits at the OFFSET knob position less 0.29–2.3 V; up to ~7–8 V standing CV possible. "Accepted" (ADR6 power-on table notes).
- Note: POT-OFFSET's top and TRIM-BREATH-ZERO's divider hang on `DAC AVDD` (ratiometric), and `DAC_AVDD` crosses to the jack board on J-B2B-MOD pin 12 — a breath dependency on the DAC rail to remember if the DAC rail changes.

### 1.4 DAC channel allocation (ADR6 table; netlist)

| DAC ch (pin) | Drives | Value/Range | Notes |
|---|---|---|---|
| 1 (VOUTA) | PITCH | 0.25–4.75 V used | via R-OPAMP-IN 1 k + C-AA-PITCH |
| 2–5 (VOUTB–E) | MOD 1–4 | 0–5 V | via R-OPAMP-IN each |
| 6 (VOUTF) | **spare** | — | was breath ambient-zero; freed deliberately |
| 7 (VOUTG) | shared mod offset reference | **3.3333 V** (`mod-reference`), refreshed every pass | buffered by one OPA2197 half, drives 4×10 k (1.33 mA). Writing the old 2.5 V gives −7.5…+12.5 V and clips positive |
| 8 (VOUTH) | **spare** | — | |

"Six of eight channels used, two spare." Each DAC output pin has `R-BIAS-DAC` 100 k to ground (qty 6) so op-amp (+) inputs have a DC path before power-on reset.
Why an octal: "Eight-channel parts cost barely more than quads… no reason to design into a hard limit of four" (ADR6; alternates named: DAC8568 or AD5676).

---

## 2. The DAC

| Topic | Fact | Requirement or consequence? |
|---|---|---|
| Part | TI `DAC8568ICPWR` (TSSOP-16, 0.65 mm). Order code is I-then-grade: `ICPW`, NOT `CIPW` (the banked datasheet file is misnamed `DAC8568CIPW.pdf`). LCSC stocks the R reel | part detail |
| Why grade C | (a) grade selects **reference gain**: C/D = ×2 → 5.000 V FS; A/B = ×1 → 2.5 V FS (would halve everything; ch7 could not reach 3.33 V). (b) grade selects **reset state**: A/C power up/clear to zero scale; B/D to midscale. Zero-scale is needed because mods compute 4X−3X = X → 0 V only if X = 0 (B/D would put +2.5 V on all four mod jacks and park pitch octaves up). (c) C/D ref tempco 2 typ/5 max ppm/°C vs A/B 5/25 — the 0.42-cent budget row depends on it. "Only C satisfies both" | consequence of part + topology. The underlying REQUIREMENTS are: defined benign outputs at power-on; ≥5 V-class DAC span to keep stage gain low (ADR4: 5 V DAC needs 1.8–2× gain vs 3.6× at 3.3 V — "everything the scaling stage amplifies… 5 V halves it") |
| Internal reference | Used (2.5 V, ×2). **Disabled by default after every power cycle** → must be firmware's FIRST DAC write, and is in the periodically refreshed "sticky register" set. While disabled, VREFIN/VREFOUT is 3-state. `C-VREF-DAC` 100 nF at the pin (datasheet minimum). VREFOUT also feeds the pitch offset network (load ~0.1 mA → ~3 µV). External VREFIN on C/D must be ≤ AVDD/2 — forecloses an external ref above ~2.6 V | consequence of part. Design choice (agent/ADR): "The DAC's internal reference is kept… largest drift term and the only untrimmable one… An external reference is the way to attack it if that ever matters" (ADR6) |
| AVDD (`dac-rail`) | 5.23 V nominal from LT3042 (`U-REG-DAC`) with `R-SET-DAC` 52.3 k 0.1 %; 5.11–5.35 V at all corners; **5.00 V hard floor, 5.50 V operating max, 6.0 V abs max**. Floor because C grade is specified only for AVDD 5.0–5.5 V and the output buffer cannot reach 5 V FS below it ("top calibration point lands in the nonlinear region, which corrupts the whole two-point fit"). Local regulator, not the rack +5 V (±5 %, moves with other modules). Load ≈4.5 mA (DAC 2.0 mA max + breath dividers + R-PULL-SYNC + U-LVL-MOD), 8.2 mA from +12 V. Start-up: over 5.00 V in 14–21 ms, no overshoot | Window is a consequence of the part. "No adjustment" and "local, not bus 5 V" are **owner** decisions (§4) |
| Digital input levels | V_INH = 0.625×AVDD = 3.27 V at dac-rail → 3.3 V logic cannot drive it; hence 74AHCT125 level shifter, which must run from DAC_AVDD so SYNC/SCLK/DIN never exceed AVDD+0.3 V abs max during rail sequencing | consequence of part (owner picked the option) |
| CLR | Active-low, falling-edge. **Tied inactive** via `R-CLR-PU` 10 k to AVDD; `LK-CLR` 2-pad solder link to ground for hand-assert at bring-up. Nothing drives it (watchdog deleted). Do NOT write ClearIgnore; leave clear-code register at default (zero scale) | "not restored" is an **owner** decision; the strap is a consequence |
| LDAC | **0 Ω strap to GND** (`R-LDAC`). Datasheet: for synchronous update "it must be connected to GND permanently"; pulled high with the LDAC register at default it gates every update and, with no MISO, firmware could never tell. Channels therefore update as each word lands (not simultaneously). Flagged for firmware: Table 11 "write to input register + update all (SW LDAC)" as the 6th word gives simultaneous update for free | consequence of part; agent conclusion |
| Power-on state | POR: all registers zero, outputs zero scale, reference off. Jacks: pitch 0 V (+8 mV max), mods 0 V (−12…+16 mV), breath undefined. Pitch within 100 mV of 0 V through power-up, glitch ±36 mV worst at pitch jack; mods ±0.12 V spike for a fraction of a ms. Outputs stay there until firmware's first writes (instrument start takes ≥42 ms through the load switch) | REQUIREMENT `[inferred as owner-level since it is user-visible; recorded as ADR6 "Resolved: what the outputs do at power-on"]`: no rail-slam or loud state at rack power-on |
| Umbilical unplugged / controller reset / load switch latches off | **DAC holds its last values indefinitely — pitch and mods drone/hold until the module's toggle… [see note] or rack power cycle.** Breath falls to the offset-knob level (analog, follows the sensor/absence). SPI inputs are held defined by pulls (SCLK↓, MOSI↓, CS↑ both sides: 5 `R-SPI-PULL` 10 k + `R-PULL-CS` 100 k to LOGIC_5V + R-PULL-SYNC to DAC_AVDD), buffer `OE` tied enabled. Firmware stall (NVS/OTA cache-disable) = stalled refresh, "the benign direction" | **Owner-accepted** behaviour (2026-09-30), not a consequence of the part |
| Normal "off" state | Panel toggle cuts the umbilical supply only; module, DAC and op-amps stay powered from the rack with SPI floating → the pulls. "the state the instrument spends most of its life in" (ADR4) | requirement of the system partition |
| Glitch | Datasheet power-on glitch ~10 mV (table) / ~18 mVpp (Fig. 57). No code-change glitch figure is recorded in these files; filters C-AA-PITCH/C-FILT-* are the stated answer to "DAC step glitches" | part property |
| Settling | ~10 µs booked (latency-budget) — estimate, to be measured | part property |
| Update rate / link | 4 kHz loop (250 µs); six 32-bit frames per pass at 2 MHz SPI = 96 µs; `loop-budget` 186–227 µs of 250 µs with polling transactions (interrupt-driven does not close). SPI mode 1; CS timing rules in firmware README. 8 kHz does not close. Refresh all six every pass, never write-on-change (no readback) | 4 kHz/2 MHz are design budgets (agent); <5 ms gesture-to-output target is the top-level requirement (latency-budget "Target") — key path 0.42–0.67 ms, breath digital copy 1.5–1.8 ms |
| Bit depth | 16 is enough: "Bit depth beyond 16… does not matter" | latency-budget |
| Hazard accepted | open `R-SET-DAC` drives DAC_AVDD to ~11 V (>6 V abs max) — owner accepted without clamp; mitigations: placement rule + measure rail before fitting U-DAC/U-LVL-MOD on first build | owner |

Note on "until the toggle is flipped": ADR4/link-supervision say "the rack holds the note until the module's toggle is flipped". The toggle only switches the umbilical supply; the DAC stays on rack power. `[inferred]` the note actually ends when the instrument is re-powered and rewrites, or the rack is power-cycled — the docs do not explain the mechanism. Worth confirming with the owner what behaviour they expect.

Deleted supervision, so the redesign knows what was tried (`link-supervision.md`): (1) 74HC123 frame watchdog asserting CLR after ~99 ms without CS edges — deleted because it cannot catch a firmware hang above the output loop (healthy edges forever), had undefined power-up Q, software-defeasible clear path, and fought "write a code, read the meter" calibration; (2) presence detect gating OE from umbilical +12 V (reads present with nothing attached) or from the breath line via LM311 (threshold inside the breath signal's range; locked out standalone bring-up; failed toward "present"). Restoration cost was estimated as LM311 + 2 caps + R-PRESENCE + 74AHCT14.

---

## 3. What was there: topologies, parts, protection, filters

**Pitch stage** (`pitch-stage.md`): two-resistor NON-inverting amp, gain 1+R2/R1 = 2 with R1=R2 = two 10 k sections of an LT5400 (1:1), V_ref 2.500 V at the bottom of the divider from a ×1.02 follower on VREFOUT (with the offset-trim injection network). DC feedback from the jack side of the 1 k, AC feedback (2.2 nF) from the op-amp output; DAC pre-filter 1 k/10 nF; 10 nF at jack; BAV99 rail clamp on the op-amp side; PESD15VL1BA at the jack on the jack board.

**Mod channels ×4** (`mod-channels.md`): two-resistor non-inverting amp per channel, gain 4 (R1 10 k to shared V_ref, R2 30 k feedback, 0.1 % 25 ppm thin film), one shared follower buffering DAC ch7 (3.3333 V) into all four R1s. Feedback from the op-amp output; then BAV99 clamp, 1 k, 82 nF to AGND, jack. "Do not split it into four buffers" — shared node gives common, not differential, offset error.

**Breath output** (`module.md`, `breath-output-stage.md`): in-amp (INA828, G≈2.16) → response shaper (antiparallel-diode, OPA2197 ×2 halves, POT-RESP + TRIM-RESP) → POT-GAIN attenuator with floor + buffer → ×4 inverting summer with bipolar offset from POT-OFFSET (DAC_AVDD to a −12 V-referenced leg) → 1 k / 10 nF → jack. Plus a breath-follow LED driver on a spare op-amp half.

**Alternative recorded, not adopted** (`mod-channels/notes.md`): single INVERTING amp with mid-reference on (+) — used by O&C, PER|FORMER, Yarns, MTM; `Vout = −4·Vdac + 5·V+` with V+ = 2.000 V; no reference buffer needed (returns an op-amp half), inverts (firmware sign flip). Unsafe only if the reference is a passive divider off VREFOUT (CLR → +10 V on four jacks); taking it from a DAC channel keeps the safe clear. The page calls it "strictly better than what is drawn above… the call belongs to the author". A redesign candidate.

**Op-amp: OPA2197** (one part throughout — ADR4 "Module parts, chosen for build ease"; device facts on BOM row `U-OPA-PITCH`)
- Why: low offset drift ("offset drift on pitch is drift in tuning"; ±2.5 µV/°C max), RRIO, ±18 V rated so ~11.9 V swing on ±12 V (~±11.45 V after the Schottkys) — clears ±10 V by 1.45 V; single part number avoids "which chip goes here" assembly errors ("would save a few dollars on a one-off… Not worth it").
- Facts: GBW 10 MHz, SR 20 V/µs, Isc ±65 mA, IQ 1 mA/amp (1.3 mA max), PSRR 120 dB typ/110.5 dB worst, open-loop Zo **375 Ω** (`opa2197-output-impedance`; do not size poles from the 10 MHz value), drives 1 nF direct but rings. SOIC-8 dual. TI SPICE model banked; it has convergence trouble on the pitch stage away from 0 V.
- Count: 6 packages `U-OPA-PITCH` (12 halves) + 1 package `U-RESP` = **7 packages / "fourteen OPA2197 channels"** (`module-own-draw`). Halves: pitch, VREFOUT follower, mod 1–4, mod-ref follower (7 for CV outputs); breath REF-zero buffer, gain buffer, summer, LED driver, shaper ×2; 1 spare (`U-MOD-C B`). Live disagreement: `U-OPA-PITCH` row says ONE spare (LED driver took `U-REF-BUF B`); `U-RESP` row still says two spare halves.

**Precision network: LT5400** (`R-PRECISION`, `LT5400BIMS8E-1#PBF`, MSOP-8 with exposed pad, 4×10 k 1:1)
- Why: gain is a resistor *ratio*; matched tracking 0.2 typ/1 max ppm/°C → 0.027 cents vs 0.38 cents for two 0.1 %/10 ppm discretes. But the page concedes the advantage is "real and currently masked" by the 0.42-cent DAC reference term; kept because "$8 permanently solves the one term in the chain that can be permanently solved, on a board built once" and it is a prerequisite if an external reference is ever added. ADR6's original ranking ("single highest-value precision component") is refuted in place by the budget.
- B grade (0.025 % match, flat over temp; static error is trimmed), I temp. Absolute tolerance ±15 % (B). Two of four sections used; spares tied to AGND at both ends. No internal ESD diodes (±1 kV HBM) → `D-ESD-PITCH`. Exposed pad → quiet AGND (pad-to-resistor 5.5 pF is the dominant stray on the 1 V/oct node). No 1:3 option exists, so it cannot serve the mods.

**Output protection** (per output unless noted)
- `R-OUT-PROT` 1 k 1 % **1206, ≥500 mW (BOM says "specify 0.66–1 W", fitted Panasonic ERJ-P08F1001V 0.66 W)**, qty 6. Survives short to ground (0.14–0.15 W) and output-to-output patching. Live disagreement on the worst case: BOM row says 322 mW (against a 220 Ω source at ±10 V); the later sim says 0.36–0.40 W through 220 Ω and **0.53–0.59 W against a stiff ±12 V** on pitch (mods: 0.51 W calc). Owner accepted as is.
- `D-JACK-CLAMP` BAV99 to ±12 V, qty 6, on the **op-amp side** of the 1 k: avoids back-powering the module's rails from a neighbour when off (42 mA/jack at the jack vs 7.6 mA behind the 1 k) and puts leakage inside the loop. Silicon not Schottky (BAT54S ~2 µA × 1 k = 2 mV = 2.4 cents). BOM notes that no surveyed design clamps CV outputs to rails at all.
- `D-ESD-PITCH` PESD15VL1BA bidirectional TVS tip-to-sleeve at the pitch jack only (protects the LT5400, which the jack tip reaches through TRIM-GAIN). V_RWM 15 V so a neighbour's ±12 V does not conduct.
- `R-OPAMP-IN` 1 k (qty 6) between each DAC output and the op-amp (+) input: bounds input-clamp current when DAC rail and ±12 V do not rise/fall together; no accuracy cost on a high-Z node. `R-VREF-SER` does the same for the VREFOUT follower.
- `R-BIAS-DAC` 100 k at each DAC pin (qty 6).
- Module-level: 1N5817 series reverse-polarity diodes on each rail branch (qty 4), PTC fuses at the header, ferrite beads ≥1 A.

**Filters** (ADR6 output table): pitch 1 k/10 nF = 15.9 kHz ahead of the stage (+2.2 nF comp +10 nF at jack → −3 dB 12.2 kHz overall); mods 1 k/82 nF = 1.94 kHz at the jack; breath 1 k/10 nF = 15.9 kHz at the jack. All C0G. SPI receive: 1 k/47 pF RC into 74AHCT14 Schmitt (two gates per line) then 74AHCT125 on DAC_AVDD.

**Supplies the output stages assume**: ±12 V less a Schottky (~±11.65 V; sims cover 10.8–12.6 V), `DAC_AVDD` (LT3042), `LOGIC_5V` (ADP7118, for the 74AHCT14 only), bus +5 V unused. Module own draw ~32 mA on +12 V, ~20 mA on −12 V (`module-own-draw`); ~92 mA on +12 V with all six jacks shorted at full scale. Grounding: one star at the power header ground pins; AGND_MOD region and DIG_GND plane each tie there by a net tie; DAC straddles the boundary (digital pins over DIG_GND, GND pin on AGND_MOD); no bridge under the DAC (`dig-gnd-topology`).

---

## 4. Decisions and quotes

### 4a. OWNER SAID (dated; these survive a redesign unless the owner says otherwise)

| Date | Quote / decision | File | Constrains |
|---|---|---|---|
| 2026-09-30 | *"Assume the module will be operating with an umbilical attached to a controller."* | ADR4 "A stuck CV…" (Decided note); `link-supervision.md` | No link supervision/watchdog/presence detect. CLR tied inactive, OE enabled. Accepted: pull the umbilical mid-note and pitch/mods hold. Module is "half of a pair", not standalone. Reopening is an owner decision |
| 2026-09-30 | *"There needs to be another way to avoid the breath affecting pitch. This is unacceptable. We are powering the controller through the rack, there has to be a valid way to do this."* | `power-entry.md` "The instrument's supply"; ADR 0027 | **Hard requirement: instrument supply current must not modulate pitch.** Implemented as an isolated DC/DC across +12/−12 V (U-ISO). Any redesign must keep instrument current out of the grounds pitch is referenced to |
| 2026-09-30 | *"I thought the point was to do a RECOM that was in stock"* | `power-entry.md`; ADR 0027; U-ISO BOM row | Part choice RPA20-2412SAW (now EOL — see §6) |
| 2026-09-30 | *"You're good to add the PTCs."* | `power-entry.md` "Fuses on the rails" | PTC fuses on ±12 V and the converter leg |
| 2026-09-30 | *"Create the 5v locally"* and *"We keep the standard header, we just don't use the 5 volt. This keeps commonality of all the Eurorack cable connectors."* | `digital-and-supervision.md` "The bus +5 V rail"; `power-entry.md` "The logic 5 V"; ADR 0023 pt 3 | 16-pin header stays; bus +5 V (and CV/Gate pins) unused; module makes its own logic 5 V |
| 2026-09-30 | *"Four layer in the module board is fine."* | `module.md`; `dig-gnd-topology` | 4-layer main board permitted; 2-layer jack board |
| 2026-09-30 | *"add buffer"* (receiver with hysteresis at the receiving end) | `digital-and-supervision.md` "The receiver"; ADR4 pin-assignment note | Schmitt receiver (74AHCT14 + RC) on SCLK/MOSI/CS at the module; cable pairing unchanged |
| 2026-09-30 | *"Fix the SPI pull up"* | `digital-and-supervision.md` "The cable-side CS pull-up" | CS pulled up both ends (10 k to 3V3 at instrument; 100 k to LOGIC_5V at module) |
| 2026-09-30 | *"Metal standoffs."*; *"Don't worry about module depth."*; *"Power switch should not be underneath the connector."* | ADR 0024 | Mechanical/panel (panel is being kept) |
| 2026-10-01 | *"Can we just do trim pot to help?"* → then, same day: a precision-set LDO that needs no adjustment (paraphrased in the files, not a verbatim quote) | ADR4 "The DAC gets a local regulator"; `power-entry.md` "The DAC rail"; `dac-rail` | **DAC rail must land in-window on every part with nothing to adjust and no way to misadjust** → LT3042 + 0.1 % resistor |
| 2026-10-01 | *"Good to accept them"* | `power-entry.md` "Its failures"; ADR 0005 | Accepts dac-rail nominal AND the open-R-SET-DAC → ~11 V failure with no clamp (mitigated by layout + first-build check) |
| 2026-10-01 | *"no need for these specialized parts bifurcation"* | `power-entry.md`; `dac-rail` note | No anti-sulfur/special resistor for R-SET-DAC; ordinary thin film. `[inferred]` general preference against exotic part variants |
| 2026-10-01 | *"go with option 1"* | `digital-and-supervision.md` "The buffer's supply" | Level shifter powered from DAC_AVDD so DAC digital pins can never exceed its supply |
| 2026-10-01 | Mod range: "Owner's decision: correct the documents, not the circuit" (A2-1; no verbatim quote) | ADR6 amendment block; `mod-jack-range` note | ±9.90 V at a loaded jack is accepted; R-OUT-PROT stays outside the mod loop |
| 2026-10-01 | Mod gain resistors "specified 0.1 %" (A2-12; no verbatim quote) | `mod-channels.md` Tolerance; ADR6 | 0.1 %/25 ppm thin film, one series, for the 10 k/30 k |
| 2026-10-01 | *"swap the breath and pitch Jack locations"*, *"swap mod 2 and 3 position"* | ADR 0024 pt 13 | Jack order (panel — kept): BREATH left/PITCH right top row; MOD 1,2 left column, 3,4 right |
| 2026-10-01 | ordered FB-IN as the Laird part via JLC Global Sourcing (no quote) | FB-IN BOM row | sourcing |
| 2026-10-01 | Reversed-ribbon hazard accepted: all six header ground pins stay wired, no part added (A3-2) | `power-entry.md` ~l.181 | header wiring |
| 2026-10-01 | Common-mode choke at U-ISO input chosen; converter CM current across the star under "the owner's 10 %" | ADR 0027 amendment; `power-entry.md` | isolation filter requirement |
| 2026-10-03 | **"Accept as is"** (#5-6) | `pitch-stage.md` "Patched to another output"; sim README | R-OUT-PROT unchanged though 0.53–0.59 W > 500 mW spec when patched to a stiff rail; covers all six |
| 2026-10-03 | *"probably good to go to 3 pcbs if needed"*, *"3 boards for module is correct"* | ADR 0023 pt 2; module-main README | Three-board module (main, jack, iso) |
| 2026-10-03 | **"Buy 2–3 now"** (LT1641-1) | ADR 0005; U-LOADSW row | load-switch part kept, spares |
| 2026-10-04 | **"Side-adjust trimmers"** — *"I don't have rear access to the rack anyway so I'm taking it out of the rack to do. The calibration is exactly the right call"* | ADR 0024 "The calibration trimmers are side-adjust"; TRIM-* BOM rows | Calibration is done out of the rack, once; no rear-access windows; one trimmer family at a board side edge |
| 2026-10-04 | *"Let's go ahead and just put the filter to 1.5 khz"*; *"Panel 3-way toggle"*; *"500 Hz / 1.5 kHz / wide"*; **"Keep 10 kHz, accept"**; a second LED that follows breath CV; *"Add RC filter (Recommended)"* (on the breath offset's −12 V leg) | ADR4 Amendment 2026-10-04; `breath-receive-stage.md`; `breath-output-stage.md` l.185 | Breath path (NB: this adds a toggle + LED the task statement's panel list does not mention — `panel.md` says both are "not yet in the layout") |
| 2026-10-04 | *"Let's not worry about the firmware now. Just add the capability"* | firmware README | config-mode firmware deferred; "holds the DAC safe" in config mode |
| 2026-11-22 | *"We're going to completely relay out the module so it doesn't matter."* | module-main README status | Module re-layout already intended; etherCON contact order on the board is stale (contact 9−N ↔ conductor N) |
| undated (owner page) | Owner's routing policy; objection to "autorouted, one-direction-per-layer tracks" | module-main README; module-iso README l.65 | Routing style (see §5) |

Also owner-level by nature (ADR text, no quote): the panel and its six word-labelled jacks (ADR 0024/0026); "the module's power switch is the only power switch in the system".

### 4b. REVIEW / AGENT / ADR CONCLUDED (design reasoning — can be revisited)

- C-grade lock, LDAC strap, CLR pull-up polarity, V_INH row correction (ADR6, `dac8568/notes.md`).
- Pitch topology (2-resistor non-inverting, jack-side DC tap, 2.2 nF comp), trimmers retained-but-shrunk, LT5400 kept, VREFOUT-referenced offset (ADR6/`pitch-stage.md`).
- Mod topology (k=3, ch7 = 3.3333 V), ±10 V capability, 0–8 V default, bipolar opt-in (ADR6).
- 1 kΩ on every output; BAV99 clamps moved to the driver side; C0G only; R-OPAMP-IN; R-BIAS-DAC (ADR6 "Small protective parts", BOM).
- 4 kHz update, 2 MHz SPI, refresh-everything statelessness rule, reference-enable first (ADR4/6, firmware README, latency-budget).
- One op-amp part throughout (ADR4).
- Filter corners: pitch 10–20 kHz, mods ~2 kHz (ADR6).
- Breath never through the DAC; ch6 freed (ADR 0003/ADR6).
- Deletion of the watchdog and presence detect was by review (2026-09-21); the owner's 2026-09-30 decision was *not to restore*.
- Power-on states table (ADR6) — accepted in the ADR, no owner quote attached.
- Grounding star, DAC straddling the plane boundary (ADR4 + `dig-gnd-topology`; owner only approved four layers).

---

## 5. Known weaknesses, open questions, TBDs, regrets

**Routing / layout pain (module-main README — the old board was never finished)**
- Status 2026-10-03: "routing NOT complete… `pcb.py check` fails". **31 connections unrouted — 11 of them the DAC's** (`DAC_CH1`–`CH5`, `DIN`, `SYNC`, `DAC_AVDD`), rest in the pitch stage, rails and PWR_GND at the etherCON; three shorts and two crossings left by the router in the load switch; **five `connect_first:` Kelvin/branch runs it could not lay**. "The DAC corner is the hard part."
- First try (+12 V plane on L3, route on L1/L4): 94 left; three routing layers with a directional router: 74 left; Freerouting did most of the rest, so the board is not one-direction-per-layer (the owner's objection on the iso board was to autorouted one-direction tracks; iso was then drawn by hand).
- Kelvin/ordered runs the layout had to honour: LT3042 `OUTS` Kelvin to C-REG-OUT; R-SET-DAC and C-SET-DAC grounds to C-REG-OUT's ground; guard ring round `SET` at OUT potential on both sides; U-LVL-MOD's DAC_AVDD on its own branch from C-REG-OUT (not via the DAC pin); LT1641 SENSE/VCC Kelvin to R-ILIM; R-SET-DAC placement rule (≥5 mm from edges/standoffs/connectors, long axis along the board). 
- Split planes on L2: AGND_MOD plane with a DIG_GND island whose edge crosses the DAC between its digital pins (1, 2, 15, 16) and analog ones; PWR_GND own copper on L4; 2.0 mm isolation gap round U-ISO; breath pair routed as a symmetric pair up the board edge.
- Fixed-position parts from the module CAD: etherCON, J-B2B-MOD (2×10, 14 signals + 5 grounds + 1 spare), J-LED-PANEL, power header, U-ISO, standoffs, and four through-hole 3296X trimmers that must sit at a side edge screw-out (not yet moved when work stopped).
- Jack filters (C-FILT-PITCH, C-FILT-MOD ×4) and the pitch DC tap must sit at the J-B2B-MOD pins, i.e. the precision pitch feedback node crosses the board-to-board header and runs to the jack board and back `[inferred consequence]`. D-ESD-PITCH lives on the jack board.
- Part count on a 10HP board: 7 SOIC-8 op-amps (14 decouplers), INA828, DAC, LT5400 (EP), LT3042 (EP), ADP7118, 2× SOIC-14 logic, TMUX6112, LT1641 + LFPAK FET, 4 DO-41 diodes, 4 beads, 3 PTCs, 2 radial electrolytics, 23 × 100 nF decouplers, 6 × 1206 output resistors, 8 BAV99, 4 trimmers; iso converter moved to a third board because "the main board could…[not hold it]" (ADR 0023 pt 2 amendment).
- etherCON copper is laid for the wrong contact order since the 2026-11-22 pin-map amendment; parts round the jack "want mirroring".

**Electrical open items / accepted risks**
- Pitch jack-tap stability: "highest-risk item on the page"; ring into a passive mult up to 41.6 %; only the bench (E9) decides (`pitch-stage.md` "Still open").
- Pitch rails on every plug insertion (tip-sleeve short) → click; fights other outputs → R-OUT-PROT over spec (accepted).
- R-OUT-PROT is outside the mod loop → 1 % low at a 100 k jack (accepted, docs corrected).
- DAC internal reference is the largest pitch drift term and untrimmable; external reference is the named upgrade path (C/D grade limits VREFIN ≤ AVDD/2).
- No simultaneous DAC update (LDAC strapped): mods see intermediate values for 100–200 µs after a CLR exit; SW-LDAC suggested for firmware.
- No readback (no MISO): a corrupted CS frame "is the only corruption in the digital path that does not self-heal" (could hit reference-enable/software-reset fields); mitigated by periodic control-register refresh.
- Umbilical pulled / controller dies → pitch + mods hold forever (owner-accepted). Stuck sensor would drone on breath (accepted).
- Open R-SET-DAC → ~11 V on the DAC and level shifter (accepted, no clamp).
- Breath jack has no defined state with the instrument absent (up to ~7–8 V standing).
- Power-on: pitch outputs an audible 0 V "base note" for ~1 s; mods spike ±0.12 V briefly.
- `dac8568/sim/README.md`: "Whether `SYNC` disturbs the power-on reset while it back-feeds `DAC_AVDD`" was listed as open; the 2026-10-01 buffer-supply change is the answer given in `digital-and-supervision` (U-LVL-MOD on DAC_AVDD). `[inferred]` closed by that change.
- SCLK/MOSI share a twisted pair; simulation refuted "safe by construction"; answered by the Schmitt receiver; E11 still measures the cable. CS timing margins (≥250 ns) are firmware obligations.
- LT5400 advantage "currently masked"; trimmers are contrary to all surveyed prior art — both kept on judgement calls.
- Mod zero now depends directly on the resistor ratio (the 4-resistor form's zero did not); "the deleted one was buying something".
- Whether all four mods need bipolar (open until E10).
- Breath: how commissioning GAIN relates to the curve knob is open with the owner (A1-1); `breath-working-point` open until E2; U-RESP "proposed, and if E10 drops it" the count falls.
- Mask colour undecided; metal standoff part unchosen; J-B2B-ISO LCSC number not looked up.
- OPA2197 TI model finds no operating point on the pitch stage away from jack 0 V — sims start at 1.25 V DAC and walk.
- Every latency/settling figure is a datasheet number or estimate until measured (latency-budget "Characterisation").

**Stale/contradictory live text spotted while reading** (not fixed — repo is read-only)
- `C-FILT-MOD` BOM note still says breath "has its own 330nF (C-OUT-BREATH, ~480Hz)"; live C-OUT-BREATH is 10 nF / 15.9 kHz.
- `R-OUT-PROT` BOM note's 322 mW worst case vs `pitch-stage.md`'s 0.53–0.59 W.
- `U-RESP` row "two spare halves" vs `U-OPA-PITCH` "ONE SPARE".
- ROADMAP E10 "Four mod channels trimmed" vs no mod trimmers.
- ADR4 "`R-SPI-PULL` ×6" vs pages' five `R-SPI-PULL` + `R-PULL-CS` (+ `R-PULL-SYNC`).
- ADR4's struck/"kept because the problem is still real" watchdog prose says CLR "parks pitch subsonic"; live answer is 0 V at power-on, −2.5 V on CLR after ref enable.
- `mod-channels.md` "+11.45 V" stale-ref pin level vs sim +11.97 V on ideal rails (explained in the sim README).
- `digital-and-supervision.md` intro still says the page covers "three circuits that decide what the module does when the instrument is absent… the module has to supervise itself" — supervision is deleted.
- `module.md` power-entry row says "the three diodes"; D-REVPOL is qty 4.
- ADR4 promises standalone bring-up "from any dev board" — still true electrically (OE tied enabled) though the owner specifies the module as half of a pair.

---

## 6. Parts count of the old module, by circuit (from `hardware/module/*/bom.csv` + `hardware/module/bom.csv`)

Flags: **[EOL]**, **[not at LCSC]**, **[hand]** = hand assembly/through-hole/panel-wired, **[thin stock]**.

**dac8568/** — `U-DAC` DAC8568ICPWR (TI, TSSOP-16; LCSC stocks the R reel, "barely stocks ICPW"; first build: hand-fit after rail check); `C-VREF-DAC` 100 nF X7R (Yageo CC0805KRX7R9BB104, C49678); `R-CLR-PU` 10 k; `R-LDAC` 0 Ω; `LK-CLR` solder link (copper only).

**pitch-stage/** — `R-PRECISION` LT5400BIMS8E-1#PBF (ADI, MSOP-8 EP; LCSC C42416907 **[thin stock: 16 at $11.61 on 2026-09-30]**); `TRIM-GAIN` Bourns 3296X-1-201LF (C111787) **[hand, TH]**; `TRIM-OFFSET` Bourns 3296X-1-103LF (C111776) **[hand, TH]**; `D-ESD-PITCH` Nexperia PESD15VL1BA,115 (SOD-323, C85378, JLC extended); 0.1 % thin-film Yageo RT0805BRD07: `R-GAIN-CTR` 100R (C110773), `R-VREF-SER` 1k (C110774), `R-VREF-INJ` 22.1k (C865310), `R-VREF-FB` 200R (C865287), `R-VREF-GND` 10k (C110775); C0G 0805: `C-FB-PITCH` 2.2 nF, `C-AA-PITCH` 10 nF, `C-FILT-PITCH` 10 nF; `R-BIAS-DAC` 100k ×6. (Filed here though breath's: `R-BIAS-INAMP` 1M ×2.) Op-amp `U-PITCH` (both halves) is counted under U-OPA-PITCH.

**mod-channels/** — `R-MODGAIN-IN` 10k 0.1 % ×4 (Yageo RT0805BRD0710KL, C110775); `R-MODGAIN-FB` 30k 0.1 % ×4 (RT0805BRD0730KL, C728649); `C-FILT-MOD` 82 nF C0G 1206 ×4 (Murata GRM31C5C1H823JA01L, C97947). Op-amps: 2.5 packages of U-OPA-PITCH (4 channels + ref follower).

**digital-and-supervision/** — `U-LVL-MOD` 74AHCT125 (SOIC-14, must be AHCT — no input clamp to VCC); `U-RX-MOD` SN74AHCT14DR (TI, SOIC-14, C141316; do not substitute HCT14); `R-RX-MOD` 1k ×3 (C17513); `C-RX-MOD` 47 pF C0G ×3 (Samsung CL21C470JBANNNC, C14857). Pulls (`R-SPI-PULL`, `R-PULL-CS`, `R-PULL-SYNC`) are owned by `interfaces/spi-link` (not read in detail).

**link-supervision/** — no parts (not fitted, by decision).

**Shared output parts (`hardware/module/bom.csv`)** — `R-OUT-PROT` 1k 1206 ≥500 mW ×6 (fitted Panasonic ERJ-P08F1001V, 0.66 W); `R-OPAMP-IN` 1k ×6; `D-JACK-CLAMP` BAV99 ×6; `J-CV` PJ398SM Thonkiconn ×6 **[hand, TH; Thonk]**; `J-B2B-MOD` Samtec TSW-110-09-G-D 2×10 **[hand; LCSC C7366478, 33 in stock]**; `J-B2B-ISO` Samtec TSW-105-09-G-D **[hand; LCSC number not looked up]**.

**Op-amps (row lives in breath-receive-stage/)** — `U-OPA-PITCH` OPA2197 (TI, SOIC-8) ×6 + `U-RESP` OPA2197IDR ×1 (C139363) = 7 packages.

**breath-receive-stage/** — `U-DIFFRX` INA828IDR (TI, SOIC-8); `U-BW-SW` TMUX6112PWR (TI, TSSOP-16, C2673384); `SW-BREATH-BW` NKK M2024SD4G01 **[hand, panel, wired; gold contacts]**; `TRIM-BREATH-ZERO` Bourns 3296X 10k **[hand]**; `D-CLAMP-BREATH` BAV99 ×2; `R-GAIN-INAMP` 42.2k 0.1 %; `C-CM-BREATH` 68 pF C0G 1 % ×2 **[hand-matched pair: "buy at least ten to pair from"]**; C0G filter caps (680 pF, 3.9 nF, 10 nF); toggle RC parts; breath-LED driver (`Q-LEDB` MMBT3904, `D-LEDB` 1N4448W, resistors); `J-LED-BREATH` JST B2B-XH-A **[hand, TH]**; `LED-BREATH` Dialight 605-2211-110F **[hand, panel; Mouser, not LCSC]**; `CBL-LED-BREATH` **[hand-built cable]**.

**breath-output-stage/** — `POT-GAIN` 50k lin and `POT-OFFSET` 10k lin, Song Huei 9 mm vertical **[hand, TH; bought from Thonk]**; 1 % 0805 resistors (7.15k, 10k, 40.2k, 21.0k, 47.5k ×2); `C-BREATH-OFFNEG` 1 µF X7R 1206; `C-OUT-BREATH` 10 nF C0G 1206.

**breath-response-shaper/** — `U-RESP` (above); `D-RESP` 1N4448W ×2 (Vishay, C3313020); `POT-RESP` Alpha 50k lin 9 mm centre-detent **[hand, TH]**; `TRIM-RESP` Bourns 3296X 10k **[hand]**; 1 % resistors.

**power-entry/** — `U-REG-DAC` LT3042EMSE#TRPBF (ADI, MSOP-10 EP, C461518, 3447 at JLC); `R-SET-DAC` Viking ARG05BTC5232 52.3k 0.1 % (C2758300); `C-SET-DAC` 100 nF NP0 1206 (Walsin, C170182); `C-REG-DAC` 10 µF 50 V X7R 1206 ×2 (TDK, C531431); `U-REG-LOGIC` ADP7118AUJZ-5.0 (ADI, TSOT-5, C141943); `C-LOGIC-REG` 4.7 µF 1206 ×2; `D-REVPOL` 1N5817 DO-41 ×4 **[hand, TH]**; `FB-IN` Laird MI1206K601R-10 ×4 **[not at LCSC (C2441375 at 0); via JLC Global Sourcing; DigiKey plentiful; 2nd source Murata BLM31PG601SN1L C16902]**; `PTC-RAIL` Bourns MF-MSMF020/60-2 ×2 (C719178); `PTC-ISO` MF-MSMF075/33X-2 (C3760814); `C-BULK-RAIL` 100 µF/47 µF radial ×2 **[hand, TH]**; `J-PWR-EURO` 2×8 box header XFCN BH254V-16P (C492443) **[hand, TH]**; `J-UMBILICAL` Neutrik NE8FAV (C368526) **[hand, TH]**; **`U-ISO` RECOM RPA20-2412SAW [EOL: "NOT RECOMMENDED FOR NEW DESIGNS — LAST TIME BUY 6TH JULY 2026"; DigiKey "Obsolete", 20 in stock at $53.19 on 2026-09-30; successor RP20-2412SAW same holes with pads 4/6 swapped, $91.76, 0 stock, 11 weeks; hand, TH]**; `L-ISO-IN` Sunlord SWPA6028S220MT 22 µH (C51349); `L-CM-ISO` Bourns PM3700-40-RC 1 mH CM choke (C2662215; 21.6 mm, the deepest part); `C-ISO-BULK`/`C-ISO-OUT` 100 µF SMD cans; `C-ISO-IN` 4.7 µF; `C-ISO-Y` 22 nF C0G; net ties ×3 (copper).

**umbilical-load-switch/** — **`U-LOADSW` LT1641-1IS8 (ADI, SO-8) [not at LCSC/JLC (C664552, 0); hand-placed; DigiKey 253 at $9.38, factory lead 20 weeks; owner: buy 2–3 now]**; `Q-LOADSW` Nexperia PSMN2R0-30YLE LFPAK56 (C553247); `R-ILIM` 50 mΩ 1 W RALEC LR1206-21R050F4 (C154645); `SW-POWER` NKK M2011SD4G01 **[hand, panel, wired]**; `D-GATE-CLAMP` MMSZ5245BT1G (C129730); `C-TIMER-LOADSW` 10 µF low-leakage (TH radial or 1210); `C-GATE-LOADSW` 82 nF C0G 1206; divider/gate resistors; **`C-DECOUPLE` 100 nF X7R 0805 ×23** (module-wide count: 14 for the seven OPA2197, 2 INA828, 1 DAC, 74AHCT125, 74AHCT14, LT1641, LT3042 in, TMUX6112 ×2).

**panel-led/** — `LED-PANEL` Dialight 605-2211-110F **[hand, panel; Mouser]**; `R-LED-PANEL` 2k2; `J-LED-PANEL` JST B2B-XH-A (C158012) **[hand]**; `CBL-LED-PANEL` **[hand-built]**.

**panel/** — `PANEL` 2 mm black-anodised aluminium, UV printed, 10HP×3U (candidate; nothing cut yet).

**IC tally for the CV-output function alone**: 1 DAC + 3.5 OPA2197 packages (7 halves) + 1 LT5400 + 1 LT3042 + 2 logic (74AHCT14, 74AHCT125) + 2 trimmers. Whole module: 16 ICs/modules (7 OPA2197, INA828, DAC8568, LT5400, LT3042, ADP7118, 74AHCT125, 74AHCT14, TMUX6112, LT1641) + U-ISO.

**Assembly split**: SMT parts are JLC machine-placed (`Assembly = machine`); hand list = all through-hole (jacks, pots, trimmers, headers, etherCON, DO-41 diodes, electrolytics, U-ISO), the LT1641 (distributor part), panel-wired toggles/LEDs, and on the first build U-DAC + U-LVL-MOD (fitted after the DAC_AVDD reading).

---

## 7. Requirements checklist for the redesign (my distillation — `[inferred]` where not verbatim)

Must (owner-stated or user-visible behaviour the ADRs settled):
1. PITCH: 1 V/oct, −2…+7 V minimum usable (9 oct), fast (10–20 kHz corner, no analog glide), drift budget ≤ ~0.76 cents/10 °C after trim, tracking independent of load (100 k / 50 k / 33 k) or else an explicit decision to give that up; survives short and output-to-output patch.
2. MOD 1–4: generic, bipolar-capable ±10 V (±9.9 V at a loaded jack accepted), 16-bit, ~2 kHz reconstruction, linear/repeatable, no trimmer needed, default 0–8 V in firmware.
3. BREATH stays analog, not through a DAC.
4. Power-on: all DAC-driven jacks at ~0 V with no rail excursion before firmware writes.
5. Link loss: hold last value is ACCEPTED; no supervision required (owner 2026-09-30). Idle SPI lines must still be defined by pulls; module must be safe with the instrument unpowered and back-drive-safe with the instrument powered and module off.
6. Instrument supply current must not reach pitch (owner 2026-09-30, "unacceptable").
7. Bus +5 V not used; standard 16-pin header kept.
8. DAC supply (if a 5 V-window DAC is kept) needs no adjustment.
9. Calibration trimmers (if any) side-adjust at a board edge, set once out of the rack.
10. 4 kHz refresh of six 32-bit words at 2 MHz over a write-only 3-wire SPI link (SCLK, MOSI, CS + DIG_GND), 3.3 V logic from the instrument, Schmitt receiver at the module — the controller side and cable pin map are outside this redesign `[inferred]`.

Free to change (agent conclusions): DAC part/grade, internal vs external reference, pitch topology and whether to keep trimmers / LT5400 / jack-side feedback, mod topology (inverting single-amp alternative recorded), op-amp choice, clamp scheme, regulator parts, board count/stack-up.
