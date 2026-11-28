"""Generate an ARES Commander .scr for the sap house east awning + north porch.

Draws, on new EXT-* layers:
  - Plan: east awning (enclosed, 3:12 shed sistered to the existing rafters over
    the 108-116" long beam) that continues north as the east skirt of a north
    porch; the porch is a lower, separate gable centered on the building, with
    3:12 skirts out to eave post lines 6' past each wall and a steeper center
    gable between the wall lines. French drain along the uphill (SE) side.
  - Section A: through the awning, with the existing beam, 4x6 rafter, battens
    and shakes, the sistered tie-in, the let-in outside beam and kickboard.
  - Section B: across the north porch, looking south at the north gable.

Coordinates are in the drawing's own frame (inches, +Y = north), taken from
"School Sap House - Ground Floor.dxf". Existing building faces come from the
timber frame and Jesse's field measurements (magicplan report, 2026-08-22, plus
2026-11-03 corrections), NOT from the gray `walls` polylines (those use a 9.84"
placeholder thickness).

The plan geometry is written for an awning on the WEST wall and mirrored about
the building centerline when AWNING_SIDE = "east", so variable names say
west/east as drawn before the mirror. The porch is symmetric.

Re-running the script first erases everything on EXT-* layers, so it replaces
an earlier run instead of stacking on top of it.

Edit the parameters below and re-run: python make_awning_scr.py
"""
from pathlib import Path

# --- Existing building ---------------------------------------------------
# 2" board-and-batten siding, 155.5" x 359" inside, 159.5" x 363" outside.
# 7.5x7.5 posts flush to the siding. Long (N-S) beams 7.5 wide, 108" to the
# bottom, 116" to the top; cross beams top at 94". 4x6 rafters bear on the long
# beams and rise to 172" (bottom of rafters) at the ridge, under 2" battens and
# cedar shakes, with 11" overhangs.
WALL_T = 2.0
IN_W, IN_L = 155.5, 359.0
CX, CY = 6.12, 54.88                  # frame centerline (from DXF post/beam inserts)
W_FACE = CX - IN_W / 2 - WALL_T       # west exterior face  (-73.63)
E_FACE = CX + IN_W / 2 + WALL_T       # east exterior face  ( 85.87)
N_FACE = CY + IN_L / 2 + WALL_T       # north exterior face ( 236.38)
S_FACE = CY - IN_L / 2 - WALL_T       # south exterior face (-126.62)
N_INT = N_FACE - WALL_T
FRAME_ROWS_Y = [N_INT - 3.75, N_INT - 119.25, N_INT - 263.75, N_INT - 355.25]  # post centers
EX_POST = 7.5
LONG_BEAM_BOT, LONG_BEAM_TOP = 108.0, 116.0
MAIN_PEAK = 172.0                     # bottom of main rafters at ridge
MAIN_PITCH = (MAIN_PEAK - LONG_BEAM_TOP) / (IN_W / 2)          # ~8.6:12
EX_RAFTER_D = 6.0                     # 4x6
BATTEN, SHAKE = 2.0, 1.0
EX_OVERHANG = 11
# Cupola and evaporator stack (existing). Cupola size/height ESTIMATED from the 2026-08-22
# photos: it straddles the ridge over the center bay and the stack rises through it.
# Stack from field notes: 4 x Selkirk 12UT-36 (12" ID insulated, 12' total), starting at the
# hood top 75" above the 32.5" pan rim, top about 251.5" off the floor. OD is an estimate.
CUPOLA_L, CUPOLA_W = 120.0, 48.0      # estimated
CUPOLA_WALL = 24.0                    # estimated, side wall height above the main ridge surface
CUPOLA_PITCH, CUPOLA_OH = 8 / 12, 6.0 # estimated
STACK_OD = 15.0                       # estimated outside diameter of 12UT
STACK_BOT, STACK_TOP = 32.5 + 75.0, 251.5

# --- New work (Jesse, 2026-11-02/03) ----------------------------------------
AWNING_SIDE = "east"  # access road is on the west; SE bank limits it to the middle bay
DEPTH = 72          # awning post centerline 6' from the wall
PORCH_DEPTH = 192   # porch front post line 16' from the north wall (Jesse, 2026-11-28; was 8')
PORCH_BAYS = 2      # equal bays N-S; a middle row of posts at 8' keeps every beam span at 8'
NORTH_ENCLOSED = True  # Jesse 2026-11-28: the north extension is an enclosed room, not an open porch
# Jesse 2026-11-28 (rev 2): the room is the area between the west purlin line (N2/M2/N6) and the
# east eave line (N4/M4/A4): 2x6 insulated stud walls on a frost-protected slab, mouse-proof,
# with a wood stove for occasional use. The 6' strip west of it (N1/M1/N5) stays open as a
# woodshed / Gravely parking. Post M3 is dropped; the east purlin becomes an LVL spanning 16'.
# A matching WEST awning is a future Phase 3 (drawn dashed, not part of this permit).
DROP_M3 = True
STUD = 5.5                                          # 2x6 studs, centered on the post line
LINER, SKIN = 0.5, 2.0                              # 1/2" ply liner inside; 1/2" ply + 1x B&B outside
WALL_SKIN = SKIN
LVL = (3.5, 11.875)                                 # (2) 1-3/4" x 11-7/8" 2.0E LVL, east purlin (engineer)
SLAB_T = 4                                          # 4" slab, top = finished floor (z = 0)
WIN_W2, WIN_SILL2, WIN_HEAD2 = 36, 36, 72          # new windows 3'-0" x 3'-0" (owner to confirm)
DOOR_H = 84                                         # 7'-0" exterior door; glass door 6'-8"
STOVE = (22, 26, 30)                                # stove footprint w x d, height (typical; per listing)
OVERHANG = 24       # rafter tail past the outside face of the eave beam
FRONT_OH = 12       # porch gable overhang past the front post line (assumed)
RAKE = 6            # awning rake at its south end (assumed)
SKIRT = 3 / 12      # awning and porch skirts
GABLE = SKIRT       # porch is one 3:12 slope eave to ridge (Jesse, 2026-11-03); break beams act as purlins
TIE_Z = 120         # porch rafter ties, lower third of the purlin-to-ridge rise (assumed)
POST = 5.5          # 6x6 actual
PIER = 20           # stone pier, bluestone cap at PIER_TOP
PIER_TOP = 30
FOOTING_DEPTH = 48  # below grade: 48" frost line (Kingston Table R301.2(1); CONFIRM Esopus). Was 36" (engineer 2026-11-04)
EAVE_BEAM = (3.0, 9.25)               # double 2x10, let 2" into the outside face of posts, 1" proud
LET_IN = 2.0
KICK = (3.0, 9.25)                    # PT kickboard beam, let in the same way (assumed 2x10 double)
BREAK_BEAM = (3.0, 11.25)             # porch break beams, double 2x12 (size by engineer)
RAFTER_W, RAFTER_D = 1.5, 9.25        # 2x10
NEW_ROOFING = 1.25                    # sheathing + asphalt shingle
OC = 24                               # assumed to match existing rafter spacing (confirm)

vdepth = lambda d, p: d * (1 + p ** 2) ** 0.5                  # vertical depth on slope
# New rafter bottom line, u = distance out from the exterior wall face. It sits on
# the top outside edge of the existing long beam (u = -WALL_T, z = 116).
# Engineer: birdsmouth at both bearings. The seat runs the full 7.5" width of the
# existing beam (heel butts its outside face), so the underside line passes 116"
# at the beam's INSIDE edge and drops 3:12 from there.
SEAT_IN = -(WALL_T + 7.5)                                     # inside face of existing beam
rb = lambda u: LONG_BEAM_TOP - (u - SEAT_IN) * SKIRT
# Existing rafter bottom line, same origin, rising inward.
eb = lambda u: LONG_BEAM_TOP - (u + WALL_T) * MAIN_PITCH
ex_top = lambda u: eb(u) + vdepth(EX_RAFTER_D, MAIN_PITCH)
ex_roof = lambda u: ex_top(u) + vdepth(BATTEN + SHAKE, MAIN_PITCH)
new_top = lambda u: rb(u) + vdepth(RAFTER_D, SKIRT)
new_roof = lambda u: new_top(u) + vdepth(NEW_ROOFING, SKIRT)

POST_OUT = DEPTH + POST / 2                                    # outside face of posts (74.75)
EB_IN, EB_OUT = POST_OUT - LET_IN, POST_OUT - LET_IN + EAVE_BEAM[0]   # 72.75 .. 75.75
EAVE_BEAM_TOP = rb(EB_IN)                                      # seat spans the beam top, heel at outside face
EAVE_BEAM_BOT = EAVE_BEAM_TOP - EAVE_BEAM[1]
TAIL = EB_OUT + OVERHANG

WX = W_FACE - DEPTH                   # west eave post line (-145.63)
EX = CX + (CX - WX)                   # east eave post line, mirrored (157.87)
WF, EF = W_FACE - TAIL, E_FACE + TAIL # skirt fascia lines
PY = N_FACE + PORCH_DEPTH             # porch front post line (332.38)
PF = PY + FRONT_OH                    # porch front roof edge
MID_YS = [N_FACE + PORCH_DEPTH * i / PORCH_BAYS for i in range(1, PORCH_BAYS)]  # middle post rows
BAY_C = [N_FACE + PORCH_DEPTH * (i + 0.5) / PORCH_BAYS for i in range(PORCH_BAYS)]
# Openings in REAL coordinates (east = +x): (wall, center along the wall, width, kind).
# "W"/"E" = room side walls (center is a y), "N" = north wall, "S" = the sap house north wall
# (center is an x). The S door replaces the existing 53" window that looks in on the evaporator.
STOVE_X = CX + 30                                   # 30" east of the ridge, between rafters
OPENINGS = [("W", BAY_C[1], 36, "door"), ("W", BAY_C[0], WIN_W2, "win"),
            ("N", CX - 42, WIN_W2, "win"), ("N", CX + 110, WIN_W2, "win"),
            ("E", BAY_C[0], WIN_W2, "win"), ("E", BAY_C[1], WIN_W2, "win"),
            ("S", CX, 36, "glassdoor")]

BREAK_HALF = CX - W_FACE                                       # 79.75
BWX, BEX = W_FACE - BREAK_BEAM[0] / 2, E_FACE + BREAK_BEAM[0] / 2
BREAK_Z = rb(0)                                                # break beam top, at the wall line
RIDGE_RB = BREAK_Z + BREAK_HALF * GABLE
BREAK_BEAM_BOT = BREAK_Z - BREAK_BEAM[1]

# Awning posts: south end on the existing frame row at the south edge of the
# middle bay; the enclosure's north corner post sits flush with the north wall.
S_END = FRAME_ROWS_Y[2]                                        # -29.37
west_posts_y = [S_END, None, None, N_FACE - POST / 2, *MID_YS, PY]
span = (west_posts_y[3] - west_posts_y[0]) / 3
west_posts_y[1] = west_posts_y[0] + span
west_posts_y[2] = west_posts_y[0] + 2 * span
S_WALL = S_END - POST / 2                                      # enclosure south wall outside face

front_posts_x = [WX, BWX, BEX, EX]
# Stone piers only under the open woodshed posts (pre-mirror EX = real west line: N1, M1, N5).
# Posts at the room (N2-N4, M2, M4) sit on concrete piers finished flush with the slab (F3).
pier_posts = [(EX, y) for y in MID_YS + [PY]] + [(EX, N_FACE + POST / 2)]
room_piers = [(x, y) for y in MID_YS + [PY] for x in front_posts_x[:3]
              if not (DROP_M3 and x == BWX and y in MID_YS)]

out = []
def cmd(*parts): out.extend(str(p) for p in parts)
MIRROR = False                         # set while drawing the plan
def pt(x, y):
    if MIRROR: x = 2 * CX - x
    return f"{x:.2f},{y:.2f}"
def layer(name, color):
    cmd("_-LAYER", "_M", name, "_C", color, "", "")
def line(a, b): cmd("_LINE", pt(*a), pt(*b), "")
def pline(pts, closed=False): cmd("_PLINE", *[pt(*p) for p in pts], "_C" if closed else "")
def box(x1, y1, x2, y2): pline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], True)
def sq(x, y, s): box(x - s / 2, y - s / 2, x + s / 2, y + s / 2)
def text(x, y, h, s): cmd("_TEXT", f"{x:.2f},{y:.2f}", h, 0, s)   # never mirrored
def dim(a, b, at): cmd("_DIMLINEAR", pt(*a), pt(*b), pt(*at))

TITLE_H, NOTE_H, NOTE_GAP = 5.0, 3.0, 7.0
CHAR_W = 1.0                                   # generous char width / height, so columns never touch

def callouts(to_xy, notes, col_u, side):
    """Stack notes in a column beside a section with a leader line to each target.
    notes: [(target_u, target_z, text)]; side "R" = text starts at col_u,
    side "L" = text ends at col_u. Text is placed in target-height order so
    leaders don't cross, and never closer than NOTE_GAP."""
    prev = None
    for tu, tz, s_ in sorted(notes, key=lambda n: -n[1]):
        z = tz - NOTE_H / 2 if prev is None else min(tz - NOTE_H / 2, prev - NOTE_GAP)
        prev = z
        w = len(s_) * NOTE_H * CHAR_W
        x0 = col_u if side == "R" else col_u - w
        text(*to_xy(x0, z), NOTE_H, s_)
        end = (col_u - 2, z + NOTE_H / 2) if side == "R" else (col_u + 2, z + NOTE_H / 2)
        line(to_xy(tu, tz), to_xy(*end))

def dim_style():
    cmd("_DIMSCALE", 18, "_DIMLUNIT", 4, "_DIMDEC", 3, "_DIMTIH", 0, "_DIMTOH", 0)

cmd("_UNDO", "_BE", "_OSMODE", 0)
cmd("""(if (setq ss (ssget "_X" '((8 . "EXT-*")))) (command "_.ERASE" ss ""))""")
# Jesse asked to drop the old gable elevation (layer elev-existing, plus its window
# outline and label on `windows` -- the plan's window blocks on that layer stay).
cmd("""(if (setq ss (ssget "_X" '((8 . "elev-existing")))) (command "_.ERASE" ss ""))""")
cmd("""(if (setq ss (ssget "_X" '((8 . "windows") (-4 . "<NOT") (0 . "INSERT") (-4 . "NOT>")))) (command "_.ERASE" ss ""))""")
# magicplan only offered round posts (blocks F-0-0..F-0-7; F-0-1 was never placed). Replace
# them with the real 7.5 x 7.5 square posts on EXIST-POST, which re-runs also clear first.
cmd("""(if (setq ss (ssget "_X" '((0 . "INSERT") (2 . "F-0-0,F-0-1,F-0-2,F-0-3,F-0-4,F-0-5,F-0-6,F-0-7")))) (command "_.ERASE" ss ""))""")
cmd("""(if (setq ss (ssget "_X" '((8 . "EXIST-POST")))) (command "_.ERASE" ss ""))""")
layer("EXIST-POST", 4)
for px in (CX - (IN_W / 2 - EX_POST / 2), CX + (IN_W / 2 - EX_POST / 2)):   # flush to the siding
    for py in FRAME_ROWS_Y:
        sq(px, py, EX_POST)
CUPOLA_Y = (FRAME_ROWS_Y[1] + FRAME_ROWS_Y[2]) / 2             # center of the center bay
cmd("""(if (setq ss (ssget "_X" '((8 . "EXIST-ROOF")))) (command "_.ERASE" ss ""))""")
layer("EXIST-ROOF", 8)
box(CX - CUPOLA_W / 2 - CUPOLA_OH, CUPOLA_Y - CUPOLA_L / 2 - CUPOLA_OH,
    CX + CUPOLA_W / 2 + CUPOLA_OH, CUPOLA_Y + CUPOLA_L / 2 + CUPOLA_OH)     # cupola roof
line((CX, CUPOLA_Y - CUPOLA_L / 2 - CUPOLA_OH), (CX, CUPOLA_Y + CUPOLA_L / 2 + CUPOLA_OH))
cmd("_CIRCLE", pt(CX, CUPOLA_Y), STACK_OD / 2)                  # stack
text(CX + CUPOLA_W / 2 + CUPOLA_OH + 4, CUPOLA_Y, 3, "CUPOLA + STACK (EXIST., EST. FROM PHOTOS)")

# ===== PLAN ==================================================================
MIRROR = AWNING_SIDE == "east"
mx = lambda x: 2 * CX - x if MIRROR else x                     # final x, for text

layer("EXT-PIER", 8)
for x, y in pier_posts:
    sq(x, y, PIER)

layer("EXT-POST", 30)
posts = [(WX, y) for y in west_posts_y] + [(x, y) for y in MID_YS + [PY] for x in front_posts_x[1:]
                                           if not (DROP_M3 and x == BWX and y in MID_YS)] \
        + [(EX, N_FACE + POST / 2), (BWX, N_FACE + POST / 2), (BEX, N_FACE + POST / 2)]
for x, y in posts:
    sq(x, y, POST)

layer("EXT-BEAM", 4)
# eave beams let into the outside face of the posts (outward = -x before mirror)
box(WX - POST / 2 - 1, S_WALL - RAKE, WX - POST / 2 + LET_IN, PF)
box(EX + POST / 2 - LET_IN, N_FACE, EX + POST / 2 + 1, PF)
box(BWX - BREAK_BEAM[0] / 2, N_FACE, BWX + BREAK_BEAM[0] / 2, PF)
box(BEX - BREAK_BEAM[0] / 2, N_FACE, BEX + BREAK_BEAM[0] / 2, PF)

layer("EXT-RAFTER", 2)
heel = W_FACE + WALL_T + EX_POST                               # inside edge of the existing beam
y = S_WALL - RAKE + RAFTER_W / 2                               # awning rafters (sistered)
while y < N_FACE:
    line((heel, y), (WF, y)); y += OC
# Porch rafters run continuous at 3:12 from tail to ridge, on the awning's 24" grid, plus a
# pair tight to the north wall and a fly pair at the front edge.
porch_ys = [N_FACE + 1.5 + RAFTER_W / 2]
while y < PF - OC / 2:
    porch_ys.append(y); y += OC
porch_ys.append(PF - RAFTER_W / 2)
for y in porch_ys:
    line((WF, y), (EF, y))
line((CX, N_FACE), (CX, PF))                                   # ridge

layer("EXT-ROOF", 1)
pline([(W_FACE, S_WALL - RAKE), (WF, S_WALL - RAKE), (WF, PF), (EF, PF), (EF, N_FACE), (E_FACE, N_FACE)])

layer("EXT-WALL", 8)                                           # board & batten on kickboard / eave beam
o = WX - POST / 2 - 1
box(o, S_WALL, o + 2, N_FACE)                                  # long wall
box(o + 2, S_WALL, W_FACE, S_WALL + 2)                         # south end
# Room, drawn in REAL coordinates (east = +x). Walls are 2x6 studs centered on the post lines,
# 1/2" ply liner inside, ply + board-and-batten outside, with gaps at the openings.
MIRROR = False
R_WL, R_EL = 2 * CX - BEX, 2 * CX - WX                         # room west wall (N2/M2/N6), east wall (N4/M4/A4)
WS_X = 2 * CX - EX                                             # woodshed outer post line (N1/M1/N5)
IN_H, OUT_H = STUD / 2 + LINER, STUD / 2 + SKIN                # wall half-thickness inside / outside
def run(side, a, b, lo, hi, horiz):
    a, b = min(a, b), max(a, b)
    cuts = sorted((c - w / 2, c + w / 2) for wl, c, w, k in OPENINGS if wl == side)
    cur = a
    for c1, c2 in cuts + [(b, b)]:
        if c1 > cur:
            box(cur, lo, c1, hi) if horiz else box(lo, cur, hi, c1)
        cur = c2
run("W", N_FACE + STUD + LINER, PY + OUT_H, R_WL - OUT_H, R_WL + IN_H, False)
run("E", N_FACE, PY + OUT_H, R_EL - IN_H, R_EL + OUT_H, False)
run("N", R_WL - OUT_H, R_EL + OUT_H, PY - IN_H, PY + OUT_H, True)
run("S", R_WL + IN_H, R_EL - IN_H, N_FACE, N_FACE + STUD + LINER, True)   # new stud wall against the sap house
for wl, c, w, k in OPENINGS:                                   # glass lines / door leaves
    if k == "win":
        if wl in "WE":
            xw = R_WL if wl == "W" else R_EL
            line((xw, c - w / 2), (xw, c + w / 2))
        else:
            line((c - w / 2, PY), (c + w / 2, PY))
layer("EXT-SLAB", 9)
box(R_WL - OUT_H, N_FACE, R_EL + OUT_H, PY + OUT_H)            # slab edge, under the walls
layer("EXT-STOVE", 1)
STOVE_Y = PY - IN_H - 14 - STOVE[1] / 2                        # 14" rear clearance (shielded; per listing)
box(STOVE_X - STOVE[0] / 2, STOVE_Y - STOVE[1] / 2, STOVE_X + STOVE[0] / 2, STOVE_Y + STOVE[1] / 2)
cmd("_CIRCLE", pt(STOVE_X, STOVE_Y), 5)                       # flue / Class A chimney above
layer("EXT-FUTURE", 8)
box(WS_X - POST / 2 - 1, S_WALL, W_FACE, N_FACE)               # future west awning (Phase 3)
for y_ in west_posts_y[:3]:
    sq(WS_X, y_, POST)
MIRROR = AWNING_SIDE == "east"

# Drainage, drawn in REAL coordinates (awning on the east, road and catch basin
# on the west). High point at the SE corner by the bank; two legs run downhill
# to the existing catch basin near the NW corner: one up the east awning drip
# line and across the porch front, one along the south end and up the west side.
# A floor drain at the yard hydrant (SE corner of the center bay) ties into the
# south leg with solid pipe.
MIRROR = False
d_off = 24
D_W = W_FACE - d_off                                           # west run, 2' off the west wall
CB = (D_W, N_FACE + 12)                                        # existing catch basin - LOCATE
HP = (E_FACE + d_off, S_FACE - d_off)                          # SE high point
# Trench drain: 12" x 43" grate on the post line at the south end of the center
# bay, from the yard hydrant (on the east post) west to the evaporator arch.
TD_W, TD_L = 12, 43
TD_E = E_FACE - WALL_T - EX_POST                               # west face of the east post
TD = (TD_E - TD_L, FRAME_ROWS_Y[2] - TD_W / 2, TD_E, FRAME_ROWS_Y[2] + TD_W / 2)
FD = (TD_E - 6, FRAME_ROWS_Y[2])                               # outlet at the hydrant end
layer("EXT-DRAIN", 5)
pline([HP, (HP[0], S_WALL - RAKE), (EF, S_WALL - RAKE), (EF, PF + 12), (D_W, PF + 12), CB])   # east leg
pline([HP, (D_W, HP[1]), CB])                                                                # south/west leg
pline([FD, (FD[0], HP[1])])                                                                  # floor drain line
box(*TD)
cmd("_CIRCLE", pt(*CB), 9)
MIRROR = AWNING_SIDE == "east"

layer("EXT-TEXT", 7)
text(mx(W_FACE) + (8 if MIRROR else -DEPTH + 8), (S_WALL + N_FACE) / 2, 4, "ENCLOSED")
MIRROR = False
text((R_WL + R_EL) / 2 - 22, N_FACE + 60, 4, "NORTH ROOM")
text(WS_X + 4, N_FACE + 100, 3, "WOODSHED / GRAVELY")
text(WS_X + 4, N_FACE + 94, 3, "OPEN, GRAVEL FLOOR")
text(WS_X - 60, (S_WALL + N_FACE) / 2, 3, "FUTURE WEST AWNING (PH. 3)")
text(STOVE_X + 16, STOVE_Y, 3, "WOOD STOVE")
MIRROR = AWNING_SIDE == "east"
text(D_W + 6, S_FACE - d_off - 10, 3, "FRENCH DRAIN - 4in PERF IN GRAVEL, SOLID PIPE TO CB, 1% MIN FALL")
text(HP[0] + 6, HP[1] - 8, 3, "HIGH POINT")
text(CB[0] + 12, CB[1] - 2, 3, "EXIST. CATCH BASIN - LOCATE")
text(TD[0], TD[3] + 4, 3, f'{TD_W}" x {TD_L}" TRENCH DRAIN, HYDRANT TO ARCH')
for i, s_ in enumerate([
        'NEW ROOFS: ASPHALT SHINGLE, 2x10 @ 24" OC (MATCH EXIST. RAFTERS), 6x6 POSTS',
        'AWNING RAFTERS BIRDSMOUTHED ON EXIST. 116" BEAM, SISTERED TO EXIST. 4x6 - SEE SECTION A',
        f'EAVE BEAMS DBL 2x10 LET 2" INTO POSTS; PORCH GABLE {GABLE * 12:g}:12 - SEE SECTION B',
        f'{PIER}" STONE PIERS (WOODSHED), BLUESTONE CAP AT {PIER_TOP}"; PAVERS IN EAST ROOM',
        'NORTH ROOM: 2x6 STUD WALLS R-20, PLY LINER, B+B OUT; 4in SLAB, FROST-PROTECTED; WOOD STOVE',
        'NO POST M3: EAST PURLIN (2) 1-3/4 x 11-7/8 LVL, 16ft SPAN - ENGINEER']):
    text(WF, PF + 52 - i * 7, 3.5, s_)
dim_style()
dim((W_FACE, S_WALL), (WX, S_WALL), (0, S_WALL - 30))
for a, b in zip([N_FACE] + MID_YS, MID_YS + [PY]):
    dim((E_FACE, a), (E_FACE, b), (EF + 30, 0))
dim((E_FACE, N_FACE), (E_FACE, PY), (EF + 50, 0))
for a, b in zip(west_posts_y, west_posts_y[1:]):
    dim((WX, a), (WX, b), (WF - 30, 0))
for a, b in zip(front_posts_x, front_posts_x[1:]):
    dim((a, PY), (b, PY), (0, PF + 20))
MIRROR = False

# ===== SECTION A: awning (u = out from the wall face, z = height) ===========
OX, OZ = 520.0, -120.0
def S(u, z): return (OX + u, OZ + z)
def sline(a, b): line(S(*a), S(*b))
def spline(pts, closed=False): pline([S(*p) for p in pts], closed)
def sbox(u1, z1, u2, z2): box(*S(u1, z1), *S(u2, z2))

IN_U = -60                                                     # how far inside to draw
B_IN, B_OUT = -WALL_T - EX_POST, -WALL_T                       # existing beam / post faces
EX_TAIL = EX_OVERHANG

layer("EXT-SECTION-EXIST", 8)
sline((IN_U, 0), (TAIL + 40, 0))                               # grade / paver surface
sbox(B_OUT, 0, 0, LONG_BEAM_BOT)                               # siding below beam
sbox(B_IN, 0, B_OUT, LONG_BEAM_BOT)                            # existing post
sbox(B_IN, LONG_BEAM_BOT, B_OUT, LONG_BEAM_TOP)                # long beam 7.5 x 8
spline([(IN_U, eb(IN_U)), (B_IN, eb(B_IN)), (B_IN, LONG_BEAM_TOP), (B_OUT, LONG_BEAM_TOP),
        (EX_TAIL, eb(EX_TAIL)), (EX_TAIL, ex_top(EX_TAIL)), (IN_U, ex_top(IN_U))], True)   # 4x6 rafter
spline([(IN_U, ex_top(IN_U)), (EX_TAIL, ex_top(EX_TAIL)), (EX_TAIL, ex_roof(EX_TAIL)),
        (IN_U, ex_roof(IN_U))], True)                          # battens + shakes

layer("EXT-SECTION", 2)
spline([(B_IN, LONG_BEAM_TOP), (B_OUT, LONG_BEAM_TOP), (B_OUT, rb(B_OUT)),   # birdsmouth 1
        (EB_IN, EAVE_BEAM_TOP), (EB_OUT, EAVE_BEAM_TOP), (EB_OUT, rb(EB_OUT)),     # birdsmouth 2
        (TAIL, rb(TAIL)), (TAIL, new_top(TAIL)), (B_IN, new_top(B_IN))], True)    # 2x10 sistered
sbox(DEPTH - POST / 2, 0, POST_OUT, EAVE_BEAM_TOP)             # 6x6 post
sbox(EB_IN, EAVE_BEAM_BOT, EB_OUT, EAVE_BEAM_TOP)              # dbl 2x10 let in 2"
sbox(EB_IN, 0, EB_OUT, KICK[1])                                # PT kickboard, let in
sbox(POST_OUT, KICK[1], EB_OUT, EAVE_BEAM_BOT)                 # 1" boards between
sbox(DEPTH - 11, -FOOTING_DEPTH, DEPTH + 11, -FOOTING_DEPTH + 6)   # base, flowed out under the tube
sbox(DEPTH - 6, -FOOTING_DEPTH + 4, DEPTH + 6, 0)              # 12" tube, hung 4" off the bottom
dr = TAIL                                                      # French drain at the drip line
sbox(dr - 6, -30, dr + 6, -4)
cmd("_CIRCLE", pt(*S(dr, -26)), 2)
# Kick flashing over the pitch break: from up the old roof, over the break, onto the new roof.
brk = next(u / 4 for u in range(-200, 40) if ex_roof(u / 4) <= new_roof(u / 4))
spline([(brk - 18, ex_roof(brk - 18) + 0.5), (brk, max(ex_roof(brk), new_roof(brk)) + 0.5),
        (brk + 12, new_roof(brk + 12) + 0.5)])

layer("EXT-TEXT", 7)
text(*S(IN_U, 170), TITLE_H, f"SECTION A - {AWNING_SIDE.upper()} AWNING")
callouts(S, [
    (-40, (eb(-40) + ex_top(-40)) / 2, "EXIST. 4x6 RAFTERS, 2in BATTENS, CEDAR SHAKES"),
    (-20, ex_roof(-20), "REMOVE 1 COURSE SHAKES + BATTENS"),
    (B_IN + 3.75, LONG_BEAM_BOT + 4, "EXIST. LONG BEAM 7.5x8, 108-116"),
    (B_OUT + 1, LONG_BEAM_TOP - 2, "NOTCH SIDING FOR EACH RAFTER HEEL"),
    (B_IN + 3.75, 50, "EXIST. 7.5 POST, 2in BOARD + BATTEN"),
], IN_U - 40, "L")
callouts(S, [
    (brk, new_roof(brk) + 0.5, "HEAVY KICK FLASHING OVER PITCH BREAK"),
    (40, new_top(40), "2x10 @ 24 OC, 3:12, ASPHALT SHINGLE, DBL UNDERLAYMENT"),
    (-5, LONG_BEAM_TOP + 4, 'SISTER TO EXIST. 4x6, (2) 1/4" STRUCT. SCREWS'),
    (EB_OUT, EAVE_BEAM_TOP, "BIRDSMOUTH AT BOTH BEARINGS"),
    (EB_OUT, EAVE_BEAM_BOT + 4, 'DBL 2x10 LET 2" INTO 6x6 POSTS, 1" PROUD'),
    (EB_OUT, 45, "1in BOARD + BATTEN"),
    (EB_OUT, 5, "PT KICKBOARD, LET IN"),
    (40, 0, "PAVERS ON COMPACTED BASE"),
    (dr, -20, "FRENCH DRAIN, 4in PERF IN GRAVEL"),
    (DEPTH, -FOOTING_DEPTH + 5, f"12in SONOTUBE, BASE AT {FOOTING_DEPTH}in MIN (FROST) - BY ENGINEER"),
], TAIL + 45, "R")
dim(S(0, 0), S(DEPTH, 0), S(0, -62))
dim(S(EB_OUT, 0), S(TAIL, 0), S(0, -62))
dim(S(TAIL + 12, 0), S(TAIL + 12, EAVE_BEAM_BOT), S(TAIL + 12, 0))
dim(S(TAIL + 24, 0), S(TAIL + 24, rb(TAIL)), S(TAIL + 24, 0))
dim(S(IN_U - 15, 0), S(IN_U - 15, LONG_BEAM_TOP), S(IN_U - 15, 0))

# ===== SECTION B: across the porch, looking south (u = x - CX) ===========
OX, OZ = 1130.0, -120.0
def B(u, z): return (OX + u, OZ + z)
def bline(a, b): line(B(*a), B(*b))
def bpline(pts, closed=False): pline([B(*p) for p in pts], closed)
def bbox(u1, z1, u2, z2): box(*B(u1, z1), *B(u2, z2))
HW = IN_W / 2 + WALL_T                                         # 79.75
BRK_U = HW                                                     # break at the wall line
EAVE_POST_U = CX - WX                                          # 151.75
TAIL_U = HW + TAIL

def porch_rb(a):                                               # rafter bottom, a = |u|
    return RIDGE_RB - a * GABLE if a <= BRK_U else rb(a - HW)
def porch_top(a):
    return porch_rb(a) + vdepth(RAFTER_D, GABLE if a <= BRK_U else SKIRT)

layer("EXT-SECTION-EXIST", 8)
bline((-TAIL_U - 20, 0), (TAIL_U + 20, 0))
for s in (-1, 1):
    bpline([(s * HW, 0), (s * HW, LONG_BEAM_BOT)])
    bbox(s * (HW - WALL_T), LONG_BEAM_BOT, s * (HW - WALL_T - EX_POST), LONG_BEAM_TOP)
bpline([(-HW - EX_OVERHANG, eb(EX_OVERHANG)), (0, MAIN_PEAK), (HW + EX_OVERHANG, eb(EX_OVERHANG))])
bpline([(-HW - EX_OVERHANG, ex_roof(EX_OVERHANG)), (0, MAIN_PEAK + vdepth(EX_RAFTER_D + BATTEN + SHAKE, MAIN_PITCH)),
        (HW + EX_OVERHANG, ex_roof(EX_OVERHANG))])
# Cupola and stack beyond, centered on the ridge.
ridge_top = MAIN_PEAK + vdepth(EX_RAFTER_D + BATTEN + SHAKE, MAIN_PITCH)
roof_at = lambda a: ridge_top - a * MAIN_PITCH                  # main roof surface, a off center
cw, ce = CUPOLA_W / 2, ridge_top + CUPOLA_WALL
cpk = ce + cw * CUPOLA_PITCH
cmd("_PLINE", *[pt(*B(u, z)) for u, z in [(-cw, roof_at(cw)), (-cw, ce), (cw, ce), (cw, roof_at(cw))]], "")
bpline([(-cw - CUPOLA_OH, ce - CUPOLA_OH * CUPOLA_PITCH), (0, cpk), (cw + CUPOLA_OH, ce - CUPOLA_OH * CUPOLA_PITCH)])
bbox(-STACK_OD / 2, roof_at(STACK_OD / 2), STACK_OD / 2, STACK_TOP)   # stack, above the roof only

# Section B is cut through the room just inside the north wall, looking south, so EAST IS ON
# THE LEFT: u = CX - x_real. The room runs from the east eave line (u = -EAVE_POST_U) to the
# west purlin line (u = +BU); the open woodshed is beyond that to the west eave line.
BU = HW + BREAK_BEAM[0] / 2
ROOF_V = vdepth(NEW_ROOFING, GABLE)
roof_top = lambda a: porch_top(a) + ROOF_V
su = lambda x_real: CX - x_real
SU_STOVE = su(STOVE_X)
pen = roof_top(abs(SU_STOVE))                                  # roof surface where the chimney passes
CHIM_TOP = max(pen + 36, roof_top(0) + 24)                     # 3' above the roof, 2' above the ridge within 10'

layer("EXT-SECTION", 2)
for s_ in (-1, 1):
    t = s_ * TAIL_U
    bpline([(0, RIDGE_RB), (t, porch_rb(TAIL_U)), (t, porch_top(TAIL_U)),
            (0, RIDGE_RB + vdepth(RAFTER_D, SKIRT))], True)                  # continuous rafter
    ob = s_ * (HW + EB_OUT)                                    # let-in eave beam, outside edge
    bbox(ob, EAVE_BEAM_BOT, ob - s_ * EAVE_BEAM[0], EAVE_BEAM_TOP)
bbox(BU - BREAK_BEAM[0] / 2, BREAK_BEAM_BOT, BU + BREAK_BEAM[0] / 2, BREAK_Z)          # west purlin, dbl 2x12
bbox(-BU - LVL[0] / 2, BREAK_Z - LVL[1], -BU + LVL[0] / 2, BREAK_Z)                    # east purlin, LVL (no post)
# posts seen beyond (M row): M4 east wall, M2 west wall, M1 woodshed on a stone pier
bbox(-EAVE_POST_U - POST / 2, 0, -EAVE_POST_U + POST / 2, EAVE_BEAM_TOP)
bbox(BU - POST / 2, 0, BU + POST / 2, BREAK_BEAM_BOT)
bbox(EAVE_POST_U - PIER / 2, 0, EAVE_POST_U + PIER / 2, PIER_TOP)
bbox(EAVE_POST_U - POST / 2, PIER_TOP, EAVE_POST_U + POST / 2, EAVE_BEAM_TOP)
tie_u = (RIDGE_RB - TIE_Z) / GABLE                             # where the tie meets the rafter bottom
tie_a = lambda z: (RIDGE_RB + vdepth(RAFTER_D, GABLE) - 1 - z) / GABLE
tzb, tzt = TIE_Z - 2.75, TIE_Z + 2.75
bpline([(-tie_a(tzb), tzb), (tie_a(tzb), tzb), (tie_a(tzt), tzt), (-tie_a(tzt), tzt)], True)
# footings: F3 concrete piers under the room posts, F2 stone pier footing at the woodshed
for u_, kind in ((-EAVE_POST_U, "F3"), (BU, "F3"), (EAVE_POST_U, "F2")):
    bbox(u_ - 15, -FOOTING_DEPTH, u_ + 15, -FOOTING_DEPTH + 12)
    bbox(u_ - 8, -FOOTING_DEPTH + 12, u_ + 8, -SLAB_T if kind == "F3" else 0)
# stove + chimney
bbox(SU_STOVE - STOVE[0] / 2, 0, SU_STOVE + STOVE[0] / 2, STOVE[2])
bbox(SU_STOVE - 3, STOVE[2], SU_STOVE + 3, porch_rb(abs(SU_STOVE)) - 6)               # single-wall connector
bbox(SU_STOVE - 5, porch_rb(abs(SU_STOVE)) - 6, SU_STOVE + 5, CHIM_TOP)               # Class A chimney
bpline([(SU_STOVE - 8, CHIM_TOP), (SU_STOVE + 8, CHIM_TOP), (SU_STOVE + 5, CHIM_TOP + 5),
        (SU_STOVE - 5, CHIM_TOP + 5)], True)                                          # cap

layer("EXT-SECTION-CUT", 7)                                    # cut walls, slab, insulation
bbox(-EAVE_POST_U - OUT_H, 0, -EAVE_POST_U + IN_H, EAVE_BEAM_BOT)                     # east wall
bbox(BU - IN_H, 0, BU + OUT_H, BREAK_BEAM_BOT)                                       # west wall
EDGE_E, EDGE_W = -EAVE_POST_U - OUT_H, BU + OUT_H
bpline([(EDGE_E, 0), (EDGE_W, 0), (EDGE_W, -12), (EDGE_W - 12, -12), (EDGE_W - 16, -SLAB_T),
        (EDGE_E + 16, -SLAB_T), (EDGE_E + 12, -12), (EDGE_E, -12)], True)             # slab, thickened edges
layer("EXT-SECTION-INSUL", 3)
bpline([(EDGE_E - 24, -14), (EDGE_E, -14), (EDGE_E, -12), (EDGE_W, -12), (EDGE_W, -14), (EDGE_W + 24, -14),
        (EDGE_W + 24, -16), (EDGE_E - 24, -16)], True)                                # XPS under slab + wings
ce_e, ce_w = EAVE_POST_U - IN_H, BU - IN_H                     # ceiling ends at the wall faces (|u|)
foam = [(-ce_e, porch_rb(ce_e)), (0, RIDGE_RB), (ce_w, porch_rb(ce_w)),
        (ce_w, porch_top(ce_w)), (0, porch_top(0)), (-ce_e, porch_top(ce_e))]
bpline(foam, True)                                             # closed-cell foam fills the rafter depth
bpline([(-ce_e, porch_rb(ce_e) - 0.5), (0, RIDGE_RB - 0.5), (ce_w, porch_rb(ce_w) - 0.5)])   # gypsum ceiling

layer("EXT-TEXT", 7)
text(*B(-TAIL_U, STACK_TOP + 15), TITLE_H, "SECTION B - NORTH ROOM, LOOKING SOUTH")
callouts(B, [
    (-30, eb(30 - HW), f"EXIST. MAIN GABLE BEYOND, {MAIN_PITCH * 12:.1f}:12"),
    (SU_STOVE - 5, CHIM_TOP - 6, f'CLASS A CHIMNEY, TOP {CHIM_TOP / 12:.1f}ft: 3ft ABOVE ROOF, 2ft ABOVE RIDGE'),
    (-62, eb(62 - HW), "TRIM MAIN RAKE WHERE NEW ROOF MEETS IT"),
    (-BU, BREAK_Z - 4, "EAST PURLIN (2) 1-3/4x11-7/8 LVL, NO POST M3 - ENGINEER"),
    (-EAVE_POST_U - OUT_H, 50, '2x6 STUD WALL, R-20, PLY LINER, PLY + B&B OUT'),
    (SU_STOVE - STOVE[0] / 2, 18, "WOOD STOVE, LISTED + EPA, CLEARANCES PER LISTING"),
    (-EAVE_POST_U, -FOOTING_DEPTH + 6, f'F3 CONCRETE PIER TO SLAB, FOOTING {FOOTING_DEPTH}in MIN'),
], -TAIL_U - 15, "L")
callouts(B, [
    (25, roof_top(25), '3:12 ASPHALT SHINGLE ON 2x6 T&G'),
    (60, (porch_rb(60) + porch_top(60)) / 2, 'R-49 CLOSED-CELL FOAM IN RAFTER BAYS, 1/2in GYP. CEILING'),
    (35, TIE_Z, f'2x6 RAFTER TIES AT {TIE_Z}" (EXPOSED)'),
    (BU, BREAK_BEAM_BOT + 4, "WEST PURLIN DBL 2x12; BLOCK RAFTER BAYS SOLID ABOVE WALL"),
    (HW + EB_OUT, EAVE_BEAM_BOT + 4, 'DBL 2x10 EAVE BEAM, LET INTO POSTS'),
    (EAVE_POST_U - 20, 6, "WOODSHED / GRAVELY: OPEN, GRAVEL FLOOR"),
    (EAVE_POST_U + PIER / 2, PIER_TOP - 2, f'{PIER}" STONE PIER, BLUESTONE CAP'),
    (20, -SLAB_T / 2, '4in SLAB ON 10-MIL VAPOR RETARDER'),
    (EDGE_W + 12, -15, '2in XPS UNDER SLAB + 24in WINGS (FROST-PROTECTED) - ENGINEER'),
], TAIL_U + 50, "R")
dim(B(-EAVE_POST_U, 0), B(-BU, 0), B(0, -24))
dim(B(-BU, 0), B(BU, 0), B(0, -24))
dim(B(BU, 0), B(EAVE_POST_U, 0), B(0, -24))
dim(B(TAIL_U + 12, 0), B(TAIL_U + 12, EAVE_BEAM_BOT), B(TAIL_U + 12, 0))
dim(B(TAIL_U + 24, 0), B(TAIL_U + 24, BREAK_BEAM_BOT), B(TAIL_U + 24, 0))
dim(B(TAIL_U + 36, 0), B(TAIL_U + 36, RIDGE_RB), B(TAIL_U + 36, 0))

cmd("_UNDO", "_E")

dest = Path(__file__).with_name("sap-house-awning.scr")
dest.write_text("\n".join(out) + "\n", encoding="ascii")
print(dest)
for x, yy in posts:
    print(f"post {(2 * CX - x if AWNING_SIDE == 'east' else x):8.2f} {yy:8.2f}")
print("awning bays", [round(b - a, 1) for a, b in zip(west_posts_y, west_posts_y[1:])])
print("front bays", [round(b - a, 1) for a, b in zip(front_posts_x, front_posts_x[1:])])
print(f"main pitch {MAIN_PITCH * 12:.1f}:12   pitch break at u={brk:.1f}  new roof {new_roof(brk):.1f}")
print(f"awning: rafter bottom at wall {rb(0):.2f}, eave beam {EAVE_BEAM_BOT:.2f}-{EAVE_BEAM_TOP:.2f}, tail bottom {rb(TAIL):.2f}")
print(f"porch: break {BREAK_Z:.2f} (beam bottom {BREAK_BEAM_BOT:.2f}), ridge rb {RIDGE_RB:.2f}, "
      f"ridge top {porch_top(0) + NEW_ROOFING:.2f} vs main rafter bottom {MAIN_PEAK}")
clash = [a for a in range(0, int(HW) + 12) if porch_top(a) + NEW_ROOFING > eb(a - HW)]
print(f"porch roof above main rake from {clash[0] if clash else None}\" off center outward")
