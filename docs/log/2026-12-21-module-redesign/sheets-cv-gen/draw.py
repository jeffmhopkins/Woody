"""Drawing helper for the module-cv circuit sheets (issue #61): writes schematic.yaml for
tools/sch.py from placements and wires given in 2.54 mm grid units, pin positions read
from the same libraries sch.py reads. Throwaway: once a sheet exists it is the source."""
import os, sys, yaml, csv, re, subprocess
ROOT = os.environ.get("WOODY", "/home/user/wt-cv")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import sch
G = 2.54


def mm(v):
    return round(v * G, 4)


class Draw:
    def __init__(s, cdir, paper, title, comment, power):
        s.cdir = cdir
        s.d = os.path.join(ROOT, cdir)
        s.net = yaml.safe_load(open(os.path.join(s.d, "netlist.yaml")))
        s.paper, s.title, s.comment, s.power = paper, title, comment, power
        s.comps, s.wires, s.labels, s.pwr, s.notes = {}, [], [], [], []
        s.pos = {}
        s.wired = set()

    # -- parts
    def part(s, ref, sym, at=None, units=None, pins=None, **kw):
        c = {"symbol": sym}
        if units:
            c["units"] = {k: [mm(v[0]), mm(v[1]), v[2] if len(v) > 2 else 0] for k, v in units.items()}
        else:
            c["at"] = [mm(at[0]), mm(at[1]), at[2] if len(at) > 2 else 0]
        if pins:
            c["pins"] = pins
        for k, v in kw.items():
            if k in ("ref_at", "value_at"):
                v = [mm(v[0]), mm(v[1])]
            c[k] = v
        s.comps[ref] = c
        lib, name = sym.split(":")
        text, _ = sch.lib_symbol_text(lib, name)
        lp = sch.lib_pins(text)
        us = {int(k): v for k, v in c["units"].items()} if "units" in c else {1: c["at"]}
        pm = {str(k): str(v[0] if isinstance(v, list) else v) for k, v in (pins or {}).items()}
        for n in s.net["components"][ref]["pins"]:
            n = str(n)
            num = pm.get(n, n)
            hit = [(un, p) for (un, nm), p in lp.items() if nm == num]
            if not hit:
                sys.exit(f"draw: {ref}.{n} -> pin {num} not in {sym}")
            un, (lx, ly, ang, typ, lname) = hit[0]
            at_ = us.get(un) if un else us[min(us)]
            if at_ is None:
                sys.exit(f"draw: {ref} unit {un} not placed")
            x, y = sch.place(tuple(at_), lx, ly)
            s.pos[f"{ref}.{n}"] = (x / G, y / G)

    def xy(s, p, dx=0, dy=0):
        if isinstance(p, str):
            if p not in s.pos:
                sys.exit(f"draw: no pin {p}")
            x, y = s.pos[p]
        else:
            x, y = p
        return (round(x + dx, 4), round(y + dy, 4))

    # -- wires: points are "REF.pin" or (x, y); "-|" / "|-" between two points makes the corner
    def wire(s, *pts):
        out, prev, mode = [], None, None
        for p in pts:
            if p in ("-|", "|-"):
                mode = p
                continue
            q = s.xy(p)
            if prev is not None and prev[0] != q[0] and prev[1] != q[1]:
                if mode is None:
                    sys.exit(f"draw: wire {prev} -> {q} ({p}) is not orthogonal in {s.cdir}")
                corner = (q[0], prev[1]) if mode == "-|" else (prev[0], q[1])
                out.append([mm(corner[0]), mm(corner[1])])
            mode = None
            if isinstance(p, str):
                out.append(p)
                s.wired.add(p)
            else:
                out.append([mm(q[0]), mm(q[1])])
            prev = q
        s.wires.append(out)

    def label(s, net, at, d="left", local=False):
        if net not in s.net["nets"]:
            sys.exit(f"draw: label {net} is not a net of {s.cdir}")
        at = s.xy(at)
        lb = {"net": net, "at": [mm(at[0]), mm(at[1])], "dir": d}
        if local:
            lb["local"] = True
        s.labels.append(lb)

    def port(s, net, frm, d, length=3):
        """A wire from `frm` running `length` grid units in direction d, ending in the port's label."""
        a = s.xy(frm)
        dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[d]
        b = (a[0] + dx * length, a[1] + dy * length)
        s.wire(frm, b)
        s.label(net, b, d)
        return b

    def ps(s, net, at):
        at = s.xy(at)
        s.pwr.append({"net": net, "at": [mm(at[0]), mm(at[1])]})

    def note(s, x, y, text):
        s.notes.append({"at": [mm(x), mm(y)], "text": text})

    def split(s):
        """KiCad joins a wire END to another wire only where that wire also ends: break every
        segment at each point where another segment ends inside it (a T), keeping pin names."""
        segs = []
        for poly in s.wires:
            for a, b in zip(poly, poly[1:]):
                segs.append((a, b))
        def P(p):
            return tuple(round(v * G, 4) for v in s.pos[p]) if isinstance(p, str) else (round(p[0], 4), round(p[1], 4))
        ends = {P(p) for sg in segs for p in sg}
        out = []
        for a, b in segs:
            pa, pb = P(a), P(b)
            mids = [e for e in ends if e not in (pa, pb) and
                    ((e[0] == pa[0] == pb[0] and min(pa[1], pb[1]) < e[1] < max(pa[1], pb[1])) or
                     (e[1] == pa[1] == pb[1] and min(pa[0], pb[0]) < e[0] < max(pa[0], pb[0])))]
            mids.sort(key=lambda e: abs(e[0] - pa[0]) + abs(e[1] - pa[1]))
            chain = [a] + [[e[0], e[1]] for e in mids] + [b]
            out += [[x, y] for x, y in zip(chain, chain[1:])]
        s.wires = out

    def emit(s, flags_at=(8, 100)):
        s.split()
        lay = {"name": os.path.basename(s.cdir), "paper": s.paper, "hierarchical": True,
               "title": {"title": s.title, "comment": s.comment}, "power": s.power,
               "flags_at": [mm(flags_at[0]), mm(flags_at[1])],
               "components": s.comps, "wires": s.wires, "labels": s.labels, "power_symbols": s.pwr, "notes": s.notes}
        head = ("# PLACEMENT for the first KiCad sheet of this circuit - tools/sch.py (issue #61).\n"
                "# Written by docs/log/2026-12-21-module-redesign/sheets-cv-gen/. Deleted once the sheet is the source.\n")
        open(os.path.join(s.d, "schematic.yaml"), "w").write(head + yaml.safe_dump(lay, sort_keys=False, width=200, allow_unicode=True))
