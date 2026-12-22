"""Bought-part fields from the BOM rows' notes -> tools/kicad.py set-field."""
import subprocess, sys, yaml, os
from draw import ROOT
sys.path.insert(0, ROOT + "/tools")
import kicad
from common import BOM, bought
class X: pass
SPECIAL = {"J-CV": ["Qingpu", "WQP-PJ398SM", "", "hand"], "POT-GAIN": ["Song Huei", "R0904N-B50K", "", "hand"],
           "POT-OFFSET": ["Song Huei", "R0904N-B10K", "", "hand"], "POT-RESP": ["Alpha", "RV09AF-40-25B-B50K-0C", "", "hand"]}
for c in sys.argv[1:]:
    d = X(); d.net = yaml.safe_load(open(f"{ROOT}/hardware/module/{c}/netlist.yaml"))
    sch = f"{ROOT}/hardware/module/{c}/{c}.kicad_sch"
    for ref, v in bought(d).items():
        row = d.net["components"][ref].get("of", ref)
        v = SPECIAL.get(row, v)
        assert v[3] in ("machine", "hand"), (ref, v)
        for f, val in zip(("Manufacturer", "MPN", "LCSC", "Assembly"), v):
            kicad.set_field(sch, ref, f, val)
    print(c, "fields set")
