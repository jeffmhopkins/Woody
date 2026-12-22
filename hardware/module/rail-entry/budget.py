#!/usr/bin/env python3
"""Rack budget for rail-entry.md: converter input power from the datasheet's efficiency points, solved with the branch drop."""
import math
PNL = {"THL": 0.012*24, "THN": 0.045*24}
def pin(pout, part="THL"):
    # THL 15-2412WI efficiency at 24 V in, read off the curve: 83.5/86.5/88 % at 20/30/50 % of 15 W
    pts = [(3.0, 3.0/0.835), (4.5, 4.5/0.865), (7.5, 7.5/0.88)]
    if pout <= 3.0:
        p = PNL["THL"] + pout/3.0*(pts[0][1]-PNL["THL"])
    elif pout <= 7.5:
        (x0,y0),(x1,y1),(x2,y2) = pts
        p = y0*(pout-x1)*(pout-x2)/((x0-x1)*(x0-x2)) + y1*(pout-x0)*(pout-x2)/((x1-x0)*(x1-x2)) + y2*(pout-x0)*(pout-x1)/((x2-x0)*(x2-x1))
    else:
        p = pout/0.88
    return p + (PNL[part]-PNL["THL"])
def vd(i, Is=7.7e-7, n=1.1, rs=0.1):
    return n*0.02585*math.log(i/Is+1) + rs*i
def solve(pout, vbus=24.0, rptc=0.11, part="THL"):
    p = pin(pout, part); i = p/vbus
    for _ in range(50):
        v = vbus - i*(2*0.05 + rptc + 2*0.31 + 0.15) - vd(i)
        i = p/v
    return p, v, i
OWN = 0.010 + 0.0045 + 0.0003 + 0.00007   # bleed 12 V/1.2k, LED, fuse supply, UVLO divider
states = [("idle, nothing plugged", 0.0, 12.0), ("instrument at rest", 0.212, 12.0), ("typical play", 0.360, 12.0),
          ("clamp-legal worst", 0.579, 12.0), ("fuse at its highest limit", 0.957, 12.27)]
for part in ("THL", "THN"):
    print(part)
    for name, iinst, vo in states:
        pout = (iinst+OWN)*vo
        for vbus, rptc in ((24.0, 0.11), (22.8, 0.25), (25.2, 0.05)):
            p, v, i = solve(pout, vbus, rptc, part)
            print(f"  {name:28} bus {vbus:4.1f}  Pout {pout:5.2f} W  Pin {p:5.2f} W  Vin {v:5.2f} V  Iin {i*1e3:5.0f} mA  Rneg {v*v/p:5.0f} ohm  +12V {i*1e3+24:4.0f} mA  -12V {i*1e3+15:4.0f} mA")
print("off: THL 3 mA + divider %.2f mA; THN 2.5 mA" % (24/200e3*1e3))
