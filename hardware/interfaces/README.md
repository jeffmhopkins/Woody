# Interfaces — the circuits that cross a board boundary

Three circuits in this project do not sit on one board. Each was described in
two places until 2026-09-21, and each is now one directory.

| Directory | Runs between |
|---|---|
| [`breath-sense-link/`](breath-sense-link/breath-sense-link.md) | Sensor and excitation buffer on the carrier → 2 m twisted pair → the receiver on the module (`module/breath-receive`) |
| [`spi-link/`](spi-link/spi-link.md) | Carrier SPI egress → umbilical → the module's receiver (`module/spi-receive`) |
| [`key-chain-loom/`](key-chain-loom/key-chain-loom.md) | Main board → the two key boards, one 1.27 mm IDC ribbon each; the thumb clusters' part is main-board traces |

**Neither link has a simulation of its own now.** Each is simulated from the
module's end, where the receiving parts are: `../module/spi-receive/sim/`
and `../module/breath-receive/sim/`. The deck of the whole system —
instrument, umbilical and module together — modelled the module ADR 0032
replaced and was retired with it; rebuilding it is open there.

## Why these are not filed under a board

Because their numbers cannot be derived from one side.

`breath-sense-link` is the clearest case. Its differential pole is derived
from 1 kΩ in **both** legs, and one of those legs is on the other board. Its
CMRR term is *entirely* a statement about whether a resistor is fitted over
there. And the figures it rests on (`breath-link-cmrr`, `breath-link-gain`) are
derived across the umbilical. Split across two files, each half stated a
budget it could not check.

`docs/reference/pcb-pipeline.md`'s netlist precursor records the cost of
getting this wrong: `AGND` means two different things and `BREATH` means two
different things, and **both collisions are between the two ends of one of
these three blocks**. A transcription that takes net names off the drawings
shorts the breath in-amp input to the breath output jack — and every
downstream check passes, because the merge happens before anything can see it.

Each page's `## Interfaces` table therefore carries an **End** column naming
which side of the cable a node sits on, and the breath table states both
collisions explicitly.

## A disagreement is moved here, not resolved here

Consolidation was done under a content freeze: where the two halves disagreed,
**both statements were moved verbatim and placed adjacent**, with a closing
section saying no winner was picked.

The one this section used to name — what `R1b` is worth to the link's
rejection — is settled: `../module/breath-receive/sim/` runs the pair with
both legs at their tolerance (`breath-link-cmrr`).
