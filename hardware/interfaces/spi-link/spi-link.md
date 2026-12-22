# SPI link — carrier egress to the module's receiver

**Status:** the instrument's half is as consolidated on 2026-09-21 from
`hardware/carrier/carrier.md` §4. The module's half was designed again on
2026-12-21 ([ADR 0032](../../../docs/decisions/0032-the-module-designed-again.md))
and is a page of its own, [`module/spi-receive`](../../module/spi-receive/spi-receive.md);
this page states what crosses the cable and cites that one for everything
at the far end. What the two halves were before is in [`notes.md`](notes.md).

Three conductors and a return leave the carrier, cross 2 m of Cat5 and arrive
at `U-RX`, a Schmitt buffer behind an RC on the module's power board, which
drives the DAC on the CV board through `J-LINK`. The series resistors are
chosen at the driving end against a threshold at the receiving end, there is
a pull at each end of every line, and the pin pairing is an argument about
what couples into what inside the cable — none of which can be read from one
end alone.

**The link is write-only.** ADR 0004 deleted `MISO` from the umbilical, so
firmware never reads back what the DAC received; what it must do instead is
in `firmware/README.md`, *What the hardware requires*.

**The carrier end's drawing is not redrawn here.** It is in
[`carrier.md`](../../carrier/carrier.md) §4 and also carries the MCP3202's
board-local `MISO` and `CS`, which never leave that board. The module end's
drawing is on [`spi-receive.md`](../../module/spi-receive/spi-receive.md).

## Interfaces

Every net that crosses this circuit's boundary, and **which end of the
umbilical each one is on**. Quantities appear **only** as a citation into
`config/figures.yaml` — this table names nodes, it does not restate values.

The `Dir` and `Peer` columns are defined once in
[`hardware/README.md`](../../README.md#the-interfaces-table).

| Node | End | Dir | Peer | Figure | Note |
|---|---|---|---|---|---|
| `SCLK` | instrument → module | out | `J-MCU` IO35 → `module/spi-receive` | `umbilical-pinmap`, `spi-series-r`, `spi-frame-contract` | On `J-UMB`. Series resistor at the driving end, pulled **down** at the module. Shares a pair with `MOSI`. **Not `SCLK_B`**, which is the receiver's output |
| `MOSI` | instrument → module | out | `J-MCU` IO36 → `module/spi-receive` | `umbilical-pinmap`, `spi-series-r` | On `J-UMB`. Pulled **down** at the module. Shares `SCLK`'s pair |
| `CS_MOD` | instrument → module | out | `J-MCU` IO34 → `module/spi-receive` | `umbilical-pinmap`, `spi-series-r`, `spi-frame-contract` | On `J-UMB`. Pulled **up at both ends of the cable** — `R-CS-PULL-INST` to 3V3 on the main board, `R-PU-CS` to the module's own `3V3` (*`CS_MOD`'s two pulls*, below). The one that must not glitch. Shares a pair with `DIG_GND`. **Not `CS_ADC`**, the MCP3202's, which never leaves the carrier |
| `DIG_GND` | instrument ↔ module | ref | `carrier/carrier` (its `PWR_GND`, at `J-UMB`) ↔ `module/umbilical-switch` | `umbilical-pinmap`, `ground-tie` | On `J-UMB` pin 8. `CS_MOD`'s return partner. **Tied to the main board's ground at `J-UMB`** (ADR 0018). Where it meets the module's ground is `ground-tie` |
| `UMBILICAL_POS12`, `PWR_GND` | module → instrument | in | `module/umbilical-switch` → `carrier/power-entry-instrument` | `umbilical-pinmap`, `umbilical-fuse-limit` | The instrument's supply and its return, conductors 3 and 6. Carried on this circuit's connectors; switched and limited by `U-FUSE` at the module |
| `BREATH_SENSE`, `AGND_SENSE` | instrument → module | out | `interfaces/breath-sense-link` → `module/breath-receive` | `umbilical-pinmap` | The breath pair, conductors 1 and 2: carried on this circuit's connectors, described on [`breath-sense-link.md`](../breath-sense-link/breath-sense-link.md) |
| `U-TVS-SPI` | instrument | — | — | `spi-receive-margin` | This circuit's own part: on all three signals, to `PWR_GND`, on the **pad side** of `R-SPI-SER` (`IO35`, `IO36`, `IO34`), close to `J-UMB` |
| `J-UMBILICAL-INST`, `PCB-UMB-ADAPTER`, `J-UMB` | instrument | — | — | `umbilical-pinmap` | This circuit's own parts: the instrument's etherCON, the adapter board it is soldered to, and the header that joins the adapter to the main board. See *The instrument's connector*, below |
| `J-UMB-MOD` | module | — | — | `umbilical-pinmap` | The module's etherCON, placed by this sheet and bought as `J-UMBILICAL` (`module/umbilical-switch`'s row). Soldered to the power board |
| `MISO` | instrument | — | `carrier/breath-adc` | — | IO37 is the MCP3202's `DOUT` and **never leaves the board** |
| SPI2 host | instrument | — | `carrier/breath-adc`, `module/dac` | `loop-budget` | One host, two devices, two clocks. The ADC's limit is a fact about a part on the instrument board that constrains the link's budget |
| `SCLK_B`, `MOSI_B`, `CS_B` | module | — | `module/spi-receive` → `module/dac` | `spi-frame-contract` | **Not sourced here.** The receiver's outputs, which cross `J-LINK` to the DAC; they do not cross the umbilical |

## The sheet, and which board places what

**The source is [`spi-link.kicad_sch`](spi-link.kicad_sch)** (ADR 0019;
render [`spi-link.sch.png`](spi-link.sch.png)). [`netlist.yaml`](netlist.yaml)
is exported from it (`python3 tools/kicad.py export hardware/interfaces/spi-link`)
and must not be edited.

**No board places this sheet, and none can as it stands.** KiCad places a
sheet whole, and this one is three connectors on three boards joined by a
cable that is not a part. Each board draws its own part and wires it pin N
to the net this sheet puts pin N on:

| Part on this sheet | BOM row | Board | On that board today |
|---|---|---|---|
| `J-UMB-INST` | `J-UMBILICAL-INST` | `hardware/boards/umb-adapter` | `J1` |
| `J-UMB` | `J-UMB` | `hardware/boards/main-board` | `J6` |
| `J-UMB-SKT` | `J-UMB-SKT` | `hardware/boards/umb-adapter` | `J2` |
| `J-UMB-MOD` | `J-UMBILICAL` (`module/umbilical-switch`'s row) | `hardware/boards/module-power` | the board follows (#61) |
| `CABLE-UMB`, the adapter's tracks | — | no board: straight conductors, not parts | — |

**`tools/kicad.py check` holds every board's connector to this sheet**, pin
by pin and by net name: the main board's `J6` against `J-UMB`, the adapter's `J2`
against `J-UMB-SKT` and its `J1` against `J-UMB-INST`, and the module power board's
etherCON against `J-UMB-MOD` once that board exists — the same way it holds
`J-CHAIN` to the key chain's sheet. A pin moved on a board's sheet is reported by name.

## The instrument's connector — the etherCON on its adapter, and `J-UMB`

*Added with ADR 0017, rewritten with ADR 0021 and again with its amendment
of 2026-11-22; not part of the verbatim consolidation below.*

The etherCON at the instrument end is `J-UMBILICAL-INST`, an NE8FAV (`J-UMB-INST`
in [`netlist.yaml`](netlist.yaml)). It sits behind the tail cap and is
soldered to a small board of its own, `PCB-UMB-ADAPTER`. **`J-UMB`** is a
right-angle pin header soldered into the main board's tail end, and its posts
plug into **`J-UMB-SKT`**, a surface-mount socket on the adapter's rear face
(owner, 2026-11-22: a joint that plugs, for fitting the two boards to the
body). There is no cable inside the body, and one mated contact per
conductor. So:

- **`umbilical-pinmap` numbers the umbilical's conductors as `J-UMB` numbers
  its pins, and each etherCON carries conductor N on its contact 9 − N.**
  Seen from the tail, the etherCON's contact 1 is on the left and `J-UMB`'s
  pin 1 on the right, so the adapter's eight tracks run straight down from
  contact to socket pad on one face, with no via and no crossing, and the
  reversal is in the numbering (owner, 2026-11-22: *"We reverse it on the
  other side of the ethernet connection"*). `CABLE-UMB` is straight, contact
  to contact, so the module's etherCON carries the same map and its board
  wires contact 9 − N to conductor N's net. A conductor's two partners in
  its twisted pair are the same two as before: the four pairs of contacts
  mirror onto themselves.
- **"`J-UMB` pin N" on every instrument page is the main board's end of
  conductor N.** Nothing on the main board moved.
- **The pairs stay side by side on the adapter.** The pairing is the argument
  on this page, and the adapter's few millimetres are the last stretch of the
  same line.
- **The clamps drawn "at the connector"** — `U-TVS-SPI` here (on the pad
  side of `R-SPI-SER`, beside `J-UMB`), `D-REVSHUNT` and `D-TVS-PWR` on
  [`power-entry-instrument`](../../carrier/power-entry-instrument/power-entry-instrument.md) —
  are on the main board at `J-UMB`, not on the adapter.
- **The +12 V and `PWR_GND` path is rated above the module's current limit**
  (`umbilical-fuse-limit`), not only `umbilical-current`. Into a hard short
  the fuse limits and then latches off, so the worst case is an overload
  just under the limit, which it carries indefinitely. The etherCON's own
  contacts are the limit here, at the rating in `J-UMBILICAL-INST`'s row;
  `J-UMB`'s header pins carry more.
- **`J-UMB` pin 8, `DIG_GND`, is the main board's ground at the instrument
  end** (owner, 2026-09-26,
  [ADR 0018](../../../docs/decisions/0018-main-board-wiring-decisions.md)): a
  short, wide connection from the pin to `PWR_GND` at `J-UMB`, copper rather
  than a bought part. `carrier/carrier` makes it with `NT-DIG`, a KiCad net
  tie between its `DIG_GND` and `PWR_GND` nets; the name is kept because
  conductor 8 is its own conductor in the cable.
  **The layout rule that makes it a return:** route `SCLK`, `MOSI` and
  `CS_MOD` from the MCU side of `J-MCU`, through `R-SPI-SER`, to `J-UMB` over
  unbroken ground, so each edge's return runs under its trace to pin 8 and
  the pour; and keep `AGND_SENSE` (pin 2, the analog star's sense leg) off
  this return — it is a signal, not a ground. The module end is
  `ground-tie`.

**Netlisted here, beside both etherCONs**, because it carries this circuit's
pin map and all eight of its nets: each net is `J-UMB` and `J-UMB-SKT` pin N
and both etherCONs' contact 9 − N, and the carrier's nets reach it as this
circuit's ports.
`J-UMB`'s part is chosen (the row in this circuit's [`bom.csv`](bom.csv));
its drawing settles the insulator in `config/body.yaml` `boards.umb_joint_*`.


## Simulated — in `module/spi-receive/sim`

The three lines with the cable as coupled lossy transmission lines from a
banked Cat5e datasheet, the instrument's end read from the carrier's netlist
(the pads, `U-TVS-SPI`, `R-SPI-SER`, `R-CS-PULL-INST`) and the module's end
from `module/spi-receive`'s. One suite, at the receiving end, since ADR 0032;
[its README](../../module/spi-receive/sim/README.md) says what each run shows.
What it holds this link to:

- **Every edge the instrument sends makes one edge at the DAC**, and what
  `SCLK` couples onto a static `MOSI` in their shared pair stays on the right
  side of `U-RX`'s threshold band: `spi-receive-margin`. The pairing stays;
  the receiver's hysteresis and the RC ahead of it are what close it. The
  cable's even-mode impedance is in no datasheet, so that run sweeps it, and
  E11 scopes the real cable at `U-RX`'s inputs.
- **The two grounds are not at one potential, and the margin is proved with
  them apart.** Conductors 6 and 8 share the instrument's supply return, so
  the instrument's ground sits above the module's by their drop; how far, and
  the offset every result is proved at, is on `spi-receive.md`, *What arrives*.
- **The RC moves the frame edges, and firmware gives `CS_MOD` room for it**:
  `spi-frame-contract`. Those intervals, the SPI mode and the clock are
  **firmware's**, written in `firmware/README.md` (*What the hardware
  requires*); a `CS_MOD` released on the last clock edge loses the frame. E11
  confirms the intervals at the pads and at the DAC's pins.

**Two decisions about the instrument's end came out of the first simulation
of this link and stand** (owner, 2026-09-30, *"Fix, add buffer"*): `U-TVS-SPI`
sits on the pad side of `R-SPI-SER`, because on the cable side its capacitance
reflects `CS_MOD`'s returning edge; and `R-SPI-SER` is `spi-series-r`. The
suite that found them simulated the receiver the module had then and was
retired with it; `module/spi-receive/sim` runs the same instrument end.

---

## From the instrument end — `carrier.md` §4

*Moved from `hardware/carrier/carrier.md` §4, 2026-09-21, and re-pointed at the module's new receiver on 2026-12-21 (no instrument value changed). "This page"
throughout means `carrier.md` as it stood before the move, and the drawing it
names is still in [`carrier.md`](../../carrier/carrier.md) §4.*

**All three are `R-SPI-SER`, and the value is 82 Ω** (`spi-series-r`; the
owner's decision of 2026-09-30, below this verbatim section's table, which
stops at 100 Ω). The refdes matters:
this page previously drew `R-SCLK-SER`, `R-MOSI-SER` and `R-CS-SER`, **none
of which exist in `bom.csv`**, while the BOM carries `R-SPI-SER` at qty 3
used by no schematic. Same three parts, two naming schemes, neither side
aware of the other. (This page also claimed "only `R-MOSI-SER` reached the
BOM, qty 1" — it is not in the BOM at all.)

**The value is 100 Ω, not 220, and the old derivation used the wrong
model.** Two m of Cat5 is a **100 Ω transmission line**: the round trip is
~20 ns against 2–5 ns edges, so this is a reflection problem, not an RC
corner. Three reviewers agreed on that and two of them computed what 220 Ω
costs `[calc]`:

| Source R | First step at the far end | vs `V_IH` 2.0 V |
|---|---|---|
| **220 Ω** | **1.83–1.86 V** | **below threshold, dwelling ~20 ns per edge in the forbidden band** |
| 100 Ω | **2.75 V** | clean single step |
| **82 Ω** (2026-09-30) | **3.04–3.32 V** with the pad's 17–35 Ω `[calc]` | clean single step; the falling edge's first step 0.00–0.26 V |
| 68 Ω | 3.25 V | clean; a shorted conductor draws **32–39 mA** with the pad's 17–35 Ω, on the 82 Ω row's convention (3.3 / (68 + 35) to 3.3 / (68 + 17)) `[calc]`, against 28–33 mA at 82 Ω. Not chosen because 82 Ω already gives a clean edge at the receiver with less current, not on a rating (below) |

The answer was 100 Ω until 2026-09-30, and is now **82 Ω**: the simulation
found the falling edge was the tight one, and 82 Ω with `U-TVS-SPI` moved to
the pad side is what the owner chose (*Simulated*, above). 3.3 V / 82 Ω alone
is 40 mA, the pad's typical drive at its strongest setting; the pad's own
output resistance, 17 Ω at its strongest drive setting and 35 Ω at the
default, brings a shorted conductor's current to 33 mA or 28 mA `[calc; ds
ESP32-S3-datasheet-v2.2.pdf p.65]`, and 33 mA through 82 Ω is 90 mW in the
1206's 0.66 W (14 %). **The 40 mA is not a limit** (2026-10-01, A5-12): Table 5-4
gives it as `I_OH` typical at `PAD_DRIVER` = 3, and the absolute maximum
ratings give only a cumulative 1500 mA across all IO, with a footnote that
the part survived every pin shorted to ground for 24 hours `[ds p.64,
Table 5-1]`. The 68 Ω row's rejection was argued against it; 82 Ω does not
need it, standing on the simulated edge (`spi-receive-margin`). With the clamp now behind
it, `R-SPI-SER` is also the first thing an ESD strike on a conductor meets,
so it is **a pulse-rated 1206** on the same footprint (owner, 2026-10-03,
#15 C3), and E11's result cannot force a respin: Vishay CRCW120682R0FKEAHP,
pulse-proof thick film, 0.75 W `[ds VISHAY-CRCW-HP-E3-PULSE-PROOF.pdf]` —
the owner's pick over Panasonic's ERJ-P08 at this value, which neither JLC
nor LCSC stocks. `R-SER-BREATH-INST` at the same connector is the ERJ-P08 in
1 kΩ (`breath-sense-link.md`).
(ADR 0004's old "7.9 MHz corner" was the figure for 100 Ω all along, quoted
against 220 Ω — the schematic review caught that separately.)

The receiving end had no hysteresis when this was written, which is what made
the dwell matter: a 74AHCT125 given 20 ns in its indeterminate band on every
clock edge was being asked to guess. It now receives through `U-RX`
(`module/spi-receive`), a Schmitt stage.

### The two SPI hosts, and what claims them

| Host | Devices | Clock |
|---|---|---|
| **SPI2** | the module's DAC down the umbilical (`module/dac`), **and** MCP3202 on this board | **2 MHz for the DAC, 900 kHz for the ADC — not one clock** |
| **SPI3** | The key chain's four `U-KEYS` registers (SN74HCS165) alone, because `QH` is always driven (ADR 0001) | **1 MHz, and not much more** — the serial path crosses both key-board ribbons out and back and runs the main board's length. Each hop's `QH` → `SER` is data sampled a whole clock period after it changes, into a Schmitt input, so a hop need not be a lumped load (it is not one, by `key-chain-loom.md`'s own length rule: `key-register.md`); the edge-sensitive `SCK` and `SH/LD` are `R-CHAIN-SER`'s, scoped at E14 `[repo] 0001, key-chain-loom.md`. **SPI mode 2 (CPOL 1, CPHA 0).** The register shows `H` on `QH` from the load, before any clock, and shifts on `CLK`↑ `[datasheets/logic/SN74HCS165-ti-scls828a.pdf p.11 §8.1, p.13 Table 8-1]`, so the MCU must take its first sample before the first rising edge or on it. Mode 2 samples on each falling edge, half a period after the shift, with no dependence on the register's timing beyond its maximum `tpd` `[calc]`. Modes 0 and 3 sample on the rising edge that shifts, and hold only on the register's unpublished minimum `tpd`; mode 1 samples after the first shift and loses bit 0, which the marker reports as a framing error (ADR 0001). A firmware line, written nowhere else |

> **The MCP3202 cannot run at 2 MHz.** `[repo, verified]` against Microchip
> DS21034F, now at `datasheets/analog/MCP3202-CI-SN.pdf`. The Timing
> Parameters table gives `fCLK` max = **1.8 MHz at VDD = 5 V** and **0.9 MHz at
> VDD = 2.7 V**. There is no 3.3 V row. ADR 0003, ADR 0004,
> `latency-budget.md` and the module's power page of the day all said "SPI2 at 2 MHz", and ADR 0004
> explicitly says that leaves room "for the MCP3202 sharing the host" `[repo]`.
>
> **0.9 MHz is safer than this page claimed, not shakier.** Two documents called
> it "an interpolation from a search summary". It is not an interpolation at
> all — it is the datasheet's *guaranteed maximum at 2.7 V*, so applying it at
> 3.3 V is strictly conservative. A straight-line interpolation to 3.3 V would
> give ≈1.14 MHz, so there is ~25 % of headroom the design is not claiming.
> Both `fCLK` rows carry Note 2: established by characterisation, not 100 %
> tested.
>
> **And there is a minimum nobody had.** §6.2: the sample capacitor holds
> charge for at least 1.2 ms at 85 °C, so the end of the sample period to the
> last data bit must fit inside that — an effective **`fCLK` ≥ ~10 kHz**. Not
> binding at 900 kHz, but it forecloses "slow the ADC down" as a way to buy
> loop time.
>
> ESP-IDF sets `clock_speed_hz` per *device* on a shared host, so this is a
> firmware line and not a part change. **It is written nowhere.**

**Loop budget with the ADC costed properly**: `loop-budget`, derived on
[`latency-budget.md`](../../../docs/reference/latency-budget.md), *Rules that
follow* — the DAC's frames and the ADC read on SPI2, the key chain concurrent
on SPI3. ADR 0004's version left the ADC out. On SPI3, each register's
`CLK`→`QH` delay plus flight is re-sampled on the next clock, so the delays
do not add: the last register's is 18–45 ns max over temperature at 4.5–2 V
`[ds SN74HCS165 datasheet p.7]`, against mode 2's 500 ns.

**SPI2 on the GPIO matrix, and it does not matter.** This paragraph said
the S3's FSPI IO_MUX pins were GPIO9–14 alone `[from memory]` and that SPI2
therefore could not use IO_MUX here. **The banked datasheet says otherwise**
(2026-10-01, A5-11): its IO MUX table gives a second FSPI set, GPIO34
`FSPICS0`, GPIO35 `FSPID` (`MOSI`), GPIO36 `FSPICLK`, GPIO37 `FSPIQ`
(`MISO`) `[ds ESP32-S3-datasheet-v2.2.pdf Table 2-4, p.21-22]`. This design
matches it on `CS_MOD` (IO34) and `MISO` (IO37) and has **`SCLK` and `MOSI`
the other way round** (IO35 is `SCLK`, IO36 `MOSI`), so SPI2 still routes
through the GPIO matrix, whose ceiling is far above 2 MHz. Not swapped: the
`J-MCU` ribbon order is chosen for shielding (`carrier.md`, *The pin map*),
and at 2 MHz IO_MUX buys nothing. Whether ESP-IDF would use that second set
at all is unverified `[from memory]`.

---

---

## At the module — `module/spi-receive`

Everything from the module's etherCON to the DAC's pins is
[`spi-receive.md`](../../module/spi-receive/spi-receive.md): the clamp
(`U-ESD-SPI`), the pulls, the filter (`R-RX`, `C-RX`), the Schmitt buffer
`U-RX` on the module's own `3V3`, and its output resistors. Its thresholds,
its filter's corner and its timing against the DAC are that page's and are
not restated here.

> **Why `CS` is the one that must not glitch.** It frames the word. A
> glitch restarts the bit count mid-message, so every bit lands in the
> wrong field. ADR 0004 deleted `MISO`, so **firmware can never read back
> what the DAC actually received.** It is the only failure in the digital
> path that does not self-heal on the next update; everything else is
> corrected 250 µs later. What firmware does about it — the once-a-second
> refresh of the registers it holds — is `module/dac`'s and
> `firmware/README.md`'s.

## A pull at each end of every line

| Line | At the instrument (`carrier/carrier`) | At the module (`module/spi-receive`) |
|---|---|---|
| `SCLK` | driven; no pull | `R-PD-SCLK`, down |
| `MOSI` | driven; no pull | `R-PD-MOSI`, down |
| `CS_MOD` | `R-CS-PULL-INST`, up to `DEV_3V3`, on the MCU side of `R-SPI-SER-CS` | `R-PU-CS`, up to the module's `3V3`, weak |

Polarity: `CS` up, `SCLK` and `MOSI` down, so a line nobody drives reads
idle. There are no pulls on the DAC side of `U-RX`: its outputs are driven
whenever the module is powered.

## `CS_MOD`'s two pulls

The owner, 2026-09-30: *"Fix the SPI pull up."* It is **two resistors, one at
each end of the cable, both pulling up**: `R-CS-PULL-INST` on the main board
(`IO34` at `J-MCU`, to `DEV_3V3`), and `R-PU-CS` at the module, to the
module's own `3V3`.

**Why up at the module.** The receive path does not invert, and the DAC's
chip select is active low. A pull-down at the module would hold the DAC
selected whenever the umbilical is out; pulled up, an unplugged module's DAC
ignores `SCLK` entirely. **Why weak.** With the instrument plugged in and
unpowered, the module's pull-up feeds the instrument's dead 3V3 through
`R-CS-PULL-INST`; a weak one keeps that current small and the node low. The
levels in each of the link's four states — playing, nothing plugged in,
instrument unpowered, module unpowered — and what the DAC sees in each are
`spi-receive.md`, *At rest and off* (`[sim]`, the `idle-*` runs).

**`GPIO34` is not a strapping pin** — those are GPIO0, 3, 45 and 46
`[ds ESP32-S3-datasheet-v2.2.pdf p.26]` — so the instrument's pull-up changes
no boot mode. It is on the MCU side of `R-SPI-SER-CS` so the source
termination the cable sees is unchanged, and it sits at `J-MCU`, where pin 13
(3V3) is beside pin 14 (`IO34`).

## The wrong lead

The umbilical is a Cat5 patch lead, and three kinds that look identical to a
straight one exist. ADR 0004 analysed them on the conductor map of its day;
this is the state against the map as it is now (`umbilical-pinmap`, with
each etherCON carrying conductor N on its contact 9 − N since ADR 0021's
amendment of 2026-11-22).

| Lead | What it does | State |
|---|---|---|
| Rollover (console) | reverses the supply pair: `D-REVSHUNT` conducts, `U-FUSE` limits and latches off | **covered** `[sim]` `module/umbilical-switch/sim`, `rollover-lead` |
| 10/100 crossover | exchanges two pairs | **OPEN — see below** |
| Gigabit crossover | exchanges all four pairs | **OPEN — see below** |

**OPEN: what a crossover lead puts on `CS_MOD`.** Found 2026-12-21 while the
module was designed again, and not resolved here. ADR 0004's analysis ("a
crossover lands on the breath pair", which ADR 0003's buffer on +12 V
survives by design) was made before the contacts were renumbered. *If* the
etherCON's contact numbers are an RJ45's pin numbers, then with conductor N
on contact 9 − N a 10/100 crossover lead (pins 1↔3, 2↔6) exchanges
conductors 8↔6 and 7↔3: the module's +12 V arrives on the instrument's
`CS_MOD`, through `R-SPI-SER-CS` into `U-TVS-SPI` and the pad, at a current
the module's fuse does not see as a fault. A gigabit crossover also exchanges
conductors 5↔2 and 4↔1, putting the SPI pair on the breath pair. Nothing on
the module can detect either.

- **What decides it, first:** the NE8FAV's contact numbering read against
  its banked drawing — whether contact N is the mating plug's pin N. Until
  that is read this is a hypothesis, not a fault.
- **Then, if it is confirmed:** an owner decision on the instrument's end
  (which is frozen until then): let `CS_MOD` survive 12 V, or assign the
  conductors differently. No value on the instrument's boards has been
  changed for it.
- Recorded as an open item in ADR 0032.
