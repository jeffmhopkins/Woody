from draw import Draw
from common import *
D = Draw("hardware/module/breath-receive", "A3", "Breath receive (hardware/module/breath-receive)",
         "ADR 0019, ADR 0032 - the differential pair off the umbilical, its zero, its bandwidth switch", {"GND": "GND", "P12A": "+12V", "N12A": "-12V"})
N = lambda net, at, d="right": D.label(net, at, d, local=True)
BAV = dict(footprint="Package_TO_SOT_SMD:SOT-23", pins={"A1": [1, "A"], "K2": [2, "K"], "COM": [3, "common"]},
           pins_source="datasheets/discrete-and-power/NEXPERIA-BAV199.pdf p.1-2, pinning (SOT23): 1 anode (diode 1), 2 cathode (diode 2), 3 common: cathode of diode 1 and anode of diode 2")
D.note(8, 10, "INPUT NETWORK, the same on both legs: 10k in series, a BAV199 to the rails, 1M bias return, 33 pF to GND.\nBREATH is on the amplifier's -IN: BR_N0 falls as breath rises.")
for leg, y, sense, net in (("BREATH", 30, "BREATH_SENSE", "RX_N"), ("AGND", 76, "AGND_SENSE", "RX_P")):
    H(D, f"R-RX-{leg}", 20, y)
    D.port(sense, f"R-RX-{leg}.1", "left", 5)
    D.part(f"D-RX-{leg}", "Device:D_Dual_Series_AKC", (32, y - 2), ref_at=(0, -4.5), value_at=(0, -3.5), **BAV)
    V(D, f"R-RX-BIAS-{leg}", 44, y + 1.5)
    V(D, f"C-RX-CM-{leg}", 58, y + 1.5)
    D.wire(f"R-RX-{leg}.2", f"D-RX-{leg}.COM", f"R-RX-BIAS-{leg}.1", f"C-RX-CM-{leg}.1", (118 if leg == "BREATH" else 120, y))
    N(net, (62, y))
# between the legs
D.note(66, 18, "DIFFERENTIAL CAPACITANCE, RX_N to RX_P: 680 pF always (WIDE), plus 15 nF (NARROW) or 3.9 nF (MID) through SW-BW.\nEach 10M bleed keeps its idle capacitor at the signal, so switching it in makes no step.")
V(D, "C-RX-DIFF", 66, 54)
D.wire((66, 30), "C-RX-DIFF.1")
D.wire("C-RX-DIFF.2", (66, 76))
V(D, "C-RX-BW-NARROW", 82, 44)
V(D, "C-RX-BW-MID", 100, 44)
D.wire((82, 30), "C-RX-BW-NARROW.1")
D.wire((100, 30), "C-RX-BW-MID.1")
D.part("SW-BW", "woody:SW_SP3T_SS13D07VG4", (91, 62, 90), ref_at=(5, 2), value_at=(5, 3),
       footprint="woody:SW_Slide_SP3T_Vertical_Shouhan_SS-13D07VG4",
       pins={"C": [1, "C"], "T1": [2, "T1"], "T2": [3, "T2"], "T3": [4, "T3"], "FRAME": [5, "FRAME"]},
       pins_source="datasheets/connectors/SHOUHAN-SS-13D07VG4.pdf p.4, the drawing: four terminals in a row, one 4 mm from its neighbour and three at 2 mm pitch, two frame lugs. WHICH terminal is the common is ASSUMED (the lone one); the drawing does not say - breath-receive.md, Open items")
D.wire("C-RX-BW-NARROW.2", (82, 56), (90, 56), "SW-BW.T1")
D.wire("C-RX-BW-MID.2", (100, 54), (91, 54), "SW-BW.T2")
D.wire("SW-BW.C", (91, 76))
V(D, "R-RX-BLEED-NARROW", 74, 66)
V(D, "R-RX-BLEED-MID", 108, 66)
D.wire((82, 56), (74, 56), "R-RX-BLEED-NARROW.1")
D.wire("R-RX-BLEED-NARROW.2", (74, 76))
D.wire((100, 54), (108, 54), "R-RX-BLEED-MID.1")
D.wire("R-RX-BLEED-MID.2", (108, 76))
N("BW_NARROW", (82, 50))
N("BW_MID", (100, 50))
D.note(93, 66, "T1 NARROW, T2 MID,\nT3 WIDE (open).\nFrame lugs on GND.")
# the in-amp
D.note(120, 22, "U-INAMP at G = 1 (both RG pins open).\nREF adds DAC_ZERO: the sensor's resting pedestal, nulled.")
D.part("U-INAMP", "woody:AD8226xR", (130, 52), footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
       pins={"-IN": 1, "RG1": [2, "RG"], "RG2": [3, "RG"], "+IN": 4, "-VS": 5, "REF": 6, "VOUT": 7, "+VS": 8},
       pins_source="datasheets/analog/ADI-AD8226.pdf p.8, pin function descriptions (SOIC-8): -IN 1, RG 2, RG 3, +IN 4, -VS 5, REF 6, VOUT 7, +VS 8")
D.wire((118, 30), (118, 50), "U-INAMP.-IN")
D.wire((120, 76), (120, 53), "U-INAMP.+IN")
V(D, "C-DEC-RX-P", 138, 41.5)
D.wire("U-INAMP.+VS", (130, 40), "C-DEC-RX-P.1")
D.ps("P12A", (130, 40))
V(D, "C-DEC-RX-N", 138, 65.5)
D.wire("U-INAMP.-VS", (130, 64), "C-DEC-RX-N.1")
D.ps("N12A", (130, 64))
D.wire("U-INAMP.VOUT", (137, 51), (137, 49), (152, 49))
D.label("BR_N0", (152, 49), "right")
V(D, "C-RX-REF", 146, 57.5)
D.wire("U-INAMP.REF", (146, 52), "C-RX-REF.1")
D.wire((146, 52), (152, 52))
D.label("DAC_ZERO", (152, 52), "right")
rails(D, 126, 80, ["P12A", "N12A", "GND"], "RAILS IN (cv-supply)")
D.emit(flags_at=(140, 82))
