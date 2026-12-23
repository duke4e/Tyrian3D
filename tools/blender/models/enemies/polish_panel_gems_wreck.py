"""The panel with gems' wreck (sheet D sprite 127's stand-in: what the asteroid maps paint where panel_gems stands once
it is destroyed, before it comes and where none comes; 169 of them in ASTEROID1, ASTEROID2, ASTEROID?, ASTCITY,
AST. CITY, AST ROCK and GREY MOON), built on polish_panel_gems.py (2026-10-25, the clean ground's stage 4).

As the maps paint it at 4x (the asteroid tiles' 358, the most common of its paintings; ASTEROID? 3ea5fc307b8e3f67 at
564, 3738): the round stone disc in its place with its dark crevice round it, but blasted: the block on the upright's
top end still bright (0x0d-0x0f), the cross's left arm and the lower right cushion still lit (0x09-0x0e), the rest
burnt dark (0x01-0x04): the upper left cushion gone, the right arm smashed, the upright broken between the gems; the
two gems dimmed to dark red (0x70-0x72) and cracked; soot over the disc's lower part (rows 19-23 0x01-0x03).

The model: the live panel (polish_panel_gems.build, run without its export) without its slab of stones (that is the
map's ground, which the 3D terrain shows); the disc on a dark plinth down to the ground where the slab carried it (so
the disc stands where the live one does); broken with exact booleans by lumpy blasts (their faces burnt, 0x03): one
through the right arm, one through the upright between the gems and the crossing; the upper left cushion blown away;
soot laid over the disc, the cushions and the cross in smooth patches (0x04, 0x02), heaviest over the lower part and
round the blasts; the top gem knocked askew in its bezel and dark (0x72), the bottom one dim with an ember's faint
glow (0x74 at 0.25) and still at the live gems' height (6.61), so the wreck's bounds in height are the live model's
and the game, which centres these models in height on the ground enemies' layer, places the two alike; rubble of the
disc's stone where the blasts were, and a little at its foot.

2026-12-23, the view critic's finding ("a flat dark disc with a grey plate and two red diamonds; 2D paints a pale grey
knobbly ring with a dark red middle"): the cracked plates kept the live panel's cross and read as another machine. Now
the cross and the cushions are gone altogether: the disc is sooted dark and on it lies what the maps paint, a ring of
pale broken knobs (KNOBS, read off the painting pixel by pixel: the bright block at the top, the lit knobs at the left,
the right and the lower right, dark gaps between them), the two gems split, askew and dark red in burnt seats in the
middle. (The plates' cracks and tilts described above went with this.) The live panel has no slab any more and brings the
plinth itself.

2026-12-23 again (AST ROCK: "a dark crater with a few silver shards and two dark red spots in 2D; in 3D a ring of round
white stones, like a campfire"): the knobs are gone. The sooted disc is nearly bare: what is left of its silver plates are
a few flat, sharp shards (SHARDS: outlines off the painting's lit spots), low and tipped this way and that, one of them
standing on edge at the top; the gems dim between them.

The same frame as panel_gems: origin at the sprite's centre (pixel 12, 14), +Y up the sprite, +Z up from the ground
(z = 0); drawn as the live model (models.cfg: model panel_gems_wreck enemies/panel_gems_wreck.glb; wreck d 127
panel_gems_wreck, so the game draws it with sprite d 127's options, yaw=0; its glow is the live enemy's only).

Options after "--": --outdir <dir> (default assets/models/enemies), --preview <prefix>.
"""
import math
import os
import sys
import types

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k, smoothstep  # noqa: E402
import polish_panel_pills_wreck as wk  # noqa: E402


def load_live():
    """polish_panel_gems.py as a module: it builds and exports when it is run, so its source without that last call,
    its export turned off (its build() then leaves the panel in the scene)."""
    path = os.path.join(HERE, "polish_panel_gems.py")
    source = open(path).read()
    head, tail = source.rsplit("\nbuild()", 1)
    assert not tail.strip(), "polish_panel_gems.py no longer ends with its build() call"
    module = types.ModuleType("polish_panel_gems")
    module.__file__ = path
    exec(compile(head, path, "exec"), module.__dict__)

    class NoExport:
        def __getattr__(self, name):
            return getattr(k, name)

        def finish(self, *args, **kwargs):
            pass
    module.k = NoExport()
    return module


live = load_live()
LIVE_TOP = live.UPRIGHT_TOP + 0.3 + 0.72 * live.GEM_RADIUS   # 6.61: the gems' tables
# The shards on the disc: (outline, shade, tilts about x and y in degrees), off the painting's lit spots (its columns from
# the left: x + 12, rows: 14 - y).
SHARDS = [([(-3.5, 9.4), (2.7, 9.8), (2.3, 6.7), (0.7, 5.3), (-0.5, 6.7), (-3.0, 6.1)], "bright", 24.0, -8.0),
          ([(-8.6, 5.0), (-5.4, 6.8), (-4.3, 4.3), (-6.7, 2.9)], "bright", 10.0, 14.0),
          ([(5.4, 5.7), (7.9, 6.4), (8.9, 3.9), (6.3, 3.3)], "lit", 12.0, -10.0),
          ([(-8.4, -2.1), (-5.0, -1.7), (-5.4, -4.3), (-7.0, -4.7)], "lit", -9.0, 12.0),
          ([(5.0, -1.8), (8.5, -2.9), (7.2, -5.1), (5.7, -4.2)], "bright", 13.0, -9.0),
          ([(-2.9, 2.2), (-2.0, 1.9), (-2.1, -0.9), (-3.1, -1.6)], "lit", 0.0, 16.0),
          ([(2.0, 0.6), (3.0, 1.9), (3.3, -1.3), (2.3, -2.3)], "grey", 6.0, -14.0),
          ([(9.0, 1.9), (10.7, 0.7), (10.1, -1.5), (8.5, -0.5)], "stone", 8.0, -12.0),
          ([(-2.2, -7.0), (1.5, -6.7), (0.7, -8.9), (-0.9, -8.6)], "stone", -12.0, 4.0),
          ([(-10.4, 1.4), (-8.4, 2.0), (-8.6, -0.6)], "grey", 6.0, 13.0)]
SHARD_THICK = 0.8
SHADES = {"bright": 0x0c, "lit": 0x0a, "grey": 0x09, "stone": 0x07}
# How the gems lie: (gem, its crack's normal, turned about z, tilted about y (degrees), how far the halves part).
GEMS_ASKEW = [(0, (1.0, 0.45, 0.0), 17.0, 14.0, 0.35), (1, (0.5, -1.0, 0.0), -21.0, -10.0, 0.25)]
# Rubble: (x, y, z, radius, seed, grey).
RUBBLE = [(-5.2, 4.6, 3.75, 0.95, 1.0, False), (-3.6, 6.8, 3.7, 0.6, 2.0, True), (-7.6, 2.8, 3.65, 0.55, 3.0, True),
          (-6.4, 6.6, 3.5, 0.5, 4.0, False), (5.0, -0.6, 3.9, 0.55, 5.0, True), (0.8, 0.2, 4.2, 0.5, 6.0, False),
          (10.8, -3.2, 0.35, 0.6, 7.0, True), (9.4, -7.0, 0.3, 0.45, 8.0, False), (-9.2, -7.4, 0.3, 0.5, 9.0, True),
          (2.4, -10.4, 0.3, 0.45, 10.0, False), (-11.0, 3.0, 0.3, 0.5, 11.0, True)]


def soot_field(c):
    """How sooted a point of the disc's top is: rays burnt out from the blast at its middle, heavier over the disc's
    lower part and where the upper left cushion was."""
    a = math.atan2(c.y - live.DISC_CENTRE[1], c.x - live.DISC_CENTRE[0])
    rays = wk.perlin(math.cos(a) * 2.2 + 1.0, math.sin(a) * 2.2, 0.7)
    low = 1.0 - smoothstep(-9.0, -3.0, c.y)
    hole = 1.0 - smoothstep(2.0, 5.0, math.hypot(c.x + 5.2, c.y - 4.5))
    return 0.55 * rays + 0.7 * low + 0.8 * hole


def build():
    options = k.args()
    live.build()   # the live panel (k.reset() first), not exported
    objects = {o.name: o for o in mk.meshes()}
    joint = bpy.data.materials["gems_joint@2"]
    burnt = wk.mat("gemswreck_burnt", 0x03, 0.05, 0.85)
    soot = wk.mat("gemswreck_soot", 0x04, 0.05, 0.8)
    gem_dark = wk.mat("gemswreck_gem", 0x73, 0.1, 0.25)
    gem_ember = wk.mat("gemswreck_gem_ember", 0x74, 0.1, 0.25, 0.25)
    shades = {key: wk.mat("gemswreck_" + key, index, 0.05, 0.75) for key, index in SHADES.items()}
    stone = shades["stone"]

    # The cross, its cap, the cushions and the bezels: blasted off.
    for name in list(objects):
        if name.startswith(("cushion", "upright", "arm", "cap", "groove", "bezel")):
            bpy.data.objects.remove(objects.pop(name))
    top = live.DISC_TOP
    for j, (outline, shade, tx, ty) in enumerate(SHARDS):
        area = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(outline, outline[1:] + outline[:1]))
        plate = mk.prism(f"shard{j}", outline if area > 0 else outline[::-1], 0.0, SHARD_THICK, shades[shade])
        mk.bevel(plate, 0.18, 1, 35)
        mk.apply(plate)
        cx, cy = sum(p[0] for p in outline) / len(outline), sum(p[1] for p in outline) / len(outline)
        lean = Matrix.Rotation(math.radians(tx), 4, "X") @ Matrix.Rotation(math.radians(ty), 4, "Y")
        plate.data.transform(Matrix.Translation((cx, cy, 0.0)) @ lean @ Matrix.Translation((-cx, -cy, 0.0)))
        low = min(v.co.z for v in plate.data.vertices)
        plate.data.transform(Matrix.Translation((0.0, 0.0, top - low - 0.35)))
        mk.shade(plate, 28)
        mk.paint(plate, lambda c, n, m=shades[shade]: m if n.z > 0.75 else stone if n.z > 0.2 else burnt)
    # (one splinter of the upright standing at the top, as high as the live model)
    splinter = mk.prism("splinter", [(-2.4, 8.7), (-0.9, 9.3), (-0.6, 8.6), (-2.2, 8.0)], top - 0.4, LIVE_TOP, shades["lit"])
    for v in splinter.data.vertices:
        if v.co.z > top and v.co.x < -1.5:
            v.co.z -= 1.5
    mk.bevel(splinter, 0.14, 1, 35)
    mk.shade(splinter, 28)
    mk.apply(splinter)
    wk.raise_to(splinter, LIVE_TOP)
    # The gems: split, askew, dark, each in a burnt seat broken open round it.
    for i, normal, turned, tilted, part in GEMS_ASKEW:
        gem, y = objects[f"gem{i}"], live.GEMS[i]
        middle = Vector((0.0, y, live.UPRIGHT_TOP + 0.3))
        gem.data.materials[0] = gem_ember if i else gem_dark
        gem.data.transform(Matrix.Translation(middle) @ Matrix.Scale(1.35, 4) @ Matrix.Translation(-middle))
        half = wk.split_piece(gem, tuple(middle), normal, gem.data.materials[0], f"gem{i}_half")
        n = Vector(normal).normalized()
        for obj, sign in ((gem, -1.0), (half, 1.0)):
            obj.data.transform(Matrix.Translation(n * part * sign))
            wk.turn([obj], middle, (0, 0, 1), turned)
            wk.turn([obj], middle, (0, 1, 0), tilted * (1.0 if sign > 0 else -0.6))
            obj.data.transform(Matrix.Translation((0, 0, -0.9)))
        seat = wk.rock(f"seat{i}", (0.0, y, top), (2.9, 2.5, 1.3), burnt, 21.0 + 5 * i, 2, 0.4)
        mk.shade(seat, 28)
    # Soot burnt in rays over the disc's top.
    disc = objects["disc"]
    wk.paint_field(disc, soot_field, [(-9.0, soot), (0.3, burnt), (0.75, joint)], only=lambda p: p.normal.z > 0.9)
    # Rubble where the blasts were and at the disc's foot.
    for j, (x, y, z, r, seed, grey) in enumerate(RUBBLE):
        lump = wk.rock(f"rubble{j}", (x, y, z), (r, r * 0.85, r * 0.6), stone if grey else burnt, seed, 1, 0.3)
        mk.apply(lump)
    wk.clip_below(mk.meshes())
    wk.finish("panel_gems_wreck", options, LIVE_TOP)


if __name__ == "__main__":
    build()
