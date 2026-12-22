"""The hangar of ASTEROID2, ASTCITY and AST. CITY (sheet S sprites 13 15 above 51 53 above 89 91, 2x2 each: one 48 x 84
picture; ground layer; enemies 326-331, armour 30 each) and its broken far end (S 17 and 55), polished (2026-10-22, round
37; it replaces wave3_u_hangar.py's hangar, a heightfield over the pixels painted pixel by pixel, the numbers in blocks,
and wave3_ap_ast.py's damaged look made from it). models.cfg: model roof_hangar_tl / _tr / _ml / _mr / _bl / _br and
roof_hangar_tl_damaged / _tr_damaged enemies/*.glb origin (unchanged); the eight sprite lines get height=-4.

Where the levels put it (the level events, tools/content/tyrevents.py): ASTEROID2 t6264 (x 162), ASTCITY t2233 (x 138),
AST. CITY t3940 (x 186): event 6 puts 326 (S 13) at (x, y - 84) and 327 (S 15) at (x + 24, y - 84), event 12 puts 330
331 (51 53) at y - 56 and 328 329 (89 91) at y - 28: the sheet's picture whole, one link. The maps paint the hangar's
ruin under its lower four sprites (tiles 421 422 above 431 432: its floor burnt, red streaks, a pale rim on its left and
a kerb and ribbed apron before it); the top row is plain floor (372) or rubble (380 388). The sprites' own kerb (rows
66-70), apron (71-83), left rim (columns 4-5) and rubble round the building are the map's floor: left out. When it is
shot, the top pieces turn to their damaged look (dgr 17 and 55, dlevel -1: they stay), the other four die (one link) and
the map's ruin shows. Not animated; no other enemy shows these sprites; none is another's pixels mirrored or recoloured;
no episode 6 level makes it (VAULT takes only ASTEROID2's boss). Terrain under it: flat (ASTEROID2, AST. CITY) or -5..1
(ASTCITY): height=-4 sets it on the terrain, its walls reach SKIRT below it.

As the sprites and their 4x upscales draw it (ramp 0's greys; columns and rows of the picture): a long hangar with a
pitched roof, its ridge up the screen in the middle (between columns 23 and 24), outlined in black (columns 6 and 41,
the far edge); the left slope lit (0x09, its ridge edge 0x0a-0x0b), the right one darker (0x07); its far end drawn as a
low chevron (row 11 at the ridge to row 17 at the eaves), its near edge as one too (row 52 to 57) with a pale fascia;
both slopes clad in panels: four a slope at the far end (rows 12-19) and at the near end (rows 45-52) between seams
running up the roof, a seam across each band; between them "92" on the left slope and "26" on the right, painted large
and turned on their sides (0x0d, 0x0a-0x0b). Under the near edge the gable front (columns 7-40, rows 52-65) in shadow:
black under the eaves, then a barred gate (columns 19-27: four bars, a top rail, a jamb), a dark doorway beside it
(28-33) under a lintel, raised wall panels left and right. The damaged top (17 55): the far end broken open, a black
gash beside the ridge on the right slope (columns 28-33) with a red-hot crack in it (column 31), the left slope caved in
by the ridge (columns 15-20), soot and an ember at its foot.

Built for the game's camera in the picture's plane (polish_asteroid_kit: x, y as the picture draws them, z up; sheared
y - z tan 20 afterwards, so the camera sees every point where the sprites draw it): the body one solid grid (its columns
at the seams and the ridge, its rows at the foot, the gable's band, the roof's near edge, the panel bands and the far
edge) whose top is the gable front rising from the ground (row 66) to the roof's near edge and then the two roof planes,
eaves EAVES and ridge RIDGE high (after the shear the front leans back about 20 degrees and the roof's edges are nearly
straight: a pitched-roof hangar about 46 px long); walls down to SKIRT. On it, laid on the roof's planes: the ridge cap,
the fascia along the near edge, dark eave and barge trims (the outline), the seams of the panel bands, the numbers as
thin decals (their outlines traced from the upscale, NUMBERS); on the gable front the gate (a black backing, bars, a
rail, a jamb), the doorway (black, a lintel, jambs) and the wall panels. Painted in the sprites' greys, a little lighter
where the game's light reads darker (the front faces away from the sun). The damaged whole is the same with a fine roof
grid in its far half, sunk where the damaged sprites draw the gash and the hole (DAMAGE, ragged by a fixed NOISE) and
broken off along its lower edge, sagging into the ruin (BREAK: the lower pieces are gone when it shows), its parts there
split finer so they bend with it; the faces there sooted and charred, a smudge of soot round them, the crack's faces
and three embers on the broken edge glowing a dull red (0x72 0.35, 0x75 0.5), the numbers burnt off where it is broken.
The side and far walls (never seen from the game's camera but at the screen's edges) are painted as walls in shade.

Cut along the sprites' edges in the picture's plane (x = 0; y = 14 and -14) into the six pieces (the cuts capped in the
body's inside grey, the damaged ones' charred), sheared, each moved so its sprite's middle is its origin: tl (-12, 28),
tr (12, 28), ml (-12, 0), mr (12, 0), bl (-12, -28), br (12, -28) in the picture's coordinates (column c's left edge
x = c - 24, row r's top edge y = 42 - r).

Replaces wave3_u_hangar.py (all of it: the hangar was all it built; its kit wave3_u_kit.py and pixels wave3_u_art.py go
with it: nothing else imports them) and wave3_ap_ast.py (all of it: the damaged look was all it built), with
wave3_ap_art.py's HANGAR_DMG (only it read that).

The model critic's finding (2026-12-22, marks 4.1 for the lower pieces, 5.1 for the far end: a plain house with
nothing round it, flat plates): the roof's plates stand out of it at their own heights with open seams (they were flat
with raised strips), the ridge is a round duct with collars, gutters run along the eaves, two vents stand on the far
band, the near edge has a thick fascia, and the gate, door and wall panels stand twice as far out. The damaged far end
has the same plates in its grid.

The map's ground stays the map's (the user, 2026-12-22): a terrace under the hangar (kerb pipe, ribbed slope, stones,
a doorstep), put in that day, is out again, here and in the wreck. The sprites' rim, kerb and apron (columns 4-5, rows
66-83) are pixel for pixel the map's tiles 421-434, and a piece of its floor in a model never matches the tile beside
it. The gable front ends at the ground itself.

The model critic's third look (2026-12-22, marks 3 to 5: with the terrace gone "big bare grey walls and slopes, no
plates, one grey"). On the building itself, all inside its outline: the roof's plates stand 0.9 to 2.4 px out, light and
dark by turns, with pale chamfers, and slots 1.6 deep are sunk between the far band's; the fascia is a round moulding.
The front has a frame, nine plates at two depths (light steel on dark iron) under eight brackets, the gateway sunk 3.4
behind its bars, the doorway as deep with an inner door and two dim panes. The side and far walls (cut_body(), walls())
have bays 1.4 to 1.6 deep between battered buttresses, filled with slats or a window, a ledge over them and ribs up to
the eaves. The light rounded ledge the critic asked for at the front and round its corner is the map's kerb (rows 66-70,
see above) and stays out: a thin light rail round the building's own foot turns the corner there. The "ring" on the far
piece is a part of the painted 26 and stays paint. Where the pieces are cut the body is hollow with a steel frame in it
(open_frame()): the critic judges each piece alone and saw plain grey cut faces; in play the pieces meet and hide it.
The damaged far end has the walls, plates and slots too, less the bays its sag leaves no room for.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each piece's outline from above
in the picture's plane against its sprite's own pixels), --preview <prefix>, --only <model,...>, --whole <prefix> (the
uncut hangar and its damaged far end as GLBs, sheared).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_asteroid_kit as ak  # noqa: E402

# --- The picture's outline (pixel edges in the plane) --------------------------------------------------------------------
WALL_X = 17.0                   # the gable front's and the side walls' half width (columns 7-40)
EAVE_X = 17.5                   # the eave trims' middle (the outline columns 6 and 41 reach 18)
RIDGE, EAVES = 20.0, 10.5       # the roof's heights over the ground in the plane
SKIRT = -4.0                    # the walls reach this far under the ground
FOOT = -24.0                    # the gable front's foot (row 66's top edge)
GATE_TOP = -16.0                # the front's band of doors and panels: from the foot up to here (row 58)
NEAR_BAND, FAR_BAND = 7.0, 7.5  # the panel bands' depth from the near and the far edge
SEAMS = (4.5, 9.0, 13.5)        # the seams of the bands (|x|)
LIFT = 0.035                    # the decals over the roof
# The roof's plates: how far each stands out of the roof (from the ridge out; the far band, the near band; the big plate
# with the numbers between them), the gaps between them, their chamfer.
FAR_UP, NEAR_UP, MID_UP = (1.1, 2.4, 0.9, 2.0), (1.0, 2.2, 0.9, 1.9), 1.3
PLATE_GAP, PLATE_BEVEL = 0.3, 0.38
SLOT_HALF, SLOT_DEEP = 0.42, 1.6         # the slots sunk into the roof along the far band's seams
# The side walls: bays sunk between posts (y from, to; what fills them), their depth, sill and head; the ledge over them.
BAY_DEEP, BAY_SILL, BAY_HEAD, LEDGE = 1.6, 1.5, 6.6, 7.4
SIDE_BAYS = [(-13.1, -9.3, "slats"), (-7.5, -3.7, "window"), (-1.9, 1.9, "slats"), (3.7, 7.5, "window"), (9.3, 13.1, "slats"),
             (14.9, 18.6, "window"), (20.4, 23.4, "slats")]
SIDE_POSTS = (-14.0, -8.4, -2.8, 2.8, 8.4, 14.0, 19.5, 24.0)
# The far wall's bays (|x| from, to; what fills them), their depth and how high they reach (of the roof's height there).
FAR_BAYS, FAR_DEEP, FAR_HEAD = [(0.9, 5.2, "slats"), (6.6, 10.6, "window"), (12.0, 15.6, "slats")], 1.4, 0.6
FAR_POSTS = (0.0, 5.9, 11.3, 16.3)
RAIL_R = 0.6                    # the light rail round the building's foot
FRAME_DEEP, FRAME_WALL = 1.5, 1.7        # the open frame at a cut: how deep, the walls and the roof round it
VENTS = [(-6.75, 25.0), (6.75, 25.0)]   # the round vents on the far band


def y_far(x):
    """The roof's far edge (the outline's top: row 11 over columns 22-24, a row lower every three columns, row 17 at the
    eaves; its apex half a pixel left of the ridge, as the sprites draw it)."""
    return 31.0 - abs(x + 0.5) / 3.0


def y_near(x):
    """The roof's near edge (below the fascia: row 52 at the ridge, row 57 at the eaves)."""
    return -10.0 - 5.0 * abs(x) / 17.0


def roof_z(x):
    return RIDGE - (RIDGE - EAVES) * min(1.0, abs(x) / 18.0)


def front_z(x, y):
    """The gable front: from the ground at the foot up to the roof's near edge."""
    return roof_z(x) * max(0.0, (y - FOOT) / (y_near(x) - FOOT))


def surface(x, y):
    return roof_z(x) if y >= y_near(x) else front_z(x, y)


def panel_lift(x, y):
    """How far the plates stand over the roof at a point of it (0 in the seams between them)."""
    ax = abs(x)
    edges = (0.0,) + SEAMS + (WALL_X + 9.0,)
    i = min(int(ax // 4.5), 3)
    if y > y_far(x) - 0.8 or min(abs(ax - e) for e in edges[1:4]) < 0.2:
        band_seam = True
    else:
        band_seam = False
    far, near = y_far(x) - 0.8 - FAR_BAND, y_near(x) + NEAR_BAND
    if abs(y - far) < 0.3 or abs(y - near) < 0.3:
        return 0.0
    if near < y < far:
        return MID_UP
    if band_seam:
        return -SLOT_DEEP if y > far and y < y_far(x) - 1.2 else 0.0
    return (FAR_UP if y > far else NEAR_UP)[i]


def roof_normal(side):
    """The roof plane's normal on the left (side -1) or the right (1) of the ridge."""
    s = (RIDGE - EAVES) / 18.0
    return Vector((side * s, 0.0, 1.0)).normalized()


# The numbers, traced from the 4x upscale (iso-lines of its brightness halfway between the slope's grey and the paint's):
# "92" on the left slope, "26" on the right, each glyph an outline, the 9's and the 6's holes inside them.
NUMBERS = [
    [(-16.62, -1.62), (-16.40, 4.62), (-16.33, 5.12), (-16.12, 5.49), (-15.38, 5.60), (-13.12, 5.61), (-12.62, 5.54),
     (-12.12, 5.21), (-10.88, 4.10), (-8.38, 2.47), (-7.62, 2.21), (-6.88, 2.27), (-5.88, 2.61), (-5.47, 3.12),
     (-5.06, 6.38), (-5.15, 6.88), (-5.31, 7.12), (-6.88, 7.73), (-7.13, 8.12), (-7.10, 8.38), (-6.88, 8.68),
     (-6.12, 8.94), (-4.38, 8.65), (-3.62, 8.62), (-3.54, 8.38), (-3.70, 7.62), (-3.72, 4.12), (-4.19, 2.12),
     (-4.47, 1.62), (-4.88, 1.19), (-6.38, 0.43), (-7.12, 0.38), (-8.12, 0.53), (-8.88, 0.81), (-10.62, 1.74),
     (-12.38, 2.98), (-13.60, 3.62), (-14.12, 3.83), (-14.62, 3.82), (-14.86, 3.62), (-14.92, 3.38), (-14.99, 0.62),
     (-15.12, -0.62), (-15.38, -1.88), (-16.12, -2.59), (-16.38, -2.58), (-16.57, -2.12)],
    [(-16.43, 10.88), (-16.38, 12.96), (-16.07, 14.38), (-16.25, 15.38), (-16.12, 15.83), (-15.88, 16.03),
     (-15.38, 16.07), (-15.12, 15.99), (-14.88, 15.77), (-14.71, 15.38), (-14.70, 14.38), (-14.99, 13.38),
     (-15.04, 12.62), (-14.94, 11.88), (-14.65, 10.88), (-14.38, 10.42), (-14.12, 10.26), (-13.38, 10.20),
     (-12.53, 10.62), (-12.09, 11.12), (-11.87, 11.88), (-11.68, 13.62), (-11.46, 14.38), (-11.34, 15.38),
     (-10.95, 16.12), (-10.38, 16.76), (-9.62, 17.28), (-8.38, 17.85), (-6.12, 18.69), (-5.38, 18.78), (-4.88, 18.72),
     (-4.38, 18.52), (-3.93, 18.12), (-3.67, 17.38), (-3.67, 15.62), (-4.15, 12.12), (-4.45, 11.38), (-5.12, 10.82),
     (-5.62, 10.66), (-6.38, 10.73), (-7.75, 10.62), (-8.66, 10.38), (-11.12, 9.45), (-15.12, 8.59), (-16.12, 8.84),
     (-16.38, 9.04)],
    [(-10.05, 13.12), (-9.97, 13.88), (-10.01, 15.12), (-9.78, 15.62), (-9.38, 16.06), (-8.53, 16.38), (-6.38, 16.81),
     (-5.88, 16.68), (-5.38, 16.20), (-5.12, 15.50), (-5.08, 14.88), (-5.38, 13.38), (-5.62, 12.86), (-6.12, 12.56),
     (-7.12, 12.24), (-9.12, 12.02), (-9.62, 12.12), (-9.88, 12.36)],
    [(2.11, 14.38), (2.12, 16.69), (2.23, 17.62), (2.45, 18.38), (3.12, 19.28), (3.38, 19.42), (4.12, 19.56),
     (4.38, 19.50), (4.88, 19.11), (5.88, 18.72), (7.12, 17.98), (7.62, 17.58), (8.64, 16.38), (9.72, 14.38),
     (10.57, 13.62), (10.87, 12.88), (11.88, 11.30), (12.88, 10.25), (13.62, 9.72), (13.88, 9.67), (13.94, 9.88),
     (14.01, 11.88), (13.90, 14.12), (14.00, 14.62), (14.25, 14.88), (14.62, 14.94), (15.43, 14.88), (15.88, 14.73),
     (16.05, 14.38), (16.15, 11.88), (16.12, 9.55), (15.90, 7.88), (15.62, 7.65), (15.38, 7.60), (14.62, 7.60),
     (14.12, 7.70), (13.12, 8.02), (12.09, 8.88), (11.08, 10.12), (9.26, 12.88), (8.62, 14.04), (8.12, 14.19),
     (7.66, 15.38), (6.62, 16.91), (6.38, 17.15), (5.12, 17.35), (4.62, 17.30), (4.33, 17.12), (4.00, 16.38),
     (3.91, 14.62), (3.96, 14.38), (4.52, 13.88), (5.03, 13.12), (5.80, 12.38), (5.86, 11.88), (5.62, 11.59),
     (5.12, 11.43), (4.62, 11.50), (3.62, 12.06), (2.38, 13.28), (2.12, 13.83)],
    [(2.16, 6.38), (2.21, 7.38), (2.49, 8.12), (3.62, 8.95), (4.12, 8.97), (6.62, 8.39), (10.77, 6.38), (13.88, 5.07),
     (15.12, 4.18), (15.78, 3.88), (15.93, 3.62), (16.15, 1.38), (16.06, -0.38), (15.88, -0.98), (15.61, -1.38),
     (15.28, -1.62), (14.62, -1.94), (13.88, -2.02), (13.62, -1.90), (13.41, -1.62), (13.14, -0.62), (13.20, -0.38),
     (13.56, 0.12), (13.77, 0.62), (13.96, 1.88), (13.95, 2.88), (13.89, 3.12), (13.62, 3.46), (12.62, 3.88),
     (12.12, 3.97), (11.62, 3.90), (11.03, 3.38), (10.74, 2.62), (10.62, 0.90), (10.38, 0.53), (10.12, 0.44),
     (9.12, 0.42), (7.12, 0.58), (4.38, 1.63), (3.50, 2.38), (2.81, 3.12), (2.50, 3.62), (2.19, 4.88)],
    [(3.89, 5.62), (3.92, 6.12), (4.12, 6.62), (4.62, 6.92), (5.12, 7.02), (6.62, 6.85), (8.60, 5.88), (9.05, 5.38),
     (9.15, 4.88), (8.96, 3.62), (8.60, 2.62), (8.42, 2.38), (8.12, 2.18), (7.62, 2.12), (5.38, 2.77), (4.88, 3.02),
     (4.54, 3.38), (4.12, 4.15)],
]

# The gable front's parts (plan boxes x0, x1, y0, y1 in the plane, how far they stand out, their material).
FRONT = [
    ("gate_rail", (-5.5, 3.6, -17.7, -16.3), (-0.3, 2.6), "bar"),
    ("gate_jamb_l", (-5.5, -4.8, -23.6, -17.7), (-0.3, 2.2), "bar"),
    ("gate_jamb", (3.1, 4.1, -23.6, -17.7), (-0.3, 2.2), "bar"),
    ("door_lintel", (4.1, 10.5, -18.0, -16.3), (-0.3, 3.0), "panel"),
    ("door_jamb", (9.7, 10.5, -23.6, -18.0), (-0.3, 2.4), "panel"),
    ("panel_l1", (-16.7, -13.9, -23.3, -18.7), (-0.3, 2.2), "panel"),
    ("panel_l2", (-13.4, -10.2, -23.3, -18.7), (-0.3, 0.9), "ridge"),
    ("panel_l3", (-9.7, -6.0, -23.3, -18.7), (-0.3, 2.4), "panel"),
    ("band_l1", (-16.7, -11.6, -18.2, -16.4), (-0.3, 1.0), "ridge"),
    ("band_l2", (-11.1, -6.0, -18.2, -16.4), (-0.3, 2.4), "panel"),
    ("panel_r1", (11.0, 13.6, -23.3, -19.4), (-0.3, 0.9), "ridge"),
    ("panel_r2", (14.1, 16.7, -23.3, -19.4), (-0.3, 2.3), "panel"),
    ("band_r1", (11.0, 13.6, -18.9, -16.4), (-0.3, 2.4), "panel"),
    ("band_r2", (14.1, 16.7, -18.9, -16.4), (-0.3, 1.0), "ridge"),
]
# The gateway and the doorway sunk into the front (x from, to; its top edge), how deep under the front.
OPENINGS, OPEN_DEEP = [(-4.8, 3.1, -17.6), (4.1, 9.7, -17.9)], 3.4
BARS = (-3.9, -1.9, 0.2, 2.2)            # the gate's bars (x)
BRACKETS = (-15.2, -10.9, -6.6, -2.2, 2.2, 6.6, 10.9, 15.2)     # the brackets under the near edge (x)

PIECES = [("roof_hangar_tl", 13, (-24.0, 0.0, 14.0, 42.0)), ("roof_hangar_tr", 15, (0.0, 24.0, 14.0, 42.0)),
          ("roof_hangar_ml", 51, (-24.0, 0.0, -14.0, 14.0)), ("roof_hangar_mr", 53, (0.0, 24.0, -14.0, 14.0)),
          ("roof_hangar_bl", 89, (-24.0, 0.0, -42.0, -14.0)), ("roof_hangar_br", 91, (0.0, 24.0, -42.0, -14.0))]
DAMAGED = [("roof_hangar_tl_damaged", 17, (-24.0, 0.0, 14.0, 42.0)),
           ("roof_hangar_tr_damaged", 55, (0.0, 24.0, 14.0, 42.0))]

# The damaged far end (S 17 55, rows 11-27): where its sprites draw the roof broken (the gash and the crack beside the
# ridge, the hole in the left slope, the ember at its foot): ellipses of the plane (centre x, y; radii; turn in degrees;
# how deep the roof sinks there), ragged by NOISE; along its lower edge (where the lower pieces were) the roof is broken
# off and sags into the ruin (BREAK: from y0 down to the edge, how deep); the crack's glowing line (x, y from, y to).
DAMAGE = [((6.6, 21.0), (2.6, 7.6), -4.0, 4.8),      # the gash (columns 28-33, rows 14-27)
          ((7.4, 26.5), (1.6, 3.0), 0.0, 3.6),       # its top, under the far edge
          ((-5.6, 21.5), (2.3, 6.6), 6.0, 1.6),      # the left slope caved in by the ridge (columns 15-20)
          ((-7.0, 15.4), (3.2, 1.8), 0.0, 1.3)]      # the burnt hole at its foot (rows 25-27)
BREAK = (17.0, 14.0, 4.2)
CRACK = (7.5, 15.0, 28.0)                            # the red-hot crack (column 31, rows 14-27)
EMBERS = [(-3.5, 15.6, 0.8), (9.4, 15.2, 0.7), (-12.5, 14.8, 0.6)]   # embers glowing on the broken edge (x, y, r)


def materials(damaged=False):
    def m(name, index, metallic=0.3, roughness=0.55, glow=0.0, glow_index=None):
        return ak.pal("hangar_" + name, index, metallic, roughness, glow, glow_index)
    out = {"roof": m("roof", 0x09, 0.15, 0.55), "roof_r": m("roof_r", 0x08, 0.15, 0.55), "seam": m("seam", 0x07),
           "ridge": m("ridge", 0x0b, 0.35, 0.45), "trim": m("trim", 0x02, 0.25, 0.6),
           "number": m("number", 0x0d, 0.25, 0.5), "number_r": m("number_r", 0x0c, 0.25, 0.5),
           "wall": m("wall", 0x07), "gable": m("gable", 0x05), "panel": m("panel", 0x0e, 0.2, 0.55),
           "bar": m("bar", 0x0a, 0.4, 0.45), "dark": m("dark", 0x01, 0.1, 0.8), "inside": m("inside", 0x03, 0.2, 0.7),
           "side": m("side", 0x06), "lamp": m("lamp", 0x0a, 0.0, 0.6, 0.35, 0x0c)}
    if damaged:
        out.update({"soot": m("soot", 0x03, 0.1, 0.8), "char": m("char", 0x01, 0.05, 0.9),
                    "smudge": m("smudge", 0x05, 0.15, 0.75), "lamp": out["inside"],
                    "ember": m("ember", 0x72, 0.0, 0.6, 0.35, 0x74), "hot": m("hot", 0x75, 0.0, 0.5, 0.5, 0x76)})
    return out


# --- The damage ----------------------------------------------------------------------------------------------------------

def noise(x, y):
    """A smooth ragged value (0.1 to 1), the same every run."""
    return 0.55 + 0.25 * math.sin(1.9 * x + 0.7 * y) + 0.2 * math.sin(1.1 * x - 1.7 * y + 0.8)


def damage_at(x, y):
    """How deep the damaged roof sinks at a point of the plane (0 where it is whole)."""
    d = 0.0
    n = noise(x, y)
    for (cx, cy), (rx, ry), turn, depth in DAMAGE:
        a = math.radians(turn)
        grow = 0.85 + 0.3 * n
        u = ((x - cx) * math.cos(a) + (y - cy) * math.sin(a)) / (rx * grow)
        v = (-(x - cx) * math.sin(a) + (y - cy) * math.cos(a)) / (ry * grow)
        r = u * u + v * v
        if r < 1.0:
            d = max(d, depth * (0.75 + 0.5 * n) * (1.0 - r) ** 0.6)
    y0, y1, depth = BREAK
    if y < y0:
        t = min(1.0, (y0 - y) / (y0 - y1))
        d = max(d, depth * (0.5 + 0.5 * noise(1.7 * x, 3.1)) * t * t)
    return d


def soot_at(x, y):
    """Whether a point lies in the soot round the broken parts."""
    for (cx, cy), (rx, ry), turn, depth in DAMAGE:
        a = math.radians(turn)
        u = ((x - cx) * math.cos(a) + (y - cy) * math.sin(a)) / (rx * 1.45)
        v = (-(x - cx) * math.sin(a) + (y - cy) * math.cos(a)) / (ry * 1.25)
        if u * u + v * v < 1.0:
            return True
    return y < BREAK[0] + 1.5 * noise(x, 0.0)


def crack_at(x, y):
    cx, y0, y1 = CRACK
    if not (y0 <= y <= y1):
        return 0.0
    return max(0.0, 1.0 - abs(x - cx - 0.25 * math.sin(y * 0.9)) / 0.7)


# --- The body ----------------------------------------------------------------------------------------------------------

def body(m, damaged):
    """The hangar's body: one grid solid, its top the gable front and the two roof planes (finer in its far half when
    damaged: sunk there)."""
    if damaged:
        xs = [round(-WALL_X + 0.5 * i, 3) for i in range(int(2 * WALL_X / 0.5) + 1)]
    else:
        xs = [-WALL_X] + [-s for s in SEAMS[::-1]] + [0.0] + list(SEAMS) + [WALL_X]
    # rows: (y(x), z(x)) along each column
    rows = [lambda x: (FOOT, 0.0),
            lambda x: (GATE_TOP, front_z(x, GATE_TOP)),
            lambda x: (y_near(x), roof_z(x)),
            lambda x: (y_near(x) + NEAR_BAND, roof_z(x))]
    if damaged:
        n = 64
        for i in range(1, n + 1):
            rows.append(lambda x, t=i / n: (y_near(x) + NEAR_BAND + t * (y_far(x) - 0.8 - FAR_BAND - y_near(x) -
                                                                         NEAR_BAND), roof_z(x)))
        top_band = 12
        for i in range(1, top_band + 1):
            rows.append(lambda x, t=i / top_band: (y_far(x) - 0.8 - FAR_BAND * (1 - t), roof_z(x)))
    else:
        rows += [lambda x: (y_far(x) - 0.8 - FAR_BAND, roof_z(x)), lambda x: (y_far(x) - 0.8, roof_z(x))]
    top = []
    for row in rows:
        line = []
        for x in xs:
            y, z = row(x)
            if damaged and y > y_near(x) + 0.01:
                z += panel_lift(x, y) - damage_at(x, y)
            line.append((x, y, z))
        top.append(line)
    obj = ak.grid_solid("hangar_body", top, SKIRT, m["roof"])

    def pick(c, n):
        if n.z < -0.5:
            return m["inside"]
        if abs(n.z) < 0.2 and (abs(c.x) > WALL_X - 0.01 or c.y > y_far(c.x) - 1.0):
            return m["side"]
        if c.y < y_near(c.x) - 0.02:
            return m["gable"]
        slope = m["roof"] if c.x < 0.0 else m["roof_r"]
        if damaged:
            return paint_damage(m, c) or slope
        return slope
    mk.paint(obj, pick)
    return cut_body(obj, m, damaged)


def far_plan(xa, xb, out0, out1):
    """A plan along the far wall from xa to xb, from out0 to out1 in front of it."""
    line = [(x, y_far(x) - 0.8) for x in (xa, xb)]
    return [(x, y + out0) for x, y in line] + [(x, y + out1) for x, y in reversed(line)]


def side_bays(damaged):
    """The side walls' bays (the damaged far end's sag leaves room only for the last one)."""
    return [b for b in SIDE_BAYS if not damaged or b[0] > 19.0]


def cut_body(obj, m, damaged):
    """What is sunk into the body: the far band's slots, the bays of the side and far walls, and in the front the
    gateway, the doorway and a bay in each cheek."""
    dark = m["inside"]
    cutters = []
    for side in (-1, 1):
        for y0, y1, _ in side_bays(damaged):
            xs = sorted((side * (WALL_X - BAY_DEEP), side * (WALL_X + 1.0)))
            cutters.append(mk.box("bay", xs[0], xs[1], y0, y1, BAY_SILL, BAY_HEAD, dark))
        for a, b, _ in FAR_BAYS:
            xa, xb = sorted((side * a, side * b))
            cutters.append(mk.wedge("far_bay", far_plan(xa, xb, -FAR_DEEP, 1.0), BAY_SILL,
                                    lambda x, y: roof_z(x) * FAR_HEAD, dark))
        if damaged:
            continue
        for s in SEAMS:
            x = side * s
            cutters.append(ak.prism_on("slot", [(x - SLOT_HALF, y_far(x) - 7.8), (x + SLOT_HALF, y_far(x) - 7.8),
                                                (x + SLOT_HALF, y_far(x) - 1.6), (x - SLOT_HALF, y_far(x) - 1.6)],
                                       lambda x, y: roof_z(x), -SLOT_DEEP, 2.0, m["dark"]))
        xs = sorted((side * (WALL_X - BAY_DEEP), side * (WALL_X + 1.0)))
        cutters.append(mk.prism("cheek", [(-20.6, BAY_SILL), (-15.6, BAY_SILL), (-15.6, 7.2), (-20.6, 2.2)], xs[0], xs[1],
                                dark, axis="x"))
    if not damaged:
        for x0, x1, y1 in OPENINGS:
            mid = (x0 + x1) / 2
            top = front_z(mid, y1) - OPEN_DEEP
            foot = FOOT + (y_near(mid) - FOOT) * (OPEN_DEEP + 0.25) / roof_z(mid)   # where its back meets its floor
            cutters.append(mk.prism("opening", [(-23.7, 0.25), (foot, 0.25), (y1, top), (y1, 24.0), (-23.7, 24.0)], x0, x1,
                                    m["dark"], axis="x"))
    mk.boolean(obj, cutters, "DIFFERENCE")
    return obj


def paint_damage(m, c):
    """A damaged roof face's paint by how deep it sank, the crack and the embers (None: whole)."""
    if c.y < 10.0:
        return None
    d = damage_at(c.x, c.y)
    if crack_at(c.x, c.y) > 0.35 and d > 1.0:
        return m["hot"] if crack_at(c.x, c.y) > 0.75 else m["ember"]
    for x, y, r in EMBERS:
        if (c.x - x) ** 2 + (c.y - y) ** 2 < r * r and d > 0.3:
            return m["hot"] if (c.x - x) ** 2 + (c.y - y) ** 2 < 0.3 * r * r else m["ember"]
    if d > 1.8:
        return m["char"]
    if d > 0.15:
        return m["soot"]
    if soot_at(c.x, c.y):
        return m["smudge"]
    return None


# --- The trim ----------------------------------------------------------------------------------------------------------

def on_roof(x, y, lift=0.0):
    return Vector((x, y, roof_z(x) + lift))


def trims(m, damaged=False):
    parts = []
    # The ridge cap, the fascia along the near edge, the eave and barge trims (the sprites' outline).
    parts.append(ak.beam("ridge_cap", (0.0, y_near(0.0), RIDGE + 0.05), (0.0, y_far(0.0) - 0.45, RIDGE + 0.05),
                         ak.round_profile(1.3, 10, 1.0, below=0.5), (0, 0, 1), m["ridge"]))
    for i in range(7):   # the ridge's collars
        y = y_near(0.0) + 1.2 + i * (y_far(0.0) - y_near(0.0) - 3.0) / 6
        parts.append(ak.beam("ridge_collar%d" % i, (0.0, y - 0.4, RIDGE + 0.05), (0.0, y + 0.4, RIDGE + 0.05),
                             ak.round_profile(1.6, 10, 1.0, below=0.5), (0, 0, 1), m["roof"]))
    for side in (-1, 1):
        nrm = roof_normal(side)
        x1 = side * EAVE_X
        parts.append(ak.beam("fascia%d" % side, on_roof(0.0, y_near(0.0) + 0.42, 0.0),
                             on_roof(x1, y_near(x1) + 0.42, 0.0), ak.round_profile(0.95, 6, 1.5, below=1.6),
                             nrm, m["ridge"]))
        parts.append(ak.beam("eave%d" % side, on_roof(x1, y_near(x1) + 0.05, 0.0), on_roof(x1, y_far(x1) - 0.4, 0.0),
                             ak.rect_profile(1.0, 0.3, 0.12, below=1.4), nrm, m["trim"]))
        parts.append(ak.beam("barge%d" % side, on_roof(0.0, y_far(0.0) - 0.42, 0.0),
                             on_roof(x1, y_far(x1) - 0.42, 0.0), ak.rect_profile(0.85, 0.3, 0.12, below=1.0),
                             nrm, m["trim"]))
        # The gutter along the eaves.
        gx = side * (EAVE_X + 0.1)
        gutter = ak.beam("gutter%d" % side, on_roof(gx, y_near(gx) + 0.2, 0.1), on_roof(gx, y_far(gx) - 0.6, 0.1),
                         ak.round_profile(0.85, 8, 0.9, below=0.4), nrm, m["seam"])
        parts.append(gutter)
    if not damaged:
        parts += plates(m)
    # The round vents on the far band.
    for i, (x, y) in enumerate(VENTS):
        z = roof_z(x) + 0.6
        for name, profile, mat in (("neck", [(1.05, -0.8), (1.05, 1.0), (0.01, 1.0)], m["seam"]),
                                   ("cap", [(1.0, 0.8), (1.65, 0.95), (1.6, 1.25), (1.1, 1.75), (0.5, 2.0), (0.01, 2.05)], m["ridge"])):
            obj = mk.lathe("vent_%s%d" % (name, i), [(r, z + h) for r, h in profile], (x, y), mat, 14)
            k.recalc_normals(obj)
            parts.append(obj)
    return parts


def plates(m):
    """The roof's plates, each standing out of the roof its own height, with open seams between them."""
    parts = []
    g = PLATE_GAP
    for side in (-1, 1):
        mat = m["roof"] if side < 0 else m["roof_r"]
        edges = (0.55,) + SEAMS + (WALL_X - 0.15 + g,)
        spans = [("far", i, edges[i], edges[i + 1], FAR_UP[i]) for i in range(4)]
        spans += [("near", i, edges[i], edges[i + 1], NEAR_UP[i]) for i in range(4)] + [("mid", 0, edges[0], edges[4], MID_UP)]
        for band, i, xa, xb, up in spans:
            xa, xb = side * (xa + g), side * (xb - g)

            def ys(x):
                far, near = y_far(x) - 0.8 - FAR_BAND, y_near(x) + NEAR_BAND
                return {"far": (far + g, y_far(x) - 0.9 - g), "near": (y_near(x) + 0.95 + g, near - g), "mid": (near + g, far - g)}[band]
            outline = [(xa, ys(xa)[0]), (xb, ys(xb)[0]), (xb, ys(xb)[1]), (xa, ys(xa)[1])]
            if side < 0:
                outline.reverse()
            obj = ak.prism_on("plate_%s%d_%d" % (band, side, i), outline, lambda x, y: roof_z(x), -0.3, up, mat)
            mk.bevel(obj, PLATE_BEVEL, 1, 35)
            dull = m["roof_r"] if side < 0 else m["seam"]
            light, up_n = m["number"] if side < 0 else m["ridge"], roof_normal(side)
            top = dull if band != "mid" and i % 2 == 0 else mat
            mk.paint(obj, lambda c, n, top=top, light=light, up_n=up_n:
                     top if n.dot(up_n) > 0.95 else light if n.dot(up_n) > 0.4 else m["side"])
            parts.append(obj)
    return parts


def front(m):
    """The gable front's frame, bars and plates standing out of it at two depths, their edges light; the brackets under
    the roof's edge; the inner door with its window in the sunk doorway."""
    parts = []

    def slab(name, outline, z0, z1, mat, bevel=0.35):
        """A plate with square corners, its face's edges chamfered; the chamfers to the light (up and left) pale."""
        (xa, ya), (xb, yb) = outline[0], outline[2]
        inner = [(xa + bevel, ya + bevel), (xb - bevel, ya + bevel), (xb - bevel, yb - bevel), (xa + bevel, yb - bevel)]
        sections = [[(x, y, front_z(x, y) + z0) for x, y in outline],
                    [(x, y, front_z(x, y) + z1 - 1.6 * bevel) for x, y in outline],
                    [(x, y, front_z(x, y) + z1) for x, y in inner]]
        obj = ak.section_loft(name, sections, mat)
        k.recalc_normals(obj)

        def pick(c, n):
            on_face = xa + bevel < c.x < xb - bevel and ya + bevel < c.y < yb - bevel
            if on_face or n.z < 0.05 and abs(n.x) < 0.9:
                return None
            return m["number"] if c.y > yb - bevel or c.x < xa + bevel and n.z > 0.05 else m["side"]
        mk.paint(obj, pick)
        parts.append(obj)
    for name, (x0, x1, y0, y1), (z0, z1), mat in FRONT:
        slab(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, m[mat])
    for i, x in enumerate(BARS):
        slab("gate_bar%d" % i, [(x - 0.4, -23.4), (x + 0.4, -23.4), (x + 0.4, -17.5), (x - 0.4, -17.5)], -0.6, 0.9, m["bar"],
             0.15)
    for i, x in enumerate(BRACKETS):
        top = y_near(x) + 0.2
        slab("bracket%d" % i, [(x - 0.45, -16.3), (x + 0.45, -16.3), (x + 0.45, top), (x - 0.45, top)], -0.3, 1.8, m["wall"],
             0.15)
    x0, x1, y1 = OPENINGS[1]
    leaf = [(x0 + 0.7, -21.0), (x1 - 0.7, -21.0), (x1 - 0.7, y1 - 0.5), (x0 + 0.7, y1 - 0.5)]
    parts.append(ak.prism_on("door_leaf", leaf, front_z, -OPEN_DEEP - 0.6, -OPEN_DEEP + 0.9, m["side"]))
    for xa, xb in ((x0 + 1.4, x0 + 2.6), (x1 - 2.6, x1 - 1.4)):       # two small lit panes in it
        lit = [(xa, -19.9), (xb, -19.9), (xb, -19.0), (xa, -19.0)]
        parts.append(ak.prism_on("door_light", lit, front_z, -OPEN_DEEP, -OPEN_DEEP + 1.1, m["lamp"]))
    return parts


def walls(m, damaged):
    """The side and far walls' own parts: the buttresses, what fills the bays (slats, or a window with its mullions and a
    dim light), the ledge over them with short ribs up to the eaves, and the light rail round the building's foot."""
    parts = []

    def add(obj, mat=None):
        k.recalc_normals(obj)
        if mat is None:
            mk.paint(obj, lambda c, n: m["ridge"] if n.z > 0.5 else None)
        parts.append(obj)
    for side in (-1, 1):
        def slab(name, y0, y1, out0, out1, z0, z1, mat, side=side):
            xs = sorted((side * (WALL_X + out0), side * (WALL_X + out1)))
            return mk.box(name, xs[0], xs[1], y0, y1, z0, z1, m[mat])
        for y in SIDE_POSTS:
            if damaged and y < 19.0:
                continue
            section = [(side * x, z) for x, z in ((WALL_X - 0.2, 9.0), (WALL_X + 0.25, 9.0), (WALL_X + 0.75, 1.0),
                                                  (WALL_X + 0.75, SKIRT), (WALL_X - 0.2, SKIRT))]
            add(mk.prism("buttress", section, y - 0.55, y + 0.55, m["bar"], axis="y"))
        for y0, y1, fill in side_bays(damaged):
            if fill == "slats":
                for i in range(4):
                    z = BAY_SILL + 0.5 + i * 1.2
                    add(slab("slat", y0 - 0.1, y1 + 0.1, -BAY_DEEP + 0.3, -0.35, z, z + 0.5, "wall"))
            else:
                mid = (y0 + y1) / 2
                add(slab("pane", y0 + 0.5, y1 - 0.5, -BAY_DEEP - 0.1, -BAY_DEEP + 0.15, 3.4, 5.6, "lamp"), 0)
                for y in (y0 + 0.25, mid, y1 - 0.25):
                    add(slab("mullion", y - 0.25, y + 0.25, -BAY_DEEP - 0.1, -0.7, BAY_SILL - 0.1, BAY_HEAD + 0.1, "bar"))
                add(slab("sill", y0 - 0.2, y1 + 0.2, -0.5, 0.45, BAY_SILL - 0.6, BAY_SILL, "bar"))
        ya, yb = (18.2 if damaged else -14.9), y_far(WALL_X) - 0.9
        add(slab("ledge", ya, yb, -0.2, 0.5, LEDGE, LEDGE + 0.6, "bar"))
        y = ya + 1.0
        while y < yb - 0.5:
            add(slab("rib", y - 0.25, y + 0.25, -0.2, 0.35, LEDGE + 0.5, EAVES - 0.7, "wall"))
            y += 1.4
        # The far wall.
        for x in FAR_POSTS[0 if side > 0 else 1:]:
            x *= side
            h = roof_z(x) * 0.66
            post = mk.wedge("far_post", far_plan(x - 0.6, x + 0.6, -0.2, 0.7), SKIRT,
                            lambda px, py, h=h: h if py > y_far(px) - 0.5 else h + 0.8, m["bar"])
            add(post)
        for a, b, fill in FAR_BAYS:
            xa, xb = sorted((side * a, side * b))
            head = roof_z(b) * FAR_HEAD
            if fill == "slats":
                n = int((head - BAY_SILL - 0.4) / 1.3)
                for i in range(n):
                    z = BAY_SILL + 0.5 + i * 1.3
                    add(mk.prism("far_slat", far_plan(xa - 0.1, xb + 0.1, -FAR_DEEP + 0.2, -0.35), z, z + 0.55, m["wall"]))
            else:
                add(mk.prism("far_pane", far_plan(xa + 0.5, xb - 0.5, -FAR_DEEP - 0.1, -FAR_DEEP + 0.15), head - 3.4, head - 0.9,
                             m["lamp"]), 0)
                for x in (xa + 0.25, (xa + xb) / 2, xb - 0.25):
                    add(mk.prism("far_mullion", far_plan(x - 0.25, x + 0.25, -FAR_DEEP - 0.1, -0.6), BAY_SILL - 0.1,
                                 roof_z(x) * FAR_HEAD + 0.1, m["bar"]))
        x1 = side * WALL_X
        step = [mk.wedge("far_ledge", far_plan(*sorted((0.0, x1)), -0.2, 0.75), 0.0, lambda x, y: roof_z(x) * 0.66 + 0.7,
                         m["bar"], bottom=lambda x, y: roof_z(x) * 0.66)]
        for x in range(1, 7):
            x = side * (x * 2.5 - 0.6)
            if damaged and damage_at(x, y_far(x) - 1.0) > 0.0:
                continue
            step.append(mk.wedge("far_rib", far_plan(x - 0.3, x + 0.3, -0.2, 0.45), 0.0, lambda x, y: roof_z(x) - 0.9, m["wall"],
                                 bottom=lambda x, y: roof_z(x) * 0.66 + 0.5))
        for obj in step:
            add(obj)
    # The rail: along the side walls, round the front's corners, along the front's foot.
    x, y, r = WALL_X + 0.3, FOOT + 0.45, RAIL_R
    end = y_far(WALL_X) - 0.9
    if damaged:
        for side in (-1, 1):
            parts.append(k.smooth(mk.tube("rail", [(side * x, 14.0, 0.7), (side * x, end, 0.7)], r, m["ridge"], 8), 50))
    else:
        bend = [(x - 1.6 * (1 - math.sin(a)), y + 1.6 * (1 - math.cos(a))) for a in (0.0, 0.4, 0.8, 1.2, math.pi / 2)]
        path = [(-px, py, 0.7) for px, py in reversed(bend)] + [(px, py, 0.7) for px, py in bend]
        parts.append(k.smooth(mk.tube("rail", [(-x, end, 0.7)] + path + [(x, end, 0.7)], r, m["number"], 8), 50))
    return parts


def open_frame(parts, box, m):
    """The hangar's frame at a piece's cuts: the body hollowed there (FRAME_DEEP; its walls and roof FRAME_WALL thick), in
    the hollow the posts, the tie beam and the braces of a steel frame. The pieces meet face to face, so none of this
    shows until one stands alone."""
    x0, x1, y0, y1 = box
    side = -1 if x1 <= 0.0 else 1
    dark, steel = m["inside"], m["bar"]
    lo, hi = 0.9, WALL_X - FRAME_WALL
    cutters, members = [], []

    def bar(name, a, b, w=0.8):
        d = (Vector(b) - Vector(a)).normalized()
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        members.append(ak.beam(name, a, b, ak.rect_profile(w, w / 2, 0.0, below=w / 2), up, steel))
    for yc, s in ((y0, 1), (y1, -1)):
        if abs(yc) > 14.5:
            continue
        ys = sorted((yc - s, yc + s * FRAME_DEEP))

        def top(x):
            return min(surface(x, yc), surface(x, yc + s * FRAME_DEEP)) - FRAME_WALL
        xs = sorted((side * lo, side * hi))
        cutters.append(mk.wedge("hollow", [(xs[0], ys[0]), (xs[1], ys[0]), (xs[1], ys[1]), (xs[0], ys[1])], 0.8,
                                lambda x, y: top(x), dark))
        y = yc + s * 0.7
        tie = top(side * hi) - 0.8
        bar("tie", (side * (lo - 0.3), y, tie), (side * (hi + 0.3), y, tie), 1.0)
        for x in (5.6, 10.6):
            bar("post", (side * x, y, 0.6), (side * x, y, top(side * x) + 0.4))
        bar("brace", (side * 5.6, y, tie), (side * (lo + 0.4), y, top(side * lo) - 0.2), 0.7)
        bar("brace", (side * 5.6, y, tie), (side * 10.6, y, top(side * 10.6) + 0.2), 0.7)
        bar("brace", (side * 10.6, y, 1.0), (side * hi, y, tie), 0.7)
    # Along the ridge.
    xs = sorted((-side, side * FRAME_DEEP))
    x = side * 0.7
    if y0 < -20.0:                          # the front's piece: under the gateway
        cutters.append(mk.prism("hollow", [(-19.6, 0.8), (-16.4, 0.8), (-16.4, 5.6)], xs[0], xs[1], dark, axis="x"))
    else:
        ya, yb = y0 + lo, min(y1 - lo, y_far(0.0) - 0.8 - FAR_DEEP - 1.0)
        top = RIDGE - FRAME_WALL - 0.8
        shoulder = [(ya, front_z(1.5, ya) - 2.4), (-9.4, top)] if y0 < 0.0 else [(ya, top)]     # behind the gable front
        cutters.append(mk.prism("hollow", [(ya, 0.8), (yb, 0.8), (yb, top)] + shoulder[::-1], xs[0], xs[1], dark, axis="x"))
        n = max(2, round((yb - ya) / 5.5))
        bar("tie", (x, ya - 0.3, 9.0), (x, yb + 0.3, 9.0), 1.0)
        for i in range(n):
            ca, cb = ya + (yb - ya) * i / n, ya + (yb - ya) * (i + 1) / n
            if i:
                bar("post", (x, ca, 0.6), (x, ca, top + 0.2))
            za, zb = (top, 9.0) if i % 2 else (9.0, top)
            bar("brace", (x, ca, za), (x, cb, zb), 0.7)
    mk.boolean(parts[0], cutters, "DIFFERENCE")
    mesh = parts[0].data
    mesh.normals_split_custom_set([(0.0, 0.0, 0.0)] * len(mesh.loops))
    return parts + members


def numbers(m, damaged):
    """The numbers as decals on the roof (the right slope's a shade darker, as the sprites paint its light)."""
    obj = ak.decal("numbers", NUMBERS, lambda x, y: roof_z(x) + MID_UP, LIFT, m["number"])
    mk.paint(obj, lambda c, n: m["number_r"] if c.x > 0.0 else None)
    return obj


def deform(objects, damaged):
    """The damaged roof: every part's points over the roof sunk with it."""
    if not damaged:
        return
    for obj in objects:
        mesh = obj.data
        for v in mesh.vertices:
            if v.co.y > y_near(v.co.x) + 0.5:
                v.co.z -= damage_at(v.co.x, v.co.y)
        mesh.update()


def burn(objects, m):
    """The damaged parts' faces painted where the roof is broken; the decals' faces there burnt off."""
    for obj in objects:
        if obj.name.startswith("numbers"):
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            gone = [f for f in bm.faces if damage_at(*f.calc_center_median()[:2]) > 0.05 or
                    soot_at(*f.calc_center_median()[:2])]
            bmesh.ops.delete(bm, geom=gone, context="FACES")
            bm.to_mesh(obj.data)
            bm.free()
            continue
        mk.paint(obj, lambda c, n: paint_damage(m, c))


def dense(objects, size):
    """Splits the faces of the objects reaching into the damage until no edge is much longer than size (they bend with
    the damaged roof)."""
    for obj in objects:
        if not any(soot_at(v.co.x, v.co.y) or damage_at(v.co.x, v.co.y) > 0 for v in obj.data.vertices) and \
                not any(soot_at(*p) for p in sample_along(obj)):
            continue
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        for _ in range(6):
            long = [e for e in bm.edges if e.calc_length() > size]
            if not long:
                break
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1, use_grid_fill=False)
            bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(obj.data)
        bm.free()


def sample_along(obj, step=0.5):
    """Points along an object's edges (whether a long part crosses the damage between its ends)."""
    out = []
    mesh = obj.data
    for e in mesh.edges:
        a, b = mesh.vertices[e.vertices[0]].co, mesh.vertices[e.vertices[1]].co
        n = max(1, int((b - a).length / step))
        out += [(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n) for i in range(n + 1)]
    return out


def build_whole(damaged):
    m = materials(damaged)
    solids = [body(m, damaged)] + trims(m, damaged) + front(m)
    decals = [numbers(m, damaged)]
    if damaged:
        dense(solids[1:] + decals, 0.7)
    deform(solids[1:] + decals, damaged)
    if damaged:
        burn(solids[1:] + decals, m)
    solids += walls(m, damaged)
    for o in solids:
        k.smooth(o, 60 if o.name.startswith(("gutter", "ridge_c", "vent")) else 30)
    bpy.context.view_layer.update()
    return m, solids, decals


# --- The sprites' own pixels -----------------------------------------------------------------------------------------------

def piece_mask(box, sheets, sprite):
    """A piece's own pixels: its sprite's pixels on the building (the roof, columns 6-41 down to its near edge, and the
    gable front, columns 7-40 down to row 65), the map's floor round it left out."""
    pix = k.sprite_mask(os.path.join(sheets, "enemy_S.png"), sprite)
    x0, y1 = box[0], box[3]
    rows = []
    for r in range(28):
        row = []
        for c in range(24):
            x, y = x0 + c + 0.5, y1 - r - 0.5
            roof = abs(x) < 18.0 and y >= y_near(x) - 0.01
            gable = abs(x) < WALL_X and y >= FOOT
            row.append(pix[r][c] and (roof or gable))
        rows.append(row)
    return rows


# --- Build -------------------------------------------------------------------------------------------------------------

def export_pieces(specs, damaged, options, out, results):
    m, solids, decals = build_whole(damaged)
    if "whole" in options:
        view = ak.copy_all(solids + decals, "_w")
        ak.shear_to_camera(view)
        ak.triangulate(view)
        mk.export(view, options["whole"] + ("hangar_damaged.glb" if damaged else "hangar.glb"))
        ak.remove(view)
    cap = m["char"] if damaged else m["side"]
    for name, sprite, box in specs:
        parts = ak.piece(solids, box, cap, decals)
        if not damaged:
            parts = open_frame(parts, box, m)
        ak.hide(solids + decals)
        centre = ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2)
        mask = piece_mask(box, options["check"], sprite) if "check" in options else None
        obj, score = ak.finish(name, parts, centre, out, options, mask, label="%s (S %d)" % (name, sprite))
        results.append((name, score))
        ak.remove([obj])
        ak.hide(solids + decals, False)
    ak.remove(solids + decals)


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    results = []
    for damaged, specs in ((False, PIECES), (True, DAMAGED)):
        chosen = [s for s in specs if not only or s[0] in only]
        if not chosen and not ("whole" in options and not only):
            continue
        k.reset()
        bpy.context.scene.view_settings.view_transform = "Standard"
        export_pieces(chosen, damaged, options, out, results)
    for name, score in results:
        if score is not None:
            print("overlap %-26s %.3f" % (name, score))


if __name__ == "__main__":
    build()
