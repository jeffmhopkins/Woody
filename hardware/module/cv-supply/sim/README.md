# cv-supply simulations

`python3 tools/sim.py run hardware/module/cv-supply/sim`

| Sim | Deck | What it answers |
|---|---|---|
| `rails-quiet` | `rails.cir` | P12A and N12A at the board's own draw, and the filter's attenuation from P12 to P12A |
| `rails-worst` | `rails.cir` | the same rails with maximum quiescent currents and every jack shorted, and R-FILT's dissipation |
| `avdd` | `avdd.cir` | AVDD across the regulator's and divider's tolerance, the regulator's dissipation, and how long AVDD spends between the DAC's reset release and 2 x VREF |

## What is approximated

- **The regulator is not TI's device model.** `avdd.cir` is the datasheet's
  equations: `VFB x (1 + Rtop/Rbot)`, limited by `VIN - dropout`, ramped at the
  soft-start rate. It proves the set point and the tolerance stack and nothing
  about loop stability, PSRR, noise or start-up overshoot.
- **Loads are current sources** at the figures of the page's budget table. A
  real load falls with the rail; a constant current is the harder case for the
  drop and says nothing about dynamics.
- **The 10 uF capacitors are derated by a factor from memory** (`c_bulk_f`,
  `c_out_f`), not by the part's DC-bias curve. The corner frequency scales with
  it; the drop does not.
- **What stands behind P12 is 0.5 ohm**, an assumption until `module/rail-entry`
  states its output. Attenuation is measured from P12, so it is unaffected.
- The DAC is a resistor drawing its maximum supply current.
