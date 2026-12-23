"""SURFACE's stepped pyramid on the sand (sheet 3 sprites 153 and 155 above 191 and 193, 2x2 each: one 48 x 56
picture; ground layer; enemies 208-211) and its golden capstone (sheet 3 sprite 3, 1x1; ground2 layer; enemies
225-227, frames 3 4 5 5 5 4 4 4 3 when it fires), polished (2026-10-19; they replace wave3_n_rocks.py's
pyramid_whole() and pyramid_cap(), bevelled boxes in flat shades). models.cfg: model pyramid_153 / pyramid_155 /
pyramid_191 / pyramid_193 / pyramid_cap ... origin (and pyramid_cap_4, pyramid_cap_5, frame models); sprite 3 153
pyramid_153 yaw=0 height=-4 (and 155, 191, 193), sprite 3 3 pyramid_cap yaw=0 height=-4, frame 3 4 pyramid_cap_4,
frame 3 5 pyramid_cap_5. (A glow option on the capstone shows nothing: the game draws a glow at its layer's height,
4 pixels up, inside the pyramid under the capstone, which stands CAP_BASE higher; its own emission is its glow.)
The levels place the four as a block (event 12, "4-part enemy": 208 (191) at (x, y), 209 (193) at
(x + 24, y), 210 (153) at (x, y - 28), 211 (155) at (x + 24, y - 28)) and the capstone on its top (event 10, on the
ground2 layer: x + 10, y - 33, every time: SURFACE's events 916 to 5704): its sprite's centre is the picture's pixel
(22, 9). Both layers are the ground enemies' (4 pixels up). None of these sprites is another sprite's pixels mirrored
or recoloured; the pyramid's sprites draw the capstone (3 3's pixels) on top, the capstone's enemy draws it again over
them (and can be shot away: the model leaves the platform bare for that).

As the sprites and their 4x upscales draw it (ramp 1's golden browns; the sand round it is the map's, ramp 10, left
out): four levels, symmetric about the picture's column 21 (x = -2.5 here), each smaller and higher than the one
under it: a broad base (columns 2-40, its front a tall dark face, rows 37-42), three tiers on it (their fronts dark
risers two rows tall, rows 31-32, 25-26 and 19-20, their treads four rows deep in front of them, lighter towards
their fronts' edges), the sides stepping in by three or four columns a level, lit on the left (1a-1d) and in a mid
shade on the right (15-17); the back stepping up the screen two rows a level (rows 11, 9, 7, 5: the levels' backs
seen over each other); on the top platform the capstone, a pyramid of gold (rows 2-15, columns 16-27), its left
face lit, its front in shadow, which brightens to a glow in its frames 4 and 5 (each two shades lighter).

Built as such a pyramid of golden stone, so that seen from above its levels lie where the sprites draw them and the
game's slanted camera sees its fronts: each level a block from below the sand to its top, its back upright (each
reaching further back than the one under it, as the sprites' backs step up), its front and sides battered (the
base's front a broad talus, the tiers' fronts steep risers), its top edges bevelled; courses of stone along the
risers (thin grooves) and joints across the treads; the faces painted as the sprites shade them (fronts dark, left
sides lit, right sides mid, treads mid, their front edges lit). The capstone a pyramidion of gold on a plinth,
standing on the top platform at CAP_BASE: its model's origin is its sprite's centre, so it stands where the
levels put it; a little emission in its own shades, more in its frame models (pyramid_cap_4, pyramid_cap_5).
The levels reach SKIRT below the sand (z = 0), so the pyramid stands on the terrain with height=-4 or without it
(the capstone with the same height option as the pyramid).

The pyramid is built whole and cut along the sprites' edges into the four pieces (polish_arch.py's cut(): the
pieces keep the whole's shading across the cuts), each moved so its sprite's centre is its origin.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up from the sand (z = 0); the
whole's origin is the corner where the four sprites meet: P(c, r) turns the picture's pixel edges (column c, row r)
into these coordinates (x = c - 24, y = 28 - r).

Replaces wave3_n_rocks.py's pyramid: remove PYRAMID_ORIGIN, CAP_CENTRE, CAP_BASE, TIERS, frustum(),
pyramid_whole(), pyramid_piece(), its n.pieced("pyramid", ...) registration and pyramid_cap() (with its
@n.model("pyramid_cap", ...) line); the rock arch stays.

Built of separate stones, 2026-12-22 (the model critic's round 2: the levels 5-6 of 10, "the treads flash white", "the
wall one plane"; the capstone 5, bare faces). The blocks above had dark strips laid on them for joints. Now each level is
a dark core with its stones on it (build_whole()): courses of blocks round its battered walls, each its own length,
standing out up to PROUD and a shade lighter or darker than the next (wall_stones()), and paving slabs over them that
reach OVERHANG out over the wall, a dark line under them (paving()); the stones' edges bevelled and lighter, an edge of
some chipped. The stone is matt now (roughness 0.88, no metal). The capstone is laid in five courses of gold bricks on
a dark core; up its ridges blocks long and short in turn stand out, the left front ridge's the brightest (the bright
steps the sprite draws there), a small flat stone on its tip. The plans of the levels, the silhouettes and the origins
are as they were. level(), courses(), joints() and materials() stay for polish_pyramid_wreck.py (its broken levels are
built from them). models.cfg: the capstone's glow option is gone (it showed nothing in play, only a round spot behind
the stone in the viewer). Its firing frames are one and two shades lighter and glow 0.5 and 0.8 at most, the pale faces
less (2, 4 shades, 0.6 and 1.0 before: seen in play, SURFACE frame 1080, the whole stone burnt white).

2026-12-23, the capstone (the critic of the views, 2D beside 3D: on DESERT's wrecked pyramid a brown-gold cap, lit on the
left and dark on the right, in 2D; in 3D "a pale steel-white pyramid that looks like a thing of its own"): its faces were
3 shades lighter than the sprite's, a quarter metal (which mirrors the pale sky) and glowed. It has the sprite's shades
now (left 0x19, front 0x14, right 0x16, the left front ridge 0x1b), is matt stone as the pyramid, and glows less; its firing
frames are 2 and 3 shades lighter, as the sprites are 2 and 4.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes of the
whole and of each piece against the pyramid's pixels in enemy_3.png, the capstone's against 3 3), --preview
<prefix>, --only <model,...>.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402
from polish_rock_column import Rand, chip  # noqa: E402
from polish_arch import cut  # noqa: E402  (polish_machine_kit.cut without its material indices shifted twice)

# The pieces: (name, sprite, the box it covers in the whole's coordinates (x0, x1, y0, y1)).
PIECES = [("pyramid_153", 153, (-24.0, 0.0, 0.0, 28.0)), ("pyramid_155", 155, (0.0, 24.0, 0.0, 28.0)),
          ("pyramid_191", 191, (-24.0, 0.0, -28.0, 0.0)), ("pyramid_193", 193, (0.0, 24.0, -28.0, 0.0))]
SPRITE_AT = {153: (0, 0), 155: (24, 0), 191: (0, 28), 193: (24, 28)}  # top left corners in the 48 x 56 picture


def P(c, r):
    """A pixel edge of the 48 x 56 picture (column c, row r) in the whole's coordinates."""
    return (c - 24.0, 28.0 - r)


AXIS_X = -2.5
SKIRT = -4.0
# The levels (pixel edges of the picture): the left side's foot and top, the right side's foot and top, the front's
# foot and top, the back (columns and rows), and the level's top height.
LEVELS = [
    (2, 3, 41, 40, 43, 37, 11, 4.6),
    (5, 6, 38, 37, 33, 31, 9, 7.8),
    (9, 10, 34, 33, 27, 25, 7, 11.0),
    (12, 13, 31, 30, 21, 19, 3.2, 14.2),
]
BEVEL = 0.32                           # the levels' top edges
CORNER = 0.35                          # their corners' radius (seen from above)
COURSE = 1.6                           # the stone courses along the risers: their height
JOINT = 4.0                            # the joints across the treads: how far apart

# The capstone (its own model): its sprite's centre in the whole, where its pyramidion stands (relative to that), its
# plinth (half-width, height) and its pyramidion (half-width at its foot, height).
CAP_CENTRE = P(22, 9)
CAP_AT = (AXIS_X - CAP_CENTRE[0], P(0, 9.3)[1] - CAP_CENTRE[1])
CAP_BASE = LEVELS[-1][7]
CAP_PLINTH = (6.1, 0.6)
CAP_BODY = (5.6, 9.0)
CAP_TIP = 0.72                         # its gilded tip: above this share of its height
# The capstone's frames: (model, sprite, how many shades lighter, emission strength).
CAP_FRAMES = [("pyramid_cap", 3, 0, 0.25), ("pyramid_cap_4", 4, 2, 0.4), ("pyramid_cap_5", 5, 3, 0.6)]


def materials():
    """The wreck's (polish_pyramid_wreck.py): matt as the live stones are (2026-12-22; metal 0.2-0.5 before)."""
    def mat(name, index):
        return k.material(name, palette=index, metallic=0.0, roughness=0.88)
    return {
        "tread": mat("pyr_tread", 0x19),
        "edge": mat("pyr_edge", 0x1c),
        "south": mat("pyr_south", 0x16),
        "west": mat("pyr_west", 0x1c),
        "east": mat("pyr_east", 0x19),
        "north": mat("pyr_north", 0x17),
        "groove": mat("pyr_groove", 0x12),
        "seam": mat("pyr_seam", 0x12),
    }


def stone_materials():
    """The stones' browns by palette index, matt."""
    m = {i: k.material("pyr_stone", palette=i, metallic=0.0, roughness=0.88) for i in range(0x13, 0x1f)}
    m["groove"] = k.material("pyr_groove", palette=0x11, metallic=0.0, roughness=0.9)
    m["seam"] = k.material("pyr_seam", palette=0x14, metallic=0.0, roughness=0.9)
    return m


# --- Helpers ------------------------------------------------------------------------------------------------------

def rrect(x0, x1, y0, y1, r, z, steps=3):
    """A rectangle with rounded corners at height z, counter-clockwise; every corner steps + 1 points."""
    out = []
    for (ox, oy, a0) in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)):
        for i in range(steps + 1):
            a = math.radians(a0 + 90 * i / steps)
            out.append(Vector((ox + r * math.cos(a), oy + r * math.sin(a), z)))
    return out


def level_plan(spec):
    """A level's plan at its foot and at its top: (x0, x1, y0, y1) each."""
    wf, wt, ef, et, ff, ft, back, _ = spec
    yb = P(0, back)[1]
    foot = (P(wf, 0)[0], P(ef, 0)[0], P(0, ff)[1], yb)
    top = (P(wt, 0)[0], P(et, 0)[0], P(0, ft)[1], yb)
    return foot, top


def classify(n, c, z_top):
    """Which of a level's faces a face is: its tread, the bevel along its top edges, or a side by its direction."""
    if n.z > 0.97:
        return "tread"
    if c.z > z_top - BEVEL - 0.03 and n.z > 0.3:
        return "edge"
    if abs(n.y) >= abs(n.x):
        return "south" if n.y < 0 else "north"
    return "west" if n.x < 0 else "east"


# --- The pyramid --------------------------------------------------------------------------------------------------

def level(i, spec, z0, m):
    """A level: a block from below the sand, upright under the level below's top, battered from there to its own
    top, its top edges bevelled."""
    foot, top = level_plan(spec)
    z1 = spec[7]
    rings = [rrect(*foot, CORNER, SKIRT), rrect(*foot, CORNER, z0)]
    steps = 4
    for s in range(1, steps + 1):  # the batter
        f = s / steps
        plan = [a + (b - a) * f for a, b in zip(foot, top)]
        rings.append(rrect(*plan, CORNER, z0 + (z1 - BEVEL - z0) * f))
    for a in (30, 60, 90):  # the bevel over the top edge
        t = math.radians(a)
        inset = BEVEL * (1 - math.cos(t))
        x0, x1, y0, y1 = top
        rings.append(rrect(x0 + inset, x1 - inset, y0 + inset, y1 - inset, max(CORNER - inset, 0.05),
                           z1 - BEVEL + BEVEL * math.sin(t)))
    x0, x1, y0, y1 = top
    obj = k.loft(f"level{i}", rings, m["tread"], start_point=((foot[0] + foot[1]) / 2, (foot[2] + foot[3]) / 2, SKIRT),
                 end_point=((x0 + x1) / 2, (y0 + y1) / 2, z1))
    k.smooth(obj, 35)
    mk.paint(obj, lambda c, n: m[classify(n, c, z1)])
    return obj


def courses(i, spec, z0, m):
    """The masonry of a level's front: grooves along it (courses of stone, about COURSE high) and joints between the
    blocks (staggered course by course): dark strips just proud of the face."""
    foot, top = level_plan(spec)
    z1 = spec[7]
    dy, dz = top[2] - foot[2], z1 - BEVEL - z0
    n = Vector((0.0, -dz, dy)).normalized()      # out of the face
    up = Vector((0.0, dy, dz)).normalized()      # up the face

    def at(x, f, lift=0.03):
        """The point on the front at x and at the share f of its height."""
        return Vector((x, foot[2] + dy * f, z0 + dz * f)) + n * lift

    def side(f):
        return foot[0] + (top[0] - foot[0]) * f + CORNER + 0.1, foot[1] + (top[1] - foot[1]) * f - CORNER - 0.1
    count = max(1, round(dz / COURSE))
    verts, faces = [], []

    def strip(p0, p1, across):
        base = len(verts)
        verts.extend([p0 - across, p1 - across, p1 + across, p0 + across])
        faces.append((base, base + 1, base + 2, base + 3))
    for j in range(1, count):  # the courses
        f = j / count
        x0, x1 = side(f)
        strip(at(x0, f), at(x1, f), up * 0.08)
    for j in range(count):  # the joints, staggered
        fa, fb = j / count + 0.04, (j + 1) / count - 0.04
        x0, x1 = side(fb)
        x = AXIS_X + (JOINT * 0.75 if j % 2 else 0.0)
        xs = []
        while x - JOINT * 1.5 > x0:
            x -= JOINT * 1.5
        while x < x1 - 0.4:
            if x > x0 + 0.4:
                xs.append(x)
            x += JOINT * 1.5
        for x in xs:
            strip(at(x, fa), at(x, fb), Vector((0.07, 0.0, 0.0)))
    obj = k.mesh_object(f"masonry{i}", verts, faces, m["groove"])
    for poly in obj.data.polygons:
        if poly.normal.dot(n) < 0:
            poly.flip()
    obj.data.update()
    return obj


def joints(i, spec, next_spec, m):
    """Joints across a level's tread between its front edge and the next level's front foot: short dark lines
    running back from the front edge every JOINT pixels."""
    foot, top = level_plan(spec)
    z1 = spec[7]
    y_front = top[2] + BEVEL
    y_back = level_plan(next_spec)[0][2] - 0.2 if next_spec else top[2] + 4.0
    made = []
    x = AXIS_X - JOINT * 0.5
    xs = []
    while x > top[0] + 1.0:
        xs.append(x)
        x -= JOINT
    x = AXIS_X + JOINT * 0.5
    while x < top[1] - 1.0:
        xs.append(x)
        x += JOINT
    for j, x in enumerate(xs):
        made.append(k.mesh_object(f"joint{i}_{j}", [(x - 0.08, y_front, z1 + 0.02), (x + 0.08, y_front, z1 + 0.02),
                                                    (x + 0.08, y_back, z1 + 0.02), (x - 0.08, y_back, z1 + 0.02)],
                                  [(0, 1, 2, 3)], m["groove"]))
    return made


# --- The pyramid of separate stones (2026-12-22) --------------------------------------------------------------------
# Every level is a dark core (CORE_IN inside its faces) with its stones laid on it: courses of blocks round its walls
# (wall_stones), each block BLOCKS long, up to PROUD out of the wall, and paving slabs over them, SLAB thick, their
# edges standing OVERHANG out over the wall with a dark line under them (paving).
CORE_IN, SLAB, SHADOW, OVERHANG, PROUD = 0.35, 0.8, 0.28, 0.45, 0.42
BLOCKS = (2.6, 4.6)
WALL_IN = 0.55              # how far behind the levels' top edges their walls end (the slabs reach over them)


def frustum(name, foot, top, z0, z1, mat):
    """A block between two level rectangles (x0, x1, y0, y1)."""
    verts = [(x, y, z) for (x0, x1, y0, y1), z in ((foot, z0), (top, z1))
             for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]
    return k.mesh_object(name, verts, faces, mat)


def grown(plan, d):
    x0, x1, y0, y1 = plan
    return x0 - d, x1 + d, y0 - d, y1 + d


def lengths(a, b, rng, shift):
    """Where the stones of a row between a and b end: lengths from BLOCKS, the first shortened by shift."""
    out, x = [a], a + rng.uniform(*BLOCKS) * shift
    while x < b - BLOCKS[0] * 0.6:
        out.append(x)
        x += rng.uniform(*BLOCKS)
    return out + [b]


def stone(name, corners, shade, m, rng, width=0.14, edge=2, broken=0.22):
    """A stone of 8 corners (the lower four, the upper four, each round the same way), its edges bevelled, painted the
    shade, its bevels edge shades lighter, an edge of a share (broken) of them chipped."""
    obj = k.mesh_object(name, corners, [(3, 2, 1, 0), (4, 5, 6, 7)] +
                        [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], m[shade])
    k.recalc_normals(obj)
    if rng.random() < broken:
        chip(obj, Rand(rng.randrange(1 << 20)), 1, depth=(0.2, 0.42))
    flat = [f.normal.copy() for f in obj.data.polygons]
    mk.bevel(obj, width, 1, 35)
    light = m[min(shade + edge, 0x1e)]
    mk.paint(obj, lambda c, n: light if n.z > 0.05 and max(n.dot(f) for f in flat) < 0.985 else None)
    return obj


def wall_stones(name, foot, top, z0, z1, count, shades, m, rng, sides="swe", gap=0.12, proud=PROUD, block=None,
                broken=0.22):
    """Courses of stones round a battered wall: foot and top its plans, shades {side: the shade of its stones}."""
    out = []

    def edge(side, f):
        x0, x1, y0, y1 = (a + (b - a) * f for a, b in zip(foot, top))
        return {"s": (x0, x1, y0), "n": (x0, x1, y1), "w": (y0, y1, x0), "e": (y0, y1, x1)}[side]
    for side in sides:
        sign = -1.0 if side in "sw" else 1.0
        for j in range(count):
            fa, fb = j / count, (j + 1) / count
            za, zb = z0 + (z1 - z0) * fa + (gap / 2 if j else 0.0), z0 + (z1 - z0) * fb - gap / 2
            a0, b0, d0 = edge(side, fa)
            a1, b1, d1 = edge(side, fb)
            cuts = lengths(a0, b0, rng, 0.55 if j % 2 else 1.0) if block is None else block(a0, b0, j)
            for i, (p, q) in enumerate(zip(cuts, cuts[1:])):
                lift = rng.uniform(0.0, proud)

                def pt(s, f_low, depth):
                    share = (s - a0) / max(b0 - a0, 1e-6)
                    along = s if f_low else a1 + (b1 - a1) * share
                    d = (d0 if f_low else d1) + sign * depth
                    return (along, d) if side in "sn" else (d, along)
                p_, q_ = p + (gap / 2 if i else 0.0), q - (gap / 2 if i < len(cuts) - 2 else 0.0)
                low = [pt(p_, True, lift), pt(q_, True, lift), pt(q_, True, -1.0), pt(p_, True, -1.0)]
                high = [pt(p_, False, lift), pt(q_, False, lift), pt(q_, False, -1.0), pt(p_, False, -1.0)]
                shade = shades[side] + rng.choice((-1, 0, 0, 1))
                out.append(stone("%s_%s%d_%d" % (name, side, j, i), [(x, y, za) for x, y in low] +
                                 [(x, y, zb) for x, y in high], shade, m, rng, broken=broken))
    return out


def paving(i, spec, next_spec, m, rng):
    """The slabs of a level's tread: a row along its front, a row up either side to its back, and on the top level the
    whole platform."""
    _, (x0, x1, y0, y1) = level_plan(spec)
    z1 = spec[7]
    out = []

    def slab(name, xa, xb, ya, yb_, shade):
        t = z1 + rng.uniform(-0.1, 0.1)
        g = 0.07
        tilt = [rng.uniform(-0.07, 0.07) for _ in range(4)]
        pts = [(xa + g, ya + g), (xb - g, ya + g), (xb - g, yb_ - g), (xa + g, yb_ - g)]
        out.append(stone(name, [(x, y, z1 - SLAB) for x, y in pts] + [(x, y, t + d) for (x, y), d in zip(pts, tilt)],
                         shade, m, rng, width=0.2))

    def across(x):
        """The front slabs: lit at the left, darker to the right, as the sprites draw them."""
        f = (x - x0) / (x1 - x0)
        return (0x1a if f < 0.12 else 0x18 if f < 0.3 else 0x17) + rng.choice((-1, 0, 0, 1))
    xl, xr, yf = x0 - OVERHANG, x1 + OVERHANG, y0 - OVERHANG
    if next_spec is None:
        rows = [yf, yf + 4.4, yf + 8.6, yf + 12.4, y1 + 0.1]
        for r, (a, b) in enumerate(zip(rows, rows[1:])):
            xs = lengths(xl, xr, rng, 0.6 if r % 2 else 1.0)
            for j, (p, q) in enumerate(zip(xs, xs[1:])):
                shade = 0x1b if j == 0 else 0x18 if j == len(xs) - 2 else across((p + q) / 2) + (r > 0)
                slab("slab%d_%d_%d" % (i, r, j), p, q, a, b, shade)
        return out
    (nx0, nx1, ny0, _), _ = level_plan(next_spec)
    xs = lengths(xl, xr, rng, 0.8)
    for j, (p, q) in enumerate(zip(xs, xs[1:])):
        slab("slab%d_f%d" % (i, j), p, q, yf, ny0 + 0.4, across((p + q) / 2))
    for tag, a, b, shade in (("w", xl, nx0 + 0.4, 0x1b), ("e", nx1 - 0.4, xr, 0x18)):
        ys = lengths(ny0 + 0.4, y1, rng, 0.9)
        for j, (p, q) in enumerate(zip(ys, ys[1:])):
            slab("slab%d_%s%d" % (i, tag, j), a, b, p, q, shade + rng.choice((-1, 0, 1)))
    return out


def build_whole(m):
    z0 = 0.0
    for i, spec in enumerate(LEVELS):
        rng = random.Random(40 + i)
        foot, top = level_plan(spec)
        wall = grown(top, -WALL_IN)
        wall = wall[:3] + (top[3],)
        z1 = spec[7]
        low = SKIRT if i == 0 else z0 - 0.5
        inner = CORE_IN * (2.2 if i == 0 else 1.0)                  # (the base's front is a talus: deeper in)
        core_top = wall[0] + CORE_IN, wall[1] - CORE_IN, wall[2] + inner, wall[3] - 0.1
        core_foot = foot[0] + CORE_IN, foot[1] - CORE_IN, foot[2] + inner, foot[3] - 0.1
        zw = z1 - SLAB - SHADOW
        frustum("core%d" % i, core_foot, core_top, z0 - 0.01, zw, m["groove"])
        frustum("neck%d" % i, core_top, core_top, zw - 0.02, z1 - 0.3, m["groove"])
        frustum("footing%d" % i, core_foot, core_foot, low, z0, m["groove"])
        shades = {"s": 0x15 if i else 0x14, "w": 0x1a, "e": 0x17, "n": 0x16}
        frustum("back%d" % i, (foot[0], foot[1], foot[3] - 0.3, foot[3]), (wall[0], wall[1], wall[3] - 0.3, wall[3]),
                low, zw, m[0x16])
        if i == 0:
            wall_stones("sunk", foot, foot, SKIRT, 0.0, 1, shades, m, rng, sides="swe", proud=0.1)
        wall_stones("wall%d" % i, foot, wall, z0, z1 - SLAB - SHADOW, 3 if i == 0 else 2, shades, m, rng)
        paving(i, spec, LEVELS[i + 1] if i + 1 < len(LEVELS) else None, m, rng)
        z0 = z1
    whole = mk.meshes()
    for obj in whole:
        mk.apply(obj)
    bpy.context.view_layer.update()
    return whole


# --- The capstone -------------------------------------------------------------------------------------------------

def cap_materials(lighter, strength):
    glow = k.level_palette()

    def mat(name, index, metallic=0.0, roughness=0.8):
        own = strength * min(1.0, max(0.35, 1.0 - 0.09 * (index - 0x14)))     # (the pale faces less: they burnt white)
        index = min(index + lighter, 0x1f)
        return k.material(f"{name}_{index:x}", palette=index, metallic=metallic, roughness=roughness,
                          emission=glow[index], emission_strength=own)
    m = {i: mat("cap_gold", i) for i in range(0x12, 0x1d)}
    m.update(groove=mat("cap_groove", 0x11), plinth=mat("cap_plinth", 0x14), tip=mat("cap_tip", 0x1b))
    return m


CAP_COURSES = 5
CAP_FLAT = 0.86                        # the flat top of the pyramidion: at this share of its height


def capstone(m):
    """The capstone: a plinth and a pyramidion of gold laid in courses, a dark core under them; up its ridges blocks
    long and short in turn stand out of it, the left front one's brightest (the bright steps the sprite draws there),
    a small flat stone on top; at its sprite's centre's offset CAP_AT, standing on the platform (CAP_BASE)."""
    cx, cy = CAP_AT
    hw, ph = CAP_PLINTH
    bw, bh = CAP_BODY
    rng = random.Random(9)
    z = CAP_BASE + ph
    out = []

    def square(h):
        return cx - h, cx + h, cy - h, cy + h

    def half(f):
        return bw * (1.0 - f)
    box = [(cx + sx * hw, cy + sy * hw) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    out.append(stone("cap_plinth", [(x, y, CAP_BASE - 0.2) for x, y in box] + [(x, y, z) for x, y in box], 0x15, m,
                     random.Random(3), width=0.18))
    out.append(frustum("cap_core", square(half(0.0) - 0.25), square(half(CAP_FLAT) - 0.1), z - 0.05, z + bh * CAP_FLAT,
                       m["groove"]))

    def bricks(a, b, j):
        n = max(1, round((b - a) / 2.9))
        edges = [a + (b - a) * (q + (0.0 if j % 2 or q in (0, n) else 0.36)) / n for q in range(n + 1)]
        return edges
    out += wall_stones("cap", square(half(0.0)), square(half(CAP_FLAT)), z, z + bh * CAP_FLAT, CAP_COURSES,
                       {"w": 0x19, "s": 0x14, "e": 0x16, "n": 0x14}, m, rng, sides="swen", proud=0.16, block=bricks,
                       broken=0.0)
    for sx, sy, shade in ((-1, -1, 0x1b), (1, -1, 0x16), (-1, 1, 0x19), (1, 1, 0x15)):
        for j in range(CAP_COURSES):
            fa, fb = CAP_FLAT * j / CAP_COURSES, CAP_FLAT * (j + 1) / CAP_COURSES
            size = min(1.9 if j % 2 == 0 else 1.25, half(fa))
            corners = []
            for f, zz in ((fa, z + bh * fa + 0.05), (fb, z + bh * fb - 0.07)):
                h = half(f) + 0.3
                xs, ys = sorted((sx * h, sx * (h - size))), sorted((sy * h, sy * (h - size)))
                corners += [(cx + x, cy + y, zz) for x, y in ((xs[0], ys[0]), (xs[1], ys[0]), (xs[1], ys[1]), (xs[0], ys[1]))]
            out.append(stone("cap_ridge%d%d_%d" % (sx > 0, sy > 0, j), corners, shade, m, random.Random(90 + j), 0.12, 1, 0.0))
    h0, h1 = half(CAP_FLAT) + 0.35, half(CAP_FLAT) - 0.05
    tip = frustum("cap_top", square(h0), square(h1), z + bh * CAP_FLAT - 0.05, z + bh, m["tip"])
    mk.bevel(tip, 0.15, 1, 30)
    out.append(tip)
    return out


# --- Checks and build ---------------------------------------------------------------------------------------------

def pyramid_mask(sheet):
    """The pyramid's pixels: those not in the sand's ramp (10)."""
    import sys as _sys
    _sys.path.insert(0, os.path.join(HERE, "..", ".."))
    from sprite_profile import sprite_indices
    mask = [[False] * 48 for _ in range(56)]
    for sprite, (c0, r0) in SPRITE_AT.items():
        g = sprite_indices(sheet, sprite)
        for r in range(28):
            for c in range(24):
                v = g[r][c]
                mask[r0 + r][c0 + c] = v is not None and v >> 4 != 10
    return mask


def build():
    options = k.args()
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    sheet = os.path.join(options["check"], "enemy_3.png") if "check" in options else None
    k.reset()
    m = stone_materials()
    whole = build_whole(m)
    print("whole pyramid: %d triangles, %d objects" % (mk.triangles(whole), len(whole)))
    bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
    if sheet:
        mk.compare("whole (3 153 + 155 above 191 + 193)", mk.coverage(whole, 48, 56), pyramid_mask(sheet))
    if "preview" in options:
        # The whole with its capstone in place.
        before = set(mk.meshes())
        stone = capstone(cap_materials(0, CAP_FRAMES[0][3]))
        for obj in stone:
            mk.apply(obj)
            obj.data.transform(Matrix.Translation((CAP_CENTRE[0], CAP_CENTRE[1], 0.0)))
        mk.preview(options["preview"] + "pyramid_whole", whole + stone, size=(48, 56), scale=8, distance=1.8)
        for obj in stone:
            bpy.data.objects.remove(obj)
    mask = pyramid_mask(sheet) if sheet else None
    for name, sprite, box in PIECES:
        if only and name not in only:
            continue
        pieces = [p for p in (cut(src, box, m["seam"]) for src in whole) if p is not None]
        mk.transform(pieces, Matrix.Translation((-(box[0] + box[1]) / 2, -(box[2] + box[3]) / 2, 0)))
        bpy.context.view_layer.update()
        for src in whole:
            src.hide_render = True
        if mask:
            c0, r0 = SPRITE_AT[sprite]
            mk.compare("%s (3 %d)" % (name, sprite), mk.coverage(pieces, 24, 28),
                       [row[c0:c0 + 24] for row in mask[r0:r0 + 28]])
        mk.report(name, pieces, os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, pieces)
        for obj in pieces:
            bpy.data.objects.remove(obj)
        for src in whole:
            src.hide_render = False
    # The capstone and its frames.
    for name, sprite, lighter, strength in CAP_FRAMES:
        if only and name not in only:
            continue
        k.reset()
        parts = capstone(cap_materials(lighter, strength))
        for obj in parts:
            mk.apply(obj)
        bpy.context.view_layer.update()
        bpy.context.scene.view_settings.view_transform = "Standard"
        if sheet:
            sys.path.insert(0, os.path.join(HERE, "..", ".."))
            mk.compare("%s (3 %d)" % (name, sprite), mk.coverage(parts, 12, 14), k.sprite_mask(sheet, sprite, False))
        mk.report(name, parts, os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, parts, size=(12, 14), scale=24)


if __name__ == "__main__":
    build()
