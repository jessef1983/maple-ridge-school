"""Building-permit drawing set for the sap house extension (Town of Esopus).

11x17 landscape sheets, every view generated from make_awning_scr.py (and the ARES script it
writes, via scr2svg.py), so the permit set, the ARES drawing, the post layout and the BOM all
share one geometry. Also renders load-check.md (from load_check.py) as a calc appendix.

Output: permit-set.html -> permit-set.pdf.
PRELIMINARY: issued for the engineer's review and seal, not for construction.

--simple writes permit-set-simple.html instead: the Town of Esopus online application set (cover,
floor plan, elevations) with no structural sheets, calcs, engineer notes, seal or signature boxes.

Print to PDF with headless Chrome:
  chrome --headless=new --no-pdf-header-footer --print-to-pdf=permit-set.pdf permit-set.html
  chrome --headless=new --no-pdf-header-footer --print-to-pdf=permit-set-simple.pdf permit-set-simple.html
"""
import contextlib
import io
import re
import runpy
import sys
from datetime import date
from html import escape
from math import cos, sin, radians
from pathlib import Path

import scr2svg

HERE = Path(__file__).parent
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(HERE / "make_awning_scr.py"))
    ne = runpy.run_path(str(HERE / "north_elevation.py"))
    lc = runpy.run_path(str(HERE / "load_check.py"))
G = {k: v for k, v in g.items() if k.isupper()}
globals().update(G)
rb, eb, ex_top, ex_roof, new_top, new_roof, vdepth = (g[k] for k in (
    "rb", "eb", "ex_top", "ex_roof", "new_top", "new_roof", "vdepth"))
ftin = ne["ftin"]
ENTS = scr2svg.parse(HERE / "sap-house-awning.scr")
TODAY = date.today().isoformat()
SIMPLE = "--simple" in sys.argv

# ---- derived real-coordinate geometry (east = +x, north = +y) -------------
mx = lambda x: 2 * CX - x
EXr, WXr = mx(g["WX"]), mx(g["EX"])            # real east eave line / woodshed outer post line
BEXr, BWXr = mx(g["BWX"]), mx(g["BEX"])        # real east purlin (LVL) / west purlin (room west wall)
MY = MID_YS[0]
R_WL, R_EL, IN_H, OUT_H = g["R_WL"], g["R_EL"], g["IN_H"], g["OUT_H"]
EW_OUT = R_EL + OUT_H                           # outside face of the room's east wall
RW_OUT = R_WL - OUT_H                           # outside face of the room's west wall
WS_OUT = WXr - POST / 2 - 1                     # outside face of the woodshed posts / eave beam
WW_OUT = WS_OUT                                 # west extent of the new work
NW_OUT = PY + OUT_H                             # outside face of the north wall
HW = IN_W / 2 + WALL_T
TAIL_U = HW + TAIL
ROOF_V = vdepth(NEW_ROOFING, SKIRT)
RIDGE_TOP = MAIN_PEAK + vdepth(EX_RAFTER_D + BATTEN + SHAKE, MAIN_PITCH)
porch_rb = lambda a: RIDGE_RB - a * GABLE
porch_top = lambda a: porch_rb(a) + vdepth(RAFTER_D, GABLE)
PORCH_RIDGE = porch_top(0) + ROOF_V
FASCIA_TOP = new_top(TAIL)
ROOF_EDGE = new_roof(TAIL)
MAIN_EAVE = ex_roof(EX_OVERHANG)
MAIN_EAVE_BOT = eb(EX_OVERHANG)
CHIM_TOP, CHIM_PEN, STOVE_Y = g["CHIM_TOP"], g["pen"], g["STOVE_Y"]
STACK_Y = 42.88
for e in ENTS:
    if e["layer"] == "EXIST-ROOF" and e["kind"] == "circle":
        STACK_Y = e["c"][1]

A_EX = (E_FACE - W_FACE) * (N_FACE - S_FACE) / 144
A_EAST = (EXr + POST / 2 + 1 - E_FACE) * (N_FACE - (S_END - POST / 2)) / 144
A_NORTH = (R_EL - R_WL - 2 * IN_H) * (PY - IN_H - N_FACE - STUD - LINER) / 144     # inside the walls
A_SHED = (R_WL - OUT_H - WS_OUT) * (PF - N_FACE) / 144
A_TOTAL = A_EX + A_EAST + (EW_OUT - RW_OUT) * (NW_OUT - N_FACE) / 144
OPENS = list(OPENINGS)
N_WIN = sum(1 for o in OPENS if o[3] == "win")


# ===== generic SVG view ======================================================
class View:
    """Drawing-inch SVG. world (x, y) with y UP; scale = drawing inches per paper inch."""
    def __init__(self, x0, y0, x1, y1, scale):
        self.x0, self.y0, self.x1, self.y1, self.k = x0, y0, x1, y1, scale
        self.s = []

    def fs(self, pt):                            # font size in user units for a given point size
        return pt / 72 * self.k

    def P(self, x, y): return (x - self.x0, self.y1 - y)

    def poly(self, pts, cls, closed=True):
        tag = "polygon" if closed else "polyline"
        self.s.append(f'<{tag} points="%s" class="{cls}"/>' % " ".join("%.2f,%.2f" % self.P(*p) for p in pts))

    def box(self, xa, ya, xb, yb, cls):
        self.poly([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], cls)

    def ln(self, a, b, cls):
        self.s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" class="%s"/>' % (*self.P(*a), *self.P(*b), cls))

    def circ(self, c, r, cls):
        self.s.append('<circle cx="%.2f" cy="%.2f" r="%.2f" class="%s"/>' % (*self.P(*c), r, cls))

    def arc(self, c, r, a0, a1, cls):
        pts = [(c[0] + r * cos(radians(a0 + (a1 - a0) * i / 16)), c[1] + r * sin(radians(a0 + (a1 - a0) * i / 16)))
               for i in range(17)]
        self.poly(pts, cls, closed=False)

    def tx(self, x, y, s, pt=7, anchor="start", rot=0, bold=False, cls="t"):
        u, v = self.P(x, y)
        tr = f' transform="rotate({rot} {u:.2f} {v:.2f})"' if rot else ""
        b = ' font-weight="bold"' if bold else ""
        self.s.append(f'<text x="{u:.2f}" y="{v:.2f}" font-size="{self.fs(pt):.2f}" class="{cls}" '
                      f'text-anchor="{anchor}"{b}{tr}>{escape(s)}</text>')

    def lead(self, target, at, s, pt=6.5, anchor="start"):
        dx = -1 if anchor == "start" else 1
        self.ln(target, (at[0] + dx * self.fs(pt) * 0.3, at[1] + self.fs(pt) * 0.3), "lead")
        self.circ(target, self.fs(pt) * 0.12, "dot")
        self.tx(*at, s, pt, anchor)

    def dim(self, a, b, off, horiz, pt=6.5, text=None):
        """Dimension a->b; for horiz, the dim line is at y=off, else at x=off."""
        if horiz:
            pa, pb = (a[0], off), (b[0], off)
        else:
            pa, pb = (off, a[1]), (off, b[1])
        self.ln(a, pa, "ext"); self.ln(b, pb, "ext"); self.ln(pa, pb, "dim")
        t = self.fs(pt) * 0.35
        for p in (pa, pb):
            u, v = self.P(*p)
            self.s.append(f'<line x1="{u - t:.2f}" y1="{v + t:.2f}" x2="{u + t:.2f}" y2="{v - t:.2f}" class="tick"/>')
        s = text or ftin(abs(b[0] - a[0]) if horiz else abs(b[1] - a[1]))
        if horiz:
            self.tx((a[0] + b[0]) / 2, off + self.fs(pt) * 0.35, s, pt, "middle", cls="d")
        else:
            self.tx(off - self.fs(pt) * 0.35, (a[1] + b[1]) / 2, s, pt, "middle", rot=-90, cls="d")

    def level(self, x_from, x_tag, z, s, pt=6.5):
        self.ln((x_from, z), (x_tag, z), "lvl")
        u, v = self.P(x_tag, z)
        r = self.fs(pt) * 0.4
        self.s.append(f'<polygon points="{u:.2f},{v:.2f} {u - r:.2f},{v - r * 1.4:.2f} {u + r:.2f},{v - r * 1.4:.2f}" class="lvltri"/>')
        self.tx(x_tag + r * 1.6, z + self.fs(pt) * 0.1, f"{ftin(z)}  {s}", pt, cls="d")

    def north(self, x, y, size):
        self.poly([(x, y + size), (x - size * 0.35, y - size * 0.3), (x, y - size * 0.05), (x + size * 0.35, y - size * 0.3)], "na")
        self.tx(x, y + size * 1.25, "N", 9, "middle", bold=True)

    def raw(self, s): self.s.append(s)

    def svg(self, cls=""):
        w, h = self.x1 - self.x0, self.y1 - self.y0
        return (f'<svg class="{cls}" xmlns="http://www.w3.org/2000/svg" width="{w / self.k:.3f}in" '
                f'height="{h / self.k:.3f}in" viewBox="0 0 {w:.2f} {h:.2f}">' + "".join(self.s) + "</svg>")


def scr_into(v, layers, region=None, dx=0.0, dy=0.0, text_pt=6.5, skip_text=()):
    """Draw scr entities on `layers` into view v, optionally clipped to a region (x0,y0,x1,y1)."""
    def inside(pts):
        if region is None: return True
        x0, y0, x1, y1 = region
        return all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in pts)
    for e in ENTS:
        L = e["layer"]
        if L not in layers: continue
        cls = layers[L]
        if e["kind"] == "poly" and inside(e["pts"]):
            v.poly([(x + dx, y + dy) for x, y in e["pts"]], cls, e["closed"])
        elif e["kind"] == "circle" and inside([e["c"]]):
            v.circ((e["c"][0] + dx, e["c"][1] + dy), e["r"], cls)
        elif e["kind"] == "text" and inside([e["at"]]) and not any(k in e["s"] for k in skip_text):
            v.tx(e["at"][0] + dx, e["at"][1] + dy, e["s"], text_pt * (1.3 if e["h"] >= 5 else 1),
                 bold=e["h"] >= 5)
        elif e["kind"] == "dim" and inside([e["a"], e["b"]]):
            a, b, at = e["a"], e["b"], e["at"]
            if abs(a[1] - b[1]) < 0.01 or (abs(a[0] - b[0]) > 0.01 and not (min(a[1], b[1]) <= at[1] <= max(a[1], b[1]))):
                v.dim((a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy), at[1] + dy, True, text_pt)
            else:
                v.dim((a[0] + dx, a[1] + dy), (b[0] + dx, b[1] + dy), at[0] + dx, False, text_pt)


# ===== A-101 floor plan =======================================================
def existing_building(v):
    v.box(W_FACE, S_FACE, E_FACE, N_FACE, "exwall")
    v.box(W_FACE + WALL_T, S_FACE + WALL_T, E_FACE - WALL_T, N_FACE - WALL_T, "exfloor")
    for e in ENTS:
        if e["layer"] == "EXIST-POST":
            v.poly(e["pts"], "expost")


def win_tags(v, pt=6.5):
    for w, c, wd, k in OPENS:
        if k != "win":
            continue
        if w == "W":
            v.tx(RW_OUT - 10, c, "W1", pt, "middle", rot=-90, bold=True)
        elif w == "E":
            v.tx(EW_OUT + 14, c, "W1", pt, "middle", rot=-90, bold=True)
        elif w == "N":
            v.tx(c, NW_OUT + 8, "W1", pt, "middle", bold=True)


def floor_plan():
    x0, x1 = WS_OUT - 150, EW_OUT + 140
    y0, y1 = S_FACE - 90, NW_OUT + 70
    v = View(x0, y0, x1, y1, 96)
    existing_building(v)
    v.box(CX - 18, N_FACE - WALL_T - 0.5, CX + 18, N_FACE + 0.5, "cutout")   # new door, old window removed
    scr_into(v, {"EXT-FUTURE": "future", "EXT-PIER": "pier", "EXT-WALL": "newwall", "EXT-POST": "post",
                 "EXT-SLAB": "slabline", "EXT-STOVE": "stove"})
    # doors
    c = [o[1] for o in OPENS if o[0] == "W" and o[3] == "door"][0]
    h = (R_WL + IN_H, c - 18)
    v.ln(h, (h[0] + 36, h[1]), "leaf"); v.arc(h, 36, 0, 90, "swing")
    v.tx(RW_OUT - 10, c, "D1", 6.5, "middle", rot=-90, bold=True)
    h = (CX - 18, N_FACE + STUD + LINER)
    v.ln(h, (h[0], h[1] + 36), "leaf"); v.arc(h, 36, 0, 90, "swing")
    v.tx(CX + 24, N_FACE + 12, "D2", 6.5, bold=True)
    win_tags(v)
    # catch basin (location unverified) - sits in the woodshed
    cb = (W_FACE - 24, N_FACE + 12)
    v.circ(cb, 9, "future")
    # labels
    v.tx(CX, (S_FACE + N_FACE) / 2 + 14, "EXISTING SAP HOUSE", 8, "middle", bold=True)
    v.tx(CX, (S_FACE + N_FACE) / 2 + 2, "(EVAPORATOR - NO CHANGE)", 6.5, "middle")
    v.tx(CX, (S_FACE + N_FACE) / 2 - 9, f"{A_EX:.0f} SF", 6.5, "middle")
    ex_mid = (E_FACE + EXr) / 2
    v.tx(ex_mid + 4, (S_WALL + N_FACE) / 2, f"EAST ROOM (PHASE 1)  {A_EAST:.0f} SF", 7.5, "middle", rot=-90, bold=True)
    v.tx(ex_mid - 9, (S_WALL + N_FACE) / 2, "PAVER FLOOR, UNHEATED", 6.5, "middle", rot=-90)
    rc = (R_WL + R_EL) / 2
    v.tx(rc, MY + 26, "NORTH ROOM (PHASE 2)", 8, "middle", bold=True)
    v.tx(rc, MY + 14, f"{A_NORTH:.0f} SF INSIDE - CONCRETE SLAB", 6.5, "middle")
    v.tx(rc, MY + 4, "INSULATED, WOOD STOVE, MOUSE-PROOF", 6.5, "middle")
    v.tx(STOVE_X + 16, STOVE_Y - 2, "WOOD STOVE", 6, cls="d")
    v.tx(STOVE_X + 16, STOVE_Y - 10, "CLASS A CHIMNEY", 6, cls="d")
    ws = (WS_OUT + RW_OUT) / 2
    v.tx(ws + 3, (N_FACE + PY) / 2, "WOODSHED / GRAVELY PARKING", 7, "middle", rot=-90, bold=True)
    v.tx(ws - 9, (N_FACE + PY) / 2, "OPEN SIDES, GRAVEL FLOOR, UNDER ROOF", 6, "middle", rot=-90)
    v.tx(ws + 3, (S_WALL + N_FACE) / 2, "FUTURE WEST AWNING (PHASE 3)", 7, "middle", rot=-90)
    v.tx(ws - 9, (S_WALL + N_FACE) / 2, "NOT PART OF THIS PERMIT", 6, "middle", rot=-90)
    if not SIMPLE:
        v.tx(BEXr + 10, MY - 14, "NO POST (LVL ABOVE)", 5.5, cls="d")
        v.ln((BEXr - 6, MY - 6), (BEXr + 6, MY + 6), "xmark"); v.ln((BEXr - 6, MY + 6), (BEXr + 6, MY - 6), "xmark")
    # dimensions
    v.dim((WS_OUT, NW_OUT), (RW_OUT, NW_OUT), NW_OUT + 28, True)
    v.dim((RW_OUT, NW_OUT), (EW_OUT, NW_OUT), NW_OUT + 28, True)
    v.dim((WS_OUT, NW_OUT), (EW_OUT, NW_OUT), NW_OUT + 44, True)
    v.dim((WS_OUT, N_FACE), (WS_OUT, NW_OUT), WS_OUT - 30, False)
    v.dim((WS_OUT, S_FACE), (WS_OUT, N_FACE), WS_OUT - 30, False)
    v.dim((WS_OUT, S_FACE), (WS_OUT, NW_OUT), WS_OUT - 50, False)
    v.dim((EW_OUT, S_WALL), (EW_OUT, N_FACE), EW_OUT + 100, False)
    v.dim((E_FACE, S_FACE), (E_FACE, S_WALL), EW_OUT + 100, False)
    v.dim((E_FACE, S_FACE), (EXr + POST / 2 + 1, S_FACE), S_FACE - 26, True)

    def cut(xa, xb, y, tag, look, sheet_no):
        v.ln((xa, y), (xb, y), "cut")
        for x in (xa, xb):
            v.circ((x, y), 9, "bubble"); v.tx(x, y - 3, tag, 8, "middle", bold=True)
            v.poly([(x - 6, y + look * 9), (x + 6, y + look * 9), (x, y + look * 19)], "na")
        v.tx(xb + 14, y - 3, sheet_no, 6, cls="d")
    if not SIMPLE:
        cut(E_FACE - 40, EW_OUT + 30, (g["west_posts_y"][1] + g["west_posts_y"][2]) / 2, "A", 1, "A-301")
        cut(WS_OUT - 70, EW_OUT + 30, PY - 16, "B", -1, "A-302")
    v.north(x0 + 30, y1 - 60, 22)
    notes = ["EXISTING OPENINGS NOT SHOWN, EXCEPT: EXISTING 53\" NORTH WINDOW REMOVED, NEW DOOR D2 IN ITS PLACE.",
             "NORTH ROOM WALLS: 2x6 @ 16\" O.C., R-20, 1/2\" PLY LINER, 1/2\" PLY + BOARD-AND-BATTEN OUTSIDE.",
             "NEW 2x6 STUD WALL INSIDE THE ROOM AGAINST THE EXISTING SAP HOUSE NORTH WALL AND EAST ROOM END WALL.",
             "MOUSE-PROOFING: SILL GASKET, SOLID BLOCKING IN EVERY RAFTER BAY ABOVE ROOM WALLS, SEAL ALL PENETRATIONS.",
             "DASHED CIRCLE IN THE WOODSHED: EXISTING CATCH BASIN, POSITION UNVERIFIED - LOCATE BEFORE LAYOUT."]
    if SIMPLE:
        notes = ["EXISTING OPENINGS NOT SHOWN, EXCEPT: EXISTING 53\" NORTH WINDOW REMOVED, NEW DOOR D2 IN ITS PLACE.",
                 "NORTH ROOM: 2x6 INSULATED STUD WALLS ON A CONCRETE SLAB, WOOD STOVE WITH CLASS A CHIMNEY.",
                 "EAST ROOM AND WOODSHED: UNHEATED. WOODSHED HAS OPEN SIDES AND A GRAVEL FLOOR.",
                 "SQUARES ON THE PLAN ARE 6x6 POSTS. DIMENSIONS TO THE OUTSIDE FACE OF THE EXISTING SIDING."]
    for i, s in enumerate(notes):
        v.tx(x0 + 8, y0 + 50 - i * 11, s, 6.5)
    return v.svg()


# ===== S-101 foundation plan ===================================================
# type: T = 12" tube (F1), P = stone pier (F2, woodshed), C = concrete pier to slab (F3, room)
POSTS = [("A1", EXr, g["west_posts_y"][0], "T"), ("A2", EXr, g["west_posts_y"][1], "T"),
         ("A3", EXr, g["west_posts_y"][2], "T"), ("A4", EXr, g["west_posts_y"][3], "T"),
         ("M1", WXr, MY, "P"), ("M2", BWXr, MY, "C"), ("M4", EXr, MY, "C"),
         ("N1", WXr, PY, "P"), ("N2", BWXr, PY, "C"), ("N3", BEXr, PY, "C"), ("N4", EXr, PY, "C"),
         ("N5", WXr, N_FACE + POST / 2, "P"), ("N6", BWXr, N_FACE + POST / 2, "T"),
         ("N7", BEXr, N_FACE + POST / 2, "C")]
FTG = {"T": "F1", "P": "F2", "C": "F3"}


def foundation_plan():
    x0, x1 = WS_OUT - 100, EW_OUT + 110
    y0, y1 = S_FACE - 60, NW_OUT + 60
    v = View(x0, y0, x1, y1, 96)
    existing_building(v)
    scr_into(v, {"EXT-SLAB": "slabfill", "EXT-WALL": "newwall-light"})
    for m, x, y, t in POSTS:
        if t in "PC":
            v.box(x - 15, y - 15, x + 15, y + 15, "ftg")
            if t == "P":
                v.box(x - PIER / 2, y - PIER / 2, x + PIER / 2, y + PIER / 2, "pier")
            else:
                v.box(x - 8, y - 8, x + 8, y + 8, "core")
        else:
            v.circ((x, y), 11, "ftg"); v.circ((x, y), 6, "tube")
        v.box(x - POST / 2, y - POST / 2, x + POST / 2, y + POST / 2, "post")
        left = x < CX
        dxx = -20 if left else 20
        dyy = 8 if m not in ("N5", "N6", "N7", "A4") else (-24 if m == "A4" else 20)
        v.tx(x + dxx, y + dyy, m, 8, "end" if left else "start", bold=True)
        v.tx(x + dxx, y + dyy - 9, FTG[t], 6, "end" if left else "start", cls="d")
    v.ln((BEXr - 6, MY - 6), (BEXr + 6, MY + 6), "xmark"); v.ln((BEXr - 6, MY + 6), (BEXr + 6, MY - 6), "xmark")
    v.tx(BEXr + 10, MY - 3, "NO M3", 6, cls="d")
    v.tx((R_WL + R_EL) / 2, MY + 40, "4\" SLAB, FROST-PROTECTED (DETAIL 4/S-501)", 6.5, "middle")
    xs = [WXr, BWXr, BEXr, EXr]
    for a, b in zip(xs, xs[1:]):
        v.dim((a, PY), (b, PY), NW_OUT + 22, True)
    v.dim((WXr, PY), (EXr, PY), NW_OUT + 38, True)
    for a, b in zip([N_FACE, MY], [MY, PY]):
        v.dim((WXr, a), (WXr, b), WXr - 34, False)
    ay = g["west_posts_y"][:4]
    for a, b in zip(ay, ay[1:]):
        v.dim((EXr, a), (EXr, b), EXr + 34, False)
    v.dim((E_FACE, S_FACE), (E_FACE, ay[0]), EXr + 34, False)
    v.dim((E_FACE, S_FACE - 10), (EXr, S_FACE - 10), S_FACE - 30, True)
    v.north(x0 + 30, y1 - 50, 20)
    v.tx(x0 + 8, y0 + 30, "POST / FOOTING CENTERS FROM THE OUTSIDE FACE OF THE EXISTING SIDING.", 6.5)
    v.tx(x0 + 8, y0 + 19, "STAKE-OUT TABLE: post-layout.pdf.  EXISTING BUILDING FOUNDATION: NO CHANGE.", 6.5)
    return v.svg()


FOOTING_SCHED = f"""<div class="sched"><h2>Footing schedule</h2><table>
<tr><th>Mark</th><th>Type</th><th>Posts</th></tr>
<tr><td>F1</td><td>12" sonotube on 22" belled base, bottom {FOOTING_DEPTH}" min. below grade, (3) #4 L-bars</td><td>A1-A4, N6</td></tr>
<tr><td>F2</td><td>20" stone pier, bluestone cap at 30", on 16" core + 30"x30"x12" footing at {FOOTING_DEPTH}"</td><td>N1, M1, N5 (woodshed)</td></tr>
<tr><td>F3</td><td>16" concrete pier to top of slab, 1/2" isolation joint, on 30"x30"x12" footing at {FOOTING_DEPTH}"</td><td>M2, M4, N2, N3, N4, N7</td></tr>
</table>
<p class="small">All posts 6x6 PT on Simpson ABU66Z bases with 5/8" anchors. N3 and N7 carry the ends of the 16'
LVL (about 4,300 lb each); N7 is upgraded from a tube to F3 for bearing. Post M3 is omitted.</p>
<h2>Slab</h2><p class="small">4" concrete slab on 10-mil vapor retarder and 2" XPS over compacted stone,
thickened to 12" at the edges, with 2" XPS down the slab edge and 24" horizontal wings (more at corners),
designed as a frost-protected shallow foundation for an UNHEATED building (ASCE 32) since the stove is only
used occasionally. Engineer to confirm XPS thickness and wing widths. Woodshed: compacted gravel, no slab.</p></div>"""


def footing_detail(kind):
    """F1 tube / F2 stone pier / F3 concrete pier to slab, schematic, 3/8" = 1'-0"."""
    v = View(-40, -FOOTING_DEPTH - 14, 70, 66, 32)
    v.box(-40, -FOOTING_DEPTH - 14, 70, 0, "earth")
    v.ln((-40, 0), (70, 0), "grade")
    if kind == "F1":
        v.box(-11, -FOOTING_DEPTH, 11, -FOOTING_DEPTH + 6, "conc")
        v.box(-6, -FOOTING_DEPTH + 4, 6, 2, "conc")
        for x in (-3, 0, 3):
            v.ln((x, -FOOTING_DEPTH + 3), (x, 0), "rebar")
            v.ln((x, -FOOTING_DEPTH + 3), (x + 6, -FOOTING_DEPTH + 3), "rebar")
        v.box(-3.5, 2, 3.5, 3, "steel"); v.box(-2.75, 3, 2.75, 40, "postd")
        v.lead((6, -10), (16, -6), '12" DIA. SONOTUBE')
        v.lead((10, -FOOTING_DEPTH + 3), (16, -FOOTING_DEPTH + 10), '22" BELLED BASE, 6" MIN')
        v.lead((0, -20), (16, -20), "(3) #4 L-BARS, 3\" COVER")
        v.lead((3, 2.5), (16, 12), "ABU66Z, 5/8\" ANCHOR")
        v.lead((2.75, 30), (16, 30), "6x6 PT POST")
        title = "F1 - TUBE (A1-A4, N6)"
    elif kind == "F2":
        v.box(-15, -FOOTING_DEPTH, 15, -FOOTING_DEPTH + 12, "conc")
        v.box(-8, -FOOTING_DEPTH + 12, 8, 0, "conc")
        v.box(-10, 0, 10, PIER_TOP - 2, "stone"); v.box(-11, PIER_TOP - 2, 11, PIER_TOP, "cap")
        v.box(-3.5, PIER_TOP, 3.5, PIER_TOP + 1, "steel"); v.box(-2.75, PIER_TOP + 1, 2.75, 62, "postd")
        v.ln((0, PIER_TOP + 1), (0, -FOOTING_DEPTH + 10), "rebar")
        v.lead((15, -FOOTING_DEPTH + 6), (19, -FOOTING_DEPTH + 14), '30"x30"x12" FOOTING')
        v.lead((8, -20), (19, -20), '16" CORE TO GRADE')
        v.lead((0, -6), (19, -6), "5/8\" ANCHOR + (1) #4")
        v.lead((10, 14), (19, 14), '20" STONE PIER')
        v.lead((11, PIER_TOP - 1), (19, PIER_TOP + 4), 'BLUESTONE CAP AT 30"')
        title = "F2 - STONE PIER (N1, M1, N5)"
    else:
        v.box(-15, -FOOTING_DEPTH, 15, -FOOTING_DEPTH + 12, "conc")
        v.box(-8, -FOOTING_DEPTH + 12, 8, 0, "conc")
        v.box(-40, -SLAB_T - 2, -8.5, -SLAB_T, "xps"); v.box(8.5, -SLAB_T - 2, 70, -SLAB_T, "xps")
        v.box(-40, -SLAB_T, -8.5, 0, "conc"); v.box(8.5, -SLAB_T, 70, 0, "conc")
        v.box(-8.5, -SLAB_T, -8, 0, "joint"); v.box(8, -SLAB_T, 8.5, 0, "joint")
        v.box(-3.5, 0, 3.5, 1, "steel"); v.box(-2.75, 1, 2.75, 40, "postd")
        v.ln((0, 1), (0, -FOOTING_DEPTH + 10), "rebar")
        v.lead((15, -FOOTING_DEPTH + 6), (19, -FOOTING_DEPTH + 14), '30"x30"x12" FOOTING')
        v.lead((8, -24), (19, -24), '16" PIER TO TOP OF SLAB')
        v.lead((8.25, -2), (19, 8), '1/2" ISOLATION JOINT')
        v.lead((30, -SLAB_T / 2), (36, 18), '4" SLAB / 2" XPS')
        v.lead((2.75, 26), (16, 30), "6x6 PT POST, ABU66Z")
        title = "F3 - PIER AT ROOM (M2, M4, N2-N4, N7)"
    v.dim((-30, 0), (-30, -FOOTING_DEPTH), -30, False, text=f"{FOOTING_DEPTH}\" MIN")
    v.tx(-38, 60, title, 8, bold=True)
    return v.svg()


# ===== S-201 roof framing plan ===============================================
def framing_plan():
    x0, x1 = WS_OUT - 60, EW_OUT + 420
    y0, y1 = S_FACE - 40, NW_OUT + 60
    v = View(x0, y0, x1, y1, 96)
    v.box(W_FACE, S_FACE, E_FACE, N_FACE, "exfloor-d")
    scr_into(v, {"EXT-POST": "post", "EXT-BEAM": "beam", "EXT-RAFTER": "rafter", "EXT-ROOF": "roofline2",
                 "EXIST-POST": "expost", "EXT-STOVE": "stove-d"}, region=(-400, -300, 400, 600))
    v.box(BEXr - LVL[0] / 2, N_FACE, BEXr + LVL[0] / 2, PY, "lvlbeam")
    tie_u = (RIDGE_RB - TIE_Z) / GABLE
    y = N_FACE + 12
    while y < PF:
        v.ln((CX - tie_u, y + 3), (CX + tie_u, y + 3), "tie"); y += 120
    lab = EW_OUT + 50
    v.lead((CX + 30, (MY + PY) / 2 + 12), (lab, PY + 6), '2x10 RAFTERS @ 24" O.C., 3:12, CONTINUOUS EAVE TO RIDGE')
    v.lead((BEXr, (MY + PY) / 2 - 10), (lab, MY + 34), "(2) 1-3/4\" x 11-7/8\" 2.0E LVL PURLIN, 16' SPAN, NO POST M3")
    v.lead((BWXr, (N_FACE + MY) / 2 + 20), (lab, MY + 20), "DBL 2x12 PURLIN ON 6x6 POSTS (ROOM WEST WALL BELOW)")
    v.lead((EXr + 4, (MY + PY) / 2), (lab, MY + 6), 'DBL 2x10 EAVE BEAM, LET 2" INTO POSTS')
    v.lead((CX + 20, N_FACE + 15), (lab, N_FACE + 44), "2x6 RAFTER TIES @ 10'-0\" O.C. MAX (DETAIL 5/S-501)")
    v.lead((STOVE_X, STOVE_Y), (lab, PY - 16), "CLASS A CHIMNEY: FRAME OPENING, 2\" CLEAR TO COMBUSTIBLES")
    v.lead((CX, PF - 30), (lab, PF + 14), "1x RIDGE BOARD (NON-STRUCTURAL)")
    v.lead((EXr, 100), (lab, 120), "EAST ROOM: 2x10 @ 24\" SISTERED TO EXIST. 4x6,")
    v.tx(lab, 111, "BIRDSMOUTH ON EXIST. BEAM + NEW EAVE BEAM (SECT. A)", 6.5)
    for i, s in enumerate(["H2.5A HURRICANE TIE EACH RAFTER, EACH BEARING",
                           "SOLID 2x10 BLOCKING, EVERY RAFTER BAY, OVER ROOM WALLS",
                           "OVER THE ROOM: R-49 CLOSED-CELL FOAM IN RAFTER BAYS, 1/2\" GYPSUM CEILING",
                           "2x6 T&G ROOF DECK, ICE + WATER MEMBRANE, ARCHITECTURAL ASPHALT SHINGLES"]):
        v.tx(lab, 50 - i * 11, s, 6.5)
    v.tx(CX, (S_FACE + N_FACE) / 2, "EXISTING ROOF - NO CHANGE", 7, "middle", bold=True)
    v.tx(CX, (S_FACE + N_FACE) / 2 - 11, "(TRIM NORTH RAKE OVERHANG WHERE THE NEW ROOF MEETS IT)", 6, "middle")
    v.north(x0 + 34, y1 - 50, 20)
    return v.svg()


# ===== A-201 / A-202 elevations ===================================================
def wall_battens(v, xa, xb, z0, z1, step=11):
    x = min(xa, xb) + step / 2
    while x < max(xa, xb):
        v.box(x - 1.25, z0, x + 1.25, z1, "bat"); x += step


def side_elevation(east):
    """East (looking west, north on the right) or west (looking east, north on the left)."""
    f = (lambda y: y) if east else (lambda y: -y)
    ya, yb = (f(S_FACE - 40), f(PF + 190)) if east else (f(PF + 190), f(S_FACE - 190))
    v = View(ya, -30, yb, STACK_TOP + 20, 96)
    B = lambda y1, z1, y2, z2, cls: v.box(f(y1), z1, f(y2), z2, cls)
    v.box(ya, -8, yb, 0, "earth"); v.ln((ya, 0), (yb, 0), "grade")
    B(STACK_Y - STACK_OD / 2, RIDGE_TOP, STACK_Y + STACK_OD / 2, STACK_TOP, "stack")
    ce = RIDGE_TOP + CUPOLA_WALL
    B(STACK_Y - CUPOLA_L / 2, RIDGE_TOP - 6, STACK_Y + CUPOLA_L / 2, ce, "exwall-e")
    B(STACK_Y - CUPOLA_L / 2 - CUPOLA_OH, ce, STACK_Y + CUPOLA_L / 2 + CUPOLA_OH, ce + CUPOLA_W / 2 * CUPOLA_PITCH + 3, "exroof")
    B(S_FACE - EX_OVERHANG, MAIN_EAVE_BOT, N_FACE + EX_OVERHANG, RIDGE_TOP, "exroof")
    B(S_FACE, 0, N_FACE, MAIN_EAVE_BOT, "exwall-e")
    wall_battens(v, f(S_FACE), f(N_FACE), 0, MAIN_EAVE_BOT, 10)
    zf = FASCIA_TOP
    chim = lambda z0: B(STOVE_Y - 5, z0, STOVE_Y + 5, CHIM_TOP, "chim")
    if east:
        B(S_WALL, 0, NW_OUT, EAVE_BEAM_BOT, "newwall-e")
        wall_battens(v, f(S_WALL), f(NW_OUT), KICK[1], EAVE_BEAM_BOT)
        B(S_WALL, 0, N_FACE, KICK[1], "kick")
        B(S_WALL - RAKE, EAVE_BEAM_BOT, PF, zf - 7.25, "soffit")
        B(N_FACE, zf, PF, PORCH_RIDGE, "newroof")
        B(S_WALL - RAKE, zf, N_FACE, new_roof(0), "newroof")
        B(S_WALL - RAKE, zf - 7.25, PF, zf, "fascia")
        for w, c, wd, k in OPENS:
            if w == "E" and k == "win":
                B(c - wd / 2, WIN_SILL2, c + wd / 2, WIN_HEAD2, "glass")
        chim(CHIM_PEN - 2)
        lbls = [((S_WALL + N_FACE) / 2, "EAST ROOM (PHASE 1)"), ((N_FACE + NW_OUT) / 2, "NORTH ROOM (PHASE 2)")]
    else:
        # room west wall, set back behind the open woodshed; seen up to the woodshed eave beam
        B(N_FACE, 0, NW_OUT, EAVE_BEAM_BOT, "newwall-back")
        wall_battens(v, f(N_FACE), f(NW_OUT), 0, EAVE_BEAM_BOT)
        for w, c, wd, k in OPENS:
            if w == "W" and k == "door":
                B(c - wd / 2, 0, c + wd / 2, DOOR_H, "door")
            if w == "W" and k == "win":
                B(c - wd / 2, WIN_SILL2, c + wd / 2, WIN_HEAD2, "glass")
        for y in (N_FACE + POST / 2, MY, PY):                       # woodshed posts N5, M1, N1 on stone piers
            B(y - PIER / 2, 0, y + PIER / 2, PIER_TOP - 2, "stone")
            B(y - 11, PIER_TOP - 2, y + 11, PIER_TOP, "cap")
            B(y - POST / 2, PIER_TOP, y + POST / 2, EAVE_BEAM_BOT, "postd")
        B(N_FACE, EAVE_BEAM_BOT, PF, zf - 7.25, "soffit")
        B(N_FACE, zf, PF, PORCH_RIDGE, "newroof")
        B(N_FACE, zf - 7.25, PF, zf, "fascia")
        chim(PORCH_RIDGE)
        lbls = [((S_FACE + N_FACE) / 2, "EXISTING SAP HOUSE"), ((N_FACE + NW_OUT) / 2, "WOODSHED (OPEN) - ROOM WALL BEYOND")]
    for y, s in lbls:
        v.tx(f(y), -22, s, 7, "middle", bold=True)
    tag = f(PF + 30) if east else f(S_FACE - 30)
    xfrom = f(PF) if east else f(S_FACE - EX_OVERHANG)
    for z, s in [(0, "FLOOR / GRADE"), (EAVE_BEAM_BOT, "UNDER EAVE BEAM"), (PORCH_RIDGE, "NORTH ROOM RIDGE"),
                 (CHIM_TOP, "CHIMNEY TOP"), (RIDGE_TOP, "EXIST. RIDGE")]:
        v.level(xfrom, tag, z, s)
    an = "start" if east else "end"
    v.lead((f(N_FACE + 60), PORCH_RIDGE - 12), (f(PF + 20), 196), "3:12 ARCH. ASPHALT SHINGLE", anchor=an)
    v.lead((f(STOVE_Y), CHIM_TOP - 6), (f(PF + 20), 214), "CLASS A CHIMNEY + CAP", anchor=an)
    if east:
        v.lead((f(N_FACE + 30), 70), (f(PF + 20), 40), "1x10 B+B OVER 1/2\" PLY", anchor=an)
    else:
        v.lead((f(PY), 50), (f(PF + 20), 30), '6x6 POST ON 20" STONE PIER', anchor=an)
        v.lead((f(N_FACE + 40), 20), (f(PF + 20), 12), "D1 + W1 IN ROOM WEST WALL", anchor=an)
    v.lead((f(N_FACE + 30), EAVE_BEAM_BOT + 4), (f(PF + 20), 106), "DBL 2x10 EAVE BEAM", anchor=an)
    return v.svg()


def north_elevation():
    v = ne["View"]()
    v.ln((ne["H0"] + 10, 0), (ne["H1"] - 10, 0), "grade")
    v.box(ne["H0"] + 10, -6, ne["H1"] - 10, 0, "earth")
    ne["existing_back"](v)
    ne["existing_rake"](v)
    EU = HW + DEPTH
    hW, hE = R_WL - CX - OUT_H, R_EL - CX + OUT_H              # room wall faces (h + = east, drawn left)
    rbn = lambda h: porch_rb(abs(h))
    wall = [(hE, 0), (hE, rbn(hE)), (0, RIDGE_RB), (hW, rbn(hW)), (hW, 0)]
    v.poly(wall, "p2")
    v.battens(hE - 4, hW, 11, 0, wall, "p2-bat")
    for w, c, wd, k in OPENS:
        if w == "N" and k == "win":
            h = c - CX
            v.box(h - wd / 2, WIN_SILL2, h + wd / 2, WIN_HEAD2, "glass")
            v.ln((h, WIN_SILL2), (h, WIN_HEAD2), "mun")
    # woodshed bay (west, drawn on the right): N1 on a stone pier, eave beam, open
    v.box(-EU - PIER / 2, 0, -EU + PIER / 2, PIER_TOP - 2, "pier")
    v.box(-EU - 11, PIER_TOP - 2, -EU + 11, PIER_TOP, "cap")
    v.box(-EU - POST / 2, PIER_TOP, -EU + POST / 2, EAVE_BEAM_TOP, "p2")
    ob = -(HW + EB_OUT)
    v.box(ob, EAVE_BEAM_BOT, ob + EAVE_BEAM[0], EAVE_BEAM_TOP, "p2")
    for s in (1, -1):
        t = s * TAIL_U
        v.poly([(0, RIDGE_RB), (t, porch_rb(TAIL_U)), (t, porch_top(TAIL_U)), (0, porch_top(0))], "p2")
        v.poly([(0, porch_top(0)), (t, porch_top(TAIL_U)), (t, porch_top(TAIL_U) + ROOF_V),
                (0, porch_top(0) + ROOF_V)], "p2-roof")
    hc = STOVE_X - CX
    v.box(hc - 5, porch_top(abs(hc)) + ROOF_V - 1, hc + 5, CHIM_TOP, "stack")
    v.poly([(hc - 8, CHIM_TOP), (hc + 8, CHIM_TOP), (hc + 5, CHIM_TOP + 5), (hc - 5, CHIM_TOP + 5)], "stack")
    v.label((hc + 5, CHIM_TOP - 8), (TAIL_U + 12, 178), "CLASS A CHIMNEY, CAP", tail=True)
    hwin = max(c - CX for w, c, wd, k in OPENS if w == "N" and k == "win")     # the east (left) window
    v.label((hwin, WIN_HEAD2 - 4), (TAIL_U + 12, 150), "W1 3'-0\" x 3'-0\" (2)", tail=True)
    v.label((hwin - 30, 50), (TAIL_U + 12, 140), "1x10 B+B OVER 1/2\" PLY, 2x6 WALL", tail=True)
    v.label((-60, porch_top(60) + 1), (-HW - 26, 160), "3:12 ARCH. ASPHALT SHINGLE")
    v.label((-HW + 20, eb(-20) + 30), (-HW - 26, 192), "EXIST. ROOF, TRIM RAKE WHERE NEW ROOF MEETS IT")
    v.label((-EU, 60), (-TAIL_U - 4, 70), "WOODSHED (OPEN), N1")
    for z, s in [(0, "FLOOR / GRADE"), (EAVE_BEAM_TOP, "TOP EAVE BEAM"), (PORCH_RIDGE, "NORTH ROOM RIDGE"),
                 (CHIM_TOP, "CHIMNEY TOP"), (RIDGE_TOP, "EXIST. RIDGE")]:
        v.level(-TAIL_U - 4, z, s, -TAIL_U - 16)
    v.hdim(hW, hE, -18)
    v.hdim(-TAIL_U, TAIL_U, -28)
    return v.svg()


# ===== sections (from the ARES script) =========================================
def section(which):
    if which == "A":
        region, (x0, x1, k), top = (250, -300, 775, 300), (260, 900, 48), 70
    else:
        region, (x0, x1, k), top = (700, -300, 1600, 400), (720, 1590, 64), 300
    v = View(x0, -185, x1, top, k)
    scr_into(v, {"EXT-SECTION-INSUL": "insul", "EXT-SECTION": "sec", "EXT-SECTION-EXIST": "secx",
                 "EXT-SECTION-CUT": "seccut", "EXT-TEXT": "t-poly"},
             region=region, text_pt=7, skip_text=("SECTION A", "SECTION B"))
    return v.svg()


# ===== S-501 details =========================================================
def wall_section():
    """Room exterior wall on the frost-protected slab edge, 3/8" = 1'-0"."""
    v = View(-36, -26, 100, 104, 32)
    v.box(-36, -26, 100, -6, "earth"); v.ln((-36, -6), (-5, -6), "grade")
    v.box(-5, -16, 100, -26, "stonebase")
    v.poly([(-5, 0), (100, 0), (100, -SLAB_T), (11, -SLAB_T), (7, -12), (-5, -12)], "conc")
    v.box(-7, -12, -5, 0, "xps"); v.box(-31, -14, -5, -12, "xps"); v.box(-5, -14, 7, -12, "xps")
    v.poly([(7, -12), (11, -SLAB_T), (100, -SLAB_T), (100, -SLAB_T - 2), (11, -SLAB_T - 2), (7, -14)], "xps")
    v.box(-2.75, 0, 2.75, 1.5, "plate"); v.box(-2.75, 93, 2.75, 96, "plate")
    v.box(-2.75, 1.5, 2.75, 93, "insulb")
    v.box(2.75, 0, 3.25, 96, "ply"); v.box(-3.25, 0, -2.75, 96, "ply"); v.box(-4.75, 3, -3.25, 96, "board")
    v.box(-2.75, 96, 2.75, 100, "beam2")
    v.lead((0, 50), (8, 74), "2x6 STUDS @ 16\" O.C., R-20 BATTS")
    v.lead((3.0, 64), (8, 66), "1/2\" PLY LINER (MOUSE-PROOF)")
    v.lead((-3.0, 84), (8, 88), "1/2\" CDX PLY, BLOCKED, 8d @ 6\"/12\"")
    v.lead((-4.0, 80), (8, 82), "1x10 BOARD + 1x3 BATTEN")
    v.lead((0, 0.75), (14, 12), "PT 2x6 PLATE, SILL GASKET, 1/2\" ANCHORS @ 48\"")
    v.lead((-6, -4), (-34, 12), "XPS AT SLAB EDGE", anchor="start")
    v.lead((-20, -13), (-34, 24), "24\" XPS WING", anchor="start")
    v.lead((60, -2), (40, 26), '4" SLAB, 10-MIL V.R., 2" XPS UNDER')
    v.lead((4, -10), (30, -20), "THICKENED EDGE 12\", (2) #4")
    v.tx(-34, 100, "4 - ROOM WALL + SLAB EDGE", 8, bold=True)
    return v.svg()


def tie_detail():
    v = View(-75, 95, 75, 150, 32)
    for s in (1, -1):
        v.poly([(0, RIDGE_RB), (s * 70, RIDGE_RB - 70 * GABLE), (s * 70, RIDGE_RB - 70 * GABLE + 9.5), (0, RIDGE_RB + 9.5)], "rafter2")
    tie_a = lambda z: (RIDGE_RB + vdepth(RAFTER_D, GABLE) - 1 - z) / GABLE
    zb, zt = TIE_Z - 2.75, TIE_Z + 2.75
    v.poly([(-min(tie_a(zb), 70), zb), (min(tie_a(zb), 70), zb), (tie_a(zt), zt), (-tie_a(zt), zt)], "girt")
    for x in (-62, -56, -50, -44, 44, 50, 56, 62):
        v.circ((x, TIE_Z), 0.9, "bolt")
    v.box(-0.375, RIDGE_RB - 2, 0.375, RIDGE_RB + 11, "beam2")
    v.lead((-30, TIE_Z - 2.75), (-73, 104), "2x6 TIE, EACH RAFTER PAIR @ 10' MAX")
    v.lead((50, TIE_Z), (-73, 99), f"(4) 1/2\" BOLTS EACH END (THRUST ~{lc['H']:,.0f} LB) - ENGINEER")
    v.tx(-73, 146, "5 - RAFTER TIE", 8, bold=True)
    return v.svg()


STOVE_NOTES = f"""<div class="sched"><h2>6 - Wood stove and chimney</h2><ul class="small">
<li>Stove: UL 1482 listed and EPA-certified (2020 NSPS). Install per the listing; clearances to combustible walls
per the listing (shields as listed). Stove sits on the concrete slab (noncombustible floor).</li>
<li>Connector: 6" single-wall black pipe to a listed ceiling support box, 18" min. clearance to combustibles
(or as listed).</li>
<li>Chimney: listed Class A insulated chimney (UL 103HT) through the roof with a listed roof flashing,
storm collar and spark-arrestor cap. 2" air space to combustibles; keep the spray foam back from the
chimney with a listed attic insulation shield.</li>
<li>Height: 3' above the roof where it passes, and 2' above any part of the building within 10'
horizontally. The chimney is placed {ftin(STOVE_Y - N_FACE - EX_OVERHANG)} from the main roof edge, so only the north
room's own ridge governs: top at {ftin(CHIM_TOP)} above the floor.</li>
<li>Hardwired smoke alarm and CO alarm in the room. Fire extinguisher (2A:10BC) by the door.</li>
<li>Keep firewood 36" min. from the stove; main wood storage is outside in the woodshed.</li>
<li>No sleeping in this room (it has no emergency escape window).</li></ul></div>"""


# ===== cover sheet text ===================================================
def cover():
    pg, ps, pf = lc["PG"], lc["ps"], lc["pf"]
    loads = [("Ground snow load, pg", f"{pg:g} psf (2020 NYS map / City of Kingston Table R301.2(1)) - CONFIRM"),
             ("Flat / sloped roof snow", f"pf = {pf:.1f} psf, ps = {ps:.1f} psf (Ce 1.0, Ct 1.2, Is 1.0)"),
             ("Drift at north gable", f"{lc['pd']:.0f} psf peak, {lc['w_d']:.1f}' wide (leeward, capped by step height)"),
             ("Sliding snow on east room", f"+{lc['slide']:.1f} psf (from 8.6:12 cedar-shake roof)"),
             ("Roof dead load", f"{lc['D_ROOF']:g} psf"),
             ("Wind", f"{lc['V']} mph ultimate, Exposure C, partially enclosed (open woodshed)"),
             ("Frost depth", f"{FOOTING_DEPTH}\" min. to bottom of footing - CONFIRM"),
             ("Soil bearing", f"{lc['SOIL']} psf presumptive (BCNYS Table 1806.2)"),
             ("Seismic", "Design category B (minor one-story wood frame)")]
    load_rows = "".join(f"<tr><td>{a}</td><td>{escape(b)}</td></tr>" for a, b in loads)
    code = [("Code", "2025 Uniform Code of NYS: 2025 Building Code of NYS (BCNYS) and Energy Conservation Code"),
            ("Use / occupancy", "Agricultural building (maple sugarhouse) with an accessory heated storage / work "
                                "room - classification to be confirmed by the Code Enforcement Officer"),
            ("Construction type", "VB, one story, wood frame, no sprinklers"),
            ("Energy code", "North room is heated (wood stove), so it is treated as conditioned: R-20 walls, "
                            "R-49 roof, insulated slab. COMcheck to be submitted. Other new areas unconditioned."),
            ("Existing sap house", f"{A_EX:.0f} sf, no change except a new door in place of the north window"),
            ("East room (Phase 1)", f"{A_EAST:.0f} sf enclosed, unheated, pavers"),
            ("North room (Phase 2)", f"{A_NORTH:.0f} sf inside, {ftin(EW_OUT - RW_OUT)} x {ftin(NW_OUT - N_FACE)} outside, heated"),
            ("Woodshed (Phase 2)", f"{A_SHED:.0f} sf roofed, open sides, gravel"),
            ("Total enclosed after work", f"{A_TOTAL:.0f} sf, 1 story, new ridge {ftin(PORCH_RIDGE)}, chimney top {ftin(CHIM_TOP)}")]
    code_rows = "".join(f"<tr><td>{a}</td><td>{escape(b)}</td></tr>" for a, b in code)
    notes = [
        "These drawings are PRELIMINARY, prepared for review and seal by the engineer of record. Not for construction until sealed.",
        "All work to comply with the 2025 Uniform Code of New York State and Town of Esopus requirements.",
        "Dimensions are to the outside face of the existing siding and to post centers unless noted. Verify the existing building in the field before layout.",
        f"Footings: bottom of every footing at least {FOOTING_DEPTH}\" below finished grade, on undisturbed soil. Do not pour on frozen "
        "ground. Concrete 4000 psi min. Rebar ASTM A615 Gr 60.",
        "Slab: frost-protected shallow foundation (ASCE 32, unheated-building method). Posts stay on their own footings with isolation joints; room walls carry no roof load.",
        "Lumber: SPF No.2 or better; LVL 2.0E. Wood in contact with concrete or within 8\" of grade preservative-treated. Fasteners in treated wood hot-dip galvanized or stainless.",
        "Connectors: Simpson Strong-Tie or equal. ABU66Z post bases with 5/8\" anchors; H2.5A ties at every rafter bearing.",
        "Mouse-proofing: sill gasket under plates, plywood liner, solid blocking in every rafter bay over room walls, all penetrations sealed (steel wool + sealant or hardware cloth).",
        "Roofing: architectural asphalt shingles on ice-and-water membrane (full coverage, 3:12) on 2x6 T&G deck. Snow guards on the main roof above the east room.",
        "Wood stove and chimney: see S-501 detail 6.",
        "Open questions for the engineer: existing long beam with the east room rafters; LVL and N3/N7 footings; rafter-tie bolts; shear-wall nailing; "
        "slab XPS sizing; header for the new door in the existing north wall; two-stage pour of A1-A4.",
    ]
    note_li = "".join(f"<li>{escape(n)}</li>" for n in notes)
    sheets = "".join(f"<tr><td>{n}</td><td>{t}</td></tr>" for n, t in SHEETS)
    return f"""<div class="cover">
<div class="col"><h2>Scope of work</h2>
<p>Additions to the existing maple sugarhouse (sap house):</p>
<ul><li><b>East room (Phase 1):</b> a 6' deep enclosed, unheated lean-to along the middle of the east wall, 3:12 roof
sistered to the existing rafters, board-and-batten walls, paver floor.</li>
<li><b>North room (Phase 2):</b> a {ftin(EW_OUT - RW_OUT)} x {ftin(NW_OUT - N_FACE)} insulated, mouse-proof storage and work room
on the north gable end: 2x6 stud walls on a frost-protected slab under a 3:12 gable roof on 6x6 posts, with
a wood stove for occasional use (bottling, warming up while boiling). Doors to the outside (west) and to the
sap house (replacing the existing north window); 3'x3' windows north, east and west.</li>
<li><b>Woodshed (Phase 2):</b> the 6' strip west of the north room stays open under the same roof for
firewood and tractor parking.</li>
<li>A matching west awning is a possible future phase and is not part of this application.</li></ul>
<h2>Code data</h2><table>{code_rows}</table>
<h2>Design loads</h2><table>{load_rows}</table></div>
<div class="col"><h2>General and structural notes</h2><ol>{note_li}</ol>
<h2>Sheet index</h2><table>{sheets}</table>
<p class="small">Site plan: the property survey is submitted with the application (separate). Calculations: sheet
S-001 (screening calculation for the engineer's review).</p></div></div>"""


def cover_simple():
    """Cover for the online application: scope, project data, sheet index. No loads or engineer notes."""
    data = [("Owner / use", "Maple Ridge School - maple sugarhouse (sap house), agricultural / educational use"),
            ("Location", "Town of Esopus, Ulster County, NY - see property survey submitted with the application"),
            ("Construction", "One story, wood frame (6x6 posts, 2x6 stud walls, 2x10 rafters), no plumbing"),
            ("Existing sap house", f"{A_EX:.0f} sf - no change except a new door in place of the north window"),
            ("East room (Phase 1)", f"{A_EAST:.0f} sf enclosed, unheated, paver floor"),
            ("North room (Phase 2)", f"{ftin(EW_OUT - RW_OUT)} x {ftin(NW_OUT - N_FACE)} outside ({A_NORTH:.0f} sf inside), "
                                     "insulated, concrete slab, wood stove"),
            ("Woodshed (Phase 2)", f"{A_SHED:.0f} sf under roof, open sides, gravel floor"),
            ("Total enclosed after work", f"{A_TOTAL:.0f} sf"),
            ("Heights", f"New north room ridge {ftin(PORCH_RIDGE)}; chimney top {ftin(CHIM_TOP)}; "
                        f"existing ridge {ftin(RIDGE_TOP)} (no change)"),
            ("Roof", "3:12 pitch, architectural asphalt shingle; existing roof no change"),
            ("Electrical", "None in this application; any electrical by separate permit")]
    rows = "".join(f"<tr><td>{a}</td><td>{escape(b)}</td></tr>" for a, b in data)
    sheets = "".join(f"<tr><td>{n}</td><td>{t}</td></tr>" for n, t in SHEETS)
    return f"""<div class="cover">
<div class="col"><h2>Scope of work</h2>
<p>Additions to the existing maple sugarhouse (sap house):</p>
<ul><li><b>East room (Phase 1):</b> a 6' deep enclosed, unheated lean-to along the east wall, 3:12 roof tied
into the existing roof, board-and-batten walls, paver floor.</li>
<li><b>North room (Phase 2):</b> a {ftin(EW_OUT - RW_OUT)} x {ftin(NW_OUT - N_FACE)} insulated storage and work room on the
north gable end, under a 3:12 gable roof, with a wood stove for occasional use. Doors to the outside (west) and to
the sap house (replacing the existing north window); 3'x3' windows north, east and west.</li>
<li><b>Woodshed (Phase 2):</b> the strip west of the north room stays open under the same roof for firewood and
tractor parking.</li>
<li>A matching west awning is a possible future phase and is not part of this application.</li></ul>
<h2>Project data</h2><table>{rows}</table></div>
<div class="col"><h2>Sheet index</h2><table>{sheets}</table>
<h2>Notes</h2><ol>
<li>Dimensions are to the outside face of the existing siding and to post centers unless noted.</li>
<li>Wood stove: UL-listed, EPA-certified, installed per its listing, with a listed Class A chimney, smoke alarm
and CO alarm in the room. No sleeping in the north room.</li>
<li>Property survey / site location is submitted with the online application.</li></ol></div></div>"""


# ===== markdown -> html (enough for load-check.md) ===========================
def md(text):
    out, in_list, in_table = [], False, False
    inline = lambda s: re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(s))
    for line in text.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_table:
                out.append("<table class='calc'>"); in_table = True
                out.append("<tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells) + "</tr>"); continue
            out.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in cells) + "</tr>"); continue
        if in_table:
            out.append("</table>"); in_table = False
        if line.startswith("- ") or (in_list and line.startswith("  ")):
            if line.startswith("- "):
                if not in_list: out.append("<ul>"); in_list = True
                out.append("<li>" + inline(line[2:]))
            else:
                out[-1] += " " + inline(line.strip())
            continue
        if in_list:
            out.append("</ul>"); in_list = False
        if line.startswith("#"):
            n = len(line) - len(line.lstrip("#"))
            out.append(f"<h{n + 1}>{inline(line[n:].strip())}</h{n + 1}>")
        elif line.strip():
            out.append(f"<p>{inline(line)}</p>")
    if in_list: out.append("</ul>")
    if in_table: out.append("</table>")
    return "\n".join(out)


# ===== assemble ============================================================
SHEETS_SIMPLE = [("G-001", "Cover, scope, project data"),
                 ("A-101", "Floor plan, door + window schedules"),
                 ("A-201", "North elevation"),
                 ("A-202", "East and west elevations")]
SHEETS = [("T-001", "Cover, code data, design loads, notes"),
          ("A-101", "Floor plan, door + window schedules"),
          ("S-101", "Foundation plan, footing schedule, slab"),
          ("S-201", "Roof framing plan"),
          ("A-201", "North elevation"),
          ("A-202", "East and west elevations"),
          ("A-301", "Section A - east room"),
          ("A-302", "Section B - north room"),
          ("S-501", "Details: footings, wall + slab edge, rafter tie, wood stove"),
          ("S-001", "Screening calculations")]
TITLE = "SAP HOUSE ADDITIONS - EAST ROOM, NORTH ROOM + WOODSHED"


def sheet(num, title, body, scale_note=""):
    if SIMPLE:
        return f"""<div class="sheet"><div class="body">{body}</div>
<div class="tb">
  <div class="tb-proj"><b>{TITLE}</b><br>Maple Ridge School sugarhouse<br>Town of Esopus, Ulster County, NY</div>
  <div class="tb-seal"></div>
  <div class="tb-stat plain">BUILDING PERMIT<br>APPLICATION DRAWINGS</div>
  <div class="tb-rev">Issued: {TODAY}</div>
  <div class="tb-title">{escape(title)}<br><span>{escape(scale_note)}</span></div>
  <div class="tb-num">{num}</div>
</div></div>"""
    return f"""<div class="sheet"><div class="body">{body}</div>
<div class="tb">
  <div class="tb-proj"><b>{TITLE}</b><br>Maple Ridge School sugarhouse<br>Site: ______________________<br>
  Town of Esopus, Ulster County, NY<br>Tax map (SBL): ______________</div>
  <div class="tb-seal">ENGINEER OF RECORD<br>SEAL AND SIGNATURE<br><br><br><br><br>________________________</div>
  <div class="tb-stat">PRELIMINARY<br>FOR ENGINEER REVIEW<br>NOT FOR CONSTRUCTION</div>
  <div class="tb-rev">Issued: {TODAY}<br>Rev 1 - north room enclosed, heated<br>Prepared by: ______________</div>
  <div class="tb-title">{escape(title)}<br><span>{escape(scale_note)}</span></div>
  <div class="tb-num">{num}</div>
</div></div>"""


def view(svg, caption, scale):
    return f'<figure>{svg}<figcaption><b>{escape(caption)}</b> &nbsp; {escape(scale)}</figcaption></figure>'


SCHEDULE = f"""<div class="sched"><h2>Door schedule</h2><table>
<tr><th>Mark</th><th>Size</th><th>Type</th><th>Location</th></tr>
<tr><td>D1</td><td>3'-0" x 7'-0"</td><td>Exterior, insulated steel or fiberglass, weatherstripped, door sweep, lockset</td><td>North room west wall, from the woodshed</td></tr>
<tr><td>D2</td><td>3'-0" x 6'-8"</td><td>Full-lite tempered glass door, sweep (view of the evaporator)</td><td>Existing sap house north wall, replaces the 53" window; new header (engineer)</td></tr>
</table><h2>Window schedule</h2><table>
<tr><th>Mark</th><th>Size</th><th>Type</th><th>Qty</th></tr>
<tr><td>W1</td><td>3'-0" x 3'-0"</td><td>Insulated double-pane, operable with screen, sill 3'-0" AFF</td><td>{N_WIN} (2 N, 2 E, 1 W)</td></tr>
</table><h2>Areas</h2><table>
<tr><td>Existing sap house</td><td>{A_EX:.0f} sf</td></tr>
<tr><td>East room (Phase 1), unheated</td><td>{A_EAST:.0f} sf</td></tr>
<tr><td>North room (Phase 2), heated, inside walls</td><td>{A_NORTH:.0f} sf</td></tr>
<tr><td>Woodshed (Phase 2), roof only</td><td>{A_SHED:.0f} sf</td></tr>
<tr><td><b>Total enclosed (outside dims)</b></td><td><b>{A_TOTAL:.0f} sf</b></td></tr></table>
<p class="small">Window sizes are nominal; equal units of the same rough opening may be substituted. No plumbing.
Electrical (if any) by separate permit.</p></div>"""

S18 = 'SCALE 1/8" = 1\'-0"'
ELEVATIONS = [
    sheet("A-201", "North elevation",
          '<div class="row ne">' + view(north_elevation(), "NORTH ELEVATION (LOOKING SOUTH, EAST ON LEFT)", 'SCALE 1/4" = 1\'-0"') +
          '</div><p class="small">South elevation: no change except the south end wall of the east room'
          + ("." if SIMPLE else " (see Section A for its profile).") + '</p>',
          'SCALE 1/4" = 1\'-0"'),
    sheet("A-202", "East + west elevations", view(side_elevation(True), "EAST ELEVATION", S18) +
          view(side_elevation(False), "WEST ELEVATION", S18), S18)]
if SIMPLE:
    SHEETS = SHEETS_SIMPLE
    SCHEDULE = SCHEDULE.replace("; new header (engineer)", "; new header")
    sheets = [sheet("G-001", "Cover sheet", f"<h1>{TITLE}</h1>{cover_simple()}"),
              sheet("A-101", "Floor plan", '<div class="row top">' + view(floor_plan(), "FLOOR PLAN", S18) + SCHEDULE + "</div>", S18),
              *ELEVATIONS]
else:
  calc_html = md((HERE / "load-check.md").read_text(encoding="utf-8"))
  sheets = [
    sheet("T-001", "Cover sheet", f"<h1>{TITLE}</h1>{cover()}"),
    sheet("A-101", "Floor plan", '<div class="row top">' + view(floor_plan(), "FLOOR PLAN", S18) + SCHEDULE + "</div>", S18),
    sheet("S-101", "Foundation plan", '<div class="row top">' + view(foundation_plan(), "FOUNDATION / POST PLAN", S18)
          + FOOTING_SCHED + "</div>", S18),
    sheet("S-201", "Roof framing plan", view(framing_plan(), "ROOF FRAMING PLAN", S18), S18),
    *ELEVATIONS,
    sheet("A-301", "Section A - east room", view(section("A"), "SECTION A - EAST ROOM", 'SCALE 1/4" = 1\'-0"')),
    sheet("A-302", "Section B - north room", view(section("B"), "SECTION B - NORTH ROOM + WOODSHED, LOOKING SOUTH", 'SCALE 3/16" = 1\'-0"')),
    sheet("S-501", "Details",
          '<div class="row">' + view(footing_detail("F1"), "1 - F1", 'SCALE 3/8" = 1\'-0"') +
          view(footing_detail("F2"), "2 - F2", 'SCALE 3/8" = 1\'-0"') +
          view(footing_detail("F3"), "3 - F3", 'SCALE 3/8" = 1\'-0"') + "</div>" +
          '<div class="row top">' + view(wall_section(), "4", 'SCALE 3/8" = 1\'-0"') +
          view(tie_detail(), "5", 'SCALE 3/8" = 1\'-0"') + STOVE_NOTES + "</div>"),
    sheet("S-001", "Screening calculations", f'<div class="calc">{calc_html}</div>'),
  ]

CSS = """
@page { size: 17in 11in; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: Arial, Helvetica, sans-serif; color: #000; background: #fff; }
.sheet { width: 17in; height: 11in; padding: 0.35in; display: flex; gap: 0.15in; page-break-after: always; overflow: hidden; }
.sheet:last-child { page-break-after: auto; }
.body { flex: 1; border: 1.5pt solid #000; padding: 0.15in; overflow: hidden; display: flex; flex-direction: column; gap: 0.1in; }
.tb { width: 2.4in; border: 1.5pt solid #000; display: flex; flex-direction: column; font-size: 8pt; }
.tb > div { border-bottom: 0.75pt solid #000; padding: 6pt; }
.tb-proj { line-height: 1.5; } .tb-seal { flex: 1; text-align: center; color: #555; font-size: 7pt; }
.tb-stat { text-align: center; font-weight: bold; color: #b00; font-size: 10pt; } .tb-stat.plain { color: #000; }
.tb-title { font-size: 12pt; font-weight: bold; } .tb-title span { font-size: 8pt; font-weight: normal; }
.tb-num { font-size: 30pt; font-weight: bold; text-align: center; border-bottom: none !important; }
h1 { font-size: 20pt; margin: 0 0 4pt; }
h2 { font-size: 10.5pt; margin: 8pt 0 3pt; border-bottom: 0.75pt solid #000; }
.cover { display: flex; gap: 0.3in; font-size: 8.5pt; } .cover .col { flex: 1; }
.cover table { border-collapse: collapse; width: 100%; } .cover td { border: 0.5pt solid #999; padding: 2pt 4pt; vertical-align: top; }
.cover td:first-child { width: 32%; font-weight: bold; } .cover ol, .cover ul { padding-left: 14pt; margin: 2pt 0; } .cover li { margin-bottom: 2.5pt; }
.small { font-size: 7.5pt; color: #333; }
figure { margin: 0; display: flex; flex-direction: column; align-items: center; }
figcaption { font-size: 9pt; margin-top: 3pt; border-top: 1pt solid #000; padding-top: 2pt; }
.row { display: flex; gap: 0.3in; justify-content: space-around; align-items: flex-end; }
.row.top { align-items: flex-start; } .sched { width: 3.9in; font-size: 8pt; } .sched table { border-collapse: collapse; width: 100%; } .sched td, .sched th { border: 0.5pt solid #999; padding: 2pt 4pt; text-align: left; vertical-align: top; } .sched th { background: #eee; }
.vstack { display: flex; flex-direction: column; gap: 0.15in; }
svg text { font-family: Arial, Helvetica, sans-serif; }
.t { fill: #000; } .d { fill: #000; }
.exwall { fill: #9a9a9a; stroke: #000; stroke-width: 0.8; } .exfloor { fill: #f2f2f2; stroke: #000; stroke-width: 0.5; }
.exfloor-d { fill: #f2f2f2; stroke: #000; stroke-width: 0.6; stroke-dasharray: 5 3; }
.expost { fill: #555; stroke: none; } .post { fill: #1f4f80; stroke: #000; stroke-width: 0.4; }
.newwall { fill: #000; stroke: #000; stroke-width: 0.3; } .newwall-light { fill: #bbb; stroke: none; }
.glass { fill: #c9d6df; stroke: #000; stroke-width: 0.6; }
.leaf { stroke: #000; stroke-width: 0.8; } .swing { fill: none; stroke: #000; stroke-width: 0.35; stroke-dasharray: 2 1.5; }
.travel { stroke: #000; stroke-width: 0.5; marker-end: none; stroke-dasharray: 4 2; }
.roofline, .roofline2 { fill: none; stroke: #777; stroke-width: 0.5; stroke-dasharray: 8 4; }
.cut { stroke: #000; stroke-width: 0.9; stroke-dasharray: 14 4 3 4; } .bubble { fill: #fff; stroke: #000; stroke-width: 0.7; }
.na { fill: #000; } .dot { fill: #000; }
.ext { stroke: #555; stroke-width: 0.35; } .dim { stroke: #000; stroke-width: 0.5; } .tick { stroke: #000; stroke-width: 0.8; }
.lead { stroke: #000; stroke-width: 0.35; } .lvl { stroke: #777; stroke-width: 0.35; stroke-dasharray: 2 2; } .lvltri { fill: #000; }
.ftg { fill: #e8e8e8; stroke: #000; stroke-width: 0.5; stroke-dasharray: 3 2; } .pier { fill: #c8c2b6; stroke: #000; stroke-width: 0.5; }
.tube { fill: #ddd; stroke: #000; stroke-width: 0.5; }
.beam { fill: #f6d9b8; stroke: #8a4510; stroke-width: 0.5; } .rafter { stroke: #333; stroke-width: 0.45; fill: none; }
.tie { stroke: #1f4f80; stroke-width: 0.7; stroke-dasharray: 6 2; }
.earth { fill: #efece6; stroke: none; } .grade { stroke: #000; stroke-width: 1.2; }
.conc { fill: #d6d6d6; stroke: #000; stroke-width: 0.5; } .rebar { fill: none; stroke: #b00; stroke-width: 0.6; }
.steel { fill: #777; stroke: #000; stroke-width: 0.3; } .postd { fill: #cfe0f0; stroke: #000; stroke-width: 0.5; }
.stone { fill: #bdb8ae; stroke: #000; stroke-width: 0.5; } .cap { fill: #7d8b95; stroke: #000; stroke-width: 0.5; }
.exwall-e { fill: #e8e4dc; stroke: #000; stroke-width: 0.6; } .exroof { fill: #6d6a64; stroke: #000; stroke-width: 0.5; }
.stack { fill: #9aa0a6; stroke: #000; stroke-width: 0.5; } .bat { fill: rgba(0,0,0,0.12); stroke: none; }
.newwall-e { fill: #cfe0f0; stroke: #000; stroke-width: 0.6; } .kick { fill: #c9a27a; stroke: #000; stroke-width: 0.5; }
.newroof { fill: #3c4650; stroke: #000; stroke-width: 0.5; } .fascia { fill: #fff; stroke: #000; stroke-width: 0.5; }
.soffit { fill: #9fb4c8; stroke: #000; stroke-width: 0.4; } .door { fill: #a07850; stroke: #000; stroke-width: 0.6; }
.track { fill: #333; stroke: none; } .mun { stroke: #000; stroke-width: 0.5; }
.ex-wall { fill: #e8e4dc; stroke: #000; stroke-width: 0.6; } .ex-bat { fill: #d4cec2; stroke: #8a8578; stroke-width: 0.2; }
.ex-raft { fill: #b5aea0; stroke: #000; stroke-width: 0.5; } .ex-roof { fill: #6d6a64; stroke: #000; stroke-width: 0.5; }
.louver { fill: #555; } .p2 { fill: #cfe0f0; stroke: #1f4f80; stroke-width: 0.6; } .p2-roof { fill: #3c4650; stroke: #000; stroke-width: 0.5; }
.p2-bat { fill: #b3cbe2; stroke: #1f4f80; stroke-width: 0.2; } .p2-kick { fill: #c9a27a; stroke: #000; stroke-width: 0.5; }
.sec { fill: #f6d9b8; stroke: #000; stroke-width: 0.5; } .secx { fill: none; stroke: #555; stroke-width: 0.5; }
.secwall { fill: #000; stroke: none; } .secftg { fill: #d6d6d6; stroke: #000; stroke-width: 0.5; stroke-dasharray: 3 2; }
.t-poly { fill: none; stroke: #000; stroke-width: 0.35; }
.paver { fill: #b07a5a; stroke: #000; stroke-width: 0.3; } .base { fill: #ccc; stroke: none; }
.ply { fill: #e9c98d; stroke: #000; stroke-width: 0.3; } .board { fill: #8a6a4a; stroke: #000; stroke-width: 0.3; }
.girt { fill: #f6d9b8; stroke: #000; stroke-width: 0.4; } .beam2 { fill: #f6d9b8; stroke: #000; stroke-width: 0.5; }
.rafter2 { fill: #f6d9b8; stroke: #000; stroke-width: 0.5; } .bolt { fill: #000; }
.cutout { fill: #fff; stroke: none; } .future { fill: none; stroke: #777; stroke-width: 0.6; stroke-dasharray: 6 4; }
.slabline { fill: none; stroke: #777; stroke-width: 0.4; stroke-dasharray: 2 2; } .slabfill { fill: #ececec; stroke: #999; stroke-width: 0.4; }
.stove { fill: #555; stroke: #000; stroke-width: 0.4; } .stove-d { fill: none; stroke: #b00; stroke-width: 0.6; }
.xmark { stroke: #b00; stroke-width: 0.8; } .core { fill: #d6d6d6; stroke: #000; stroke-width: 0.5; }
.lvlbeam { fill: #e9c98d; stroke: #8a4510; stroke-width: 0.6; } .chim { fill: #9aa0a6; stroke: #000; stroke-width: 0.5; }
.newwall-back { fill: #dde8f2; stroke: #000; stroke-width: 0.5; }
.xps { fill: #f4b6c2; stroke: #000; stroke-width: 0.3; } .joint { fill: #333; stroke: none; }
.insul { fill: #fff3a8; stroke: #a08a00; stroke-width: 0.4; } .insulb { fill: #fff3a8; stroke: #a08a00; stroke-width: 0.3; }
.seccut { fill: #555; stroke: #000; stroke-width: 0.5; } .plate { fill: #c9a27a; stroke: #000; stroke-width: 0.4; }
.stonebase { fill: #ccc; stroke: none; }
.ne .t, .ne .d { font-size: 4.6px; } .ne .mark { font-size: 7px; font-weight: bold; }
.calc { font-size: 8pt; column-count: 2; column-gap: 0.35in; }
.calc h2 { font-size: 13pt; column-span: all; border: none; } .calc h3 { font-size: 10pt; margin: 6pt 0 2pt; } .calc h4 { font-size: 9pt; margin: 4pt 0 2pt; }
.calc p, .calc li { margin: 2pt 0; } .calc ul { padding-left: 12pt; margin: 2pt 0; }
table.calc { border-collapse: collapse; font-size: 7pt; column-span: all; width: 100%; margin: 4pt 0; }
table.calc td, table.calc th { border: 0.5pt solid #999; padding: 1.5pt 3pt; } table.calc th { background: #eee; }
"""
html = f"""<!doctype html><html><head><meta charset="utf-8"><title>Sap House Permit Set{" - Application Drawings" if SIMPLE else ""}</title>
<style>{CSS}</style></head><body>{''.join(sheets)}</body></html>"""
out = HERE / ("permit-set-simple.html" if SIMPLE else "permit-set.html")
out.write_text(html, encoding="utf-8")
print(out)
