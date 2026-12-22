# Woody module — fresh architecture (working brief, issue #61, becomes ADR 0032)

Owner, 2026-12-21: discard every previous module PCB layout and decision except the
front panel; free to choose board count; "going hard on optimization and design
decision". Decision card same day: **keep the panel, breath bandwidth by a switch on
the board edge, no breath LED**.

FIXED: the panel (config/module.yaml panel/layout/art leaves; pots, jacks, toggle, LED,
NE8FAV, studs) and the controller's end of the umbilical (/tmp/digest/A-controller-interface.md).
Project rule: common, in-production, readily available parts (LCSC/JLC stock first).
Parts research: /tmp/parts/P1-isolated-dcdc.md, P2-dac-analog.md, P3-efuse.md, datasheets /tmp/parts/ds/.
Old-design digests (requirements and history): /tmp/digest/B1-cv-outputs.md, B2-breath-chain.md,
B3-power.md, C-mech-and-tooling.md (tooling recipe, Part 2).

## 1. Boards: two, split by job

The panel parts force two PCB planes: jacks+pots seat a board 9.0 mm behind the panel's
rear face; the NE8FAV seats one at 18.3 mm. Two boards is the floor. The split:

- **`module-cv`** (BOM `PCB-MODULE-CV`), the 9.0 plane, y 57.5..118.5, 4 layers.
  The six jacks, three pots, and EVERY signal circuit: DAC, references, pitch, mods,
  the whole breath chain, the local supplies. Outputs are born next to their jacks;
  nothing analog crosses a connector on its way out.
- **`module-power`** (BOM `PCB-MODULE-PWR`), the 18.3 plane, y 10..~75, 2 or 4 layers.
  etherCON, Eurorack power header, rail entry, the isolated instrument supply and its
  filter, the electronic fuse, the SPI line receiver, LED header, toggle wire pads.
  Everything that switches or carries the cable is here, ~40 mm from the analog.
- **`J-LINK`**: one 2x6, 2.54 mm pin header soldered through both boards in the
  overlap (between the jack columns, x = 25.25). Allocation (may be re-ordered once by
  the layout, then frozen):

  | pin | net | pin | net |
  |---|---|---|---|
  | 1 | SCLK_B | 2 | GND |
  | 3 | MOSI_B | 4 | CS_B |
  | 5 | 3V3 | 6 | GND |
  | 7 | P12 | 8 | N12 |
  | 9 | GND | 10 | GND |
  | 11 | BREATH_SENSE | 12 | AGND_SENSE |

No third board. No trimmers anywhere. No net-tie islands: one ground net `GND`, one
solid plane per board, partitioned by placement. The only second return net is
`ISO_RTN` (below).

## 2. Nets (module-wide names)

- `P12_BUS`, `N12_BUS`, `GND`: the Eurorack header pins. +5 V, CV, Gate pins unconnected
  (owner 2026-09-30: 16-pin header kept, +5 V unused).
- `P12`, `N12`: module analog rails after entry protection (about +/-11.5 V). Cross J-LINK.
- `P12A`, `N12A`: the CV board's rails after its own RC/ferrite filter.
- `AVDD` 5.25 V (TPS7A4901 from P12A), `3V3` (made on the power board, crosses J-LINK).
- `ISO_INP`, `ISO_INN`: converter input after its filter (from P12_BUS / N12_BUS, own
  branch). `ISO_12V`: converter output. `ISO_RTN`: converter return = umbilical conductor 6
  (`PWR_GND`). `UMBILICAL_POS12`: fuse output = conductor 3.
  `ISO_RTN` meets `GND` at exactly one point, a net tie `NT-ISO` at the etherCON beside
  conductor 8 (`DIG_GND`, which is `GND`). The instrument ties conductors 6 and 8 at its
  own end, so the tie mirrors it and no DC flows in it.
- Cable side: `SCLK`, `MOSI`, `CS_MOD` (conductors 4, 5, 7), `BREATH_SENSE`, `AGND_SENSE`
  (1, 2; AGND_SENSE is a SIGNAL leg, never merged with GND).
  etherCON contact 9-N carries conductor N (umbilical-pinmap).
- Buffered SPI: `SCLK_B`, `MOSI_B`, `CS_B` (3.3 V logic, cross J-LINK).
- DAC: `DAC_PITCH` (OUT0), `DAC_MOD1..4` (OUT1..4), `DAC_ZERO` (OUT5), OUT6/OUT7 spare.
  `VREF` (DAC REF pin, 2.5 V), `VREF_BUF` (buffered 2.5 V), `REF5` (+5.000 V = 2 x VREF_BUF).
- Jacks: `PITCH_OUT`, `MOD1_OUT`..`MOD4_OUT`, `BREATH_OUT` (jack tips).

## 3. Circuits (one directory each under hardware/module/)

### Power board

**rail-entry** — `J-PWR-EURO` 2x8 shrouded. Two branches from the header pins:
(a) analog: per rail PTC -> Schottky (reverse) -> bulk -> `P12`/`N12`;
(b) converter: `P12_BUS`/`N12_BUS` -> PTC -> Schottkys -> to instrument-supply.
Also the 3V3 LDO (>=16 V input rating, from P12) for the SPI receiver and the DAC's VIO.

**instrument-supply** — isolated 24 V -> 12 V converter drawn rail to rail (ADR 0027's
reason stands: the instrument's breath-following current must not return through the
rack ground). **Traco THL 15-2412WI** (1"x1", 9-36 V in, 12 V 1.25 A, OCP min 1.625 A),
drop-in second source **THN 15-2412WI** (same pads). Input: SMD common-mode choke
(Bourns SRF0905-102Y, 1 mH 0.8 A) + differential LC with a damping electrolytic, Y
capacitor from ISO_RTN to the input return beside the converter. Converter REMOTE pin
(referenced to -Vin = N12 side): the panel toggle `SW-POWER` shorts it to -Vin when OFF,
so the off state draws standby current only. Output cap + bleed resistor so the fuse's
latch clears within ~0.5 s of switching off.

**umbilical-switch** — **TPS26600PWPR** eFuse on `ISO_12V` -> `UMBILICAL_POS12`:
limit 0.86/0.90/0.95 A (R_ILIM 13.3k), latch-off mode (MODE 402k), ramp ~54 ms
(C_dVdT 560 nF), UVLO divider on ~10.3 V / off ~9.6 V, SHDN pulled up (the toggle
is on the converter), output Schottky to ISO_RTN for cable kick, TVS at the jack.
`LED-PANEL` (Dialight 605, wired via J-LED-PANEL) lit only while the fuse delivers:
OUT -> R -> LED -> ISO_RTN with FLT pulling the anode node low on fault.

**spi-receive** — per line (SCLK, MOSI, CS_MOD): ESD (TPD4E1U06), weak pull (SCLK, MOSI
down; CS up to 3V3, weak), RC filter, Schmitt buffer (SN74LVC3G17 on 3V3), series
resistor, to J-LINK. Must reject the ~1.2 V SCLK<->MOSI crosstalk step and tolerate up to
~0.3 V ground offset. Timing contract for firmware is restated from the result.

### CV board

**cv-supply** — J-LINK P12/N12 -> filter -> P12A/N12A, bulk; TPS7A4901 -> AVDD 5.25 V
(the DAC needs AVDD >= 2 x VREF: >= 5.01 V worst case, <= 5.5 V).

**dac** — **DAC80508MRTER** (16-bit, 8 ch, INL +/-1 LSB max, internal 2.5 V 5 ppm/C max
reference, VIO = 3V3, gain x2 -> 0..5 V, midscale power-on). 24-bit frames, SPI mode 1,
no LDAC, no readback. Firmware start-up writes: GAIN = x2/div off (0x0400FF), SDO off.
Channel map as in section 2.

**pitch-out** — `VREF_BUF` = follower of VREF. Pitch amp non-inverting:
`PITCH_OUT = 2*DAC_PITCH - VREF_BUF` (0..5 V -> -2.5..+7.5 V; used window -2..+7 V),
gain network a matched pair (TI RES21A10, 10k:10k, 2 ppm/C tracking). DC feedback taken
at the jack side of a small in-loop isolation resistor with a feedback capacitor from the
op-amp output (dual-feedback compensation): load-independent gain, stable into cable
capacitance (verify by simulation up to 10 nF+; the old stage rang 41 %). DAC-side RC
~16 kHz. No trimmers: two-point calibration in firmware.

**mod-out** — four identical inverting stages: `MODn_OUT = 10 - 4*DAC_MODn`
(+ input at a shared 2.000 V tap of VREF_BUF; Rin 10k, Rf 40k total), so midscale reset =
0 V and the full code range = +10..-10 V. Feedback C for a ~2 kHz reconstruction corner,
1 k series at the jack outside the loop.

**breath-receive** — per leg: 10k 0.1 % series, BAV199 clamps to P12A/N12A, 1 M bias
return to GND, matched C_cm to GND; differential C: fixed (wide, ~10 kHz) plus
`SW-BW`, an SP3T slide switch at the board edge adding C for ~1.5 kHz or ~470 Hz.
In-amp **AD8226ARZ** (INA821/INA826 pin-compatible), G = 1, **inputs swapped**:
`BR_N0 = DAC_ZERO - (BREATH_SENSE - AGND_SENSE)`. `DAC_ZERO` drives REF directly;
firmware sets it to the rest pedestal it measures itself at power-up (auto-zero, no
trimmer; 76 uV steps). So breath is NEGATIVE-going here; with the instrument off or
before the first SPI write (DAC at 2.5 V) the node is positive = "less than no breath".

**breath-shape** — everything from `BR_N0` to the jack:
1. GAIN: non-inverting half-wave stage, `N = -x'`: gain 1..4.3 by `POT-GAIN`
   (50k linear rheostat in the feedback), a diode in the loop so the output can only go
   negative (positive input = 0 out). Sensor full scale (4.6 V) at minimum gain, a
   1.2 V blow reaches x' = 5 V at maximum.
2. SQUARER: diode function generator on an inverting op-amp, input N, bias from REF5:
   `s' = x'^2 / 5` in four chords (breakpoints 0, 1.25, 2.5, 3.75 V; slopes 0.25, 0.75,
   1.25, 1.75). Slope never exceeds 2, so nothing folds over when overblown.
3. `d' = x' - s'` (inverting sum of N and s'), and its inverse `-d'`.
4. CURVE: `POT-RESP` (50k linear, centre detent) between +d' and -d'; wiper `w = k*d'`,
   k = -1 (CW, exponential: y' = s') .. 0 (detent, linear) .. +1 (CCW, logarithmic:
   y' = 2x' - s'). The end points do not move: x' = 0 -> 0, x' = 5 -> 5 at every setting.
5. OUTPUT: `BREATH_OUT = 2x' + 2w + (2*off_w - 5)`, one op-amp: N into the inverting
   side (gain -2), REF5 into the inverting side (gain -1), w and the OFFSET wiper
   (`POT-OFFSET`, 10k linear between REF5 and GND) summed passively at the + input.
   0..10 V at the jack, offset +/-5 V with zero at the pot's centre, 1 k series out.
`REF5` = 2 x VREF_BUF, one op-amp.

Op-amps: three **OPA4197IDR** quads (QA: pitch amp, VREF buffer, REF5, breath output;
QB: mod 1-4; QC: gain, squarer, d', -d'). Assignment may change in layout for
shortest runs.

## 4. What this removes relative to the old design

Third board and its header and standoffs; LT1641 + FET + sense resistor + timer;
LT3042; 74AHCT125 level shifter and 74AHCT14; LT5400; INA828; TMUX6112; panel
bandwidth toggle and breath LED; four trimmers; three net ties and two ground islands;
17.8 mm common-mode choke; RECOM RPA20 (end of life).

## 5. Firmware contract changes (firmware does not exist yet; firmware/README.md states requirements)

24-bit DAC80508 frames; mods inverted (code -> 10 - 4 V); pitch = 2 Vdac - 2.5;
start-up and periodic refresh of GAIN register; `DAC_ZERO` auto-zero at power-up from
the controller's own breath ADC; two-point pitch calibration constants stored in the
controller's configuration.
