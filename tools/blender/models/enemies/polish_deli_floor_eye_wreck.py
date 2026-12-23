"""The wreck of the machine set in UNDERDELI's dark floor (sheet ^, x5e in models.cfg, sprite 45, 2x2), stage 4 of the
clean ground (2026-10-25): what UNDERDELI's map paints where the machines stand (rows of two to seven), which
tools/terrain/make_cleanground.py erases and the game shows as stand-ins (models.cfg "wreck x5e 45
deli_floor_eye_wreck", drawn with the live sprite line's options: yaw=0 height=-4; the live line's glow is not drawn
for stand-ins).

As the map paints it (UNDERDELI's tiles at 4x; coordinates as below): most of the machine is gone, the dark floor
showing between what is left. The eye is out, its socket dark; of the left pillar its lit left wall still stands,
leaning back (x -9..-5, y 13..7), and a slab of its top lies fallen forward over the hood's place (from (-8, 4) down
to (0, 0), its lower right edge lit); of the right pillar only a bent strip of its outer wall stands (an arc from
(2.5, 13) to (7.5, 7)); the grille's dark recess at x -1..0; a torn cable's loop at (6, 2); the hood is gone, the two
steps (x -9..-1 and 1..8, y 0..-6, their front edges lit) and the dark ramp between them are left. No red: the eye's
light is out (so no embers).

Built on polish_deli_floor_eye.py: its parts and measures (the pillars' plans and tops, the grille, the steps and the
ramp; the hood, the socket and the lens left out), then broken: of the left pillar its left wall (its top cut on a
slant, leaning back) and a slab of its top laid forward, of the right pillar a bent strip of its outer wall round its
back right corner; the grille's recess narrower and lower, its bars taken but one, bent over; a cable loop, steel
shards and chunks on the floor; scorched round the eye (polish_jaw_gun_wreck.scorch).

2026-12-23, the view critic's findings ("a few thin, nearly black bars that are lost on the black brick"; DELI CORE's
launchers stand beside the same painting, which the 3D view left out): the painting has a body, a lit heap of broken
armour on the left step and a standing corner over the right one. So the metal is one to two shades lighter
(METAL: the game's light reads greys darker than the maps paint them), the scorch only one step, in and round the
socket; the hood's left half lies cracked off on the left step (HOOD_KEEP, HOOD_LAY), the right step has its broken
corner standing (CORNER), the grille's foot stands as a block, and broken armour is heaped between them (HEAP).

2026-12-23, the critic of the views again (DELI CORE: "an open frame, like a chair, not a heap"): the standing pieces, the
left pillar's leaning wall, the right one's bent strip, the last grille bar and the cable's loop, made a chair's back and
arms. They are gone. The heap is full and low instead (HEAP: broken blocks and slabs over the whole of the machine's place,
highest at its middle, 4 pixels), a shade darker, with a few lit plates and edges on it (PLATES).

Coordinates as in polish_deli_floor_eye.py: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up from the floor
(z = 0); origin at the sprite's centre (pixel 12, 14).

models.cfg: model deli_floor_eye_wreck enemies/deli_floor_eye_wreck.glb origin; wreck x5e 45 deli_floor_eye_wreck.

Options after "--": --outdir <dir> (default assets/models/enemies), --preview <prefix>.
"""
import math
import os
import sys

import bpy
import mathutils.noise as noise
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402
import polish_deli_floor_eye as fe  # noqa: E402
import polish_jaw_gun_wreck as wk  # noqa: E402  (the shared wreck helpers)

# The left pillar: only a slab of its top is left (SLAB_Z thick, x > WALL_X), swung about z by SWING degrees, tipped
# forward by TOPPLE and laid with its middle at SLAB_AT, over the hood's place.
WALL_X = -6.5
SLAB_Z = 2.6                                # the slab's thickness
TOPPLE, SWING, SLAB_AT = 16.0, -52.0, (-4.4, 1.9, 1.35)
SHARDS = [([(-10.6, 1.2), (-9.2, 1.8), (-9.4, 0.2)], 0.0, 0.3, (10.0, -6.0)),
          ([(9.0, 2.4), (10.4, 2.8), (10.2, 1.2), (9.0, 1.4)], 0.0, 0.3, (-6.0, 8.0)),
          ([(2.6, -0.6), (4.4, -0.2), (4.0, -2.0), (2.8, -1.8)], 0.0, 0.3, (0.0, 12.0)),
          ([(-3.2, 7.4), (-1.8, 8.2), (-2.0, 6.6)], 0.0, 0.25, (8.0, 0.0))]
CHUNKS = [((-1.6, 4.6, 0.0), (1.1, 0.9, 0.7)), ((2.8, 4.0, 0.0), (0.9, 0.8, 0.6)), ((1.4, 9.0, 0.0), (1.0, 0.9, 0.6)),
          ((-0.6, -1.4, 0.0), (0.9, 0.8, 0.5)), ((7.0, -0.6, 0.0), (0.8, 0.7, 0.5))]
BURN = ((-0.4, 4.6, 2.0), (7.0, 7.0, 5.0))
# The wreck's metal: the live machine's materials by these palette shades (metallic, roughness).
METAL = {"black": (0x02, 0.1, 0.7), "dark": (0x04, 0.1, 0.65), "shade": (0x05, 0.1, 0.6), "steel": (0x07, 0.1, 0.55),
         "lit": (0x0b, 0.1, 0.5), "light": (0x09, 0.1, 0.55)}
# The hood's left half, cracked off along this jagged line (what is right of it is gone), laid on the left step: turned
# (degrees about x, y, z) about its middle and moved there.
HOOD_KEEP = [(-14.0, -8.0), (-1.4, -8.0), (-2.6, -4.6), (-1.2, -2.9), (-2.4, -0.8), (-0.6, 0.9), (-1.5, 2.6), (0.4, 5.0),
             (-14.0, 5.0)]
HOOD_LAY = ((9.0, 7.0, 6.0), (-0.4, 1.0, 0.6))
# The right step's broken corner, standing: its plan and its top's height at its back and its front.
CORNER = ([(5.4, 3.4), (6.6, 4.4), (8.2, 3.2), (8.4, -2.6), (6.2, -2.6), (6.4, 0.6)], (5.4, 3.2))
# Broken armour heaped over the hood's and the eye's place: (centre, radii, material).
HEAP = [((-1.6, 3.6, 0.6), (2.3, 1.9, 2.0), "shade"), ((1.4, 2.0, 0.4), (2.0, 1.7, 1.7), "steel"),
        ((3.8, 3.4, 0.3), (1.7, 1.5, 1.5), "shade"), ((3.4, -0.4, 0.2), (1.6, 1.4, 1.3), "lit"),
        ((0.6, -1.0, 0.2), (1.4, 1.2, 1.2), "shade"), ((-5.6, 5.4, 0.3), (1.6, 1.3, 1.3), "steel"),
        ((0.6, 5.2, 0.3), (1.5, 1.2, 1.4), "dark"), ((5.0, 6.4, 0.2), (1.2, 1.0, 1.0), "dark"),
        ((4.2, 1.6, 1.0), (1.1, 1.0, 1.1), "light"), ((-0.4, 1.6, 1.7), (1.2, 1.0, 1.0), "lit"),
        # over the pillars' and the grille's places
        ((-6.4, 9.0, 0.2), (2.7, 2.6, 2.4), "steel"), ((-3.0, 8.4, 0.3), (2.6, 2.3, 3.0), "shade"),
        ((0.4, 8.8, 0.2), (2.4, 2.4, 3.2), "steel"), ((3.6, 9.0, 0.2), (2.6, 2.3, 2.7), "shade"),
        ((6.4, 8.2, 0.1), (1.9, 2.2, 1.9), "steel"), ((-7.4, 5.8, 0.1), (1.8, 1.9, 1.7), "shade"),
        ((6.6, 5.0, 0.1), (1.8, 1.9, 1.8), "steel"), ((-1.4, 6.0, 0.6), (2.2, 1.9, 3.0), "steel"),
        ((2.6, 6.0, 0.4), (2.3, 1.9, 2.8), "steel"), ((-4.6, 11.2, 0.0), (2.0, 1.4, 1.5), "dark"),
        ((1.8, 11.4, 0.0), (2.4, 1.3, 1.6), "dark")]
# Bites broken out of the steps' edges: (centre, radius) of jagged holes through them.
BITES = [((-1.2, -2.2), 1.5), ((2.0, -2.6), 1.3), ((-9.2, -5.8), 1.2), ((8.6, -1.6), 1.0)]
# Torn plates lying on the heap: (outline, z, thickness, tilt, material).
PLATES = [([(-0.6, 4.6), (2.2, 5.0), (2.8, 2.6), (0.2, 2.0)], 2.3, 0.45, (18.0, -14.0), "steel"),
          ([(2.2, 1.2), (4.8, 1.6), (5.2, -0.8), (3.0, -1.4)], 1.7, 0.4, (-12.0, 16.0), "lit"),
          ([(-7.8, 10.2), (-4.2, 10.8), (-3.6, 8.2), (-6.8, 7.4)], 2.4, 0.5, (-14.0, 10.0), "lit"),
          ([(2.4, 10.0), (5.6, 9.6), (6.0, 7.4), (3.2, 7.0)], 2.5, 0.5, (-12.0, -12.0), "light"),
          ([(-1.8, 9.4), (0.6, 9.8), (1.0, 7.4), (-1.2, 7.0)], 3.2, 0.45, (-16.0, 6.0), "lit")]


def burn(co):
    centre, radii = BURN
    d = Vector(((co.x - centre[0]) / radii[0], (co.y - centre[1]) / radii[1], (co.z - centre[2]) / radii[2]))
    return 1.0 * math.exp(-1.3 * d.length_squared) + 0.16 * noise.noise(co * 0.5 + Vector((4.1, 0.7, -2.3)))


def turn(obj, pivot, rotation, shift=(0.0, 0.0, 0.0)):
    obj.data.transform(Matrix.Translation(Vector(pivot) + Vector(shift)) @ rotation @
                       Matrix.Translation(-Vector(pivot)))


def build_whole():
    m = fe.materials()
    for key, (index, metallic, rough) in METAL.items():
        m[key] = k.material("fwreck_" + key, palette=index, metallic=metallic, roughness=rough)
    fe.grille(m)
    fe.eye(m)
    fe.steps(m)
    fe.hood(m)
    for obj in mk.meshes():
        mk.apply(obj)
    by = {o.name: o for o in mk.meshes()}
    # The eye is gone, lens and socket.
    wk.delete([by.pop("eye_lens"), by.pop("eye_socket")])
    # The hood's left half, laid on the left step.
    hood = by["hood"]
    mk.boolean(hood, mk.prism("hood_keep", wk.ccw(HOOD_KEEP), -5.0, 15.0), "INTERSECT")
    mk.cleanup(hood)
    (rx, ry, rz), shift = HOOD_LAY
    centre = sum((Vector(c) for c in hood.bound_box), Vector()) / 8
    turn(hood, centre, Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(rx), 4, "X") @
         Matrix.Rotation(math.radians(ry), 4, "Y"), shift)
    wk.clip_below(hood, 0.0)
    mk.shade(hood, 25)
    for i, ((cx, cy), radius) in enumerate(BITES):
        ring = [(cx + radius * math.cos(a) * (1.0 + 0.25 * math.sin(3 * a + i)),
                 cy + radius * math.sin(a) * (1.0 + 0.25 * math.cos(2 * a - i))) for a in
                [2 * math.pi * j / 7 for j in range(7)]]
        step = by["step_l" if cx < fe.AXIS_X else "step_r"]
        mk.boolean(step, mk.prism(f"bite{i}", wk.ccw(ring), -2.0, 9.0), "DIFFERENCE")
    for step in (by["step_l"], by["step_r"]):
        mk.cleanup(step)
    # The right step's corner, broken off on a slant.
    outline, (zb, zf) = CORNER
    y0, y1 = min(p[1] for p in outline), max(p[1] for p in outline)
    corner = mk.wedge("corner", wk.ccw(outline), 0.0,
                      lambda x, y: zf + (zb - zf) * (y - y0) / (y1 - y0) + 0.35 * math.sin(2.9 * x + 1.7 * y), m["steel"])
    mk.bevel(corner, 0.3, 2, 35)
    mk.shade(corner, 35)
    fe.paint_by_normal(corner, m["steel"], m["shade"], under=m["dark"], lit=m["light"])
    # The pillars' remains, built as polish_deli_floor_eye.pillars() builds the pillars (wedges of their plans under
    # their tops, bevelled; the live pillars' rib grooves don't take booleans cleanly): of the left one its left wall
    # (its top cut on a slant), leaning back, and a slab of its top fallen forward (its grooves cut in); of the right
    # one the bent strip of its outer wall.
    top = fe.slope_y(2.5, fe.PILLAR_Z[0], 11.6, fe.PILLAR_Z[1])
    wall_c1 = WALL_X + 12.0                     # (the slab's left edge, in columns)
    slab = fe.block("pillar_l_slab", [(wall_c1, 2.5), (9.3, 2.5), (9.5, 3.4), (9.5, 11.6), (wall_c1, 11.6)],
                    lambda x, y: top(x, y) - SLAB_Z + 0.4, m["steel"], bevel=0.45)
    cuts = [mk.box(f"slab_rib{i}", fe.XE(c) - 0.24, fe.XE(c) + 0.24, fe.YE(11.0), fe.YE(2.0), 0.9, 9.0)
            for i, c in enumerate(fe.PILLAR_RIBS) if fe.XE(c) > WALL_X + 0.3]
    if cuts:
        mk.boolean(slab, cuts, "DIFFERENCE")
        mk.cleanup(slab)
    centre = sum((Vector(c) for c in slab.bound_box), Vector()) / 8
    slab.data.transform(Matrix.Translation(SLAB_AT) @ Matrix.Rotation(math.radians(TOPPLE), 4, "X") @
                        Matrix.Rotation(math.radians(SWING), 4, "Z") @ Matrix.Translation(-centre))
    wk.clip_below(slab, 0.0)
    mk.shade(slab, 35)
    fe.paint_by_normal(slab, m["steel"], m["shade"], under=m["dark"], lit=m["lit"])
    # The grille's recess, what is left of it: narrower and lower.
    recess = by["grille_recess"]
    recess.data.transform(Matrix.Translation((fe.AXIS_X, 0, 0)) @ Matrix.Diagonal((0.55, 1.0, 0.7, 1.0)) @
                          Matrix.Translation((-fe.AXIS_X, 0, 0)))
    fe.paint_by_normal(recess, m["shade"], m["dark"], lit=m["steel"])
    # The grille's bars are gone. On the floor: steel shards, chunks; over it all the heap.
    wk.delete([by.pop(f"grille_bar{i}") for i in range(len(fe.GRILLE_BARS))])
    for i, (outline, z, th, tilt) in enumerate(SHARDS):
        wk.shard(f"shard{i}", outline, z, th, m["shade"], tilt)
    for i, (c, radii) in enumerate(CHUNKS):
        wk.rock(f"chunk{i}", c, radii, m["shade"] if i % 2 else m["steel"], 41.0 + 1.3 * i, flat=0.0)
    for i, (c, radii, key) in enumerate(HEAP):
        wk.rock(f"heap{i}", c, radii, m[key], 11.0 + 2.7 * i, flat=0.0)
    for i, (outline, z, th, tilt, key) in enumerate(PLATES):
        wk.shard(f"shard_plate{i}", outline, z, th, m[key], tilt)
    parts = mk.meshes()
    for obj in parts:
        mk.apply(obj)
        wk.clip_below(obj, 0.0)
    for obj in parts:
        if obj.name.startswith(("chunk", "shard")):
            continue
        wk.scorch(obj, burn, levels=(0.5, 9.0), step=0.9)
        wk.reshade(obj, 35)
    whole = mk.meshes()
    for obj in whole:
        mk.apply(obj)
    bpy.context.view_layer.update()
    return [o for o in whole if len(o.data.polygons) > 0], m


def build():
    k.reset()
    options = k.args()
    parts, m = build_whole()
    bpy.context.scene.view_settings.view_transform = "Standard"
    mk.report("deli_floor_eye_wreck", parts, os.path.join(mk.outdir(options), "deli_floor_eye_wreck.glb"))
    if "preview" in options:
        mk.preview(options["preview"] + "deli_floor_eye_wreck", parts)


if __name__ == "__main__":
    build()
