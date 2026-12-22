"""The glowing orange orb of ** ALE **, SOH JIN, MISTAKES and APPROACH (sheet A sprite 277, 2x2: an 18 x 17 ball in the
24 x 28 cell; enemy 841 on the top layer in ** ALE **, enemy 779 on the ground in the others, about 35 of them; its
animation pulses it darker and back, three game frames each: 277 239 201 199 201 239), polished (2026-10-19; it
replaces wave1_b.py's fire_orb(), an ellipsoid in four bands of height). models.cfg: sprite a 277 fire_orb yaw=0
glow, frame a 239 fire_orb_239, frame a 201 fire_orb_201, frame a 199 fire_orb_199. No other enemy shows these four
sprites.

A 277 is M 115's pixels (polish_balls.py's glossy ball, also A 279) in the fire ramp (7) instead of the blue (3), shade
for shade, and its darker frames are the dark ball's frames in ramp 7, shade for shade: A 239 is A 241
(ball_dark_241), A 201 is A 203 (ball_dark_203), A 199 is A 165 (ball_dark; its two near-black outline pixels in ramp
13 instead of 9). So the fire orb is that ball, not modelled again: this script builds polish_balls' painted ball for
each frame (its white glare above the middle on the left, the bright crescent inside the rim at the lower right
where the light gathers as in a marble, the dark rim), every palette material moved to ramp 7 and, as the orb
glows, glowing in its own palette colour (GLOW: the rim a dull red, the body orange, the glare and the crescent
hot). (models.cfg's color=sprite on the ball models would show the same colours without models of their own, but
without the glow: the ball's materials have no coloured emission, which would not follow the frame's ramp.)

As polish_balls' ball: origin at the sprite's centre (pixel 12, 14); +Y up the screen, +Z towards the camera; the
orb's middle at (0, 0.5), standing on z = 0. All four frames span the same bounds, so the game, which centres them
in height on their layer, keeps them in place.

Made again (2026-12-22, the model critic's mark 4.8: "hard colour bands, which read as a beach ball"). The orb is a
ball of lava now, not the glossy ball in red (nothing of polish_balls.py is used any more; what is said of it above is
how the sprites were made): a molten ball, coloured by the sprite's own shades (ART, smoothed: Heat) as the game's
camera sees them, a few shades hotter than the sprite, and on it a crust in plates (a spherical Voronoi pattern, the
gaps between them the molten ball showing, CRACK wide), each plate standing CRUST proud, bevelled, in the sprite's
shade at its place: orange round the hot spot, red and dark red towards the rim. Over the hot spot and the crescent the
crust has melted away (MOLTEN): there the ball itself shows, white and yellow. The four frames are one mesh, their
colours the four sprites' (the crust that melts over the hot spot is taken from 277, so that nothing jumps).

Replaces wave1_b.py's fire_orb() (its MODELS entry; it was the file's last model): remove it so that it doesn't
overwrite these models.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each frame's silhouette
against its sprite in enemy_A.png), --preview <prefix>, --only <name,...>.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
from polish_flame_drop import Heat  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402
from polish_orb_red import band_split  # noqa: E402

RAMP = 7
CENTRE, RADII = Vector((0.0, 0.5, 8.75)), Vector((9.0, 8.5, 8.75))
T = math.radians(20.0)
VIEW = Vector((0.0, -math.sin(T), math.cos(T)))      # towards the game's camera
VIEW_UP = Vector((0.0, math.cos(T), math.sin(T)))    # up the screen, across it
# The sprites' shades of ramp 7 (rows 5-21, columns 3-20).
ART = {
    277: """......555555......
....5567887755....
...569aaaa99765...
..58abcccba98866..
.58abceeecaa98766.
.59abefffcaa98776.
57aabffffdaa987775
57aabdffecaa987785
58aaaaaaaaa9987785
579aaaaaaa99887785
5799aaaa9998877895
.58999999988777b6.
.5789999988777ab5.
..56888888778ce5..
...56777778ade5...
....5569abde55....
......555555......""",
    239: """......333333......
....3345665533....
...347888877543...
..3689aaa9876644..
.3689accca8876544.
.3789cffea8876554.
35889dfffb88765553
35889beeda88765563
368888888887765563
357888888877665563
357788887776655673
.3677777776655594.
.3567777766555893.
..34666666556ac3..
...345555568db3...
....334789db33....
......333333......""",
    201: """......222222......
....2234554422....
...236777766432...
..25789998765533..
.25789bbb97765433.
.2678befd97765443.
24778cffea77654442
24778addc977654452
257777777776654452
246777777766554452
246677776665544562
.2566666665544483.
.2456666655444782.
..235555554459b2..
...234444457ce2...
....223678ce22....
......222222......""",
    199: """......000000......
....0012332200....
...014555544210...
..03567776543311..
.0356799975543211.
.04569ddb75543221.
02556aefc855432220
025568bba755432230
035555555554432230
024555555544332230
024455554443322340
.0344444443322261.
.02344444332225600
..0133333322379000
...012222235ad0...
....001456ad00....
......000000......""",
}
# The frames: (model, sprite, how much hotter than the sprite its molten parts are, and its crust).
FRAMES = [("fire_orb", 277, 2.2, 1.0), ("fire_orb_239", 239, 2.2, 1.0), ("fire_orb_201", 201, 2.4, 1.0),
          ("fire_orb_199", 199, 3.0, 1.2)]
# The crust: how many plates round the whole ball, the seed of their places, half the cracks' width, how high they
# stand over the molten ball, their bevel's width; how hot the sprite (277) is where they have melted; how much the
# plates' shades differ from one another.
PLATES, SEED, CRACK, CRUST, BEVEL, MOLTEN, UNEVEN = 74, 277, 0.22, 0.5, 0.6, 11.2, 0.6
# The colours: (lowest shade, palette shade, emission strength), of the molten ball and of the crust.
MELT = [(-9.0, 0x3, 0.35), (5.5, 0x6, 0.5), (7.8, 0x8, 0.62), (9.3, 0xa, 0.72), (11.0, 0xc, 0.85), (13.0, 0xe, 1.0),
        (14.6, 0xf, 1.15)]
CRUSTS = [(-9.0, 0x2, 0.2), (2.5, 0x4, 0.28), (4.5, 0x6, 0.36), (6.5, 0x7, 0.42), (7.8, 0x8, 0.48), (9.0, 0x9, 0.55),
          (10.2, 0xa, 0.62)]


def heat_of(sprite):
    rows = [[None if c == "." else int(c, 16) for c in line.strip()] for line in ART[sprite].splitlines()]
    field = Heat(rows, 9.0, sigma=(0.75, 0.75))

    def heat(d):
        """The sprite's shade where the camera sees the direction d from the ball's middle; cooler round its far side."""
        towards = d.dot(VIEW)
        u, v = d.x, d.dot(VIEW_UP)
        if towards < 0.15:
            out = math.hypot(u, v) or 1.0
            u, v = u / out * 0.96, v / out * 0.96
        return field(u * RADII.x, v * RADII.y + 0.5) - 2.5 * max(0.0, 0.15 - towards)
    return heat


def surface(d, lift=0.0):
    p = Vector((d.x * RADII.x, d.y * RADII.y, d.z * RADII.z))
    n = Vector((d.x / RADII.x, d.y / RADII.y, d.z / RADII.z)).normalized()
    return CENTRE + p + n * lift


def lit(name, table):
    pal = k.level_palette()
    return [(lowest, k.material(f"{name}_{shade:x}", palette=16 * RAMP + shade, metallic=0.0, roughness=0.55,
                                emission=pal[16 * RAMP + shade], emission_strength=glow))
            for lowest, shade, glow in table]


def cells():
    """The plates' outlines on the unit sphere: (the plate's middle, its corners): the Voronoi cells of points spread
    evenly and shaken, drawn in by the cracks' half width, their corners cut."""
    rng = random.Random(SEED)
    points = []
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(PLATES):
        z = 1 - 2 * (i + 0.5) / PLATES
        a = golden * i
        d = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        shake = Vector([rng.uniform(-1, 1) for _ in range(3)]) * 0.115
        points.append((d + shake).normalized())
    out = []
    for i, p in enumerate(points):
        e1 = p.cross(Vector((0.3, 0.5, 0.81))).normalized()
        e2 = p.cross(e1)
        poly = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]     # in the plane touching the ball at p
        gap = CRACK / RADII.x * rng.uniform(0.75, 1.5)
        for q in sorted(points, key=lambda q: -q.dot(p))[1:14]:
            n = (p - q).normalized()
            a, b, c = e1.dot(n), e2.dot(n), p.dot(n) - gap
            clipped = []
            for j in range(len(poly)):
                (x0, y0), (x1, y1) = poly[j], poly[(j + 1) % len(poly)]
                f0, f1 = a * x0 + b * y0 + c, a * x1 + b * y1 + c
                if f0 >= 0:
                    clipped.append((x0, y0))
                if (f0 >= 0) != (f1 >= 0):
                    t = f0 / (f0 - f1)
                    clipped.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
            poly = clipped
        cut = []
        for j in range(len(poly)):                                      # (the corners cut)
            (x0, y0), (x1, y1) = poly[j], poly[(j + 1) % len(poly)]
            length = math.hypot(x1 - x0, y1 - y0)
            if length < 0.05:
                cut.append(((x0 + x1) / 2, (y0 + y1) / 2))
                continue
            for t in (0.2, 0.8):
                cut.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
        out.append((p, [(p + e1 * x + e2 * y).normalized() for x, y in cut], rng.uniform(-1, 1)))
    return out


def orb(name, sprite, hotter, crust_hotter):
    heat, first = heat_of(sprite), heat_of(277)
    # The molten ball under the crust: rings round the camera's line of sight, finer where the camera sees them.
    side = Vector((1.0, 0.0, 0.0))
    rings = []
    for angle in (7, 16, 25, 34, 43, 52, 61, 70, 80, 92, 110, 135):
        p = math.radians(angle)
        rings.append([surface((VIEW * math.cos(p) + (side * math.cos(2 * math.pi * j / 32) +
                                                     VIEW_UP * math.sin(2 * math.pi * j / 32)) * math.sin(p)), -CRUST)
                      for j in range(32)])
    ball = k.loft(name + "_melt", rings[::-1], None, start_point=surface(-VIEW, -CRUST), end_point=surface(VIEW, -CRUST))

    def direction(co):
        q = co - CENTRE
        return Vector((q.x / RADII.x, q.y / RADII.y, q.z / RADII.z)).normalized()
    band_split(ball, [heat(direction(v.co)) + hotter for v in ball.data.vertices], lit("orb_melt", MELT))
    k.smooth(ball, 80)
    # The crust's plates.
    verts, faces, keys = [], [], []
    for middle, corners, uneven in cells():
        if middle.dot(VIEW) < -0.62 or first(middle) > MOLTEN:
            continue
        shade = heat(middle) + crust_hotter + UNEVEN * uneven
        key = max(i for i, (lowest, _, _) in enumerate(CRUSTS) if shade >= lowest)
        n, base = len(corners), len(verts)
        reach = sum((c - middle).length for c in corners) / n * RADII.x
        inner = max(0.35, 1 - BEVEL / max(reach, 0.1))
        verts += [surface(c, -CRUST - 0.1) for c in corners]
        verts += [surface((middle + (c - middle) * 0.985).normalized(), -0.2) for c in corners]
        verts += [surface((middle + (c - middle) * inner).normalized(), 0.0) for c in corners]
        verts.append(surface(middle, 0.06))
        for r in range(2):
            for j in range(n):
                a, b = base + r * n + j, base + r * n + (j + 1) % n
                faces.append((a, b, b + n, a + n))
                keys.append(max(0, key - 1) if r == 0 else key)
        for j in range(n):
            faces.append((base + 2 * n + j, base + 2 * n + (j + 1) % n, base + 3 * n))
            keys.append(key)
    crust = k.mesh_object(name + "_crust", verts, faces)
    k.recalc_normals(crust)
    for _, mat in lit("orb_crust", CRUSTS):
        crust.data.materials.append(mat)
    for poly, key in zip(crust.data.polygons, keys):
        poly.material_index = key
    k.smooth(crust, 40)
    return [ball, crust]


def build():
    options = k.args()
    only = set(options["only"].split(",")) if "only" in options else None
    for name, sprite, hotter, crust_hotter in FRAMES:
        if only is not None and name not in only:
            continue
        k.reset()
        parts = orb(name, sprite, hotter, crust_hotter)
        triangulate(parts)
        bpy.context.view_layer.update()
        if "check" in options:
            mk.compare("%s (A %d)" % (name, sprite), mk.coverage(parts, 24, 28),
                       k.sprite_mask(os.path.join(options["check"], "enemy_A.png"), sprite))
        bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
        mk.report(name, parts, os.path.join(mk.outdir(options), name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, parts)


if __name__ == "__main__":
    build()
