* The rack and this module's converter branch, as netlisted in module/rail-entry and
* module/instrument-supply. Pins: hp hn (J-PWR-EURO's +12 V and -12 V pins) feed isoinp
* isoinn (U-ISO's input pins); tapp tapn are the bus board at this module's tap.
* The PSU is two sources ramped from 0 (ramp), each behind r_psu with the rack's own
* decoupling; the bus trace and the ribbon are lumped R and L. GND carries none of this
* current - it flows rail to rail - so the ribbon's ground is the reference node.
.subckt RACK hp hn tapp tapn ramp
+ vp=12 vn=-12 rpsu=0.05 crack=100u esrrack=0.1 rbus=0.031 rrib=0.05 lrib=0.3u
Bp vpp 0 V = {vp} * V(ramp)
Rpsup vpp busp {rpsu}
Crp busp crp {crack}
Rcrp crp 0 {esrrack}
Rbusp busp tapp {rbus}
Rribp tapp ribp {rrib}
Lribp ribp hp {lrib}
Bn vpn 0 V = {vn} * V(ramp)
Rpsun vpn busn {rpsu}
Crn busn crn {crack}
Rcrn crn 0 {esrrack}
Rbusn busn tapn {rbus}
Rribn tapn ribn {rrib}
Lribn ribn hn {lrib}
.ends RACK
* PTC-ISO, D-ISO, C-ISO-PRE, L-CM-ISO (two windings coupled at k, a core-loss resistor
* and a winding capacitance across each), L-ISO-DM, C-ISO-BULK and C-ISO-IN.
.subckt ISOFILT hp hn inp inn
+ rptc=0.11 cpre=4.7u lcm=1m kcm=0.995 rcm=0.31 rcore=3k cw=8p ldm=22u rdm=0.15 cbulk=100u esrbulk=0.34 cin=4.7u dis=7.7e-7 dn=1.1 drs=0.1
Rptc hp da {rptc}
Diso da feed DSS14
.model DSS14 D(Is={dis} N={dn} Rs={drs} Cjo=110p BV=40)
Cpre feed cp1 {cpre}
Lcpre cp1 hn 1n
* L-CM-ISO: dots at pins 1 and 2, the rack side
Lca feed ca {lcm}
Rca ca cmp {rcm}
Lcb hn cb {lcm}
Rcb cb inn {rcm}
K1 Lca Lcb {kcm}
Rcorea feed cmp {rcore}
Rcoreb hn inn {rcore}
Cwa feed cmp {cw}
Cwb hn inn {cw}
Ldm cmp ld1 {ldm}
Rdm ld1 inp {rdm}
Cdmp cmp inp 5p
Cbulk inp cb1 {cbulk}
Rcbulk cb1 cb2 {esrbulk}
Lcbulk cb2 inn 10n
Cin inp ci1 {cin}
Lcin ci1 inn 1n
.ends ISOFILT
