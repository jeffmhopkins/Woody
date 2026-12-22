* U-ISO, BEHAVIOURAL - a Traco THL 15-2412WI (or THN 15-2412WI) as its datasheet's
* numbers, no vendor model exists. Pins: +Vin -Vin +Vout -Vout Remote.
*   Remote: ON open or high, OFF at or below 1.2 V to -Vin [ds TRACO-THL-15WI.pdf p.2];
*     the pin's own pull-up is NOT published: here 20 kohm to an internal 5 V, which
*     sources 0.25 mA into a short, inside the +-0.5 mA the datasheet allows. The
*     threshold is put at vrth with 0.2 V of hysteresis.
*   Under-voltage lockout: runs above uvon, stops below uvoff.
*   Output: ramps to vnom over tss once running (the datasheet's start-up time), stiff
*     behind rout, never more than ilim (its over-current point) and never sinking: off,
*     the output is open and whatever hangs on it discharges it.
*   Input: output power / eta, plus inl running or ioff stopped. The loop is taken as
*     following the load instantly, which passes every load step to the input - the
*     upper bound for what the rack sees.
*   cin, cout: its own input and output capacitance, not published (assumptions).
.subckt UISO vinp vinn outp outn rem
+ vnom=12 eta=0.865 inl=12m ioff=3m uvon=8.5 uvoff=7.5 tss=10m ilim=1.625 rout=0.02 cin=4.7u cout=22u vrth=2.35
Bri remi vinn V = min(5, max(V(vinp,vinn), 0))
Rri remi rem 20k
Crem rem vinn 100p
* lockout and remote, each a hysteretic switch onto a 1 V flag
Vone one 0 1
Suv one uvf vinp vinn SUV
Ruv uvf 0 1k
Srm one rmf rem vinn SRM
Rrm rmf 0 1k
.model SUV SW(vt={(uvon+uvoff)/2} vh={(uvon-uvoff)/2} ron=1 roff=1e9)
.model SRM SW(vt={vrth} vh=0.1 ron=1 roff=1e9)
Ben en 0 V = V(uvf) * V(rmf)
Ren en 0 1e9
* soft start: 0 to 1 over tss while running, emptied in ~0.1 ms when not
Css ss 0 1
Bss 0 ss I = V(en) > 0.5 ? (V(ss) < 1 ? 1/{tss} : 0) : -V(ss)*1e4
Rss ss 0 1e9
* the output
Bout outn om I = V(en) > 0.5 ? min({ilim}, max(0, ({vnom}*V(ss) - V(outp,outn)) / {rout})) : 0
Vom om outp 0
Cout outp outn {cout}
* the input
Bin vinp vinn I = (V(en) > 0.5 ? {inl} : {ioff} * min(1, max(V(vinp,vinn), 0) / 3)) + max(V(outp,outn) * I(Vom), 0) / {eta} / max(V(vinp,vinn), {uvoff})
Cin vinp vinn {cin}
.ends UISO
