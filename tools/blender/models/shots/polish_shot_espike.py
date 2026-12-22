"""The enemies' green drop (shots sheet sprites 117 and 118 above 136 and 137, all 1x1: 12 x 14 cells), modelled
(2026-10-29, round 2 of the energy shots' models; until then each piece was drawn as its sprite with volume, flat, from
the 4x sheets, with the automatic glow).

Who fires it: enemy weapon 154 (27 enemy types: DELI's, New Deli's and HARVEST's turrets (T 401-411), AST ROCK's,
HARVEST's and NOSE DRIP's craft once fire override events give them a frequency) and 136 (FLEET's and UNDERDELI's), in
episodes 1-5. Each fires two shots at once that fall together down the screen at 6 pixels a frame: 117 fourteen
pixels above 136 (weapon 154: by -14 and 0; 136: 0 and 14), so the two sprites draw one drop 12 pixels wide and 27
high. Both animate (weapani 2: 117 and 118, 136 and 137 by turns, a game frame each, in step since the two shots are
made together); the second frames are the first one or two shades lighter.

As the sprites draw it (ramp 12, the greens): 117 the drop's upper part, a cone pointing up the screen (from 3 pixels
across at its tip, row 1, to the cell's whole width at row 13; its axis a quarter of a pixel left of the cell's
middle); 136 its lower part, the whole width down to row 10, its bottom rounded off in three rows. A glossy drop of
green plasma: its body dark green at its edges (0xc0-0xc2), green inside (0xc4-0xc9); a bright streak down its left
side (columns 3-4: 0xcf, pale green), from the cone's middle down to the lower part's row 8; another down its right
side (column 9: 0xcc) that curves round the bottom (rows 9-11) to the left: together a U of light, its left arm the
brighter and the longer (the sprites' "arc").

The model (the body and the counts as they were until 2026-12-22: see the note below): the drop built whole, then cut at the sprites' border into the two pieces (polish_machine_kit.cut, each
moved so that its sprite's centre is its origin; models.cfg draws them at their origin, so they meet again as the
comet's pieces do). The body: polish_shot_pellet.py's bead with the drop's outline (round on top and flat underneath,
as high all along its middle and rounding off at its edges, leant towards the camera so that the camera sees it laid
out as the sprites draw it), in bands of ramp 12 by a heat that falls from its middle to its edges and is lower up
the cone. On it the U of light: a filament of green plasma lying on the body (a half-tube draped over its surface,
standing 0.5 pixels proud), down the left side from the cone, round the bottom and up the right side, pale green
(0xce) down its left arm and green (0xcc) round the bottom and up the right, fading into the body's green at its
ends. The second frames are the same meshes with every band a shade lighter (frame models). Every band glows in its
own colour, more the brighter (0.2-0.48 the body, 0.56-0.62 the filament). The upper piece 262 triangles, the lower
1 150, 7 materials each (the cuts closed in the body's middle green, already one of them).

2026-12-22 (the models' critic: "the cone is a dull green tent", its shoulders angular, the two frames alike): the
body was polar rings round the drop's middle, 17 pixels from its tip: a few long facets there, its bands blots. It is
now laid in rows across the drop (shell()): its bands are tongues of light one inside the other, each narrowing up the
cone to a point of its own, on a higher, rounder section, with a shallow channel between the two arms of the U where
the sprite is dark. The left arm runs on up to the drop's tip, is wider, and has a thread of pale mint along its crest;
the second frame is two shades lighter and its thread nearly white.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; each piece's
origin at its sprite's centre (pixel 6, 7 of its cell: column c is x = c + 0.5 - 6, row r is y = 6.5 - r); built
whole round 136's centre (117's 14 pixels up), on z = 0.

models.cfg (the shots section; origin: drawn at their own origin, so that the pieces meet):
    model shot_espike_117 shots/shot_espike_117.glb origin   (and _118, _136, _137, each with origin)
    shot shots 117 shot_espike_117 glow=12:0.35:201:-0.3:4    # the drop's cone (first frame)
    shot shots 118 shot_espike_118 glow=12:0.35:201:-0.3:4    # a shade lighter (second frame)
    shot shots 136 shot_espike_136 glow=16:0.5:204:0.8:1.5    # its lower part with the U of light (first frame)
    shot shots 137 shot_espike_137 glow=16:0.5:204:0.8:1.5    # a shade lighter (second frame)

Run: Blender -b --factory-startup -P tools/blender/models/shots/polish_shot_espike.py -- [--only <name,...>]
     [--outdir <dir>] (default assets/models/shots) [--check <sheets dir>] [--preview <prefix>]
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from polish_shot_pellet import LEAN, run  # noqa: E402
from polish_shot_fireball import clean  # noqa: E402
from polish_launched_flames import lit  # noqa: E402
from polish_shot_pulse import mesh_from_rings  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import tyrkit as k  # noqa: E402

PIECE = 14.0  # 117's centre above 136's
CUT = 7.0  # the sprites' border (y, round 136's centre)

# The drop's outline (both sprites' rows smoothed, round 136's centre).
OUTLINE = [(0.0, -7.0), (2.4, -6.8), (4.2, -5.9), (5.4, -4.6), (6.0, -3.0), (6.0, 7.5), (5.5, 9.5), (5.0, 11.5),
           (4.4, 13.5), (3.6, 15.5), (2.8, 17.0), (1.7, 18.6), (0.4, 19.8), (-0.6, 20.0), (-1.6, 19.6),
           (-2.4, 18.4), (-3.2, 16.8), (-4.0, 15.0), (-4.7, 13.0), (-5.3, 11.0), (-5.8, 9.0), (-6.0, 7.0),
           (-6.0, -3.0), (-5.4, -4.6), (-4.2, -5.9), (-2.4, -6.8)]
HEIGHT, DEPTH = 4.6, 0.92  # (the body's height at most, and over its half-width)
# The body's bands, from its rim in ((the band's outer border: how far out it lies at the drop's widest, u, and the y
# where it closes to a point up the cone and down at the bottom), and each frame's (palette index, emission)).
TONGUES = ((1.0, 20.0, -7.0), (0.9, 18.9, -6.5), (0.74, 16.9, -5.7), (0.55, 14.4, -4.6), (0.36, 11.0, -3.0))
BANDS = {1: ((0xc2, 0.2), (0xc4, 0.28), (0xc6, 0.35), (0xc8, 0.42), (0xca, 0.48)),
         2: ((0xc3, 0.24), (0xc6, 0.34), (0xc8, 0.42), (0xca, 0.5), (0xcc, 0.55))}
# The rows' places (y), closer where the drop rounds off; the channel between the U's arms (its x, half-width, depth,
# from and to y).
ROWS = (-7.0, -6.75, -6.2, -5.4, -4.3, -3.0, -1.2, 1.0, 3.5, 7.0, 9.2, 11.2, 13.1, 14.9, 16.5, 17.8, 18.8, 19.5, 20.0)
CHANNEL = (1.7, 1.5, 0.55, -3.4, 12.5)
FILAMENT_BANDS = {1: ((0xcc, 0.56), (0xce, 0.6)), 2: ((0xcd, 0.58), (0xcf, 0.62))}
THREAD = {1: (0xcf, 0.6), 2: (0x2e, 0.6)}  # (the thread of light along the left arm's crest)
FIRE_ROUGHNESS, FILAMENT_ROUGHNESS = 0.5, 0.4
# The filament: its path (round 136's centre: down the left arm, round the bottom, up the right arm), each point with
# the filament's radius there and its band (0 the body's brightest, fading into it; 1 the filament's; 2 its hottest,
# down the left arm), rounded off (Chaikin) so that it bends smoothly; its ends taper to points.
PATH = [(-0.75, 18.9, 0.0, 1), (-0.95, 17.4, 0.38, 1), (-1.35, 15.4, 0.7, 1), (-1.75, 13.2, 0.98, 2),
        (-1.95, 10.5, 1.14, 2), (-2.0, 8.0, 1.2, 2), (-2.0, 5.5, 1.2, 2), (-2.0, 3.0, 1.18, 2), (-2.05, 0.8, 1.08, 2),
        (-2.0, -1.2, 0.95, 1), (-1.6, -2.8, 0.85, 1), (-0.6, -4.0, 0.78, 1), (0.8, -4.5, 0.74, 1), (2.2, -4.0, 0.72, 1),
        (3.2, -2.8, 0.7, 1), (3.6, -1.2, 0.7, 1), (3.65, 1.0, 0.7, 1), (3.6, 3.5, 0.68, 1), (3.5, 6.0, 0.66, 1),
        (3.3, 8.6, 0.58, 0), (2.95, 11.2, 0.4, 0), (2.6, 13.4, 0.0, 0)]
SECTION = 5  # points round the half-tube
FILAMENT_DEPTH, FILAMENT_SINK = 0.75, 0.3


def half_widths(outline, step=0.05):
    """The outline's middle and half-width across it at each y (every step pixels; Chaikin-smoothed as
    polygon_radius smooths it), as a function y -> (middle, half-width)."""
    smooth = mk.chaikin(outline, 2, closed=True)
    low, high = min(p[1] for p in smooth), max(p[1] for p in smooth)
    table = []
    y = low
    while y <= high + 1e-9:
        xs = []
        for (ax, ay), (bx, by) in zip(smooth, smooth[1:] + smooth[:1]):
            if (ay - y) * (by - y) <= 0 and ay != by:
                xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
        table.append((y, (min(xs) + max(xs)) / 2, (max(xs) - min(xs)) / 2) if xs else (y, 0.0, 0.0))
        y += step

    def at(y):
        i = min(max(int((y - low) / step), 0), len(table) - 2)
        f = min(max((y - table[i][0]) / step, 0.0), 1.0)
        return (table[i][1] + (table[i + 1][1] - table[i][1]) * f, table[i][2] + (table[i + 1][2] - table[i][2]) * f)
    return at


class Shell:
    """The drop's body: its height at a point and its lean (what the filament lies on)."""

    def __init__(self):
        self.across, self.lean = half_widths(OUTLINE), LEAN

    def height_at(self, p):
        middle, w = self.across(p[1])
        if w <= 1e-6:
            return 0.0
        u = min(abs(p[0] - middle) / w, 1.0)
        z = min(HEIGHT, DEPTH * w) * math.sqrt(max(0.0, 1.0 - u * u))
        x, half, depth, y0, y1 = CHANNEL
        d = abs(p[0] - x) / half
        along = min(max((p[1] - y0) / 2.0, 0.0), 1.0) * min(max((y1 - p[1]) / 4.0, 0.0), 1.0)
        return z - (depth * along * (0.5 + 0.5 * math.cos(math.pi * d)) if d < 1.0 else 0.0)

    def border(self, i, y):
        """How far out (u) the border of tongue i lies at y: its place at the drop's widest, closing to a point at its
        two ends."""
        u, high, low = TONGUES[i]
        if i == 0:
            return 1.0
        up = min(max((high - y) / (high - 5.0), 0.0), 1.0)
        down = min(max((y - low) / 3.6, 0.0), 1.0)
        return u * math.sin(0.5 * math.pi * up) ** 0.8 * math.sqrt(1.0 - (1.0 - down) ** 2)


def shell(name, body, mats):
    """The body's mesh: rows across it (ROWS), each row's points on the tongues' borders and between them, so that
    every face lies in one band; flat underneath."""
    us = []  # (which border, or halfway to the next one in) out to in
    for i in range(len(TONGUES)):
        us.append((i, 0.0))
        us.append((i, 0.5))
    verts, faces, bands, rows = [], [], [], []
    for y in ROWS:
        middle, w = body.across(y)
        row = []
        for side in (-1, 1):
            half = []
            for i, f in us:
                a = body.border(i, y)
                b = body.border(i + 1, y) if i + 1 < len(TONGUES) else 0.0
                half.append(a + (b - a) * f)
            row += [(side * u) for u in half] if side < 0 else [0.0] + list(reversed(half))
        first = len(verts)
        for u in row:
            p = (middle + u * w, y)
            z = body.height_at(p) if abs(u) < 1.0 else 0.0
            verts.append((p[0], p[1] - body.lean * z, z))
        rows.append(first)
    n = 2 * len(us) + 1
    top = len(TONGUES) - 1
    for a, b in zip(rows[:-1], rows[1:]):
        for j in range(n - 1):
            out = j if j < len(us) else n - 2 - j  # (how many strips in from the rim)
            faces.append((a + j, a + j + 1, b + j + 1, b + j))
            bands.append(min(out // 2, top))
        faces.append((a, b, b + n - 1, a + n - 1))
        bands.append(0)
    obj = k.mesh_object(name, verts, faces)
    for m in mats:
        obj.data.materials.append(m)
    for poly, m in zip(obj.data.polygons, bands):
        poly.material_index = m
    clean(obj)
    k.recalc_normals(obj)
    return k.smooth(obj, 80)


def filament(name, bead, mats, under, path=PATH, sink=FILAMENT_SINK, lift=0.0):
    """The U of light: a half-tube along PATH draped over the body (its sides sunk into it, its crest FILAMENT_DEPTH
    times its radius proud of it), its ends tapering to points; mats: the body's brightest band, then the filament's
    two. lift: that much higher (the thread lying on the arm's crest)."""
    path = mk.chaikin(path, 1, closed=False)
    rings = []
    for i in range(1, len(path) - 1):
        x, y, r, _ = path[i]
        tx, ty = path[i + 1][0] - path[i - 1][0], path[i + 1][1] - path[i - 1][1]
        length = math.hypot(tx, ty)
        nx, ny = ty / length, -tx / length  # (to the path's right)
        ring = []
        for j in range(SECTION + 1):
            a = math.pi * j / SECTION
            px, py = x + nx * r * math.cos(a), y + ny * r * math.cos(a)
            z = bead.height_at((px, py)) + lift * min(1.0, 2.5 * r) - sink + (sink + r * FILAMENT_DEPTH) * math.sin(a)
            ring.append(Vector((px, py - bead.lean * z, z)))
        rings.append(ring)
    tips = []
    for x, y, _, _ in (path[0], path[-1]):
        z = bead.height_at((x, y)) - sink
        tips.append((x, y - bead.lean * z, z))
    # the band of each stretch: its middle's (rounded); faces between ring i and i + 1 (the path's points i + 1 and
    # i + 2), then the first and the last fans
    band = [int(round((path[i][3] + path[i + 1][3]) / 2)) for i in range(len(path) - 1)]
    bands = band[1:-1] + [band[0], band[-1]]
    obj = mesh_from_rings(name, rings, bands, tips, mats, under)
    return k.smooth(obj, 80)


def whole(name, frame):
    """The whole drop (round 136's centre): its body, its filament and the thread of light along the left arm; the
    materials (the body's, then the filament's two)."""
    spec = Shell()
    fire = [lit(f"espike_body_{i:02x}", i, g, roughness=FIRE_ROUGHNESS) for i, g in BANDS[frame]]
    light = [lit(f"espike_light_{i:02x}", i, g, roughness=FILAMENT_ROUGHNESS) for i, g in FILAMENT_BANDS[frame]]
    thread = lit("espike_thread", *THREAD[frame], roughness=FILAMENT_ROUGHNESS)
    # (the thread: the left arm's own path, a third as wide, on its crest)
    arm = [(x, y, r * 0.36, 0) for x, y, r, _ in PATH[1:10]]
    arm[0], arm[-1] = (*arm[0][:2], 0.0, 0), (*arm[-1][:2], 0.0, 0)
    parts = [shell(name + "_body", spec, fire), filament(name + "_light", spec, [fire[-1]] + light, 0),
             filament(name + "_thread", spec, [thread], 0, path=arm, sink=0.1, lift=0.74)]
    return parts, fire


def pieces(name, frame, top):
    """One piece of the drop: the part above the sprites' border (top: 117/118, moved down to its own centre) or below
    it (136/137); the cuts closed in the body's middle green."""
    parts, fire = whole(name + "_whole", frame)
    box = (-20.0, 20.0, CUT, 40.0) if top else (-20.0, 20.0, -40.0, CUT)
    out = []
    for p in parts:
        piece = mk.cut(p, box, fire[2])
        if piece is not None:
            piece.name = p.name.replace("_whole", "")
            out.append(piece)
    for p in parts:
        mesh = p.data
        bpy.data.objects.remove(p)
        bpy.data.meshes.remove(mesh)
    if top:
        mk.transform(out, Matrix.Translation((0.0, -PIECE, 0.0)))
    return out


MODELS = [
    ("shot_espike_117", 117, "the drop's upper part, a cone (the first frame)", 1, True),
    ("shot_espike_118", 118, "the drop's upper part a shade lighter (the second frame)", 2, True),
    ("shot_espike_136", 136, "the drop's lower part with the U of light (the first frame)", 1, False),
    ("shot_espike_137", 137, "the drop's lower part a shade lighter (the second frame)", 2, False),
]


def build_model(name, sprite, frame, top):
    return triangulate(pieces(name, frame, top))


if __name__ == "__main__":
    run(MODELS, build_model)
