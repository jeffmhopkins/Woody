#!/usr/bin/env python3
"""The module's power board laid out by hand (ADR 0027, ADR 0030, ADR 0032, issue #61).
NO ROUTER OF ANY KIND IS CALLED: the module CAD places the connectors, PLACE below places
every other part, and every track and via is written out in the functions under it.

    python3 hardware/boards/module-power/module_power_layout.py   # writes module-power.kicad_pcb
    python3 tools/pcb.py check hardware/boards/module-power

THE RECORD of this board's copper. Run twice it writes the same board.

THE FRAME is the panel's: x across the panel from its left edge, y UP from its bottom edge,
mm, seen from the front. The FRONT face (toward the panel) is F.Cu, the REAR face B.Cu.
"North" below is +y. A track is written as the points it turns at, each step along x, along
y or at 45 degrees; P(ref, pad) is a pad's centre as the board has it, so a line that ends on
a pad cannot drift off it.

THE FOUR LAYERS
  F.Cu    the breath pair with ground beside it; the lines that must pass under U-ISO or
          under another line (ISO_12V from the converter to the fuse, the converter's feed
          pair under J-LINK, the toggle's two lines, the hops round U-RX); the few parts
          that stand on the front.
  In1.Cu  return plane, in three regions (below).
  In2.Cu  the same three regions again: nearly every part is on the rear, so the rear
          layer's reference is In2, and a rail here is never more than a short wide track.
          (The brief suggested power pours on In2; a second return plane serves this board
          better, and tools/pcb.py holds every rear track to a reference with no split.)
  B.Cu    the parts, the rails, the SPI lines.

THE THREE REGIONS of both inner layers (layout.yaml planes:, islands:)
  GND      the rack's 0 V: the right of the board, the SPI corridor, J-LINK, the etherCON.
  ISO_RTN  the converter's OUTPUT return, bottom left: U-ISO's output row, the fuse, the
           reservoir, the LED header. It meets GND at ONE place, NT-ISO between the
           etherCON's contacts 1 and 3 (umbilical-switch.md, The isolated return's tie).
  ISO_INN  the converter's INPUT return (-Vin, which is the rack's -12 V after the filter),
           top left: U-ISO's input row and the filter's converter side.
  Nothing is poured under U-ISO between its two pin rows on any layer, and nothing at all
  is on the rear layer under it but its own six pads (Traco: no traces under the converter).

WHERE EVERYTHING STANDS, AND WHY
  bottom left   the instrument's supply after the converter: U-FUSE with its programming
                parts round it, the clamp and the TVS between it and the etherCON, the
                reservoir on the front.
  bottom middle the etherCON. Its contacts interleave the two sides at 1.27 mm, so the
                supply leaves NORTH of the contacts on the rear, the SPI lines leave SOUTH
                through U-ESD-SPI, and the breath pair leaves EAST on the front.
  right         the rack's rails: the power header, then a row of PTCs, a row of diodes,
                the two reservoirs.
  middle        the SPI receiver in the corridor between U-ISO and the power header.
  top left      the converter's input filter, the signal flowing one way: the common-mode
                choke, the 22 uH, the bulk, the converter.
"""
import json
import math
import os
import sys

import pcbnew
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import pcb          # noqa: E402  frames, the sheet's netlist, the silkscreen helpers; nothing that routes
import pcb_hand     # noqa: E402  the zone fill in its own process
import pcb_main     # noqa: E402  zones
import pcb_module   # noqa: E402  the module CAD's exports, the fixed parts, the planes

NAME = "module-power"
OUT = os.path.join(HERE, NAME + ".kicad_pcb")
F, B = pcbnew.F_Cu, pcbnew.B_Cu
SIG, VIA = 0.2, (0.6, 0.3)          # layout.yaml rules: track; via, via_drill
PV = (0.8, 0.4)                     # a via on a supply path
R, FR = "rear", "front"

# ---- placement ---------------------------------------------------------------------------
# ref: (x, y, face, pad, (dx, dy)) - the part's centre, its face, and the direction in which
# the named pad lies from the centre: the turn is whichever of the four puts it there.
N_, S_, E_, W_ = (0, 1), (0, -1), (1, 0), (-1, 0)
AT = "pad"                          # a sixth field: x, y are where the named PAD stands, not the centre
UX, UY = 9.4, 25.0                  # U-FUSE
PLACE = {
    # the instrument's supply, after the converter (rear, bottom left)
    "U3": (UX, UY, R, "1", (2.275, -2.9)),
    "D5": (14.0, 32.75, R, "1", N_, AT), "D6": (17.6, 32.75, R, "1", N_, AT),
    "R11": (14.0, 35.6, R, "1", E_, AT), "C14": (17.6, 35.2, R, "1", S_, AT),
    "C13": (9.5, 30.175, R, "1", S_, AT), "R9": (8.0, 31.0, R, "1", E_, AT), "R10": (5.7, 29.525, R, "1", E_, AT),
    "C12": (11.5, 19.3, R, "1", N_), "R5": (15.2, 19.4, R, "1", N_),
    "R6": (12.35, 15.95, R, "2", W_, AT), "R7": (10.9, 15.95, R, "1", N_, AT), "R8": (5.925, 20.2, R, "1", E_, AT),
    "C11": (9.1, 22.2, FR, "1", E_, AT), "C10": (19.15, 43.1, FR, "1", E_, AT), "C9": (5.75, 49.05, FR, "1", S_, AT),
    "NT1": (22.075, 27.11, FR, "2", W_),
    # the SPI receiver
    "U5": (25.885, 25.25, R, "1", (1.137, 0.95), AT),
    "R12": (28.2, 42.0, R, "1", W_, AT), "R13": (28.2, 43.4, R, "1", S_, AT), "C16": (28.2, 46.5, R, "1", W_, AT),
    "R15": (30.6, 40.3, R, "1", W_, AT), "R16": (30.6, 43.45, R, "1", S_, AT), "C17": (30.6, 48.0, R, "1", W_, AT),
    "R19": (33.3, 46.5, R, "1", E_, AT), "C18": (31.35, 49.5, R, "1", E_, AT),
    "U4": (30.6, 53.3, R, "1", (-1.55, -0.75)),
    "R18": (32.65, 51.0, R, "1", W_, AT), "C15": (35.3, 52.55, R, "1", S_, AT),
    "R20": (28.3, 55.8, R, "1", S_, AT), "R17": (32.0, 57.0, R, "1", S_, AT), "R14": (33.8, 59.175, R, "1", S_, AT),
    # the rack's rails
    "F1": (39.2, 53.4, R, "1", S_), "F2": (43.3, 53.4, R, "1", S_), "F3": (47.3, 53.4, R, "1", S_),
    "D1": (39.2, 60.3, R, "1", N_), "D2": (43.3, 60.3, R, "1", N_), "D3": (47.3, 60.3, R, "1", S_),
    "C1": (42.8, 68.4, R, "1", W_), "C2": (42.8, 75.8, R, "1", W_),
    "U1": (36.2, 69.0, R, "1", (-0.95, 1.14)), "C3": (35.25, 72.2, R, "1", E_, AT),
    "C4": (32.9, 67.69, R, "1", S_, AT), "R1": (30.9, 67.69, R, "1", S_, AT),
    # the converter's input
    "L1": (13.2, 76.0, R, "1", (3.75, 1.27)), "L2": (4.9, 75.5, R, "1", N_), "C5": (19.5, 76.0, R, "1", N_),
    "C6": (14.2, 67.8, R, "1", E_), "C8": (14.2, 64.0, FR, "1", E_),
    "Q1": (4.25, 66.36, R, "1", (0.95, -0.94), AT), "R3": (5.75, 64.71, R, "1", S_, AT), "R4": (7.21, 66.36, R, "1", S_, AT),
    "C7": (8.67, 66.36, R, "1", S_, AT), "R2": (7.2, 64.525, FR, "1", S_, AT),
}

CU, VIAS = [], []                   # (net, [points], width, layer), (net, x, y, (pad, drill))
PADS = {}                           # (ref, pad) -> (x, y), filled once the parts stand


def P(ref, pad, dx=0.0, dy=0.0):
    x, y = PADS[(ref, str(pad))]
    return (round(x + dx, 4), round(y + dy, 4))


def T(net, pts, w=SIG, face=B):
    """A track through the points given. A point may be ("x", v) or ("y", v): from the
    last point straight along the other axis to that x or y; ("dx", v) or ("dy", v): at 45
    degrees until x or y is v, turning toward the NEXT point's side; a plain (x, y) must
    lie on a line of 0, 45 or 90 degrees from the last."""
    out = [tuple(pts[0])]
    for i, p in enumerate(pts[1:], 1):
        x0, y0 = out[-1]
        if p[0] == "x":
            q = (p[1], y0)
        elif p[0] == "y":
            q = (x0, p[1])
        elif p[0] in ("dx", "dy"):
            d = abs(p[1] - (x0 if p[0] == "dx" else y0))
            s = p[2]                 # the other axis's direction, +1 or -1
            q = (p[1], y0 + s * d) if p[0] == "dx" else (x0 + s * d, p[1])
        else:
            q = tuple(p)
        ddx, ddy = abs(q[0] - x0), abs(q[1] - y0)
        if not (ddx < 1e-6 or ddy < 1e-6 or abs(ddx - ddy) < 1e-6):
            raise SystemExit(f"module_power_layout: {net}: ({x0}, {y0}) to {q} is not at 0, 45 or 90 degrees")
        if ddx > 1e-6 or ddy > 1e-6:
            out.append((round(q[0], 4), round(q[1], 4)))
    CU.append((net, out, w, face))
    return out[-1]


def via(net, x, y, size=VIA):
    VIAS.append((net, round(x, 4), round(y, 4), size))
    return (x, y)


POS, RTN, V12, GND = "/UMBILICAL_POS12", "/ISO_RTN", "/ISO_12V", "/GND"
US, IS, RE, SP = "/umbilical-switch/", "/instrument-supply/", "/rail-entry/", "/spi-receive/"


def gnd(ref, pad, to, w=0.3, size=VIA, net=GND):
    """A pad's short track to its via into the planes."""
    a = P(ref, pad)
    to = (a[0] if to[0] is None else to[0], a[1] if to[1] is None else to[1])     # None: straight out from the pad on that axis
    T(net, [a, to], w)
    via(net, *to, size)


def supply_out():
    """THE INSTRUMENT'S SUPPLY, from U-ISO's output row to the etherCON (umbilical-switch.md).
    ISO_12V runs on the FRONT from the converter's pin 3 past C-ISO-OUTC and down to one via
    beside U-FUSE's IN pins, with the reservoir C-ISO-OUT on a branch; the fuse's OUT pins,
    the clamp D-UMB-CLAMP and the TVS stand in a row toward the etherCON's contact 6, and the
    two supply lines run NORTH of the contacts on the rear, the return between contacts 2
    and 4. Every ISO_RTN pad stands in the rear pour over the island on both inner layers."""
    # the etherCON's contact 6 to the TVS and the clamp, one straight lane
    T(POS, [P("J1", 6), ("y", 32.0), ("dy", 32.75, -1), ("x", P("D5", 1)[0])], 1.0)
    T(POS, [P("U3", 16), ("y", 31.0), ("dy", 31.9, 1), ("x", 13.8)], 0.3)       # the fuse's two OUT pins, each its own line into the clamp's pad
    T(POS, [P("U3", 15), ("y", 31.5), ("dy", 32.6, 1), ("x", 13.8)], 0.3)
    T(POS, [P("D5", 1), P("R11", 1)], 0.3)
    T(POS, [P("D6", 1), P("C14", 1)], 0.3)
    # the return: contact 3, north between contacts 2 and 4, to the TVS's other pad and the planes
    T(RTN, [P("J1", 3), ("y", 30.65), ("dy", 31.15, -1), ("x", 21.6), ("dy", 28.75, -1), ("x", 15.9)], 0.9)
    via(RTN, 15.9, 28.75, PV)
    T(RTN, [P("NT1", 1), P("J1", 3)], 0.5, F)                                   # NT-ISO: the one join, between contacts 1 and 3
    T(GND, [P("NT1", 2), P("J1", 1)], 0.5, F)
    T(RTN, [P("U3", 5), ("y", 23.4)], 0.3)                                      # the fuse's middle return pin into its pad; the end ones stand in the pour
    # the fuse's programming parts, each within 3 mm of its pin
    T(US + "LED_A", [P("R11", 2), ("x", 7.725), P("J4", 1)])
    T(US + "LED_A", [P("U3", 14), ("y", P("R11", 2)[1])])
    T(US + "DVDT", [P("U3", 12), ("y", 28.95), ("dy", 29.375, 1), P("C13", 1)])
    T(US + "ILIM", [P("U3", 11), ("y", 28.95), ("dy", 29.375, -1), P("R9", 1)])
    T(US + "IMON", [P("U3", 10), ("y", 28.95), ("dy", 29.525, -1), P("R10", 1)])
    T(US + "MODE", [P("U3", 6), ("y", 21.0), ("dy", 20.2, -1), P("R8", 1)])
    T(US + "UVLO", [P("U3", 3), ("y", 17.4), ("dy", 16.875, 1), P("R7", 1)])
    T(US + "UVLO", [P("R7", 1), P("R6", 2)])
    # ISO_12V on the rear: the IN pins straight into C-FUSE-IN, then the via, the bleeder and the divider
    T(V12, [P("U3", 1), ("y", 20.55)], 0.3)
    T(V12, [P("U3", 2), ("y", 20.55)], 0.3)
    gnd("C12", 2, (None, 17.2), 0.3, VIA, RTN)                                  # its pocket of the pour is closed by the divider's lines
    T(V12, [(11.9, 20.55), ("x", P("R5", 1)[0])], 0.4)
    via(V12, 13.8, 20.55, PV)
    T(V12, [(13.8, 20.55), ("y", P("R6", 1)[1])], 0.3)
    # ISO_12V on the front: U-ISO pin 3, C-ISO-OUTC, down between the etherCON's two posts, the via
    T(V12, [P("U2", 3), ("y", 42.4), ("dy", 43.1, -1), P("C10", 1)], 1.0, F)
    T(V12, [P("C10", 1), ("y", 39.0), ("dy", 37.6, -1), ("y", 28.65), ("dx", 13.8, -1), ("y", 20.55)], 1.0, F)
    T(V12, [(13.8, P("C11", 1)[1]), P("C11", 1)], 1.0, F)
    T(RTN, [P("C10", 2), ("y", 35.5)], 0.8, F)
    via(RTN, 16.2, 36.8, PV)
    via(RTN, 16.2, 35.5, PV)
    # C-ISO-Y, the one part across the barrier: from pin 5's side up the front, to ISO_INP by R-REM-PU
    T(RTN, [P("U2", 5), ("dx", P("C9", 1)[0], 1), P("C9", 1)], 0.8, F)
    T(IS + "ISO_INP", [P("C9", 2), ("y", 71.3)], 0.3, F)
    via(IS + "ISO_INP", 5.75, 71.3)
    T(IS + "ISO_INP", [(5.75, 71.3), ("y", 73.25)], 0.3)
    via(IS + "ISO_INP", 5.75, 63.75)
    T(IS + "ISO_INP", [(5.75, 63.75), P("R3", 1)], 0.3)


def spi():
    """THE SPI LINES (spi-receive.md). They leave the etherCON SOUTH on the rear, through
    U-ESD-SPI within 3 mm of the contacts, run east and then north up the corridor in the
    order the turn gives them (SCLK, MOSI, CS from the west), each through its series
    resistor and capacitor, and pass UNDER U-RX between its two pin rows so that each input
    is entered from inside and each output leaves outward: no line crosses another."""
    S, M, C = "/SCLK", "/MOSI", "/CS_MOD"
    T(S, [P("J1", 5), P("U5", 1)])
    T(S, [P("U5", 1), ("x", 30.0), ("dx", 32.4, 1), ("y", 37.0), ("dx", 28.2, 1), P("R12", 1), P("R13", 1)])
    T(M, [P("J1", 4), ("y", 22.9), ("dy", 22.5, 1), ("x", 27.85), ("dx", 32.8, 1), ("y", 37.17), ("dx", 30.6, 1), P("R15", 1), P("R16", 1)])
    T(M, [(P("J1", 4)[0], P("U5", 3)[1]), P("U5", 3)])
    T(C, [P("J1", 2), ("y", 26.3), ("dy", 25.6, -1), ("y", 22.3), ("dy", 21.9, 1), ("x", 27.85), ("dx", 33.2, 1),
          ("y", 38.0), ("dx", 33.3, 1), ("y", 49.5), ("dx", 32.65, 1), P("R18", 1)])
    T(C, [(21.375, P("U5", 4)[1]), P("U5", 4)])
    gnd("U5", 2, (27.3, None))
    gnd("U5", 6, (22.35, None))
    T(GND, [(29.6, 42.0), (29.6, 40.85)], 0.3)
    via(GND, 29.6, 40.85)
    gnd("R15", 2, (None, 41.5))
    T(GND, [(29.55, 46.5), (29.55, 49.5)], 0.3)             # C-RX-SCLK and C-RX-CS share a via between them
    via(GND, 29.55, 47.9)
    T(GND, [(32.3, 48.0), (32.3, 49.2)], 0.3)
    via(GND, 32.3, 49.2)
    T(SP + "SCLK_F", [P("R13", 2), ("y", 49.7), ("dx", 30.1, 1), ("y", 52.25), ("dy", 52.55, -1), P("U4", 1)])
    T(SP + "MOSI_F", [P("R16", 2), ("y", 53.25), ("dy", 53.55, -1), P("U4", 3)])
    T(SP + "CS_F", [(31.35, 46.5), ("y", 50.4), ("dx", 31.1, 1), ("y", 53.25), ("dy", 53.55, 1), P("U4", 6)])
    T(GND, [P("U4", 4), ("x", 29.9), ("dx", 30.45, 1)])
    via(GND, 30.45, 54.6)
    # 3V3: pin 8, its capacitor, CS's pull-up, and north to the regulator
    T("/3V3", [P("U4", 8), ("x", P("C15", 1)[0])], 0.3)
    T("/3V3", [P("R18", 2), ("y", 55.6), ("dy", 56.1, 1), ("y", 66.0), ("dx", P("U1", 5)[0], 1), ("y", 67.69)], 0.3)
    gnd("C15", 2, (None, 55.3))
    # the outputs, each through its 220 R, to J-LINK from the east: CS under the bottom row and
    # round to pin 9 from the west, MOSI straight into pin 12, SCLK between the rows to pin 11
    T(SP + "MOSI_Y", [P("U4", 5), ("x", 32.95), ("dx", 33.2, 1), ("y", 55.0), ("dx", 32.0, 1), P("R17", 1)])
    T(SP + "SCLK_Y", [P("U4", 7), ("x", 33.5), ("dx", 33.8, 1), P("R14", 1)])
    T(SP + "CS_Y", [P("U4", 2), ("x", 28.25), ("dx", 27.95, 1), ("y", 54.6), ("dx", 28.3, 1), P("R20", 1)])
    T("/MOSI_B", [P("R17", 2), ("y", 64.75), ("dy", 65.15, -1), P("J2", 12)])
    T("/SCLK_B", [P("R14", 2), ("y", 66.02), ("dy", 66.42, -1), ("x", 25.25), P("J2", 11)])
    T("/CS_B", [P("R20", 2), ("y", 63.5), ("dy", 63.85, -1), ("x", 22.9), ("dy", 64.45, -1), ("y", 66.01), P("J2", 9)])


def breath():
    """THE BREATH PAIR, on the front and nowhere else: from the etherCON's contacts 8 and 7
    east, then north up the board's right-hand side and west along its top edge to J-LINK's
    pins 2 and 1, 0.4 mm centre to centre, a ground track either side stitched to the planes
    where the rear leaves room. Nothing else is on the front beside it; what crosses it
    (the rails, the converter's feed) crosses on the rear, two planes away."""
    T("/BREATH_SENSE", [P("J1", 8), ("x", 33.8), ("dx", 39.0, 1), ("y", 77.45), ("dy", 77.85, -1), P("J2", 2)], SIG, F)
    T("/AGND_SENSE", [P("J1", 7), ("x", 29.3), ("dy", 29.25, 1), ("x", 33.966), ("dx", 39.4, 1), ("y", 78.65), ("dy", 79.05, -1),
                      ("x", 25.18), P("J2", 1)], SIG, F)
    T(GND, [(38.4, 35.6), ("y", 74.55)], SIG, F)
    T(GND, [(40.0, 64.7), ("y", 72.5)], SIG, F)
    for y in (35.6, 40.0, 44.0, 48.0, 64.7, 74.55):
        via(GND, 38.4, y)
    for y in (64.7, 66.5, 70.5, 72.5):
        via(GND, 40.0, y)


def rails():
    """THE RACK'S RAILS (rail-entry.md): from the power header north under its own body, a
    row of PTCs, a row of diodes, the reservoirs. -12 V's branch to the converter runs up the
    header's west side; the converter's feed pair (ISO_FEED, N12_BUS) goes to the front at two
    vias and passes under J-LINK's bottom row to the filter."""
    NB, PB = "/N12_BUS", RE + "P12_BUS"
    T(NB, [P("J3", 1), P("J3", 2)], 0.8)
    T(PB, [P("J3", 9), P("J3", 10)], 0.8)
    T(NB, [P("J3", 1), ("x", 38.0), ("dx", 36.8, 1), ("y", 61.4), ("dy", 61.7, -1), ("x", 35.65)], 0.8)
    via(NB, 35.65, 61.7, PV)
    T(NB, [(35.65, 61.7), ("x", 21.75), ("dx", 20.95, 1), ("y", 74.6)], 1.0, F)
    via(NB, 20.95, 74.6, PV)
    T(NB, [(20.95, 74.6), ("x", P("L1", 2)[0])], 0.8)
    T(NB, [P("J3", 2), ("x", 45.9), ("dx", 46.5, 1), ("y", 48.5), ("dx", 47.3, 1), P("F3", 1)], 0.8)
    T(PB, [P("J3", 9), ("x", 39.9), ("dx", 39.7, 1), ("y", P("F1", 1)[1])], 0.8)
    T(PB, [P("J3", 10), ("x", 45.1), ("dx", 45.3, 1), ("y", 48.6), ("dx", 44.4, 1), ("y", P("F2", 1)[1])], 0.8)
    T(RE + "ISO_F", [P("F1", 2), P("D1", 2)], 1.0)
    T(RE + "P12_F", [P("F2", 2), P("D2", 2)], 0.8)
    T(RE + "N12_F", [P("F3", 2), P("D3", 1)], 0.8)
    T("/ISO_FEED", [(39.2, 63.0), ("x", 35.65)], 1.0)
    via("/ISO_FEED", 35.65, 63.0, PV)
    T("/ISO_FEED", [(35.65, 63.0), ("x", 22.6), ("dx", 22.2, 1), ("y", 77.35)], 1.0, F)
    via("/ISO_FEED", 22.2, 77.35, PV)
    T("/ISO_FEED", [(22.2, 77.35), ("x", P("L1", 1)[0])], 0.8)
    # +12 V: the diode, the reservoir, the regulator's input, and to J-LINK pin 6 on the front
    T("/P12", [P("D2", 1), ("y", 64.5), ("dx", 41.2, 1), ("y", P("C1", 1)[1])], 0.75)
    T("/P12", [(38.7, P("C1", 1)[1]), ("y", 71.0), ("dy", 72.2, -1), P("C3", 1)], 0.5)
    via("/P12", 37.5, 72.2, PV)
    T("/P12", [(37.5, 72.2), ("dy", 72.77, -1), P("J2", 6)], 0.6, F)
    T("/P12", [P("U1", 1), ("y", 72.2)], 0.3)
    gnd("U1", 2, (None, 69.0))
    T(GND, [P("C3", 2), ("x", 32.4), ("dy", 71.7, -1)], 0.3)
    via(GND, 31.9, 71.7)
    gnd("C4", 2, (None, 70.8))
    gnd("R1", 2, (None, 70.5))
    gnd("C1", 2, (None, 70.2), 0.8, PV)
    gnd("C2", 1, (37.4, None), 0.8, PV)
    # -12 V: up the east edge, the lane between the two reservoirs, J-LINK pin 8
    T("/N12", [P("D3", 2), ("y", 64.6), ("dx", 48.0, 1), ("y", 73.1), ("dy", 73.6, -1), ("x", 29.89), P("J2", 8)], 0.8)
    T("/N12", [(46.5, 73.6), ("y", P("C2", 2)[1])], 0.8)
    # 3V3: the regulator's output, its capacitor and bleeder on the lane to J-LINK pin 10
    T("/3V3", [(P("U1", 5)[0], 67.69), P("J2", 10)], 0.3)


def converter_in():
    """THE CONVERTER'S INPUT (instrument-supply.md), one way: the feed pair's two vias, C-ISO-PRE
    across them, L-CM-ISO, L-ISO-DM, the bulk, U-ISO's pins 1 and 2 - reached on the FRONT,
    because nothing may run on the rear under the converter. The toggle's two lines come under
    U-ISO on the front to Q-REMOTE's parts beside pin 6."""
    INP, INN, CMP = IS + "ISO_INP", IS + "ISO_INN", IS + "ISO_CMP"
    T(CMP, [(P("L1", 4)[0], 77.4), ("x", 5.5)], 0.9)
    T(INP, [(6.4, P("L2", 2)[1]), ("x", 9.0), ("dy", 71.6, 1), ("x", 14.8), ("dy", 69.9, 1), ("y", P("C6", 1)[1])], 1.0)
    T(INP, [P("U2", 1), ("y", 65.3)], 1.0, F)
    via(INP, 16.74, 65.3, PV)
    T(INP, [(16.74, 65.3), ("y", P("C6", 1)[1])], 1.0)
    T(INP, [(16.74, 64.0), P("C8", 1)], 0.4, F)
    T(INN, [P("U2", 2), ("y", 65.3)], 1.0, F)
    via(INN, 11.66, 65.3, PV)
    T(INN, [(11.66, 65.3), ("y", P("C6", 2)[1])], 1.0)
    T(INN, [(11.66, 64.0), P("C8", 2)], 0.4, F)
    gnd("L1", 3, (11.3, None), 0.8, PV, INN)
    # the toggle: SW_RTN from W-SW-B to R-REM-SER on the front, REM_G from W-SW-A to the gate's parts
    T(IS + "SW_RTN", [P("TP2", 1), ("y", 49.2), ("dy", 50.0, -1), ("y", 58.2), ("dy", 58.6, -1), ("x", 7.6), ("dx", 7.2, 1), P("R2", 1)], SIG, F)
    T(IS + "REM_G", [P("TP1", 1), ("dx", 36.4, 1), ("y", 58.8), ("dy", 59.2, -1), ("x", 9.07), ("dx", 8.67, 1), ("y", 64.4)], SIG, F)
    via(IS + "REM_G", 8.67, 64.4)
    T(IS + "REM_G", [(8.67, 64.4), P("C7", 1)])
    T(IS + "REM_G", [P("C7", 1), P("Q1", 1)])
    qx = P("Q1", 3)[0]
    T(IS + "REMOTE", [P("U2", 6), ("y", 63.6), ("dx", qx, 1), ("y", 64.9)], SIG, F)
    via(IS + "REMOTE", qx, 64.9)
    T(IS + "REMOTE", [(qx, 64.9), P("Q1", 3)])
    gnd("Q1", 2, (None, 65.0), 0.3, VIA, INN)
    T(INN, [P("R4", 2), ("x", P("C7", 2)[0])], 0.3)
    gnd("C7", 2, (None, 69.3), 0.3, VIA, INN)
    T(INN, [P("R2", 2), ("y", 68.5), ("dy", 69.3, 1), (8.67, 69.3)], 0.3, F)


def copper():
    """Every track and via, stage by stage."""
    supply_out()
    spi()
    breath()
    rails()
    converter_in()


def seat(board, fps):
    """Each PLACE part on its face at the turn that puts its named pad where PLACE says."""
    for ref, (x, y, face, pad, (dx, dy), *at) in PLACE.items():
        fp = fps[ref]
        best = None
        for rot in (0, 90, 180, 270):
            pcb.place(board, fp, *pcb.to_pcb(x, y), rot, face == R) if best is None and rot == 0 else fp.SetOrientationDegrees(rot)
            px, py = pcb_hand.body_xy(fp.FindPadByNumber(str(pad)).GetPosition())
            ox, oy = px - x, py - y
            score = (ox * dx + oy * dy) / (math.hypot(ox, oy) * math.hypot(dx, dy))
            if best is None or score > best[0] + 1e-6:
                best = (score, rot)
        if best[0] < 0.9:
            raise SystemExit(f"module_power_layout: no turn puts {ref}'s pad {pad} toward {(dx, dy)} (best {best[0]:.2f})")
        fp.SetOrientationDegrees(best[1])
        if at:
            px, py = pcb_hand.body_xy(fp.FindPadByNumber(str(pad)).GetPosition())
            fp.SetPosition(pcb.V(*pcb.to_pcb(2 * x - px, 2 * y - py)))


def draw_copper(board):
    def net(n):
        ni = board.FindNet(n)
        if ni is None:
            raise SystemExit(f"module_power_layout: no net {n}")
        return ni
    for n, pts, w, face in CU:
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcb.V(*pcb.to_pcb(*a)))
            t.SetEnd(pcb.V(*pcb.to_pcb(*b)))
            t.SetWidth(pcb.MM(w))
            t.SetLayer(face)
            t.SetNet(net(n))
            board.Add(t)
    for n, x, y, (pad, drill) in VIAS:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcb.V(*pcb.to_pcb(x, y)))
        v.SetWidth(pcbnew.F_Cu, pcb.MM(pad))
        v.SetDrill(pcb.MM(drill))
        v.SetLayerPair(F, B)
        v.SetNet(net(n))
        board.Add(v)


def main():
    lay = pcb.layout_yaml(HERE)
    lay["parts"] = {}                       # this script seats them: layout.yaml carries no placement
    lay["_partial"] = True                  # pcb_module.build leaves the unplaced parts to seat()
    board, fps, netinfo, lay, comps, outline = build(lay)
    for fp in board.GetFootprints():
        for q in fp.Pads():
            PADS[(fp.GetReference(), q.GetNumber())] = pcb_hand.body_xy(q.GetPosition())
    copper()
    draw_copper(board)
    finish(board, lay, comps)


def build(lay):
    """pcb_module.build with this script's parts kept: it seats the CAD's own parts, the
    outline, the keep-outs and the zones; a part it does not place it would take off the
    board, so PLACE's are seated first through layout.yaml's own `parts:` key."""
    lay = dict(lay)
    lay.pop("_partial")
    # a first pass with every part at the origin, to learn each one's turn
    probe = pcb.new_board(HERE, lay, {"thickness": 1.6})
    comps, nets = pcb.sheet_netlist(os.path.join(HERE, NAME + ".kicad_sch"))
    _, pf = pcb.load_parts(probe, comps, nets, lay.get("not_on_board") or {})
    seat(probe, pf)
    lay["parts"] = {ref: [round(v, 4) for v in pcb_hand.body_xy(pf[ref].GetPosition())] + [pf[ref].GetOrientationDegrees()]
                    + (["rear"] if v[2] == R else []) for ref, v in PLACE.items()}
    return pcb_module.build(HERE, lay)


def silk(board, lay, comps):
    """The rear face says what the board is and how it is wired: the title, the rack
    header's -12 V end (a bold bar and RED STRIPE across the end the cable's stripe
    goes to, -12V and +12V beside their rows), then tools/pcb_silk.py's references,
    connector names and pin 1 dots, the wire pads' names on both faces (layout.yaml
    silk: wires:),
    and last the isolation barrier as a dashed line down the middle of the moat on
    both faces, broken wherever a pad, a part or a legend already stands."""
    import pcb_silk
    from shapely.geometry import LineString, Polygon, box
    at = lambda x, y: pcb.to_pcb(x, y)
    pcb._TWB[0] = board
    pcb.silk_text(board, lay["silk"]["title"], *at(30.5, 17.6))
    pcb.silk_text(board, f"rev {lay['silk']['rev']}  {lay['silk']['date']}", *at(30.5, 15.9))
    rear = pcb_silk.Face(board, lay, False)

    def seg(face, a, b, w):
        s = pcbnew.PCB_SHAPE(board)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.F_SilkS if face.top else pcbnew.B_SilkS)
        s.SetStart(pcb.V(*a))
        s.SetEnd(pcb.V(*b))
        s.SetWidth(pcb.MM(w))
        board.Add(s)
        face.added.append(LineString([a, b]).buffer(w / 2))

    # the rack header: which end is -12 V
    j3 = board.FindFootprintByReference("J3")
    x0, y0, x1, y1 = rear.body(j3).bounds                      # PCB mm: y1 is the pin 1 end
    bar = (x0 + 0.3, y1 + 0.75), (x1 - 0.3, y1 + 0.75)
    if not rear.free(LineString(bar).buffer(0.3), margin=0.2):
        sys.exit("module_power_layout: no room for the -12 V bar at J3's pin 1 end")
    seg(rear, *bar, 0.6)
    pin = {p.GetNumber(): pcbnew.ToMM(p.GetPosition().y) for p in j3.Pads()}
    for text, target in (("RED STRIPE", box(x0, y1 + 0.4, x1, y1 + 1.1)),
                         ("-12V", box(x0, pin["1"] - 0.5, x1, pin["1"] + 0.5)),
                         ("+12V", box(x0, pin["9"] - 0.5, x1, pin["9"] + 0.5))):
        got = rear.place(text, j3, reach=2.5, own=None, target=target, angles=(0,))
        if got is None:
            sys.exit(f"module_power_layout: no clear place for {text!r} at J3")
        rear.text(text, *got)

    # the wire pads, on both faces: the wires come from the panel side and are
    # soldered on the rear. layout.yaml silk: wires:
    front = pcb_silk.Face(board, lay, True)
    for ref, legend in sorted(lay["silk"]["wires"].items()):
        fp = board.FindFootprintByReference(ref)
        for num, text in sorted(legend.items()):
            b = next(p for p in fp.Pads() if p.GetNumber() == str(num)).GetBoundingBox()
            pad = box(*(pcbnew.ToMM(v) for v in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom())))
            for f in (rear, front):
                got = next((g for g in (f.place(text, fp, reach=r, own=None, target=pad) for r in (1.5, 2.5, 4.0)) if g), None)
                if got is None:
                    sys.exit(f"module_power_layout: no clear place for {text!r} at {ref} on the {'front' if f.top else 'rear'}")
                f.text(text, *got)

    left = pcb_silk.complete(board, lay, comps)
    if left:        # not fatal: the fab layer carries every reference, and README.md lists these
        print(f"module_power_layout: NOT on the silkscreen for want of room - {', '.join(left)}")

    # the barrier: the middle of the moat round the ISO_RTN island, dashed
    isl = next(i for i in lay["islands"] if i["net"] == "/ISO_RTN")
    ring = Polygon([at(*q) for q in isl["outline"]]).buffer(isl["moat"] / 2, join_style=2).exterior
    for top in (False, True):
        f = pcb_silk.Face(board, lay, top)
        d, n = 0.0, 0
        while d + 1.2 <= ring.length:
            a, b = ring.interpolate(d), ring.interpolate(d + 1.2)
            g = LineString([a, b])
            if f.free(g.buffer(0.1), margin=0.2):
                seg(f, (a.x, a.y), (b.x, b.y), 0.2)
                n += 1
            d += 2.0
        print(f"module_power_layout: isolation barrier, {n} dash(es) on the {'front' if top else 'rear'} silkscreen")


def finish(board, lay, comps):
    tb = board.GetTitleBlock()
    tb.SetTitle(lay["silk"]["title"])
    tb.SetRevision(lay["silk"]["rev"])
    tb.SetDate(lay["silk"]["date"])
    silk(board, lay, comps)
    pcb.silk_off_vias(board)
    for fp in board.GetFootprints():        # the library's silk strokes at the board house's least line
        for g in fp.GraphicalItems():
            if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and g.GetClass() == "PCB_SHAPE":
                g.SetWidth(max(g.GetWidth(), pcb.MM(lay["fab"]["silk_line_min"])))
    pcbnew.SaveBoard(OUT, board)
    pcb_hand.fill(OUT)
    j = json.load(open(os.path.join(HERE, NAME + ".kicad_pro")))
    pcb.set_net_classes(j, lay)
    j["board"]["design_settings"]["rule_severities"]["lib_footprint_mismatch"] = "ignore"
    json.dump(j, open(os.path.join(HERE, NAME + ".kicad_pro"), "w"), indent=2)
    pcb.set_stackup(OUT, lay["fab"], 1.6, lay.get("stackup"))
    print(f"module_power_layout: wrote {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    main()
