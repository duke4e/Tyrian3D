"""Armour ingot (the coins sheet's sprites 127, 129 and 131: values 20002, 20004 and 20008, the armour the ship that
comes when the player's armour runs low leaves (enemy 560); 2x2, 24 x 28 pixels, not animated), polished
(2026-10-20; it replaces ingot.py's tipped bar). models.cfg: sprite coins 127/131 ingot spin=1.5 color=sprite,
sprite coins 129 ingot_banded spin=1.5.

131 is 127 in ramp 3 (blue) instead of ramp 0 (grey), a few shades lighter (its pixels in the same places); 129 is
drawn differently (a brown bar, ramp 10, with grey bands round it, ramp 0). color=sprite gives the grey model the
ramp most of each sprite's pixels are in: 127 grey, 131 blue (129 showed as a plain brown ingot so until
2026-12-19: it has a model of its own now, ingot_banded, below).
The sprites' dark pixels below and right of the bar (palette 0x40 and 0xa1) are its shadow on the ground: left
out (the game draws the model's own shadow).

As the sprite and its 4x upscales draw it: a cast metal bar lying across the screen at a slant (about 16 x 9
pixels), its top a narrow lit strip, its sides sloping, its long side towards the lower right dark.

A cast ingot: a bar with sloping sides and ends (BOTTOM, TOP, HEIGHT), its edges rounded and lighter (bevel); on
its top a stamped mark: a recessed cartouche with a raised shield in it (the armour it brings). Glossy, half
metallic. Palette shades of ramp 0 without emission (polish_item_kit): color=sprite gives them the sprite's ramp.

The bar is centred on the origin (the sprite draws it about 1.5 pixels left of and half a pixel above the sprite's
centre, its long axis 44 degrees from the screen's horizontal: the check turns and moves it so), so that it turns
in place (spin). It is a little wider than the sprite's bar seen from straight above (the sprite draws its lower
right side too).

2026-12-19, the critic's finding (rule 76, MACES: "one flat putty-tan matt bar with a pressed panel and a small
stamp; reads as a wall switch or a bar of soap"; wanted: the sprite's dark middle band and a metal material with a
highlight along its edges, in the sprite's colours): ingot_banded, coins 129's own model, in its own colours (no
color=sprite: the sprite is in two ramps, and color=sprite gives a model one).
- As the sprite draws it: a tan bar (ramp 10: its top 0xa9-0xad, the long side towards the viewer 0xa5-0xa8, the
  dark side 0xa2-0xa5) with two grey steel straps round it (ramp 0: shades 5-9 across the top with 0x0b where they
  catch the light, 1-3 down the dark side), tan between them and at both ends. At the game's size the straps read
  as one dark band across the bar's middle.
- The model: the same bar (BOTTOM, TOP, HEIGHT) as a casting: its faces a little full (CROWN, BULGE) and its edges
  broadly rounded (BANDED_ROUND, in the lightest tan), so that some of each face always mirrors the game's sun and
  the edges carry a highlight all round; the plain ingot's faces are flat, and the game makes a material with a
  large flat face rough (render_gpu_3d.c find_flat_plates), which is what showed matt. No cartouche and no stamp
  (the sprite has none). Two steel straps (STRAPS: the bar's surface grown by STRAP_RISE and cut to the strap's
  width, their shoulders rounded and lighter).
- 8 materials; the silhouette overlap 0.846 at the sprite's place (the plain ingot's 0.823: both a little wider
  than the sprite's bar, see above). On the critic's board the bar's tan averages (124, 107, 88) beside the
  sprite's (103, 85, 68), the straps (78, 80, 76) beside (90, 89, 88).
- The plain ingot (127 and 131) is as it was: this script writes the same ingot.glb.

Options after "--": --outdir <dir> (default assets/models/items), --check <sheets dir> (the silhouette against
coins.png, its shadow left out), --preview <prefix>, --only <name,...>, --ramp <0-15> (the plain ingot built in
that ramp, written as _r<ramp>).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_item_kit as kit  # noqa: E402
from polish_item_kit import k  # noqa: E402

# The bar: half its length and width at the bottom and at the top, its height; its edges' rounding.
BOTTOM = (8.3, 4.8)
TOP = (6.4, 3.0)
HEIGHT = 4.4
ROUND = 0.45
# The stamp: a cartouche (half sizes, corner radius, depth) with a shield in it (half width, top and point
# measured from the cartouche's middle, how far it stands out of the cartouche's floor).
CARTOUCHE = (3.5, 1.75, 0.8, 0.32)
SHIELD = (1.25, 1.25, -1.45, 0.26)
# The sprite's shadow pixels, left out of the check; where the sprite draws the bar's middle.
SHADOW = (0x40, 0xa1)
SPRITE_CENTRE = (-1.4, 0.4)
# For the silhouette check, the bar is turned as the sprite draws it (degrees about Z).
SPRITE_TURN = 44.0

SHADES = {"top": 11, "side": 9, "end": 8, "bottom": 4, "edge": 12, "recess": 8, "emblem": 13}
METAL = dict(metallic=0.5, roughness=0.3)
FINISH = {"edge": dict(metallic=0.5, roughness=0.22), "emblem": dict(metallic=0.5, roughness=0.22),
          "recess": dict(metallic=0.4, roughness=0.45)}


def bar(mats):
    """The bar: a convex solid from its six faces, its edges rounded."""
    (lb, wb), (lt, wt), h = BOTTOM, TOP, HEIGHT
    planes, keys = [], []
    for sign in (1, -1):
        planes.append(kit.general((0.0, sign * h, wb - wt), (0.0, sign * wb, 0.0)))
        keys.append("side")
        planes.append(kit.general((sign * h, 0.0, lb - lt), (sign * lb, 0.0, 0.0)))
        keys.append("end")
    planes += [kit.flat(h), kit.flat(0.0, below=True)]
    keys += ["top", "bottom"]
    obj = kit.solid("ingot", planes, keys, mats)
    kit.drop_parts(obj)
    kit.bevel(obj, ROUND, segments=2, angle=30.0, mat=mats["edge"])
    return kit.weighted(obj, 30.0)


def rounded_rect(hx, hy, r, segments=6):
    pts = []
    for cx, cy, a0 in ((hx - r, hy - r, 0), (-hx + r, hy - r, 90), (-hx + r, -hy + r, 180), (hx - r, -hy + r, 270)):
        for i in range(segments + 1):
            a = math.radians(a0 + 90.0 * i / segments)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def shield_outline(half, top, point, segments=8):
    """A heater shield, counter-clockwise: a flat top, straight sides down to y = 0, curving in to the point
    (point < 0)."""
    pts = [(half, top), (-half, top), (-half, 0.0)]
    for i in range(1, segments):  # the left curve down to the point
        a = math.radians(90.0 * i / segments)
        pts.append((-half * math.cos(a), point * math.sin(a)))
    pts.append((0.0, point))
    for i in range(segments - 1, 0, -1):  # the right curve up from it
        a = math.radians(90.0 * i / segments)
        pts.append((half * math.cos(a), point * math.sin(a)))
    pts.append((half, 0.0))
    return pts


# --- The banded ingot (coins 129) ------------------------------------------------------------------------------

# Its colours: the bar's ramp (the sprite's tan) and shades, the straps' (ramp 0, the sprite's greys).
BANDED_RAMP, STRAP_RAMP = 10, 0
BANDED_SHADES = {"top": 11, "side": 7, "end": 7, "bottom": 4, "edge": 13}
BANDED_FINISH = {"top": dict(metallic=0.45, roughness=0.3), "side": dict(metallic=0.45, roughness=0.34),
                 "end": dict(metallic=0.45, roughness=0.34), "bottom": dict(metallic=0.4, roughness=0.5),
                 "edge": dict(metallic=0.5, roughness=0.2)}
STRAP_SHADES = {"strap": 8, "strap_edge": 11, "strap_under": 6}
# (strap_under: the straps' flat faces, which are their cuts, hidden in the bar but for the shoulders' foot, and
# their undersides. They have a material of their own, because the game makes a material rough all over once it
# has a large flat face, and the straps' rounded outsides are to stay glossy.)
STRAP_FINISH = {"strap": dict(metallic=0.75, roughness=0.26), "strap_edge": dict(metallic=0.6, roughness=0.2),
                "strap_under": dict(metallic=0.6, roughness=0.5)}
# The bar's faces are cast a little full, so that some of each always mirrors the game's sun (a flat face mirrors
# it at one angle only, and the game makes large flat faces rough: render_gpu_3d.c find_flat_plates): the top's
# crown (its height in the middle), the sides' and ends' bulge; its edges' rounding; the grid its faces are cut in.
CROWN, BULGE = 0.45, 0.35
BANDED_ROUND = 0.9
GRID = 10
# The straps: their middles along the bar, half their width, how far they stand out of the bar, their shoulders'
# rounding.
STRAPS = (-2.7, 2.7)
STRAP_HALF, STRAP_RISE, STRAP_ROUND = 1.2, 0.3, 0.13


def cast_point(u, v, t, grow=0.0):
    """The cast bar's surface: u and v from -1 to 1 along and across it, t from 0 (its bottom) to 1 (its top); grown
    outwards by grow (the straps round it)."""
    (lb, wb), (lt, wt), h = BOTTOM, TOP, HEIGHT
    belly = 1.0 - (2.0 * t - 1.0) ** 2
    x = u * (lb + (lt - lb) * t + grow + BULGE * belly * (1.0 - v * v))
    y = v * (wb + (wt - wb) * t + grow + BULGE * belly * (1.0 - u * u))
    z = h * t + grow * (2.0 * t - 1.0) + CROWN * (1.0 - u * u) * (1.0 - v * v) * t
    return x, y, z


def cast_bar(name, mats, grow=0.0, rounding=BANDED_ROUND, keys=("end", "side", "top", "bottom")):
    """The bar as a casting: a box cut in a grid and laid on cast_point's surface, its edges rounded (mats["edge"])."""
    end, side, top, bottom = keys
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=GRID - 1, use_grid_fill=True)
    bm.normal_update()
    kinds = []
    for f in bm.faces:
        n = f.normal
        kinds.append(end if abs(n.x) > 0.5 else side if abs(n.y) > 0.5 else top if n.z > 0.5 else bottom)
    for vert in bm.verts:
        vert.co = cast_point(vert.co.x, vert.co.y, (vert.co.z + 1.0) / 2.0, grow)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = kit.from_bmesh(name, bm)
    for poly, kind in zip(obj.data.polygons, kinds):
        poly.material_index = kit.slot_of(obj, mats[kind])
    kit.bevel(obj, rounding, segments=3, angle=30.0, harden=False, mat=mats["edge"])
    return k.smooth(obj, 35.0)


def strap(name, at, mats):
    """A steel strap round the bar at x = at: the bar grown by STRAP_RISE, cut to the strap's width, its shoulders
    rounded."""
    keys = dict(end=mats["strap"], side=mats["strap"], top=mats["strap"], bottom=mats["strap_under"],
                edge=mats["strap"])
    obj = cast_bar(name, keys, grow=STRAP_RISE, rounding=BANDED_ROUND + STRAP_RISE * 0.4)
    under = kit.slot_of(obj, mats["strap_under"])
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    # What is beyond each of the two planes goes, the cut is closed.
    for x, sign in ((at - STRAP_HALF, -1.0), (at + STRAP_HALF, 1.0)):
        cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                                     plane_co=(x, 0.0, 0.0), plane_no=(sign, 0.0, 0.0), clear_outer=True)
        fill = bmesh.ops.edgeloop_fill(bm, edges=[e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
        for face in fill["faces"]:
            face.material_index = under
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    kit.bevel(obj, STRAP_ROUND, segments=2, angle=50.0, harden=False, mat=mats["strap_edge"])
    return k.smooth(obj, 40.0)


def build_banded(opts):
    """coins 129: the bar in the sprite's tan with two steel straps round it."""
    k.reset()
    mats = {key: kit.shade(f"ingot_banded_{key}", v, BANDED_RAMP, **BANDED_FINISH[key])
            for key, v in BANDED_SHADES.items()}
    mats.update({key: kit.shade(f"ingot_banded_{key}", v, STRAP_RAMP, **STRAP_FINISH[key])
                 for key, v in STRAP_SHADES.items()})
    parts = [cast_bar("ingot_banded", mats)]
    parts += [strap("strap%d" % i, at, mats) for i, at in enumerate(STRAPS)]
    bpy.context.view_layer.update()
    low, high = kit.bounds(parts)
    # Centred in height (the game centres it anyway).
    kit.transform(parts, Matrix.Translation((0.0, 0.0, -(low.z + high.z) / 2)))
    kit.finish(opts, "ingot_banded", parts, 129, large=True, skip=SHADOW, distance=0.8, shift=SPRITE_CENTRE,
               turn=SPRITE_TURN, label="ingot_banded turned %g degrees (coins 129, its shadow left out)" % SPRITE_TURN)


def build():
    opts = kit.options()
    ramp, _ = kit.ramp_of(opts)
    if kit.wanted(opts, "ingot_banded") and "ramp" not in opts:  # (its colours are its own: no other ramp)
        build_banded(opts)
    if not kit.wanted(opts, "ingot"):
        return
    k.reset()
    mats = {key: kit.shade(f"ingot_{key}", v, ramp, **FINISH.get(key, METAL)) for key, v in SHADES.items()}
    body = bar(mats)
    hx, hy, r, depth = CARTOUCHE
    cut = kit.prism("cartouche", rounded_rect(hx, hy, r), HEIGHT - depth, HEIGHT + 1.0, mats["recess"])
    kit.boolean(body, [cut], "DIFFERENCE")
    half, top, point, rise = SHIELD
    emblem = kit.prism("shield", shield_outline(half, top, point), HEIGHT - depth - 0.1, HEIGHT - depth + rise,
                       mats["emblem"])
    kit.bevel(emblem, 0.1, segments=1, angle=30.0)
    kit.flat_shade(emblem)
    parts = [body, emblem]
    # Centred in height (the game centres it anyway).
    kit.transform(parts, Matrix.Translation((0.0, 0.0, -HEIGHT / 2)))
    kit.finish(opts, "ingot", parts, 127, large=True, label="ingot turned %g degrees (coins 127, its shadow left out)"
               % SPRITE_TURN, skip=SHADOW, distance=0.8, shift=SPRITE_CENTRE, turn=SPRITE_TURN)


if __name__ == "__main__":
    build()
