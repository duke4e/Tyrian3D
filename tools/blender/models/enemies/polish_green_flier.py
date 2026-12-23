"""SPACE's green flier (sheet x5e, "^", sprite 167, 2x2: 24 x 28 pixels; episode 7's level SPACE, a sky enemy, one frame,
not animated). New, 2026-12-23, the view critic's finding: the sprite had no line in models.cfg and stood in the game as its
own pixels drawn thick, stair-stepped blocks beside smooth models. No other sprite has these pixels.

As the sprite draws it (columns 4-20 of rows 0-23, ramp 2, the greens; its dark outline a pixel all round; lit from the
upper left; symmetric about column 12): a fighter seen from above, its nose up the screen: a narrow body of three rounded
plates one behind the other (rows 0-6, 7-10, 11-14), each rising to a light crest across its rear edge (rows 5-6 and 9-10,
14: 0x2b-0x2d) before the next begins in its shadow (rows 7 and 11), a slim boom behind them (columns 10-14 of rows 15-22,
lit down its left); two wings that start beside the second plate and sweep out and back to blunt points (columns 4-7 and
17-20, row 23), a light ridge along each (0x29-0x2b), dark on their outer edges (0x25).

Built of smooth solids: the plates and the boom lofted down the screen from rounded sections (PLATES, BOOM), each plate
ending in a lip over the next; the wings solids over their traced plan (WING), domed from their edges
(polish_ring_machine.relief), a tapering ridge swept along each (RIDGE); a dark nozzle at the boom's end. Every part is
banded in the sprite's greens along smooth contours (polish_orb_red.band_split): lighter towards the light and, on the
plates, towards their crests. No glow: the sprite has none.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; origin at the sprite's
centre (pixel 12, 14): column c's left edge is x = c - 12, row r's top edge y = 14 - r; the axis is x = 0.5. The game centres
the model in height.

models.cfg: model green_flier enemies/green_flier.glb; sprite x5e 167 green_flier yaw=0 (no origin: it leans with its
sideways speed as the other fliers of episode 7 do).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouette against
enemy_x5e.png), --preview <prefix>.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402
from polish_orb_red import band_split  # noqa: E402
from polish_ring_machine import relief, round_edge  # noqa: E402

NAME, SPRITE = "green_flier", 167
AXIS_X = 0.5
BELLY = 1.7                       # how far the body reaches down
# The body's plates from the front to the rear: sections (row, half-width, height over the middle).
PLATES = [
    [(-0.1, 0.5, 0.5), (0.25, 1.6, 1.3), (1.2, 2.7, 2.2), (2.5, 3.4, 3.2), (4.0, 3.75, 3.9), (5.4, 3.9, 4.5), (6.2, 3.95, 4.6),
     (6.75, 3.8, 4.2), (7.05, 3.4, 3.4)],
    [(5.6, 3.6, 3.2), (7.2, 4.3, 4.2), (8.5, 4.7, 4.9), (9.8, 4.9, 5.4), (10.5, 4.9, 5.4), (11.0, 4.7, 4.9), (11.3, 4.2, 3.9)],
    [(9.9, 4.0, 3.8), (11.5, 4.1, 4.6), (13.0, 3.7, 5.2), (14.1, 3.3, 5.4), (14.7, 3.1, 5.0), (15.05, 2.7, 4.0)],
]
BOOM = [(13.6, 2.0, 3.2), (15.2, 2.15, 3.6), (18.0, 2.1, 3.5), (20.4, 2.0, 3.2), (21.4, 1.8, 2.8), (22.0, 1.5, 2.2)]
NOZZLE = [(21.6, 1.15), (22.6, 1.2), (22.75, 1.0), (22.75, 0.75), (22.0, 0.6)]     # (row, radius)
# The right wing's plan (columns out from the axis, rows) and its ridge (the same, height, half-width).
WING = [(3.0, 5.4), (4.4, 6.4), (5.8, 9.0), (7.2, 11.0), (8.4, 13.0), (8.6, 15.0), (8.6, 20.8), (7.9, 23.2), (6.6, 24.1),
        (5.2, 23.0), (4.5, 21.0), (4.6, 19.4), (3.9, 17.9), (2.8, 17.0), (1.4, 16.8), (1.0, 10.0)]
WING_BASE, WING_RISE, WING_ROUND = 0.6, 1.5, 1.2
RIDGE = [(3.2, 8.4, 2.1, 0.8), (5.0, 11.2, 2.2, 0.95), (6.3, 14.4, 2.2, 0.95), (6.7, 18.0, 2.1, 0.8), (6.6, 22.8, 1.7, 0.2)]
SUN = Vector((-0.6, 0.6, 1.0)).normalized()
GREENS = {"edge": 0x24, "dark": 0x26, "mid": 0x28, "light": 0x2a, "crest": 0x2b, "glint": 0x2c, "nozzle": 0x22}


def materials():
    return {key: k.material("flier_" + key, palette=index, metallic=0.25, roughness=0.52 if key != "nozzle" else 0.7)
            for key, index in GREENS.items()}


def P(u, r, side=1):
    return (AXIS_X + side * u, 14.0 - r)


def hull(name, sections, m, crest):
    """A plate (or the boom) lofted through its sections; crest: its rear is lighter than its front."""
    rows = k.profile(sections, 0.45)
    rings = [k.ring(14.0 - r, hw, 1.0, 24, z=0.0, x=AXIS_X, top=top, bottom=BELLY * min(1.0, hw / 2.0), power=2.2)
             for r, hw, top in rows]
    obj = k.loft(name, rings, m["mid"], start_point=(AXIS_X, 14.0 - rows[0][0] + 0.1, 0.0),
                 end_point=(AXIS_X, 14.0 - rows[-1][0] - 0.05, 0.0))
    k.recalc_normals(obj)
    r0, r1 = sections[0][0], sections[-2][0]
    values = []
    for v in obj.data.vertices:
        t = min(1.0, max(0.0, (14.0 - v.co.y - r0) / (r1 - r0)))
        lit = v.normal.dot(SUN)
        values.append(lit * (0.52 + 0.52 * t ** 2.5) if crest else 0.86 * lit - 0.05 * (v.co.x - AXIS_X))
    band_split(obj, values, [(-9.0, m["edge"]), (0.12, m["dark"]), (0.36, m["mid"]), (0.58, m["light"]), (0.71, m["crest"]),
                             (0.86, m["glint"])])
    return k.smooth(obj, 60)


def nozzle(m):
    rings = [[Vector((AXIS_X + rad * math.cos(2 * math.pi * j / 20), 14.0 - r, 0.7 + rad * math.sin(2 * math.pi * j / 20)))
              for j in range(20)] for r, rad in NOZZLE]
    obj = k.loft("nozzle", rings, m["nozzle"], start_point=(AXIS_X, 14.0 - NOZZLE[0][0], 0.7),
                 end_point=(AXIS_X, 14.0 - NOZZLE[-1][0], 0.7))
    k.recalc_normals(obj)
    return k.smooth(obj, 40)


def wing(side, m):
    """A wing over its plan, domed from its edge, and the ridge along it."""
    plan = mk.chaikin([P(u, r, side) for u, r in WING], 2)
    area = sum(plan[i][0] * plan[(i + 1) % len(plan)][1] - plan[(i + 1) % len(plan)][0] * plan[i][1] for i in range(len(plan)))
    if area < 0:
        plan.reverse()
    name = "wing_%s" % ("r" if side > 0 else "l")
    obj = relief(name, [plan], lambda x, y, d: WING_BASE + WING_RISE * round_edge(d, WING_ROUND),
                 {"top": m["mid"], "edge": m["edge"]}, paint=lambda x, y, d: "top", side="edge", bottom=-0.7, spacing=0.65,
                 smooth_angle=60.0)
    values = [v.normal.dot(SUN) if v.co.z > -0.5 else -1.0 for v in obj.data.vertices]
    band_split(obj, values, [(-9.0, m["edge"]), (0.4, m["dark"]), (0.84, m["mid"])])
    k.smooth(obj, 60)
    path = [(*P(u, r, side), z, w) for u, r, z, w in RIDGE]
    ridge = mk.smooth_tube(name + "_ridge", path, m["light"], 12, iterations=2)
    band_split(ridge, [v.normal.dot(SUN) for v in ridge.data.vertices], [(-9.0, m["mid"]), (0.4, m["light"]), (0.78, m["crest"])])
    k.smooth(ridge, 60)
    return [obj, ridge]


def build():
    options = k.args()
    k.reset()
    m = materials()
    parts = [hull("plate%d" % i, sections, m, True) for i, sections in enumerate(PLATES)]
    parts += [hull("boom", BOOM, m, False), nozzle(m)] + wing(1, m) + wing(-1, m)
    for obj in parts:
        mk.apply(obj)
    triangulate(parts)
    bpy.context.view_layer.update()
    if "check" in options:
        mk.compare("%s (x5e %d)" % (NAME, SPRITE), mk.coverage(parts, 24, 28),
                   k.sprite_mask(os.path.join(options["check"], "enemy_x5e.png"), SPRITE))
    bpy.context.scene.view_settings.view_transform = "Standard"
    mk.report(NAME, parts, os.path.join(mk.outdir(options), NAME + ".glb"))
    if "preview" in options:
        mk.preview(options["preview"] + NAME, parts, size=(24, 28), scale=16, distance=0.7)


if __name__ == "__main__":
    build()
