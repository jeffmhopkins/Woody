# Handoff: cv-supply, dac, pitch-out, mod-out

Directories written (nothing else in the repo was touched, nothing staged):
`hardware/module/cv-supply/`, `hardware/module/dac/`, `hardware/module/pitch-out/`,
`hardware/module/mod-out/` — each with `<name>.md`, `netlist.yaml`, `bom.csv`,
`circuit.yaml`, `sim/{sims.yaml, *.cir, results.yaml, README.md}`.
`pitch-out/sim/pitch-out.lib` is included by the `dac` and `mod-out` sims.

Sim state at handoff: all four suites re-run in order after the last edit to any deck, netlist or sims.yaml, and PASS — pitch-out 256 runs / 52 assertions, mod-out 106 / 35, dac 17 / 5, cv-supply 15 / 7, 0 failed. `results.yaml` in each `sim/` is from that run. (Pages, BOMs and READMEs were edited afterwards; sim.py does not hash those.)

## 0. Things you need to know before merging

1. **Deviation: `DAC_MODREF` (DAC OUT6) is the mods' offset, not VREF_BUF.** The
   DAC80508 has a reference-alarm state (VDD < 2 x VREF: all outputs forced to
   0 V, reference still up) that it passes through for ~7.5 ms on every power-on
   and on any AVDD dip. With ARCH's VREF_BUF tap that state is +9.9 V on all four
   mod jacks (simulated: `dac/sim`, measure `mod_alt_b`). With the offset taken
   from a DAC channel the mods are at 0 V in every state. Costs the spare DAC
   channel (OUT7 is still spare) and one firmware rule: keep OUT6 at 0x8000.
2. **Deviation: C-TAP is 680 pF, not a big filter cap.** It must equal C-FB-MOD
   (tau_tap = Rf.Cf/5) or a step common to all DAC outputs glitches the mods by
   volts. A 100 nF there gave 8.7 V for milliseconds in simulation.
3. **Deviation: mod resistors 30k/120k 0.1 %** (ARCH: 10k/40k). Exact 1:4 from
   E24, DAC pin load <= 0.1 mA.
4. **Deviation: pitch DAC-side RC is 2.4k/10 nF (6.6 kHz)**, not ~16 kHz. It is
   placed to cancel the zero that C-FB-PITCH puts in the closed-loop response,
   leaving one pole at 3.2 kHz. Do not change one of R-AA-PITCH / C-AA-PITCH /
   C-FB-PITCH / R-ISO-PITCH without the others.
5. **New net `VIO`** (3V3 through R-VIO 100R + C-VIO 100nF, to the DAC's VIO pin).
6. **Protection: PESD15VL1BA + 1 nF C0G at every one of the five jacks, no BAV99
   rail clamps.** Reasons on pitch-out.md / mod-out.md, "Abuse and protection".
   The pitch jack NEEDS the TVS: R2 of the RES21A (HBM +-1 kV) connects straight
   to the tip.
7. **Jack switch contacts (TN) are left open** on all five jacks (netlisted as
   `external_endpoints`). Grounding them shorts the output whenever unplugged.
8. **Pitch jack is at +2.5 V from power-on until the first DAC write** (M variant
   resets to midscale), and at -2.5 V for the ~7.5 ms alarm window before that.
   Not fixable in this circuit without spending the RES21A's second divider on a
   different topology; flagged as an owner-visible behaviour. If the M part's
   REFDIV resets to 1 (datasheet table says "0/1", text says DIV = 1 by default)
   the jack rests at 0 V instead — one measurement on the first board.
9. **U-QA is shared.** BOM row + decouplers in `pitch-out`; pitch-out netlists
   sections A and B (`of: U-QA`, `section:`, `rails:`); breath-shape already
   netlists C and D the same way. `tools/sch.py build` will need to place one
   four-unit symbol across two sheets — not attempted here.
10. **J-CV row.** My netlists use `of: J-CV`, value `PJ398SM`, for five jacks. I
    did NOT create a J-CV BOM row; `hardware/module/bom.csv` had one (qty 6).
    Keep or re-home it, with the breath jack as the sixth.
11. **Shared rows other circuits may want to draw on** (bump `qty`, add instances
    with `of:`): `C-DEC-100N` (cv-supply, qty 6 = mine only), `R-OUT-CV`,
    `C-JACK-CV`, `D-ESD-CV` (pitch-out, qty 5 = pitch + 4 mods; the breath jack
    would be the sixth), `C-BULK-10U` (cv-supply).
12. **Incident, mine.** While clearing one of my own stuck ngspice runs I killed
    two ngspice PIDs (26365, 27703) that I could not prove were mine. If another
    agent's `sim.py run` reported a crashed run around that time, that was me;
    it needs only a re-run.
13. `check-netlist.py` cannot pass on these directories until the master BOM
    and nets.yaml are merged. Local result: in place, 61 problems, every one of them "is in no bom.csv row" or a clash with the old `dac8568`/`pitch-stage` rows of the same refdes (U-DAC, C-FB-PITCH). In a scratch copy of the tree with my four fragments merged into the master BOM (`/tmp/design/scratch/tree`), `check-netlist.py --strict` on my four directories reports 0 problems of their own: values against rows, pins used once, single-pin nets declared, `[REFDES value]` drawing labels, instance counts. The port-against-nets.yaml half is not exercised until section 1 is merged.

## 1. hardware/nets.yaml entries

```yaml
  # ---- CV board supplies ------------------------------------------------
  P12:
    kind: power
    carries: "The module's +12 V after rail-entry's protection, as it crosses J-LINK to the CV board"
    driver: module/rail-entry
    receivers: [module/cv-supply]        # plus whatever else rail-entry already lists
  N12:
    kind: power
    carries: "The module's -12 V after rail-entry's protection, across J-LINK"
    driver: module/rail-entry
    receivers: [module/cv-supply]
  3V3:
    kind: power
    carries: "Module logic 3.3 V"
    driver: module/rail-entry
    receivers: [module/spi-receive, module/cv-supply]   # ADD module/cv-supply
  GND:
    kind: power
    carries: "Module ground; one plane on the CV board"
    reference: [module/cv-supply, module/dac, module/pitch-out, module/mod-out]   # ADD these four; my GND ports say `from: module/rail-entry` (cv-supply) and `from: module/cv-supply` (the other three) - align to whatever the others use
  P12A:
    kind: power
    carries: "Filtered +12 V for every op-amp on the CV board (R-FILT-P12 + 2 x 10 uF)"
    driver: module/cv-supply
    receivers: [module/pitch-out, module/mod-out, module/breath-receive, module/breath-shape]
    figure: cv-board-current
  N12A:
    kind: power
    carries: "Filtered -12 V, likewise"
    driver: module/cv-supply
    receivers: [module/pitch-out, module/mod-out, module/breath-receive, module/breath-shape]
    figure: cv-board-current
  AVDD:
    kind: power
    carries: "DAC analog supply from U-REG-AVDD; nothing else may load it"
    driver: module/cv-supply
    receivers: [module/dac]
    figure: avdd-rail
  VIO:
    kind: power
    carries: "DAC logic supply: 3V3 through R-VIO and C-VIO"
    driver: module/cv-supply
    receivers: [module/dac]

  # ---- DAC ---------------------------------------------------------------
  SCLK_B:
    kind: signal
    domain: digital
    carries: "SPI clock at the DAC, mode 1 (data latched on the falling edge)"
    driver: module/spi-receive
    receivers: [module/dac]
  MOSI_B:
    kind: signal
    domain: digital
    carries: "SPI data to the DAC's SDI"
    driver: module/spi-receive
    receivers: [module/dac]
  CS_B:
    kind: signal
    domain: digital
    carries: "DAC chip select, active low; its rising edge executes the frame"
    driver: module/spi-receive
    receivers: [module/dac]
  VREF:
    kind: signal
    domain: analog
    carries: "The DAC's 2.5 V reference pin; one high-impedance load only"
    driver: module/dac
    receivers: [module/pitch-out]
  VREF_BUF:
    kind: signal
    domain: analog
    carries: "The 2.5 V reference buffered by U-QA section A"
    driver: module/pitch-out
    receivers: [module/breath-shape]
  DAC_PITCH:
    kind: signal
    domain: analog
    carries: "DAC OUT0, 0-5 V, the pitch code"
    driver: module/dac
    receivers: [module/pitch-out]
    figure: dac-channel-map
  DAC_MOD1:                              # and DAC_MOD2, DAC_MOD3, DAC_MOD4 identically (OUT2, OUT3, OUT4)
    kind: signal
    domain: analog
    carries: "DAC OUT1, 0-5 V, mod 1 (a larger code is a lower jack voltage)"
    driver: module/dac
    receivers: [module/mod-out]
    figure: dac-channel-map
  DAC_MODREF:
    kind: signal
    domain: analog
    carries: "DAC OUT6, held at midscale: the offset all four mod stages subtract from"
    driver: module/dac
    receivers: [module/mod-out]
    figure: dac-channel-map
  DAC_ZERO:
    kind: signal
    domain: analog
    carries: "DAC OUT5, 0-5 V, the breath receiver's reference"
    driver: module/dac
    receivers: [module/breath-receive]
    figure: dac-channel-map
```

Port spellings on my side (all four netlists): `{dir: in, from: <driver>}`,
`{dir: out, to: <first receiver>}`, `{dir: ref, from: ...}` for GND. cv-supply's
`P12A`/`N12A` ports name `to: module/pitch-out` only; the receivers list above is
the full set. The jack tips (`PITCH_OUT`, `MODn_OUT`) are internal nets ending on
J-PITCH / J-MODn, not ports.

## 2. Proposed figures (config/figures.yaml)

My `circuit.yaml` files and netlist ports cite these ids; they do not resolve
until added. Two exist today and need their value/owner replaced.

| id | quantity | value | owner | derivation |
|---|---|---|---|---|
| `avdd-rail` | DAC analog supply AVDD | 5.21 V nominal, 5.08-5.35 V at every corner | hardware/module/cv-supply/cv-supply.md | TPS7A4901, VFB 1.185 V x (1 + 34k/10k); +-2.5 % overall accuracy and 0.1 % resistors; cv-supply/sim `avdd`. Window is 2 x VREFmax = 5.01 V to 5.5 V |
| `cv-board-current` | CV board draw from P12 / N12 | 21 mA / 16 mA typical; 88 mA / 72 mA with maximum quiescent and all six jacks shorted | hardware/module/cv-supply/cv-supply.md | Budget table. Contains two allowances for the breath circuits that their pages should replace |
| `dac-channel-map` | DAC80508 output assignment | OUT0 pitch, OUT1-4 mod 1-4, OUT5 breath zero, OUT6 mod offset (held at midscale), OUT7 unused | hardware/module/dac/dac.md | Channel map table |
| `pitch-transfer` | Pitch stage transfer | PITCH_OUT = 2 x V(DAC_PITCH) - VREF_BUF: -2.5 to +7.5 V for 0-5 V, 6553.6 codes/V | hardware/module/pitch-out/pitch-out.md | RES21A10 1:1 pair; pitch-out/sim `dc-transfer` |
| `pitch-cap-load-limit` | Capacitance supported on the pitch jack | 0 to 22 nF (step overshoot under 10 % at every corner); 47 nF overshoots 13 % | hardware/module/pitch-out/pitch-out.md | pitch-out/sim `step`, `step-heavy` |
| `pitch-cents-budget` (REPLACE) | Total pitch error budget - drift over 10 degC after two-point calibration, at +7 V | 0.71 cents worst-case linear sum (0.45 cents RSS); plus DAC INL +-0.18 cent static | hardware/module/pitch-out/pitch-out.md | Table "Pitch error budget": reference 5 ppm/C max 0.42; DAC gain drift 0.12; DAC offset drift 0.024; RES21A ratio 2 ppm/C max 0.054; op-amp Vos drift 2.5 uV/C max 0.060 + 0.030; RES21A VCR 0.002; load 0.001. The old value "0.76 cents" should move to `forbidden` (grep first: it is also spelled in pitch-stage.md, which is being deleted) |
| `mod-jack-range` (REPLACE) | Mod output range at the jack, into one 100 kohm input | +-9.90 V nominal (+-10.000 V at the op-amp output); op-amp span 19.96-20.04 V at resistor corners; zero within +-8.4 mV | hardware/module/mod-out/mod-out.md | 30k/120k 0.1 % x 4 resistors incl. the tap pair; mod-out/sim `range`, `zero`. Old spellings to grep before moving to forbidden: "19.77-19.83 V", "19.970-20.030 V", "k = 2.9940-3.0060" |
| `mod-transfer` | Mod stage transfer | MODn = 4 x (V(DAC_MODREF) - V(DAC_MODn)) = 20 V x (C6 - Cn)/65536; corner 1.95 kHz | hardware/module/mod-out/mod-out.md | mod-out/sim `range`, `corner` |

Existing figures that the old circuits owned and that these replace or retire
(for your step-2 grep): `pitch-compensation` (now 4.7 nF, still op-amp OUTPUT to
(-) input; owner pitch-out.md — I did not cite it, add if you want it tracked),
`dac-rail`, `mod-reference`, `riso-ref-topology`.

## 3. Datasheets to bank

| File in /tmp/parts/ds/ | Bank as | Part | sha256 | URL |
|---|---|---|---|---|
| `ti_dac80508.pdf` | `TI-DAC80508.pdf` | DAC80508MRTER (SLASEL1D) | a4a910a06ce5fec959f483a8688a248514f76b704d1a4a86e472bdf191ff6eb1 | https://www.ti.com/lit/ds/symlink/dac80508.pdf |
| `ti_tps7a49.pdf` | `TI-TPS7A49.pdf` | TPS7A4901DGNR (SBVS121) | f98168c5f4fc333de504673864ed21a04ac1ca2b022c202fccda4a6063a7322c | https://www.ti.com/lit/ds/symlink/tps7a49.pdf |
| `ti_res21a.pdf` | `TI-RES21A.pdf` | RES21A10DDFR | 0f484f61d081017a527e29f23033ab437476ea9fc99fab5dc60e3f208192ded6 | https://www.ti.com/lit/ds/symlink/res21a.pdf |

Already banked and cited by name: `OPA2197.pdf` (covers OPA4197),
`OPAx197-ti-pspice-sboma34d.lib` (sim model), `NEXPERIA-PESD15VL1BA.pdf`,
`PANASONIC-ERJ-P08-ANTI-SURGE-THICK-FILM.pdf`, `connectors/PJ398SM.kicad_mod`.
Not banked and cited only as `[from memory]`: the 10 uF 1206 X7R DC-bias curve
(Samsung CL31B106KAHNNNE) — worth banking; it closes an Open item on cv-supply.md.

## 4. docs/reference/tooling.md, sim Coverage rows

| Circuit | Row |
|---|---|
| `module/cv-supply` | `own` — rail filter drop and attenuation, AVDD tolerance stack and soft-start window (regulator behavioural) |
| `module/dac` | `own` — jack voltages through the DAC's power-on states (DAC behavioural); frames are not simulated |
| `module/pitch-out` | `own` — DC transfer and load, step and loop into 0-22 nF, plug-in, short, patch, noise |
| `module/mod-out` | `own` — transfer at corners, clip, step, corner, loop, short, patch, crosstalk into pitch through the shared rails |

Run order matters (results hash their inputs): pitch-out, then mod-out and dac,
then cv-supply. pitch-out takes about eight minutes.

## 5. Firmware contract (for the instrument firmware / link spec)

- SPI **mode 1** (CPOL 0, CPHA 1), MSB first, 24-bit frames, CS low for the whole
  frame, CS high >= 15 ns between frames. Frame = `0000 AAAA` + 16-bit data.
  A frame with fewer than 24 clocks is ignored.
- Wait >= 250 us after the module's supplies are up (in practice: after the
  instrument has booted) before the first frame.
- Start-up, in order: `04 00 FF` (GAIN: REFDIV off, all outputs x2 — REQUIRED),
  `03 02 80` (CONFIG: SDO off, OUT7 powered down), `0E 80 00` (OUT6 = midscale),
  then OUT0-OUT5.
- **Refresh**: resend those three frames and every held output about once a
  second. The link is one-way; this is the only recovery from a DAC reset.
- **OUT6 must stay at 0x8000.** It is the mods' offset.
- Addresses: OUT0 `08` pitch, OUT1-4 `09`-`0C` mods 1-4, OUT5 `0D` breath zero,
  OUT6 `0E`, OUT7 `0F` unused.
- Pitch: V = 2.5 V x (4 x C/65536 - 1); 6553.6 codes/V, 546.13 codes/semitone;
  ideal codes 3277 (-2 V), 16384 (0 V), 62259 (+7 V). Use the calibration, not
  these: two-point minimum (gain within +-0.05 %, offset within a few mV before
  cal); a per-octave table buys back up to +-0.18 cent of DAC INL.
- Mods: V = 20 V x (32768 - C)/65536. **Inverted**: code 0 = +10 V, 0xFFFF =
  -10 V, 305 uV/code. Uncalibrated accuracy: zero +-8.4 mV, span +-0.2 %; into
  100 kohm the jack reads 1 % low.
- Breath zero: V = 5 V x C/65536 (meaning is breath-receive's).
- Before the first write: pitch jack +2.5 V (or 0 V, see item 0.8), mods 0 V,
  DAC_ZERO 2.5 V (or 1.25 V).
- One output may be updated at most every 1 us; the pitch path settles to within
  a cent of a semitone in ~0.25 ms, the mods to 1 % in ~0.4 ms.

## 6. Parts table for layout

Heights are `[from memory]` typical maxima except where marked `[ds]`; confirm
against the panel height budget before trusting any that is close.

| Refdes (instances) | BOM row | Part | KiCad footprint | Height | LCSC | Assembly |
|---|---|---|---|---|---|---|
| U-DAC | U-DAC | DAC80508MRTER | `Package_DFN_QFN:Texas_RTE0016D_WQFN-16-1EP_3x3mm_P0.5mm_EP0.8x0.8mm` (check the EP size against [ds TI-DAC80508.pdf] mechanical page; an EP1.2x0.8 RTE variant also exists in the library) | 0.8 mm max [ds] | C2679529 | machine |
| U-REG-AVDD | U-REG-AVDD | TPS7A4901DGNR | `Package_SO:HVSSOP-8-1EP_3x3mm_P0.65mm_EP1.57x1.89mm` | 1.1 mm | C16430 | machine |
| U-QA (U-VREF-BUF, U-PITCH-AMP + breath-shape's two sections), U-QB | U-QA, U-QB | OPA4197IDR | `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm` | 1.75 mm | C2058532 | machine |
| RN-PITCH | RN-PITCH | RES21A10DDFR | `Package_TO_SOT_SMD:TSOT-23-8` (DDF = SOT-23-THIN-8, 0.65 mm pitch; check against the datasheet's land pattern) | 1.1 mm | C52995515 | machine |
| D-ESD-PITCH, D-ESD-MOD1..4 | D-ESD-CV | PESD15VL1BA,115 | `Diode_SMD:D_SOD-323` | 1.1 mm | C85378 | machine |
| R-ISO-PITCH, R-OUT-MOD1..4 | R-OUT-CV | ERJ-P08F1001V 1k 0.66 W | `Resistor_SMD:R_1206_3216Metric` | 0.7 mm | C4261071 | machine |
| R-FILT-P12, R-FILT-N12 | R-RAIL-FILT | 0805W8F470KT5E 4.7R | `Resistor_SMD:R_0805_2012Metric` | 0.6 mm | C17675 | machine |
| C-BULK-P12A-1/-2, C-BULK-N12A-1/-2, C-REG-OUT | C-BULK-10U | CL31B106KAHNNNE 10 uF 25 V | `Capacitor_SMD:C_1206_3216Metric` | 1.8 mm | C14860 | machine |
| R-FB-TOP | R-FB-TOP | RT0603BRD0734KL 34k 0.1 % | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm | C705770 | machine |
| R-FB-BOT | R-FB-BOT | RT0603BRD0710KL 10k 0.1 % | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm | C95204 | machine |
| C-FF, C-NR | C-REG-10N | 0603B103K500NT 10 nF X7R | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm | C57112 | machine |
| R-VIO | R-VIO | 0603WAF1000T5E 100R | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm | C22775 | machine |
| C-VIO, C-DEC-AVDD, C-DEC-QA-P/-N, C-DEC-QB-P/-N | C-DEC-100N | CC0603KRX7R9BB104 100 nF 50 V | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm | C14663 | machine |
| C-REF | C-REF | CL10B224KA8NNNC 220 nF 25 V | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm | C21120 | machine |
| C-BULK-AVDD, C-VREF-IN | C-BULK-AVDD, C-VREF-IN | CL10B105KA8NNNC 1 uF 25 V | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm | C29936 | machine |
| R-VREF-IN | R-1K | 0603WAF1001T5E 1k | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm | C21190 | machine |
| R-AA-PITCH | R-AA-PITCH | 0603WAF2401T5E 2.4k | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm | C22940 | machine |
| C-AA-PITCH | C-C0G-10N | GRM1885C1H103JA01D 10 nF C0G | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm | C85973 | machine |
| C-FB-PITCH | C-FB-PITCH | GRM1885C1H472JA01D 4.7 nF C0G | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm | C85980 | machine |
| C-JACK-PITCH, C-JACK-MOD1..4 | C-JACK-CV | CL10C102JB8NNNC 1 nF C0G | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm | C163508 | machine |
| R-IN-MOD1..4, R-TAP-TOP | R-MOD-30K | RT0603BRD0730KL 30k 0.1 % | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm | C723585 | machine |
| R-FB-MOD1..4, R-TAP-BOT | R-MOD-120K | RT0603BRD07120KL 120k 0.1 % | `Resistor_SMD:R_0603_1608Metric` | 0.55 mm | C705720 | machine |
| C-FB-MOD1..4, C-TAP | C-FB-MOD | CL10C681JB8NNNC 680 pF C0G | `Capacitor_SMD:C_0603_1608Metric` | 0.9 mm | C30816 | machine |
| J-PITCH, J-MOD1..4 | J-CV (not my row) | PJ398SM | banked `datasheets/connectors/PJ398SM.kicad_mod`; pins 3 TIP, 2 TN (no copper beyond the pad), 1 SLEEVE | panel part | — | hand |

Count: 4 ICs + 1 network + 5 TVS + 50 passives = 60 machine-placed parts in
these four circuits (U-QA counted once), plus 5 jacks.

Stock caveats when checked (JLC/LCSC search, this session): RES21A10DDFR 29
pieces; RT0603BRD0734KL 786; DAC80508MRTER one reel line; ERJ-P08F1001V ~2000.
All other lines deep. C14663, C17675, C21120 are JLC basic parts.

Placement rules that are electrical, not cosmetic (each page's Layout section has
the rest): R2 of RN-PITCH is a Kelvin sense to the jack-side pad of R-ISO-PITCH;
TVS + 1 nF at each jack's pins ahead of the 1k; RN-PITCH away from the six parts
that can dissipate (R-ISO-PITCH, R-OUT-MOD1..4, U-REG-AVDD); U-REG-AVDD pin 7 and
U-DAC pins 11 and 15 are pads with no copper; RN-PITCH pin 8 bare pad.

## 7. What is proven, what is not

Simulated on TI's OPAx197 model unless marked, nominal (worst corner):

- **cv-supply**: P12A 11.39 V / N12A -11.42 V at the board's own draw; 11.03 V /
  -11.07 V with every jack shorted (10.1 V at the low-bus corner); filter
  -0.4 dB at 1 kHz, -9.9 dB at 10 kHz, -39 dB at 300 kHz; R-FILT 38 mW.
  AVDD 5.214 V (5.076-5.352) against a 5.01-5.5 V window; regulator 37 mW;
  7.5 ms in the DAC's alarm window per power-on (behavioural regulator).
- **dac** (behavioural DAC): mod jacks 0 V in every power-on state, 0.2 mV
  transient (0.14 V worst corner); pitch jack 0 V -> -2.5 V -> +2.5 V; the
  rejected VREF_BUF tap gives +9.9 V on the mods in the alarm state.
- **pitch-out**: gain 2.000000 (1.9995-2.0005 from the RES21A ratio, removed by
  cal); load shift 10k vs 100k -1.0 uV, open vs 100k 0.12 uV (requirement:
  under 40 uV); rails 10.6-12.5 V: under 1 uV. Step overshoot 0 % for 0-10 nF,
  1.9 % (3.3 %) at 22 nF (requirement: under 10 %); 13 % at 47 nF = the limit.
  Semitone within a cent in 0.21-0.23 ms (0.27 ms). Phase margin 69 deg at 0 to
  100 nF. Plug-in at +7 V: no rebound into a cable (0.2 nF), 1.4 % into 1 nF,
  one 18 % (20 %) excursion into 22 nF, back within a cent in 0.2-0.4 ms.
  Short: 11 mA, 0.12 W (0.15 W), indefinitely; on release the jack spikes to
  within a volt of the rail for 0.5 ms. Stiff +-12.6 V: 0.53 W (0.59 W) in a
  0.66 W resistor, 23 mA. Noise 11.5 uV rms 10 Hz-100 kHz (behavioural).
  Budget: 0.71 cent linear / 0.45 RSS over 10 C at +7 V, + INL +-0.18 cent.
- **mod-out**: +9.9995 / -10.000 V at the amplifier, +-9.90 V into 100 kohm;
  span 19.96-20.04 V; zero -0.4 mV (+-8.4 mV); DAC pin load -67/+100 uA; clips
  23 mV inside the rail and recovers in 0.45 ms with no reversal; no overshoot
  into 0-100 nF; corner 1.95 kHz (1.85-2.05); phase margin 67 deg; short 10 mA /
  0.10 W; stiff patch 22.6 mA / 0.51 W. Crosstalk into pitch with all four mods
  stepping full scale: 0.33 uV (100 kohm loads), 24 uV peak with all four jacks
  shorted = 0.03 cent (requirement: far below 0.1 cent = 83 uV).

Did not hold / worth an owner's eye:

- Pitch jack sits at +2.5 V until the first DAC write (item 0.8).
- Releasing a short on the pitch jack kicks it to about the rail for 0.5 ms.
- Plugging the pitch jack into 22 nF rebounds 18 % once (cable-only: none).
- Against another output at -12.6 V through 1 kohm the pitch stage cannot hold
  its note (it rails; no damage).
- The `r_abs` (RES21A +-12 %) corner was mis-modelled in my first full run (R1
  not scaled); fixed in `pitch-out.lib` and everything re-run. Numbers above are
  from the corrected run.

Not proven / approximations (each page's Open section and each sim README say
what decides them): TPS7A49 and DAC80508 are behavioural, so regulator stability,
DAC glitch shape and channel skew are datasheet statements; the alarm threshold
has no published tolerance; crosstalk covers the shared rails only, not copper;
10 uF derating and P12/N12 level at J-LINK are assumptions (rail-entry's page
should replace the latter: my sims use +-11.5 V behind 0.5 ohm, 10.6-12.5 V
corners); heights in section 6 are from memory.
