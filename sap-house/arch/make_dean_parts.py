"""Shop drawings of the arch rebuild's steel parts, for Dean (fabricator).

Three Letter-landscape sheets, each part dimensioned on its own:
  1. Back-bay floor frame (plan, slope elevation, brace details)
  2. Grates, fire door frame, sill
  3. Plate parts (door liner, ramp strip, louver), quadrant arm, plate nesting

All numbers come from material-list-2026-11-10.md and arch-dimensions-and-airflow.md.
Writes dean-parts.html; print to PDF with headless Chrome:
  chrome --headless=new --no-pdf-header-footer --print-to-pdf=dean-parts.pdf dean-parts.html
"""
from html import escape
from pathlib import Path

DATE = "2026-12-16"
INK, DIM, HID, FILL = "#000", "#444", "#888", "#e8e8e8"


def fr(v):
    """Inches to a shop fraction, nearest 1/16."""
    n = round(v * 16)
    whole, rem = divmod(n, 16)
    if rem == 0:
        return f'{whole}"'
    from math import gcd
    g = gcd(rem, 16)
    f = f"{rem // g}/{16 // g}"
    return f'{whole} {f}"' if whole else f'{f}"'


class View:
    """One drawing: model units are inches, y down; printed at 1:scale."""

    def __init__(self, x0, y0, x1, y1, scale):
        self.box, self.s, self.el = (x0, y0, x1, y1), scale, []
        self.fs = 7.5 / 72 * scale          # 7.5 pt text in model units
        self.sw = 0.9 / 72 * scale          # 0.9 pt lines

    def line(self, x1, y1, x2, y2, c=INK, wt=1.0, dash=False):
        d = f' stroke-dasharray="{self.sw * 4:.3f} {self.sw * 3:.3f}"' if dash else ""
        self.el.append(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{c}" '
                       f'stroke-width="{self.sw * wt:.4f}"{d}/>')

    def rect(self, x, y, w, h, fill="none", c=INK, wt=1.0, dash=False):
        d = f' stroke-dasharray="{self.sw * 4:.3f} {self.sw * 3:.3f}"' if dash else ""
        self.el.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{fill}" '
                       f'stroke="{c}" stroke-width="{self.sw * wt:.4f}"{d}/>')

    def poly(self, pts, fill="none", c=INK, wt=1.0, closed=True):
        tag = "polygon" if closed else "polyline"
        p = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
        self.el.append(f'<{tag} points="{p}" fill="{fill}" stroke="{c}" stroke-width="{self.sw * wt:.4f}" '
                       f'stroke-linejoin="round"/>')

    def circle(self, x, y, r, fill="none"):
        self.el.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{fill}" stroke="{INK}" '
                       f'stroke-width="{self.sw:.4f}"/>')

    def text(self, x, y, s, size=1.0, anchor="start", bold=False, c=INK, rot=0):
        fw = ' font-weight="bold"' if bold else ""
        tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ""
        self.el.append(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{self.fs * size:.3f}" text-anchor="{anchor}" '
                       f'fill="{c}"{fw}{tr}>{escape(s)}</text>')

    def _tick(self, x, y):
        t = self.fs * 0.35
        self.line(x - t, y + t, x + t, y - t, DIM, 1.4)

    def dimh(self, x1, x2, y, ref=None, label=None):
        """Horizontal dimension at height y; extension lines from ref (a y) if given."""
        if ref is not None:
            g = self.fs * 0.3 * (1 if y > ref else -1)
            self.line(x1, ref + g, x1, y + g, DIM, 0.6)
            self.line(x2, ref + g, x2, y + g, DIM, 0.6)
        self.line(x1, y, x2, y, DIM, 0.7)
        self._tick(x1, y); self._tick(x2, y)
        self.text((x1 + x2) / 2, y - self.fs * 0.3, label or fr(abs(x2 - x1)), anchor="middle", c=DIM)

    def dimv(self, y1, y2, x, ref=None, label=None):
        if ref is not None:
            g = self.fs * 0.3 * (1 if x > ref else -1)
            self.line(ref + g, y1, x + g, y1, DIM, 0.6)
            self.line(ref + g, y2, x + g, y2, DIM, 0.6)
        self.line(x, y1, x, y2, DIM, 0.7)
        self._tick(x, y1); self._tick(x, y2)
        self.text(x - self.fs * 0.35, (y1 + y2) / 2, label or fr(abs(y2 - y1)), anchor="middle", c=DIM, rot=-90)

    def svg(self):
        x0, y0, x1, y1 = self.box
        w, h = x1 - x0, y1 - y0
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w / self.s:.3f}in" height="{h / self.s:.3f}in" '
                f'viewBox="{x0:.3f} {y0:.3f} {w:.3f} {h:.3f}" font-family="Arial, sans-serif">'
                + "".join(self.el) + "</svg>")


def card(title, view, notes=(), scale_label=True):
    sc = f'<span class="sc">1:{view.s}</span>' if scale_label else ""
    li = "".join(f"<li>{n}</li>" for n in notes)
    return (f'<div class="card"><div class="ct">{escape(title)}{sc}</div>{view.svg()}'
            + (f'<ul>{li}</ul>' if li else "") + "</div>")


# ---------------------------------------------------------------- sheet 1: floor frame
def sheet_floor():
    W = 38.5                         # shell inside width at fin height (field-fit)
    s0, s1 = 48.625, 113.0           # bar run
    bars = [W / 2 + (k - 2) * 9.0625 for k in range(5)]

    # Plan: stations left to right, width top to bottom
    p = View(s0 - 9, -6, s1 + 6, W + 9, 16)
    p.rect(s0 - 3, 0, s1 - s0 + 3, W, c=HID, dash=True)
    p.text(s0 - 2.5, -1.2, "SHELL INSIDE ~38 1/2 (FIELD-FIT)", 0.9, c=HID)
    for st, lab, wdt in [(s0, "NEW 2x2x1/4", 2), (59, "EXIST. 59", 2), (87.75, "EXIST. 87.75", 2), (s1 - 1, "NEW 1x1x1/4", 1)]:
        p.rect(st - (0 if st == s1 - 1 else wdt / 2), 0, wdt, W, fill=FILL)
        p.text(st, W + 2.4, lab, 0.85, anchor="middle")
    for y in bars:
        p.rect(s0, y - 1, s1 - s0, 2, fill="#fff", wt=1.3)
    p.dimh(s0, s1, -3.5, ref=0, label=f'{fr(64.5)} (ONE PIECE, ~64 1/2")')
    p.dimv(bars[0], bars[1], s1 + 3, ref=s1, label='9 1/16" OC')
    p.text(s0 - 8.5, bars[2] + 0.5, "FRONT", 0.9, bold=True)
    p.text(s1 + 5.5, -1.2, "BACK (CHIMNEY)", 0.9, bold=True, anchor="end")
    p.text(s0, W + 5.4, "STA 48 5/8", 0.85, anchor="middle", c=DIM)
    p.text(59, W + 5.4, "STA 59", 0.85, anchor="middle", c=DIM)
    p.text(87.75, W + 5.4, "STA 87 3/4", 0.85, anchor="middle", c=DIM)
    p.text(s1, W + 5.4, "STA 113", 0.85, anchor="middle", c=DIM)

    # Elevation: bar top below rim along the run (vertical exaggeration none)
    top = {s0: 14.625, 59: 13.625, 87.75: 10.875, 97: 10.0, s1: 8.5}
    e = View(s0 - 9, -3, s1 + 6, 22, 16)
    e.line(s0 - 4, 0, s1 + 2, 0, wt=1.4)
    e.text(s0 - 8.5, 0.6, "RIM", 0.9, bold=True)
    e.poly([(s0, top[s0]), (s1, top[s1]), (s1, top[s1] + 0.375), (s0, top[s0] + 0.375)], fill=INK)
    for st, sup in [(s0, "new"), (59, "ext"), (87.75, "as"), (s1, "rear")]:
        y = top[st] + 0.375
        if sup == "new":
            e.rect(st - 1, y, 2, 2, fill=FILL); e.text(st, y + 3.6, "NEW BRACE", 0.8, anchor="middle")
        elif sup == "ext":
            e.rect(st - 1, y, 2, 15 - 13.625 + 2 - 0.375, fill=FILL); e.text(st, y + 4.2, "59 + 1\" FLAT", 0.8, anchor="middle")
        elif sup == "as":
            e.rect(st - 1, y, 2, 2, fill=FILL); e.text(st, y + 3.6, "87.75 AS IS", 0.8, anchor="middle")
        else:
            e.rect(st - 1, y, 1, 1, fill=FILL); e.text(st - 0.5, y + 2.8, "REAR 1x1", 0.8, anchor="middle")
    for st in [s0, 59, 87.75, 97, s1]:
        e.dimv(0, top[st], st + (1.6 if st != s1 else 2.5), label=fr(top[st]))
    e.text((s0 + s1) / 2, 20.5, 'TOP OF BAR BELOW RIM. ONE STRAIGHT SLOPE, ~1 1/8" PER FT. 97: NO SUPPORT (25 1/4" SPAN).', 0.85, anchor="middle")

    # Brace details at 1:4
    d = View(-2, -4.5, 32, 8, 7)
    # new brace at 48 5/8: angle flat leg down, strip on upright leg extending 1 3/8 above
    x = 2
    d.poly([(x, 6), (x + 2, 6), (x + 2, 5.75), (x + 0.25, 5.75), (x + 0.25, 4), (x, 4)], fill=FILL)
    d.rect(x - 0.375, 4 - 1.375, 0.375, 2, fill="#fff", wt=1.2)
    d.line(-1.5, 6, 6, 6, HID, dash=True); d.text(-1.5, 7.2, "OLD FLOOR", 0.8, c=HID)
    d.dimv(4 - 1.375, 4, x - 1.4, label='1 3/8"')
    d.text(x + 0.9, -3.6, "A. NEW BRACE, STA 48 5/8", 0.9, bold=True, anchor="middle")
    d.text(x + 0.9, -2.4, "2x2x1/4 x ~38, flat leg welded", 0.8, anchor="middle")
    d.text(x + 0.9, -1.4, "down; 2x3/8 x 38 strip on the", 0.8, anchor="middle")
    d.text(x + 0.9, -0.4, "upright leg, sticking up 1 3/8", 0.8, anchor="middle")
    # 59 extension
    x = 15
    d.poly([(x, 6), (x + 2, 6), (x + 2, 5.75), (x + 0.25, 5.75), (x + 0.25, 4), (x, 4)], fill=FILL)
    d.rect(x - 0.375, 4 - 1, 0.375, 2, fill="#fff", wt=1.2)
    d.dimv(3, 4, x - 1.4, label='1"')
    d.text(x + 0.9, -3.6, "B. EXIST. BRACE 59", 0.9, bold=True, anchor="middle")
    d.text(x + 0.9, -2.4, "Top at 15\" below rim. Weld a", 0.8, anchor="middle")
    d.text(x + 0.9, -1.4, "2x3/8 x 38 strip to the upright", 0.8, anchor="middle")
    d.text(x + 0.9, -0.4, "leg, sticking up 1\"", 0.8, anchor="middle")
    # rear angle in corner
    x = 27
    d.line(x + 2, -0.2, x + 2, 6.5, wt=1.6); d.line(x - 2.5, 6, x + 2, 6, HID, dash=True)
    d.poly([(x + 2, 6), (x + 1, 6), (x + 1, 5.75), (x + 1.75, 5.75), (x + 1.75, 5), (x + 2, 5)], fill=FILL)
    d.text(x - 0.3, 4.2, "BACK WALL", 0.8, anchor="end", c=HID)
    d.text(x + 0.2, -3.6, "C. NEW REAR, STA 113", 0.9, bold=True, anchor="middle")
    d.text(x + 0.2, -2.4, "1x1x1/4 x ~38 in back bottom", 0.8, anchor="middle")
    d.text(x + 0.2, -1.4, "corner, flat leg forward. Shim", 0.8, anchor="middle")
    d.text(x + 0.2, -0.4, "~1/8\" under bars as needed", 0.8, anchor="middle")

    notes = [
        "<b>Measure before welding:</b> seat the pan and measure the fin bottoms. These heights assume flue fins 7\" and filter fins 4\" below the rim. Keep at least ½\" from brick top to fin everywhere. If the fins hang deeper, hang the bars on clips on the face of the 87.75 angle (drops the line ~½\").",
        "<b>Tack</b> the bars to each brace, don't run full welds, so the frame can grow with heat. High-temp paint on the bars before setting.",
        "All ~38\" lengths are field-fit to the shell's inside width. Outer bars ~1\" off each side wall.",
    ]
    cut = ("<table><tr><th>Part</th><th>Material</th><th>Qty</th><th>Cut</th></tr>"
           "<tr><td>Floor bars</td><td>2 x 3/8 flat</td><td>5</td><td>64 1/2\"</td></tr>"
           "<tr><td>Strip on new brace (A)</td><td>2 x 3/8 flat</td><td>1</td><td>~38\"</td></tr>"
           "<tr><td>Strip on 59 brace (B)</td><td>2 x 3/8 flat</td><td>1</td><td>~38\"</td></tr>"
           "<tr><td>New brace (A)</td><td>2x2x1/4 angle</td><td>1</td><td>~38\"</td></tr>"
           "<tr><td>Rear support (C)</td><td>1x1x1/4 angle</td><td>1</td><td>~38\"</td></tr></table>")
    body = (f'<div class="row">{card("Plan: floor bars, looking down", p)}<div class="card side">{cut}<ul>'
            + "".join(f"<li>{n}</li>" for n in notes) + "</ul></div></div>"
            f'<div class="row">{card("Elevation along the bars (centerline)", e)}{card("Brace details (end view)", d)}</div>')
    return "1. Back-bay floor frame", "Stations are inches back from the inside of the firebox front.", body


# ---------------------------------------------------------------- sheet 2: grates, door frame, sill
def sheet_front():
    # Grate bar section, point down (2x2x1/4 rotated 45 deg)
    import math
    g = View(-3.5, -2.2, 3.5, 3.2, 3)
    L, t = 2.0, 0.25
    c45 = math.cos(math.pi / 4)
    pts = [(0, 2.83 * c45 * 0 + 0), ]
    # outer V: tip at (0, 1.414*... ) build from leg geometry
    tip = (0, L * c45)
    outer = [(-L * c45, 0), tip, (L * c45, 0)]
    inner_tip = (0, L * c45 - t / c45)
    pts = [outer[0], tip, outer[2], (L * c45 - t * c45, -t * c45 + 0), inner_tip, (-L * c45 + t * c45, -t * c45)]
    g.poly([(x, y + 0.2) for x, y in pts], fill=FILL, wt=1.2)
    g.dimh(-L * c45, L * c45, -0.9, ref=0.1, label='~2 13/16"')
    g.text(0, 2.9, "POINT DOWN, V OPEN UP (ASH FILLS IT)", 0.75, anchor="middle")

    # Grate plan in the firebox, 1:12
    fp = View(-6, -5, 42, 34, 12)
    fp.rect(0, 0, 36, 29, c=HID, dash=True)
    fp.text(0, -1.2, "FIREBOX INSIDE 29 W x 36 DEEP", 0.9, c=HID)
    x0 = (36 - (9 * 3.5 + 2.83)) / 2
    for k in range(10):
        x = x0 + k * 3.5
        fp.rect(x, 0.75, 2.83, 27.5, fill=FILL)
    fp.rect(0, 29 / 2 - 2.25, 36, 4.5, c=HID, dash=True)
    fp.dimv(0.75, 28.25, 38.5, ref=36, label='27 1/2"')
    fp.dimh(x0, x0 + 3.5, 31.5, ref=29, label='3 1/2" OC')
    fp.text(-5.8, 14.8, "FRONT", 0.8, bold=True)
    fp.text(18, 33.3, "10 BARS. Ends on the side ledges, middle on the firebrick center wall (dashed).", 0.85, anchor="middle")

    # Door frame elevation 1:8
    df = View(-8, -6, 42, 34, 12)
    ow, oh = 27.5, 20.5
    df.rect(2, 2, 2, 22, fill=FILL); df.rect(2 + 2 + ow, 2, 2, 22, fill=FILL)
    df.poly([(0 + 2, 2), (2 + 31.5, 2), (2 + 31.5 - 2, 4), (4, 4)], fill=FILL)
    df.rect(4, 4, ow, oh, c=INK)
    df.text(4 + ow / 2, 4 + oh / 2, "OPENING 27 1/2 x 20 1/2", 0.9, anchor="middle")
    df.rect(-3, 24.5, 31.5 + 10, 2, fill="#fff", c=HID, dash=True)
    df.text(2 + 15.75, 28.5, "EXIST. CROSS BRACE (BOTTOM OF FRAME) - STAYS", 0.8, anchor="middle", c=HID)
    df.dimh(2, 33.5, -2.5, ref=2, label='TOP 31 1/2" (MITERED)')
    df.dimv(2, 24, -3, ref=2, label='SIDES ~22"')
    df.dimh(4, 4 + ow, 4 + oh + 0.0 - 3, label='27 1/2"')
    df.text(18, 32.5, "Hinged left, latch right (latch: cam/wedge, buy or fab).", 0.85, anchor="middle")

    # Sill 1:4
    sl = View(-1, -2.5, 36, 3, 10)
    sl.rect(0, 0, 34, 0.25, fill=FILL); sl.rect(0, -0.75, 0.25, 0.75, fill=FILL, c=HID)
    sl.line(0, 0, 34, 0, wt=1.4); sl.line(0, -1, 34, -1, wt=1.2)
    sl.dimh(0, 34, 2.2, ref=0.3, label='34" (FIELD-FIT)')
    sl.text(17, -1.5, "1x1x1/4 ANGLE AT FLOOR, TOP AT 1\" - LOUVER STOP", 0.8, anchor="middle")

    notes = [
        "<b>Door frame only if needed:</b> straightedge the existing frame first. Within ~⅛\": straighten or shim it and skip the new frame.",
        "<b>Bolt</b> the frame to the front, don't fully weld it, so it can expand. The gasket face (one leg) must be <b>flat and in one plane</b> all the way round, including where it meets the brace. Shim at the brace if needed.",
        "Grates: <b>brick must not rest on the bars.</b>",
    ]
    cut = ("<table><tr><th>Part</th><th>Material</th><th>Qty</th><th>Cut</th></tr>"
           "<tr><td>Grate bars</td><td>2x2x1/4 angle</td><td>10</td><td>27 1/2\"</td></tr>"
           "<tr><td>Door frame sides</td><td>2x2x1/4 angle</td><td>2</td><td>~22\"</td></tr>"
           "<tr><td>Door frame top</td><td>2x2x1/4 angle</td><td>1</td><td>31 1/2\" mitered</td></tr>"
           "<tr><td>Sill (louver stop)</td><td>1x1x1/4 angle</td><td>1</td><td>34\"</td></tr></table>")
    body = (f'<div class="row">{card("Grate plan in the firebox", fp)}{card("Grate bar section", g)}'
            f'<div class="card side">{cut}<ul>' + "".join(f"<li>{n}</li>" for n in notes) + '</ul></div></div>'
            f'<div class="row">{card("Fire door frame (front view)", df)}{card("Sill (front view)", sl)}</div>')
    return "2. Grates, fire door frame, sill", "Front of the arch.", body


# ---------------------------------------------------------------- sheet 3: plates, louver, arm, nesting
def sheet_plates():
    # Door liner plate 28 x 21, 1:6
    lp = View(-5, -4.5, 33, 25, 10)
    lp.rect(0, 0, 28, 21, fill="#fff", wt=1.3)
    xs, ys = [5, 14, 23], [2.5, 10.5, 18.5]
    import math
    for yy in ys:
        for xx in xs:
            if (xx, yy) == (14, 10.5):
                lp.circle(xx, yy, 5 / 32, fill="#fff")
                continue
            a = math.atan2(yy - 10.5, xx - 14)
            dx, dy = math.cos(a) * 0.125, math.sin(a) * 0.125
            lp.line(xx - dx, yy - dy, xx + dx, yy + dy, wt=7)
    lp.dimh(0, 28, -2.2, ref=0)
    lp.dimv(0, 21, -2.4, ref=0)
    lp.dimh(14, 23, 23.3, ref=21, label='9" OC')
    lp.dimv(10.5, 18.5, 30.4, ref=28, label='8" OC')
    lp.text(14, 12.3, "CENTER 5/16\" (SNUG)", 0.8, anchor="middle")

    # Ramp strip 38 x 4, 1:8
    rs = View(-2, -3.5, 41, 7, 12)
    rs.rect(0, 0, 38, 4, fill="#fff", wt=1.3)
    rs.dimh(0, 38, -1.6, ref=0, label='~38" (FIELD-FIT)')
    rs.dimv(0, 4, 39.6, ref=38, label='4"')
    rs.text(19, 6.3, "Continue the old ramp at its own ~37 deg, sta 45 1/2 to the new brace", 0.8, anchor="middle")

    # Louver 31 x 6.5, 1:6
    lv = View(-3, -4.5, 34, 13, 10)
    lv.rect(0, 0, 31, 6.5, fill="#fff", wt=1.3)
    for hx in (4, 27):
        lv.rect(hx - 2.5, -0.5, 5, 0.9, fill=FILL)
    lv.rect(0, 5.5, 31, 1, fill=FILL, c=HID)
    lv.rect(29.5 - 1.5, 6.5, 3, 1.0, c=INK)
    lv.dimh(0, 31, -2.6, ref=-0.5, label='~31" (FIELD-FIT)')
    lv.dimv(0, 6.5, 32.6, ref=31, label='6 1/2"')
    lv.dimh(0, 4, 9.2, ref=6.5, label='4"')
    lv.text(15.5, 3.4, "3/16 PLATE", 0.85, anchor="middle")
    lv.text(15.5, 10.4, "Hinges (2) 4-6\", 5/8 pin, ~4\" in from each end, on the top edge.", 0.8, anchor="middle")
    lv.text(15.5, 11.8, "Stiffener 1x1x1/4 x 31 on the bottom edge. Handle bottom right.", 0.8, anchor="middle")

    # Quadrant arm 1:2
    qa = View(-1, -2.2, 12, 3.2, 3.5)
    qa.rect(0, 0, 10, 1.5, fill="#fff", wt=1.2)
    qa.circle(0.75, 0.75, 0.16)
    for k, xx in enumerate([3.5, 5.5, 7.3, 9.2]):
        qa.poly([(xx - 0.2, 1.5), (xx, 0.95), (xx + 0.2, 1.5)], fill="#fff")
    qa.dimh(0, 10, -1.0, ref=0, label='10"')
    qa.text(6.4, 2.8, "NOTCHES: CLOSED, ~10, ~20, 45 DEG - MARK ON SITE", 0.7, anchor="middle")

    # Nesting on 36 x 48 sheet, 1:16
    ns = View(-3, -4, 52, 41, 22)
    ns.rect(0, 0, 48, 36, wt=1.3)
    ns.rect(0, 0, 28, 21, fill=FILL); ns.text(14, 11, "LINER 28x21", 0.9, anchor="middle")
    ns.rect(0, 21, 38, 4, fill=FILL); ns.text(19, 23.6, "RAMP 38x4", 0.8, anchor="middle")
    ns.rect(0, 25, 31, 6.5, fill=FILL); ns.text(15.5, 28.8, "LOUVER 31x6 1/2", 0.8, anchor="middle")
    ns.dimh(0, 48, -1.6, ref=0, label="48\"")
    ns.dimv(0, 36, 51, ref=48, label="36\"")

    holes = [
        "<b>Liner plate floats:</b> only the center hole is snug (5/16\"). All others ½\" round, or slotted ½\" long pointing at the center. The plate grows ~⅜\" corner to corner when hot.",
        "Cut the plate ½\" smaller than the inside of the door's turned-down lip all round (field-fit). Hole grid is approximate: lay it out on the door and keep studs at 8-9\" centers.",
        "Studs: cut off the old liner pins, grind flush. Weld 9 of 12 304 SS ¼-20 x 2½ studs with 309L. Stack: 1\" board, plate, fender washer, nut just touching, lock nut. Plate not clamped except at center.",
        "Check the door hinge pins: liner + board add ~35 lb.",
    ]
    body = (f'<div class="row">{card("Door liner heat plate, 3/16 A36", lp)}'
            '<div class="card side"><ul>' + "".join(f"<li>{n}</li>" for n in holes) + '</ul></div>'
            f'{card("Plate nesting, 3 x 4 ft sheet", ns)}</div>'
            f'<div class="row">{card("Ash damper louver (front view)", lv)}{card("Ramp strip, 3/16", rs)}</div>'
            f'<div class="row">{card("Louver quadrant arm, 1/4 x 1 1/2 flat (left side)", qa)}'
            '<div class="card side"><table><tr><th>Hardware</th><th>Qty</th></tr>'
            '<tr><td>Weld-on barrel hinge, 4-6", 5/8 pin</td><td>2</td></tr>'
            '<tr><td>Door latch, cam/wedge (pulls door onto rope)</td><td>1</td></tr>'
            '<tr><td>Spring-wire stove handle</td><td>2</td></tr>'
            '<tr><td>304 SS weld stud 1/4-20 x 2 1/2</td><td>12</td></tr>'
            '<tr><td>304 SS 1/4-20 nut / fender washer 1 1/4 OD</td><td>24 / 12</td></tr>'
            '<tr><td>309L filler (studs to door)</td><td>1 lb</td></tr></table></div></div>')
    return "3. Plates, louver, quadrant arm", "3/16\" A36 plate unless noted.", body


CSS = """@page { size: 11in 8.5in; margin: 0.35in; }
body { margin: 0; font-family: Arial, sans-serif; color: #111; font-size: 8pt; }
.sheet { width: 10.3in; height: 7.8in; display: flex; flex-direction: column; page-break-after: always; overflow: hidden; }
.sheet:last-child { page-break-after: auto; }
.head { border-bottom: 1.5px solid #000; display: flex; justify-content: space-between; align-items: flex-end; padding-bottom: 3px; margin-bottom: 4px; }
.head h1 { font-size: 14pt; margin: 0; } .head .sub { font-size: 8.5pt; color: #333; }
.body { flex: 1; display: flex; flex-direction: column; gap: 4px; }
.row { display: flex; gap: 6px; align-items: flex-start; }
.card { border: 1px solid #bbb; padding: 3px 5px; }
.card.side { flex: 1; } .ct { font-weight: bold; font-size: 8.5pt; margin-bottom: 2px; }
.sc { float: right; font-weight: normal; color: #555; margin-left: 8px; }
ul { margin: 3px 0 0 0; padding-left: 14px; max-width: 5.6in; } li { margin-bottom: 2px; }
table { border-collapse: collapse; font-size: 8pt; } th, td { border: 1px solid #999; padding: 1px 5px; text-align: left; }
.foot { border-top: 1px solid #999; font-size: 7.5pt; color: #555; display: flex; justify-content: space-between; padding-top: 2px; }"""


def main():
    sheets = [sheet_floor(), sheet_front(), sheet_plates()]
    pages = []
    for k, (title, sub, body) in enumerate(sheets, 1):
        pages.append(f'<div class="sheet"><div class="head"><div><h1>{escape(title)}</h1>'
                     f'<div class="sub">{escape(sub)} Field-fit means take the final size on site.</div></div>'
                     f'<div class="sub">Sap arch rebuild - steel parts for Dean</div></div>'
                     f'<div class="body">{body}</div>'
                     f'<div class="foot"><span>Maple Ridge School sap house - arch</span><span>{DATE}</span>'
                     f'<span>Sheet {k} of {len(sheets)}</span></div></div>')
    out = Path(__file__).with_name("dean-parts.html")
    out.write_text(f"<!doctype html><meta charset='utf-8'><title>Sap arch - steel parts for Dean</title>"
                   f"<style>{CSS}</style>" + "".join(pages), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
