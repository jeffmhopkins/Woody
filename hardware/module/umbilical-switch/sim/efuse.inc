* U-FUSE, BEHAVIOURAL - a TPS26600 as its datasheet's numbers [ds TI-TPS2660.pdf]; TI's
* PSpice model is not banked and is encrypted. Pins: IN OUT RTN UVLO dVdT FLT IMON, and
* two probes that are not pins: tj (junction temperature, 1 V = 1 C) and lat (1 = latched).
*   Enable: IN above the power-on reset (porr rising, porf falling), UVLO above vuvr
*     rising / vuvf falling, not latched.
*   Ramp: dVdT sources idv into its capacitor; OUT follows gdv x V(dVdT) (the datasheet's
*     gain) until the pass FET is fully on, then it is ron. Disabled, dVdT is discharged
*     through 14 ohm.
*   Limit: the pass current is never more than ilim (= 12 / R_ILIM[kohm], set by
*     sims.yaml). The fast-trip comparator and its 250 ns are NOT modelled: the limit acts
*     at once, so a short's first microsecond is the cable's inductance against ilim.
*   Reverse blocking: the FET is off below IN - OUT = vrev and on again above vfwd (a
*     comparator with that hysteresis). Between them it is a resistor and conducts
*     either way, as the real part does until the comparator trips.
*   Thermal: the FET's dissipation into a two-stage Foster network, rth1/tau1 (the die
*     and pad) and rth2/tau2 (the board), summing to the datasheet's junction-to-ambient
*     38.6 K/W. THE TIME CONSTANTS ARE AN ASSUMPTION fitted to the datasheet's thermal
*     shutdown plot, not datasheet numbers. Above tsd the fault latch sets (MODE through
*     402 kohm to RTN: latch) and holds itself; it clears only when IN falls below porf.
*   FLT: open drain, rflt to RTN, low while not power-good (ramping, tpg after it),
*     limiting, reverse-blocked, disabled or latched.
*   IMON: kimon x the pass current, out of the pin. Supply: iq from IN to RTN.
.subckt EFUSE in out rtn uvlo dvdt flt imon tj lat
+ ilim=0.902 ron=0.15 idv=4.7u gdv=24.6 vuvr=1.19 vuvf=1.1 porr=4.0 porf=3.72 tsd=157 ta=25
+ rth1=12 tau1=25m rth2=26.6 tau2=5 iq=300u kimon=78.28u rflt=85 tpg=12m vrev=-0.010 vfwd=0.096 gsr=20
Vone one 0 1
Spor one porf in rtn SPOR
Rpor porf 0 1k
Suv one uvf uvlo rtn SUV
Ruvf uvf 0 1k
Sfw one fwf in out SFW
Rfwf fwf 0 1k
.model SPOR SW(vt={(porr+porf)/2} vh={(porr-porf)/2} ron=1 roff=1e9)
.model SUV SW(vt={(vuvr+vuvf)/2} vh={(vuvr-vuvf)/2} ron=1 roff=1e9)
.model SFW SW(vt={(vfwd+vrev)/2} vh={(vfwd-vrev)/2} ron=1 roff=1e9)
Ruvin uvlo rtn 1e9
* the latch: set by temperature, cleared by the power-on reset
Clat lat 0 1m
Bset 0 lat I = ((V(tj) > {tsd} || V(lat) > 0.2) ? 1 : 0) * V(porf) * (1 - V(lat))
Brst lat 0 I = (1 - V(porf)) * V(lat)
Rlat lat 0 1e9
Ben en 0 V = V(porf) * V(uvf) * (V(lat) > 0.5 ? 0 : 1)
Ren en 0 1e9
* dVdT
Bdv rtn dvdt I = V(en) > 0.5 ? {idv} * 0.5 * (1 - tanh((V(dvdt,rtn) - 5.5) / 0.05)) : 0
Sdv dvdt rtn en 0 SDV
.model SDV SW(vt=0.5 vh=0.1 ron=1e9 roff=14)
Rdv dvdt rtn 1e9
* the pass FET
* (the two "least of" are smooth, 1 mA wide, so the solver has a derivative at the knee)
Bia ia 0 V = 0.5 * (V(in,out) / {ron} + {ilim} - sqrt((V(in,out) / {ron} - {ilim})**2 + 1e-6))
Ria ia 0 1e9
Bib ib 0 V = {gsr} * ({gdv} * V(dvdt,rtn) - V(out,rtn)) + 0.01
Rib ib 0 1e9
Bpass in om I = (V(en) > 0.5 ? 1 : 0) * V(fwf) * max(-5, 0.5 * (V(ia) + V(ib) - sqrt((V(ia) - V(ib))**2 + 1e-6)))
Vom om out 0
* thermal
Bpw 0 th I = max(V(in,out) * I(Vom), 0)
Rth1 th th2 {rth1}
Cth1 th th2 {tau1/rth1}
Rth2 th2 0 {rth2}
Cth2 th2 0 {tau2/rth2}
Btj tj 0 V = {ta} + V(th)
Rtj tj 0 1e9
* power good, fault flag
Bpgi pgi 0 V = (V(en) > 0.5 && {gdv} * V(dvdt,rtn) > V(in,rtn) + 0.5) ? 1 : 0
Rpg pgi pg 1k
Cpg pg 0 {tpg/1k/0.693}
Bfl fl 0 V = (V(pg) > 0.5 && I(Vom) < 0.98 * {ilim} && V(fwf) > 0.5 && V(lat) < 0.5) ? 0 : 1
Rfl fl 0 1e9
Sflt flt rtn fl 0 SFLT
.model SFLT SW(vt=0.5 vh=0.1 ron={rflt} roff=3e8)
* monitor and supply
Bim rtn imon I = {kimon} * I(Vom)
Biq in rtn I = {iq} * V(porf) + 20u * (1 - V(porf)) * min(1, max(V(in,rtn), 0))
.ends EFUSE
