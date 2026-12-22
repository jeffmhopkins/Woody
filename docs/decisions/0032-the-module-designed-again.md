# 0032 — The module is designed again: two boards, one ground, no trimmers

**Status:** Accepted, 2026-12-21. Decided by the owner, in the working chat.
Tracked in #61. It supersedes, **for the module only**, the module circuits
of [ADR 0004](0004-cv-interface-module.md), the channel allocation of
[ADR 0006](0006-cv-channel-allocation.md), the board split of
[ADR 0023](0023-module-ethercon-and-two-boards.md) (points 2 and 3), the board-stack
points and the trimmer amendment of
[ADR 0024](0024-module-panel-layout-and-stack.md), the converter and filter
of [ADR 0027](0027-isolated-instrument-supply.md), the module-side load
switch of [ADR 0005](0005-power-architecture.md), and the 2026-10-04
amendments of [ADR 0003](0003-breath-sensing-path.md) and ADR 0004 that put
the breath bandwidth toggle and a breath LED on the panel; each carries a
dated note pointing here. The circuits are designed, simulated and
netlisted; their KiCad sheets, the two boards and the module CAD follow in
the same issue.

## Context

By December 2026 the module was three boards: a main board, a jack board
soldered to it through a header (ADR 0023), and an isolated-supply board on
standoffs behind (ADR 0024, ADR 0027). It had four trimmers, three net ties
between four ground nets, a level shifter and a Schmitt stage on two
different 5 V rails, a hot-swap controller with a discrete FET, a sense
resistor and a timer, and a converter that had gone end of life. Each of
those was a reasonable answer to the review finding that produced it. The
sum was a design nobody would draw from a clean sheet.

The owner, 2026-12-21:

> *"I want you to basically discard the entire previous PCB layout and
> decisions, except the front panel. And let's go ahead and do the whole
> module design"*

> *"I want to make sure that we're also free to design how many boards we're
> using and all that. Like I'm asking you to be going hard on optimization
> and design decision too"*

One question was put to the owner the same day, on a decision card: *"Keep
the panel exactly as drawn, or add October's breath bandwidth toggle and
breath LED?"* The owner chose **"Keep panel, switch on the board"**: the
panel is untouched; the breath bandwidth is chosen among 500 Hz, 1.5 kHz and
wide by a small switch on the board's edge, set with the module out of the
rack; and there is no breath LED.

### What is kept

- **The panel.** ADR 0024's panel-face points — the positions of the six
  jacks, three pots, the toggle, the LED and the etherCON, and the studs —
  and all of [ADR 0026](0026-module-panel-graphics.md). `config/module.yaml`'s
  panel, layout and art leaves are not changed by this ADR.
- **The controller's end of the umbilical.** Every part and value on the
  instrument's boards, the conductor map (`umbilical-pinmap`), the series
  resistors (`spi-series-r`) and the instrument's own pull-up on `CS_MOD`.
- **ADR 0027's requirement**: the instrument's supply current must not
  return through the rack's ground. The supply stays isolated and drawn
  rail to rail; the part and its filter change (point 5).
- **The owner's standing choices**: the 16-pin Eurorack header with its
  +5 V pins unused (2026-09-30); metal standoffs; module depth is not a
  rule; and calibration is done with the module out of the rack.

## Decision

1. **Two boards, split by job.** The panel's parts force two planes: the
   jacks and pots seat a board at one depth behind the panel and the
   etherCON seats one at another, so two is the floor, and it is also the
   ceiling. **`module-cv`** (`PCB-MODULE-CV`, four layers) carries the six
   jacks, the three pots and every signal circuit: the DAC, the references,
   pitch, the mods, the whole breath chain and its local supplies. An
   output is born beside its jack and nothing analog crosses a connector on
   its way out. **`module-power`** (`PCB-MODULE-PWR`, four layers) carries
   the etherCON, the Eurorack header, the rail entry, the isolated supply
   and its filter, the fuse and the SPI receiver: everything that switches
   or carries the cable. There is no third board.

2. **One header joins them: `J-LINK`**, 2 × 6 at 2.54 mm, soldered through
   both boards. It carries the buffered SPI, the 3V3, the two analog rails,
   the breath pair and ground; the allocation is on
   [`module.md`](../../hardware/module/module.md). It was allowed one
   re-ordering by the layout; the placement study used it on 2026-12-22, and
   the allocation is frozen.

3. **One ground.** Both boards have one net, `GND`, on one solid plane
   each, partitioned by placement and not by net ties. The only second
   return is the isolated supply's, `ISO_RTN`, which meets `GND` at exactly
   one place: `ground-tie`. The instrument ties the same two conductors at
   its own end (ADR 0018), so the tie mirrors it and carries no DC
   `[sim]` (`module/instrument-supply/sim`, `ground-shift`).

4. **No trimmers.** Pitch is calibrated in firmware at two points; the
   breath zero is a DAC output that firmware sets from the instrument's own
   reading of the resting sensor (`breath-zero-margin`); the DAC's rail is
   set by 0.1 % resistors (`avdd-rail`). What the pitch stage holds without
   adjustment is `pitch-cents-budget`.

5. **The instrument's supply is a Traco THL 15-2412WI**, with the THN
   15-2412WI as a second source on the same pads: `iso-supply`. Its input
   is drawn from both rack rails through its own PTC and diode, a
   common-mode choke and a damped differential filter (`converter-input`;
   `module/instrument-supply`). What the module takes from the rack in each
   state is `rack-draw`; what the LED row's PWM leaves on the rack's rails
   is `led-pwm-rail-ripple`.

6. **The umbilical's +12 V is switched and limited by an electronic fuse**,
   a TPS26600, in place of the hot-swap controller, FET, sense resistor and
   timer: `umbilical-fuse-limit`, `umbilical-fuse-ramp`,
   `umbilical-fuse-uvlo`. It latches off into a short or a rollover lead,
   and a hot-plug stays under its limit (`hotplug-iso-ocp`).

7. **The panel toggle switches the converter, not the fuse**:
   `toggle-function`. Off, the module draws standby current only and makes
   no switching noise. A latched fuse is reset by the toggle, after the
   output has bled down: `fuse-reset-time`. The panel LED is lit while the
   fuse delivers (`panel-led-current`).

8. **SPI is received by one Schmitt buffer on the module's own 3V3**, an
   SN74LVC3G17 behind an RC on each line, with a pull at the connector and
   an ESD array. Every edge and the coupled glitch in the shared pair clear
   its thresholds with the two grounds apart: `spi-receive-margin`. What
   firmware must hold at the pads is `spi-frame-contract`.

9. **The DAC is a DAC80508**: sixteen bits, eight outputs, its own 2.5 V
   reference, 24-bit frames. The outputs are allocated by
   `dac-channel-map`. One output is the mods' offset, held at midscale, so
   that the mod jacks are at 0 V in every power-on state of the DAC
   (`module/dac`).

10. **Pitch** is one precision dual op-amp and one matched resistor pair:
    `pitch-transfer`, stable into the capacitance of `pitch-cap-load-limit`.
    **The four mods** are inverting stages about the DAC's offset channel:
    `mod-transfer`, `mod-jack-range`.

11. **Breath is received at unity gain and shaped on the CV board.** The
    receive network and in-amp are `module/breath-receive`
    (`breath-link-gain`, `breath-bw-corners`, `breath-link-cmrr`); the gain,
    the response curve, the offset and the output are `module/breath-shape`
    (`breath-gain-range`, `breath-squarer-error`, `breath-jack-range`,
    `breath-chain-bw`, `breath-jack-noise`). The link's requirement, 58.5 dB
    of common-mode rejection from DC to the top of the selected band, with
    the widest setting's band taken to 7 kHz (owner, 2026-10-04), is carried
    over unchanged from ADR 0003.

12. **The breath bandwidth switch is on the board**, a three-position slide
    switch on the CV board's rear face (`SW-BW`), per the owner's card. It
    replaces the panel toggle and the analog switch of the 2026-10-04
    amendments. There is no breath LED.

13. **No IC is shared between circuits.** Each circuit's page, BOM fragment
    and netlist own whole packages. The pitch stage and the breath output
    each have their own dual (an OPA2192); the mods and the breath shaper
    each have their own quad.

14. **Both boards are laid out by script, by hand**
    ([ADR 0030](0030-boards-laid-out-by-hand.md)), and the placement of each
    is shown to the owner before any copper is drawn.

## Options considered

- **Keep the three boards and repair them.** Rejected by the owner's
  instruction; and the third board existed only because the converter did
  not fit the main board's plane, which a 1 × 1 inch part removes.
- **One board.** Not possible: the jacks and the etherCON seat at different
  depths behind the panel.
- **A split by signal type** (analog board, digital board). Rejected for a
  split by job: the DAC and its outputs belong beside the jacks, and the
  only digital signals that cross the header are three buffered lines.
- **Separate analog and digital grounds joined by net ties**, as before.
  Rejected: with the instrument's supply isolated, nothing on the module
  returns a large current through a signal ground, and three ties between
  four nets were a layout hazard the isolation had already made
  unnecessary.
- **The fuse's shutdown pin on the toggle.** Rejected for the converter's
  Remote pin: an idling converter draws more and switches all the time. The
  cost is the reset wait of point 7. The shutdown wiring is recorded on
  `module/umbilical-switch` as the fallback.
- **The mods' offset from the buffered reference.** Rejected: in the DAC's
  reference-alarm state, which it passes through at every power-on, that
  puts all four mod jacks near +10 V `[sim]` (`module/dac/sim`).
- **A panel toggle and LED for breath** (the 2026-10-04 amendments).
  Declined by the owner's card.

## Consequences

- **Removed:** the third board, its header and its standoffs; the LT1641,
  its FET, sense resistor and timer; the LT3042; the 74AHCT125 and the
  74AHCT14; the LT5400; the INA828 and the TMUX6112; four trimmers; three
  net ties and two ground islands; the RECOM RPA20; the DAC8568.
- **Firmware's contract changes** (`firmware/README.md`, *What the hardware
  requires*): 24-bit frames; a start-up sequence and a once-a-second
  refresh of the registers the DAC holds, because the link is one-way; the
  mods' offset channel held at midscale; mod codes inverted; the breath
  zero written at power-on; two-point pitch calibration constants. The loop
  is shorter for it: `loop-budget`.
- **The pitch jack is not at 0 V before the first DAC write.** The DAC
  resets to midscale, which the pitch stage maps to a note above 0 V, and it
  passes through the alarm state on the way (`module/dac`,
  `module/pitch-out`). Owner-visible, and accepted with this ADR unless the
  first board shows otherwise.
- **The old module's simulations are retired with it**, and three suites
  outside the module that modelled it: the SPI link's
  (`interfaces/spi-link/sim`), the breath link's and the fallback sensor's
  (`interfaces/breath-sense-link/sim`, `fallback-mpxv7007/sim`), and the
  whole-system deck (`interfaces/system/sim`). The instrument's power-entry
  suite keeps its damping, PWM and 5 V OR runs against the new module end
  and loses its start runs to `module/umbilical-switch/sim`.
  `docs/reference/tooling.md`, *Coverage*, says what covers what now.
- **Nothing on the instrument changes.** Wording on the instrument's pages,
  BOM notes and sheet fields that named a deleted module page, part or
  figure was re-pointed; no value moved. One figure owned on the
  instrument's side moved by one count in its nominal because the module
  end of its deck changed: `instrument-input-z-margin`.

## Open, and what decides each

1. **The KiCad sheets of the ten module circuits, the two boards and the
   module CAD** — #61. Until they exist `tools/kicad.py check` reports the
   missing boards and the module CAD's outputs are stale.
2. **A crossover lead may put the module's +12 V on the instrument's
   `CS_MOD`** (`interfaces/spi-link`, *The wrong lead*). Decided first by
   reading the NE8FAV's contact numbering against its banked drawing; then,
   if confirmed, by the owner, on the instrument's end. Nothing on the
   instrument has been changed for it.
3. **The widest breath setting at its 10 kHz corner is under the 58.5 dB
   requirement at the worst corner** (`breath-link-cmrr`); it holds across
   the 7 kHz band the owner set. As before, the owner's call if the band is
   to be widened.
4. **The THL 15-2412WI is not stocked at LCSC**, and its footprint is
   unverified against a part. Decided at ordering; the THN is the fallback.
5. **`U-ISO`, `U-FUSE`, the DAC, the LDO and the in-amp are behavioural
   models.** ADI's AD8226 model could not be fetched (a BLOCKED row in the
   datasheet manifest). Decided by the first board: E6 and E11.
6. **The squarer's diodes are a fitted model.** Decided by measuring the
   curve at three points on the first board (`module/breath-shape`, *Open*).
7. **`SW-BW`'s pin order** is unverified against the part: its drawing
   numbers no terminal. The part is the vertical SS-13D07VG4 since
   2026-12-22 (the right-angle one first chosen would have put its knob past
   the panel's edge), on its own footprint in `hardware/lib`. Decided on the
   part, before the CV board is laid out (`module/breath-receive`, *Open*).
8. **A whole-system deck** (instrument to jacks) on the new circuits. The
   retired one owned what the LED row's PWM puts on the pitch jack at a
   receiving module; `module/instrument-supply/sim` shows the mechanism
   only. Decided by rebuilding the deck; until then no figure states it.
9. **The fallback sensor (MPXV7007DP)** has not been re-run against
   `module/breath-receive`; and nothing simulates the breath link's two ESD
   diodes as separate, mismatched parts (the receive suite folds them into
   its cable capacitance), nor the noise at the instrument's `ADC_IN`.
   Decided by a suite for each, or by E11.
10. **Two measures the instrument's start runs made are made nowhere now**:
    whether the buck's input falls back after it starts, and `Q-INRUSH`'s
    peak dissipation. And the instrument's input is modelled in two decks
    that should be one file. Decided by adding the measures to
    `module/umbilical-switch/sim`.
11. **A soft overload does not latch the fuse**, and **a slow LED pattern is
    not filtered from the rack's rails** (`module/umbilical-switch`,
    `module/instrument-supply`, *Open*). Recorded; firmware ramps large
    brightness steps.
12. **`umbilical-current` and `led-row-current` are still blocked on E6.**
