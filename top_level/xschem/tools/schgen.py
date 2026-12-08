#!/usr/bin/env python3
"""Small writer for label-connected Xschem schematics and box symbols (task 11).

Every instance is placed unrotated; each pin gets a short wire stub and a lab_pin carrying the net
name, so connectivity is by net label only (no long wires to get wrong). Pin positions are read
from the .sym files, the pin order of a symbol is the order of its pin boxes (as Xschem netlists
it), so instances can be given their nets positionally, in deck order.
Symbol lookup: sky130_fd_pr/* in the PDK Xschem library, names with '/' relative to the
repository root, other names in the Xschem devices library. Runs inside IIC-OSIC-TOOLS.
"""
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PDK_XS = "/foss/pdks/sky130A/libs.tech/xschem"
DEV_XS = "/foss/tools/xschem/share/xschem/xschem_library/devices"
HEADER = "v {xschem version=3.4.8RC file_version=1.3}\nG {}\nK {}\nV {}\nS {}\nE {}\n"
STUB = 20

# default MOS attributes of the PDK symbols (junction geometry from W, as in the other blocks)
MOS_ATTR = ('nf=1 ad="expr(\'int((@nf + 1)/2) * @W / @nf * 0.29\')" '
            'pd="expr(\'2*int((@nf + 1)/2) * (@W / @nf + 0.29)\')" '
            'as="expr(\'int((@nf + 2)/2) * @W / @nf * 0.29\')" '
            'ps="expr(\'2*int((@nf + 2)/2) * (@W / @nf + 0.29)\')" '
            'nrd="expr(\'0.29 / @W \')" nrs="expr(\'0.29 / @W \')" sa=0 sb=0 sd=0')


def sym_path(sym):
    if sym.startswith("sky130_fd_pr/"):
        return os.path.join(PDK_XS, sym)
    if "/" in sym:
        return os.path.join(REPO, sym)
    return os.path.join(DEV_XS, sym)


def sym_pins(sym):
    """[(name, x, y)] in symbol order."""
    pins = []
    for ln in open(sym_path(sym)):
        m = re.match(r"B 5 (\S+) (\S+) (\S+) (\S+) \{name=([^ }]+)", ln)
        if m:
            x1, y1, x2, y2 = map(float, m.groups()[:4])
            pins.append((m.group(5), round((x1 + x2) / 2), round((y1 + y2) / 2)))
    if not pins:
        raise RuntimeError(f"no pins in {sym}")
    return pins


class Sch:
    def __init__(self):
        self.body = []
        self.k = 0

    def _lab(self, x, y, rot, net):
        self.k += 1
        self.body.append(f"C {{lab_pin.sym}} {x} {y} {rot} 0 {{name=l{self.k} lab={net}}}")

    def inst(self, sym, x, y, attrs, nets):
        """Place sym at (x, y); nets: list in symbol pin order, or dict pin name -> net."""
        pins = sym_pins(sym)
        if isinstance(nets, (list, tuple)):
            if len(nets) != len(pins):
                raise RuntimeError(f"{sym}: {len(pins)} pins, {len(nets)} nets given")
            nets = dict(zip([p[0] for p in pins], nets))
        if set(nets) != {p[0] for p in pins}:
            raise RuntimeError(f"{sym}: pins {[p[0] for p in pins]} vs nets {sorted(nets)}")
        self.body.append(f"C {{{sym}}} {x} {y} 0 0 {{{attrs}}}")
        xs, ys = [p[1] for p in pins], [p[2] for p in pins]
        for name, px, py in pins:
            ax, ay = x + px, y + py
            # stub away from the symbol, on the side of the pin extents the pin lies on
            if py == min(ys) and py < 0:
                ex, ey, rot = ax, ay - STUB, 3
            elif py == max(ys) and py > 0:
                ex, ey, rot = ax, ay + STUB, 1
            elif px == min(xs) and px < 0:
                ex, ey, rot = ax - STUB, ay, 0
            elif px == max(xs) and px > 0:
                ex, ey, rot = ax + STUB, ay, 2
            else:
                raise RuntimeError(f"{sym}: pin {name} is not on the outside of the symbol")
            self.body.append(f"N {ax} {ay} {ex} {ey} {{lab={nets[name]}}}")
            self._lab(ex, ey, rot, nets[name])

    def mos(self, kind, name, x, y, d, g, s, b, W, L, m=1):
        sym = f"sky130_fd_pr/{kind}.sym"
        self.inst(sym, x, y, f"name={name} W={W} L={L} mult={m} {MOS_ATTR} model={kind} spiceprefix=X",
                  {"D": d, "G": g, "S": s, "B": b})

    def mim(self, name, x, y, top, bot, n, w=15.65):
        self.inst("sky130_fd_pr/cap_mim_m3_1.sym", x, y,
                  f"name={name} model=cap_mim_m3_1 W={w} L={w} MF={n} spiceprefix=X", [top, bot])

    def res(self, kind, name, x, y, p, m, b, L):
        self.inst(f"sky130_fd_pr/{kind}.sym", x, y, f"name={name} L={L} model={kind} mult=1 spiceprefix=X",
                  {"P": p, "M": m, "B": b})

    def cap(self, name, x, y, p, m, value):
        self.inst("capa.sym", x, y, f"name={name} value={value} m=1", [p, m])

    def pin(self, kind, x, y, net):
        self.k += 1
        self.body.append(f"C {{{kind}.sym}} {x} {y} 0 0 {{name=P{self.k} lab={net}}}")

    def text(self, s, x, y, size=0.4):
        self.body.append(f"T {{{s}}} {x} {y} 0 0 {size} {size} {{}}")

    def check(self):
        """Stop if a wire end of one net lies on a wire of another net (an accidental short)."""
        segs = []
        for ln in self.body:
            m = re.match(r"N (\S+) (\S+) (\S+) (\S+) \{lab=([^}]*)\}", ln)
            if m:
                segs.append((*map(float, m.groups()[:4]), m.group(5)))
        for x1, y1, x2, y2, n in segs:
            for px, py in ((x1, y1), (x2, y2)):
                for a1, b1, a2, b2, n2 in segs:
                    if n2 != n and min(a1, a2) <= px <= max(a1, a2) and min(b1, b2) <= py <= max(b1, b2):
                        raise RuntimeError(f"short: net {n} end ({px}, {py}) on a wire of net {n2}")

    def save(self, path):
        self.check()
        open(path, "w", newline="\n").write(HEADER + "\n".join(self.body) + "\n")


def box_symbol(path, title, left, right, top=(), bottom=(), w=None):
    """Write a subcircuit box symbol; pin order = left, right, top, bottom (also the netlist order)."""
    n = max(len(left), len(right), 1)
    w = w or max(160, 20 * max(len(top), len(bottom), 1) + 80)
    h = 40 * n + 40
    x0, y0, x1, y1 = -w // 2, -h // 2, w // 2, h // 2
    out = [ "v {xschem version=3.4.8RC file_version=1.3}", "G {}",
            'K {type=subcircuit\nformat="@name @pinlist @symname"\ntemplate="name=x1"\n}',
            "V {}", "S {}", "E {}",
            f"L 4 {x0} {y0} {x1} {y0} {{}}", f"L 4 {x1} {y0} {x1} {y1} {{}}",
            f"L 4 {x0} {y1} {x1} {y1} {{}}", f"L 4 {x0} {y0} {x0} {y1} {{}}"]
    for i, p in enumerate(left):
        y = y0 + 40 + 40 * i
        out += [f"L 4 {x0 - 20} {y} {x0} {y} {{}}", f"B 5 {x0 - 22.5} {y - 2.5} {x0 - 17.5} {y + 2.5} {{name={p} dir=inout}}",
                f"T {{{p}}} {x0 + 5} {y - 6} 0 0 0.18 0.18 {{}}"]
    for i, p in enumerate(right):
        y = y0 + 40 + 40 * i
        out += [f"L 4 {x1} {y} {x1 + 20} {y} {{}}", f"B 5 {x1 + 17.5} {y - 2.5} {x1 + 22.5} {y + 2.5} {{name={p} dir=inout}}",
                f"T {{{p}}} {x1 - 5} {y - 6} 0 1 0.18 0.18 {{}}"]
    for side, pins, yy, d in (("top", top, y0, -20), ("bottom", bottom, y1, 20)):
        for i, p in enumerate(pins):
            x = x0 + 40 + 20 * i * 2
            out += [f"L 4 {x} {yy} {x} {yy + d} {{}}",
                    f"B 5 {x - 2.5} {yy + d - 2.5} {x + 2.5} {yy + d + 2.5} {{name={p} dir=inout}}",
                    f"T {{{p}}} {x - 4} {yy + (6 if d < 0 else -6)} {3 if d < 0 else 1} 0 0.15 0.15 {{}}"]
    out += [f"T {{{title}}} {x0} {y0 - 50} 0 0 0.3 0.3 {{}}", f"T {{@name}} {x0} {y1 + 30} 0 0 0.25 0.25 {{}}"]
    open(path, "w", newline="\n").write("\n".join(out) + "\n")
