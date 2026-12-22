#!/usr/bin/env python3
"""THE MODULE'S CV BOARD, LAID OUT BY HAND (ADR 0030, ADR 0032 point 14, issue #61).

    python3 hardware/boards/module-cv/module_cv_layout.py           # writes module-cv.kicad_pcb
    python3 hardware/boards/module-cv/module_cv_layout.py --partial # a trial: parts not yet placed are left off
    python3 hardware/boards/module-cv/module_cv_layout.py --no-silk # a trial without the silkscreen step

This is the one script that makes the board. No router and no placer runs: every part's
place is a P(...) line and every track a T(...) line below, each group under a comment
that says why it is there. Two runs give the same parts, tracks, vias, fills and legends
(the file's text differs: KiCad writes fresh UUIDs). `python3 tools/pcb.py check
hardware/boards/module-cv` judges the result; `render` draws it and writes fab/.

WHAT IS NOT DECIDED HERE. The six jacks, the three pots, J-LINK, SW-BW, the outline, the
jack barrels' keep-outs and the thickness are the module CAD's
(mechanical/module/export/pcb-geometry.echo and cv-board.dxf, through tools/pcb_module.py);
the limits are layout.yaml's.

FRAME. The module's PANEL FRAME: x across the panel from its left edge, y up from its
bottom edge, mm, seen from the front. The panel side of the board is F.Cu. Every
surface-mount part is on the REAR face, B.Cu, so a part drawn here "toward E" lies toward
the right as seen from the panel, and toward the left as a builder sees the rear.

THE FOUR LAYERS.
  1  F.Cu    the through-hole parts' pads and the long lines: nothing else is on this face,
             so a line here runs straight over the parts on the rear
  2  In1.Cu  GND, one piece, no track (module-cv.kicad_dru refuses one)
  3  In2.Cu  P12A, one piece, with the lines of four nets cut in it that have no way on the outer
             faces: N12A's branches to U-QB, the AD8226 and U-BR-OUT, DAC_MOD4, DAC_ZERO
             and REF5's drop to OFFSET. All are DC or slower than audio.
  4  B.Cu    every surface-mount part and its short lines. NO POUR: every GND pad has its
             own via to layer 2 and every P12A pad its own to layer 3, so nothing on this
             face is left to stitch (ADR 0030: a hand-laid board draws its returns)
-12 V has no plane: N12A is a 0.4 mm line from R-N12's pad, on the rear to the bulk
capacitors, on the front to U-PITCH and U-QC, in layer 3 to the rest.

WHERE THINGS STAND, AND WHY (the comments below say it group by group).
  bottom left     U-QB and the four mod stages between the MOD2 and MOD1 jack rows; each
                  output's 1206 resistor, capacitor and clamp at its own jack's tip
  bottom centre   J-LINK; the rails' filter resistors at its pins 6 and 8; SPI (pins 9, 11,
                  12) straight east to the DAC on the rear, ground under it
  bottom right    the DAC with its two AVDD capacitors and the reference's capacitor at its
                  pins, the AVDD regulator beyond it at the edge
  middle right    the pitch stage: U-PITCH east of the PITCH jack, RN-PITCH and R-ISO-PITCH
                  beyond; force and sense are two lines that meet only at the jack's tip
  middle          the breath pair from J-LINK pins 1 and 2 north to the AD8226, the two
                  lines 1.55 mm apart with the input network on them; SW-BW's network
                  under the switch
  top             the breath shaper round the three pots: U-QC between OFFSET's lugs, the
                  squarer's break cells west of it, U-BR-OUT over CURVE

THE WORDS USED BELOW.
  P(ref, pad, x, y, toward)   the part on the rear with that pad's centre at (x, y) and its
                              body running from it toward N, S, E or W; for an IC, (x, y) is
                              its centre and `toward` the corner pad 1 stands in
  T(net, [points], width, face)  one line: pads ("R6.2"), places, steps ("N0.6"), runs to
                              a level ("E:x=30.2"), a change of face ("F", "B", "2" for
                              layer 3: a via where the line stands), "via" (a via, same face)
  via / stub / G              a via alone; a pad's own via a step away; the same on GND
A line that does not arrive at 0, 45 or 90 degrees stops the script: nothing here finds a
way through, and nothing is nudged to fit.
"""
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import pcbnew
from shapely.geometry import box       # noqa: E402
import pcb          # noqa: E402  frames, the sheets' netlist, the silkscreen helpers; nothing that routes
import pcb_hand     # noqa: E402  the zone fill in a process of its own
import pcb_main     # noqa: E402  zones and rule areas
import pcb_module   # noqa: E402  the module CAD's exports for this board

NAME = "module-cv"
OUT = os.path.join(HERE, NAME + ".kicad_pcb")
SIG, PWR, FINE = 0.2, 0.4, 0.2   # layout.yaml rules: track, power_track; FINE into a pad narrower than PWR
VIA, DRILL = 0.6, 0.3           # layout.yaml rules: via, via_drill

PLACE = {}        # reference -> (pad, x, y, toward): that pad's centre at (x, y), the part's body from it toward N, S, E or W
CU, VIAS = [], []  # (net, face, width, points), (net, x, y)

# ============================== HOW A LINE IS WRITTEN ============================================
DIRS = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0),
        "NE": (1, 1), "NW": (-1, 1), "SE": (1, -1), "SW": (-1, -1)}


def P(ref, pad, x, y, toward):
    PLACE[ref] = (str(pad), x, y, toward)


def T(net, pts, w=SIG, face="B"):
    """A line of `net` on a face. Its points, in order: a pad ("R6.2"), a place (x, y), a
    step from where the line stands ("N0.6", "SE0.4": a direction and a length along each
    axis), a run to a level ("E:x=30.2", "NE:y=81"), a change of face ("F" or "B": a via
    where the line stands), or a closing dogleg to a pad or place - ("hd", to) straight
    first and then the 45, ("dh", to) the 45 first. Nothing here looks for a way through:
    a line that does not arrive square stops the script."""
    CU.append((net, face, w, list(pts)))


def via(net, x, y):
    VIAS.append((net, x, y))


def stub(net, pad, d, n, w=PWR, face="B"):
    """A pad's own via: straight out of the pad toward `d`, `n` mm from its centre. The
    planes' pads each take one (GND to layer 2, P12A to layer 3), as N12A's take one to
    the trunk on the front face."""
    T(net, [pad, f"{d}{n}", "via"], w, face)


def G(pad, d, n=1.0, w=PWR):
    stub("GND", pad, d, n, w)


# ---- U-QB and the four mod stages, in the band between the MOD2 and MOD1 jack rows, left ----------
QX, QY = 10.4, 69.0           # U-QB: pins 1-7 toward the centre, pin 1 at the top
C1X, C2X = QX + 4.5, QX + 6.0  # the feedback pairs' two columns beside the pins, and their mirror
AMP_T, M_T, M_B, AMP_B = QY + 3.81, QY + 2.54, QY - 2.54, QY - 3.81   # the pins' own lines
P("U4", 1, QX, QY, "NE")
for r, c, x, s in (("R12", "C19", 1, 1), ("R15", "C21", 1, -1), ("R21", "C25", -1, 1), ("R18", "C23", -1, -1)):
    P(r, 2, QX + x * 4.5, QY + s * 4.0, "S" if s > 0 else "N")      # R-FB: its output pad on the AMP line, its other on the summing line
    P(c, 2, QX + x * 6.0, QY + s * 4.0, "S" if s > 0 else "N")      # C-FB beside it, the same two lines
P("C27", 1, C1X, QY, "E")      # U-QB's +12 V capacitor straight out of pin 4
P("C28", 1, QX - 4.5, QY, "W")  # and its -12 V capacitor out of pin 11
P("R13", 2, 20.9, AMP_T, "W")  # R-OUT-MOD1 on the AMP line, ending under J-MOD1's tip
P("R16", 2, 20.9, AMP_B, "W")  # R-OUT-MOD2, over J-MOD2's tip
P("R11", 2, 18.4, QY + 1.74, "E")   # R-IN-MOD1, at the end of its summing line
P("R14", 2, 18.4, QY - 1.74, "E")
P("R20", 2, 2.9, M_T, "N")     # R-IN-MOD4 and R-IN-MOD3 in the margin, standing away from each other on their summing lines
P("R17", 2, 2.9, M_B, "S")

# ---- each jack's three parts, on a line straight out of its tip pad --------------------------------
TL, TR = 20.67, 29.83         # the tips' two columns (pcb-geometry.echo: each barrel 4.92 from its tip)
for (c, d, x, y, s, w) in (("C22", "D3", TL, 62.5, -1, "W"), ("C26", "D5", TR, 62.5, -1, "E"),
                           ("C20", "D2", TL, 75.5, 1, "W"), ("C24", "D4", TR, 75.5, 1, "W")):
    P(c, 1, x, y + s * 2.2, w)       # C-JACK nearest the tip
    P(d, 1, x, y + s * 3.9, w)       # D-ESD beyond it
P("R19", 2, TR, 81.3, "N")     # R-OUT-MOD3 on end above its jack's two, clear of the lines that pass the jack row to its right
P("R22", 2, 27.9, 62.5, "W")   # R-OUT-MOD4 level with its tip, toward J-LINK

# ---- the DAC, right of J-LINK's SPI pins, its SPI side toward them -------------------------------
DX, DY = 35.2, 67.24          # 0.3 above J-LINK's 3V3 row: MODREF's line then clears both CS's via and the MOD4 barrel
VY = DY + 0.75                # pin 16 (VIO)
P("U2", 13, DX, DY, "SW")      # west: SCLK, SDI, SDO, VIO; north: VREF, PITCH, MOD1, MOD2; east: MOD3, GND, VDD, MOD4; south: ZERO, MODREF, spare, CS
P("R5", 1, 28.4, 67.69, "E")   # R-VIO straight out of the 3V3 pin
P("C8", 1, 32.0, VY - 0.25, "N")   # C-VIO on the line from it to pin 16
P("C9", 1, 39.0, DY - 0.89, "N")    # C-DEC-AVDD across pins 7 and 6
P("C10", 1, 40.5, DY - 0.89, "N")   # C-BULK-AVDD beside it
P("C11", 1, 34.15, DY + 2.86, "N")      # C-REF over pin 1
# ---- the supply: each rail's resistor at its pin of J-LINK ----------------------------------------
P("R1", 1, 28.6, 72.77, "E")
P("R4", 1, 28.6, 70.23, "E")

# ---- the mods' reference tap, above the MOD1 row: the DAC's MODREF halved ---------------------------
P("R9", 1, 7.2, 79.3, "N")     # R-TAP-TOP, MODREF coming up the margin into it
P("C18", 1, 8.9, 80.95, "S")   # C-TAP and R-TAP-BOT hang from the tap's line
P("R10", 1, 10.5, 80.95, "S")

# ---- the supply: the -12 V rail's two capacitors where its line comes out of the jack row ----------
P("C6", 2, 31.9, 80.1, "E")
P("C7", 2, 31.9, 82.5, "E")
P("C1", 1, 38.325, 59.5, "E")  # +12 V's two are on the plane: one under the MOD4 jack, one beside the regulator
P("C2", 1, 47.3, 73.4, "N")
# ---- the 5 V regulator in the right margin, its output toward the DAC ------------------------------
UX, UY = 46.0, 63.6
P("U1", 1, UX, UY, "NW")       # north: OUT, FB, GND, GND; south: IN, DNC, NR, EN
P("R2", 1, 45.03, 68.6, "E")   # the divider and its capacitor stacked over OUT and FB
P("C4", 1, 45.08, 70.2, "E")
P("R3", 1, 46.68, 71.75, "E")
P("C5", 1, 45.03, 72.15, "W")
P("C3", 1, 46.33, 59.55, "E")

# ---- the breath pair: J-LINK pins 1 and 2 north between the jacks, 1.55 apart ----------------------
RXP, RXN = 24.2, 25.75
P("R25", 1, RXP, 80.5, "N"); P("R23", 1, RXN, 80.5, "N")
P("C29", 1, RXN, 83.6, "E")
P("D7", 3, 24.0, 84.6, "W")
P("D6", 3, 26.1, 86.6, "E")
P("C30", 1, RXP, 87.1, "W")
P("C31", 2, RXP, 89.1, "E")
P("R26", 1, RXP, 90.6, "W"); P("R24", 1, RXN, 90.6, "E")
U5Y = 94.9
P("U5", 1, 28.7, U5Y, "SW")   # west: -IN (pin 1, bottom) ... +IN (top); east: -VS, REF, OUT, +VS

# ---- the pitch stage, right of the pair between the MOD3 and PITCH jack rows ------------------------
PX, PY = 39.9, 83.2
P("U3", 1, PX, PY, "NE")       # east: OUT A, -A, +A, V-; west: V+, OUT B, -B, +B (the reference's buffer)
P("R8", 1, 36.0, 78.2, "E")
P("C15", 1, 37.65, 79.7, "E")
P("C34", 1, 33.3, U5Y - 1.905, "S")   # the AD8226's three capacitors off its east pins
P("C36", 1, 33.4, U5Y + 0.635, "N")
P("C35", 1, 31.4, 98.9, "E")
# ---- the bandwidth network in a row under SW-BW: RX_N, C, NARROW, R, RX_P, R, MID, C, RX_N ----------
BWY = 92.1
P("C32", 1, 37.1, BWY, "E"); P("R27", 1, 40.45, BWY, "E"); P("R28", 2, 43.5, BWY, "E"); P("C33", 2, 46.6, BWY, "E")
# ---- the pitch amplifier's parts, east of U-PITCH against the board's edge ---------------------------
P("C16", 1, 37.425, 86.7, "E")
P("C17", 1, 45.0, PY - 1.905, "S")
P("C13", 1, 44.4, PY + 1.905, "S")   # C-FB across pins 1 and 2
P("RN1", 1, 47.35, 86.2, "SE")       # south: VREF_BUF, -IN, the jack's sense, GND; north: GND, GND, GND, nc
P("R6", 2, 46.5, PY - 0.635, "E")
P("C12", 1, 46.5, 80.95, "S")
P("R7", 1, 44.4, 86.85, "N")         # R-OUT at the amplifier: force and sense both run to the jack's own pad
P("C14", 1, 32.05, 88.5, "S")
P("D1", 1, 29.83, 90.35, "E")
# ---- the breath shaper, over the three pots: U-QC stands between OFFSET's lugs with the gain stage
# ---- and the squarer on its west pins and the log and offset stages on its east; the output pair
# ---- (U-BR-OUT) lies over RESPONSE with pin 5, the curve wiper's input, straight over the wiper pin
SX, SY = 25.25, 112.4
P("U6", 1, SX, SY, "SW")
OX, OY = 40.345, 111.3
P("U7", 1, OX, OY, "NW")
P("R36", 1, 20.25, 109.86, "W"); P("R37", 2, 20.25, 111.4, "N"); P("R38", 1, 17.2, 113.1, "N")
P("C39", 1, 18.7, 114.8, "N"); P("R45", 1, 20.2, 114.75, "N"); P("C46", 1, 23.6, 106.9, "W")
# the squarer's three break cells: the diode over its input resistor, its reference resistor beside it
KX = (5.9, 9.8, 13.7)
for d, ri, rr, x in (("D10", "R39", "R40", KX[0]), ("D11", "R41", "R42", KX[1]), ("D12", "R43", "R44", KX[2])):
    P(d, 2, x, SY + 2.54, "S"); P(ri, 1, x, SY - 3.81, "N"); P(rr, 1, x + 1.95, 111.64, "N")
P("D8", 1, 16.6, 106.9, "S"); P("D9", 1, 20.0, 100.7, "N")
P("R32", 2, 10.75, 97.0, "S"); P("R33", 1, 9.1, 97.0, "W"); P("R34", 1, 5.75, 97.0, "S")
P("R35", 1, 8.25, 101.3, "N"); P("C38", 1, 10.75, 101.5, "N"); P("C42", 1, 25.25, 102.3, "W")
P("C47", 1, 29.8, SY, "E"); P("R52", 1, 30.5, 109.86, "S"); P("C43", 1, 33.25, 109.86, "S"); P("R51", 2, 35.35, 109.86, "N")
P("R48", 1, 29.9, 114.75, "N"); P("C40", 1, 31.4, 114.8, "N"); P("R46", 2, 32.9, 114.75, "S"); P("R47", 2, 34.4, 114.75, "S")
P("C48", 1, 36.85, 108.825, "N"); P("C44", 1, 41.12, 106.7, "W"); P("R54", 1, 41.17, 105.2, "W"); P("R53", 2, 40.98, 102.85, "W")
P("R49", 2, 39.75, 101.3, "E"); P("R50", 2, 44.75, 101.3, "W"); P("C41", 1, 43.1, 104.4, "N")
P("R30", 1, 39.71, 116.3, "W"); P("R31", 1, 41.36, 116.3, "E"); P("C49", 1, 44.4, 113.775, "N")
P("R29", 1, 43.85, 108.7, "N"); P("C37", 1, 46.4, 110.35, "N")
P("R55", 2, 20.67, 90.4, "N"); P("C45", 1, 18.45, 88.5, "S"); P("D13", 1, 18.9, 90.4, "W")

# @@PLACE@@

def mod():
    """The four mod stages round U-QB. Each amplifier's output and summing pins run out level
    as two lines, and its feedback pair stands across them."""
    T("MOD1_AMP", ["U4.1", "R13.1"]); T("MOD1_OUT", [(20.67, AMP_T), "J9.T"])
    T("MOD2_AMP", ["U4.7", "R16.1"]); T("MOD2_OUT", [(20.67, AMP_B), "J10.T"])
    T("MOD1_M", ["U4.2", f"E:x={C2X + 0.5}", f"SE:y={QY + 1.74}", "R11.2"])
    T("MOD2_M", ["U4.6", f"E:x={C2X + 0.5}", f"NE:y={QY - 1.74}", "R14.2"])
    T("MOD4_AMP", ["U4.14", "W:x=4.4"]); T("MOD3_AMP", ["U4.8", "W:x=4.4"])
    T("MOD4_M", ["U4.13", "R20.2"]); T("MOD3_M", ["U4.9", "R17.2"])
    # the four + inputs are one node, an H under the body; its capacitor is fed from a via on the H
    T("MOD_TAP", ["U4.3", "U4.12"]); T("MOD_TAP", ["U4.5", "U4.10"])
    T("MOD_TAP", [(QX, QY - 1.27), (QX, QY + 2.2), "F"])
    T("P12A", ["U4.4", "C27.1"], PWR); T("P12A", ["U4.4", f"W:x={QX + 0.8}", "via"], PWR)
    T("N12A", ["U4.11", "C28.1"], PWR); T("N12A", ["U4.11", f"E:x={QX - 0.8}", "via"], PWR)
    G("C27.2", "E"); G("C28.2", "N")
    # U-QB's two outer outputs leave from their feedback capacitors: MOD4's down the margin and along
    # the bottom edge to its resistor, MOD3's up the margin and over J-LINK to its
    T("MOD4_AMP", ["C25.2", "N1.05", "F", "SE:x=5.3", "S:y=61.3", "SE:y=60.75", "E:x=24.525", "NE:y=61.2", "B", "R22.1"])
    T("MOD3_AMP", ["C23.2", "S1.05", "F", "NW:x=3.15", "N:y=81.15", "NE:y=81.7", "E:x=28.4", "NE:x=29.83", "N:y=85.4", "B", "R19.1"])
    # each jack: tip, capacitor, diode, resistor on one line
    T("MOD4_OUT", ["R22.2", "J12.T", "C26.1", "D5.1"]); T("MOD2_OUT", ["J10.T", "C22.1", "D3.1"])
    T("MOD1_OUT", ["J9.T", "C20.1", "D2.1"]); T("MOD3_OUT", ["J11.T", "C24.1", "D4.1", "R19.2"])
    G("C22.2", "S"); G("D3.2", "W"); G("C26.2", "S"); G("D5.2", "E")
    G("C20.2", "W"); G("D2.2", "W"); G("C24.2", "S"); G("D4.2", "N")


STAGES = [mod]

def dac():
    """The DAC. SCLK and MOSI run level out of its west side to J-LINK on the rear face; CS,
    whose pin is on the south side, crosses to its pin on the front. Every output leaves
    its pin straight and takes a via to the front face, where the long runs are, over
    layer 2's ground; PITCH and VREF stay on the rear and go north to the pitch stage."""
    T("MOSI_B", ["U2.14", "W:x=32.75", "SW:y=66.5", ("hd", "J7.12")])
    T("SCLK_B", ["U2.13", "W:x=32.95", "SW0.5", "W:x=30.3", "SW:y=63.95", ("hd", "J7.11")])
    T("CS_B", ["U2.12", "S0.94", "F", "W:x=29.66", "NW:y=66.42", ("hd", "J7.9")])
    T("3V3", ["J7.10", "R5.1"], PWR)
    T("VIO", ["R5.2", "E0.75", f"NE:y={VY}", "U2.16"])
    T("GND", [(32.0, VY + 1.4), "E0.95", "via"], PWR)
    # AVDD and its return: pins 7 and 6 out level, a step apart, into the two capacitors
    T("AVDD", ["U2.7", "E:x=37.9", "SE0.4", "E:x=40.5"])
    T("GND", ["U2.6", "E:x=37.9", "NE0.3", "E:x=40.5"]); G("C10.2", "N")
    T("GND", ["U2.6", (DX + 0.1, DY + 0.25)])
    G("C9.2", "N")
    T("VREF", ["U2.1", f"N:y={DY + 2.86}"])
    T("VREF", [(34.15, DY + 3.16), "W:x=32.7", "NW:x=32.25", "N:y=77.6", "NE:y=78.2", "R8.1"])
    G("C11.2", "N")
    # the mods' four outputs and their reference to U-QB, on the front through J-LINK's rows
    T("DAC_MOD1", ["U2.3", "N:y=70.95", "NE:x=36.0", "F", "W:x=21.96", "SW:y=70.74", "B", "R11.1"])
    T("DAC_MOD2", ["U2.4", f"N:y={DY + 2.26}", "NE:x=36.6", "F", "SW:y=68.5", "W:x=28.3", "NW:y=68.96", "W:x=22.9", "SW:y=67.26", "B", "R14.1"])
    T("DAC_MODREF", ["U2.10", "S1.3", "F", "SW:y=64.2", "W:x=33.0", "SW:y=63.95", "W:x=18.6", "NW:y=64.4", "W:x=7.65", "NW:x=7.2", "N:y=78.2", "B", "R9.1"])
    T("MOD_TAP", [(QX, QY + 2.2), "N:y=72.5", "NE:x=10.77", "N:y=77.0", "NE:x=12.3", "N:y=80.95", "B", "R10.1"], face="F")
    T("MOD_TAP", ["R10.1", "R9.2"])
    G("C18.2", "S"); G("R10.2", "S")
    T("DAC_MOD3", ["U2.5", "E:x=37.5", "NE0.4", "F", "SW:x=36.66", "S:y=61.3", "SW:y=60.2", "W:x=2.45", "NW:x=1.9", "N:y=64.81", "B", "R17.1"])
    # two of the DAC's DC lines run in layer 3, where nothing else is in their way: MOD4 west
    # through J-LINK's rows to its resistor, ZERO up the right margin to the AD8226's REF pin
    T("DAC_MOD4", ["U2.8", "E:x=37.5", "SE0.4", "2", "E:x=39.03", "NE:x=39.73", "N:y=72.6", "NW:y=73.3", "W:x=28.3", "NW:y=74.04",
                   "W:x=21.9", "SW:y=73.5", "W:x=5.9", "SW:y=73.19", "W:x=1.9", "B", "R20.1"])
    T("DAC_ZERO", ["U2.9", "S0.74", "SE0.45", "E:x=37.3", "2", "E:x=42.14", "NE:x=42.75", "N:y=91.39", "NW:y=92.0", "W:x=36.15",
                   "NW:x=33.7", "B", f"N:y={U5Y + 0.635}"])
    T("DAC_ZERO", ["U5.6", "C36.1"])
    T("DAC_PITCH", ["U2.2", "N:y=73.0", "NW:x=32.9", "N:y=76.9", "NE:y=77.3", "E:x=47.65", "NE:x=48.15", "R6.1"])


STAGES.append(dac)


def supply():
    """The rails. +12 V goes to its plane at R-P12's far pad; -12 V has no plane, and its
    line climbs past the MOD3 jack beside VREF and PITCH to its two capacitors."""
    T("P12", ["J7.6", "R1.1"], PWR); T("N12", ["J7.8", "R4.1"], PWR)
    stub("P12A", "R1.2", "N", 1.2)
    T("N12A", ["R4.2", "E:x=31.45", "NE:x=31.65", "N:y=82.5"], PWR)
    G("C6.1", "E", 1.2); G("C7.1", "N", 1.4)
    # -12 V has three more ways out of its line: on the front to U-PITCH, in layer 3 west through
    # J-LINK's row to U-QB (a via on the way feeds the input clamps), in layer 3 north to the AD8226
    via("N12A", 31.65, 78.6)
    T("N12A", [(31.65, 78.6), "E:x=43.4", "NE:x=43.95", f"N:y={PY - 1.905}", "via"], PWR, "F")
    T("N12A", ["U3.4", "C17.1"], PWR)
    via("N12A", 31.65, 72.3)
    T("N12A", [(31.65, 72.3), "SW:y=71.5", "W:x=13.0", "NW:y=72.1", "W:x=10.2", "SW:x=9.6", f"S:y={QY}"], PWR, "2")
    T("N12A", [(22.43, 71.5), "N:y=72.3", "via"], PWR, "2")
    T("N12A", [(22.43, 72.3), "N:y=83.65"], PWR)
    T("N12A", ["D7.1", "W1.25", "F", "E:x=22.975", "NE:x=27.975", "B", "D6.1"])
    T("N12A", ["C7.2", "N1.45", "2", "NW:x=31.4", "N:y=97.75", "via"], PWR)
    T("N12A", [(31.4, U5Y + 1.905), "C35.1"], PWR)
    stub("P12A", "C1.1", "W", 1.05); G("C1.2", "E", 1.05)
    stub("P12A", "C2.1", "E", 1.3); G("C2.2", "W", 1.3)
    # the regulator: OUT west to the DAC's capacitors and north through its divider
    T("AVDD", ["U1.1", "W:x=43.5", f"NW:y={DY - 0.65}", "W:x=40.5"], PWR)
    T("AVDD", ["U1.1", "R2.1", "C4.1", "C5.1"], PWR)
    T("AVDD_FB", ["U1.2", "N:y=66.8", "NE:x=46.68", "N:y=71.75"])
    T("GND", ["U1.3", "S1.5"], PWR); T("GND", ["U1.4", "S1.5"], PWR); T("GND", ["U1.4", "E:x=48.2", "via"], PWR)
    T("P12A", ["U1.8", "S:y=60.2", "SW0.5", "via"], PWR); T("P12A", ["U1.5", "E:x=48.2", "via"])
    T("AVDD_NR", ["U1.6", "C3.1"])
    T("GND", ["C3.2", "S1.05", "via"], PWR)
    G("R3.2", "S"); G("C5.2", "S", 1.35)


STAGES.append(supply)


def pair():
    """The breath pair from J-LINK pins 1 and 2 to the AD8226: two lines 1.55 apart, every
    part of the input network on them or hanging outward from them."""
    T("AGND_SENSE", ["J7.1", "N:y=78.95", f"NE:x={RXP}", "R25.1"])
    T("BREATH_SENSE", ["J7.2", "N:y=78.95", f"NW:x={RXN}", "R23.1"])
    T("RX_P", ["R25.2", "N:y=92.3", "via", f"N:y={U5Y + 1.905 - 0.5}", "NE0.5", "U5.4"])
    T("RX_N", ["R23.2", "N:y=91.85", "via", f"N:y={U5Y - 1.905}"])
    # both go on to SW-BW's network on the front, over the AD8226
    T("RX_P", [(RXP, 92.3), "NE:y=93.65", "E:x=42.15", "SE:y=93.0", "B", f"S:y={BWY}"], face="F")
    T("RX_P", [(37.6, 93.65), "SW1.1"], face="F")
    T("RX_P", ["R27.2", "R28.2"])
    T("RX_N", [(RXN, 91.85), "NE:y=92.3", "E:x=35.75", "SE:y=90.95", "via"], face="F")
    T("RX_N", ["C32.1", "S:y=90.95", "E:x=47.8", "NE:x=48.15", "C33.1"])
    T("BW_NARROW", ["C32.2", "R27.1"]); T("BW_NARROW", ["R27.1", "N:y=93.3", "NE:x=41.6", "SW1.2"])
    T("BW_MID", ["R28.1", "C33.2"]); T("BW_MID", ["R28.1", "N:y=93.15", "NW:x=43.6", "SW1.3"])
    T("P12A", ["U5.8", "E:x=34.3", "via"], PWR); G("C34.2", "E")
    T("GND", ["C35.2", "E:x=33.85", "via"]); T("GND", ["C36.2", "N:y=97.9", "NE0.45", "N:y=98.9"])
    stub("P12A", "D7.2", "W", 1.25); stub("P12A", "D6.2", "S", 1.0)
    G("C29.2", "E"); G("C30.2", "W"); G("R26.2", "S"); G("R24.2", "E", 1.05)
    T("VREF_FILT", ["R8.2", f"N:y={PY - 1.905}"])
    G("C15.2", "E")


STAGES.append(pair)


def pitch():
    """The pitch stage. U-PITCH's amplifier half faces east: C-FB across its two pins, RN-PITCH
    beyond with the inverting input level with its pin, R-OUT standing over the output. Force
    (from R-OUT) and sense (to RN-PITCH) are two separate lines on the front that meet only at
    the jack's own tip pad. The reference's buffer faces west, toward VREF's line."""
    T("VREF_BUF", ["U3.6", "U3.7"])
    T("VREF_BUF", ["U3.6", "W:x=35.95", "F", "E:x=47.29", "NE:x=48.325", "B", "RN1.1"])
    T("PITCH_M", ["U3.2", "E:x=45.3", "SE0.3", "E:x=47.35", "NE:x=47.675", "RN1.2"])
    T("PITCH_AMP", ["U3.1", "C13.1", "R7.1"])
    T("PITCH_OUT", ["R7.2", "E1.3", "F", "NW:y=90.3", "W:x=34.2", "NW:y=91.0", ("hd", "J8.T")])
    T("PITCH_OUT", ["RN1.3", "N1.3", "F", "SW0.5", "W:x=31.0", "NW0.5", "W:x=28.6", "NW0.35", "N:y=86.92", "J8.T"])
    T("PITCH_OUT", ["J8.T", "C14.1"]); T("PITCH_OUT", ["J8.T", "D1.1"])
    T("GND", ["RN1.4", "RN1.5"]); T("GND", ["RN1.5", "RN1.6", "RN1.7"]); T("GND", ["RN1.6", "N0.95", "via"])
    G("C14.2", "E", 1.05); G("D1.2", "E")
    T("PITCH_P", ["U3.3", "R6.2"]); T("PITCH_P", ["R6.2", "C12.1"])
    G("C12.2", "E"); G("C17.2", "S")
    T("P12A", ["U3.8", "C16.1"], PWR); stub("P12A", "C16.1", "W", 1.05); G("C16.2", "E", 1.05)


STAGES.append(pitch)


def shaper():
    """The breath shaper. Its long lines are on the front, which carries nothing else up here:
    the three wipers down to their pots, SQ and LOG east to RESPONSE, BR_N across under U-QC.
    Layer 3 carries two quiet lines the front has no way for: REF5 down to OFFSET, and -12 V to
    U-BR-OUT."""
    # the gain stage, and the two diodes that make BR_N
    T("GAIN_OA", ["U6.1", "R43.1", "R41.1"]); T("GAIN_OA", [(16.6, 108.59), "D8.1"])
    T("GAIN_FB", ["U6.2", "R36.1"]); T("GAIN_FB", ["R36.1", "R37.2"]); G("R36.2", "W", 1.1)
    T("BR_N", ["R37.1", (18.7, 113.05), "via", "R38.1"])
    T("BR_N", [(18.7, 113.05), "SW:x=18.2", "S:y=104.0", "B", "D9.2"], face="F")
    T("BR_N", [(18.7, 113.05), "E:x=31.85", "SE:x=32.9", "B", "R46.1"], face="F")
    T("GAIN_MID", ["D8.2", "S:y=101.2", "SE:y=100.7", "D9.1"])
    T("GAIN_MID", ["D8.2", "W:x=15.7", "NW:y=104.3", "W:x=6.6", "NW:x=5.9", "R39.1"])
    T("GAIN_W", ["U6.3", "E:x=24.3", "F", "S:y=103.2", "SW:y=102.4", "W:x=8.85", "SW:x=8.25", "RV1.2"])
    T("GAIN_W", ["RV1.2", "R35.1"])
    T("GAIN_FLOOR", ["RV1.1", "R34.1"]); T("GAIN_FLOOR", ["R34.1", "R33.2"])
    T("GAIN_FLOOR", ["RV1.1", "N:y=102.4", "NE:y=102.95", "R35.2"])
    T("GAIN_TOP", ["RV1.3", "R32.2"]); T("GAIN_TOP", ["R32.2", "R33.1"]); T("GAIN_TOP", ["RV1.3", "C38.1"])
    G("R34.2", "S", 1.05); G("C38.2", "W", 1.25)
    T("BR_N0", ["U5.7", "E:x=32.75", "F", "NW:y=95.35", "W:x=12.0", "B", "R32.1"])
    # the squarer
    T("SQ_SUM", ["D10.2", "D11.2", "D12.2", "R38.2", "C39.1", "R45.1", "U6.6"])
    for k, (d, ri, rr) in enumerate((("D10", "R39", "R40"), ("D11", "R41", "R42"), ("D12", "R43", "R44")), 1):
        T(f"SQ_K{k}", [ri + ".2", d + ".1"]); T(f"SQ_K{k}", [d + ".1", rr + ".1"])
    T("REF5", [(12.65, 113.29), "via", "R44.2"]); T("REF5", [(12.65, 113.29), "R42.2", "R40.2"])
    T("REF5", [(12.65, 113.29), "SE:x=15.6", "S:y=103.0", "SE:y=99.3", "E:x=21.0", "B", "RV3.1"], face="2")
    T("REF5", [(12.65, 113.29), "NE:y=117.15", "E:x=22.0", "B", "E:x=36.35", "SE:y=116.3", "R30.2"], face="F")
    T("REF5", ["U7.1", "N:y=115.05", "NW:x=38.06", "R30.2"]); T("REF5", ["U7.1", "W:x=36.2", "SW:x=35.35", "R51.1"])
    T("SQ", ["U6.7", "R45.2", "C39.2"])
    T("SQ", ["U6.7", "E:x=24.3", "F", "NE:y=117.15", "E:x=44.95", "SE:x=45.6", "S:y=100.15", "SW:x=44.75"])
    T("SQ", [(34.4, 117.15), "S:y=112.25", "B", "R47.1"], face="F"); T("SQ", ["RV2.3", "R50.2"])
    # log and offset
    T("LOG_SUM", ["U6.9", "R48.1", "C40.1", "R46.2", "R47.2"])
    T("LOG", ["U6.8", "R48.2", "C40.2", "E:x=35.2", "F", "S:y=103.85", "SE:y=99.3", "RV2.1"]); T("LOG", ["RV2.1", "R49.2"])
    T("OFF_SUM", ["U6.13", "R52.1", "C43.1", "R51.2"])
    T("OFF_OUT", ["U6.14", "E:x=29.0", "SE:y=108.21", "R52.2", "E:x=32.87", "SE:x=33.25", "C43.2", "S:y=103.35", "SE:y=102.85", "R53.1"])
    T("OFF_W", ["U6.12", "W:x=25.25", "F", "RV3.2"]); T("OFF_W", ["RV3.2", "C42.1"])
    # rails
    T("N12A", [(31.4, 97.75), "NW:x=26.2", f"N:y={SY}", "B", "U6.11", "C47.1"], PWR, "F")
    T("N12A", [(31.4, 97.75), "NE:x=32.6", "N:y=108.0", "NE:x=34.9", "E:x=40.65", "NE:x=42.25", "via"], PWR, "2")
    T("N12A", [(42.25, 111.9), "U7.4", "C49.1"], PWR)
    T("P12A", ["U6.4", "E:x=24.3", "via"], PWR); T("GND", ["U6.5", "E:x=24.3", "via"], PWR); T("GND", ["U6.10", "W:x=26.2", "via"], PWR)
    stub("P12A", "C46.1", "S", 1.05); G("C46.2", "S", 1.05); G("C47.2", "S", 1.1); G("C42.2", "N", 1.35)
    T("P12A", ["U7.8", "N:y=111.9", "via"], PWR); T("P12A", ["U7.8", "C48.1"], PWR)
    G("C48.2", "N", 1.1); G("C49.2", "W", 1.1); G("C37.2", "E", 1.4); G("R31.2", "E", 0.85); G("C41.2", "E", 1.2)
    # the output pair
    T("OUT_SUM", ["U7.6", "C44.1", "R54.1", "R53.2"])
    T("BREATH_AMP", ["U7.7", "C44.2", "R54.2", "S:y=104.05", "F", "S:y=103.0", "SE:x=41.0", "S:y=98.1", "SW:y=97.5",
                     "W:x=34.0", "SW:y=96.9", "W:x=21.37", "SW:x=20.67", "B", "R55.1"])
    T("CURVE_W", ["U7.5", "RV2.2"]); T("CURVE_W", ["R49.1", (42.25, 101.3)]); T("CURVE_W", [(42.25, 101.3), "R50.1"])
    T("CURVE_W", [(42.25, 104.4), "C41.1"])
    T("REF5_M", ["U7.2", "R30.1", "R31.1"])
    T("REF5_P", ["R29.2", "W:x=41.43", "NW:x=40.98", "U7.3"]); T("REF5_P", ["R29.2", "C37.1"])
    # VREF_BUF comes up the right edge on the front, round SW-BW's lug and between RESPONSE's pins
    T("VREF_BUF", [(48.325, 83.6), "N:y=92.5", "NE:x=48.875", "N:y=97.2", "NW:y=97.7", "W:x=44.2", "NW:x=43.5", "N:y=107.3",
                   "NE:x=43.85", "B", "R29.1"], face="F")
    T("BREATH_OUT", ["R55.2", "J13.T"]); T("BREATH_OUT", ["J13.T", "C45.1"]); T("BREATH_OUT", ["R55.2", "D13.1"])
    G("D13.2", "W", 1.0); G("C45.2", "S", 1.05)


STAGES.append(shaper)


# @@COPPER@@


def resolve(pts, pad, net):
    """The written points as plain places; the faces they are on; the vias they ask for."""
    out, cur, face_at, vias = [], None, [], []
    for q in pts:
        if isinstance(q, str) and q in ("F", "B", "2", "via"):
            vias.append(cur)
            if q != "via":
                face_at.append((len(out) - 1, q))
            continue
        if isinstance(q, tuple) and q and q[0] in ("hd", "dh"):
            to = q[1]
            to = pad[tuple(to.split("."))] if isinstance(to, str) else to
            dx, dy = to[0] - cur[0], to[1] - cur[1]
            m = min(abs(dx), abs(dy))
            sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
            if q[0] == "hd":         # the straight part first, along the longer axis
                mid = (cur[0] + sx * (abs(dx) - m), cur[1]) if abs(dx) >= abs(dy) else (cur[0], cur[1] + sy * (abs(dy) - m))
            else:
                mid = (cur[0] + sx * m, cur[1] + sy * m)
            for p_ in (mid, to):
                if math.dist(p_, cur) > 1e-6:
                    out.append(p_)
                    cur = p_
            continue
        if isinstance(q, str) and re.fullmatch(r"[A-Z]+\d*\.[0-9A-Z]+", q) and tuple(q.split(".")) in pad:
            to = pad[tuple(q.split("."))]
            # a line already level with the pad to within its pad's own width stays level, and
            # ends in the pad that far off its centre (library pads are not on a 10 um grid)
            if cur is not None and abs(to[0] - cur[0]) < 0.2:
                to = (cur[0], to[1])
            elif cur is not None and abs(to[1] - cur[1]) < 0.2:
                to = (to[0], cur[1])
            cur = to
        elif isinstance(q, str):
            m = re.fullmatch(r"(NE|NW|SE|SW|N|S|E|W)(?::([xy])=)?(-?[0-9.]+)", q)
            if not m:
                raise SystemExit(f"module_cv_layout: {net}: cannot read {q!r}")
            (ux, uy), v = DIRS[m.group(1)], float(m.group(3))
            if m.group(2):
                n = (v - cur[0]) / ux if m.group(2) == "x" else (v - cur[1]) / uy
                if n < -1e-9:
                    raise SystemExit(f"module_cv_layout: {net}: {q!r} from {cur} runs backwards")
            else:
                n = v
            cur = (cur[0] + ux * n, cur[1] + uy * n)
        else:
            cur = (float(q[0]), float(q[1]))
        out.append(cur)
    # a pad's centre is a fraction of a micron off the line written for it: the next point
    # is brought onto the line, so a level track is exactly level
    for i in range(len(out) - 1):
        a, b = out[i], out[i + 1]
        if abs(a[0] - b[0]) < 3e-4:
            out[i + 1] = (a[0], b[1])
        elif abs(a[1] - b[1]) < 3e-4:
            out[i + 1] = (b[0], a[1])
    return out, face_at, vias


def draw_copper(board, lay):
    full = {}
    for name in (str(n.GetNetname()) for n in board.GetNetInfo().NetsByName().values()):
        full.setdefault(name.split("/")[-1], []).append(name)
    pad = {(fp.GetReference(), p.GetNumber()): pcb_hand.body_xy(p.GetPosition()) for fp in board.GetFootprints() for p in fp.Pads() if p.GetNumber()}

    def net(n):
        if len(full.get(n, [])) != 1:
            raise SystemExit(f"module_cv_layout: {n} names {len(full.get(n, []))} nets on the board")
        return board.FindNet(full[n][0])
    nseg, vias = 0, {}
    for n, face, w, pts in CU:
        out, face_at, vs = resolve(pts, pad, n)
        if vs:                       # a via stands exactly on the corner it was asked for at
            snapped = {(round(q[0], 3), round(q[1], 3)): q for q in out}
            for v in vs:
                v = snapped.get((round(v[0], 3), round(v[1], 3)), v)
                vias[(n, round(v[0], 4), round(v[1], 4))] = v
        for i, (a, b) in enumerate(zip(out, out[1:])):
            for k, f in face_at:
                if k == i:
                    face = f
            dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
            if not (dx < 2e-4 or dy < 2e-4 or abs(dx - dy) < 2e-4):
                raise SystemExit(f"module_cv_layout: {n}: {tuple(round(v, 3) for v in a)} -> {tuple(round(v, 3) for v in b)} is not at 0, 45 or 90 degrees ({pts})")
            if math.dist(a, b) < 1e-6:
                continue
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(pcb.V(*pcb.to_pcb(*a)))
            t.SetEnd(pcb.V(*pcb.to_pcb(*b)))
            t.SetWidth(pcb.MM(w))
            t.SetLayer({"F": pcbnew.F_Cu, "B": pcbnew.B_Cu, "2": pcbnew.In2_Cu}[face])
            t.SetNet(net(n))
            board.Add(t)
            nseg += 1
    for n, x, y in VIAS:
        vias.setdefault((n, round(x, 4), round(y, 4)), (x, y))
    for (n, _, _), (x, y) in sorted(vias.items()):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcb.V(*pcb.to_pcb(x, y)))
        v.SetWidth(pcbnew.F_Cu, pcb.MM(VIA))
        v.SetDrill(pcb.MM(DRILL))
        v.SetNet(net(n))
        board.Add(v)
    return nseg, len(vias)


def seat(fp, pad, x, y, toward):
    """The part on the REAR face, turned until `pad` is the one farthest AGAINST `toward`
    (a two-pad part: the named pad at the back, the body running toward N, S, E or W; an IC:
    the named pad in the corner the two letters give, "NE"), then moved so that pad's centre
    is at (x, y) - or, for an IC, the part's centre."""
    ic = len(toward) == 2
    for rot in (0, 90, 180, 270):
        fp.SetOrientationDegrees(rot)
        c = pcb_hand.body_xy(fp.GetPosition())
        q = pcb_hand.body_xy(fp.FindPadByNumber(pad).GetPosition())
        dx, dy = q[0] - c[0], q[1] - c[1]
        if ic:
            ok = (("N" in toward) == (dy > 0)) and (("E" in toward) == (dx > 0)) and abs(dx) > 0.05 and abs(dy) > 0.05
        else:
            ux, uy = DIRS[toward]
            ok = abs(dx * uy - dy * ux) < 0.02 and (dx * ux + dy * uy) < -0.05
        if ok:
            if ic:
                fp.SetPosition(pcb.V(*pcb.to_pcb(x, y)))
            else:
                fp.SetPosition(pcb.V(*pcb.to_pcb(x - dx, y - dy)))
            return
    raise SystemExit(f"module_cv_layout: no turn puts {fp.GetReference()}'s pad {pad} {toward}")


def build(lay, partial=False):
    geo = pcb_module.geometry(lay["cluster"])
    comps, nets = pcb.sheet_netlist(os.path.join(HERE, NAME + ".kicad_sch"))
    pcb_module._NETS.clear()
    pcb_module._NETS.update({(r, p): n.lstrip("/") for n, nodes in nets for r, p in nodes})
    board = pcb.new_board(HERE, lay, {"thickness": geo["thickness"]})
    segs = pcb_module.outline_segments(lay, geo)
    pcb.add_outline(board, segs)
    outline = pcb_main.board_polygon(segs)
    netinfo, fps = pcb.load_parts(board, comps, nets)
    placed = set()
    for ref, want, rear, what in pcb_module.fixed_pads(geo, lay, comps):
        pcb_module.place_by_pads(board, fps[ref], want, rear)
        placed.add(ref)
    for ref, (pad, x, y, toward) in PLACE.items():
        if ref in placed:
            raise SystemExit(f"module_cv_layout: {ref} is placed by the module CAD")
        pcb.place(board, fps[ref], 0, 0, 0, True)
        seat(fps[ref], pad, x, y, toward)
        placed.add(ref)
    missing = sorted(set(fps) - placed)
    if missing and not partial:
        raise SystemExit(f"module_cv_layout: no place given for {', '.join(missing)}")
    # J-LINK HAS NO BODY ON THIS BOARD: the header's insulator is on the power board, and only
    # its posts pass through here (pcb-geometry.echo, J-LINK). The library footprint's courtyard
    # is the insulator's, and reaches into the four jacks beside it: here it is drawn round the
    # pads alone, so the courtyard tests see what stands on this board.
    j = fps[pcb.ref_of(comps, "J-LINK")]
    for g in j.GraphicalItems():
        if g.GetLayer() == pcbnew.F_CrtYd:      # kept, as a drawing (removing a library shape crashes pcbnew 9)
            g.SetLayer(pcbnew.Cmts_User)
    xs = [q.GetPosition().x for q in j.Pads()]
    ys = [q.GetPosition().y for q in j.Pads()]
    h = pcb.MM(1.7 / 2 + 0.25)
    r = pcbnew.PCB_SHAPE(j)
    r.SetShape(pcbnew.SHAPE_T_RECT)
    r.SetLayer(pcbnew.F_CrtYd)
    r.SetStart(pcbnew.VECTOR2I(min(xs) - h, min(ys) - h))
    r.SetEnd(pcbnew.VECTOR2I(max(xs) + h, max(ys) + h))
    r.SetWidth(pcb.MM(0.05))
    j.Add(r)
    j.BuildCourtyardCaches()
    pcb_module.keepouts(board, lay, geo)
    return board, fps, comps, nets, geo, outline


SPOKES_45 = {"SW1": ("5",)}


def planes(board, lay, outline):
    """Layer 2, GND, and layer 3, P12A: each one piece over the whole board (layout.yaml
    planes:). A soldered pin meets its plane through relief spokes (ADR 0030); a via joins
    it whole."""
    for pl in lay["planes"]:
        pcb_main.copper_zone(board, pl["net"], pl["layer"], outline, 0, pl["net"])
    for z in board.Zones():
        if not z.GetIsRuleArea():
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetThermalReliefGap(pcb.MM(0.25))
            z.SetThermalReliefSpokeWidth(pcb.MM(0.4))
    # SW-BW's two lugs: the east one (toward the board's edge) has the edge on one side and
    # the switch's last terminal on the other, so its spokes go on the diagonals, where two
    # or more reach the plane; the west one keeps the square four
    for fp in board.GetFootprints():
        if fp.GetReference() in SPOKES_45:
            for pad in fp.Pads():
                if pad.GetNumber() in SPOKES_45[fp.GetReference()]:
                    pad.SetThermalSpokeAngleDegrees(45 if pcb_hand.body_xy(pad.GetPosition())[0] > 40 else 90)


def finish(board, lay, comps, geo):
    silk = lay["silk"]
    tb = board.GetTitleBlock()
    tb.SetTitle(silk["title"])
    tb.SetRevision(silk["rev"])
    tb.SetDate(silk["date"])
    pcb._TWB[0] = board
    pcb.fit_footprint_silk(board, lay["fab"])
    if "--no-silk" not in sys.argv:
        silkscreen(board, lay, comps)
    pcb.save(board, OUT)
    pcb_hand.fill(OUT)
    pro = os.path.join(HERE, NAME + ".kicad_pro")
    j = json.load(open(pro))
    pcb.set_net_classes(j, lay)
    j["board"]["design_settings"]["rule_severities"]["lib_footprint_mismatch"] = "ignore"
    json.dump(j, open(pro, "w"), indent=2)
    pcb.set_stackup(OUT, lay["fab"], geo["thickness"], lay.get("stackup"))


# What each panel part is, printed beside its pads on the rear face: the board is read from
# behind once it is on its panel, where the panel's own legends cannot be seen.
LEGEND = {"J8": "PITCH", "J13": "BREATH", "J9": "MOD1", "J10": "MOD2", "J11": "MOD3", "J12": "MOD4",
          "RV1": "GAIN", "RV3": "OFFSET", "RV2": "CURVE", "SW1": "BW"}
# SW-BW's three throws. Its terminals are under its own body on this face and there is no
# clear 9 mm beside it, so the three are named in a block of their own at the nearest clear place, in terminal
# order 2, 3, 4 (README, open items: which way the knob stands for each).
THROWS = ["SW1 BW", "500/1k5/WIDE"]


def silkscreen(board, lay, comps):
    """The rear face's legends, the ones a builder needs first: what each jack, pot and the
    switch is, then the board's name, revision and date and the switch's throws; then every reference, each at the
    nearest clear place to its part (pcb_silk.complete, which also names J-LINK and marks its
    pin 1). A footprint's own strokes that would print on a neighbour's pad or on a via are
    taken off first."""
    import pcb_silk
    pcb_module.silk_off_others(board, float(lay["fab"]["silk_to_pad"]))
    pcb.silk_off_vias(board)
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    f = pcb_silk.Face(board, lay, False)
    for ref, text in LEGEND.items():
        # a pot's name by its three pins, not by the lugs 7 mm from them: two pots' names beside one lug read as either's
        pins = [q.GetBoundingBox() for q in fps[ref].Pads() if ref.startswith("RV") and q.GetNumber()]
        row = box(min(pcbnew.ToMM(q.GetLeft()) for q in pins), min(pcbnew.ToMM(q.GetTop()) for q in pins),
                  max(pcbnew.ToMM(q.GetRight()) for q in pins), max(pcbnew.ToMM(q.GetBottom()) for q in pins)) if pins else None
        at = f.place(text, fps[ref], reach=4.0, own=None, target=row) or f.place(text, fps[ref], reach=10.0, own=None, target=row)
        if at is None:
            raise SystemExit(f"module_cv_layout: no clear place on the rear for {ref}'s legend {text!r}")
        f.text(text, *at)
    silk = lay["silk"]
    hh, pitch = pcb.SILK_H / 2 + 0.3, pcb.SILK_H * 1.8        # a slash stands above and below the letters
    bb = board.GetBoardEdgesBoundingBox()
    x0, x1, y0, y1 = (pcbnew.ToMM(v) for v in (bb.GetLeft(), bb.GetRight(), bb.GetTop(), bb.GetBottom()))

    def block(lines, near):
        """The lines one under another at the clear place nearest `near` (PCB mm)."""
        hw = max(pcb_silk.ink_w(board, t) for t in lines) / 2 + 0.25     # a slash and a 1 stand past the measured ink
        best = None
        y = y0 + 1.0
        while y < y1 - 1.0 - pitch * (len(lines) - 1):
            x = x0 + 1.0 + hw
            while x < x1 - 1.0 - hw:
                d = math.hypot(x - near[0], y + pitch * (len(lines) - 1) / 2 - near[1])
                if best is None or d < best[0]:
                    gs = [box(x - hw, y + i * pitch - hh, x + hw, y + i * pitch + hh) for i in range(len(lines))]
                    if all(f.free(g) for g in gs):
                        best = (d, x, y, gs)
                x += 0.25
            y += 0.25
        if best is None:
            raise SystemExit(f"module_cv_layout: no clear place on the rear for {lines[0]!r}")
        for i, (t, g) in enumerate(zip(lines, best[3])):
            f.text(t, best[1], best[2] + i * pitch, 0, g)

    block([silk["title"], f"rev {silk['rev']}  {silk['date']}"], pcb.to_pcb(9.0, 82.0))
    sw = fps["SW1"].GetPosition()
    block(THROWS, (pcbnew.ToMM(sw.x), pcbnew.ToMM(sw.y)))
    left = pcb_silk.complete(board, lay, comps)
    if left:
        print(f"module_cv_layout: {len(left)} legend(s) found no place: {', '.join(left)}")


def main():
    lay = pcb.layout_yaml(HERE)
    board, fps, comps, nets, geo, outline = build(lay, partial="--partial" in sys.argv)
    for st in STAGES:
        st()
    nseg, nvia = draw_copper(board, lay)
    planes(board, lay, outline)
    finish(board, lay, comps, geo)
    print(f"module_cv_layout: {len(PLACE)} part(s) seated, {nseg} track segment(s), {nvia} via(s), all by hand; wrote {os.path.relpath(OUT, ROOT)}")


if __name__ == "__main__":
    sys.exit(main())
