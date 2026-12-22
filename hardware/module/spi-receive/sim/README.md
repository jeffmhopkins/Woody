# spi-receive simulations

`python3 tools/sim.py run hardware/module/spi-receive/sim` (about a quarter of
an hour: 2 363 runs)

| Sim | Deck | What it answers |
|---|---|---|
| `cs-edges` | `cs.cir` | `CS_MOD` falling and rising at `U-RX`'s input: one edge each, inside the input range |
| `pair-mosi-low`, `pair-mosi-high` | `pair.cir` | `SCLK` clocking with `MOSI` static: no false clock, `MOSI` stays put, the clock's low level |
| `pair-opposite-mosi-falls`, `pair-opposite-mosi-rises` | `pair.cir` | both lines of the pair switching at once |
| `cs-static-under-clock` | `xtalk.cir` | what the clocking pair puts on a static `CS_MOD` |
| `frame-timing` | `frame.cir` | the DAC80508's eight timing requirements at its pins, with the pads at the firmware contract |
| `frame-timing-cs-released-at-last-edge` | `frame.cir` | a recorded what-if: no chip-select hold. It fails by design and carries no assertion |
| `idle-playing`, `idle-unplugged`, `idle-instrument-off`, `idle-module-off-cable-driven` | `idle.cir` | the static levels in each power state, with leakage in the direction that hurts |

## What is approximated

- **`U-RX` is not simulated as a device.** The decks stop at its input pin.
  Its thresholds are applied in post-processing, at the worst end of the
  datasheet's spread for each question (`tools/sim.py`'s `backswing()` test
  for a Schmitt input); its delay is added as the datasheet's minimum and
  maximum. Two of the four threshold limits are interpolated between the
  3 V and 4.5 V rows.
- **The ESP32-S3's pad is a voltage source behind a resistance**, 17 to
  35 Ω from the datasheet's DC drive figures, with an edge of 1 to 3 ns.
  Espressif publishes no IBIS model; the edge time is unverified.
- **The cable is ngspice's lossy coupled line (CPL)** at the Cat5e patch
  cable's 100 Ω ±12 %, 70 % velocity and DC resistance. `CS_MOD`'s pair is one
  line. `SCLK` and `MOSI`, twisted together, are two coupled lines whose odd
  mode is half the pair's impedance and whose even mode is **not in any
  datasheet**: it is estimated and swept 70, 100, 140 Ω. Skin effect and
  dielectric loss are left out, which makes ringing worse than real.
- **Crosstalk from the clocking pair onto `CS_MOD`** is a lumped 6.6 pF, the
  Cat5e pair-to-ground unbalance limit scaled to 2 m, a figure written from
  memory, placed at the module end with both aggressors switching the same
  way.
- **The ground offset between instrument and module is a DC source**, 0 or
  0.3 V. Its real value moves with the instrument's current, slowly against
  a 2 MHz clock.
- **Trace capacitances are assumptions** (5 pF at the instrument, 6 pF here,
  8 to 30 pF after `R-OUT`).
- **The idle decks are DC**: resistors, the buffer's leakage as a current
  source, and the instrument's unpowered rail as a short to its ground.
