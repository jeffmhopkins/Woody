# 0003 — Breath sensing signal path

**Status:** Accepted **Amended 2026-12-21**: superseded for the module by [ADR 0032](0032-the-module-designed-again.md) (the receive end of the breath link, and the bandwidth toggle and breath LED of the 2026-10-04 amendment), the *Amendment* section of that date.

## Context

Breath is the primary expressive control. With binary keys (ADR 0002) it carries
most of the instrument's expression, so its speed and resolution matter more
here than they would on a keyboard-style controller.

The initial instinct was to keep breath analog end to end — sensor straight
through a gain stage to the jack, never touching the MCU — on the grounds that
digitising would cost resolution and speed.

## The latency budget

Measured against the real chain rather than intuition:

| Stage | Time |
|---|---|
| Pressure transducer response | **~1 ms** |
| SAR ADC conversion | ~50–200 µs |
| SPI to MCU, firmware | < 20 µs |
| SPI to DAC over the umbilical | ~50 µs |
| DAC settling | ~10 µs |
| Op-amp and reconstruction filter | ~160 µs |
| **Total** | **< 1.5 ms** |

**The transducer dominates.** The entire digital path costs less than the
sensor's own settling time. Going fully analog would save roughly 400 µs against
a 1 ms floor.

For scale: the fastest physical gesture available is a hard tongue attack, with
a rise time somewhere around 5–15 ms. The digitised path comes to **~2.8 ms**
against a 5 ms target — **about 1.8×, not the 10× this sentence used to claim**
(it was ~3.1 ms and 1.6× until the anti-alias pole moved to 1.47 kHz, *Amendment,
2026-10-04*).
The old figure came from a table that left out the filter poles this design
specifies, the sampling period, and the pneumatic restrictor. See
[the latency budget](../reference/latency-budget.md); the restrictor is still
unmeasured and is the term most able to break it.

On resolution: a 16-bit path gives 65,536 steps. The noise floor of human breath
— turbulence, diaphragm tremor — sits orders of magnitude above that. The
previous instrument ran a 10-bit ADC into 7-bit MIDI CC and played fine. There
is no resolution being left on the table.

## Decision

**Analog sensor → fast external SAR ADC → firmware → DAC → analog scaling → jack.**

The analog *sensor* is kept — and this is a point in favour of the original
instinct. Digital I2C pressure sensors have conversion times of several
milliseconds plus bus overhead; they are *slower* than an analog transducer read
by a fast ADC. The fast configuration genuinely is an analog front end.

**Use a SAR converter, not delta-sigma.** A delta-sigma at high oversampling has
real group delay in its digital decimation filter — potentially milliseconds,
which would consume the entire budget above. SAR converters have essentially
zero latency.

Loop rate: 4 kHz (settled — see the latency budget for why 8 kHz does not close).

### The ADC specification needs revisiting

MCP33131-10 (16-bit, 500 ksps) was chosen when the breath **output** was going
to be digitised. It no longer is — the CV path is analog end to end.

What the ADC actually serves now is much less demanding: breath threshold and
note gating, a modulation source for the mod channels, the display, and USB
MIDI. Only the mod-channel use benefits from real resolution, and MIDI CC is
7 bits.

So 16 bits at 500 ksps is considerable overkill, and a cheaper, simpler part at
12–16 bits and a few tens of ksps would do. The SAR-not-delta-sigma rule still
holds — the threshold that starts a note is on the latency-critical path.

Still worth keeping it external rather than using the ESP32's internal ADC,
which is noisy and nonlinear enough to be visible on a modulation output.

## What digitising buys

These are the reasons the fully-analog path was rejected, and none of them are
recoverable in hardware:

- **Curve shaping.** The previous firmware had `breath_gamma` and a `lin_to_log`
  mapping. This is the difference between a breath response that feels like an
  instrument and one that feels like a volume knob.
- **Ambient zeroing** — *for the digital copy*. The old code sampled
  `ambient_breath_reading` at startup for good reason: sensor offset and
  atmospheric pressure both drift, and note gating fires off a threshold. The
  analog CV at the jack is zeroed separately, by the panel knob, because that is
  the representation the knob can actually see (below).
- **Threshold logic.** Breath crossing a threshold is what starts a note.
- **Noise.** Filtering in software is free. Amplifying raw sensor noise across an
  entire chain to a jack is not.

Panel knobs (ADR 0006) handle *range fitting*; firmware handles *response feel*.
Different jobs, both kept.

## Sensor: MPXV4006DP

0–6 kPa, integrated signal conditioning, **0.265–4.86 V** out — see
`sensor-full-scale`, and note that the cover page's "0.2 to 4.8 V" contradicts
the transfer function printed inside the same document. Directly usable by a
SAR ADC with no instrumentation amplifier.

The old repository contradicted itself — its README said MPXV4006GP while
`src/owp/owp.ino` said MPX2010GS, which is uncompensated and unamplified at
~25 mV full scale and would have needed an instrumentation amp. That question is
moot now that parts are being bought new.

**The part is the DP, not the GP, and that is a sourcing decision rather than a
technical one.**

| | MPXV4006**GP** | MPXV4006**DP** |
|---|---|---|
| Lifecycle — **the DP cell was NXP's commitment, and the part has been ST's since 2026-02-02; see the amendment below** | **Obsolete**, distributor stock only | **Production**, supported through at least 2028 |
| Sensitivity | 766 mV/kPa | 766 mV/kPa |
| Output span — **cover-page line, refuted by the transfer function inside the same document; see `sensor-full-scale`** | 0.2–4.80 V | 0.2–4.80 V |
| Supply | 4.75–5.25 V, 10 mA | 4.75–5.25 V, 10 mA |
| Case | 1369-01, single side port | **1351-01, dual ports, same side** |

*(Amended 2026-10-03, issue #7: NXP's MEMS sensor line, the MPXV pressure
parts included, passed to STMicroelectronics on 2026-02-02, so "supported
through at least 2028" was NXP's promise and is not ST's. ST's own datasheet
and longevity status are not banked (st.com unreachable,
`datasheets/.manifest-R47-issue7-bom.csv`), and on 2026-10-03 DigiKey listed
the ST part with none in stock. The decision — DP over GP — stands; what it
bought is less than this table says. Supply now belongs to the `U-BREATH`
row, which says what to buy and where.)*

*(Amended 2026-10-03, issues #7 and #30: asked in the working chat how to
cover the thin supply, the owner chose **"Buy now + study fallback"**. The
design stays on the MPXV4006DP. Units are bought now — LCSC's three first,
then Maritex — and the MPXV7007DP (±7 kPa, the same case 1351-01) is worked
out as a ready-to-apply fallback: an offset-and-gain stage at the sensor
buffer that gives it this part's slope, and a wider `TRIM-BREATH-ZERO` range
— `hardware/interfaces/breath-sense-link/breath-sense-link.md`, *Fallback:
MPXV7007DP*. Its datasheet is banked.)*

**The transfer function is identical**, and it verifies against this ADR's own
figures: `Vout = VS × (0.1533·P + 0.053)` at VS = 5 V is 0.7665 V/kPa with
0.265 V at zero — the DP's published numbers exactly. *(This line carried
`+ 0.04` and a 0.20 V pedestal until 2026-09-21, when the banked datasheet
refuted both. The tracked figure is `sensor-full-scale`.)* Same die, same datasheet, same
ratiometric behaviour, so nothing downstream changes: the REF5050 supply
decision, the 400 mm tube, the in-amp receiver and the analog path are all
untouched.

What changes is that **the project's largest sourcing risk goes away.** The GP
had been EOL since 2021 and the standing action item was to hoard three to five
before stock disappeared. The DP needs no hoarding — buy two, as ordinary spares
for a part that gets breathed into for years.

The cost is a different footprint, and it is free because the carrier has not
been laid out. **Design for case 1351-01.**

*(Amended 2026-09-26: case 1351-01 is **surface mount** — the datasheet's
p.1 ordering table — an 8-lead gull-wing package at 2.54 mm pitch. It cannot
be socketed. It is soldered to the main board and swapped with an iron, lid
off: `hardware/interfaces/breath-sense-link/breath-sense-link.md`, "Mounting".)*

The 0–6 kPa range was well chosen in 2021 and stands. Normal wind-controller
playing sits around 0–5 kPa.

**The pressure of a hard blow is `breath-working-point`, open until E2 measures
it.** It sets the panel gain range and the ADC headroom, so it is measured, not
cited. **The test, at E2:** the player plays the real mouthpiece, tube and trap
with a digital manometer (0–10 kPa or wider) teed into the tube at `P1`, and the
instrument logs the breath reading over USB at the same time. Record (a) the
99th percentile of 20 minutes of ordinary playing and (b) the median of five
deliberate hardest blows, each against the manometer and against the sensor
reading converted with `breath-sensor-slope` — the two must agree within the
sensor's tolerance, or the tee or the zero is wrong. (b) becomes the figure's
value; (a) is the working range the panel gain is centred on. Nothing is
re-sized unless (b) exceeds the sensor's 6 kPa span.

### The reference port stays open to the cavity

**The second port is the other face of the same diaphragm, not an outlet.** The
die has one silicon diaphragm with a chamber on each side, sealed from each
other by the diaphragm itself, and the output is proportional to the difference
across it. No air passes between the ports. **The breath tube remains as closed
and dead-ended as it has always been** (see below) — nothing escapes through P2,
and none of this changes the closed-system decision.

The only difference from a gauge part is *where the reference chamber gets its
air*. A gauge vents that chamber through the package; the DP brings it out to a
port stub. Leaving the stub unconnected reproduces the gauge's behaviour exactly.

So it is left open **inside the instrument**, connected to nothing — no extra
tube, vent or plug.

**That is a dependency, not a non-decision, and it is worth stating plainly
because it was never written down while the part was a gauge:**

> **The cavity must leak.** A gauge reference is the air around the sensor. If
> the cavity were airtight, warming it 15 K would raise its pressure by ΔT/T —
> 5.1 % of 101.3 kPa, or **5.2 kPa against a 6 kPa full scale.** Eighty-six
> percent of range, from nothing but the instrument warming up.

It does leak, through eighteen unsealed switch cutouts and the seams, fast
enough that the thermal rise over 10–20 minutes never builds pressure. Two
things make that safe rather than lucky:

- **Continuous auto-zero absorbs anything slow** (ADR 0006). The zero decays
  toward the current reading whenever breath has been sub-threshold for ~2 s, so
  a partial leak presents as drift the instrument is already correcting.
- **M8's thermal soak tests it directly.** The soak already puts a thermocouple
  at the breath sensor; watching the breath zero during the same run costs
  nothing and is exactly the measurement that would catch a cavity sealing more
  than assumed.

**And it constrains one future decision: do not gasket the switch cutouts.** The
review wants moisture control inside a body breathed into for hours, and sealing
those cutouts is the obvious move. It would silently break the pressure
reference. If moisture control ever pushes that way, the reference port gets
vented to outside through its own filtered stub first — which the DP makes
possible and the GP did not.

The decision is also recoverable, which is why it is safe to take now: **M8 is
pre-bond.** If the soak shows the zero walking with temperature, the vent can
still be added with the instrument open in front of you.

**Confirm which port is P1 before layout**, from the datasheet, and verify with
a syringe at E2. This is a unidirectional 0–6 kPa part, so a reversed connection
does not read backwards — it reads zero, which is easy to mistake for a dead
sensor.

### Assembly rule: the reference port must never be blocked

"Open to the cavity" is a requirement on the build, not just an absence of
plumbing, and there is already something in the design that could violate it.

If the reference chamber gets sealed — tape, adhesive wicking in during
lamination, potting, or **the conformal coating this project specifies for the
in-body boards** (ADR 0009) — it becomes a trapped volume inside a body that
warms 10–20 K. That air gains roughly **5.2 kPa** by the same arithmetic as the
cavity case above. The output is P1 − P2, so the reading goes *negative* by
5.2 kPa, and a unidirectional part simply clips:

> **The instrument sits at 0.2 V and looks dead** — or needs implausible breath
> pressure to register anything at all. And because it tracks temperature, it
> reads correctly from cold and fails after ten minutes of playing.

That is a far more confusing failure than a drifting zero, and it is an
*assembly* mistake rather than a design one, which is the kind that actually
gets made. Three rules follow:

- **Mask both ports before coating.** The pressure port takes a tube; the
  reference port takes nothing and must stay open to air.
- **Keep adhesive away from the sensor during lamination**, and orient the part
  so neither port faces a glue line.
- **The E2 warm-up check catches it.** Run the sensor from cold through twenty
  minutes of playing and watch for output that falls rather than drifts. A
  falling output under warming is a blocked reference chamber; a drifting one is
  ordinary thermal offset that auto-zero handles.

## Sensor placement: at the bottom, with the real-time board

**Decided after review. This reverses an earlier placement whose justification
turned out to be false.**

An earlier revision put the sensor at the top on a 30 mm tube, reasoning that
*"the SPI bus already runs the full length of the body … putting the breath ADC
up there shares an existing bus."* **That is wrong.** The 74x165's QH is a
permanently driven output with no output-enable pin, so the shift register chain
and the MCP3202 cannot share MISO at all — the ADC could never have been read.
The stated reason for the short tube did not exist.

With that gone, three things push the sensor down:

- *(Amended 2026-09-26, [ADR 0017](0017-one-main-board.md): the sensor is at
  the MOUTH end, on the main board, and the buffered breath signal runs the
  board's length to the umbilical as a PCB trace. The argument below is the
  record; ADR 0017 says what replaces it.)*
  **Routing.** At the top, the analog pair must traverse the whole body through
  side channels shared with pulsed LED current. At the bottom it sits where the
  umbilical leaves, and **there is no internal analog run at all.** That deletes
  the problem rather than managing it — and the internal equivalent of the AGND
  sense-return rule, which no ADR ever wrote, stops being needed.
- **Thermal.** The display board (AMOLED + WiFi) is the hottest single item in
  the instrument and lives in the top zone. The interior rises 10–20 K over
  10–20 minutes, and this is a **gauge sensor with a temperature-dependent
  offset whose zero is captured once at cold startup.** Putting it next to the
  heat source is the worst available placement for both.

  > **Superseded (2026-09-26, [ADR 0015](0015-one-mcu-no-display.md)): there is no display board.** The hottest single
  > item is gone; the regulator and the dev board remain as heat sources. The
  > routing argument above is unaffected.
- **Serviceability.** The sensor is moisture-sensitive (below), and the
  most likely part to fail, in a body that is costly to open (ADR 0009). At the
  bottom it
  is at least near the one face that is not a key surface.

### The cost, and why it is affordable

| Tube | Delay | First resonance |
|---|---|---|
| 30 mm (old) | 0.09 ms | ~2.9 kHz |
| **400 mm (chosen)** | **1.17 ms** | **214–429 Hz** |

Breath path goes from ~1.5 ms to ~2.6 ms against a 5 ms target. The tube
displaces the transducer as the dominant term, but there is ample margin against
the 5–15 ms rise of the fastest gesture available.

**The resonance needs handling, and the model this ADR used was invalid.** An
earlier revision called it a **Helmholtz resonator** at ~320 Hz and prescribed a
trap volume to place it. A Helmholtz model requires the neck volume to be small
against the cavity, and here it is the other way round: at a 3 mm bore the
400 mm tube holds **2.83 mL**, which is larger than the ≤1 mL trap. The lumped
assumption is violated backwards.

The correct model is a **distributed pipe**: 214 Hz closed at the sensor and
open at the mouth, 429 Hz with the mouth sealed on the mouthpiece. Two things
follow, and the second is the one that changes what gets built:

- It sits **below the 500 Hz filter corner either way**, so the electrical
  filter does not help. That was already true and the old model got it right by
  luck.
- It is **independent of trap volume.** No restrictor *size* moves it. The
  previous prescription — size the trap to place the resonance — cannot work,
  and neither can tube length within any range this instrument has.

**So the intent is damping, not placement.** The PTFE restrictor stays and its
job is restated: add acoustic resistance so the pipe mode is damped wherever it
lands, rather than tuned to somewhere convenient. The same plug still doubles as
the moisture barrier, which is why it is specified as porous PTFE rather than as
an orifice.

- **Specify the trap volume at ≤1 mL**, still — but for response time and
  clearability, which is what it was always actually buying.
- **Specify the bore** (below), because until this revision the two resonance
  figures in the repository described different tubes.
- **E2 measures the damped response**, not the resonant frequency: tap the
  mouthpiece end and watch the sensor ring down. One time constant, or a
  decaying oscillation that needs a denser plug.

## Breath output is analog, sent differentially

Breath is the one channel where output steppiness reaches the ear: it modulates
continuously, usually into a VCA, so staircase ripple becomes amplitude
modulation. Pitch is static between notes and mod channels are slow, so neither
has the same problem.

**So the breath CV never gets digitised on its way to the jack.** The sensor's
buffered output is driven down the umbilical as an analog signal and scaled in
the module. Zero steps, by construction, at any rate.

### Why a Eurorack patch cable gets away with this, and what to copy

A patch cable carries single-ended CV between modules with no trouble at all,
and understanding *why* is what makes this work here.

**A module's power returns through the bus board's ground rail, not through the
patch cable.** The patch cable's ground carries only the signal current flowing
into a high-impedance input — microamps — so it develops essentially no IR drop
and acts as a pure voltage reference.

| Receiving input | Signal current | Drop across 2 m of 24 AWG |
|---|---|---|
| 100 kΩ | 50 µA | 8.4 µV |
| 1 MΩ | 5 µA | 0.8 µV |

Against a 153 µV LSB on a 10 V output, that is nothing. The patch cable works
because **its ground does exactly one job.**

### The failure mode is a shared conductor, not a cable

The umbilical breaks that condition only if one ground conductor does both jobs.
The instrument draws its power down the same cable, and that return current
through a shared ground develops a real, *moving* offset:

| Instrument draw | Offset on a shared ground |
|---|---|
| 100 mA | 16.8 mV |
| 200 mA | 33.7 mV |
| 350 mA | 58.9 mV |

It moves with display brightness, LED animation and WiFi bursts — breath CV
modulated by the light show.

### So separate the grounds and it is a patch cable again

**Give the analog signal its own return conductor that carries no power
current**, and have the module sense `BREATH` against `AGND` rather than against
its own local ground. `AGND` then sits at true instrument-ground potential at
both ends, and the error falls back to the microvolts in the table above.

This restores exactly the Eurorack condition inside the umbilical, and it means
the instrument end needs **only a buffer** — an op-amp follower, band-limited,
with a series resistor for protection. No differential line driver.

The module end must sense `BREATH` against `AGND` rather than against local
ground — that part is not optional, since sensing against local ground puts the
shared-ground offset straight back in.

**But the receiver is a true instrumentation amplifier — settled as the
INA828 (`hardware/module/breath-receive-stage/breath-receive-stage.md`) — not a difference
amplifier.** A difference amp's CMRR is set by **source-impedance
balance, not by the chip**: TI's own datasheet states that a 10 Ω mismatch
degrades the INA134 to ~74 dB, and this design's own protection resistor and
pulldown would have left roughly **19–34 dB against the 60 dB the scheme needs.**

The two requirements were also incompatible as specified: protecting the buffer
against a sustained +12 V fault on the BREATH conductor needs **≥3.3 kΩ** of
series resistance, and 3.3 kΩ unmatched leaves ~24 dB of CMRR.

**A buffered-input in-amp dissolves that conflict entirely** — gigaohm inputs
make source impedance irrelevant, so protection resistors can be 10 kΩ and
unmatched with no CMRR penalty. (Moving the buffer to a +12 V rail, below,
removes the ≥3.3 kΩ requirement at its source as well. The two fixes attack
opposite ends of the same conflict and neither depends on the other.) Two further benefits: it **absorbs the ~2.13×
scaling stage** so net part count is flat or lower, and it has **real DC offset
and drift specifications**, where the INA134 is an audio part characterised for
AC feeding what is here a DC-accurate output.

*(A third benefit used to be listed here — the `REF` pin as an injection point
for a firmware ambient-zero. That mechanism is deleted; `REF` carries a
**commissioning trimmer**, buffered, derived from the DAC rail (`dac-rail`). It must tie **hard**, or to a buffer: source impedance on an
in-amp's `REF` pin adds directly to its internal network and degrades CMRR
one-for-one, so a divider there would have been the same class of mistake as a
single-ended capacitor on one input leg.)*

**The pulldown is deleted and replaced by a common-mode bias return.** The
original rule — put it differentially across BREATH–AGND, never on one leg,
because a single-leg shunt caps CMRR near 19 dB — is correct as far as it goes,
and it was not far enough. **A purely differential element gives the in-amp's
inputs no DC path to ground at all.** Unplugged, input bias current ramps both
inputs until the amplifier saturates, so the breath jack goes to a rail rather
than to the 0 V ADR 0005 promises.

Two 1 MΩ resistors, one from each input to module analog ground, provide the
return *and* the differential path, symmetrically, without the 1–17 % signal
attenuation the 100 kΩ shunt imposed. They divert tens of nanoamps against a
~350 mA power return — about 0.2 ppm, so the sense-return rule survives in
substance. **That rule must now be read as "no *power* current", which is what
it always meant**, because as literally written it forbids the thing that makes
the receiver work.

Values, derivation and the full topology are in
the schematic (`hardware/module/breath-receive-stage/breath-receive-stage.md`, deleted by ADR 0032).

Full differential signalling was considered and is not needed: it buys about
6 dB against induced noise, which a twisted pair band-limited to 500 Hz does not
need, at the cost of a driver in the instrument.

### Impedance and bandwidth are non-problems

Drive low-impedance, receive high-impedance, standard practice. With ~200 pF of
cable and a 100 Ω source the corner sits at 8 MHz against a 160 Hz signal — six
orders of margin. Transmission-line behaviour is irrelevant at this bandwidth.

**Band-limit at both ends, around 500 Hz.** The sensor only has ~159 Hz of real
bandwidth, so a narrow channel costs nothing and rejects almost everything that
could couple in — SPI edges, LED PWM, WiFi bursts and switching-supply hash all
live far above it. A low-bandwidth analog channel is much easier to keep clean
than a wide one.

### It pays for itself on the digital link

| | Payload | SPI clock |
|---|---|---|
| Breath digital at 96 kHz + 5 channels at 2 kHz | 3.39 Mbit/s | ~6.8 MHz |
| **Breath analog, 7 channels at 4 kHz** | **0.90 Mbit/s** | **2 MHz** |

*(The 0.6 MHz this table used to give came from a 2 kHz mod rate and five
channels; ADR 0006 moved to 4 kHz and the loop refreshes seven. It did not
close. The conclusion below is unaffected — 2 MHz is still a long way from
6.8 MHz.)*

This **cancels the RS-485 escalation** in ADR 0004 and **removes the sub-10 µs
DAC settling requirement** in ADR 0006. Both of those existed only to carry a
96 kHz breath channel that no longer exists.

### The sensor runs from a precision reference, not the shared 5 V rail

**The MPXV4006DP is ratiometric by specification:**

```
Vout = VS × (0.1533 · P + 0.053)
```

*(The offset coefficient read `0.04` until 2026-09-21; it is `0.053` verbatim
from the datasheet — `sensor-full-scale`.)*

Its output is a *fraction of its own supply*. Put it on a rail that moves, and
the breath CV moves with it — and since the output path is analog end to end,
nothing downstream can correct it.

The original design fed the sensor from the same 12 V→5 V buck as both dev
boards. That rail carries AMOLED current steps, WiFi TX bursts and key-LED
transitions:

| 5 V rail excursion | Error at the breath jack |
|---|---|
| 0.4 % (a modest load step) | 21 mV |
| 1 % | 52 mV |
| 2 % | 104 mV |

For scale: the AGND common-mode path that this ADR spends several pages
resolving contributes **0.13 mV**. The ratiometric path is roughly **30 dB
worse** than the one that was analysed.

**The usual free fix does not apply here.** Normally you reference the ADC to
the same rail as the sensor, and the ratio cancels in the digital reading. That
works for a digital breath path. This one is analog to the jack by design, so
there is no division to cancel in.

**Absolute accuracy is not what matters.** Breath is zeroed at ambient and the
module's gain knob sets the span, so a rail that is 4.93 V instead of 5.00 V
calibrates out on the first breath. What does not calibrate out is *dynamic*
excursion — load steps with millisecond envelopes, which pass straight through
the 500 Hz filter as amplitude modulation correlated with whatever the display
happens to be doing.

**So the sensor gets its own supply:**

```
umbilical +12V ──[REF5050 5.000V]──[OPA2197 ½ buffer]──┬── MPXV4006DP VS
                                                       └── (10 mA available)
```

- **REF5050**, SOIC-8, 5.2–18 V in, 5.000 V out, with line regulation around
  5 ppm/V — so a full volt of movement on +12 V shifts the sensor supply by
  ~25 µV `[SBOS410O, datasheets/analog/REF5050.pdf]`.

  > **The grade is `ref5050-grade`** (`config/figures.yaml`, settled
  > 2026-09-30): the High grade, `REF5050IDR`. SBOS410O Table 4-2 p.3 makes the
  > **A** suffix the *worse* (Standard) grade, so the order code carries no A.
  > The whole reason for a separate reference is scale-factor stability, and
  > the better grade costs well under a dollar more on one part.
  >
  > The input range was **"7–18 V"**. 18 V is right; the minimum is specified as
  > **`V_OUT` + 0.2 V = 5.2 V** `[p.6]`, and 7 V was not from the datasheet.
  > Safe either way, and now sourced.
- **Buffered by half an OPA2197** running on +12 V. The reference alone can
  source 10 mA against the sensor's ~10 mA, which is inside its rating and has
  no margin; the buffer removes the question and costs nothing, because the
  other half of the package is the breath buffer itself.

### The breath buffer moves to +12 V, which dissolves the protection conflict

The buffer was an MCP6002 on the 5 V rail. It becomes **the second half of the
OPA2197**, running from +12 V.

That is partly tidiness — one part number instead of two, and the same part
number the module already uses — but the real reason is that it resolves a
conflict this ADR could not otherwise settle.

**The conflict:** a sustained +12 V fault on the BREATH conductor drives the
buffer's output back through its series resistor into the buffer's own supply
rail. Through 1 kΩ into a 5 V rail that is 6.4 mA against a ~2 mA clamp rating,
so protection needs **≥3.3 kΩ** — and 3.3 kΩ unmatched leaves only ~24 dB of
CMRR against the 60 dB the link needs. The two requirements were incompatible as
specified.

**With the buffer on +12 V there is no conflict, because there is no fault
current.** A +12 V conductor against a +12 V rail is at the rail, not above it.
The clamp never conducts, the series resistor is free to stay at the value CMRR
wants, and the worst case is the op-amp sinking a few milliamps within its
linear output range. The umbilical's highest voltage is +12 V, so this covers
the realistic fault rather than an arbitrary one.

The buffer still has to reach 0.265 V at the bottom of the sensor's range
(`sensor-full-scale`; this paragraph said 0.2 V until 2026-09-21). An
OPA2197 is rail-to-rail on a single +12 V supply and reaches within **125 mV**
of ground into a 10 kΩ load, so the requirement that drove the original
RRIO-on-5 V choice is met — but with less headroom than this page claimed.

> **⚠ The "~30 mV" was the NO-LOAD figure. 2026-09-21.** SBOS737C p.8,
> *"Voltage output swing from rail"*: **no load 5 mV typ / 25 mV max**;
> **`R_LOAD` = 10 kΩ → 95 typ / 125 max**; **`R_LOAD` = 2 kΩ → 430 typ /
> 500 max**. An unloaded op-amp is not the case this paragraph is about.
>
> **At 10 kΩ the margin is 140 mV against the 0.265 V floor** `[calc: 265 − 125]`
> **— real, but well under the 240 mV the no-load max would have implied. At
> 2 kΩ the 500 mV max EXCEEDS the floor outright.** *(This read "75 mV against
> the 0.2 V floor" until 2026-09-21. It was computed off the refuted pedestal,
> so both terms moved — `sensor-full-scale`.)* This
> buffer drives the sensor's ~10 mA excitation, i.e. an equivalent load far
> heavier than 2 kΩ at 5 V, so **the swing figure that applies here is not
> obviously any of the three tabulated rows.** The conclusion is probably still
> safe, because the buffer sits at 5.000 V and not near either rail in normal
> operation — but the *argument as written* rests on a number measured under
> conditions this circuit never sees. **Re-argue it against the load, or drop
> the claim and justify the floor another way.**

**The ADC stays on 3.3 V.** The obvious follow-on — move the ADC to the buffered
5.000 V rail too, so the digital reading becomes ratiometric — is wrong here.
The MCP3202 takes its reference from VDD, so a 5 V VDD also means 5 V logic on
DOUT into an ESP32-S3 pin that is not 5 V tolerant. That trades an analog
divider for a level shifter. The 0.6× divider below stays.

### The ADC does not go away

The sensor's buffered output splits two ways:

- **To the umbilical buffer** — full scale, 0.265–4.86 V, for the CV output.
- **To the SAR ADC** — for breath threshold and note gating, as a modulation
  source for the mod channels, for the display, and for USB MIDI.

**The ADC branch needs attenuating.** The sensor reaches `sensor-full-scale`
while the ADC
runs on 3.3 V, so that branch takes a divided copy — roughly 0.6× — to land
inside the converter's input range. The umbilical branch stays full scale.
Divide *after* the buffer, not before, so the divider does not load the sensor.

**Size the upper divider resistor at ≥10 kΩ.** On a cold start the 5 V rail
comes up before the real-time board's 3.3 V regulator, so for a few milliseconds
the divider drives the ADC input above its own supply and current flows through
the ESD clamp. A low-impedance divider puts ~2.5 mA into that diode, at or over
the family-typical ±2 mA limit, on **every power-up**.

**And put a 47 nF cap at the ADC input pin.** This is the highest-value passive
in the breath path and it does three jobs at once:

- **Anti-aliasing, which is otherwise absent.** The *signal* is band-limited by
  the sensor to ~159 Hz. The *noise* is not — the buffer has ~1 MHz of bandwidth
  and passes switching ripple, SPI crosstalk and WS2815 data at 800 kHz. A buck
  running at 500 kHz sampled at 4 kHz folds to DC; at 498 kHz it folds to
  **2 kHz**, and at 496.1 kHz to **100 Hz — directly into the breath band**,
  indistinguishable from playing. Worse, the alias frequency *moves* with the
  converter's load-dependent switching frequency, so it is a wandering tone
  rather than a fixed one. 47 nF gives a ~564 Hz corner and **58 dB at
  500 kHz**.
- **It is the charge reservoir for the MCP3202's sample capacitor**, which fixes
  the source-impedance problem that the ≥10 kΩ divider above would otherwise
  create.
- Together with the divider it settles well inside the 250 µs loop period.

So curve shaping, thresholds and ambient zeroing still exist in firmware; they
just no longer sit in the path to the breath jack.

### What the analog path gives up, and what replaces it

**Curve shaping on the breath output.** Genuinely lost — `breath_gamma` cannot
apply to a signal firmware never touches. In a modular context this is arguably
correct: sending raw breath and shaping it with the rack's own tools is the
idiom, and the panel gain and offset knobs (ADR 0006) are exactly the Pulp
Logic model. Shaping still applies to the digital copy driving mod channels and
MIDI.

**Ambient zeroing — one authority per representation.** There are two breath
signals, not one: the **analog CV at the jack**, and the **digital copy** the
ADC sees inside the instrument. Each gets exactly one zero authority, and each
authority can measure the thing it corrects.

| Representation | Zero authority | Can it see what it corrects? |
|---|---|---|
| **Analog CV at the jack** | The module's panel **offset knob** | Yes — the player's ear, and a meter at commissioning |
| **Digital copy** | Firmware, from the ADC reading | Yes — that *is* the ADC reading |

Firmware seeds the digital zero from an ADC capture at power-on, exactly as the
2021 code did, and then keeps tracking it (ADR 0006). The analog path is not
touched by firmware at all: the in-amp's `REF` pin carries a trimmer set once at
commissioning, and the panel OFFSET knob is the performance control
(`hardware/module/breath-receive-stage/breath-receive-stage.md`).

**That trimmer is referenced to the DAC rail (`dac-rail`), deliberately, and not
to the DAC's `VREFOUT`.** `VREFOUT` is the DAC8568's internal reference, which
is *disabled at power-on until firmware writes an enable* — deriving the breath
zero from it would make the analog breath path depend on a DAC register, which
is exactly what this section says it does not. The DAC rail is up whenever
+12 V is.

**An earlier revision drove `REF` from DAC channel 6** and called it "digital
control of an analog signal path, for the cost of one already-paid-for channel."
The channel was paid for; the control was not. Firmware reads the ADC *before*
the umbilical and was injecting *after* it, so it could null its own copy
perfectly while the jack sat at a standing offset — **correcting a signal it
cannot measure, and reporting success about a different one.** It also put two
offset authorities in series on the same channel, which this design calls a
split-brain failure everywhere else (ADR 0006).

What the injection was actually buying: the MPXV4006DP's offset drifts roughly
0.5 mV/K, so a 20 K interior rise moves the jack about **23 mV out of 10 V —
0.23 %**, well under any note-gating threshold. That is a quarter-turn of a knob
you will probably never touch, and it was being paid for with a DAC channel, an
op-amp half, a word in every loop pass, and an unverifiable correction.

*(A further defect in the old text, kept because it is instructive: it said
"analog summing stage" in one place and "REF pin" 174 lines away — two mutually
exclusive injection points in the ADR that owned the decision, and a review
built a showstopper on one of the readings. Neither is the answer now.)*

### Parts

A precision op-amp differential driver and receiver pair is sufficient at this
bandwidth — no audio-specialty part is required, though THAT1606/THAT1200 or
DRV134/INA1650 are drop-in options if convenient. What matters is the receiver's
CMRR and low offset drift, since this feeds a 0–10 V output.

## The closed tube is correct, and why

A design review raised this as a likely error, on good evidence: no commercial
wind controller uses a sealed pneumatic path. The Akai EWI plugs its sensor tube
and drills a side hole, then runs a second tube dangling free for restricted
airflow. The Yamaha WX has a drain hole with swappable plugs that set blowing
resistance. Against a full occlusion an adult produces 15–20 kPa, and the
reviewer concluded the player could not exhale through the instrument at all.

**The premise was wrong, because the exhale path is not the instrument.** The
player vents through the corners of the mouth, around the mouthpiece — which is
also what makes **circular breathing** possible. Air leaves continuously; it just
never enters the sensor tube.

So the tube to the sensor stays **completely closed**, and this is a deliberate
choice rather than an oversight:

- Embouchure controls pressure directly, with no bleed orifice in series to
  blunt it
- Nothing to clog, tune, or get wrong as a manufacturing tolerance
- No flow through the sensor branch at all, which is the property the
  condensation handling below depends on

**Recorded so it is not re-raised.** The commercial designs solve a problem this
playing technique does not have.

Two consequences that do *not* follow from the bleed question and remain open:
the moisture handling below, and the tube resonance model.

## The analog ground star point, defined

Several rules in this ADR refer to bonding `AGND` to "the instrument's analog
ground star point". A review pointed out that **no such point was defined
anywhere**, so the rules referenced an object that did not exist.

It exists now, and moving the sensor to the bottom is what made it trivial:

> **The star point is the analog ground pour on the bottom cluster board, at the
> sensor and reference, immediately adjacent to the umbilical connector.**
> *(Amended 2026-09-26, ADR 0017: the board is the main board, and the sensor
> is at its mouth end, far from `J-UMB` at its tail; where `AGND_SENSE` is
> taken — at the star or at the connector — is open for M4 layout,
> `hardware/interfaces/breath-sense-link/breath-sense-link.md`.)*

Everything analog in the instrument — the sensor, the REF5050, both halves of
the OPA2197, the ADC divider — sits on that one board within a few centimetres
of each other and of the connector *(since ADR 0017: sensor, reference and buffer at the main board's mouth end, `J-UMB` at its tail — see the amendment above)*. `AGND` leaves the board straight into the
umbilical.

**The same problem used to exist inside the body and was never addressed.** With
the sensor at the top and the connector at the bottom, the analog pair had to
traverse ~400 mm of interior alongside LED power and an 800 kHz data line — the
identical problem this ADR argues at length about over the 2 m umbilical, with
none of the same care applied to it. The sensor move deleted that run rather
than solving it, which is the better outcome and was not the reason the move was
made.

**What replaced it is a 400 mm pneumatic run**, whose failure modes are delay
and condensation rather than common-mode noise, and both of those are handled
above.

### The ambient-zero injection point, which no longer exists

A review finding proposed doing the zero subtraction *in the instrument*, and it
was declined on the grounds that **the instrument has no DAC** — the ESP32-S3
dropped the original's DACs and ADR 0013 puts the only DAC at the module.

That reasoning was sound and the conclusion it defended has since been deleted
anyway. **There is no ambient-zero injection at either end.** Firmware zeroes
the digital copy, which needs no converter because it is already a number; the
analog path is zeroed by the panel knob. The finding, the rebuttal and the
mechanism all went away together.

The claim that let the finding through is worth correcting explicitly, because
it appears in ADR 0004: the instrument is **not** "purely digital with no analog
signal path". It carries the sensor, a precision reference, two op-amp stages
and the analog drive. It is where most of the project's analog risk lives.

## The mouthpiece

A review found that the mouthpiece **did not exist anywhere in the design** — the
word appears only as a reference point ("from the mouthpiece", 40 mm of length
budget, the reason the cable exits at the far end), while ROADMAP E2's acceptance
test requires one. It is the part the player's mouth touches and it had no part
number, no dimension and no decision.

**It is deliberately the simplest thing that works.**

- **No bite or lip sensor.** Settled early and unchanged. There is no embouchure
  axis and none is wanted.
- **A raw tube end is acceptable**, so the mouthpiece is not a precondition for
  playing — E2 and E5 can proceed on a bare tube.
- **A small nib at the end** is the expected final form: a lip locator and a
  mechanical stop, so the tube cannot slide and the lips have something to
  register against without looking.
- **The player vents around the corners of the mouth**, which is what makes
  circular breathing work on a dead-ended tube. That is a *constraint on the
  outside diameter*: it must be narrow enough that sealing the centre still
  leaves the corners open. A tube the lips cannot get around defeats the whole
  breathing technique.
- **Removable and cleanable**, for the obvious reason, on a 400 mm tube that runs
  to a sealed body.

### It also settles the tube bore, which nothing else did

The bore is specified nowhere in this ADR, and two things depend on it: the
acoustics below, and whether the lips can vent around it.

**Specify the bore at the mouthpiece end and let the tube follow it.** The
acoustic analysis says the bore moves the tube's first resonance by 20–40 Hz and
never changes the verdict, so **the bore is a mouth-fit decision, not an acoustic
one** — which is the useful way round. Settle it at E2 by playing a bare tube in
two or three sizes and choosing the one the corners of the mouth clear
comfortably.

## Condensation, in proportion

**This is a closed, dead-ended system** — the tube terminates at the sensor and
no air flows through it. Pressure transmits without bulk flow.

An earlier revision of this ADR called saliva reaching the sensor a certainty
and the most likely thing to ruin the instrument. That was overstated: it
assumed a flow path carrying droplets along, which a sealed dead-end does not
have. What actually happens is **condensation forming slowly on the tube walls**
as warm breath meets cooler surfaces.

Still worth handling, cheaply:

- A **small dead-volume trap at the sensor end** catches what does accumulate.
  Low cost, no downside, and it works regardless of where the sensor sits.
- Make it **clearable without disassembly**. Not a drain plumbed through the
  body — just access.
- Short tubes accumulate less, which Option A gives for free.

Not a stack-level design problem, and not a reason to choose one sensor position
over another.

### But the vapour problem is underestimated in *kind*, not just in degree

The section above is about liquid. The datasheet's objection is not:

- NXP qualifies this sensor family on **dry air** and states it is **"NOT
  compatible with water or water vapors"**.
- The **gel die coat swells when wet**, which shows up as unreliable readings
  rather than as a dead part.
- Exhaled breath is **~100 % RH**, and at 6 kPa the air in the tube compresses
  about 6 % — so every note pumps a little saturated air toward the die.

A dead-volume trap catches liquid and does nothing about vapour, and **vapour
cannot be eliminated from a closed tube that is breathed into.** So the honest
handling is three partial measures rather than one fix:

- **A porous hydrophobic PTFE plug at the sensor port.** It blocks liquid water
  and it is *the same part as the Helmholtz restrictor above* — one component
  doing both jobs, which is why the restrictor should be specified as a PTFE
  plug rather than a drilled orifice.
- **The restrictor limits the pumping itself**, since the ~6 % volume exchange
  per note has to pass through it.
- *(Amended 2026-09-26: the sensor is surface mount, so "socketed" is out;
  it is soldered down and replaceable with an iron — breath-sense-link,
  "Mounting". The spare and the clearable trap stand.)*
- **Treat the sensor as a wear part.** It is replaceable with an iron (`hardware/interfaces/breath-sense-link/`, Mounting),
  and the trap is clearable without disassembly. **Buy two** — ordinary spares
  for a part that gets breathed into for years.

That last one is the real mitigation. The first two slow the mechanism down; only
spares make it survivable.

This used to be urgent. An earlier revision specified the MPXV4006**GP**, EOL
since 2021 and available only from remaining distributor stock, and said to buy
three to five immediately against the part disappearing entirely. **The DP is in
production**, so the spares are now just spares.
*(Amended 2026-10-03: no longer quite. The part changed owner to ST on
2026-02-02 and distributor stock is thin — buy both spares when the board is
ordered; the `U-BREATH` row carries the stock and the route.)*


## Amendment, 2026-10-04 — breath's band-limit is 1.5 kHz, then a panel toggle (#32)

**The owner, in the working chat, 2026-10-04:** *"Let's go ahead and just put
the filter to 1.5 khz"*. Their reasons, as they gave them (paraphrased, not
quoted): the instrument must track fast breath gestures — growl and
flutter-tongue; they already play this sensor (MPXV4006DP) on a previous
instrument and it responds well; and they read the datasheet's 1.0 ms response
as a full-scale figure, where their gestures are 20–30 % modulations, so the
sensor is faster than that for what they play. Asked then where the filter is
and whether it could be switchable, they chose the selector *"Panel 3-way
toggle"* and the modes *"500 Hz / 1.5 kHz / wide"*, wide at about 10 kHz and
keeping the RF and switching-hash filtering ahead of the in-amp. They added a
second panel LED whose brightness follows the breath CV, on the other side of
the power toggle from the power LED.

**This supersedes "band-limit at both ends, around 500 Hz"** (*Impedance and
bandwidth are non-problems*, above) and its "~159 Hz of real bandwidth":

- **The module's filter is the toggle's.** One fixed capacitor across the pair
  sets WIDE; an analog switch beside the in-amp adds one capacitor for 1.5 kHz
  and a second for 500 Hz. The values, and why the common-mode capacitors had
  to shrink for the wide modes to exist at all, are
  `hardware/interfaces/breath-sense-link/breath-sense-link.md`,
  *Component values*; the circuit is
  `hardware/module/breath-receive-stage/breath-receive-stage.md`,
  *The bandwidth toggle*. There is still no capacitor at the instrument end.
- **The jack's RC no longer band-limits** (15.9 kHz, ADR 0006's table).
- **The instrument's copy is fixed at the 1.5 kHz setting**: `C-AA-ADC` gives
  1.47 kHz, and the sample rate stays 4 kHz — a second conversion per pass does
  not fit `loop-budget` at its serialised end, and what folds is bounded
  (`hardware/carrier/breath-adc/breath-adc.md`, *The sample rate stays 4 kHz*).
  This ADR's "47 nF gives a ~564 Hz corner and 58 dB at 500 kHz" (*The ADC does
  not go away*) is superseded by that page: the pole is now 37 dB down at
  500 kHz `[calc: 20 log(500k/1474)]`.

**On the owner's small-signal point, what the datasheets say.** The
MPXV4006DP's own sheet states no response time at all `[ds MPXV4006DP.pdf
pp.1–22, Table 1]`. The 1.0 ms is the family's, from the MPXV7007DP sheet:
*"Response Time is defined as the time for the incremental change in the
output to go from 10% to 90% of its final value when subjected to a specified
step change in pressure"* `[ds MPXV7007DP.pdf p.2, Note 7]` — and the step is
not specified. If the response were linear (one pole), its 10–90 % time would
be the same for a 20 % step as for a full-scale one, and a smaller modulation
would not be faster; it is faster only if the 1.0 ms is set by a large-signal
limit inside the part, which neither sheet says. The owner's playing
experience is the stronger evidence here, and **E2 measures it**: a small
step (20–30 % of span) and a full-scale one, the sensor's output scoped.
Either way the electronics no longer stand between them: taking the 1.0 ms as
one pole (τ = 455 µs, 350 Hz) `[calc]`, a 150 Hz growl lost 1.58 dB and about
1.09 ms of phase delay through the old chain (the sensor and two ~470 Hz poles)
and now loses 1.12 / 0.77 / 0.73 dB and 0.75 / 0.54 / 0.46 ms at 500 Hz /
1.5 kHz / WIDE, against the sensor's own 0.73 dB and 0.43 ms; a 25 Hz
flutter is under 0.05 dB in every case, its delay 0.79 / 0.57 / 0.48 ms
against 1.13 ms before `[calc, linear model; the sensor term is the
datasheet's figure, not a measurement]`.

**What a wider channel lets in, and where each is answered:**

- **The tube's pipe modes.** The 214 Hz and 429 Hz modes (*Breath tube*,
  above) were already inside the old band; their odd harmonics near 640 Hz,
  1.07 kHz and 1.5 kHz now pass at 1.5 kHz and WIDE. The PTFE restrictor's
  damping is what removes them, so **E2's ring-down test now decides more**.
- **Common mode on the umbilical**, held to the link's 58.5 dB requirement over
  each mode's own band (`breath-link-cmrr`, and the per-mode results in
  `hardware/module/breath-receive-stage/sim/README.md`).
- **Noise at the jack**, which grows with the band (`breath-jack-noise`).
- **The LED row's 2–4 kHz PWM and the SPI frames**, held end to end at the
  jack by `hardware/interfaces/system/sim` in the 500 Hz mode, against the
  jack's own noise in that mode, and recorded in WIDE (`led-pwm-wide`,
  `burst-wide`).

### The owner's three answers, 2026-10-04 (#32)

The simulations left three results failing their bars, and the third's fix
raised a fourth question. Each was put to the owner in the working chat with
its options; no bar was moved to make a result pass.

1. **WIDE's CMRR.** Offered *"Keep wide at ~10 kHz and only require the target
   up to ~7 kHz. No parts change."*, the owner chose **"Keep 10 kHz, accept"**.
   So the link's 58.5 dB requirement **in WIDE runs from DC to 7 kHz** — where
   the worst tolerance corner first crosses 58.5 dB (7.40 kHz), rounded down.
   This is a requirement the owner changed, not a bar moved to pass: above
   7 kHz, to WIDE's ~10 kHz corner, the CMRR is a recorded figure (about 56 dB
   at 10 kHz at the worst corner), not a pass. The 500 Hz and 1.5 kHz modes
   keep their whole bands. Assertion and numbers:
   `hardware/module/breath-receive-stage/sim/` (`cmrr-wide`).
2. **`PWR_GND` through the TVS diodes.** Offered *"The end-to-end simulation
   holds the output jack within limits in the 500 Hz mode. In wide mode it's
   about 4× better with a lower-capacitance diode, so take that too if wide
   stays at 10 kHz."*, the owner chose **"Accept (Recommended)"**. WIDE stays
   at 10 kHz, so `D-TVS-BREATH` goes from the PESD12VS1UA (160 pF) to the
   **PESD12VL1BA** (19 pF typ, 12 V standoff, bidirectional, the same SOD-323)
   `[ds NEXPERIA-PESDXL1BA-SER.pdf p.5]`. The −60 dB bound now applies **inside
   each mode's band**; the out-of-band peak (~70 kHz–1 MHz) is a recorded
   figure. Numbers: `hardware/interfaces/breath-sense-link/sim/`.
3. **The LED row's PWM at the jack.** Offered splitting `R-BREATH-OFFNEG` into
   2 × 47.5 kΩ with 1 µF to `AGND` between them, the owner chose **"Add RC
   filter (Recommended)"**: `R-BREATH-OFFNEG-A`, `-B` and `C-BREATH-OFFNEG`,
   6.7 Hz on the offset's −12 V leg (`breath-output-stage.md`, *Why −12 V is
   acceptable here*). It raises the jack's rest level by 16 mV, which
   `POT-OFFSET` trims.
4. **The drift that filter brings when the LED row changes.** With the leg
   filtered at 6.7 Hz, a step in the −12 V rail's mean (the row lighting, or
   its pattern changing) reaches the breath jack as a slow ramp over about
   0.1 s instead of at once: in the system sim, 0.72 mV nominal and 1.58 mV at
   the worst corner inside the 8 ms after the row lights, against 0.05 mV p-p
   of PWM ripple. Offered *"1.6 mV slow step only when the LED pattern
   changes; far below anything audible or musically meaningful. Record it as
   a known figure and keep the ripple-only measure."*, the owner chose
   **"Accept, record it (Recommended)"**. So the drift is a **recorded
   figure, not a pass**, and the system sim asserts the ripple
   (`breath_ripple_mv`) against its unchanged bars
   (`hardware/interfaces/system/sim/`, `led-pwm` and `led-pattern`).

## Amendment, 2026-10-04 — the inlet: a flush metal barb at the mouth cap (#36)

*Supersedes, in **The mouthpiece** above, where the mouthpiece is and what the
body offers it; and, in **The cost, and why it is affordable**, the 400 mm tube
as the path the breath travels. What those sections say about venting at the
corners of the mouth and about the bore being a mouth-fit decision now applies
to the player's own mouthpiece and tube, not to anything on the body.*

**The owner, in the working chat and issue #36, 2026-10-04,** in order:

1. *"currently we just have a pass-through for the tube out the top of the
   controller. I think I'd rather have some kind of bulkhead connection with a
   short tube from bulkhead to the air sensor and then that little nub on the
   outside then would be like a replaceable thing"* (issue #36).
2. On the options study's luer-lock recommendation: *"Luer lock I think is
   good, but I want metal, preferably black"*.
3. *"Our mouth will not touch the nub. We're going to attach another tube that
   goes to something else"*.
4. On the metal luer bulkheads, which stood 20–35 mm proud of the oak:
   *"These all look way too long. I was thinking more of maybe just a Barb or
   something at the top"*.
5. On the external tube's length: *"Don't worry about the length and the sound
   does not get attenuated like this being the filter like you could totally
   speak into a tube and have full audio quality go through the tube sound
   pressure that's silly"*.
6. Offered the short-barb options, the owner chose **"B2: 1/8" barb
   (Recommended)"**.

**What is built** (`config/body.yaml` `inlet`, each figure with its source;
`mechanical/README.md`, *The breath inlet*):

- **On today's axis**, the mouth cap's centre, where the pass-through was. The
  plain hole is gone; the cap is drilled `inlet.tap_drill_d` and tapped M8×1.25.
- **An E-Z LOK 550-1032 brass insert** (10-32 inside, M8×1.25 outside), bedded
  in epoxy flush with the cap's outer face. It is longer than the cap is
  thick, so it stands into the cavity toward `U-BREATH`;
  `mechanical/drc.echo` *"breath inlet insert clear of U-BREATH"* holds it.
- **A Clippard 12842 #10-32 male flush fitting to 1/8" barb**, screwed into the
  insert from outside by hand with thread sealant, as Clippard specifies. It is
  the only part outside the oak, `inlet.barb_a` proud, held under the owner's
  target by *"breath inlet barb proud of the oak"*. **Finished black** (BOM
  `INLET-BARB`): black nickel, black chrome or PVD, the bore masked; not a
  selenium cold-blackener. It unscrews to be replaced.
- **A second 12842 from inside** takes the internal tube (`inlet.tube_*`) to
  the trap.
- **The trap moves onto the inlet's axis**, straight behind the inner barb,
  instead of in `routing.tube_lane`. That leaves the trap reachable through the
  inlet with the external tube off. A syringe of dry air or a pipe cleaner
  gets in without opening the body: *"clearable without disassembly"*
  (*Condensation, in proportion*, above). **It costs one thing**, recorded as a
  note and not hidden: on the axis the trap stands over the row's mouth-end
  LED (ADR 0028) and shades part of its cone (`mechanical/drc.echo`
  *"breath trap over the LED row"*). That is the owner's to weigh at M4.
- **The tube from the trap to `P1`** wants a 3/32" ID tube to grip `P1`'s barb
  (`routing.tube_od`'s source; BOM `TUBE`); the 1/8" ID inlet tube is loose on
  it.

**The mouthpiece is the player's now.** `MECH-MOUTH` is whatever is on the far
end of the external tube. Nothing on the body is a lip contact, and the
venting-at-the-corners constraint governs that mouthpiece, not the barb.

**The external tube is the player's too, and its length is not a design
figure** (the owner's words, 5 above). The delay and the pipe modes above move
with it; `docs/reference/latency-budget.md` books the path inside the body and
leaves the external tube as its own term. **E2 measures the real path.**

**Considered and set aside** (the study, with its datasheets banked in
`datasheets/.manifest-R54-issue36-bulkhead.csv`, `-R55-` and `-R56-`): luer-lock
bulkheads, both the Nordson plastic and the Industrial Specialties 316 /
nickel-brass. The owner's *"way too long"* covers them, and no native-black
metal female-luer bulkhead exists. Also barbed and push-to-connect bulkhead
unions, which were bulkier and two of which reached `U-BREATH`. A
black-anodized aluminium 10-32 or M5 barb does not exist either, so the black
comes from finishing the brass.

## Amendment, 2026-10-05 — no trap: one clear tube from the inlet to the sensor (#36)

**The owner, in the working chat, 2026-10-05:** *"I think we should remove it
from the inside and it's okay to kind of have a longer tube that loops around I
think. Also it's not a diffusion risk because it'll be clear"*.

**What changes:**

- **The dead-volume trap is gone from the instrument.** There is no trap, no
  `routing.trap_*` and no *"breath trap over the LED row"* note. This
  supersedes the trap in *Condensation, in proportion* ("a small dead-volume
  trap at the sensor end", "clearable without disassembly"), the "≤1 mL" in
  *The cost, and why it is affordable*, and the trap and inner-tube bullets of
  the amendment of 2026-10-04 above.
- **One clear silicone tube** (`routing.tube_*`, BOM `TUBE`) runs from the
  inlet's inner barb to `P1`. The inner barb is now a Clippard 12843 at 3/32"
  (`inlet.inner_barb_*`, BOM `INLET-BARB-IN`), so one tube grips both it and
  `P1`'s barb.
- **The route.** The tube leaves along the inlet's axis, makes an S toward the
  near side and turns back onto `P1` in one U. It is longer than the shortest
  path, as the owner allows. Its only constraint is kinking: it bends at
  `routing.tube_bend_r` and no tighter (`mechanical/drc.echo` *"breath tube
  bends no tighter than routing.tube_bend_r"*, which also prints its length).
- **It crosses the LED row.** The owner's reason it may: the tube is clear,
  so it does not shade the row.

**Why the trap can go.** The sensor sees pressure, not flow (*The closed tube
is correct, and why*). The tube is dead-ended at the diaphragm, so no air is
carried into it, and the inline run gathers only the little that condenses
on its own walls. The vapour argument in *But the vapour problem is
underestimated in kind* never depended on the trap: a trap catches liquid and
does nothing about vapour. The PTFE plug and spare sensors stand as written.
Any moisture handling the player wants is outside the instrument, on the
external tube between the inlet and the mouthpiece.

## Amendment, 2026-12-21 — superseded for the module by ADR 0032

The owner had the module designed again on 2026-12-21 ("discard the entire
previous PCB layout and decisions, except the front panel"). For the module,
[ADR 0032](0032-the-module-designed-again.md) supersedes this record's receive end — the in-amp with gain, the trimmer
that nulled the pedestal, and the panel toggle and breath LED of the
*Amendment, 2026-10-04* (#32). The owner's card of 2026-12-21 keeps the
panel as drawn: the three bandwidths are chosen by a switch on the board,
and there is no breath LED. **What stands:** the sensor, its excitation, the
differential pair and the sense-only analog return, the instrument-side
series resistors and clamps, and the link's common-mode requirement with
the band the owner set for the widest setting. Values and part names above
that describe the old receiver are the record of that design; the live ones
are on `hardware/module/breath-receive` and `hardware/module/breath-shape`.
