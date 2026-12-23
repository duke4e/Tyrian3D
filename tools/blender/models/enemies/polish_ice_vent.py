"""The vent in the ice of CAMANIS, ICESECRET and DEEP ICE (sheet 7 sprite 55, 2x2: 24 x 28 pixels; enemy 84 of episodes
3, 4 and 6, ground layer; its animation 55, 55, 93, 131, 93, 55... flares the orb when it fires), polished (2026-10-19;
it replaces wave3_ac.py's ice_vent(), a pixel heightfield of the whole crater with three stacked balls). models.cfg:
model ice_vent / ice_vent_93 / ice_vent_131 ... origin; sprite 7 55 ice_vent yaw=0 ...; frame 7 93 ice_vent_93;
frame 7 131 ice_vent_131.

As the sprite and its upscales draw it: a red-hot orb (columns 8-15 of rows 7-14) in a pit, its yellow-white core at
its upper left, a dark, heat-tinted rim round it (the sprite's greys, browns and dull pinks of columns 7-16), a lip of
white ice round the pit (rows 15-16 below it), and light ridges of ice running out from the lip, down and to the
sides, with dark cracks between them. The rest of the 24 x 28 sprite is CAMANIS' ice plateau, the map's ground: the
model leaves it out (the 3D ground shows it), so its silhouette covers only the vent, not the sprite's whole cell.

Built as a ring of ice round the orb with claws reaching out of it (see below); their feet go on down to z = -SKIRT,
so no gap shows if the model stands above the terrain (models drawn at their origin stand at the ground enemies' layer
height, about 4 pixels up; height=-4 on the sprite line sets it on the terrain and buries them). The orb sits half sunk
in the ring, its colours cut in along smooth lines (a hot core at its upper left, an orange band round it, red beyond),
glowing in them. The frames 93 and 131 only make the orb hotter (the rim stays): the frame models are the same mesh, the
orb's materials orange with a pale glare (93) and white-hot (131); no other enemy uses those sprites.

The claws (2026-12-23, the critic of the views in CAMANIS: "the red eye in white ice claws in 2D, a manhole cover in 3D"):
the low cone read as a round plate, and it was the map's own ice again. It is gone. The orb sits in a broken ring of white
ice (lip()), and eight long claws of ice (CLAWS) reach out of the ring where the sprite's white ridges run, highest at
the ring, sharp crested, tapering down to points a pixel over the ground (on it, the terrain's own relief buried them in
CAMANIS: only stubs showed round the orb), and glow a little in their own white, as the ice under them is as pale.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up from the ground (z = 0); origin at
the sprite's centre (pixel 12, 14): its column c, row r is (c + 0.5 - 12, 13.5 - r).

Replaces wave3_ac.py's ice vent: remove its section (VENT, ORB, ORB_R, pixel_relief(), which only the vent used, and
ice_vent() with its @a.model("ice_vent", ...) registration), the vent's lines in its docstring and the imports only
it used (math, bmesh, bpy, and k from wave3_ac_kit); and wave3_ac_art.py's CRATER and CRATER_HOT (nothing else reads
them).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouette against
enemy_7.png), --preview <prefix> (top and 3/4 views of each frame's model).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402

CENTRE = (0.0, 3.0)             # the orb's middle (the sprite's columns 8-15, rows 7-14)
ORB_R, ORB_Z = 4.0, 1.75       # its radius and the height of its middle
SKIRT = 4.2                     # how far the ring and the claws go down under the ground
# The ice claws round the orb: from (direction, distance) at the ring to (direction, distance) at the point (degrees, 0
# right and 90 up the screen; from the orb's middle), their height and half-width at the ring.
CLAWS = [(-114.0, 4.7, -122.0, 13.2, 3.4, 1.7), (-66.0, 4.7, -56.0, 12.8, 3.3, 1.65), (-24.0, 4.8, -36.0, 11.4, 2.8, 1.4),
         (18.0, 4.8, 10.0, 10.8, 2.9, 1.4), (58.0, 4.8, 47.0, 9.9, 2.5, 1.25), (124.0, 4.8, 134.0, 10.1, 2.5, 1.25),
         (166.0, 4.8, 172.0, 11.0, 2.9, 1.4), (206.0, 4.8, 214.0, 11.2, 2.8, 1.4)]
CLAW_FOOT = 1.2                 # how high over the ground the claws' points end
# The orb's colours by frame: its body, the band round its core, the core, and their emission strengths; the core's
# direction (from the middle, towards the upper left) and the band's and core's reach (cosine of the angle).
CORE_DIR = Vector((-0.55, 0.45, 0.7)).normalized()
FRAMES = {
    55: dict(body=0x75, band=0x79, core=0x7c, strengths=(1.0, 1.5, 2.2), reach=(0.55, 0.86)),
    93: dict(body=0x79, band=0x7b, core=0x4d, strengths=(1.4, 1.8, 1.6), reach=(0.35, 0.8)),
    131: dict(body=0x7c, band=0x7e, core=0x7f, strengths=(1.8, 2.2, 2.6), reach=(0.1, 0.55)),
}


def polar(angle, r):
    a = math.radians(angle)
    return Vector((r * math.cos(a), r * math.sin(a), 0.0))


def lip(m, radius=5.3, height=2.0, gap=lambda theta: 0.0):
    """The ring of ice round the orb: its height uneven round it (and broken down where gap() is 1), scorched on the
    inside, its foot under the ground."""
    cx, cy = CENTRE
    section = [(-1.5, -SKIRT), (-1.4, 0.1), (-0.8, 0.5), (-0.35, 0.9), (0.05, 1.0), (0.45, 0.84), (0.85, 0.45), (1.15, 0.0),
               (1.25, -SKIRT)]
    count, rings = 72, []
    for i in range(count):
        theta = 2 * math.pi * i / count
        h = height * (1.0 + 0.16 * math.sin(3 * theta + 0.7) + 0.12 * math.sin(7 * theta + 2.1)) * (1.0 - 0.75 * gap(theta))
        r = radius + 0.14 * math.sin(5 * theta + 1.3)
        rings.append([Vector((cx + (r + dr) * math.cos(theta), cy + (r + dr) * math.sin(theta), z * h if z >= 0 else z))
                      for dr, z in section])
    verts = [p for ring in rings for p in ring]
    n = len(section)
    faces = [(i * n + j, ((i + 1) % count) * n + j, ((i + 1) % count) * n + j + 1, i * n + j + 1)
             for i in range(count) for j in range(n - 1)]
    obj = k.mesh_object("lip", verts, faces, m["ice_light"])
    k.recalc_normals(obj)
    if sum(p.normal.z for p in obj.data.polygons) < 0:
        obj.data.flip_normals()
    slots = [mk.slot_of(obj, m[key]) for key in ("scorch_hot", "scorch_hot", "scorch", "ice_white", "ice_white", "ice_white",
                                                 "ice_light", "ice_light")]
    for i, poly in enumerate(obj.data.polygons):
        poly.material_index = slots[i % (n - 1)]
    return k.smooth(obj, 50)


def claw(m, name, a0, r0, a1, r1, height, half, until=1.0):
    """One claw of ice, from the ring out to its point on the ground, sharp crested (broken off at until, 0-1)."""
    cx, cy = CENTRE
    p0, p1 = polar(a0, r0), polar(a1, r1)
    across = Vector((-(p1 - p0).y, (p1 - p0).x, 0.0)).normalized()
    bend = 0.5 if a1 > a0 else -0.5
    count, rings = 12, []
    for i in range(count):
        t = until * i / count
        middle = Vector((cx, cy, 0.0)) + p0.lerp(p1, t) + across * bend * math.sin(math.pi * t)
        w, h = half * (1.0 - t) ** 0.75, height + (CLAW_FOOT - height) * t ** 1.7
        rings.append([middle + across * (w * x) + Vector((0, 0, h * z if z >= 0 else z))
                      for x, z in ((1.25, -1.0), (1.0, 0.0), (0.62, 0.6), (0.0, 1.0), (-0.62, 0.6), (-1.0, 0.0), (-1.25, -1.0))])
    if until < 1.0:
        obj = k.loft(name, rings, m["ice_light"])
    else:
        obj = k.loft(name, rings, m["ice_light"], end_point=tuple(Vector((cx, cy, CLAW_FOOT - 0.1)) + p1))
    k.recalc_normals(obj)
    mk.paint(obj, lambda c, n: m["ice_white"] if n.z > 0.45 and n.dot(Vector((-0.5, 0.4, 0.75))) > 0.3 else None)
    return k.smooth(obj, 24)


def orb(m, frame):
    """The orb, half sunk in the pit: a red-hot ball, its colours cut in along smooth lines round its core."""
    cx, cy = CENTRE
    f = FRAMES[frame]
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=36, v_segments=18, radius=1.0)
    for v in bm.verts:
        v.co = Vector((cx + v.co.x * ORB_R, cy + v.co.y * ORB_R * 0.96, ORB_Z + v.co.z * ORB_R * 0.92))
    lo, hi = f["reach"]

    def heat(v):
        d = (v.co - Vector((cx, cy, ORB_Z))).normalized()
        return d.dot(CORE_DIR)
    values = {v: heat(v) for v in bm.verts}
    mk.split_along(bm, values, lo)
    values = {v: heat(v) for v in bm.verts}
    mk.split_along(bm, values, hi)
    bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 4])
    mesh = bpy.data.meshes.new("orb")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("orb", mesh)
    bpy.context.scene.collection.objects.link(obj)
    for key in ("orb_body", "orb_band", "orb_core"):
        obj.data.materials.append(m[key])
    for poly in obj.data.polygons:
        h = (Vector(poly.center) - Vector((cx, cy, ORB_Z))).normalized().dot(CORE_DIR)
        poly.material_index = 2 if h > hi else 1 if h > lo else 0
    k.smooth(obj, 70)
    return obj


def materials(frame):
    glow = k.level_palette()
    f = FRAMES[frame]
    sb, sn, sc = f["strengths"]
    return {
        "ice_light": k.material("vent_ice_light", palette=0x3c, metallic=0.0, roughness=0.35, emission=glow[0x3c],
                                emission_strength=0.2),
        "ice_white": k.material("vent_ice_white", palette=0x3f, metallic=0.0, roughness=0.3, emission=glow[0x3f],
                                emission_strength=0.38),
        "scorch": k.material("vent_scorch", palette=0xa6, metallic=0.2, roughness=0.5),
        "scorch_hot": k.material("vent_scorch_hot", palette=0x46, metallic=0.1, roughness=0.45, emission=glow[0x46],
                                 emission_strength=0.5),
        "orb_body": k.material("vent_orb_%d" % frame, palette=f["body"], metallic=0.0, roughness=0.3,
                               emission=glow[f["body"]], emission_strength=sb),
        "orb_band": k.material("vent_orb_band_%d" % frame, palette=f["band"], metallic=0.0, roughness=0.25,
                               emission=glow[f["band"]], emission_strength=sn),
        "orb_core": k.material("vent_orb_core_%d" % frame, palette=f["core"], metallic=0.0, roughness=0.2,
                               emission=glow[f["core"]], emission_strength=sc),
    }


def build():
    options = k.args()
    out = mk.outdir(options)
    for frame, name in ((55, "ice_vent"), (93, "ice_vent_93"), (131, "ice_vent_131")):
        k.reset()
        m = materials(frame)
        lip(m)
        for i, spec in enumerate(CLAWS):
            claw(m, f"claw{i}", *spec)
        orb(m, frame)
        objects = mk.meshes()
        bpy.context.scene.view_settings.view_transform = "Standard"
        if "check" in options and frame == 55:
            sheet = os.path.join(options["check"], "enemy_7.png")
            mk.compare("ice_vent (7 55; the sprite's whole cell is ice)", mk.coverage(objects, 24, 28),
                       k.sprite_mask(sheet, 55))
        mk.report(name, objects, os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, objects)


if __name__ == "__main__":
    build()
