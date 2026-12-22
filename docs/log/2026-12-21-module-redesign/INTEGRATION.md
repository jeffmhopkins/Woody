# Integration log — the module designed again (#61, ADR 0032)

What the integration pass did to make the corpus describe one module, the
choices it made where the hand-offs left one, what it found wrong, and what
is still red. Written 2026-12-21/22. Nothing here was committed by this pass.

Provenance: `[repo]` read in the tree, `[test]` a command run here with its
result, `[calc]` arithmetic shown, `[hand-off]` a claim taken from a hand-off
in this directory and checked where it says so.

## 1. What was done

| Area | Change |
|---|---|
| Old circuits | `git rm -r` of `hardware/module/{breath-output-stage, breath-receive-stage, breath-response-shaper, dac8568, digital-and-supervision, link-supervision, mod-channels, panel-led, pitch-stage, power-entry, umbilical-load-switch}` |
| Old boards | `git rm -r` of `hardware/boards/{module-main, module-jack, module-iso}`; their 82 render rows removed from `hardware/SHEETS.csv` |
| `hardware/nets.yaml` | Old module nets removed; the new module's boundary nets added (`P12`, `N12`, `3V3`, `SCLK_B`, `MOSI_B`, `CS_B`, `ISO_FEED`, `ISO_RTN`, the DAC's outputs, the breath nodes); `AGND_INST` cites `ground-tie` |
| BOM | `tools/merge-bom.py` ORDER/NO_PARTS for the ten new fragments; `hardware/module/bom.csv` gains `J-LINK` and `J-CV` goes to six; `hardware/unplaced.csv` gets `PCB-MODULE-CV`, `PCB-MODULE-PWR` and the standoff rows, loses the three old boards and `U-TVS-MODULE`; interface fragments lose `R-SPI-PULL`, `R-CS-PULL-MOD`, `R-SER-BREATH` (their successors are `module/spi-receive`'s and `module/breath-receive`'s rows) |
| `config/figures.yaml` | 18 ids deleted, 8 re-valued in place, 26 added (list in §3) |
| Interfaces | `spi-link.md` and `breath-sense-link.md` rewritten around the new module ends; their `circuit.yaml`, `notes.md`, `bom.csv` notes; four sim suites retired (§4) |
| Instrument power-entry sim | Rebuilt against `module/instrument-supply` and the fuse; start runs retired (§4) |
| Controller pages | Wording re-pointed only, no value: `carrier.md`, `power-entry-instrument.md`, `breath-adc.md`, `led-strip-drive.md`, `midi-out.md`, `service-uart.md`, their `circuit.yaml`/`bom.csv` notes, three `cluster/*/notes.md` links |
| Controller sheets | Label property `Figure` `dig-gnd-topology` → `ground-tie` (71 fields on five sheets), one `Note` on `U-TVS-SPI`, two TVS `Note`s; re-exported and re-rendered; `main-board` netlist unchanged, ERC 0/0, `pcb.py check` 0 errors, fab re-rendered (date lines only) |
| `tools/kicad.py` | `THROUGH = {"J-LINK": ("module-cv", "module-power")}`; `UMBILICAL_ENDS` names `module-power` |
| Datasheets | 18 documents banked, fragment `datasheets/.manifest-R64-module-redesign.csv` (18 OK, 4 BLOCKED, 2 cross-references) |
| ADRs | `0032-the-module-designed-again.md` (Accepted); dated `## Amendment, 2026-12-21` and a Status sentence on 0003, 0004, 0005, 0006, 0023, 0024, 0027, 0030; eight links to deleted pages turned into plain paths; two superseded values marked on their own lines (0006, 0027); index regenerated |
| Reference pages | `latency-budget.md` (loop budget, breath and pitch tables), `tooling.md` (Coverage, "simulated where", `kicad.py check` list, module-board section header), `pcb-pipeline.md` (status paragraph) |
| Prose | `hardware/module/module.md` rewritten (two boards, `J-LINK` allocation); `panel/panel.md`; `hardware/README.md`; `hardware/interfaces/README.md`; `ROADMAP.md` rows E6–E12 and five test rows; `firmware/README.md` (statelessness, breath zero, calibration, SPI2 contract) |
| Module pages | `pitch-out` and `breath-shape` re-netlisted for their own duals (§2); `cv-supply.md` budget and rail numbers; `rail-entry/budget.py` banked beside its page; `[ds]` cites renamed to banked file names |

## 2. Decisions taken where a hand-off left a choice

1. **`J-LINK` is a board-level row** in `hardware/module/bom.csv`, status
   `open` (lead style), and its allocation's home is
   `hardware/module/module.md`. No BOM rows for mounting holes.
2. **`U-PITCH` and `U-BR-OUT` are OPA2192IDR, each netlisted as one whole
   8-pin package** (sections A and B, both supply pins), with their own
   decouplers `C-DEC-PITCH-P/N` and `C-DEC-BO-P/N`; `C-DEC-100N` is 12. The
   sims keep TI's OPAx197 model for them and say so.
3. **`pitch-cents-budget` is 0.63 cents linear / 0.44 RSS** `[calc on
   pitch-out.md]`: the hand-off's 0.71 / 0.45 was the OPA4197 section's
   offset and drift; the OPA2192's are smaller.
4. **`dig-gnd-topology` is replaced by `ground-tie`**, including on the
   controller's sheets (a label property, not a connection).
5. **Sims retired, not ported**: `interfaces/spi-link/sim`,
   `interfaces/breath-sense-link/sim` and its `fallback-mpxv7007/sim`,
   `interfaces/system/sim`, and `carrier/power-entry-instrument/sim`'s start
   runs. Each modelled the old module's end. Coverage moved to
   `module/spi-receive/sim`, `module/breath-receive/sim`,
   `module/umbilical-switch/sim`. What is in no deck now is ADR 0032 *Open*
   8–10: the whole-system deck, the fallback sensor, the TVS-mismatch and
   ADC-input noise measures, `Q-INRUSH`'s peak power and the buck's
   fallback voltage in a start.
6. **The instrument deck models the fuse as a resistance `r_fuse`**, because
   `R-ILIM` in the new module is a programming resistor, not a series one.
7. **`led-pwm-pitch` is removed**: its owner was the whole-system deck.
8. **Figure values carry no refdes** where the register-vs-BOM check would
   read one as a part (it compares numbers in the value to the part string).
9. **`hardware/boards/main-board/layout.yaml` is unchanged.** One comment in
   it still says the trace width is "bounded by the module's LT1641
   worst-case trip". Re-wording it made sixteen controller photographs
   stale (the file is a CAD input), so the edit was reverted. Fix it with the
   next controller render build; the width it derives is unaffected.

## 3. Figures

Deleted: `inamp-full-scale`, `breath-zero-ref`, `dac-rail`, `module-own-draw`,
`mod-reference`, `pitch-compensation`, `loadswitch-timer`,
`loadswitch-gate-cap`, `loadswitch-fb-divider`, `dig-gnd-topology`,
`pitch-mult-overshoot`, `cs-fall-reentry`, `spi-pair-crosstalk`,
`shaper-exp-gain`, `breath-chain-curve-clip`, `led-pwm-pitch`,
`diode-split-rationale`, `ferrite-bias-impedance`.

Re-valued (old spellings grepped first and moved to `forbidden`):
`pitch-cents-budget`, `mod-jack-range`, `breath-link-cmrr`,
`breath-jack-noise`, `hotplug-iso-ocp`, `led-pwm-rail-ripple`, `loop-budget`,
`instrument-input-z-margin`, and `cv-board-current` (§5.4).

New: `rack-draw`, `module-rail-window`, `converter-input`, `iso-supply`,
`toggle-function`, `fuse-reset-time`, `umbilical-fuse-limit`,
`umbilical-fuse-ramp`, `umbilical-fuse-uvlo`, `ground-tie`,
`panel-led-current`, `spi-receive-margin`, `spi-frame-contract`, `avdd-rail`,
`cv-board-current`, `dac-channel-map`, `pitch-transfer`,
`pitch-cap-load-limit`, `mod-transfer`, `breath-link-gain`,
`breath-zero-margin`, `breath-bw-corners`, `breath-gain-range`,
`breath-squarer-error`, `breath-jack-range`, `breath-chain-bw`.

`loop-budget` `[calc]`: six DAC frames × (24 + 1) bit times at 2 MHz = 75 µs;
ADC 26.7 µs; chain 32 µs; 9 µs per polled transaction. Concurrent
7 × 9 + 75 + 26.7 = 164.7 µs; serialised 8 × 9 + 75 + 26.7 + 32 = 205.7 µs.

## 4. Simulations

`[test]` `python3 tools/sim.py run <dir>`, one at a time:

| Suite | Runs / assertions / failed |
|---|---|
| `module/cv-supply` | 15 / 7 / 0 |
| `module/pitch-out` | 256 / 52 / 0 |
| `module/mod-out` | 106 / 35 / 0 |
| `module/dac` | 17 / 5 / 0 |
| `module/rail-entry` | 33 / 8 / 0 |
| `module/instrument-supply` | 251 / 28 / 0 |
| `module/umbilical-switch` | 119 / 25 / 0 |
| `module/spi-receive` | 2363 / 75 / 0 |
| `module/breath-shape` | 695 / 117 / 0 |
| `carrier/power-entry-instrument` | 347 / 41 / 0 |
| `carrier/breath-excitation-reference` | 249 / 22 / 0 |
| `carrier/led-strip-drive` | 9 / 3 / 0 |
| `carrier/midi-out` | 357 / 20 / 0 |

The last three, `module/spi-receive` and `module/breath-shape` were re-run
only because a netlist they hash was re-exported or a note in it changed;
their measures did not move (the `results.yaml` diffs are hash lines).
`python3 tools/sim.py check`: `PASS - 19 sim dir(s), 0 problem(s)` `[test]`.
`module/breath-receive` was not touched and not re-run.

## 5. Found wrong, and what was done

1. **`breath-shape/netlist.yaml` gave 5 % for resistors the BOM buys at
   1 %.** Netlist corrected to the bought parts.
2. **Breath BOM part strings failed `check-netlist`** (value not leading the
   string). Reordered.
3. **`cv-supply`'s sim did not reach the lowest P12 `rail-entry` delivers.**
   Range widened to `module-rail-window`'s lowest; it still passes, and the
   page's "10.1 V" became the measured 10.0 V.
4. **`cv-supply.md`'s budget table summed its N12A worst column ten short**:
   the rows give 82 mA, the total and `cv-board-current` said 72 `[calc:
   15.2 + 4.4 + 1.0 + 11 + 40 + 10 = 81.6]`. Both corrected; the sims'
   83 mA already bounded the right number.
5. **The power pages cited datasheets and a script under `/tmp`.** Cites
   renamed to the banked files; `budget.py` copied beside `rail-entry.md`
   and re-run: it reproduces the page's table `[test]`.
6. **`instrument-input-z-margin`'s nominal moved one count** (the module end
   of its deck changed). Re-valued from the run.
7. **A crossover lead may put the module's +12 V on the instrument's
   `CS_MOD` pin** `[hand-off, power]`. Not resolved here: written as OPEN on
   `interfaces/spi-link`, *The wrong lead*, naming what decides it (the
   NE8FAV's contact numbering against the drawing, then the owner). No
   controller value changed.
8. **ADR 0032 linked a file name ADR 0023 does not have.** Fixed.
9. **A `D-RESP` BLOCKED row** in an earlier wave's manifest fragment names a
   part the module no longer has. Left: another wave's fragment is a record.

## 6. For the sheet engineer — per-sheet change list

The ten module netlists are hand-written and are the parity target for
`tools/sch.py build` / `tools/kicad.py export`. Against the hand-offs' parts
tables, the netlists now differ in these ways; build from the netlists.

| Sheet | What differs from the hand-off |
|---|---|
| `module/pitch-out` | `U-PITCH` is a whole OPA2192IDR (LCSC C110074), SOIC-8, sections A and B on this sheet, V+ and V− pins netlisted; `C-DEC-PITCH-P`, `C-DEC-PITCH-N` (of `C-DEC-100N`) at its supply pins. No section of a shared quad |
| `module/breath-shape` | `U-BR-OUT` likewise, with `C-DEC-BO-P`, `C-DEC-BO-N`; `U-QC` stays an OPA4197IDR and is this sheet's alone; every resistor's tolerance is the bought 1 % |
| `module/mod-out` | `U-QB` is an OPA4197IDR, this sheet's alone |
| `module/breath-receive` | `SW-BW` needs a custom footprint and its pin order is unverified (ADR 0032 *Open* 7) |
| `module/instrument-supply` | `U-ISO`'s footprint is custom (ADR 0032 *Open* 4) |
| all ten | Boundary nets and their peers are `hardware/nets.yaml`'s; `Figure` properties cite the ids in §3; `J-LINK` is placed once per board, pin k to pin k (`tools/kicad.py` `THROUGH`) |

Controller and interface sheets, text only: the verbatim blocks headed
"FROM THE HAND-WRITTEN NETLIST THIS SHEET REPLACES" on
`carrier/carrier.kicad_sch`, `carrier/power-entry-instrument`,
`interfaces/spi-link` and `interfaces/breath-sense-link` still name
`dig-gnd-topology`, `AGND_MOD`, `module/digital-and-supervision`,
`module/breath-receive-stage` and the DAC8568. They are drawn text, not
fields; nothing reads them. Re-word when those sheets are next opened.

The interface sheets still place `J-UMB-MOD` (spi-link) as the module's
etherCON for the pin-map check; the board that draws it is `module-power`.

## 7. Checks at hand-over

`[test]`, 2026-12-22, on the working tree:

| Command | Result |
|---|---|
| `tools/merge-bom.py --check` | 255 rows from 27 fragments, 0 problems |
| `tools/check-netlist.py --strict` | 23 circuits, 0 problems |
| `tools/sim.py check` | PASS, 19 sim dirs |
| `tools/sim_coverage.py` | PASS, 28 circuits and boards |
| `tools/verify-datasheets.py` | 425 verified, 65 blocked or not fetched, 0 problems |
| `tools/audit-notes.py --regrown` | 0 rows |
| `tools/adr-index.py` | index current |
| `tools/check-staleness.py` | FAIL on the *cad* class only (class 3 below) |
| `tools/kicad.py check` | FAIL, 1 problem (class 2 below) |

What this pass cannot clear:

1. **KiCad sheets** — nothing is red for want of them: the ten circuits have
   no sheet yet, and `check-netlist.py --strict` accepts their hand-written
   netlists.
2. **New boards** — `kicad.py check`: `through: J-LINK joins module-cv and
   module-power, but there is no board module-cv`.
3. **Module CAD rebuild** — `check-staleness.py`, *cad* class: the
   `module-photo-*` and `module-clash` lines, `clash` (a
   `config/clearance.yaml` change not made here), and eight `fab-pdf-*`
   lines, stale because `hardware/bom.csv` changed.

## 8. CAD names the pages rely on

`config/module.yaml`: `panel_standoff.at`, `panel_standoff.stock_l`,
`panel_standoff.stud_head_d`, `m3.head_*`, `knob.d`, `knob.h`, `led.hole_d`,
`art.text.*`. `mechanical/module/drc.echo` rules, by name: *panel standoff
length (derived), faced from stock*; *panel stud in its spacer*; *panel
studs: sheet and edge distance (PEM)*; the knobs' budget.
`mechanical/module/export/panel.dxf`, `mechanical/module/art/panel-art.pdf`.
`hardware/unplaced.csv`'s `MECH-STANDOFF-MOD` row is `open`, decided by the
module CAD: how many, where, and their length.
