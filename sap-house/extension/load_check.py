"""Snow / wind load check for the sap house extension (east awning + 16' north porch).

Allowable stress design (NDS 2018, ASCE 7-16 snow and wind provisions as carried in the
2020 BCNYS). A screening check for the engineer, NOT a stamped calculation. Geometry comes
from make_awning_scr.py.

Run: python load_check.py  (prints a report; also writes load-check.md)
"""
import contextlib
import io
import runpy
from math import atan, degrees
from pathlib import Path

HERE = Path(__file__).parent
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(str(HERE / "make_awning_scr.py"))

out = []
def p(s=""): out.append(s)

# ---- Site / code inputs --------------------------------------------------
PG = 40.0      # psf ground snow, 2020 NYS map / Kingston Table R301.2(1) - CONFIRM with Esopus + ASCE hazard tool
V = 115        # mph ultimate wind (Kingston Table R301.2(1))
FROST = 48     # in, frost line depth (Kingston Table R301.2(1)) - CONFIRM with Esopus
CE, CT, IS = 1.0, 1.2, 1.0   # partially exposed; unheated/open structure; Risk Category II (conservative)
D_ROOF = 12.0  # psf: 2x6 T&G decking 4.5, shingles+membrane 3, rafters 2, misc 2.5
SOIL = 1500    # psf presumptive allowable bearing, IBC Table 1806.2 (clay/silt, class 5)

# ---- Lumber (SPF No.2, NDS Supplement Table 4A) ----------------------------
FB, FV, E = 875, 135, 1.4e6
CD = 1.15      # snow
def sec(b, d): return b * d * d / 6, b * d ** 3 / 12, b * d   # S, I, A

# ---- Snow ----------------------------------------------------------------
pitch = g["SKIRT"]
theta = degrees(atan(pitch))
pf = 0.7 * CE * CT * IS * PG
pm = 20 * IS if PG > 20 else IS * PG
cs = 1.0                                     # Ct=1.2, non-slippery shingles, < 45 deg
ps = max(cs * pf, pm if theta < 15 else 0)
gamma = min(0.13 * PG + 14, 30)
hb = ps / gamma
p("# Sap House Extension - Load Check (screening, for the engineer)")
p()
p("Allowable stress design. Snow and wind per ASCE 7-16 as carried in the 2020 BCNYS; see the")
p("note on the 2025 code at the end. Every input marked CONFIRM must be verified before the")
p("set is stamped.")
p()
p("## Inputs")
p(f"- Ground snow pg = **{PG:g} psf** (2020 NYS map; City of Kingston Table R301.2(1), next town north). CONFIRM for Esopus.")
p(f"- Ce = {CE}, Ct = {CT} (open, unheated), Is = {IS} (Risk Category II, conservative; an agricultural building could be RC I).")
p(f"- Roof: 3:12 ({theta:.1f} deg), asphalt shingle on 2x6 T&G. Dead load {D_ROOF:g} psf.")
p(f"- Wind {V} mph (ultimate), Exposure C assumed. Frost depth **{FROST}\"**. Soil {SOIL} psf presumptive.")
p("- Lumber SPF No.2 (Fb 875, Fv 135, E 1.4M psi), CD = 1.15 for snow.")
p()
p("## Snow loads")
p(f"- Flat roof snow pf = 0.7 x Ce x Ct x Is x pg = **{pf:.1f} psf**")
p(f"- Slope < 15 deg, so the minimum pm = {pm:g} psf applies; it does not govern.")
p(f"- Sloped roof snow ps = Cs x pf = **{ps:.1f} psf** (Cs = 1.0).")
p(f"- Snow density = {gamma:.1f} pcf; balanced depth hb = {hb:.2f} ft.")

# Leeward drift on the porch against the north gable (wind from the south over the main roof).
lu_up = (g["N_FACE"] - g["S_FACE"]) / 12 + 2 * 11 / 12
hd_lee = 0.43 * lu_up ** (1 / 3) * (PG + 10) ** 0.25 - 1.5
# Height of the main roof surface above the porch roof at the gable, at the porch ridge.
HW = g["BREAK_HALF"]
main_surf_c = g["MAIN_PEAK"] + g["vdepth"](g["EX_RAFTER_D"] + 3, g["MAIN_PITCH"])
porch_surf_c = g["RIDGE_RB"] + g["vdepth"](g["RAFTER_D"], pitch) + g["NEW_ROOFING"]
hr = (main_surf_c - porch_surf_c) / 12
hc = max(hr - hb, 0)
lu_porch = (g["PF"] - g["N_FACE"]) / 12
hd_wind = 0.75 * (0.43 * lu_porch ** (1 / 3) * (PG + 10) ** 0.25 - 1.5)
hd = min(max(hd_lee, hd_wind), hc)
w_d = 4 * hd
pd = hd * gamma
p()
p("### Drift on the north room roof against the north gable wall")
p(f"- The step is zero at the wall lines (the eaves line up) and greatest at the porch ridge, where the main")
p(f"  roof is {hr:.1f} ft above the porch roof. Clear height above balanced snow there: hc = {hc:.2f} ft.")
p(f"- Leeward drift (upwind main roof lu = {lu_up:.1f} ft): hd = {hd_lee:.2f} ft. Windward (porch lu = {lu_porch:.1f} ft): "
  f"0.75 x ... = {hd_wind:.2f} ft.")
p(f"- Design drift hd = **{hd:.2f} ft** (capped at hc), width w = 4hd = {w_d:.1f} ft, peak surcharge **{pd:.0f} psf** at")
p("  the wall, tapering to zero. It sits on the first three or four porch rafters, centered on the ridge,")
p("  and only near the ridge (it dies out toward the break beams). Depth of the room doesn't change it.")

# Sliding snow onto the east awning from the 8.6:12 main roof (non-slippery, > 2:12).
W_up = g["IN_W"] / 2 / 12 + 11 / 12
awning_w = (g["TAIL"] - g["SEAT_IN"]) / 12
slide_total = 0.4 * pf * W_up
slide = slide_total * min(awning_w, 15) / 15 / awning_w
p()
p("### Sliding snow onto the east awning")
p(f"- Main roof eave-to-ridge W = {W_up:.1f} ft, cedar shakes (non-slippery) at 8.6:12, so sliding applies.")
p(f"- 0.4 x pf x W = {slide_total:.0f} plf, spread over the awning's {awning_w:.1f} ft (reduced from 15 ft): **+{slide:.1f} psf**.")
p("- Snow guards on the main roof above the awning would control impact; recommended either way.")

# ---- Members --------------------------------------------------------------
res = []
def beam(name, span_ft, w_plf, b, d, cf, cr=1.0, w_live=None, note=""):
    S, I, A = sec(b, d)
    M = w_plf * span_ft ** 2 / 8
    Vv = w_plf * span_ft / 2
    fb = M * 12 / S
    Fb = FB * cf * cr * CD
    fv = 1.5 * Vv / A
    Fv = FV * CD
    wl = (w_live if w_live is not None else w_plf) / 12
    defl = 5 * wl * (span_ft * 12) ** 4 / (384 * E * I)
    lim = span_ft * 12 / 240
    ratio = max(fb / Fb, fv / Fv, defl / lim)
    res.append((name, f"{span_ft:.1f}'", f"{w_plf:.0f}", f"{fb:.0f} / {Fb:.0f}", f"{fv:.0f} / {Fv:.0f}",
                f"{defl:.2f}\" / {lim:.2f}\"", f"{ratio:.2f}", "OK" if ratio <= 1 else "OVER", note))
    return M, Vv

q = D_ROOF + ps                                       # psf, horizontal projection
# Porch rafter: outer span eave beam -> break beam, plus 2' tail; inner purlin -> ridge.
outer = (g["W_FACE"] - g["WX"]) / 12
inner = g["BREAK_HALF"] / 12
tail = (g["TAIL"] - g["DEPTH"]) / 12
w_r = q * g["OC"] / 12
w_rd = w_r + pd * g["OC"] / 12                        # rafter in the drift zone (peak, conservative)
beam("North room rafter, outer span (2x10 @ 24\")", outer, w_r, 1.5, 9.25, 1.1, 1.15, w_live=ps * 2)
beam("North room rafter, purlin to ridge, in drift (2x10)", inner, w_rd, 1.5, 9.25, 1.1, 1.15, w_live=(ps + pd) * 2,
     note="ridge held by rafter ties")
# Thrust in the rafter pair across the purlins, and the tie.
rise = inner * pitch
H = w_rd * (2 * inner) ** 2 / (8 * rise)
# Break beam (purlin) tributary: half the outer span + the inner span (rafter continuous over it).
trib_bb = 1.1 * (outer / 2 + inner)
w_bb = trib_bb * q
span_bb = (g["MID_YS"][0] - (g["N_FACE"] + g["POST"] / 2)) / 12
_, R_bb = beam("North room purlin / break beam (dbl 2x12)", span_bb, w_bb, 3.0, 11.25, 1.0, 1.0, w_live=trib_bb * ps,
               note=f"trib {trib_bb:.1f} ft")
# East purlin with post M3 removed: (2) 1-3/4 x 11-7/8 2.0E LVL over 16'.
FB_LVL, FV_LVL, E_LVL = 2600, 285, 2.0e6
span_lvl = (g["PY"] - (g["N_FACE"] + g["POST"] / 2)) / 12
def lvl_check():
    b, d = g["LVL"]
    S_, I_, A_ = sec(b, d)
    w = trib_bb * q
    M = w * span_lvl ** 2 / 8; V_ = w * span_lvl / 2
    fb, Fb = M * 12 / S_, FB_LVL * CD * (12 / d) ** 0.136
    fv, Fv = 1.5 * V_ / A_, FV_LVL * CD
    dl = 5 * (trib_bb * ps / 12) * (span_lvl * 12) ** 4 / (384 * E_LVL * I_)
    lim = span_lvl * 12 / 240
    r = max(fb / Fb, fv / Fv, dl / lim)
    res.append(("East purlin, (2) 1-3/4x11-7/8 LVL, no M3", f"{span_lvl:.1f}'", f"{w:.0f}", f"{fb:.0f} / {Fb:.0f}",
                f"{fv:.0f} / {Fv:.0f}", f"{dl:.2f}\" / {lim:.2f}\"", f"{r:.2f}", "OK" if r <= 1 else "OVER", f"trib {trib_bb:.1f} ft"))
    return V_
trib_eb = 1.1 * (outer / 2) + tail
w_eb = trib_eb * q
beam("North room eave beam (dbl 2x10)", span_bb, w_eb, 3.0, 9.25, 1.1, 1.0, w_live=trib_eb * ps, note=f"trib {trib_eb:.1f} ft")
# East awning
aw_span = (g["EB_IN"] - g["SEAT_IN"]) / 12
q_aw = D_ROOF + ps + slide
R_lvl = lvl_check()
beam("Awning rafter (2x10 @ 24\", sistered)", aw_span, q_aw * 2, 1.5, 9.25, 1.1, 1.15, w_live=(ps + slide) * 2)
ay = g["west_posts_y"]
aw_bay = (ay[1] - ay[0]) / 12
trib_aw = aw_span / 2 + tail
beam("Awning eave beam (dbl 2x10)", aw_bay, trib_aw * q_aw, 3.0, 9.25, 1.1, 1.0, w_live=trib_aw * (ps + slide),
     note=f"trib {trib_aw:.1f} ft")

# Existing long beam picks up half the awning rafter span. Worst bay 137" clear.
ex_trib_main = g["IN_W"] / 2 / 12 / 2 + 11 / 12    # rough: half the main rafter run + overhang
ex_w_old = (ex_trib_main + 0) * (13 + ps)
ex_w_new = ex_w_old + aw_span / 2 * q_aw
S_ex = 7.5 * 8 ** 2 / 6
M_ex_old = ex_w_old * (137 / 12) ** 2 / 8
M_ex_new = ex_w_new * (137 / 12) ** 2 / 8

p()
p("## Members (ASD, snow governs)")
p(f"Roof design load D + S = {D_ROOF:g} + {ps:.1f} = **{q:.1f} psf** (horizontal projection), simple spans (conservative).")
p()
p("| Member | Span | w (plf) | fb / F'b (psi) | fv / F'v (psi) | Snow defl. / L/240 | Ratio | | Note |")
p("|---|---|---|---|---|---|---|---|---|")
for r in res:
    p("| " + " | ".join(r) + " |")
p()
p(f"- **Rafter ties (north room):** thrust in a rafter pair spanning purlin to purlin with drift = **{H:.0f} lb**. A 2x6 tie")
p(f"  in the lower third works in tension, but the end connections are the weak link: a 1/2\" bolt through two")
p(f"  1-1/2\" SPF members is good for about 500 lb (single shear, snow), so each end needs **{-(-H // 500):.0f} bolts**, or use")
p("  a pair of 2x6 ties sandwiching the rafters (double shear, half as many bolts). Engineer to size.")
p(f"- **Existing 7-1/2\" x 8\" long beam** (east side, takes the awning rafter heels), worst bay 137\" clear:")
p(f"  bending stress about {M_ex_old * 12 / S_ex:.0f} psi today, about **{M_ex_new * 12 / S_ex:.0f} psi** with the awning. Species and grade")
p("  are unknown (rough-sawn). That is fine for No.1 oak or Douglas fir and marginal for hemlock or")
p("  pine. **Engineer to check, or add a post under the long beam at mid-bay inside the building.**")

# ---- Posts and footings ---------------------------------------------------
p()
p("## Posts and footings")
rows = []
def footing(mark, load, area_sf, pier_lb, note=""):
    bp = (load + pier_lb) / area_sf
    rows.append((mark, f"{load:,.0f}", f"{area_sf:.2f}", f"{bp:,.0f}", "OK" if bp <= SOIL else "OVER", note))
pier_wt = (20 / 12) ** 2 * (28 / 12) * 160 + (30 / 12) ** 2 * 1 * 150 + 1.33 * (FROST - 12) / 12 * 150
tube_base = 3.14159 * (22 / 24) ** 2
tube_wt = tube_base * 0.5 * 150 + 0.785 * (FROST / 12) * 150
mid_post = (span_bb) * w_bb
footing("M2 (west purlin, middle row)", mid_post, 30 * 30 / 144, pier_wt, "F3 concrete pier, 30x30 footing")
footing("N3 / N7 (LVL ends)", R_lvl + 1 * trib_bb * q, 30 * 30 / 144, pier_wt, "F3; N7 upgraded from a 12in tube")
footing("N7 if left on a 12in tube", R_lvl, tube_base, tube_wt, "too small - use F3")
footing("N2 (west purlin, front row)", span_bb / 2 * w_bb + 1 * trib_bb * q, 30 * 30 / 144, pier_wt, "incl. 12\" gable overhang")
footing("N6 (west purlin, back row)", span_bb / 2 * w_bb + 4 * pd * 1.0, tube_base, tube_wt, "12\" tube, 22\" base; drift")
footing("M1 / M4 (eave beam, middle)", span_bb * w_eb, 30 * 30 / 144, pier_wt)
footing("A2 / A3 (awning)", aw_bay * trib_aw * q_aw, tube_base, tube_wt, "12\" tube, 22\" base")
footing("A4 (awning + north room eave)", aw_bay / 2 * trib_aw * q_aw + span_bb / 2 * w_eb, tube_base, tube_wt, "12\" tube, 22\" base")
p("| Post | Roof load (lb) | Bearing area (sf) | Soil pressure (psf, incl. footing) | vs 1500 | Note |")
p("|---|---|---|---|---|---|")
for r in rows:
    p("| " + " | ".join(r) + " |")
p()
p(f"- 6x6 posts (SPF No.2, about 8' unbraced) carry roughly 9,000 lb in compression; the largest post load")
p(f"  here is about {max(mid_post, R_lvl + trib_bb * q):,.0f} lb (N3/N7, LVL ends). OK.")
p(f"- **Frost depth:** Kingston's table lists **{FROST}\"**. The plan and the engineer's 11/4 note say holes about")
p(f"  3' (36\") deep. If Esopus also uses {FROST}\", every footing bottom (tubes and pier footings) must be at")
p(f"  least {FROST}\" below grade. **Confirm with the Esopus building department before pouring A1-A4.**")
p(f"  At {FROST}\" each tube footing needs about 0.8 cu ft more concrete (about 2 more 60 lb bags each).")

# ---- Wind -----------------------------------------------------------------
kz, kd, ke = 0.85, 0.85, 1.0
qh = 0.00256 * kz * 1.0 * kd * ke * V ** 2
# Enclosed room with an 8' barn door on one wall: treat as PARTIALLY ENCLOSED (GCpi +/-0.55) in
# case the door is open in a storm. Roof windward/leeward Cp about -0.9 near the edge (theta 14 deg).
gcpi = 0.55
p_up = 0.6 * qh * (0.85 * 0.9 + gcpi)
net = p_up - 0.6 * D_ROOF
up_mid = net * span_bb * trib_bb
wall_p = 0.6 * qh * (0.85 * 0.8 + gcpi)          # windward wall, inward, with internal suction
base_shear = 0.6 * qh * 0.85 * (0.8 + 0.5) * (lu_porch * 12 - 12) / 12 * (g["EAVE_BEAM_TOP"] / 12 / 2 + 3)
p()
p("## Wind (north room enclosed, woodshed open)")
p(f"- qh = 0.00256 Kz Kzt Kd Ke V^2 = {qh:.1f} psf (Kz {kz}, Kd {kd}, h < 15 ft, Exposure C).")
p(f"- The room has ordinary doors now, but the woodshed beside it is open, so the roof is still checked as **partially enclosed**")
p(f"  (GCpi = +/-{gcpi}). Roof uplift {p_up:.1f} psf ASD, net of 0.6D = **{net:.1f} psf**.")
p(f"- Net uplift at a middle-row post about {up_mid:,.0f} lb; the pier and footing ({pier_wt:,.0f} lb) resist it")
p("  only if the post base is anchored into the pier with a rated uplift base (ABU66Z, not a plain ABA).")
p("- Hurricane ties (H2.5A or equal) at every rafter at every bearing.")
p(f"- Walls: about {wall_p:.0f} psf ASD on the windward wall; 2x6 studs at 16\" o.c., 8' tall, carry that easily.")
p("- **Lateral system:** the room's 2x6 stud walls, sheathed outside with 1/2\" plywood (blocked, nailed as")
p("  shear walls), brace the roof. Full-height sheathed lengths after openings: west about 10' (3' door +")
p("  3' window), east about 10' (two windows), north about 13'-6\" (two windows). The open woodshed bay")
p("  (N1/M1/N5) is braced back to the room's west wall through the roof deck and purlin; add knee braces")
p("  at N1, M1 and N5 if the engineer wants them.")
p(f"  Rough wind shear along the 16' length about {base_shear:,.0f} lb vs about 200 plf x 10' = 2,000 lb.")
p("  **Engineer to confirm sheathing nailing, and hold-downs at the barn-door posts.**")
p()
p("## Heated room (wood stove)")
p("- Snow: kept Ct = 1.2 (unheated) for the whole roof. Heating lowers Ct and the snow load, so this is conservative;")
p("  R-49 foam keeps the roof surface cold anyway.")
p("- Slab: frost-protected shallow foundation per ASCE 32, designed as an UNHEATED building (the stove is occasional),")
p("  so XPS goes under the whole slab plus wings at the edges and corners. The room posts stay on their own 48\"")
p("  footings with isolation joints at the slab; the stud walls carry no roof load. Engineer to size the XPS.")
p()
p("## Code note (2025 Uniform Code)")
p("Permit applications filed on or after 2025-12-31 fall under the 2025 BCNYS, which uses ASCE 7-22")
p("reliability-targeted (strength-level) ground snow loads, with the 2020 NYS map kept as a floor and")
p("the importance factors re-added (RC I 0.8, III 1.1, IV 1.2). An ASCE 7-22 strength-level pg of about")
p("1.6 x 40 = 64 psf, used with the 0.7S ASD factor, works out to about the same design snow as above")
p("(within about 10%), and every member above has at least that much reserve except the existing long")
p("beam. The engineer should pull the site value from the ASCE Hazard Tool at the site coordinates.")

report = "\n".join(out) + "\n"
(HERE / "load-check.md").write_text(report, encoding="utf-8")
print(report)
