"""MINERS's dark red rock spire (sheet L sprites 231 beside 233, 2x2 each: one 48 x 28 picture; enemies 1148 and 1149 of
episode 5, ground layer, armour 0: they stay; not animated), polished (2026-10-21; it replaces wave3_z_rock.py's spire,
a cone of hex cells standing upright under the drawn point, a heightfield painted by the sprite's shades). models.cfg:
model red_spire_l / red_spire_r enemies/red_spire_*.glb origin (unchanged); sprite l 231 red_spire_l yaw=0 height=-4,
sprite l 233 red_spire_r yaw=0 height=-4.

The two sprites are NOT mirror images of each other (231 is the spike's left part, its foot 12 pixels wide and dark;
233 its right part, 10 pixels, lit, with lumps on its edge), nor any other sprite's pixels mirrored, turned or in other
ramps. MINERS always puts them together as one object: its ground events (28 pairs, t1028 to t3212) create 1148 (231)
at x and 1149 (233) at x + 24 at the same time and height (y -29), so the rock is built whole and cut at their edge.

As the sprites and their 4x upscales draw it (columns and rows of the 48 x 28 picture; ramp 7's dark reds, 0x70-0x77,
speckled with 0xf6): a pinnacle of rock rising from a broad foot along the picture's bottom edge (columns 12-33 of row
27) to a blunt point at the top (columns 21-23 of row 0), seen from the front and above; its left flank smooth, sloping
straight, in shade (0x70-0x73); its right flank lit (0x74-0x77), lumpy: a rounded lump bulging out at rows 9-16 (to
column 31), a second at rows 17-22 (to column 32), the foot's lit shoulder below a darker ledge (rows 21-22); dark creases
between the lumps, a darker hollow low on the left (columns 15-21 of rows 18-21).

What stands under it (the map): MINERS's tiles 468 469, always under the pair, paint the spire's lower half lying on the
sand: angular slabs of hex rock, bright red, dark brown gaps between them (polish_red_mound.py tells of the same tiles).
The map draws those; the model is the sprites' part alone and is made of the same slabs, so the two read as one rock.

Built as a horn of rock leaning back, round all about: a dark core (CORE_OUT under the surface; it shows in the gaps)
clad with facetted slabs, the cells of points shaken out of slanting rows (ROWS, seeds(), cell()): five to seven
sided, uneven, each as wide at its top as at its middle (STEP), so that the next one stands a ledge further in; convex
solids with chamfered edges, higher where the sprite draws its lumps (LUMPS); stones 3 pixels across are sunk into the
flanks (KNOBS), a pointed cap stone at the top, a sunken dark slab where the sprites have their darkest pixels
(HOLLOWS), and small brown ore crystals at their speckles (GLINTS, 0xf9 and 0xf7: the sprite's 0xf6 lighter, as the
game's light darkens it; hardly glowing). Each slab has the sprite's shade under it (KEEP of the broad shading, the
game's sun does the rest), its chamfers to the sun a shade lighter, those away darker, glowing a little (GLOW) as the
game's light darkens reds. The whole is cut at x = 0 into the two pieces, the cuts closed.

Where it stands: drawn at their origin (models.cfg origin), height=-4 sets the pieces on the terrain (as the other
polished ground models do: the rock arch, the window block; the game keeps two pieces side by side moving alike at one
height, the terrain's under their middle). The foot reaches SKIRT under the ground.

Coordinates: 1 unit = 1 game pixel; +X right, +Y up the screen, +Z up from the ground (z = 0); the whole's origin is
the middle of the picture (the point where the two sprites meet, half way down): column c is x = c + 0.5 - 24, row r is
y = 13.5 - r. The pieces' centres: 231 (-12, 0), 233 (12, 0).

Replaces wave3_z_rock.py's spire: remove SPIRE = kit.frame("SPIRE", 48, (24, 14)), its section ("# --- L 231 233: the
spire": SPIRE_AXIS, SPIRE_FOOT, SPIRE_HEIGHT, spire_lobes(), spire_whole() and the kit.pieced("red_spire", ...) line)
and the red_spire paragraph of its docstring; and wave3_z_art.py's SPIRE (only that section reads it). rock_shade(),
hex_rock() and halves() stay (the mounds use them); wave3_ap_miners.py (kit.load) and wave3_at_misc.py (quiet_import)
load wave3_z_rock for the tan dome creature only.

2026-12-22, the model critic's marks. Round 2 (5.1, "broken": a half cone with a flat upright back): the heightfield
became a horn leaning back, round all about. Round 3 (5, "bare": a smooth spike with blurred blotches): in play the
smooth horn stood on the map's painted slabs with a hard seam; it was a signed distance field painted by the sprite's
shades, and is built of slabs now, as above. The slabs of the foot reach up to 0.8 pixels over the seam, unevenly.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the whole's and each piece's
silhouettes against enemy_L.png), --only <name,...>.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402

# The picture (231's columns 0-23, 233's 24-47): each pixel its shade of ramp 7 (palette index 0x70 + digit), b the
# brown speckles (0xf6), d the darkest browns (0x42), '.' none (the lone pixel of 233 at its far right corner, 47 of row
# 27, is the ground's and left out).
ART = """
.....................011........................
....................01440.......................
....................0345b0......................
....................03545b0.....................
...................033b6750.....................
...................035456740....................
...................024545540....................
..................0145554b30....................
..................1346656740....................
.................012b56556730...................
.................0123b655b630...................
.................0122b454b4430..................
.................01122343457540.................
.................122334642b66540................
................0122346543457540................
................0122b555643b5530................
................0122245664235b0.................
................112233545442b320................
...............0110233b4545655420...............
...............111dd23b4466776540...............
..............01221d12b3466777650...............
..............0122222132446655430...............
..............122333332234444430................
.............01233443b3b346655440...............
.............12223454443466775540...............
.............1122b446b4b3465775530..............
............0112234445453465576540..............
............1d11233455453345566543..............
"""

PIECES = [("red_spire_l", 231, (-24.0, 0.0, -14.0, 14.0), (-12.0, 0.0)),
          ("red_spire_r", 233, (0.0, 24.0, -14.0, 14.0), (12.0, 0.0))]

# The form: the point's height, the ground's edge, how far it reaches under the ground; the ridge's rise along the
# picture (a share of it rising fast at the foot, the rest steadily to the point).
ZT = 16.0
FOOT = 0.5
SKIRT = 1.0
FOOT_RISE = (0.18, 0.14)
# At its outline the horn stands this share of the crest's height over the ground (from y0 on to y1 up the picture; at
# the foot it stands on the ground), its underside this share of its upper half's bulge below that.
WAIST, WAIST_FROM, UNDER = 0.56, (-11.0, 6.0), 0.95
# The rows of slabs (their middles, rows of the picture from the foot), how far a row slants across the horn (every
# second one the other way), the slabs' size, how much of the width at its middle a slab keeps to its ends (a ledge
# at its top), the gaps, the chamfers, how deep the core lies, the row where the cap stone begins.
ROWS = [25.6, 21.0, 16.4, 12.2, 8.6, 5.4]
SLANT = 1.1
SEED = 5
SLAB = 4.7
STEP = 0.75
GAP, CHAMFER = 0.15, 0.55
CORE_OUT = -1.0
TOP_ROW = 4.0
# Where the slabs stand higher (x, y, radius across, radius up the screen, height).
LUMPS = [(4.6, 0.6, 2.8, 3.3, 1.1), (5.7, -5.5, 3.0, 2.8, 1.1), (6.3, -11.2, 3.4, 2.4, 0.8), (1.9, 7.2, 2.0, 2.6, 0.5)]
# The loose stones (column, row, radius), the crystals (column, row: the sprite's speckles), the hollows (column, row).
KNOBS = [(29.6, 13.6, 1.75), (31.0, 19.4, 1.7), (31.4, 25.0, 1.6), (26.6, 6.6, 1.3), (17.0, 13.4, 1.4),
         (14.8, 22.6, 1.6)]
GLINTS = [(25.5, 2.6), (22.9, 4.6), (25.5, 7.2), (20.4, 9.4), (25.9, 10.8), (26.3, 13.3), (28.9, 16.4), (20.3, 15.2),
          (22.4, 19.4), (17.6, 25.4), (23.6, 23.8), (21.4, 25.8)]
HOLLOWS = [(18.2, 19.8)]
LIGHT = Vector((-0.55, 0.45, 0.7)).normalized()
# The colours: the slabs' middle shade, the share of the sprite's broad shading kept, how much they and the crystals
# glow.
MID, KEEP, GLOW, ORE_GLOW = 5.7, 0.9, 0.42, 0.5


# --- The picture ------------------------------------------------------------------------------------------------------

def art():
    rows = ART.strip("\n").split("\n")
    shade = np.full((len(rows), 48), np.nan)
    speckle = np.zeros((len(rows), 48), bool)
    darkest = np.zeros((len(rows), 48), bool)
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch == ".":
                continue
            if ch == "b":
                shade[r, c], speckle[r, c] = 3.0, True
            elif ch == "d":
                shade[r, c], darkest[r, c] = 1.0, True
            else:
                shade[r, c] = int(ch)
    return shade, speckle, darkest


def extents(mask):
    """The outline's left and right edges at each row's middle (x), a little smoothed: (ys ascending, lefts, rights)."""
    ys, lefts, rights = [], [], []
    for r in range(mask.shape[0]):
        cols = np.nonzero(mask[r])[0]
        ys.append(13.5 - r)
        lefts.append(cols[0] - 24.0)
        rights.append(cols[-1] + 1.0 - 24.0)
    ys, lefts, rights = (np.array(v[::-1]) for v in (ys, lefts, rights))
    kernel = np.array([0.25, 0.5, 0.25])
    lefts = np.convolve(np.pad(lefts, 1, mode="edge"), kernel, "valid")
    rights = np.convolve(np.pad(rights, 1, mode="edge"), kernel, "valid")
    return ys, lefts, rights


def px(c, r):
    return c - 24.0, 14.0 - r


class Horn:
    """The horn's surface: point(y, a, out) at y up the picture and the angle a round it (0 its right edge, 90 degrees
    its crest), out pixels off it; tier: (its slab's middle, twice) gives it the ledge's shape (None: the smooth
    horn)."""

    def __init__(self):
        self.shade, self.speckle, self.darkest = art()
        self.mask = ~np.isnan(self.shade)
        self.ys, self.lefts, self.rights = extents(self.mask)

    def section(self, y):
        xl, xr = np.interp(y, self.ys, self.lefts), np.interp(y, self.ys, self.rights)
        t = min(max((y + 14.0) / 28.0, 0.0), 1.0)
        fast, span = FOOT_RISE

        def ease(a, b, v):
            v = min(max((v - a) / (b - a), 0.0), 1.0)
            return v * v * (3 - 2 * v)
        crest = ZT * (fast * ease(0.0, span, t) + (1.0 - fast) * t)
        waist = FOOT + WAIST * crest * ease(WAIST_FROM[0], WAIST_FROM[1], y)
        up = max(crest + FOOT - waist, 0.8)
        down = UNDER * up if y > WAIST_FROM[0] + 1.5 else waist + SKIRT
        return (xl + xr) / 2.0, max((xr - xl) / 2.0, 0.7), waist, up, down

    def raw(self, y, a, tier):
        yy = y
        if tier is not None:
            low, high = tier
            yy = y + STEP * ((low + high) / 2 - y)
        _, w, waist, up, down = self.section(yy)
        c = self.section(y)[0]
        return Vector((c + w * math.cos(a), y, waist + (up if math.sin(a) >= 0 else down) * math.sin(a)))

    def point(self, y, a, out=0.0, tier=None):
        p = self.raw(y, a, tier)
        da = self.raw(y, a + 0.05, tier) - self.raw(y, a - 0.05, tier)
        dy = self.raw(y + 0.3, a, None) - self.raw(y - 0.3, a, None)
        n = da.cross(dy)
        n = -n if n.dot(Vector((math.cos(a), 0.0, math.sin(a)))) < 0 else n
        if n.length < 1e-6:
            n = Vector((math.cos(a), 0.0, math.sin(a)))
        return p + n.normalized() * out

    def angle(self, x, y):
        """The angle of the point the camera sees at x, y (the upper side)."""
        c, w = self.section(y)[:2]
        return math.acos(min(max((x - c) / w, -0.96), 0.96))

    def tone(self, x, y, reach=1.6):
        """The sprite's shade about a point of the picture (its broad shading kept in part)."""
        c0, r0 = x + 24.0 - 0.5, 13.5 - y
        total = weight = 0.0
        for r in range(28):
            for c in range(10, 38):
                if self.mask[r, c]:
                    q = math.exp(-((c - c0) ** 2 + (r - r0) ** 2) / (2 * reach * reach))
                    total, weight = total + q * self.shade[r, c], weight + q
        return MID + KEEP * ((total / weight if weight > 1e-9 else 3.0) - 4.3)


# --- The parts --------------------------------------------------------------------------------------------------------

def hull(name, points, mats, pick):
    """The convex solid of points, its nearly flat faces joined, each face painted by pick(centre, normal)."""
    bm = bmesh.new()
    for p in points:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    inside = {v for v in res["geom_interior"] + res["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
    bmesh.ops.delete(bm, geom=list(inside), context="VERTS")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.05)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(9.0), use_dissolve_boundaries=False, verts=bm.verts,
                             edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    keys = sorted(mats)
    for f in bm.faces:
        f.smooth = False
        f.material_index = keys.index(pick(f.calc_center_median(), f.normal))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for key in keys:
        mesh.materials.append(mats[key])
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def paint(base):
    """A stone's faces: its own shade on top, the facets to the sun lighter, those away from it darker."""
    def pick(_, n):
        d = n.dot(LIGHT)
        s = base + (1.0 if d > 0.86 else 0.3 if d > 0.6 else -0.6 if d > 0.2 else -1.7)
        return 0x70 + int(min(max(round(s), 2), 7))
    return pick


def core(horn, m):
    """The dark rock under the slabs."""
    rows = [27.9, 25.0, 22.0, 19.0, 16.0, 13.0, 10.0, 7.0, 4.5]
    rings = [[horn.point(14.0 - r, 2 * math.pi * j / 18, CORE_OUT) for j in range(18)] for r in rows]
    obj = k.loft("core", rings, m[0x42], cap_start=True, cap_end=True)
    k.recalc_normals(obj)
    k.smooth(obj, 40)
    return obj


def seeds(horn):
    """The slabs' middles (y, angle): rows up the horn, staggered, every one shaken; the hollows' own; none under the
    ground."""
    out = [(px(c, r)[1], horn.angle(*px(c, r)), True) for c, r in HOLLOWS]
    for t, row in enumerate(ROWS):
        rng = random.Random(907 * t + SEED)
        y = 14.0 - row
        n = 180
        angles = [2 * math.pi * i / n for i in range(n + 1)]
        along = [0.0]
        for a, b in zip(angles, angles[1:]):
            along.append(along[-1] + (horn.raw(y, b, None) - horn.raw(y, a, None)).length)
        count = max(4, int(round(along[-1] / (SLAB if t < 3 else SLAB * 0.88))))
        for i in range(count):
            q = (i + 0.5 * (t % 2) + rng.uniform(-0.27, 0.27)) / count % 1.0
            a = float(np.interp(q * along[-1], along, angles))
            yy = y + rng.uniform(-1.15, 1.15) + SLANT * math.cos(a) * (1 if t % 2 else -1)
            if yy < -8.5 and math.sin(a) < -0.25:
                continue
            at = horn.raw(yy, a, None)
            if any((at - horn.raw(o, b, None)).length < 1.9 for o, b, _ in out):
                continue
            out.append((yy, a, False))
    return out


def cell(horn, spots, i):
    """The slab about spot i: its corners (y, angle), the part of the horn's surface nearer to it than to the others."""
    y, a = spots[i][:2]
    low = -14.0 - 0.8 * (0.5 + 0.5 * math.sin(7.3 * i)) if math.sin(a) > -0.25 else -10.5
    poly = [(low, a - 1.5), (14.0 - TOP_ROW, a - 1.5), (14.0 - TOP_ROW, a + 1.5), (low, a + 1.5)]
    for j, (yj, aj, _) in enumerate(spots):
        if j == i:
            continue
        for turn in (-2 * math.pi, 0.0, 2 * math.pi):
            b = aj + turn
            if abs(b - a) > 3.1:
                continue
            am = (a + b) / 2
            size = (horn.raw((y + yj) / 2, am + 0.1, None) - horn.raw((y + yj) / 2, am - 0.1, None)).length / 0.2

            def side(q):
                return ((q[0] - y) ** 2 + ((q[1] - a) * size) ** 2) - ((q[0] - yj) ** 2 + ((q[1] - b) * size) ** 2)
            new = []
            for p, q in zip(poly, poly[1:] + poly[:1]):
                sp, sq = side(p), side(q)
                if sp <= 0:
                    new.append(p)
                if (sp <= 0) != (sq <= 0):
                    f = sp / (sp - sq)
                    new.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
            poly = new
            if len(poly) < 3:
                return []
    if y < -8.5:                                            # (nothing under the ground)
        poly = [(yy, min(max(aa, -0.3), math.pi + 0.3)) for yy, aa in poly]
    return poly


def slabs(horn, m):
    parts = []
    spots = seeds(horn)
    for i, (y, a, hollow) in enumerate(spots):
        poly = cell(horn, spots, i)
        if len(poly) < 3:
            continue
        rng = random.Random(53 * i + SEED)
        tier = (y, y)
        size = max((horn.raw(y, a + 0.1, None) - horn.raw(y, a - 0.1, None)).length / 0.2, 0.5)
        cy, ca = sum(q[0] for q in poly) / len(poly), sum(q[1] for q in poly) / len(poly)
        mid = horn.point(cy, ca)
        out = rng.uniform(-0.3, 0.45)
        if math.sin(ca) > -0.2:
            out += sum(h * math.exp(-((mid.x - x) / rx) ** 2 - ((mid.y - yy) / ry) ** 2) for x, yy, rx, ry, h in LUMPS)

        if hollow:
            out = -0.7

        def inset(q, by):
            """The corner q moved by pixels towards the slab's middle."""
            dy, da = cy - q[0], (ca - q[1]) * size
            f = min(by / max(math.hypot(dy, da), 1e-6), 0.6)
            return q[0] + dy * f, q[1] + da / size * f
        points = []
        chip = rng.uniform(0.75, 1.5)
        tilt = rng.uniform(-0.3, 0.3)
        for off, by in ((-1.7, GAP), (out - CHAMFER * chip, GAP), (out, GAP + CHAMFER * 1.25)):
            for q in poly:
                yy, aa = inset(q, by * 1.25)
                lift = 0.0 if off == -1.7 else 0.12 * (yy - cy) + tilt * (aa - ca) * size * 0.25
                rough = rng.uniform(-0.2, 0.2) if off == out else 0.0
                points.append(horn.point(yy, aa, off + lift + rough, tier))
        points.append(horn.point(cy, ca, out + 0.12, tier))
        base = horn.tone(mid.x, mid.y) + rng.uniform(-0.5, 0.5)
        if hollow:
            base = 1.6
        elif math.sin(ca) < -0.1:
            base = 3.0 + rng.uniform(-0.4, 0.6)
        parts.append(hull("slab%d" % i, points, m, paint(base)))
    return parts


def cap(horn, m):
    """The pointed stone at the top."""
    y0 = 14.0 - TOP_ROW
    points = []
    for i in range(7):
        a = 2 * math.pi * (i + 0.3) / 7
        points += [horn.point(y0 + 0.2, a, -0.5), horn.point(y0 + 0.7, a, 0.3 + 0.12 * (i % 3)),
                   horn.point(y0 + 3.0, a, 0.1 + 0.15 * ((i + 1) % 2))]
    top = horn.point(13.6, math.pi / 2, 0.0)
    points += [top + Vector((-0.5, 0.35, 0.3)), top + Vector((0.35, 0.0, 0.0))]
    return hull("cap", points, m, paint(horn.tone(-1.0, 11.0) + 0.6))


def knobs(horn, m):
    """The loose stones on the flanks: small facetted lumps, set into the slabs."""
    parts = []
    for i, (c, r, rad) in enumerate(KNOBS):
        rng = random.Random(311 * i + 17)
        x, y = px(c, r)
        a = horn.angle(x, y)
        lump = sum(h * math.exp(-((x - lx) / rx) ** 2 - ((y - ly) / ry) ** 2) for lx, ly, rx, ry, h in LUMPS)
        at = horn.point(y, a, 0.1 + 0.6 * lump)
        points = []
        for ring_, (z, n) in enumerate(((-0.7, 5), (0.05, 7), (0.62, 6), (0.93, 3))):
            for j in range(n):
                t = 2 * math.pi * (j + 0.5 * ring_ + rng.uniform(-0.2, 0.2)) / n
                q = math.sqrt(1.0 - z * z) * rng.uniform(0.85, 1.12)
                points.append(at + Vector((math.cos(t) * q, math.sin(t) * q, z * 0.95)) * rad)
        parts.append(hull("knob%d" % i, points, m, paint(horn.tone(x, y, 1.0) + 0.6)))
    return parts


def glints(horn, m, solid):
    """Ore crystals at the sprite's speckles: little pointed prisms on the stones."""
    parts = []
    for i, (c, r) in enumerate(GLINTS):
        rng = random.Random(77 * i + 3)
        x, y = px(c, r)
        hit = solid(x, y)
        if hit is None:
            continue
        p, n = hit
        n = (n + Vector((0.0, 0.0, 0.6))).normalized()
        u = n.orthogonal().normalized()
        v = n.cross(u)
        rad = rng.uniform(0.5, 0.68)
        points = [p + n * 0.62 + (u * rng.uniform(-0.15, 0.15) + v * rng.uniform(-0.15, 0.15))]
        for j in range(5):
            t = 2 * math.pi * (j + rng.uniform(-0.15, 0.15)) / 5
            d = (u * math.cos(t) + v * math.sin(t)) * rad
            points += [p - n * 0.5 + d, p + n * 0.12 + d * 0.95]
        parts.append(hull("glint%d" % i, points, m, lambda _, nn: 0xf9 if nn.dot(LIGHT) > 0.3 else 0xf7))
    return parts


def materials():
    pal = k.level_palette()
    m = {i: k.material("spire_rock", palette=i, metallic=0.0, roughness=0.6, emission=pal[i], emission_strength=GLOW)
         for i in range(0x72, 0x78)}
    m[0x42] = k.material("spire_gap", palette=0x42, metallic=0.0, roughness=0.9)
    m[0xf7] = k.material("spire_ore_dark", palette=0xf7, metallic=0.2, roughness=0.45, emission=pal[0xf7],
                         emission_strength=ORE_GLOW)
    m[0xf9] = k.material("spire_ore", palette=0xf9, metallic=0.2, roughness=0.45, emission=pal[0xf9],
                         emission_strength=ORE_GLOW)
    return m


# --- Pieces -----------------------------------------------------------------------------------------------------------

def half(obj, side, m):
    """A copy of obj's part on one side of x = 0 (side -1 or 1), the cut closed in the gaps' brown; None if nothing."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    if all(v.co.x * side <= 1e-5 for v in bm.verts):
        bm.free()
        return None
    slot = len(obj.data.materials)
    if any(v.co.x * side < -1e-5 for v in bm.verts):
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(0, 0, 0),
                                     plane_no=(-side, 0, 0), clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
        if edges:
            for f in bmesh.ops.holes_fill(bm, edges=edges, sides=0)["faces"]:
                f.material_index = slot
                f.smooth = False
                f.normal_update()
                if f.normal.x * side > 0:
                    f.normal_flip()
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    out = obj.copy()
    out.data = obj.data.copy()
    bm.to_mesh(out.data)
    bm.free()
    out.data.materials.append(m[0x42])
    bpy.context.scene.collection.objects.link(out)
    return out


def join(objs, name):
    """One object of the parts (their unused materials dropped)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        used = sorted({p.material_index for p in o.data.polygons})
        mats = [o.data.materials[i] for i in used]
        slots = [used.index(p.material_index) for p in o.data.polygons]
        o.data.materials.clear()
        for mt in mats:
            o.data.materials.append(mt)
        o.data.polygons.foreach_set("material_index", slots)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = objs[0].data.name = name
    return objs[0]


def piece_mask(sheet, sprite):
    full = k.sprite_mask(sheet, sprite)
    if sprite == 233:   # the ground's lone pixel at the far right corner left out
        full[27][23] = False
    return full


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    sheet = os.path.join(options["check"], "enemy_L.png") if "check" in options else None
    k.reset()
    bpy.context.scene.view_settings.view_transform = "Standard"
    m = materials()
    horn = Horn()
    parts = [core(horn, m)] + slabs(horn, m) + [cap(horn, m)] + knobs(horn, m)
    bpy.context.view_layer.update()
    ray = Vector((0.0, 0.0, -1.0))

    def solid(x, y):
        best = None
        for o in parts:
            hit, p, n, _ = o.ray_cast(Vector((x, y, 60.0)), ray)
            if hit and (best is None or p.z > best[0].z):
                best = (p.copy(), n.copy())
        return best
    parts += glints(horn, m, solid)
    if sheet:
        mk.compare("whole (L 231 + 233)", mk.coverage(parts, 48, 28), horn.mask.tolist())
    for o in parts:
        o.hide_render = True
    for name, sprite, box, (ox, oy) in PIECES:
        if only and name not in only:
            continue
        side = -1 if ox < 0 else 1
        halves = [h for h in (half(o, side, m) for o in parts) if h]
        for h in halves:
            h.hide_render = False
        obj = join(halves, name)
        obj.data.transform(Matrix.Translation((-ox, -oy, 0.0)))
        obj.data.validate()
        bpy.context.view_layer.update()
        if sheet:
            mk.compare("%s (L %d)" % (name, sprite), mk.coverage([obj], 24, 28), piece_mask(sheet, sprite))
        mk.report(name, [obj], os.path.join(out, name + ".glb"))
        bpy.data.objects.remove(obj)


if __name__ == "__main__":
    build()
