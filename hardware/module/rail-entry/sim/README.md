# rail-entry simulations

`python3 tools/sim.py run hardware/module/rail-entry/sim`

| Sim | Deck | What it answers |
|---|---|---|
| `rails-typical` | `entry.cir` | P12, N12 and the converter's input with the instrument playing, across the bus tolerance, both PTCs' resistance range and the diodes |
| `rails-worst` | `entry.cir` | the same with every jack shorted and the converter at the fuse's highest limit |
| `converter-idle` | `entry.cir` | the converter's input with nothing plugged in |
| `ribbon-reversed` | `entry.cir` | what each branch sees with the ribbon turned round |
| `plug-in-surge` | `inrush.cir` | peak current and I²t in each diode when the ribbon goes onto a live rack |

## What is approximated

- **The rack is two ideal sources at ±12 V, ±5 % together.** Eurorack states no
  tolerance; 5 % is assumed. Its impedance is `r_psu`, an assumption. Nothing
  here says what a particular rack supply does under this module's load.
- **The SS14 is a diode equation anchored at the datasheet's maximum** forward
  voltage (0.50 V at 1 A), with an assumed series resistance. A real part drops
  less, so every output voltage is on the low side. Its reverse leakage is a
  resistor fitted to the 25 °C maximum; hot leakage is tens of times more and
  changes only how hard the load-side clamps are driven with a reversed ribbon.
- **A PTC is a resistor** swept between its minimum fitted and maximum
  post-trip values. It never trips in these decks: the trip itself is a
  datasheet reading on the page.
- **Loads are current sources** at the figures `module/cv-supply` gives, and the
  converter is its input current from the budget table. Constant current is
  the harder case for drop.
- **The reversed-ribbon case models the loads as clamp diodes plus resistors**:
  what a reverse-biased regulator input really does at −0.5 V is not in any
  datasheet used here.
- **The plug-in surge treats contact as an ideal step** into the ribbon's
  inductance (assumed 1 µH/m). Contact bounce re-strikes are not modelled; the
  first strike is the largest because the capacitors are empty.
- Ceramic capacitors carry DC-bias factors written from memory. They are
  marked `[from memory]` in `sims.yaml`.
