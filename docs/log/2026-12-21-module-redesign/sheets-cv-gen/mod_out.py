from draw import Draw
from common import *
D = Draw("hardware/module/mod-out", "A3", "Mod outputs 1-4 (hardware/module/mod-out)",
         "ADR 0019, ADR 0032 - four bipolar CV outputs: V = 5 x TAP - 4 x DAC, one shared tap", {"GND": "GND", "P12A": "+12V", "N12A": "-12V"})
N = lambda net, at, d="right": D.label(net, at, d, local=True)
D.note(8, 8, "THE TAP: DAC OUT6 divided 30k / 120k, on all four (+) inputs. C-TAP makes it as slow as the channels.")
H(D, "R-TAP-TOP", 14, 16)
D.port("DAC_MODREF", "R-TAP-TOP.1", "left", 5)
V(D, "R-TAP-BOT", 19, 17.5)
V(D, "C-TAP", 29, 17.5)
D.wire("R-TAP-TOP.2", "R-TAP-BOT.1", "C-TAP.1", (34, 16))
N("MOD_TAP", (30, 16))
units = {}
Y = {1: 30, 2: 52, 3: 74, 4: 96}
for k in Y:
    units[k] = (62, Y[k])
units[5] = (140, 30)
D.part("U-QB", OPA4["sym"], units=units, **OPTXT, pins=OPA4["pins"], footprint=OPA4["footprint"], pins_source=OPA4["pins_source"])
D.note(40, 22, "FOUR IDENTICAL CHANNELS: inverting, gain -4 about the tap; 1k and the jack's 1 nF outside the loop")
for k, y in Y.items():
    s = "ABCD"[k - 1]
    H(D, f"R-IN-MOD{k}", 48, y + 1)
    D.port(f"DAC_MOD{k}", f"R-IN-MOD{k}.1", "left", 4)
    D.wire(f"R-IN-MOD{k}.2", (54, y + 1), f"U-QB.IN{s}-")
    H(D, f"R-FB-MOD{k}", 62, y + 6)
    H(D, f"C-FB-MOD{k}", 62, y + 11)
    D.wire((54, y + 1), (54, y + 6), f"R-FB-MOD{k}.1")
    D.wire((54, y + 6), (54, y + 11), f"C-FB-MOD{k}.1")
    D.wire(f"U-QB.OUT{s}", (70, y))
    D.wire((70, y), (70, y + 6), f"R-FB-MOD{k}.2")
    D.wire((70, y + 6), (70, y + 11), f"C-FB-MOD{k}.2")
    N(f"MOD{k}_M", (54, y + 1), "left") if False else N(f"MOD{k}_M", (54.5, y + 6))
    N(f"MOD{k}_AMP", (66, y))
    out_chain(D, (70, y), y, 80, f"R-OUT-MOD{k}", f"C-JACK-MOD{k}", f"D-ESD-MOD{k}", f"J-MOD{k}")
    N(f"MOD{k}_OUT", (101, y))
    D.wire((34, y - 1), f"U-QB.IN{s}+")
    if k > 1:
        D.wire((34, Y[k - 1] - 1), (34, y - 1))
D.wire((34, 16), (34, Y[1] - 1))
D.note(128, 20, "U-QB's supply: decouplers at pins 4 and 11")
supply_unit(D, "U-QB", None, "V+", "V-", "C-DEC-QB-P", "C-DEC-QB-N")
rails(D, 132, 50, ["P12A", "N12A", "GND"], "RAILS IN (cv-supply)")
D.emit(flags_at=(130, 70))
