"""GYGES' glossy green balls and green spike that swing round over the grey stalk (sheet h, 2x2 sprites; episode 2's
enemies 417, 418, 419 (h 89, 127, 91) and 420 above 421 (h 77 above 115), one frame each), polished (2026-10-22, round
35; it replaces wave3_ad.py's orbs, spheres painted pixel by pixel, and its spike, a lathe round the sprites' rows
painted pixel by pixel).

Where GYGES puts them (t150-153, right after the stalk, polish_gyges_wall.py, in the sky; again on the top layer at
t2936-2939 after the stalk's second appearance): the balls at x 110, 104 and 70, the spike's two pieces at x 30 (115
28 pixels under 77, the same movement: one object), each swinging round its own middle (xcaccel and ycaccel with
xrev 2/2, 4/4, 8/4 and the spike 16/8: ever wider circles). No other enemy, launched ones included, shows these sprites;
no episode 6 level makes them.

- gyges_orb_s (h 89, 15 x 14 pixels: columns 5-19, rows 6-19) and gyges_orb_l (h 91, 21 x 19: columns 2-22, rows
  4-22): polish_balls.py's glossy ball (the asteroid levels' M 115, its dark frames A 165 203 241) in other sizes and
  in green (ramp 12): the ball outlined by a dark rim, lighter at its upper left, a white glare above its middle on the
  left, a bright crescent inside its rim at the lower right. h 89 is drawn in ball_dark_203's shades (its body shade 7,
  the glare 12-15, the crescent 12 and 14), h 91 in ball_dark's (5; 11-15; 10 and 13); built with polish_balls.ball()
  on their own ellipsoids (BALL, the glare's place and size moved and scaled with them, the crescent where the sprites
  draw it), so that the family matches.
- h 127 (18 x 17) is A 165 (ball_dark) shade for shade in ramp 12 (outline 0x01 for its rim): no model of its own;
  models.cfg shows it as ball_dark with color=sprite (the ball's materials are all palette shades of ramp 3 without
  emission, so the renderer's recolouring makes it the green ball), and gyges_orb_m.glb goes.
- gyges_spike_top, gyges_spike_tip (h 77 above 115: a 24 x 56 picture, built whole and cut along the sprites' edge,
  origin): a green crystal spike: a faceted knob (rows 6-22 of the picture: a pointed cap, a head whose dark green
  (ramp 2) facets are lit in V-shaped bands of bright green (ramp 12)), a ringed neck (rows 23-27), and a long blade
  (rows 28-52) with a ridge down it (column 12.5: its left face the pale green of the sprite's light, 0x29-0x2c, its
  right face dark, 0x24-0x26) tapering to a point. One loft along the picture's rows: per row its span from the
  sprite, its section an octagon (the knob, the neck) or a rhombus (the blade) whose top ridge stands where the
  sprite draws it, symmetric about z = 0 (it flies: drawn at its origin, half of it under the sky's plane, which
  nothing shows); flat faces painted in shades by how they face the game's sun (how: "The spike's colours" below).

The spike's colours, 2026-12-19 (the critic's finding on rules 869-870: "the two halves of one crystal spike do not
match. The knob is neon green, nearly twice as bright as its sprite, with a white glare and a green halo, and its
grooves are black blocks with stepped edges; the blade is matt sage green without a glow. The sprite is one dark
green crystal from knob to point"). The knob had been painted bright green all over (ramp 12's 0xc3-0xcb, glowing
0.18, roughness 0.22) but for its sides, with grooves of 0x21-0x23 given to whole faces by their middles (steps half
a pixel high). The sprite's knob is ramp 2's dark green (0x21-0x29, lighter on its left); ramp 12 is only on its cap
(rows 7-10: 0xc4-0xc5 left of the ridge, 0xc2-0xc3 right of it), in an arrow of 0xc6-0xcc down the ridge that widens
into a V (9 pixels across in row 10, its point in row 14), in a dim chevron (rows 17-20, 0xc1-0xc4) and in the ring
at the neck's foot (rows 25-27); under the V lies a dark bar (rows 15-16), and the neck has one pale glint (row 23).
Now the knob is painted so: ramp 2's 0x22-0x27 by the light, the cap 0xc3 and 0xc5, the arrow 0xc6 and 0xc9, the
grooves (the V's border, the bar, the two lines of the neck) 0x21-0x22, the chevron 0xc2-0xc3, the glint 0x2b, the
ring 0xc2-0xc6; the mesh is cut along every zone's border (mk.split_along), so the borders are smooth lines. The
blade is a shade darker (its left face 0x26-0x28, was 0x27-0x2a; its right 0x23 and 0x25, its ridge 0x29 and 0x2b).
One finish for both halves (FINISH: metallic 0.15, roughness 0.6: its facets are small and flat, and at 0.22 the
knob's upper left one mirrored the sun white); nothing of ramp 12 glows, ramp 2's greens glow 0.2 in their own
colour (dark colours: no halo). A first try with roughness 0.5 and a shade lighter left the knob sage (the sun's
sheen greys a dark green). On the critic's board (the model, then its sprite): the knob (50, 91, 42) beside (20, 80,
17), was (45, 113, 44) with a white facet and a halo; the blade (70, 100, 54) beside (56, 93, 42), was (83, 106, 59).
The orbs are as they were (exported with --only gyges_spike_top,gyges_spike_tip).

The orbs, 2026-12-22 (the model critic's finding: "bare", plain balls with a black wedge for a back half and a dotted
crescent): each is a glass marble (orb()): a clear shell (SHELL_ALPHA, glossy: the sun's glint is the sprite's glare)
over a round core CORE of its size that three soft ribs wind round (RIBS, WINDING), a little lighter than it; painted as
the sprites light it: a soft light under the glare at its upper left (UNDER_GLARE), darker green towards its rim (no
black half), an even bright crescent inside the rim at its lower right (CRESCENT), each shade glowing a little in its own
green (GLOW_OF). They are no longer polish_balls.ball()'s (h 127 still is: ball_dark).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; each ball's origin
at its sprite's centre (pixel 12, 14: column c is x = c + 0.5 - 12, row r is y = 13.5 - r), drawn centred in height;
the spike's whole has its origin at (12, 28) of its picture (column c is x = c + 0.5 - 12, row r is y = 27.5 - r), the
top piece's at (0, 14), the tip's at (0, -14).

models.cfg: model gyges_orb_s / gyges_orb_l and gyges_spike_top / gyges_spike_tip stay (the spike with origin); the
gyges_orb_m model line goes, sprite h 127 ball_dark yaw=0 color=sprite.

Replaces wave3_ad.py (all of it: the orbs and the spike are all it still builds; delete it, and wave3_ad_kit.py and
wave3_ad_art.py with it: only it imports them).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes against
enemy_H.png), --preview <prefix>, --only <model,...>.
"""
import math
import os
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
import flesh_sculpt as fs  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402
from polish_deli_boss import join, drop_unused  # noqa: E402
from polish_coral_manta import cut  # noqa: E402

# The balls: model, sprite, the ball's middle (x, y) and radii (its outline included).
ORBS = [("gyges_orb_s", 89, (0.5, 1.0), (7.6, 7.1, 6.9)), ("gyges_orb_l", 91, (0.5, 0.5), (10.6, 9.6, 9.4))]
CORE = 0.94                       # the core's size, of the ball's
ORB_SHADES = [0xc3, 0xc4, 0xc5, 0xc6, 0xc8, 0xca, 0xcd]
GLOW_OF = {0xc3: 0.05, 0xc4: 0.07, 0xc5: 0.1, 0xc6: 0.14, 0xc8: 0.22, 0xca: 0.34, 0xcd: 0.6}
LOWER_RIGHT = np.array([0.6, -0.8])
CRESCENT = (0.84, 0.085, 0.62, 8.5)      # how far out it lies (of the ball), its half-width, how far round, its shades
UNDER_GLARE = (np.array([-0.3, 0.42, 0.86]), 2.2, 0.1)     # towards it, how many shades, how broad
SHELL_ALPHA, SHELL_SHADE = 0.2, 0xc9
RIBS, WINDING, RIB_LIGHT = 3, 0.066, 1.5          # the ribs: how many, their thickness (of the ball's size), how much lighter


def orb(centre, radii):
    """A glass ball: its core wound with ribs, its clear shell. Its middle at z 0."""
    rx, ry, rz = radii
    size = (rx + ry) / 2
    core = fs.Flesh()
    core.ball((0, 0, 0), (rx * CORE, ry * CORE, rz * CORE))
    pole = Vector((-0.62, 0.55, 0.56)).normalized()          # they run from the glare's side round to the crescent's
    u = pole.cross(Vector((0, 0, 1))).normalized()
    v = pole.cross(u)
    ribs = []
    for n in range(RIBS):
        line = []
        for i in range(17):
            t = i / 16
            a, turn = math.pi * (0.13 + 0.74 * t), 2 * math.pi * n / RIBS + 2.6 * t
            p = pole * math.cos(a) + (u * math.cos(turn) + v * math.sin(turn)) * math.sin(a)
            w = WINDING * size * math.sin(math.pi * (0.06 + 0.88 * t)) ** 0.8
            line.append((rx * CORE * p.x * 0.985, ry * CORE * p.y * 0.985, rz * CORE * p.z * 0.985, w))
        core.limb(line, blend=0.1 * size)
        ribs.append(fs.Limb(line))

    def tone(ink, P, N, folds):
        E = P / (np.array(radii) * CORE)
        E = E / np.maximum(np.linalg.norm(E, axis=1), 1e-9)[:, None]
        out = np.hypot(E[:, 0], E[:, 1])
        s = 5.3 - 2.6 * out ** 3 - 0.9 * (E[:, :2] @ LOWER_RIGHT)
        way, shades, broad = UNDER_GLARE
        s = s + shades * np.exp(-(1.0 - E @ way) / broad)
        near = np.min([rib(P) for rib in ribs], 0)
        s = s + RIB_LIGHT * np.clip(1.0 - near / (0.05 * size), 0.0, 1.0)
        at, half, round_, shades = CRESCENT
        turn = np.clip((E[:, :2] @ LOWER_RIGHT) / np.maximum(out, 1e-6), -1.0, 1.0)
        thin = np.clip((turn - round_) / (1.0 - round_), 0.0, 1.0) ** 0.6
        return s + shades * thin * np.exp(-((out - at) / half) ** 2) * (E[:, 2] > 0)
    mats = {("skin", s): k.material("orb_%x" % s, palette=s, metallic=0.0, roughness=0.3, emission=k.level_palette()[s],
                                    emission_strength=GLOW_OF[s]) for s in ORB_SHADES}
    surface = core.sculpt(1700, tone, {"skin": ORB_SHADES}, h=size / 14.0, ground=None)
    glass = k.material("orb_glass", palette=SHELL_SHADE, metallic=0.0, roughness=0.06, alpha=SHELL_ALPHA)
    shell = k.smooth(k.ellipsoid("shell", (0, 0, 0), radii, glass, segments=32, rings_count=14), 80)
    parts = [core.finish(surface, "core", mats), shell]
    mk.transform(parts, Matrix.Translation((centre[0], centre[1], 0.0)))
    return parts


# --- The spike -----------------------------------------------------------------------------------------------------

def SX(c):
    return c + 0.5 - 12.0


def SY(r):
    return 27.5 - r


# Per row of the picture: the left and right edge (columns, the pixels' outer edges), the ridge's column (edge), the
# section's half-height, its kind (8: an octagon, the knob and neck; 4: a rhombus, the blade).
SPIKE = [(6.2, 10.4, 14.6, 12.5, 0.6, 8), (7.0, 9.2, 15.8, 12.5, 1.4, 8), (8.0, 8.2, 16.8, 12.5, 2.0, 8),
         (9.0, 7.2, 17.8, 12.5, 2.5, 8), (10.0, 6.2, 18.8, 12.5, 2.9, 8), (11.2, 5.3, 19.7, 12.5, 3.2, 8),
         (13.0, 5.1, 19.9, 12.5, 3.4, 8), (16.0, 5.1, 19.9, 12.5, 3.4, 8), (19.0, 5.1, 19.9, 12.5, 3.3, 8),
         (21.8, 5.2, 19.8, 12.5, 3.0, 8), (22.8, 5.8, 19.2, 12.5, 2.5, 8), (23.6, 6.6, 18.4, 12.5, 2.6, 8),
         (24.4, 7.1, 17.9, 12.5, 2.2, 8), (25.2, 7.2, 17.8, 12.5, 2.4, 8), (26.4, 7.2, 17.8, 12.5, 2.4, 8),
         (27.4, 7.2, 17.8, 12.5, 2.1, 8), (28.3, 7.0, 18.0, 12.7, 2.3, 4), (29.3, 6.0, 19.0, 12.9, 2.6, 4),
         (30.6, 5.2, 19.8, 12.9, 2.8, 4), (33.2, 5.2, 19.8, 12.9, 2.8, 4), (35.6, 5.9, 19.1, 12.9, 2.6, 4),
         (38.6, 6.8, 18.2, 12.9, 2.3, 4), (41.6, 7.6, 17.4, 12.9, 2.0, 4), (44.4, 8.4, 16.6, 12.9, 1.6, 4),
         (47.2, 9.3, 15.7, 12.8, 1.2, 4), (49.4, 10.2, 14.8, 12.7, 0.8, 4), (51.0, 11.1, 13.9, 12.6, 0.5, 4)]
SPIKE_TIP = (12.5, 53.0)
SPIKE_SUN = Vector((-0.6, 0.6, 1.0)).normalized()
# Its paint, as the sprite draws it (rows and columns of the picture, a pixel from its number to the next; see "The
# spike's colours" above): the knob dark green (ramp 2), lighter on its left; on its cap (CAP_ROW) the bright green of
# ramp 12, an arrow of the brightest down its middle (a stripe STRIPE_W either side of the ridge, widening from
# ARROW_FROM into a V whose point is at ARROW_TIP); soft dark grooves (GROOVES: polylines of (row, column): the V's
# border, a bar under its point, the lines where the knob meets the neck) and a dim green chevron under the bar
# (CHEVRON); the neck dark with a pale glint (GLINT) and a bright green ring (RING); the blade's left face the pale
# green of the sprite's light with a paler strip along the ridge, its right face dark. Shades by how the faces face
# the game's sun, the borders cut into the mesh (smooth lines, not the faces' steps).
ARROW = [0xc6, 0xc9]
CAP = [0xc3, 0xc5]
DIM = [0xc2, 0xc3]
RING_SHADES = [0xc2, 0xc3, 0xc6]
KNOB = [0x22, 0x23, 0x25, 0x27]
GROOVE = [0x21, 0x22]
PALE = [0x26, 0x27, 0x28]
RIDGE = [0x29, 0x2b]
DARK = [0x23, 0x25]
GLINT_SHADE = 0x2b
CAP_ROW, STRIPE_W, ARROW_FROM, ARROW_TIP = 10.0, 0.6, 9.9, 15.0
GROOVES = [[(10.4, 7.2), (15.7, 12.5), (10.4, 17.8)], [(16.0, 10.3), (16.0, 14.7)], [(22.4, 5.4), (22.4, 19.6)],
           [(24.6, 6.8), (24.6, 18.2)]]
GROOVE_W = 0.5
CHEVRON = [[(20.8, 8.4), (17.6, 11.2), (17.6, 14.8), (20.8, 16.6)]]
CHEVRON_W = 0.5
GLINT = (23.5, 11.5, 0.5, 1.5)    # row, column, half-height, half-width
RING = (25.0, 27.8)               # rows
FINISH = dict(metallic=0.15, roughness=0.6)   # one finish for the knob and the blade
GLOW = 0.2                        # ramp 2's greens glow this much in their own colour


def spike_ring(row, left, right, ridge, half_h, kind):
    y = SY(row)
    x0, x1, xr = left - 12.0, right - 12.0, ridge - 12.0
    if kind == 4:
        pts = [(x0, 0.0), (xr, half_h), (x1, 0.0), (xr, -half_h)]
    else:
        a, b = x0 + (xr - x0) * 0.32, xr + (x1 - xr) * 0.68
        pts = [(x0, 0.0), (a, half_h * 0.78), (xr, half_h), (b, half_h * 0.78), (x1, 0.0), (b, -half_h * 0.78),
               (xr, -half_h), (a, -half_h * 0.78)]
    # Every ring 24 points (the rhombus' sides split in six, the octagon's in three), in a fixed order.
    split = 6 if len(pts) == 4 else 3
    full = []
    for i in range(len(pts)):
        p, q = pts[i], pts[(i + 1) % len(pts)]
        full += [(p[0] + (q[0] - p[0]) * j / split, p[1] + (q[1] - p[1]) * j / split) for j in range(split)]
    return [Vector((px, y, pz)) for px, pz in full]


def dense(specs, step=0.5):
    """The rows' specs every `step` rows (linear between them; the section kind of the row before)."""
    out = []
    for a, b in zip(specs, specs[1:]):
        n = max(1, int(round((b[0] - a[0]) / step)))
        for i in range(n):
            t = i / n
            out.append(tuple(a[j] + (b[j] - a[j]) * t for j in range(5)) + (a[5],))
    out.append(specs[-1])
    return out


def line_distance(lines, row, col):
    best = 99.0
    for line in lines:
        for (r0, c0), (r1, c1) in zip(line, line[1:]):
            dr, dc = r1 - r0, c1 - c0
            t = max(0.0, min(1.0, ((row - r0) * dr + (col - c0) * dc) / (dr * dr + dc * dc)))
            best = min(best, math.hypot(row - (r0 + t * dr), col - (c0 + t * dc)))
    return best


def pick(shades, lit):
    return shades[min(len(shades) - 1, int(lit * len(shades) * 0.999))]


def in_arrow(row, col):
    """> 0 in the cap's arrow: the stripe down the ridge and the V under it."""
    off = abs(col - 12.5)
    return max(min(STRIPE_W - off, ARROW_TIP - 0.5 - row), min(ARROW_TIP - row - off, row - ARROW_FROM))


# The paint's zones, each > 0 inside (row, col); the mesh is cut along their borders.
ZONES = [
    ("arrow", in_arrow),
    ("cap", lambda row, col: CAP_ROW - row),
    ("groove", lambda row, col: GROOVE_W - line_distance(GROOVES, row, col)),
    ("chevron", lambda row, col: CHEVRON_W - line_distance(CHEVRON, row, col)),
    ("glint", lambda row, col: min(GLINT[2] - abs(row - GLINT[0]), GLINT[3] - abs(col - GLINT[1]))),
    ("ring", lambda row, col: min(row - RING[0], RING[1] - row)),
]


def spike():
    rings = [spike_ring(*spec) for spec in dense(SPIKE)]
    tx, ty = SPIKE_TIP
    obj = k.loft("spike", rings, None, start_point=(0.5, SY(5.6), 0.0), end_point=(tx - 12.0, SY(ty), 0.0))
    mesh = obj.data
    # The zones' borders as lines of the mesh (the knob and the neck only: the blade's faces stay whole).
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for _name, zone in ZONES:
        values = {v: (zone(28.0 - v.co.y, v.co.x + 12.0) if 28.0 - v.co.y < 28.4 else -1.0) for v in bm.verts}
        mk.split_along(bm, values, 0.0)
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [False] * len(mesh.polygons))
    keys = []
    for poly in mesh.polygons:
        c, n = poly.center, poly.normal
        row, col = 28.0 - c.y, c.x + 12.0
        lit = max(0.0, min(1.0, n.dot(SPIKE_SUN) * 1.15 - 0.1))
        inside = {name: zone(row, col) > 0 for name, zone in ZONES}
        if n.z < -0.2:
            keys.append(0x21)
        elif row < 27.8:
            if inside["arrow"]:
                keys.append(pick(ARROW, lit))
            elif inside["cap"]:
                keys.append(pick(CAP, lit))
            elif inside["groove"]:
                keys.append(pick(GROOVE, lit))
            elif inside["chevron"]:
                keys.append(pick(DIM, lit))
            elif inside["glint"]:
                keys.append(GLINT_SHADE)
            elif inside["ring"]:
                keys.append(pick(RING_SHADES, lit))
            else:
                keys.append(pick(KNOB, lit))
        elif abs(col - 12.9) < 0.7:
            keys.append(pick(RIDGE, lit))
        else:
            keys.append(pick(PALE if col < 12.9 else DARK, lit))
    order = sorted(set(keys))
    for index in order:
        glow = dict(emission=k.level_palette()[index], emission_strength=GLOW) if index >> 4 == 2 else {}
        mesh.materials.append(k.material("spike_%x" % index, palette=index, **FINISH, **glow))
    mesh.polygons.foreach_set("material_index", [order.index(key) for key in keys])
    mesh.update()
    return obj


def spike_pieces(options, out, only, sheet):
    k.reset()
    whole = spike()
    dark = whole.data.materials[0]
    for name, sprite, box in (("gyges_spike_top", 77, (-12.0, 12.0, 0.0, 28.0)),
                              ("gyges_spike_tip", 115, (-12.0, 12.0, -28.0, 0.0))):
        if only is not None and name not in only:
            continue
        piece = cut(whole, box, dark)
        mk.transform([piece], Matrix.Translation((0.0, -(box[2] + box[3]) / 2, 0.0)))
        bpy.context.view_layer.update()
        triangulate([piece])
        piece.name = name
        drop_unused([piece])
        bpy.context.scene.view_settings.view_transform = "Standard"
        if sheet:
            mk.compare("%s (h %d)" % (name, sprite), mk.coverage([piece], 24, 28), k.sprite_mask(sheet, sprite))
        mk.report(name, [piece], os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, [piece])
        bpy.data.objects.remove(piece)


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    sheet = None
    if "check" in options:
        sheets = options["check"]
        sheet = os.path.join(sheets, "enemy_H.png") if os.path.isdir(sheets) else sheets
    for name, sprite, centre, radii in ORBS:
        if only is not None and name not in only:
            continue
        k.reset()
        obj = join(triangulate(orb(centre, radii)), name)
        bpy.context.scene.view_settings.view_transform = "Standard"
        if sheet:
            mk.compare("%s (h %d)" % (name, sprite), mk.coverage([obj], 24, 28), k.sprite_mask(sheet, sprite))
        mk.report(name, [obj], os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, [obj])
    spike_pieces(options, out, only, sheet)



if __name__ == "__main__":
    build()
