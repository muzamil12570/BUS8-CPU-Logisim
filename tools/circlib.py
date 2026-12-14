"""Tiny helper library that writes Logisim Evolution 3.9 .circ XML.
Port positions are measured from Logisim itself (Inspect -geom) and cached in geom.json."""
import json, os, subprocess
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "geom.json")
LIBS = {"wiring": "0", "gates": "1", "plexers": "2", "arith": "3", "memory": "4", "io": "5", "base": "8"}
OPP = {"e": "west", "w": "east", "n": "south", "s": "north"}
DXY = {"e": (1, 0), "w": (-1, 0), "n": (0, -1), "s": (0, 1)}

def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    return str(v)

class Geo:
    def __init__(self):
        self.d = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
        self.missing = {}
    @staticmethod
    def key(lib, name, attrs):
        a = {k: fmt(v) for k, v in attrs.items() if k not in ("label", "contents", "text", "value", "initial", "labelloc", "radix", "highDuration", "lowDuration")}
        return json.dumps([lib, name, sorted(a.items())])
    def get(self, lib, name, attrs):
        k = self.key(lib, name, attrs)
        if k in self.d:
            return self.d[k]
        self.missing[k] = (lib, name, {kk: vv for kk, vv in attrs.items() if kk not in ("label", "contents", "text")})
        return None
    def save(self):
        json.dump(self.d, open(CACHE, "w"), indent=0)

GEO = Geo()

class Comp:
    def __init__(self, sheet, lib, name, loc, attrs):
        self.sheet, self.lib, self.name, self.loc, self.attrs = sheet, lib, name, loc, attrs
        self.g = {"ends": [], "bounds": None} if name == "Text" else GEO.get(lib, name, attrs)
    def p(self, i):
        if self.g is None:
            return (self.loc[0], self.loc[1])
        ends = self.g["ends"]
        if isinstance(i, str):
            m = [e for e in ends if e[5] == i]
            if len(m) != 1 and GEO.missing:
                return (self.loc[0], self.loc[1])
            assert len(m) == 1, (self.name, i, [e[5] for e in ends])
            e = m[0]
        else:
            e = ends[i]
        return (self.loc[0] + e[0], self.loc[1] + e[1])
    def xml(self):
        lib = f' lib="{LIBS[self.lib]}"' if self.lib else ""
        s = f'    <comp{lib} loc="({self.loc[0]},{self.loc[1]})" name="{escape(self.name)}">'
        for k, v in self.attrs.items():
            v = fmt(v)
            if "\n" in v:
                s += f'\n      <a name="{k}">{escape(v)}</a>'
            else:
                s += f'\n      <a name="{k}" val="{escape(v, {chr(34): "&quot;"})}"/>'
        return s + "\n    </comp>"

class Sheet:
    def __init__(self, name, appearance=None):
        self.name, self.comps, self.wires = name, [], []
        self.appearance = appearance
    def add(self, lib, name, loc, **attrs):
        c = Comp(self, lib, name, loc, attrs)
        self.comps.append(c)
        return c
    def w(self, *pts):
        for a, b in zip(pts, pts[1:]):
            if not (a[0] == b[0] or a[1] == b[1]):
                assert GEO.missing, ("diagonal wire", self.name, a, b)
                continue
            if a != b:
                self.wires.append((a, b))
    def stub(self, pt, d, n):
        dx, dy = DXY[d]
        q = (pt[0] + dx * n, pt[1] + dy * n)
        self.w(pt, q)
        return q
    def tun(self, pt, d, label, width=1, n=20):
        q = self.stub(pt, d, n) if n else pt
        self.add("wiring", "Tunnel", q, facing=OPP[d], width=width, label=label)
        return q
    def const(self, pt, d, value, width=1, n=20):
        q = self.stub(pt, d, n) if n else pt
        self.add("wiring", "Constant", q, facing=OPP[d], width=width, value=hex(value))
        return q
    def pin_in(self, loc, label, width=1, n=30, net=None, **kw):
        self.add("wiring", "Pin", loc, facing="east", output=False, width=width, label=label, **kw)
        if net is not False:
            self.tun(loc, "e", net or label, width, n)
    def pin_out(self, loc, label, width=1, n=30, net=None, **kw):
        self.add("wiring", "Pin", loc, facing="west", output=True, width=width, label=label, **kw)
        if net is not False:
            self.tun(loc, "w", net or label, width, n)
    def text(self, loc, txt, size=None, bold=False):
        attrs = dict(text=txt)
        if size:
            attrs["font"] = f"SansSerif {'bold' if bold else 'plain'} {size}"
        self.comps.append(Comp(self, "base", "Text", loc, attrs))

    def finalize(self):
        """Split wires wherever another wire's endpoint lands on their interior (= a junction)."""
        changed = True
        while changed:
            changed = False
            ends = set()
            for a, b in self.wires:
                ends.add(a); ends.add(b)
            new = []
            for a, b in self.wires:
                pts = [p for p in ends if p != a and p != b and on_seg(p, a, b)]
                if pts:
                    changed = True
                    pts.sort(key=lambda p: abs(p[0] - a[0]) + abs(p[1] - a[1]))
                    chain = [a] + pts + [b]
                    new += list(zip(chain, chain[1:]))
                else:
                    new.append((a, b))
            self.wires = list(dict.fromkeys(tuple(sorted(w)) for w in new))
        # warn about component ends on wire interiors (would NOT connect in Logisim)
        for c in self.comps:
            if c.g is None: continue
            for i in range(len(c.g["ends"])):
                p = c.p(i)
                for a, b in self.wires:
                    if p != a and p != b and on_seg(p, a, b):
                        print(f"WARNING {self.name}: {c.name} end{i} at {p} lies inside wire {a}-{b}")

    def xml(self):
        self.finalize()
        out = [f'  <circuit name="{self.name}">', f'    <a name="circuit" val="{self.name}"/>']
        if self.appearance:
            out.append(f'    <a name="appearance" val="{self.appearance}"/>')
        for a, b in self.wires:
            out.append(f'    <wire from="({a[0]},{a[1]})" to="({b[0]},{b[1]})"/>')
        out += [c.xml() for c in self.comps]
        out.append("  </circuit>")
        return "\n".join(out)

def on_seg(p, a, b):
    if a[0] == b[0] == p[0]:
        return min(a[1], b[1]) < p[1] < max(a[1], b[1])
    if a[1] == b[1] == p[1]:
        return min(a[0], b[0]) < p[0] < max(a[0], b[0])
    return False

HEADER = '''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<project source="3.9.0" version="1.0">
  This file is intended to be loaded by Logisim-evolution v3.9.0 (https://github.com/logisim-evolution/).
  <lib desc="#Wiring" name="0"/>
  <lib desc="#Gates" name="1"/>
  <lib desc="#Plexers" name="2"/>
  <lib desc="#Arithmetic" name="3"/>
  <lib desc="#Memory" name="4"/>
  <lib desc="#I/O" name="5"/>
  <lib desc="#Base" name="8"/>
  <main name="{main}"/>
  <options>
    <a name="gateUndefined" val="ignore"/>
    <a name="simlimit" val="1000"/>
    <a name="simrand" val="0"/>
  </options>
'''

def project_xml(sheets, main):
    return HEADER.format(main=main) + "\n".join(s.xml() for s in sheets) + "\n</project>\n"

def measure(sheets, jar, inspect_cp):
    """Write a probe file with every missing component and read back port offsets."""
    if not GEO.missing:
        return False
    probe = Sheet("geomprobe")
    keys = {}
    for i, (k, (lib, name, attrs)) in enumerate(GEO.missing.items()):
        loc = (400 + (i % 10) * 600, 400 + (i // 10) * 600)
        probe.comps.append(Comp(probe, lib, name, loc, attrs))
        keys[loc] = k
    path = os.path.join(HERE, "_probe.circ")
    subs = [s for s in sheets]
    open(path, "w").write(project_xml(subs + [probe], "geomprobe"))
    env = dict(os.environ); env.pop("JAVA_TOOL_OPTIONS", None); env.pop("_JAVA_OPTIONS", None)
    out = subprocess.run(["java", "-Djava.awt.headless=true", "-cp", f"{jar}:{inspect_cp}", "Inspect", path, "-geom"],
                         capture_output=True, text=True, env=env, timeout=120).stdout
    for line in out.splitlines():
        f = line.split("\t")
        if f[0] == "G":
            k = keys[(int(f[1]), int(f[2]))]
            GEO.d.setdefault(k, {"ends": [], "bounds": None})["ends"].append([int(f[4]), int(f[5]), int(f[6]), f[7], int(f[3]), f[8]])
        elif f[0] == "B":
            k = keys[(int(f[1]), int(f[2]))]
            GEO.d.setdefault(k, {"ends": []})["bounds"] = [int(x) for x in f[3:7]]
    lost = [k for k in GEO.missing if k not in GEO.d]
    assert not lost, lost
    GEO.save()
    GEO.missing.clear()
    return True
