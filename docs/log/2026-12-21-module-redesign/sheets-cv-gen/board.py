"""Writes hardware/boards/module-cv/module-cv.kicad_sch (the root: six circuit sheets once each and
J-LINK) and gives every symbol in those sheets its reference on this board. Issue #61."""
import os, re, sys, uuid, yaml, json
from draw import ROOT
sys.path.insert(0, ROOT + "/tools")
import sch
q, G = sch.q, 2.54
BOARD = "module-cv"
BD = f"{ROOT}/hardware/boards/{BOARD}"
CIRCUITS = ["cv-supply", "dac", "pitch-out", "mod-out", "breath-receive", "breath-shape"]
JLINK = {1: "AGND_SENSE", 2: "BREATH_SENSE", 3: "GND", 4: "GND", 5: "GND", 6: "P12", 7: "GND", 8: "N12",
         9: "CS_B", 10: "3V3", 11: "SCLK_B", 12: "MOSI_B"}
FLAGS = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else []
STRIP = "--strip-sheet-flags" in sys.argv


def u(*p):
    return sch.u(BOARD, *p)


ROOTU = u("root")
items, libs = [], {}


def lib(lid):
    if lid not in libs:
        l, n = lid.split(":")
        libs[lid] = sch.lib_symbol_text(l, n)[0]
    return libs[lid]


def wire(a, b):
    items.append(f"  (wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) (uuid {u('w', a, b)}))")


def label(net, at, ang):
    just = "left" if ang in (0, 90) else "right"
    items.append(f"  (label {q(net)} (at {at[0]} {at[1]} {ang}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {u('l', net, at)}))")


def text(s, at, size=1.27):
    items.append(f"  (text {q(s)} (at {at[0]} {at[1]} 0) (effects (font (size {size} {size})) (justify left top)) (uuid {u('t', at)}))")


def r(v):
    return round(v, 2)


# ---- the six sheets
POS = {"cv-supply": (5, 3), "dac": (40, 3), "pitch-out": (40, 26), "mod-out": (40, 40),
       "breath-receive": (5, 26), "breath-shape": (5, 42)}
POS = {"cv-supply": (48, 14), "dac": (92, 14), "pitch-out": (136, 14), "mod-out": (136, 36),
       "breath-receive": (48, 44), "breath-shape": (92, 44)}
W = 22
sheet_uuid = {}
for page, c in enumerate(CIRCUITS, 2):
    net = yaml.safe_load(open(f"{ROOT}/hardware/module/{c}/netlist.yaml"))
    left = [p for p, d in net["ports"].items() if d["dir"] != "out"]
    right = [p for p, d in net["ports"].items() if d["dir"] == "out"]
    left.sort(key=lambda p: (p in ("GND",), p in ("P12A", "N12A", "AVDD", "VIO", "P12", "N12", "3V3")))
    x0, y0 = POS[c]
    h = max(len(left), len(right)) + 1
    X, Y = r(x0 * G), r(y0 * G)
    su = sheet_uuid[c] = u("sheet", c)
    pins = []
    for side, names in (("L", left), ("R", right)):
        for i, p in enumerate(names):
            py = r((y0 + 1 + i) * G)
            px, ang, dx = (X, 180, -G) if side == "L" else (r(X + W * G), 0, G)
            typ = {"in": "input", "out": "output", "ref": "passive"}[net["ports"][p]["dir"]]
            pins.append(f"    (pin {q(p)} {typ} (at {px} {py} {ang}) (uuid {u('pin', c, p)}) (effects (font (size 1.27 1.27)) (justify {'left' if side == 'L' else 'right'})))")
            wire((px, py), (r(px + dx), py))
            label(p, (r(px + dx), py), ang)
    items.append(f"""  (sheet (at {X} {Y}) (size {r(W * G)} {r(h * G)}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
    (stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000))
    (uuid {su})
    (property "Sheetname" {q(c)} (at {X} {r(Y - 1.27)} 0) (effects (font (size 1.27 1.27)) (justify left bottom)))
    (property "Sheetfile" {q(f'../../module/{c}/{c}.kicad_sch')} (at {X} {r(Y + h * G + 0.5)} 0) (effects (font (size 1.27 1.27)) (justify left top)))
""" + "\n".join(pins) + f"""
    (instances (project {q(BOARD)} (path "/{ROOTU}" (page "{page}"))))
  )""")

# ---- J-LINK
JX, JY = r(18 * G), r(30 * G)
lid = "Connector_Generic:Conn_02x06_Odd_Even"
lp = sch.lib_pins(lib(lid))
plist = []
for (un, num), (lx, ly, ang, typ, nm) in sorted(lp.items(), key=lambda k: int(k[0][1])):
    x, y = sch.place((JX, JY, 0), lx, ly)
    dx, dy = sch.outward(ang, 0)
    e = (r(x + dx * G), y)
    wire((x, y), e)
    label(JLINK[int(num)], e, 0 if dx > 0 else 180)
    plist.append(f"    (pin {q(num)} (uuid {u('jpin', num)}))")
fields = {"Row": "J-LINK", "Pins": " ".join(f"{k}={k}" for k in range(1, 13)),
          "Note": "Soldered through both module boards, no mated contact (ADR 0032). Pin k is one straight conductor: the same net on both boards, held by tools/kicad.py check. Allocation: hardware/module/module.md, J-LINK. THIS INSTANCE BUYS NOTHING: the power board's J-LINK is the bought part",
          "Pins_source": "header position n on pin n, odd/even across the two rows as a 2x6 header numbers them; pin 1 top left seen from the panel (hardware/module/module.md)",
          "Manufacturer": "", "MPN": "", "LCSC": "", "Assembly": "none"}
items.append(f"""  (symbol (lib_id {q(lid)}) (at {JX} {JY} 0) (unit 1)
    (in_bom no) (on_board yes) (dnp no)
    (uuid {u('J-LINK')})
    (property "Reference" "J7" (at {r(JX + 1.27)} {r(JY - 10.16)} 0) (effects (font (size 1.27 1.27))))
    (property "Value" "2x6 2.54mm pin header" (at {r(JX + 1.27)} {r(JY + 10.16)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "Connector_PinHeader_2.54mm:PinHeader_2x06_P2.54mm_Vertical" (at {JX} {JY} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at {JX} {JY} 0) (effects (font (size 1.27 1.27)) hide))
""" + "\n".join(f"    (property {q(k)} {q(v)} (at {JX} {JY} 0) (effects (font (size 1.27 1.27)) hide))" for k, v in fields.items())
             + "\n" + "\n".join(plist) + f"""
    (instances (project {q(BOARD)} (path "/{ROOTU}" (reference "J7") (unit 1))))
  )""")
text("J-LINK: the one connection to the power board.\nSoldered through both boards; pin k is pin k on both.\nAllocation: hardware/module/module.md", (r(8 * G), r(18 * G)))
text("CV BOARD (PCB-MODULE-CV): the six circuits, once each. Jacks and pots are inside their circuits' sheets.\n"
     "Nets join by name: each sheet pin carries a label, and equal labels are one net.", (r(8 * G), r(6 * G)))

# ---- power flags on the root
if FLAGS:
    text("Rails as this board sees them (PWR_FLAG): P12, N12, 3V3 and GND arrive over J-LINK;\nP12A, N12A, AVDD and VIO are made on cv-supply through a resistor or a regulator.", (r(8 * G), r(64 * G)))
    lib("power:PWR_FLAG")
    for i, n in enumerate(FLAGS):
        x, y = r((10 + 9 * i) * G), r(72 * G)
        items.append(f"""  (symbol (lib_id "power:PWR_FLAG") (at {x} {y} 0) (unit 1)
    (in_bom yes) (on_board yes) (dnp no)
    (uuid {u('flag', n)})
    (property "Reference" "#FLG{i + 1:02d}" (at {x} {r(y - 1.9)} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Value" "PWR_FLAG" (at {x} {r(y - 3.81)} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at {x} {y} 0) (effects (font (size 1.27 1.27)) hide))
    (pin "1" (uuid {u('flagpin', n)}))
    (instances (project {q(BOARD)} (path "/{ROOTU}" (reference "#FLG{i + 1:02d}") (unit 1))))
  )""")
        wire((x, y), (x, r(y + G)))
        label(n, (x, r(y + G)), 270)

libsyms = "\n".join("    " + t.replace(f'(symbol "{l.split(":")[1]}"', f'(symbol {q(l)}', 1).replace("\n  ", "\n    ") for l, t in sorted(libs.items()))
title = "Woody module CV board (hardware/boards/module-cv)"
head = f"""(kicad_sch (version 20250114) (generator "sch.py") (generator_version "9.0")
  (uuid {ROOTU})
  (paper "A3")
  (title_block
    (title {q(title)})
    (comment 7 {q('title: ' + title)})
    (date "")
    (rev "")
    (company "Woody")
    (comment 1 "SOURCE for the board - edit in KiCad 9. board-netlist.yaml is exported from it: python3 tools/kicad.py export hardware/boards/module-cv")
    (comment 2 "Part facts ride on each symbol: Row (BOM row), Pins + Pins_source (pin map and its datasheet), Note")
    (comment 3 "ADR 0019, ADR 0032 - the CV board's six circuits placed once each; J-LINK joins it to the power board")
  )
  (lib_symbols
{libsyms}
  )
"""
os.makedirs(BD, exist_ok=True)
open(f"{BD}/{BOARD}.kicad_sch", "w").write(head + "\n".join(items) + '\n  (sheet_instances (path "/" (page "1")))\n)\n')

# ---- this board's references in the circuit sheets
PRE = {"R-": "R", "C-": "C", "U-": "U", "D-": "D", "J-": "J", "POT-": "RV", "RN-": "RN", "SW-": "SW"}
count, refmap, npwr = {"J": 7}, {}, 0
for c in CIRCUITS:
    p = f"{ROOT}/hardware/module/{c}/{c}.kicad_sch"
    t = open(p).read()
    if STRIP:
        # the per-sheet PWR_FLAG group (flag, its wire, the rail symbol on it, the note): the
        # board's root flags each rail once, and two flags on one net are an ERC error
        for m in list(re.finditer(r'  \(symbol \(lib_id "power:PWR_FLAG"\) \(at ([\d.]+) ([\d.]+) 0\).*?\n  \)\n', t, flags=re.S)):
            bx, by = m.group(1), m.group(2)
            w = re.search(r'  \(wire \(pts \(xy ([\d.]+) ([\d.]+)\) \(xy %s %s\)\).*?\n' % (re.escape(bx), re.escape(by)), t)
            ax, ay = w.group(1), w.group(2)
            ps = re.search(r'  \(symbol \(lib_id "power:[^"]+"\) \(at %s %s \d+\).*?\n  \)\n' % (re.escape(ax), re.escape(ay)), t, flags=re.S)
            for blk in (m.group(0), w.group(0), ps.group(0)):
                assert t.count(blk) == 1
                t = t.replace(blk, "")
        t = re.sub(r'  \(text "Supplied by other circuits \(PWR_FLAG\):".*?\n', "", t)
    # a spare pin that keeps its net's name (a lone label) also takes a no-connect flag, so the
    # board's ERC reads it as left open on purpose
    net = yaml.safe_load(open(f"{ROOT}/hardware/module/{c}/netlist.yaml"))
    for e in net.get("external_endpoints", []):
        m = re.search(r'\(label %s \(at ([\d.]+) ([\d.]+)' % re.escape(q(e)), t)
        nc = f'  (no_connect (at {m.group(1)} {m.group(2)}) (uuid {sch.u(c, "nc", e)}))\n'
        if nc not in t:
            t = t.replace('  (sheet_instances', nc + '  (sheet_instances')
    def one(m):
        global npwr
        ref, unit = m.group(2), m.group(3)
        if ref.startswith("#"):
            key = (c, ref)
            if key not in refmap:
                npwr += 1
                refmap[key] = f"{ref[:4]}{npwr:03d}"
        else:
            key = (c, ref)
            if key not in refmap:
                pre = next(v for k, v in PRE.items() if ref.startswith(k))
                count[pre] = count.get(pre, 0) + 1
                refmap[key] = f"{pre}{count[pre]}"
        mine = f'(project {q(BOARD)} (path "/{ROOTU}/{sheet_uuid[c]}" (reference {q(refmap[key])}) (unit {unit})))'
        return f'(instances {m.group(1)}(reference {q(ref)}) (unit {unit}))) {mine})'
    t = re.sub(r' \(project "%s" \(path "/[0-9a-f-]+/[0-9a-f-]+" \(reference "[^"]+"\) \(unit \d+\)\)\)' % BOARD, "", t)
    t, n = re.subn(r'\(instances (\(project "%s" \(path "/[0-9a-f-]+" )\(reference "([^"]+)"\) \(unit (\d+)\)\)\)\)' % re.escape(c), one, t)
    open(p, "w").write(t)
    print(c, n, "symbol units")
json.dump({f"{c}:{r_}": v for (c, r_), v in refmap.items() if not r_.startswith("#")}, open("/tmp/cvw/refmap.json", "w"), indent=1)
