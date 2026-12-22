# PCB pipeline — schematic to a board you can route

**Status: Superseded as a pipeline — read it for its reasoning, not its
steps.** ADR 0019 made the KiCad sheets the source (2026-09-27), and boards are
laid out by `tools/pcb.py` (`docs/reference/tooling.md` §4); the `module.py`
script and the `pcb/module/` project this page describes were never built.
**And the module it was written about is not the module now** (ADR 0032,
2026-12-21): every module circuit, part, net and tracked figure this page
names below — its ground star, its load switch, its DAC, its sims — is the
previous design's, deleted with it and resolvable only in git. The live
module is `hardware/module/module.md`, its boards `module-cv` and
`module-power`, its simulations the Coverage table in
`docs/reference/tooling.md` §5. What still holds is the reasoning: why the
netlist precursors bite, why simulations are ranked, and the routing
hazards as arguments.

**Originally:** Proposed 2026-09-21, rewritten after a 13-agent review
(`docs/review/2026-09-21-pcb-pipeline-review/`). Not run as written. **The
main board's first layout (2026-09-30) went another way**, and what it found
bears on the argument below: `tools/pcb.py` (`kind: main`, `docs/reference/tooling.md`
§4) lays what an autorouter cannot represent itself - the analog island and its
one tie, each plane pin's own via, the breath pair side by side - locks it, and
routes the digital remainder itself (2026-10-01: its own A* with layer
directions and rip-up, after Freerouting would not keep a layer to a direction;
`hardware/boards/main-board/README.md`). The star
ground is not the autorouter's, so the objection below to autorouting the star
does not reach that split of the work.

**The handoff is routing.** Everything up to a placed, grouped, rules-configured
board is headless and re-runnable. You route it in KiCad. Everything after —
verification, gerbers, drill, the order package — is headless again.

That is not a compromise. Three cold reviewers reached it independently, and
one brought the number: against Freerouting's own benchmark, filtered to boards
like this one, it returns a fully routed board 36 % of the time and a
routed-*and*-clearance-clean one **19 %**. It also has no star ground, no
matched-pair support and no per-net via control — upstream's own documentation
says the only way to get a star ground is hand-route-and-lock, and calls that
fragile. There is no representation in the tool for this board's design thesis.

## What dropping the autorouter removes

Everything in this list was a real defect found by the review, and none of it
exists any more:

- Java 25 vs the installed 21; `--router.job_timeout` colon-format traps;
  `timeout` destroying the `.ses`; exit code 0 not meaning routed
- The Specctra round trip: arcs flattened to chords, `.kicad_dru` never
  exported, an `smd_smd` clearance deliberately 4× looser than DRC checks
- **Unlocked pre-existing tracks freezing**, so run *n* only fills gaps left by
  run *n−1* — the stage was never re-runnable
- A smoke test for locked tracks that passes either way and proves nothing
- Non-determinism from a 1000 ms wall-clock cutoff inside the routing hot path
- The router ploughing through the `AGND` star because rule areas were created
  after the autoroute

## The stack

| Tool | Job | Status |
|---|---|---|
| **SKiDL** 2.3.0 | Circuit as Python → netlist, ERC | Verified: works with **no KiCad installed**, parses KiCad 9 libraries, ad-hoc parts need no library |
| **kinet2pcb** 1.1.4 + **hierplace** 1.1.0 | Netlist → placed `.kicad_pcb`, **grouped by design hierarchy** | Verified downloadable. This is the "everything in there and placed" step |
| **ngspice** 42 | Analog verification | Stock Ubuntu archive, no allowlist change |
| **KiCad 9** | Interactive routing, and `pcbnew` for outline/classes/zones | Needs `*.kicad.org` **and** `api.launchpad.net` allowlisted |
| **KiBot** 1.9.1 | DRC/ERC preflights, fab output, the zip | Replaces hand-rolled `kicad-cli`, which the review found nobody's commands would even parse |

**Dropped:** Freerouting (above) and `kiutils` — abandoned since 2024, and named
for a job SKiDL's own `generate_schematic()` already does.

**Do not use PySpice.** 1.5 fails against ngspice 42: it treats every
non-`Warning:` stderr line as fatal and ngspice prints a solver banner to
stderr on every run. Use raw netlists plus `subprocess`. TI macromodels also
need `set ngbehavior=psa` in `.spiceinit` — inside `.control` is too late.

---

## Precursors that bite at the netlist, not the board

Only the ones that corrupt something no later stage can catch.

**1. Reconcile net names across all 23 circuit pages first** — twelve of them
on the module. (This said "the six pages" until 2026-09-21; Phase B split the
six module pages into twelve circuit directories plus the board-crossing
blocks, and each new page names nets of its own.) **Five collisions are known,
each a name that denotes two different physical nets — and `AGND` denotes
three.** All five are now **qualified in the `## Interfaces` tables**, which
is the transcription source; the ASCII drawings still carry the bare names, so
each table row names the drawing's spelling beside the qualified one.

| Name | Means | And also means | Qualified as |
|---|---|---|---|
| `AGND` | the umbilical sense conductor | the module analog return — **and the instrument's own star, a third net, because `R1b` sits between the first two** | `AGND_SENSE` / `AGND_MOD` / `AGND_INST` |
| `BREATH` | the in-amp input | the output jack | `BREATH_SENSE` / `BREATH_OUT` |
| `SCLK` | the umbilical conductor from the MCU | **the 74AHCT125's OUTPUT, on the same page's own table** | `SCLK` / `SCLK_DAC` |
| `OE` | the module's `74AHCT125` output enable, tied to `GND` (`hardware/module/digital-and-supervision/digital-and-supervision.md`) | the carrier's LED-buffer output enable, tied low (`hardware/carrier/led-strip-drive/led-strip-drive.md`) | `OE_MOD` / `OE_INST` |
| `CS` | the umbilical SPI chip select, `J-MCU` IO34 → `J-UMB` pin 7 → the DAC (`hardware/interfaces/spi-link/spi-link.md`) | the MCP3202's board-local chip select, IO39, which never leaves the carrier (`hardware/carrier/breath-adc/breath-adc.md`) | `CS_MOD` / `CS_ADC` |

**Three cold reviewers found the first two independently**; `OE` and `CS` came
out of the pre-merge wave, and `SCLK` out of the fix for it.

**`SCLK` is the sharpest of the five**, because both of its nets are on
**one page's own table** — the umbilical conductor arriving, and the buffer
output leaving. Merging them shorts a buffer across itself. It was also drawn
that way: the pulls above and below the 74AHCT125 both carried the labels
`SCLK↓ MOSI↓ CS↑` until 2026-09-21. A transcription taking names off the drawings shorts
the breath in-amp input to the breath output jack — and every downstream check
passes, because the merge happened before anything could see it. `CS` is the
worse of the two new ones: **both of its nets are on the carrier**, so it does
not even need the umbilical to collide, and `carrier.md` already draws the host
as "SPI2 + 2×CS".

**2. One `rails.py`, and `Net.fetch` only.** `Net("+12V")` *constructs*. Two
modules naming the same rail give `+12V` and `+12V1`, electrically separate,
reported as two warnings among hundreds. Seven rails, and now one SKiDL module
per circuit page rather than six in total. Assert no net name ends in a digit.

**3. Explicit `ref=` and `tag=` on every part.** Auto-refdes are positional, so
inserting one resistor renumbers everything after it — and KiCad matches by
reference, so a re-import silently misassigns downstream footprints.

**4. ERC does not fail the build.** SKiDL exits 0 with errors and writes the
netlist anyway. Check `erc_logger.error.count` explicitly.

**5. `U-TVS-SPI` is SOT-23-**5**, not -6.** The 4-channel SP0504BAHT has five
pins, so this is a **netlist** change, not just a footprint. `SP0505BAHTG` is
the genuine -6 with a fifth channel if the footprint matters more than the
channel count.

**6. `ref5050-grade` is settled** (2026-09-30): the High grade, `REF5050IDR`,
same package and pinout. Nothing for this row blocks precursor 1 any more.

## The ground questions that must be decided in one sitting

Each is "which ground does this attach to", each is invisible to
`check-staleness.py` because it is semantic. **Both module questions closed
2026-09-30**, when the owner took the module's main board to four layers:

- **`dig-gnd-topology`** — settled: one star at the power header, `DIG_GND` a
  layer-2 plane, `AGND_MOD` its own layer-2 region, `PWR_GND` on layer 4
  (`config/figures.yaml`; `power-entry.md`, *Grounding*).
- **The LT5400's exposed pad** — to `AGND_MOD`, carried on the sheet as the
  part's pin 9 (`pitch-stage.md`). (This plan's `AGND` with no zone is the
  instrument's in-amp input, a different net.)
- ~~`cref-out-node`~~ — **settled** (`config/figures.yaml`), and it is an
  instrument part on the four-layer main board, so it no longer belongs here.

A pad told to find "a quiet AC ground" on a board that has not settled where
its grounds meet is a decision deferred twice, not once.

---

## Stages

### 1. Netlist — headless, re-runnable

`pcb/src/module/*.py`, **one SKiDL module per circuit directory — twelve of
them under `hardware/module/`, not the six pages this said before Phase B** —
and `module.py` importing all twelve. ERC, then emit `module.net`. Pass
`track_abs_path=False` or the generating script's absolute path lands in the
netlist and two clones differ.

> **A page-by-page netlist is not the whole board, and `hardware/unplaced.csv`
> is the measure of the gap.** A row lives with the circuit whose page derives
> it; a row nobody has drawn lives in `unplaced.csv`, so anything transcribed
> from the pages alone omits exactly those rows. **`wc -l
> hardware/unplaced.csv` is the count**, as `hardware/README.md` says; before
> emitting `module.net`, grep it for module-board refdes — each hit is a part
> the netlist will be missing. Most of the file is the instrument's mechanical
> and controller rows plus the board blanks, which no netlist wants.
>
> `D-CLAMP-BREATH` was the shape of the problem. It **was drawn** — twice, in
> the ASCII figures on `hardware/module/breath-receive-stage/breath-receive-stage.md`,
> as *"BAV99 to ±12 V, both legs"* — and its row sat in `unplaced.csv`,
> because **the drawing never wrote the refdes**. Nothing joined the picture
> to the BOM row, so nothing could notice. Drawn, named and placed are three
> different tests, and only the circuit's `bom.csv` fragment answers the
> third. (It is placed now, and `tools/check-netlist.py` reads every
> `[REFDES value]` drawing label against the netlist, so that shape is caught.)
>
> *This warning used to carry a dated table of row and unit counts and a list
> of module rows still unplaced. Both moved under it every time a row was
> placed — the table was already wrong by 2026-09-27 — so the count is the
> command above, not a number here. History is in git.*

### 2. Simulate — headless, runs today

Independent of everything else; `ngspice` needs no allowlist change. Ranked by
what the claim costs if wrong. **All five have run** (2026-09-30), and so
have the rows after them, the next ranking down; each in its
circuit's `sim/` with its own README, under `tools/sim.py` (`tooling.md` §5);
what each found is in the register, not here:

| Sim | Where | Result |
|---|---|---|
| **Breath-link CMRR** with the INA828 | `module/breath-receive-stage/sim` | `breath-link-cmrr`. Clears 58.5 dB at mains on the worst corner, not to the 500 Hz edge of the breath channel, which is the requirement's band (DC–500 Hz, `breath-sense-link.md`): the assertion fails there, for the owner; without `R1b` the worst corner is below it |
| **`R-ISO-REF` stability** | `carrier/breath-excitation-reference/sim` | `riso-ref-phase-margin`, TI's Figure 56 reproduced alongside. No longer blocked: `cref-out-node` settled the load. **10 µF added at `VS` rings** although the margin barely moves |
| **Pitch transient into a passive mult** | `module/pitch-stage/sim` | `pitch-mult-overshoot`. **The AC sweep is structurally blind to it**: the phase margin is the same at every load |
| **Power-on / reset transient** | `module/power-entry/sim` | **`D3` is netlisted backwards** and the −12 V rail never arrives; with it reversed, `DAC_AVDD` keeps `dac-rail`'s floor and the pitch jack stays at 0 V |
| **Behavioural LT1641** | `module/umbilical-load-switch/sim` | Starts at every datasheet corner, cold and hot-plug; with `FB` unconnected it latches off, as the page says |
| **SPI over the umbilical** | `interfaces/spi-link/sim` | `cs-fall-reentry`, `spi-pair-crosstalk`. **`CS_MOD`'s falling edge re-enters the band; `SCLK` couples into `MOSI` at the DAC's sampling edge.** Both for E11 and the owner |
| **Mod channels** | `module/mod-channels/sim` | Law to 0.1 mV, no clip, no overshoot into any mult (`C-FILT-MOD` is outside the loop); the jack reads 1 % low into 100 kΩ |
| **Breath output stage** | `module/breath-output-stage/sim` | The offset table to 1 mV; 95.6° at every load; the −12 V rail reaches the jack at the page's 4.1 mV |
| **Response shaper** | `module/breath-response-shaper/sim` | `shaper-exp-gain`: the curve is weaker than its table, because the pot loads the `V_in/2` divider |
| **Breath ADC** | `carrier/breath-adc/sim` | 1.47 kHz, 47 dB, τ 108 µs as the page says (since #32); `adc-sample-kickback`, a gain term; 8 and 16 kHz sampling as what-ifs |
| **Instrument power entry** | `carrier/power-entry-instrument/sim` | `instrument-input-z-margin`; starts cold, hot and re-plugged. **A hot-plug keeps `U-ISO` under its over-current threshold** (`hotplug-iso-ocp`) behind `Q-INRUSH`; a replug within tens of milliseconds does not: E6 |
| **LED data** | `carrier/led-strip-drive/sim` | A third slower edge than the page's, still a small fraction of `T0H` |

> **The CMRR row's stated reason was refuted and the ranking survives on a
> different one.** It read *"unretrofittable inside a bonded body"*. ADR 0009
> retired the bonded body — it came apart on six fasteners, then by cutting its silicone (ADR 0025), and since ADR 0031 by lifting its lid off magnets — and `R1b`, the
> part the 60.2 dB term is entirely a statement about, is on the carrier inside
> that body. So it *is* retrofittable, and the argument that put this sim first
> is gone. It stayed first on weaker grounds: the thinnest claimed margin in
> the corpus, and the only derivation that crosses the umbilical.
>
> **This note used to say "the sim costs nothing, because the macromodel is
> already banked". It was not.** No SPICE model was in `datasheets/` until
> 2026-09-29, when the INA828, OPA2197, REF5050 and LM317L models were banked
> (fragment R29, with the LT1641, 1N5817 and DAC8568 recorded `BLOCKED`).
> Corrected 2026-09-30.

Not worth running: Monte Carlo on the pitch budget. The dispute is over *what
the terms are*, not their spread, and the two largest belong to a part with no
model.

**A simulated phase margin is a screen with a ±10° bar**, not a spec — TI's own
macromodel runs optimistic against TI's own tabulated figures. Results land in
`config/figures.yaml`; `.LIB` files get banked in `datasheets/` with SHA-256
like every other document.

**Two numbers to check any EMC or stability work against**, both corrected since
the corpus was written: the OPA2197's `Zo` is **375 Ω**, not the 75.8 Ω that was
back-solved — every pole derived from it moves ~5× the *wrong* way. And `FB-IN`
is **not 600 Ω where it matters**: the beads carrying the instrument's supply
read well under their nameplate — the tracked figure `ferrite-bias-impedance` —
because a bead's current rating is **thermal, not magnetic**.

### 3. Board bring-up — headless, **once per board**

```
circuit.generate_pcb(...)    # kinet2pcb: footprints placed, nets assigned,
                             # hierplace groups by SKiDL module, which is now
                             # one circuit directory, not one schematic page
```

**That grouping is finer than it used to be** — twelve groups on the module
instead of six — and finer is not automatically better here. `dac8568` and
`digital-and-supervision` were one page and are now two directories, so
hierplace will place them as two groups although the `74AHCT125` exists only
to drive the DAC's `SCLK`/`MOSI`/`CS` `[repo] spi-link.md`. Expect to drag
whole groups together by hand once, before routing, and treat the directory
split as an editorial boundary rather than a placement one.

Then `build_board.py` adds what `kinet2pcb` does not:

- **Board outline** on `Edge.Cuts`
- **Net classes** — `kinet2pcb` creates none, and they are what makes
  interactive push-and-shove pleasant. Derive the power width from IPC-2221:
  0.25 mm is 0.875 A and 0.50 mm is 1.447 A at a 10 °C rise, against a
  **0.940 A** limit — so the *default* class is the marginal one, not the power
  class
- **`.kicad_dru`** — interactive routing honours it, so the rules you route
  against and the rules DRC checks are the same file
- **Mechanically fixed parts** — connector, jacks, pots, toggle, LED, locked to
  panel geometry
- **Zone outlines, unfilled.** Zone priorities do *not* keep two grounds apart:
  different-net zones are separated by clearance at any priority, and what
  priority selects is which zone gets knocked out entirely. **The partition is
  the outline geometry.** Draw the outlines; leave filling to you
- **A net tie at the star.** Without one, a track joining two grounds is
  `DRCE_SHORTING_ITEMS` at ERROR and DRC fails a *correct* board

**Save the project file.** Net classes live in `.kicad_pro`, not the board —
`SaveBoard(aSkipSettings=True)` silently discards every trace width.

### 4. You route it

Open the board's `.kicad_pcb` in KiCad 9 (this page proposed `pcb/module/module.kicad_pcb`, which was never made). Everything is in there, grouped
by schematic page, with the widths and rules already set.

**Hand-route these first**, because nothing else in the pipeline protects them:

- `VREFOUT`, `V_ref`, the three trimmer wipers, the mods' shared 3.3333 V —
  **1 mV on `V_ref` is 1.2 cents**, more than the whole of `pitch-cents-budget`. These were the nets the old plan left to the router
- `BREATH` / `AGND` from the connector to the in-amp — one keepout window
  enclosing **both** legs, not one each, or the pour asymmetry costs the
  capacitive matching the ±1 % spec exists to control
- `PWR_GND` on **its own layer-4 copper**, sharing it with nothing — since
  ADR 0027 it is the isolated supply's return, about a dozen pads from the
  etherCON's pin 6 to `U-ISO` and the load switch, and it reaches the star
  only through `DIG_GND` (`dig-gnd-topology`; `power-entry.md` *Grounding*)
- `SENSE` / `R-ILIM` as a Kelvin pair — 47 mV across 50 mΩ, so 1 mΩ of trace is
  a 2 % shift in the current limit
- The pitch feedback loop: tap at the jack, compensation cap from the op-amp
  *output*, protection resistor inside the DC loop

**Star pad solid, everything else thermal.** A relief's cost scales with the
current through it, and since ADR 0027 the instrument's `umbilical-current`
no longer crosses the star: it circulates on `PWR_GND`/`DIG_GND` back to
the isolated supply. What crosses it is the module's own analog return
(`power-entry.md`, *The analog rails' load*), tens of mA. A default 4-spoke
relief priced 0.053 cents when it was 359 mA, so about 0.005 cents at 37 mA
`[calc: 0.053 × 37 / 359]` — small now, and a solid star pad still costs
nothing.

### 5. The update loop — and why it works here

Headless netlist import **does not exist**: the updater's only constructor
takes a `PCB_EDIT_FRAME*`, so it is structurally GUI-bound, and `kicad-cli pcb`
has no import verb. The SWIG bindings are also removed in KiCad 11.

**None of that blocks this workflow, because you are in the GUI.**
`File → Import → Netlist` updates the board in place and preserves your
routing. So: change a SKiDL module, re-run stage 1, import the netlist, route
the delta.

The `.kicad_pcb` is the **artifact of record** and is committed. Stage 3 runs
once per board. "Re-runnable" honestly means stages 1, 2 and 5 — all
read-only or idempotent.

### 6. Verify and ship — headless again

KiBot handles DRC preflights, `check_zone_fills`, fab output and the zip, with
vendor presets encoding the gerber precision and drill format this document
cannot currently state. It also already solves the `fp-lib-table` problem.

Assertions worth keeping beyond DRC, because each passes DRC on its own:

- board netlist **equals** the SKiDL netlist, ref by ref
- the four returns still distinct — `PWR_GND`, `DIG_GND`, the module analog
  return, and `AGND` which **is not a ground at all**
- `DRCE_ISOLATED_COPPER` defaults to **WARNING**, so an orphaned pour survives
  `--severity-error`; and default island removal *deletes* partly-orphaned fill
  with no diagnostic
- **check the output file list** — an invalid `--layers` token is reported and
  then ignored, exit 0, so a misspelt `F.Mask` gives a board with no soldermask
  and a green build
- verify the **zip**, not the board directory; every check in the old plan sat
  upstream of the thing actually being shipped

**The board is machine-assembled except its `hand` rows.** Each placed
part's sheet field `Assembly` (`machine`/`hand`/`none`, ADR 0019) says which;
`tools/pcb.py` writes the fab BOM and placement from it and requires an `LCSC`
code on every machine part (`docs/reference/tooling.md` §4). Gerbers, drill,
BOM and placement. An interactive HTML BOM still helps for the hand rows, and
it runs headless.

## Two things that are not this pipeline

**The 10HP panel is 2 mm aluminium**, laser or waterjet from DXF, same vendor
and order as the key plate. Not a PCB. It belongs with the mechanical work.

**2 layers or 4: both boards are decided, four layers each.** The main
board is four layers (ADR 0017 amendment, 2026-09-29), and its ground is
written in `power-entry-instrument.md` §2. The module's main board is four
layers too (owner, 2026-09-30): its layer stack and the star it serves are
`dig-gnd-topology`, owned by `power-entry.md` *Grounding* — read them there.
On two layers `power-entry.md`'s SPI return under its trace and ADR 0004's
separate `PWR_GND` and analog region could not both be met, which is why the
layer count was upstream of stage 3. The module's jack board stays two layers
(the same register entry).

## One warning about reading `datasheets/` programmatically

**Some documents have no text layer, and which ones is not what this page used
to say.** `repo-maintenance.md` §3 carries the measured survey across all 60
banked PDFs and the two extraction routes that work in this container; read it
before writing anything that pulls a dimension out of `datasheets/`. The three
things that matter here:

- **Genuinely textless**, 0 characters: `datasheets/connectors/NE8FDP.pdf`,
  `datasheets/connectors/NE8MC.pdf`, `datasheets/connectors/PJ301M-12.pdf`.
  Both Laird bead drawings give up a title block and nothing else, so the bead
  bias curve really does only exist as a picture.
- **The TE socket catalogue and the NKK toggle sheet are fully extractable**,
  dimensions included. This page said otherwise and was wrong.
- **Prefer a companion file to a render.** For the etherCON panel cut-out, do
  **not** send anyone to `NE8FDP.pdf` — it extracts nothing.
  `datasheets/connectors/NE8FDP.dxf` is banked beside it with a complete
  `TEXT`/`MTEXT` layer carrying every dimension the corpus derives from that
  connector: the bore, the two ⌀3,2 clearance holes and their pitch, the flange
  and both depths behind the panel, all with tolerances, in a decimal-comma
  German drawing. Every number the corpus took off the render checks out
  against it. The DXF's *geometry* entities are to drawing scale and rotated
  per view, so read the text layer, not the coordinates.

  `hardware/module/power-entry/bom.csv`'s `J-UMBILICAL` row is where those
  dimensions live; this page cites them rather than restating them.

So a script that pulls a dimension out of `datasheets/` **can silently get
nothing** — from a shrinking, now-named list. Check the document, do not assume
the class.

Related: `WS2815` has **two manifest rows from two different researchers, both
now pointing at the same file**, `datasheets/led/WS2815.pdf`. (It used to be two
rows at two *paths* with the same SHA-256; the duplicate under `mechanical/` was
de-duplicated by the 2026-09-21 re-filing.) Harmless, but manifest-driven
tooling should expect a repeated path.

## Install

`kicad` plus its closure is **695 MiB**. `kicad-packages3d` is **5.44 GiB** and
is only needed for `export step` and `render` — split those from the fab
deliverable. Name the Python interpreter by **explicit minor version matching
the deb**: `python3` here is 3.11 and so is `/usr/bin/python3`, while `pcbnew`
wants 3.12. Do not set `PYTHONPATH=/usr/lib/python3/dist-packages` — it is
already on `sys.path`, so it converts a clean `ImportError` into an ELF error.
