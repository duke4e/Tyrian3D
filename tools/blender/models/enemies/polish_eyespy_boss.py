"""EYESPY's robot, two armoured halves on the top layer (sheet 9: the left half 1 3 above 39, the right one 5 7 above
45, 2x2 each; 48 x 56 pictures without their lower right / lower left quarter); polished (2026-10-22, round 36), rebuilt
from machined solids (2026-10-23, round 38: round 36's was one heightfield a half painted from the sprites' pixels, its
arms shapeless blobs). It replaced wave2_e_parts.py's robot.

Where the level puts them (EYESPY t4500, event 7, the top layer; episode 4's enemies 351-356): the left half 351 (1) at
(64, -56), 352 (3) at (88, -56), 353 (39) at (64, -28), link 1; the right half 354 (5) at (240, -56), 355 (7) at (264,
-56), 356 (45) at (264, -28), link 2: far apart, each moving on its own. Armour 255; 353 and 356 (the arms) fire (tur
119, 120); one frame each, no damaged look, nothing launched. The right half is the left one's pixels mirrored a pixel
over, exactly (5 is 3 mirrored, 7 is 1, 45 is 39), so it is the left one's solids mirrored about x = 0.5; no other
sprite is their pixels mirrored, turned or in other ramps; no other enemy shows them; episode 6's EYESPY waves (DELI
RUIN, GLACIER) don't hold them. (The blue lens pods beside them on the sheet, 9 41 and 43, are polish_lens_pod.py's.)

As the sprites and their 4x upscales draw the left half (its picture's columns and rows; grey armour, ramp 0, lit from
the upper left): an arm hanging from a shoulder at the top right. The shoulder's axle (the roll) lies across the top
(columns 19-47 of rows 2-11), two bright bands round its outer end (columns 36-39 and 41-44); under it the shoulder
block (columns 25-46 of rows 11-28), its top lit, its front falling away, a dark pocket in its left part (columns 26-34
of rows 13-27) where the arm hinges; the upper arm a broad beam down to the left (columns 8-28 of rows 8-31) with a lit
band down it (columns 17-27); the elbow a rounded drum (columns 14-22 of rows 29-38); the forearm a fork hooked over
the gun's back end (columns 5-14 of rows 31-39: its legs either side of a dark gap); the gun's barrel down and out to a
blue lens (ramp 9, columns 3-10 of rows 46-50).

Built from machined solids (polish_sheet9_solids): the axle a turned part with two chrome bands and a domed end; the
block an armour plate with a flat top and its front chamfered down, the pocket a hole through it over a dark floor,
a chrome hinge pin across it; the upper arm (2026-12-22, see below) armour plates and domes on two rounded bodies;
the elbow a turned drum with a chrome cap; the fork a bent tube whose legs end on the gun's breech; the gun a turned
barrel with a chrome muzzle ring; the lens a turned glass dome glowing in its own blue. Materials by part
(palette indices of ramp 0 and the lens's ramp 9): the beam 0x06, the block and the cover plate 0x08, the joints
0x07, chrome 0x0b, the pocket's floor and the cuts 0x02, the barrel 0x05, the lens 0x9c (glowing 0.4). Heights: z 0
to 10.4 (the axle's bands; round 36's 10.9).

The upper arm, 2026-12-22 (the critic's marks: the two shoulder pieces 4.8, "flat", "raise the riveted plate into a
shoulder"): it was a bevelled plate 6 high with a cover plate 1 high on it. Now the sleeve (to 8.2), the arm coming out
from under its hem (to 6.2), the plump pad on its inner side and the shoulder's cap, into which the axle runs (to
8.4 and 10.2), each a body rounding down to its outline (ARM_MASSES), and a
lit roll where the arm leaves the sleeve (HEM). The other parts are as they were; all six pieces
exported again.

The upper arm again, the same day (the critic's second marks: the shoulder pieces 5, "three smooth blobs and a
sausage"): those bodies are only the dark core now, and armour lies on them. Two plates lap over each other on the
sleeve and two on the arm, each a pixel proud of the one below (PLATES). The pad and the shoulder's cap are plated
domes, turned and squashed to ellipses: a flat rim with bolts all round, a dark groove, a dome in two plates (DOMES,
plated_dome()). The roll is a hinge pin with grooves, its end caps with a sunk middle, on two lugs (HINGE, hinge()).
Greys by part, set by the game's board, where metal of 0x09-0x0a had come out as dark as the arm: the core 0x05, the
arm's plates 0x07, rims and caps 0x08, the sleeve's plates 0x0b, the domes 0x0c, both nearly without metal, pin and
bolts 0x0e; less gloss (roughness 0.38-0.52). The axle, block, elbow, fork and gun are as they were. All six pieces
exported again.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera (z 0: the top
layer's plane). Each half's origin is its picture's middle (column 24, row 28): column c's left edge is x = c - 24, row
r's top edge y = 28 - r; the pieces' origins (-12, 14), (12, 14), (-12, -14) on the left (1, 3, 39), (-12, 14),
(12, 14), (12, -14) on the right (5, 7, 45) (models.cfg origin).

models.cfg: the six model and sprite lines stay as they are (eyespy_l_shoulder ... origin; yaw=0).

Replaces round 36's version of this script (its heightfield, polish_sheet9_kit's Plate and Painter); wave2_e_parts.py's
robot is already gone.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each piece's outline as the
camera sees it against its sprite's pixels), --preview <prefix> (each half: top and 3/4 views; --pieces 1: each
piece), --only <name,...>.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_sheet9_solids as ss  # noqa: E402
from polish_ring_machine import Region, relief  # noqa: E402

LEFT, TOP = -24.0, 28.0
MIRROR = 0.5                       # the right half is the left one mirrored about x = MIRROR

# The axle: from, to (column, row), its axis's height; its profile (along it, radius); its chrome bands (from, to).
AXLE = ((21.2, 9.7), (46.9, 5.6), 5.7)
AXLE_PROFILE = [(0.0, 2.0), (0.8, 3.1), (2.4, 3.9), (5.0, 4.2), (14.0, 4.3), (22.6, 4.2), (23.9, 3.8), (24.9, 3.0),
                (25.5, 1.9), (25.75, 0.4)]
AXLE_BANDS = [(15.2, 17.2), (19.9, 21.9)]
BAND_R = 4.65
# The shoulder block: its outline, its top, where its front starts falling and how low it falls; the pocket; its pin.
BLOCK = [(25.8, 11.8), (44.6, 11.0), (45.0, 12.6), (44.6, 20.8), (40.4, 27.8), (31.6, 27.8), (26.4, 22.0),
         (25.6, 19.6)]
BLOCK_TOP, BLOCK_FRONT, BLOCK_LOW = 7.4, 20.0, 4.4   # its top; the row its front starts falling from, to this height
POCKET = [(27.0, 13.6), (33.4, 13.2), (34.0, 21.0), (28.4, 21.6)]
POCKET_FLOOR = 2.0
PIN = ((26.4, 17.4), (34.8, 17.2), 4.2, 1.8)          # from, to (column, row), height, radius
# The upper arm (2026-12-22, the second time): the bodies under the armour, each rounding down to its outline (outline;
# height at its edge; how much it rises, over how many pixels in): the sleeve from the shoulder down, the arm under it.
SLEEVE = [(20.4, 8.5), (27.4, 9.6), (27.2, 14.0), (26.2, 19.4), (21.0, 20.6), (12.2, 20.6), (11.6, 19.2), (14.4, 14.4),
          (16.6, 11.2)]
ARM = [(12.4, 17.6), (25.2, 17.6), (25.4, 24.0), (24.6, 27.8), (21.6, 29.4), (15.0, 29.8), (12.6, 31.0), (8.1, 30.4),
       (7.8, 26.0), (8.8, 22.0)]
SLEEVE_FORM, ARM_FORM = (1.6, 5.0, 6.0), (1.2, 4.4, 5.5)
# The armour plates on them, each lying over the one below it like a lame: (name, outline, the body it lies on, how high
# over it, its material). The upper plate of the sleeve laps over its lower one, a pixel proud of it, and so does the arm's.
PLATES = [
    ("lame_low", [(16.0, 13.6), (26.8, 14.0), (25.8, 18.1), (20.6, 18.5), (13.2, 18.1), (13.4, 17.2)], "sleeve", 0.9, "shell"),
    ("lame_top", [(20.2, 9.2), (24.0, 9.0), (27.2, 10.2), (27.0, 13.6), (25.6, 16.2), (20.4, 15.8), (15.2, 14.9),
                  (17.0, 11.6)], "sleeve", 1.9, "shell"),
    ("arm_low", [(9.0, 25.0), (20.6, 23.6), (20.6, 26.0), (18.0, 28.7), (12.6, 29.9), (9.0, 29.5)], "arm", 0.5, "beam"),
    ("arm_top", [(12.4, 21.3), (20.6, 21.2), (20.6, 25.2), (15.6, 25.4), (9.3, 26.4), (9.5, 23.8)], "arm", 1.4, "beam"),
]
PLATE_BEVEL = 0.35
# The pad on the arm's inner side and the shoulder's cap: plated domes, turned and then squashed to ellipses: (middle
# (column, row), half across, half along, how far its long axis leans right from straight up (degrees), the height of its
# rim's top, how high the dome stands over that, bolts on the rim, the first one's angle).
DOMES = [("pad", (21.2, 24.75), 3.75, 5.45, 27.0, 7.5, 2.0, 10, 9.0), ("cap", (24.3, 13.1), 3.5, 4.0, 10.0, 8.8, 1.5, 8, 22.0)]
RIM, GROOVE, CROWN = 0.77, 0.7, 0.42       # the rim's inside, the dome's foot and its crown plate's edge (shares out)
# The hinge pin where the arm leaves the sleeve (the sprite's lit line across row 19): from, to (column, row), its
# height, radius; its end caps (length, radius); the grooves round it (how far along, as shares).
HINGE = ((12.2, 19.6), (20.6, 19.4), 5.5, 1.0)
HINGE_CAPS = (1.1, 1.5)
HINGE_GROOVES = (0.32, 0.68)
BOLTS = [(18.6, 12.9), (17.0, 17.0), (21.4, 17.3), (10.6, 28.0), (15.6, 28.0), (12.0, 24.2), (16.6, 23.4)]
# The elbow drum: middle (column, row), radii, its top; the fork (a bent tube: column, row), its radius and height.
ELBOW = ((18.2, 33.9), (4.3, 5.1), 6.3)
FORK = [(12.6, 39.2), (13.2, 35.8), (12.6, 33.0), (10.4, 31.6), (7.8, 32.0), (6.2, 34.0), (5.9, 36.8), (6.8, 39.6)]
FORK_R, FORK_Z = 2.3, 4.0
# The gun: its barrel's back and muzzle (column, row), its axis's height; the trunnion pin through the fork's legs.
GUN = ((10.5, 37.8), (5.7, 48.8), 4.5)
CORNER = 1.2


def P(c, r):
    return (c + LEFT, TOP - r)


def P3(c, r, z):
    x, y = P(c, r)
    return Vector((x, y, z))


def materials():
    p = ss.pal
    return {
        "beam": p("espy_beam", 0x07, 0.25, 0.5), "plate": p("espy_plate", 0x08, 0.3, 0.34),
        "pad": p("espy_pad", 0x0c, 0.15, 0.5), "shell": p("espy_shell", 0x0b, 0.15, 0.52),
        "frame": p("espy_frame", 0x05, 0.35, 0.5), "rim": p("espy_rim", 0x08, 0.3, 0.45),
        "bright": p("espy_bright", 0x0e, 0.3, 0.38),
        "joint": p("espy_joint", 0x07, 0.4, 0.3), "chrome": p("espy_chrome", 0x0b, 0.55, 0.2),
        "dark": p("espy_dark", 0x02, 0.2, 0.6), "gun": p("espy_gun", 0x05, 0.45, 0.3),
        "lens": p("espy_lens", 0x9c, 0.0, 0.05, 0.4),
    }


def outline(points):
    return ss.round_corners([P(c, r) for c, r in points], CORNER)


def axle(m):
    (c0, r0), (c1, r1), z = AXLE
    a, b = P3(c0, r0, z), P3(c1, r1, z)
    out = [ss.lathe_between("espy_axle", AXLE_PROFILE, a, b, m["joint"], around=28, smooth=40.0)]
    for i, (t0, t1) in enumerate(AXLE_BANDS):
        prof = [(t0, 3.9), (t0 + 0.25, BAND_R), (t1 - 0.25, BAND_R), (t1, 3.9)]
        out.append(ss.lathe_between("espy_band%d" % i, prof, a, b, m["chrome"], around=28, smooth=40.0))
    return out


def block_top(x, y):
    yf = TOP - BLOCK_FRONT
    if y >= yf:
        return BLOCK_TOP
    yl = TOP - max(r for _, r in BLOCK)
    return BLOCK_TOP - (BLOCK_TOP - BLOCK_LOW) * min(1.0, (yf - y) / (yf - yl))


def block_normal(x, y):
    if y >= TOP - BLOCK_FRONT:
        return (0.0, 0.0, 1.0)
    slope = (BLOCK_TOP - BLOCK_LOW) / (max(r for _, r in BLOCK) - BLOCK_FRONT)   # dz/dy: it rises up the screen
    return tuple(Vector((0.0, -slope, 1.0)).normalized())


def block(m):
    """The shoulder block: an armour plate standing on the layer, its front chamfered down, the pocket a hole in it
    over a dark floor, the hinge pin across the pocket."""
    shape = outline(BLOCK)
    pocket = outline(POCKET)
    obj = ss.shell_plate("espy_block", shape, [pocket], lambda x, y: block_top(x, y) - 1.0, block_normal, 1.0, 0.9,
                         m["plate"], m["dark"], drop=20.0)
    floor = ss.shell_plate("espy_pocket_floor", ss.inset(pocket, -0.6), [], *ss.flat(POCKET_FLOOR - 1.0), 1.0, 0.4,
                           m["dark"], m["dark"], drop=20.0)
    (c0, r0), (c1, r1), z, rad = PIN
    prof = [(0.0, rad * 0.7), (0.3, rad), (abs(c1 - c0) - 0.3, rad), (abs(c1 - c0), rad * 0.7)]
    pin = ss.lathe_between("espy_pin", prof, P3(c0, r0, z), P3(c1, r1, z), m["chrome"], around=18, smooth=40.0)
    return [obj, floor, pin]


def swell(shape, form):
    """The height of a body that rounds down to its outline."""
    region = Region([shape])
    low, rise, run = form

    def height(x, y, d=None):
        if d is None:
            d = float(region.distance([(x, y)])[0])
        t = min(1.0, max(0.0, float(d) / run))
        return low + rise * math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2))
    return height


def plated_dome(name, middle, across, along, lean, rim_top, up, bolts, first, m):
    """A dome of armour in a raised rim: the rim flat with bevelled edges, a dark groove inside it, the dome rising out of
    that in two plates, its crown lying a third of a pixel proud over the lower one; bolts all round the rim."""
    foot = rim_top - 0.75

    def bulge(share):
        return foot + (up + 0.75) * math.sqrt(max(0.0, 1.0 - (share / (GROOVE + 0.02)) ** 2))
    shells = [("rim", [(1.0, 1.0), (1.0, rim_top - 0.4), (0.945, rim_top), (RIM + 0.02, rim_top), (RIM, rim_top - 0.12),
                       (RIM, foot)], m["rim"]),
              ("groove", [(RIM + 0.02, foot + 0.08), (GROOVE - 0.04, foot + 0.08)], m["dark"]),
              ("shell", [(GROOVE, foot - 0.1)] + [(q, bulge(q)) for q in (0.65, 0.55, CROWN - 0.03)], m["pad"]),
              ("crown", [(CROWN, bulge(CROWN) - 0.1), (CROWN, bulge(CROWN) + 0.22), (CROWN - 0.05, bulge(CROWN - 0.05) + 0.34)] +
               [(q, bulge(q) + 0.34) for q in (0.22, 0.001)], m["pad"])]
    x, y = P(*middle)
    turn = Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(math.radians(-lean), 4, "Z")
    out = []
    for key, prof, mat in shells:
        obj = mk.lathe("espy_%s_%s" % (name, key), prof, (0.0, 0.0), mat, segments=22, squash=(across, along))
        obj.data.transform(turn)
        k.recalc_normals(obj)
        out.append(k.smooth(obj, 38))
    share = (RIM + 0.96) / 2
    for i in range(bolts):
        a = math.radians(first + 360.0 * i / bolts)
        at = turn @ Vector((across * share * math.cos(a), along * share * math.sin(a), rim_top))
        out.append(ss.dome_on("espy_%s_bolt%d" % (name, i), tuple(at), (0.0, 0.0, 1.0), 0.36, 0.38, m["bright"],
                              segments=6, steps=2, sink=0.15))
    return out


def hinge(m):
    """The hinge pin across the arm: a turned pin with grooves, its end caps with a sunk middle, on two lugs."""
    (c0, r0), (c1, r1), z, rad = HINGE
    a, b = P3(c0, r0, z), P3(c1, r1, z)
    L = (b - a).length
    prof = [(0.0, rad)]
    for g in HINGE_GROOVES:
        prof += [(g * L - 0.32, rad), (g * L - 0.2, rad - 0.28), (g * L + 0.2, rad - 0.28), (g * L + 0.32, rad)]
    prof.append((L, rad))
    out = [ss.lathe_between("espy_hinge", prof, a, b, m["bright"], around=12, smooth=35.0)]
    long, wide = HINGE_CAPS
    way = (b - a).normalized()
    for i, (p, d) in enumerate(((a, -way), (b, way))):
        cap = [(-0.35, wide - 0.25), (-0.1, wide), (long - 0.3, wide), (long, wide - 0.3), (long + 0.02, 0.75), (long - 0.25, 0.65)]
        out.append(ss.lathe_between("espy_hinge_cap%d" % i, cap, p, p + d, m["rim"], around=12, smooth=35.0))
        x, y = (p + d * (long * 0.35))[:2]
        out.append(mk.box("espy_hinge_lug%d" % i, x - 0.8, x + 0.8, y - 1.25, y + 1.25, 0.5, z - 0.3, m["dark"]))
    return out


def upper_arm(m):
    """The upper arm: two rounded bodies in dark steel, armour plates lapping over one another on them (PLATES), the
    two plated domes (DOMES), the hinge pin, bolts."""
    bodies = {"sleeve": swell(outline(SLEEVE), SLEEVE_FORM), "arm": swell(outline(ARM), ARM_FORM)}
    out = [relief("espy_sleeve", [outline(SLEEVE)], bodies["sleeve"], {"top": m["frame"], "side": m["frame"]}, bottom=0.0,
                  spacing=1.6, smooth_angle=60.0),
           relief("espy_arm", [outline(ARM)], bodies["arm"], {"top": m["frame"], "side": m["frame"]}, bottom=0.0,
                  spacing=1.6, smooth_angle=60.0)]
    for name, shape, body, proud, key in PLATES:
        def height(x, y, d, body=bodies[body], proud=proud):
            return body(x, y) + proud - 0.4 * (1.0 - min(1.0, d / PLATE_BEVEL))
        out.append(relief("espy_" + name, [ss.round_corners([P(c, r) for c, r in shape], 0.45)], height,
                          {"top": m[key], "side": m["frame"]}, bottom=1.0, spacing=1.25, smooth_angle=38.0,
                          borders=[(lambda x, y, d: d, PLATE_BEVEL)]))
    bpy.context.view_layer.update()
    top = mk.surface(out)
    for i, (c, r) in enumerate(BOLTS):
        x, y = P(c, r)
        hit = top(x, y)
        p, n = hit if hit else (Vector((x, y, 2.0)), Vector((0.0, 0.0, 1.0)))
        out.append(ss.dome_on("espy_bolt%d" % i, tuple(p), tuple(n), 0.5, 0.4, m["bright"], segments=6, steps=2, sink=0.3))
    for dome in DOMES:
        out += plated_dome(*dome, m)
    return out + hinge(m)


def elbow(m):
    (c, r), (rx, ry), top = ELBOW
    x, y = P(c, r)
    prof = [(rx, 0.02), (rx, top - 1.0), (rx - 0.25, top - 0.35), (rx - 0.7, top), (0.001, top)]
    drum = mk.lathe("espy_elbow", prof, (x, y), m["joint"], segments=40, squash=(1.0, ry / rx))
    k.recalc_normals(drum)
    k.smooth(drum, 40)
    cap = ss.turned_on("espy_elbow_cap", (x, y, top), (0.0, 0.0, 1.0),
                       [(1.7, -0.3), (1.7, 0.35), (1.45, 0.6), (0.9, 0.78), (0.001, 0.82)], m["chrome"], segments=20)
    return [drum, cap]


def fork(m):
    pts = ss.chaikin_open([tuple(P3(c, r, FORK_Z)) for c, r in FORK], 2)
    return [ss.tube_along("espy_fork", pts, [FORK_R] * len(pts), m["joint"], around=16, squash=1.0)]


def gun(m):
    (c0, r0), (c1, r1), z = GUN
    a, b = P3(c0, r0, z), P3(c1, r1, z)
    L = (b - a).length
    breech = [(-0.6, 3.0), (-0.3, 4.1), (0.2, 4.4), (2.2, 4.4), (2.6, 3.8), (2.8, 3.4)]
    barrel = [(2.0, 3.9), (2.4, 4.0), (L - 3.4, 3.9), (L - 3.2, 3.6), (L - 1.0, 3.6), (L - 0.8, 3.2)]
    ring = [(L - 3.3, 3.8), (L - 3.1, 4.3), (L - 1.3, 4.3), (L - 1.05, 3.8)]
    lens = [(L - 1.2, 3.3), (L - 0.6, 3.28), (L + 0.2, 2.9), (L + 0.9, 2.2), (L + 1.5, 1.2), (L + 1.75, 0.01)]
    return [ss.lathe_between("espy_breech", breech, a, b, m["joint"], around=26, smooth=40.0),
            ss.lathe_between("espy_barrel", barrel, a, b, m["gun"], around=26, smooth=40.0),
            ss.lathe_between("espy_muzzle", ring, a, b, m["chrome"], around=26, smooth=40.0),
            ss.lathe_between("espy_lens", lens, a, b, m["lens"], around=26, smooth=70.0)]


def left_half(m):
    parts = axle(m) + block(m) + upper_arm(m) + elbow(m) + fork(m) + gun(m)
    return parts


HALVES = {"l": [("eyespy_l_shoulder", 1, (-24.0, 0.0, 0.0, 28.0), (-12.0, 14.0)),
                ("eyespy_l_dome", 3, (0.0, 24.0, 0.0, 28.0), (12.0, 14.0)),
                ("eyespy_l_arm", 39, (-24.0, 0.0, -28.0, 0.0), (-12.0, -14.0))],
          "r": [("eyespy_r_dome", 5, (-24.0, 0.0, 0.0, 28.0), (-12.0, 14.0)),
                ("eyespy_r_shoulder", 7, (0.0, 24.0, 0.0, 28.0), (12.0, 14.0)),
                ("eyespy_r_arm", 45, (0.0, 24.0, -28.0, 0.0), (12.0, -14.0))]}


def build():
    options = k.args()
    only = set(options["only"].split(",")) if "only" in options else None
    sheet = os.path.join(options["check"], "enemy_9.png") if "check" in options else None
    for side, pieces in HALVES.items():
        if only is not None and not any(name in only for name, *_ in pieces):
            continue
        k.reset()
        m = materials()
        parts = left_half(m)
        if side == "r":
            mirrored = [ss.mirror_copy(o, MIRROR, o.name + "_r") for o in parts]
            ss.remove(parts)
            parts = mirrored
        if "preview" in options:
            ss.whole_preview(options["preview"] + "eyespy_" + side, parts, (52, 60))
        ss.export_pieces(parts, [(n, s, box, o, None) for n, s, box, o in pieces], m["dark"], options, sheet)


if __name__ == "__main__":
    build()
