"""GEM WAR's gem bud (sheet V 38 green; also V 19 blue and V 57 red: 1x1, 12 x 14 pixels), polished
(2026-10-18; it replaces wave2_g.py's low-poly gem).

A cut gem, a rhombus from above (its corners up, down and to the sides, as the sprite draws it),
held up on a short stem like a flower bud: the stem rises from the ground below the gem's lower
corner (the sprite's stub at rows 12-13) and curves in under it to the culet, where four small
sepals cup the gem. The gem has a small bright table, a crown in two tiers of facets with a narrow
bright facet along each of the four ridges that run from the table to the corners (the sprite's
light cross), a dark bezel and girdle round its edge (the sprite's dark outline) and a deeper
pavilion under it.

All its materials are palette shades of the green ramp (2): the game gives the model each sprite's
ramp (models.cfg: color=sprite; V 19 blue 3, V 38 green 2, V 57 red 4), keeping the shades (index
& 15): table 15, ridges 13, crown 12 and 11 (a shade lower on the facets facing the sun), pavilion
10 (its ridges 12), bezel and girdle 8, stem 8, sepals 9.

The gem's colours, 2026-12-19 (the critic's finding: "white and dark facets", the green and the blue
bud pale where the sprites are evenly saturated with only a small glint). The sprite (V 38) is shade
8 round its edge, 10 inside that, 11 to 13 over its middle, with a streak of 14 and 15 four pixels
long; it has no dark side. The model's crown was shade 13 (and 14 on the ridges), which in the green
and the blue ramp is cream and near white, on facets as steep as 46 and 51 degrees: the one facing
the game's sun (from the upper left, about 50 degrees up: SUN) showed white, the one turned from it,
which that sun doesn't reach (the game's light has next to no ambient part), near black. Now:
- the crown in the sprite's own shades, 12 and 11, the ridges 13; only the small table stays white;
- every facet is painted by how it faces the sun (FACING): the lit facets a shade lower, and the
  others glow in their own colour by as much as the sun leaves out (GLOW: 0.4 for the facets half
  turned away, 0.9 for those turned away; well under what the game's bloom burns out), so the gem
  shows its colour all round, as the sprite draws it. A palette material's emission takes the
  sprite's ramp as its surface does (the game scales it by the frame's colour over the model's own:
  render_gpu_3d.c, palette_emission_of), so the glow is blue on the blue bud and red on the red one.
On the critic's board the green bud went from a mean of (86, 108, 71), 30% of it darker than 0.3 of
full, to (109, 142, 87) and 12% (the stem, which was not changed), beside its sprite's (124, 153, 100)
and 4%; the blue one from (75, 96, 109) to (87, 120, 140) beside (105, 136, 156).

usage: Blender -b --python polish_gem_bud.py -- [--out <file.glb>] [--preview <prefix>]
       [--sheets <TYR3D_EXTRACT sheets directory>]   (--sheets: print the silhouette overlap)
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
import tyrkit as k  # noqa: E402

CX, CY = 0.0, -0.5   # the gem's middle (between the sprite's columns 5 and 6, on row 7)
# The game's sun as the model sees it (towards it: from the upper left, about 50 degrees up) and how a
# facet is painted by its normal's share of it: "lit" above the first number, "shade" below the second,
# "side" between; each one's glow in its own colour (the light the sun leaves out).
SUN = Vector((-0.458, 0.458, 0.763))
FACING = (0.8, 0.3)
GLOW = {"lit": 0.1, "side": 0.4, "shade": 0.9}
RIDGE = 0.085        # each ridge's narrow facet, as a fraction of the gem's edge on each side

# The gem from the culet (a point) up: its cross-sections (height z, half-diagonal a) and the bands
# of facets between them; the last cross-section is the table's edge.
CULET_Z = 1.7
RINGS = [(2.9, 3.4), (4.1, 5.25), (4.65, 5.25), (4.95, 4.25), (5.9, 3.15), (7.15, 1.45)]
BANDS = ["pavilion", "girdle", "girdle", "crown_low", "crown_high"]
PAVILION_SLOPE = math.atan2(RINGS[0][0] - CULET_Z, RINGS[0][1] / math.sqrt(2))  # the lower pavilion's


def rhombus(a, z):
    """A cross-section of the gem: its corners east, north, west and south at half-diagonal a, each
    cut by a ridge's narrow facet: 8 points, counter-clockwise from above, the two of each corner
    in a row (east first)."""
    corners = [Vector((a, 0)), Vector((0, a)), Vector((-a, 0)), Vector((0, -a))]
    t = RIDGE * a * math.sqrt(2)
    out = []
    for i, c in enumerate(corners):
        prev, nxt = corners[i - 1], corners[(i + 1) % 4]
        for p in (c + (prev - c).normalized() * t, c + (nxt - c).normalized() * t):
            out.append(Vector((CX + p.x, CY + p.y, z)))
    return out


def gem(mats):
    """The gem: one flat-faceted mesh. mats: {material name: material}."""
    rings = [rhombus(a, z) for z, a in RINGS]
    n = 8
    vertices = [v for r in rings for v in r]
    culet = len(vertices)
    vertices.append(Vector((CX, CY, CULET_Z)))
    faces, face_mats = [], []

    def idx(r, s):
        return r * n + s % n

    def mat(band, s):
        ridge = s % 2 == 0  # even sectors join a corner's two points: a ridge's narrow facet
        if band == "girdle":
            return "girdle"
        if band.startswith("crown"):
            return "ridge" if ridge else band
        return "pavilion_ridge" if ridge else "pavilion"

    def facing(name, normal):
        """The crown's and the ridges' materials by how the facet faces the sun."""
        if name not in ("crown_low", "crown_high", "ridge"):
            return name
        d = normal.normalized().dot(SUN)
        side = "lit" if d > FACING[0] else "shade" if d < FACING[1] else "side"
        if name == "ridge":
            return "ridge" if side == "lit" else "ridge_shade"
        return name + "_" + side

    for s in range(n):  # the culet up to the first ring
        faces.append((culet, idx(0, s + 1), idx(0, s)))
        face_mats.append(mat("pavilion", s))
    for r in range(len(rings) - 1):
        for s in range(n):
            faces.append((idx(r, s), idx(r, s + 1), idx(r + 1, s + 1), idx(r + 1, s)))
            face_mats.append(mat(BANDS[r], s))
    faces.append(tuple(idx(len(rings) - 1, s) for s in range(n)))  # the table
    face_mats.append("table")
    obj = k.mesh_object("gem", vertices, faces)
    for name in mats:
        obj.data.materials.append(mats[name])
    names = list(mats)
    k.recalc_normals(obj)
    for poly, name in zip(obj.data.polygons, face_mats):
        poly.material_index = names.index(facing(name, poly.normal))
        poly.use_smooth = False
    return obj


def tube(name, points, radii, mat, segments=12):
    """A round stem through points (x, y, z), its radius per point; the ends closed."""
    pts = [Vector(p) for p in points]
    rings = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        tangent = (b - a).normalized()
        side = tangent.cross(Vector((0, 0, 1)))
        if side.length < 1e-6:
            side = Vector((1, 0, 0))
        side.normalize()
        up = side.cross(tangent).normalized()
        rings.append([p + (side * math.cos(2 * math.pi * j / segments) + up * math.sin(2 * math.pi * j / segments))
                      * radii[i] for j in range(segments)])
    obj = k.loft(name, rings, mat)
    return k.smooth(obj, 60)


def sepal(name, phi, mat, length=3.0):
    """A pointed sepal lying on the lower pavilion's facet in direction phi (from above), from the
    culet up, its tip curling a little away from the gem."""
    u = Vector((math.cos(phi), math.sin(phi), 0))
    a = PAVILION_SLOPE
    along = Vector((u.x * math.cos(a), u.y * math.cos(a), math.sin(a)))  # up the facet
    out = Vector((u.x * math.sin(a), u.y * math.sin(a), -math.cos(a)))  # away from the gem
    across = along.cross(out)
    rings = []
    for t, half_width in ((0.0, 0.3), (0.2, 0.75), (0.5, 0.8), (0.8, 0.45), (0.97, 0.08)):
        rings.append(k.ring(t * length, half_width, 0.22 * half_width / 0.8 + 0.06, 10, z=0.05 + 0.45 * t * t))
    leaf = k.loft(name, rings, mat, end_point=(0, length * 1.02, 0.05 + 0.45))
    basis = Matrix(((across.x, along.x, out.x, CX), (across.y, along.y, out.y, CY),
                    (across.z, along.z, out.z, CULET_Z), (0, 0, 0, 1)))
    leaf.data.transform(basis)
    k.recalc_normals(leaf)
    return k.smooth(leaf, 60)


def cut_below(obj, z=0.0):
    """Cuts the part of obj below z away and closes the cut (it stands on the ground)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    result = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=(0, 0, z), plane_no=(0, 0, -1),
                                    clear_outer=True)
    edges = [e for e in result["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and
             len(e.link_faces) == 1]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bm.to_mesh(obj.data)
    bm.free()
    k.recalc_normals(obj)


def build():
    k.reset()
    pal = k.level_palette()

    def glowing(name, index, roughness, glow):
        """A palette material glowing in its own colour (the game gives the glow the sprite's ramp too)."""
        return k.material("gembud_" + name, palette=index, metallic=0.1, roughness=roughness, emission=pal[index],
                          emission_strength=glow)
    mats = {
        "table": k.material("gembud_table", palette=0x2f, metallic=0.1, roughness=0.08),
        "ridge": glowing("ridge", 0x2d, 0.08, GLOW["lit"]),
        "ridge_shade": glowing("ridge_shade", 0x2d, 0.08, 0.7),
        "girdle": glowing("girdle", 0x28, 0.45, 0.35),
        "pavilion": glowing("pavilion", 0x2a, 0.12, 0.5),
        "pavilion_ridge": glowing("pavilion_ridge", 0x2c, 0.1, 0.5),
    }
    # The crown: (the sprite's shade, the lit facets' shade), each in the three ways a facet faces the sun.
    for band, (shade, lit) in (("crown_high", (0x2c, 0x2b)), ("crown_low", (0x2b, 0x2a))):
        for side, glow in GLOW.items():
            mats[f"{band}_{side}"] = glowing(f"{band}_{side}", lit if side == "lit" else shade, 0.1, glow)
    gem(mats)
    stem_mat = k.material("gembud_stem", palette=0x28, metallic=0.05, roughness=0.45)
    sepal_mat = k.material("gembud_sepal", palette=0x29, metallic=0.05, roughness=0.4)
    # The stem: from the ground below the gem's lower corner (the sprite's stub), up and in under the
    # gem to its culet.
    stem = tube("stem", [(CX, -7.0, -0.45), (CX, -6.6, 0.5), (CX, -5.8, 1.15), (CX, -4.6, 1.4), (CX, -3.0, 1.35),
                         (CX, -1.6, 1.45), (CX, CY, 1.8)],
                [1.15, 1.0, 0.95, 0.92, 0.9, 0.85, 0.7], stem_mat)
    cut_below(stem)
    # The calyx: four small sepals from the culet up the pavilion's facets, holding the gem as a bud.
    for i in range(4):
        sepal(f"sepal{i}", math.radians(45 + 90 * i), sepal_mat)

    options = k.args()
    if "sheets" in options:
        k.check_silhouette(os.path.join(options["sheets"], "enemy_V.png"), 38, large=False)
    # The game shows colours as they are (no filmic tone mapping): so do the previews.
    bpy.context.scene.view_settings.view_transform = "Standard"
    k.finish(os.path.join(HERE, "..", "..", "..", "..", "assets", "models", "enemies", "gem_bud.glb"), size=(12, 14))


build()
