# Handoff: module/breath-receive and module/breath-shape

Written 2026-12-22 by the breath agent. Everything below is for the lead to
apply to shared files; I changed nothing outside
`hardware/module/breath-receive/`, `hardware/module/breath-shape/` and
`/tmp/design/`. Nothing is staged or committed.

Both sims pass as delivered:
`python3 tools/sim.py run hardware/module/breath-receive/sim` (3807 runs, 56
asserts, 0 failed, ~5 min) and `.../breath-shape/sim` (695 runs, 117 asserts,
0 failed, ~15 min). breath-shape's sim reads breath-receive's netlist, libs
and params: re-run it after any change there.

## 0. Deviations from ARCH.md section 3 (all in breath-shape)

1. **GAIN is a divider ahead of a fixed x4.40 half-wave stage**, not a pot in
   the feedback path. Wiper carries no current (no wiper noise/DC), range is
   set by 1 % resistors (R-GAIN-PAR across the track), law is linear.
   Range 1.013 to 4.247 (ARCH: 1 to 4.3).
2. **Two loop diodes, and the squarer's breakpoint dividers are fed from
   them** (branch 1 from one drop below BR_N, branches 2-3 from two drops).
   Without this the squarer misses the temperature and lot targets.
3. **No d' / -d' stages.** One inverting stage makes `LOG = 2x' - s'`;
   POT-RESP sits between SQ (CW) and LOG (CCW) and its wiper is y' directly.
   Same curve family, one fewer signal inversion, detent is exactly linear.
4. **OFFSET is its own stage** (`OFF = 2 x wiper - REF5`, subtracted at the
   output amplifier), not a passive sum at the + input: exact zero at
   electrical centre, no interaction with CURVE, pot tolerance drops out.
   POT-OFFSET CCW end on REF5, CW end on GND.
5. **R-BR-FILT 392R + C-BR-FILT 15nF** (27 kHz) added between BR_N0 and the
   gain divider.
6. **breath-receive**: C-RX-CM is 33 pF 1 % (not hand-matched); two 10 Mohm
   bleed resistors across SW-BW's contacts (without them moving the switch
   puts a 2 V step on the output); DAC_ZERO goes to REF with no series
   resistor and 1 nF at the pin.
7. **RES21A's spare divider is NOT used for REF5** (two discrete 10k 0.1 %:
   REF5's ratio error cancels at the offset centre and scales the offset
   ends only). The NOTE-cv-dac-shared-parts.md offer can be withdrawn.

Section count is ARCH's: U-QC A-D (gain, squarer, log mix, offset) and U-QA
C, D (REF5, output).

## 1. hardware/nets.yaml

Remove (old chain): `BREATH_INAMP_OUT`, `BREATH_SHAPED`, `BREATH_OUT` and any
`REF`/trimmer nets of the old receive stage. `BREATH_OUT` is now an internal
net of module/breath-shape (the jack tip; the jack is in that circuit).

Change receivers:

```yaml
  BREATH_SENSE:
    kind: signal
    domain: analog
    carries: "The sensor's buffered output down the umbilical, through the instrument-side R1"
    figure: sensor-full-scale
    driver: interfaces/breath-sense-link
    receivers: [module/breath-receive]        # plus whatever else still lists it (interfaces/spi-link did)

  AGND_SENSE:
    # carries: unchanged, except "the in-amp's IN+ through R2" is now "U-INAMP +IN through R-RX-AGND"
    figure: umbilical-pinmap
    driver: interfaces/breath-sense-link
    receivers: [module/breath-receive]
```

Add:

```yaml
  BR_N0:
    kind: signal
    domain: analog
    carries: "The in-amp's output: DAC_ZERO minus the link gain times the breath pair. Zero at rest, NEGATIVE with breath"
    driver: module/breath-receive
    receivers: [module/breath-shape]

  DAC_ZERO:            # module/dac's agent may already have proposed this; one entry only
    kind: signal
    domain: analog
    carries: "DAC output that nulls the sensor's pedestal at U-INAMP's REF pin. No series resistance"
    driver: module/dac
    receivers: [module/breath-receive]

  VREF_BUF:            # module/pitch-out's agent owns the entry; breath-shape must be a receiver
    driver: module/pitch-out
    receivers: [module/breath-shape, ...]
```

`P12A`, `N12A` (driver module/cv-supply) need `module/breath-receive` and
`module/breath-shape` among their receivers; `GND` (reference
module/rail-entry) needs both. My ports are declared exactly so:
`P12A/N12A: {dir: in, from: module/cv-supply}`, `GND: {dir: ref, from:
module/rail-entry}`, cable nets `from: interfaces/breath-sense-link`,
`DAC_ZERO from: module/dac`, `VREF_BUF from: module/pitch-out`,
`BR_N0 to/from` each other.

`check-netlist.py --strict` today reports for my two circuits only: rows not
yet in the master BOM, the ports above not yet in nets.yaml, and one name
collision (section 3).

## 2. interfaces/breath-sense-link (page, sheet, netlist)

- `netlist.yaml` (exported from the sheet, so edit the SHEET): ports
  `BREATH_SENSE` and `AGND_SENSE` `to: module/breath-receive-stage` become
  `to: module/breath-receive`. `PWR_GND from: module/power-entry` is the
  power agent's to rename. No part at the instrument end changes: R1/R1b
  1 kohm 1 %, the two PESD12VL1BA, the sensor.
- `breath-sense-link.md`: the whole "From the module end" section, the
  Interfaces rows for `R2, R3, C_diff, C_cm, R4, R5`, in-amp output, `REF`,
  `U-BW-SW`, `SW-BREATH-BW`, `TRIM-BREATH-ZERO` ("What changes at the
  module: TRIM-BREATH-ZERO's range"), the 68 pF hand-matched pair, the
  INA828 gain 2.18 / `inamp-full-scale`, and the re-null procedure all
  describe a receiver that no longer exists. Replace with a pointer to
  `module/breath-receive` and these facts, cited not restated:
  link gain (figure `breath-link-gain`), zero by firmware through DAC_ZERO
  (no trimmer; contract in section 6), bandwidth by SW-BW on the board
  (`breath-bw-corners`), rejection (`breath-link-cmrr`).
- The page's CMRR requirement (58.5 dB to the band top) is carried over
  unchanged; breath-receive.md cites it as the old link's and ADR 0032's.
  If ADR 0032 does not state it, it should, or the figure register should
  (`breath-link-cmrr-required`).
- Its `sim/` modelled the old INA828 receiver: delete or re-point; the
  receiving end is now simulated in `module/breath-receive/sim`, which
  includes the instrument's 1 kohm legs and the cable.
- Instrument-side 19 pF TVS on each conductor are not in my model as
  separate parts; they are inside the 50 pF per conductor I assumed for
  cable-to-everything-else. Their mismatch works against 1 kohm, not 11.

## 3. BOM

My fragments: `hardware/module/breath-receive/bom.csv` (11 rows),
`hardware/module/breath-shape/bom.csv` (23 rows). 11 columns, CRLF, adr 0032.

Shared rows I use by `of:` and do not own — **raise their qty**:

| Row | Owner | Add | For |
|---|---|---|---|
| `C-DEC-100N` | cv-supply | +4 | C-DEC-RX-P, C-DEC-RX-N, C-DEC-QC-P, C-DEC-QC-N |
| `R-OUT-CV` | pitch-out | +1 | R-OUT-BREATH (if its 5 did not already count breath) |
| `C-JACK-CV` | pitch-out | +1 | C-JACK-BREATH (same remark) |
| `D-ESD-CV` | pitch-out | +1 | D-ESD-BREATH (same remark) |
| `J-CV` | (no fragment has this row yet) | +1 | J-BREATH, pins TIP / TN / SLEEVE |
| `U-QA` | pitch-out | 0 | sections C (U-REF5) and D (U-OUT) |

Name collisions with rows in directories being deleted (fine once they go):
`POT-GAIN`, `POT-OFFSET`, `R-GAIN-FLOOR` (breath-output-stage), `POT-RESP`
(breath-response-shaper). `SW-BREATH-BW`, `U-BW-SW`, `TRIM-*` have no
successor: SW-BW is a new row.

Stock risk: `R-SQ-B3` 18.7k 0.1 % YAGEO C705732 showed 11 pieces at JLC on
2026-12-22. Any 0.1 % 25 ppm 0603 18.7k is a drop-in.

## 4. config/figures.yaml

Die with the old chain: `inamp-full-scale`, `breath-zero-ref`,
`shaper-exp-gain`, `breath-chain-curve-clip`. (Grep for their old values
first, per CLAUDE.md rule 2; the interface page restates several.)

Re-valued, new owner:

| id | quantity | value | owner | derivation |
|---|---|---|---|---|
| `breath-link-cmrr` | worst-corner CMRR of the link | 70.2 dB at 50/60 Hz in every SW-BW position; WIDE 59.4 dB minimum over DC-7 kHz, 57.3 dB at 10 kHz | hardware/module/breath-receive/breath-receive.md | sim `cmrr`, 1024 corners, in-amp at datasheet minimum |
| `breath-jack-noise` | noise at the BREATH jack, electronics only, 10 Hz-10 kHz, WIDE | 5.1 uV rms at rest; 76 uV rms blowing at GAIN half; 121 uV rms at GAIN full | hardware/module/breath-shape/breath-shape.md | sim `noise` |

New:

| id | quantity | value | owner | derivation |
|---|---|---|---|---|
| `breath-link-gain` | BR_N0 per volt of breath pair | 0.98912 | breath-receive.md | 1 M / (1 M + 10 k + 1 k); sim `dc` |
| `breath-zero-margin` | what firmware adds to DAC_ZERO above the nulled pedestal | 10 mV at BR_N0 (dead band 0.22 % of sensor span) | breath-receive.md, *Zero* | error table there sums to 7.8 mV |
| `breath-bw-corners` | SW-BW corners, nominal (tolerance) | NARROW 466 Hz (443-492), MID 1.59 kHz (1.51-1.68), WIDE 10.4 kHz (9.9-11.0) | breath-receive.md | sim `bw*` |
| `breath-gain-range` | x' per volt of -BR_N0, POT-GAIN CCW to CW | 1.013 to 4.247, linear | breath-shape.md | sim `gain`; ends 0.96-1.08 and 4.17-4.32 over tolerance |
| `breath-squarer-error` | squarer's worst departure from x'^2/5, of 5 V | 0.68 % at 25 C; 0.77 % over 10-45 C; 1.46 % with the diode lot window | breath-shape.md | sim `law`, `law-lot` |
| `breath-jack-range` | BREATH jack | 0 to 10 V with OFFSET at centre; OFFSET -5 V to +5 V; clip 11.19 V at nominal rails | breath-shape.md | sim `family`, `offset`, `overblow` |
| `breath-chain-bw` | sensor to jack, -3 dB / rise time | 466 Hz / 749 us, 1.58 kHz / 219 us, 9.2 kHz / 38 us | breath-shape.md | sim `chain-bw`, `chain-step` |

I cite existing figures by id only: `sensor-full-scale`, `umbilical-pinmap`,
`breath-sensor-slope`, `breath-link-cmrr`, `opa2197-output-impedance`.
My pages state the new values as their owner; once the ids exist nothing
else should restate them (the panel page and interface page should cite).

## 5. Datasheets to bank (via a .manifest fragment)

| Part | File I read | Cite name used on my pages | Note |
|---|---|---|---|
| AD8226 | /tmp/parts/ds/lcscmirror_adi_AD8226.pdf (Rev. C, Chinese edition, LCSC mirror) | `ADI-AD8226.pdf` | page numbers on my pages are this file's; an English Rev. D may paginate differently - re-check p.3/4/20/22/24 cites if a different file is banked |
| AD8226 SPICE model | not fetched | - | **BLOCKED** row: https://www.analog.com/media/en/simulation-models/spice-models/ad8226.cir (HTTP/2 stream reset, 2026-12-22). Sim uses a behavioural model held to the datasheet table |
| BAV199 | /tmp/parts/ds/lcscmirror_nexperia_BAV199.pdf | `NEXPERIA-BAV199.pdf` | |
| SK13D07VG5 | /tmp/parts/ds/lcscmirror_shouhan_SK13D07VG5.pdf | `SHOUHAN-SK13D07VG5.pdf` | drawing only; pin order to be verified on the part |
| DAC80508 | /tmp/parts/ds/ti_dac80508.pdf | `TI-DAC80508.pdf` | dac agent's; I cite p.7 (offset, gain error), p.8 (output impedance, load regulation, C load, noise), p.9 (reference noise) |
| 1N4148W model | - | - | the existing BLOCKED row '1N4148W (D-RESP) - SPICE model' still stands; rename D-RESP to D-SHAPE |

Already banked and cited: `OPA2197.pdf`, `OPAx197-ti-pspice-sboma34d.lib`,
`1N4148W.pdf`, `1N4448W.pdf`, `NEXPERIA-PESD15VL1BA.pdf`,
`PANASONIC-ERJ-P08-ANTI-SURGE-THICK-FILM.pdf`, `R0904N.pdf`, `RV09AF-40.pdf`.
Two cites I could not check against the page and marked by file only in
spirit: `R0904N.pdf p.1` (20 % tolerance) and `OPA2197.pdf p.4` (pinout).

## 6. Firmware contract (statements for firmware/README and the DAC page)

1. **DAC_ZERO powers up at midscale (2.5 V).** Until firmware writes it, BR_N0
   is positive and the BREATH jack is at its OFFSET setting: silent, safe.
2. **Auto-zero, at instrument power-on with no breath**: read the sensor's
   resting voltage `V_rest` on the instrument's breath ADC (in volts at the
   sensor, i.e. ADC reading / 0.6), then write
   `V(DAC_ZERO) = 0.98912 x V_rest + 0.010 V`
   = code `round((0.98912 x V_rest + 0.010) / 5 x 65536)` at DAC gain 2 with
   the 2.5 V reference (confirm the gain setting with module/dac).
   Typical: V_rest 0.265 V -> 0.2721 V -> code 3567. Range over the sensor's
   pedestal 0.152-0.378 V: 0.160-0.384 V, codes 2102-5032. The fallback
   sensor's pedestal (up to 1.123 V) is still inside the DAC's 0-5 V.
3. **Residual**: BR_N0 rests at +10 mV nominal; the error budget
   (ADC 1 LSB 1.34 mV, ADC reference/divider 3.8 mV, in-amp offset 0.7 mV,
   DAC offset+gain 1.9 mV, link-gain tolerance 0.05 mV) sums to 7.8 mV
   worst case, so the node stays between +2 and +18 mV and never negative.
   Dead band at the bottom of the breath: 10.1 mV at the sensor nominal
   (0.22 % of span, 13 Pa), 18 mV worst. One DAC LSB is 76 uV.
4. **Firmware may track**: whenever it knows no breath is present it may
   re-measure `V_rest` and rewrite DAC_ZERO. A change of DAC_ZERO moves the
   jack only if BR_N0 goes negative, so do it while idle.
5. **Never write DAC_ZERO below `0.98912 x V_rest`**: the jack then never
   closes to its offset level (it sits `2 x G x` the shortfall high).
6. **The module's breath output is not read back.** The instrument's own ADC
   is the only measurement; the module's GAIN/CURVE/OFFSET are analog and
   invisible to firmware.
7. Sensor zero drift within a session is not budgeted (open on the page).

## 7. Sim Coverage rows (docs/reference/tooling.md section 5)

```
| `module/breath-receive` | own | |
| `module/breath-shape` | own | |
```

Remove the rows for `module/breath-receive-stage`,
`module/breath-response-shaper`, `module/breath-output-stage`. The table of
"what is simulated where" a few lines above Coverage has a row for the old
link CMRR sim ("in each of the bandwidth toggle's three modes with U-BW-SW
as its datasheet (TI's INA828...)") that should now read: the receiving
network with a behavioural AD8226 at datasheet minimums, in
`hardware/module/breath-receive/sim/`. Section 5's notes that cite
`breath-output-stage/sim` and `breath-response-shaper/sim` as examples are
history of the tool and can stay or be re-pointed
(`breath-shape/sim/hold.cir` is now the example of a walked transient with
`uic`, and of an assert that cannot see a swept parameter).

## 8. Panel page / config

- SW-BW is **on the board**, not the panel (owner decision card). It must be
  reachable at a board edge. Legend, if silkscreened: NARROW / MID / WIDE,
  slider toward the common terminal = NARROW.
- Player-facing wording for GAIN, CURVE, OFFSET and the jack is in
  breath-shape.md, *What the player gets* - cite or lift it.
- POT-OFFSET: no detent; clockwise positive; 0 V at electrical centre.
  POT-RESP: detent = linear; CCW logarithmic, CW exponential.
  POT-GAIN: clockwise more.

## 9. Parts table for layout

Board: all of this is on the module-cv board with the pots and the jack.
Heights are body heights above the board.

| Ref (instances) | Part | Package / KiCad footprint | Height | LCSC | Assembly |
|---|---|---|---|---|---|
| U-INAMP | AD8226ARZ-R7 | Package_SO:SOIC-8_3.9x4.9mm_P1.27mm | 1.75 mm max | C34250 | machine |
| U-QC | OPA4197IDR | Package_SO:SOIC-14_3.9x8.7mm_P1.27mm | 1.75 mm max | C2058532 | machine |
| (U-QA sections C, D) | OPA4197IDR | pitch-out's part; pins 8-10 (C), 12-14 (D) | - | - | - |
| D-RX-BREATH, D-RX-AGND | BAV199,215 | Package_TO_SOT_SMD:SOT-23 | 1.1 mm | C40919 | machine |
| D-GAIN-A, D-GAIN-B, D-SQ-1, D-SQ-2, D-SQ-3 | 1N4148W | Diode_SMD:D_SOD-123 | 1.35 mm max | C81598 (basic) | machine |
| D-ESD-BREATH | PESD15VL1BA | Diode_SMD:D_SOD-323 | 1.1 mm | pitch-out's row | machine |
| R-RX-BREATH, R-RX-AGND, R-REF5-G, R-REF5-FB, R-SQ-FB, R-LOG-N, R-OFF-G, R-OFF-FB | 10k 0.1 % RT0603BRD0710KL | Resistor_SMD:R_0603_1608Metric | 0.55 mm | C95204 | machine |
| R-LOG-S, R-LOG-FB, R-OUT-G, R-OUT-FB | 20k 0.1 % RT0603BRD0720KL | R_0603_1608Metric | 0.55 mm | C723637 | machine |
| R-SQ-A1, R-SQ-A2 | 17.8k 0.1 % RT0603BRD0717K8L | R_0603_1608Metric | 0.55 mm | C705729 | machine |
| R-SQ-LIN | 75k 0.1 % RT0603BRD0775KL | R_0603_1608Metric | 0.55 mm | C723587 | machine |
| R-SQ-B1 | 84.5k 0.1 % RT0603BRD0784K5L | R_0603_1608Metric | 0.55 mm | C705797 | machine |
| R-SQ-B2 | 31.6k 0.1 % RT0603BRD0731K6L | R_0603_1608Metric | 0.55 mm | C705766 | machine |
| R-SQ-A3 | 15.8k 0.1 % RT0603BRD0715K8L | R_0603_1608Metric | 0.55 mm | C861143 | machine |
| R-SQ-B3 | 18.7k 0.1 % RT0603BRD0718K7L | R_0603_1608Metric | 0.55 mm | C705732 (low stock) | machine |
| R-GAIN-PAR, R-GAIN-G | 10k 1 % 0603WAF1002T5E | R_0603_1608Metric | 0.55 mm | C25804 (basic) | machine |
| R-RX-BIAS-BREATH, R-RX-BIAS-AGND, R-GAIN-W | 1M 1 % 0603WAF1004T5E | R_0603_1608Metric | 0.55 mm | C22935 (basic) | machine |
| R-RX-BLEED-MID, R-RX-BLEED-NARROW | 10M 1 % 0603WAF1005T5E | R_0603_1608Metric | 0.55 mm | C7250 (basic) | machine |
| R-CURVE-CW, R-CURVE-CCW | 2.2M 1 % 0603WAF2204T5E | R_0603_1608Metric | 0.55 mm | C22938 | machine |
| R-REF5-IN | 100k 1 % 0603WAF1003T5E | R_0603_1608Metric | 0.55 mm | C25803 (basic) | machine |
| R-BR-FILT | 392R 1 % 0603WAF3920T5E | R_0603_1608Metric | 0.55 mm | C23039 | machine |
| R-GAIN-FLOOR | 2.61k 1 % 0603WAF2611T5E | R_0603_1608Metric | 0.55 mm | C22942 | machine |
| R-GAIN-FB | 34k 1 % 0603WAF3402T5E | R_0603_1608Metric | 0.55 mm | C23008 | machine |
| R-OUT-BREATH | 1k 1 % 0.66 W (ERJ-P08) | Resistor_SMD:R_1206_3216Metric | 0.6 mm | pitch-out's row | machine |
| C-RX-CM-BREATH, C-RX-CM-AGND | 33pF C0G 1 % CC0603FRNPO9BN330 | Capacitor_SMD:C_0603_1608Metric | 0.9 mm | C519485 | machine |
| C-RX-DIFF | 680pF C0G CL10C681JB8NNNC | C_0603_1608Metric | 0.9 mm | C30816 | machine |
| C-RX-BW-MID | 3.9nF C0G GRM1885C1H392JA01D | C_0603_1608Metric | 0.9 mm | C415537 | machine |
| C-RX-BW-NARROW, C-BR-FILT | 15nF C0G GRM2195C1H153JA01D | Capacitor_SMD:C_0805_2012Metric | 0.95 mm | C97907 | machine |
| C-RX-REF | 1nF C0G CL10C102JB8NNNC | C_0603_1608Metric | 0.9 mm | C163508 | machine |
| C-JACK-BREATH | 1nF C0G | C_0603_1608Metric | 0.9 mm | pitch-out's row | machine |
| C-SQ-FB, C-LOG-FB, C-OUT-FB, C-CURVE-W | 100pF C0G CL10C101JB8NNNC | C_0603_1608Metric | 0.9 mm | C14858 (basic) | machine |
| C-REF5-IN, C-OFF-W, C-OFF-FB | 100nF C0G 50V 1206N104J500CT | Capacitor_SMD:C_1206_3216Metric | about 1.8 mm max [from memory; check Walsin's sheet] | C170182 | machine |
| C-DEC-RX-P, C-DEC-RX-N, C-DEC-QC-P, C-DEC-QC-N | 100nF X7R 50V | C_0603_1608Metric | 0.9 mm | cv-supply's row | machine |
| SW-BW | SK13D07VG5, SP3T right-angle THT slide | **no library footprint: custom** from [ds SHOUHAN-SK13D07VG5.pdf]: 4 terminals (common 4 mm from the first throw, throws at 2 mm pitch), 2 frame lugs 12.3 mm apart, body 12.8 x 7.9 mm, slider overhangs the edge | 4.7 mm | C393948 | hand (THT) |
| POT-GAIN | Song Huei R0904N-B50K | repo footprint `Potentiometer_SongHuei_R0904N` (hardware/boards/module-jack/layout.yaml) | 7.8 mm body, shaft through the panel | not at LCSC | hand |
| POT-OFFSET | Song Huei R0904N-B10K | same | same | not at LCSC | hand |
| POT-RESP | Alpha RV09AF-40-25B-B50K-0C | same footprint (snap-in 9 mm vertical) | same | not at LCSC | hand |
| J-BREATH | Thonkiconn PJ398SM | banked `PJ398SM.kicad_mod` | about 10 mm body | not at LCSC | hand |

Netlist pin names for the non-obvious parts: pots `[CW, W, CCW]`; SW-BW
`[C, T1, T2, T3, FRAME]`; D-RX-* `[A1, K2, COM]` = BAV199 pins 1, 2, 3;
U-INAMP by function name (`-IN` 1, `RG1` 2, `RG2` 3, `+IN` 4, `-VS` 5,
`REF` 6, `VOUT` 7, `+VS` 8); J-BREATH `[TIP, TN, SLEEVE]`; diodes `[A, K]`.

Placement rules that matter electrically (full list on each page, *Layout*):
the five 1N4148W within a few mm of each other and away from heat; RX_N and
RX_P matched and mirrored from the cable entry to the in-amp, the run to
SW-BW kept short with a matching stub; DAC_ZERO direct and short to REF pin
6 with C-RX-REF there; summing nodes with no trace length; BW_MID/BW_NARROW
are 10 Mohm nodes (no flux, no test pads).

## 10. Open risks, in order

1. Diode model is fitted, 1N4148W's spread at 20 uA-1 mA is not guaranteed:
   first-board measurement of s' at three points decides.
2. AD8226 is a behavioural model (ADI model fetch blocked).
3. WIDE at its 10 kHz corner is 57.3 dB at the worst corner, 1.2 dB under
   the carried 58.5 dB requirement (holds to 7.9 kHz). Owner call, as before.
4. End point at full CW, worst stacked corner: -1.6 % against a 1.5 % target.
5. TI's op-amp model does not converge through clips in ngspice 42: rail
   behaviour is shown on a behavioural amplifier only.
6. Onset blip: 2.1-2.5 mV dip for tens of microseconds at CURVE full CCW when
   a breath starts (charge through the breakpoint diodes).
7. +12 V on the BREATH_SENSE conductor (wrong lead) drives the jack to its
   maximum while it lasts; nothing is damaged.
8. SW-BW pin order unverified; custom footprint needed.
9. R-SQ-B3 stock (11 pieces of that MPN at JLC).
