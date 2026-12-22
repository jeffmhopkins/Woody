* The instrument's power entry as carrier/power-entry-instrument netlists it, seen from
* its etherCON: pins inp (+12 V contact) and ig (its ground, PWR_GND). D-TVS-PWR (its
* capacitance and its breakdown), D-REVSHUNT, the hot-plug limiter Q-INRUSH with its gate
* network, and behind it everything that holds charge: C-STRIP-BULK, L-BUCK-IN,
* C-BUCK-IN, the buck (constant power above its input minimum von) and the 12 V loads (a
* current at vnom, resistive below it). ins is INST_POS12 (the LED row's supply), cb
* the buck's input. extra is a probe pin for a fault load on INST_POS12.
.subckt INST inp ig ins cb
+ cstrip=440u rstrip=0.014 lbin=22u rlbin=0.15 cbuck=100u esrbuck=0.26 pbuck=1.256 i12=0.248 von=8 vnom=11.4
+ vtoq=-0.9 kpq=4.63 rgs=1meg rg=1meg cgs=1u cgd=22n rgd=22 ctvs=1n
Dtvs ig inp DTVS
.model DTVS D(is=1e-10 n=1.5 rs=0.2 bv=16.7 ibv=1m cjo={ctvs})
Drev ig inp DSS34
.model DSS34 D(is=2e-6 n=1.1 rs=0.03 cjo=300p bv=40)
MQ qd gq inp inp QINRUSH
VQ ins qd DC 0
CQGS gq inp 645p
CQGD gq ins 55p
DQB ins inp DQBODY
RIGS inp gq {rgs}
RIG gq ig {rg}
CIGS inp gq {cgs}
CIGD gq gdm {cgd}
RIGD gdm ins {rgd}
DRST ig gq DRESET
CSTRIP ins cs1 {cstrip}
RCSTRIP cs1 ig {rstrip}
B12 ins ig I = {i12} * max(0, min(1, V(ins,ig) / {vnom}))
LBIN ins lb1 {lbin}
RLBIN lb1 cb {rlbin}
CBUCK cb cb1 {cbuck}
RCBUCK cb1 ig {esrbuck}
BBUCK cb ig I = {pbuck} / max(V(cb,ig), 1) * 0.5 * (1 + tanh((V(cb,ig) - {von}) / 0.1))
.model QINRUSH PMOS(level=1 vto={vtoq} kp={kpq})
.model DQBODY D(is=1.7e-12 n=1)
.model DRESET D(is=2.5e-9 n=1.9)
.ends INST
