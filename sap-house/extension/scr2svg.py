"""Minimal ARES/AutoCAD .scr -> SVG reader for the commands make_awning_scr.py emits
(_-LAYER, _LINE, _PLINE, _CIRCLE, _TEXT, _DIMLINEAR). Used by permit_set.py so the permit
sheets show exactly the geometry the ARES drawing gets.

parse(path) -> list of entities: dicts with kind, layer and points/text.
"""
from pathlib import Path


def _pt(s):
    x, y = s.split(",")
    return float(x), float(y)


def parse(path):
    lines = [l.rstrip("\n") for l in Path(path).read_text(encoding="utf-8").splitlines()]
    ents, layer, i = [], "0", 0
    while i < len(lines):
        c = lines[i].strip()
        i += 1
        if c == "_-LAYER":
            # _M <name> _C <color> <blank> <blank>
            layer = lines[i + 1].strip()
            i += 6
        elif c in ("_LINE", "_PLINE"):
            pts, closed = [], False
            while i < len(lines):
                s = lines[i].strip()
                if s == "":
                    i += 1
                    break
                if s in ("_C", "C"):
                    closed = True
                    i += 1
                    break
                if "," not in s:
                    break
                pts.append(_pt(s))
                i += 1
            ents.append({"kind": "poly", "layer": layer, "pts": pts, "closed": closed})
        elif c == "_CIRCLE":
            ents.append({"kind": "circle", "layer": layer, "c": _pt(lines[i]), "r": float(lines[i + 1])})
            i += 2
        elif c == "_TEXT":
            ents.append({"kind": "text", "layer": layer, "at": _pt(lines[i]), "h": float(lines[i + 1]),
                         "rot": float(lines[i + 2]), "s": lines[i + 3]})
            i += 4
        elif c == "_DIMLINEAR":
            ents.append({"kind": "dim", "layer": layer, "a": _pt(lines[i]), "b": _pt(lines[i + 1]),
                         "at": _pt(lines[i + 2])})
            i += 3
    return ents


def bounds(ents, pred=lambda e: True):
    xs, ys = [], []
    for e in ents:
        if not pred(e):
            continue
        if e["kind"] == "poly":
            xs += [p[0] for p in e["pts"]]; ys += [p[1] for p in e["pts"]]
        elif e["kind"] == "circle":
            xs += [e["c"][0] - e["r"], e["c"][0] + e["r"]]; ys += [e["c"][1] - e["r"], e["c"][1] + e["r"]]
        elif e["kind"] == "text":
            xs.append(e["at"][0]); ys.append(e["at"][1])
    return min(xs), min(ys), max(xs), max(ys)
