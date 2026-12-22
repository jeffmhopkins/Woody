import csv, os, re, sys
from draw import ROOT
C0603, C0805, C1206 = ("Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric", "Capacitor_SMD:C_1206_3216Metric")
R0603, R0805, R1206 = ("Resistor_SMD:R_0603_1608Metric", "Resistor_SMD:R_0805_2012Metric", "Resistor_SMD:R_1206_3216Metric")
SRC_R = "a two-terminal resistor"
SRC_C = "a ceramic capacitor: either way round"
OPTXT = dict(ref_at=(4, -3), value_at=(4, -2))
OPA2 = dict(sym="Amplifier_Operational:OPA2197xD", footprint="Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
            pins={"OUTA": [1, "~"], "INA-": [2, "-"], "INA+": [3, "+"], "V-": 4, "INB+": [5, "+"], "INB-": [6, "-"], "OUTB": [7, "~"], "V+": 8},
            pins_source="datasheets/analog/TI-OPA2192.pdf p.5, Pin Functions: OPA2192 (D, SOIC-8): OUT A 1, -IN A 2, +IN A 3, V- 4, +IN B 5, -IN B 6, OUT B 7, V+ 8. Drawn with KiCad's OPA2197xD symbol: the same pins")
OPA4 = dict(sym="Amplifier_Operational:OPA4197xD", footprint="Package_SO:SOIC-14_3.9x8.7mm_P1.27mm",
            pins={"OUTA": [1, "~"], "INA-": [2, "-"], "INA+": [3, "+"], "V+": 4, "INB+": [5, "+"], "INB-": [6, "-"], "OUTB": [7, "~"],
                  "OUTC": [8, "~"], "INC-": [9, "-"], "INC+": [10, "+"], "V-": 11, "IND+": [12, "+"], "IND-": [13, "-"], "OUTD": [14, "~"]},
            pins_source="datasheets/analog/OPA2197.pdf p.4, Pin Functions: OPA4197 (D, SOIC-14): OUT A 1, -IN A 2, +IN A 3, V+ 4, +IN B 5, -IN B 6, OUT B 7, OUT C 8, -IN C 9, +IN C 10, V- 11, +IN D 12, -IN D 13, OUT D 14")
JACK = dict(sym="Connector_Audio:AudioJack2_SwitchT", footprint="Connector_Audio:Jack_3.5mm_QingPu_WQP-PJ398SM_Vertical_CircularHoles",
            pins={"TIP": "T", "TN": "TN", "SLEEVE": "S"},
            pins_source="datasheets/connectors/PJ398SM-drawing.jpg, the drawing's schematic, and datasheets/connectors/PJ398SM.kicad_mod, whose pads are named: T the tip (the drawing's pin 3), TN the tip's normally-closed switch contact (pin 2), S the sleeve (pin 1). KiCad's footprint names its pads the same")
POT = dict(sym="Device:R_Potentiometer", footprint="woody:Potentiometer_SongHuei_R0904N_Single_Vertical",
           pins={"CW": [3, "3"], "W": [2, "2"], "CCW": [1, "1"]},
           pins_source="datasheets/connectors/R0904N.pdf p.2 (drawing R09N-003): pins 1-2-3, 2 the wiper, shaft drawn full CCW; clockwise toward 3 is the usual convention [from memory]")
ESD = dict(sym="Device:D_TVS", footprint="Diode_SMD:D_SOD-323",
           pins_source="datasheets/discrete-and-power/NEXPERIA-PESD15VL1BA.pdf Table 2 pinning: 1 cathode (diode 1), 2 cathode (diode 2); bidirectional and symmetric, so either way round")
D4148 = dict(sym="Device:D", footprint="Diode_SMD:D_SOD-123", pins={"K": 1, "A": 2},
             pins_source="datasheets/discrete-and-power/SEMTECH-1N4148W-SOD123.pdf p.1 Pinning: pin 1 cathode, pin 2 anode (SOD-123); KiCad pin 1 cathode")


def bom_rows():
    rows = {}
    for c in ("cv-supply", "dac", "pitch-out", "mod-out", "breath-receive", "breath-shape"):
        for r in csv.DictReader(open(os.path.join(ROOT, "hardware/module", c, "bom.csv"), newline="")):
            rows[r["ref"]] = r
    for r in csv.DictReader(open(os.path.join(ROOT, "hardware/module/bom.csv"), newline="")):
        rows[r["ref"]] = r
    return rows


def passive(D, ref, at, **kw):
    """A resistor or capacitor: symbol and footprint from its BOM row's package."""
    row = D.net["components"][ref].get("of", ref)
    pk = BOM[row]["package"]
    size = re.match(r"(0603|0805|1206)", pk).group(1)
    isc = ref.startswith("C-")
    fp = {"0603": (R0603, C0603), "0805": (R0805, C0805), "1206": (R1206, C1206)}[size][isc]
    D.part(ref, "Device:C" if isc else "Device:R", at, footprint=fp, pins_source=SRC_C if isc else SRC_R, **kw)


BOM = bom_rows()


def bought(D):
    """{ref: (Manufacturer, MPN, LCSC, Assembly)} from the BOM rows' notes."""
    out = {}
    for ref, c in D.net["components"].items():
        r = BOM[c.get("of", ref)]
        n = r["notes"]
        lc = re.search(r"LCSC (C\d+)", n)
        asm = re.search(r"Assembly = (\w+)", n)
        m = re.search(r"([A-Za-z][\w()./ -]*?) ([A-Z0-9][\w,./-]+), LCSC C\d+", n)
        mpn = m.group(2) if m else r["part"]
        out[ref] = [r["manufacturer"], mpn, lc.group(1) if lc else "", asm.group(1) if asm else ""]
    return out


def _lie(ref, kw):
    if ref.startswith("C-"):
        kw.setdefault("ref_at", (0, -2)); kw.setdefault("value_at", (0, 2))


def H(D, ref, x, y, **kw):      # lying, pin 1 left
    _lie(ref, kw)
    passive(D, ref, (x, y, 90), **kw)


def Hr(D, ref, x, y, **kw):     # lying, pin 1 right
    _lie(ref, kw)
    passive(D, ref, (x, y, 270), **kw)


def V(D, ref, x, y, **kw):      # standing, pin 1 up
    passive(D, ref, (x, y, 0), **kw)


def Vr(D, ref, x, y, **kw):     # standing, pin 1 down
    passive(D, ref, (x, y, 180), **kw)


def rails(D, x, y, nets, title="RAILS IN", pitch=4):
    """The rails' ports: one hierarchical label each, drawn into its power symbol."""
    D.note(x - 2, y - 4, title)
    for i, net in enumerate(nets):
        yy = y + pitch * i
        D.wire((x, yy), (x + 6, yy))
        D.label(net, (x, yy), "left")
        D.ps(net, (x + 6, yy))


def jack(D, ref, x, y, tn_gnd_x=None):
    """A PJ398SM with its pins to the left: tip at (x - 2, y), sleeve wired down to ground."""
    D.part(ref, JACK["sym"], (x, y, 180), pins=JACK["pins"], footprint=JACK["footprint"], pins_source=JACK["pins_source"],
           ref_at=(1, -3), value_at=(1, 3))
    D.wire(f"{ref}.SLEEVE", (x - 4, y + 1), (x - 4, y + 4))
    D.ps("GND", (x - 4, y + 4))


def out_chain(D, amp_pt, y, x0, rser, cj, desd, jref, net_amp_wire=True):
    """R (lying) from amp_pt, then the jack node with its capacitor and ESD diode, then the jack."""
    H(D, rser, x0, y)
    D.wire(amp_pt, f"{rser}.1")
    V(D, cj, x0 + 9, y + 1.5)
    D.part(desd, ESD["sym"], (x0 + 18, y + 1.5, 270), footprint=ESD["footprint"], pins_source=ESD["pins_source"])
    jack(D, jref, x0 + 32, y)
    D.wire(f"{rser}.2", f"{cj}.1", f"{desd}.1", f"{jref}.TIP")


def supply_unit(D, ref, unit_at, vp, vn, cp, cn):
    """An op-amp's supply unit with its two decouplers drawn at it: each capacitor is wired to
    the end of its pin's stub, where sch.py puts the rail's symbol."""
    x, y = D.xy(f"{ref}.{vp}")
    V(D, cp, x + 11, y - 1 + 1.5)
    D.wire((x, y - 1), f"{cp}.1")
    x, y = D.xy(f"{ref}.{vn}")
    V(D, cn, x + 11, y + 1 + 1.5)
    D.wire((x, y + 1), f"{cn}.1")
