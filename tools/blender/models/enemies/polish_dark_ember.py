"""The dark ember of TIME WAR and SQUADRON (sheet L sprite 118, 1x1: an 11 x 11 pod in the 12 x 14 cell; enemies 672 on
top and 722 on the ground; not animated), polished (2026-10-19; it replaces wave2_h.py's dark_ember()). models.cfg:
sprite l 118 dark_ember yaw=0 glow=6:0.3:123:-1:-1.5 (the lamp's glow added). No enemy shows the same pixels
elsewhere (sheet 5's sprite 19 is the same picture, but no enemy uses it).

As the sprite and its 4x upscale draw it: a pod of dark red glass (ramp 7, 0x70-0x76), a rounded block lying across
the sprite's diagonal, its long axis rising to the upper right (47 degrees; 11 x 8 pixels round column 6, row 7),
lit along its upper left edge; near that edge a small lamp glowing yellow-orange (0x79, 0x7b: columns 4-5 of row 5)
in a dark socket (0x70-0x71 below it, row 7).

The pod was a superellipsoid (a rounded block, its top crowned), a little uneven, dark red glowing faintly in its
own colour (the slanted camera sees much of it in shade), its upper rim a lighter red, glossy (roughness 0.22), the
lamp a glowing bead on a dome in a dark ring. Origin at the sprite's centre (pixel 6, 7); +Y up the sprite, +Z
towards the camera; the game centres it in height on its layer (it stands on z = 0).

A ROUGH LUMP, NOT A SWEET (2026-12-19, the critic's finding on rule 244: "a glossy smooth red capsule with a yellow
dot, like a sweet; the sprite is a dark rough lump with a small hot spot"; its neighbours molten_rock and ember are
rough rock). The same block on the same diagonal, its size and place kept, now a lump of rock: the superellipsoid
(a little less square) made uneven by smooth noise (lumps up to 0.55 of a pixel, a finer grain on them), fourteen
flat chips broken off it (CHIPS: every point beyond a plane a little inside the lump moved onto it: facets with
sharp edges, where the smooth pod had none), shaded smooth only across edges under 30 degrees. Matt (roughness 0.9,
no metal), a shade darker (0x70-0x74 where it was 0x70-0x75; its own glow 0.12 at most, 0.25 before) and mottled (a
noise in the shading, as the sprite's 0x72-0x75). The lamp is a hot spot in the rock, no bead and no dome: round the
same place the stone itself runs from red-hot (0x76) through orange (0x79) to a yellow core a pixel wide (0x7b,
glowing 1.4), in a shallow pit; models.cfg's glow stays where it is. The lump is made 7 % larger before its chips
are broken off (SWELL), so that the outline holds: silhouette overlap 0.898 (the smooth pod's 0.919; 0.814 without
the swell). One round on the board (export/critic/fixes/rocks/models/page_0243.png).

Replaces wave2_h.py's dark_ember() (the function and its ("dark_ember", dark_ember, [("L", 118, False)], E) entry in
MODELS, and the dark_ember line of the docstring): remove them so that they don't overwrite this model.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouette against
enemy_L.png), --preview <prefix>.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import mathutils.noise as noise
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
from polish_balls import preview, triangles  # noqa: E402
from polish_orb_red import band_split  # noqa: E402
from polish_sphere_nozzle import smoothstep  # noqa: E402

CENTRE = Vector((0.25, -0.45))
ANGLE = 47.0                 # the long axis, degrees from +X
HALF = Vector((5.45, 4.05, 2.4))  # half-length, half-width, half-height (its middle at z = HALF.z)
POWER = (2.8, 2.4)           # the plan's squareness, the section's
SWELL = 1.07                 # the lump made this much larger before its chips are broken off (they take that back)
CROWN = 0.45                 # its top bulges this much more in the middle
LAMP = Vector((-1.05, 1.45))  # the hot spot's middle in the top view
LAMP_RADIUS = 0.95           # how far its heat reaches (to a fifth of the middle's)
PIT = 0.14                   # how deep the hot spot lies in the rock
LUMPS, GRAIN = 0.55, 0.07    # the rock's unevenness: lumps, a finer grain (pixels)
CHIPS, CHIP_DEPTH = 14, (0.3, 0.8)   # flat chips broken off it: how many, how deep (pixels)
SEED = 118

# The shading bands of the rock: (lowest value, palette index, emission strength in the palette colour); from 1.15
# up the hot spot's (the value there is the shading plus HEAT times the heat).
HEAT = 2.2
BANDS = [(-9.0, 0x70, 0.0), (0.24, 0x71, 0.03), (0.44, 0x72, 0.06), (0.66, 0x73, 0.09), (0.86, 0x74, 0.12),
         (1.15, 0x76, 0.35), (1.7, 0x79, 0.9), (2.3, 0x7b, 1.4)]


def local(p):
    """A point in the pod's frame: along its long axis, across it."""
    a = math.radians(ANGLE)
    d = Vector((p.x - CENTRE.x, p.y - CENTRE.y))
    return Vector((d.x * math.cos(a) + d.y * math.sin(a), -d.x * math.sin(a) + d.y * math.cos(a)))


def pod_point(d):
    """The pod's surface in the unit direction d (its own frame: x along, y across, z up), as a superquadric."""
    px, py = POWER
    # Plan: |x/a|^px + |y/b|^px; section: combined with z by py.
    a, b, c = HALF
    plan = (abs(d.x) / a) ** px + (abs(d.y) / b) ** px
    r = 1.0 / ((plan ** (py / px)) + (abs(d.z) / c) ** py) ** (1.0 / py)
    p = d * r
    if p.z > 0:
        u = (p.x / a) ** 2 + (p.y / b) ** 2
        p.z += CROWN * max(0.0, 1 - u)
    return p


def chip_planes():
    """The chips: planes (unit normal, how deep under the lump's farthest point that way), most of them looking up
    and to the sides, where the camera sees them (seeded)."""
    rng = random.Random(SEED)
    out = []
    while len(out) < CHIPS:
        n = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.25, 1)))
        if 0.3 < n.length < 1.0:
            out.append((n.normalized(), rng.uniform(*CHIP_DEPTH)))
    return out


def build_pod(m):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    rot = Matrix.Rotation(math.radians(ANGLE), 3, "Z")
    light = Vector((-0.55, 0.55, 0.63)).normalized()   # the sprite's light, from the upper left
    for v in bm.verts:
        d = v.co.normalized()
        p = pod_point(d) * SWELL
        # A lump of rock: uneven (lumps, a finer grain on them), not the smooth pod.
        p += d * (LUMPS * (0.7 * noise.noise(d * 1.5 + Vector((4.0, 1.0, 7.0))) +
                           0.3 * noise.noise(d * 3.4 + Vector((2.0, 9.0, 5.0)))) +
                  GRAIN * noise.noise(p * 2.1 + Vector((7.0, 3.0, 1.0))))
        v.co = rot @ p + Vector((CENTRE.x, CENTRE.y, HALF.z))
    # Chips broken off it: every point beyond a plane moved onto it (flat facets with sharp edges).
    for n, depth in chip_planes():
        reach = max(n.dot(v.co) for v in bm.verts) - depth
        for v in bm.verts:
            over = n.dot(v.co) - reach
            if over > 0:
                v.co -= n * over
    # The hot spot: a shallow pit.
    heat = {}
    for v in bm.verts:
        r = (Vector((v.co.x, v.co.y)) - LAMP).length / LAMP_RADIUS
        h = math.exp(-1.6 * r * r) if v.co.z > HALF.z else 0.0
        heat[v] = h * (1.0 + 0.25 * noise.noise(v.co * 2.3))
        v.co.z -= PIT * h
    bm.normal_update()
    values = []
    for v in bm.verts:
        n = v.normal
        # Shade: lighter where it faces the sprite's light, darker underneath, mottled; hot round the lamp's place.
        shade = 0.42 + 0.46 * n.dot(light) - 0.25 * smoothstep(0.2, -0.4, n.z)
        shade += 0.13 * noise.noise(v.co * 0.9 + Vector((1.0, 6.0, 3.0))) + 0.06 * noise.noise(v.co * 2.6)
        values.append(min(shade, 0.98) + HEAT * heat[v])
    mesh = bpy.data.meshes.new("pod")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("pod", mesh)
    bpy.context.scene.collection.objects.link(obj)
    band_split(obj, values, [(lowest, m[index]) for lowest, index, _ in BANDS])
    return k.smooth(obj, 30)


def build():
    options = k.args()
    outdir = options.get("outdir", os.path.join(HERE, "..", "..", "..", "..", "assets", "models", "enemies"))
    k.reset()
    pal = k.level_palette()
    m = {index: k.material(f"ember_{index:x}", palette=index, metallic=0.0, roughness=0.9,
                           emission=pal[index] if glow > 0 else None, emission_strength=glow)
         for _, index, glow in BANDS}
    build_pod(m)
    used = {mat.name for obj in bpy.context.scene.objects if obj.type == "MESH" for mat in obj.data.materials}
    print("== dark_ember (L 118): %d triangles, %d materials: %s" % (triangles(), len(used), ", ".join(sorted(used))))
    if "check" in options:
        k.check_silhouette(os.path.join(options["check"], "enemy_L.png"), 118, large=False)
    bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
    path = os.path.join(outdir, "dark_ember.glb")
    k.export(path)
    print("%s: %d bytes" % (path, os.path.getsize(path)))
    if "preview" in options:
        preview(options["preview"] + "dark_ember", size=(12, 14), distance=0.5)


if __name__ == "__main__":
    build()
