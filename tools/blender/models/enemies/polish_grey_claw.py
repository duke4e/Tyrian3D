"""The grey steel claw of GRYPHON, MISTAKES and STATION, drawn from two sprites of sheet V (2x2 each,
24 x 28 pixels; custom enemies, events 50, 52 and 49: sky in GRYPHON and MISTAKES, ground and ground2
in STATION), polished (2026-10-19). The levels place the left claw as V 44 at x and V 46 at x + 24 on
one row (GRYPHON's events at 1200, 1260, 1320 ...: graphic 44 at x -60, 46 at x -36, one link; it
flies in from the screen's left), the right claw as V 85 at x and V 87 at x + 24 (from the right;
pixel for pixel the left claw's mirror image), and each pair moves together. models.cfg: model
claw_body_l / claw_hook_l / claw_hook_r / claw_body_r ... origin; sprite v 44 claw_body_l yaw=0,
sprite v 46 claw_hook_l yaw=0, sprite v 85 claw_hook_r yaw=0, sprite v 87 claw_body_r yaw=0. None of
the four is animated, and no other enemy uses them.

V 44 is the left block of the blue bridge of GEM WAR, GRYPHON and STATION (V 89, polish_arm_bridge.py)
pixel for pixel in grey steel (the sprite's ramp 6 for the bridge's ramp 3), but for the seam ridge,
which here runs over the deck only (V 89's column 15 is light down the slope as well), and for the
ball, which glows: red with an orange-yellow hot spot (ramp 7) where V 89's is dull brown. V 46's
first columns are V 91's: the block's shoulder and inner face with the red lamp low on it (columns
0-1 of rows 19-20), the glossy hump rising out of a dark core (rows 7-13), the light ledge in front of
it (rows 13-14), the vent with its red slats between grey posts (row 15; three slats here, the
bridge's posts at columns 9 and 12) and the lip below (rows 16-17) with an emitter under it (column 7
of row 18). Where the bridge goes on to the right block, the claw's hump ends in a hook: its end
bevelled off (the outline's 45-degree run over columns 18-21 of rows 10-13) and curling down the screen
into a broad blunt talon (columns 15-22 of rows 13-19), lit down its front, its point low above the
ground.

So the claw is built from the bridge's own parts: polish_arm_bridge.block() makes the block (housing,
jaw, ball in its collar, the fins in their pocket, the deck's trim, the lamp) in the bridge's
coordinates, its ridge cut back to the deck; the core, the ledge, the vent, the lip and the emitter
are the bridge's (its constants), cut short; the hump and its hook are new: a tube following the
hump's line and curling down and forward, intersected with the hook's plan (the sprite's outline) and
softened like the block's steel (polish_machine_kit.soften), two dark grooves round it where it starts
to curl and across the talon, so that it reads as a jointed finger. The materials are the bridge's in
grey; the ball and the lamps glow (emission), a round orange-yellow lens on the ball for its hot spot.

The claw is built whole in the bridge's coordinates (V 44 over x -36..-12, V 46 over -12..12; 1 unit =
1 game pixel, +X right, +Y up the screen, +Z towards the camera, the base on z = 0) and cut along the
sprites' edge (polish_redjet.py's method: the pieces keep the whole's shading across the cut), each
piece moved so that its sprite's centre is its origin. The right claw is built mirrored (the bridge's
right block, the arm mirrored about x = 0) and moved 24 to the left, so that its pieces lie in the
same boxes: V 85 (the hook) over -36..-12, V 87 (the body) over -12..12.

2026-12-23, the view critic's finding (GRYPHON, the game's 2D picture beside its 3D one: "one smooth, bright silver curved
claw in 2D; in 3D an angular matt grey box with a jointed drain pipe on it"): the block is polish_arm_bridge's new one
(a round shoulder over a round belly), without the seam ridge; the hump leaves the shoulder at the shoulder's own
thickness (SHOULDER runs down to it) and tapers evenly into the hook (HUMP), without the two knuckle grooves. The steel is
bright and polished (at metallic 0.6 it showed the dark round it), the fins white; the shoulder and the arm are painted
as the sprite is lit (SHINE, polished()): a white streak along the shoulder's top and one on the arm's knuckle, bright
steel round them, darker down their sides. Same outline, pieces and places.

2026-12-23 again, the second finding of the views (STATION: "an angular, faceted wedge of blue-grey steel with a pointed
lower edge in 2D; a smooth grey pipe with a round bag hanging under it in 3D"): the shoulder, the arm and the belly were
three round bodies with dark gaps between them, where the sprites paint one plate of steel. They are one solid now
(steel(), STATIONS): its outline the sprites', broad and flat, a lit crown running from the shoulder into the hook (that
is what the first finding saw: one claw), a fold along row 14, under it the belly's slanted face down to a keel that comes
to a point (rows 19-23), all in flat facets with sharp edges between them; ramp 6's blue-greys with little metal, the two
white streaks painted on the crown. The core, the ledge, the lip and the emitter are gone with the gap they stood in; the
vent's red slats lie in the arm's front face. The jaw, the ball, the fins, the trim in the fold and the lamp are still
polish_arm_bridge.block()'s, on this body.

Replaces wave3_t.py's claw (claw_whole(), claw_preview(), claw_piece() and the claw_body_l /
claw_hook_l / claw_hook_r / claw_body_r models): remove them so that they don't overwrite these
models (wave3_t_art.py's CLAW, which nothing reads, can go too).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the
silhouettes of the whole and of each piece against enemy_V.png), --preview <prefix> (each piece's top
and 3/4 view and the whole's), --only <name,...> (which of the four models to export).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_arm_bridge as ab  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402

# name, sprite, the box it covers (x0, x1, y0, y1), its sprite's centre x; the right claw is moved by
# RIGHT_SHIFT after it is built.
LEFT = [("claw_body_l", 44, (-36.0, -12.0, -20.0, 20.0), -24.0), ("claw_hook_l", 46, (-12.0, 12.0, -20.0, 20.0), 0.0)]
RIGHT = [("claw_hook_r", 85, (-36.0, -12.0, -20.0, 20.0), -24.0), ("claw_body_r", 87, (-12.0, 12.0, -20.0, 20.0), 0.0)]
RIGHT_SHIFT = -24.0

# --- The body (V 44 and V 46 in one; the left claw's, mirrored for the right one) ----------------------------------------
# Its sections along x: x, then y of its back edge, of the fold, of the keel's upper edge and of its point, and the
# height of its crown (the sprites' outline, from the shoulder's outer end to the hook's tip).
STATIONS = [(-27.7, 7.4, -0.75, -4.4, -6.0, 8.8), (-26.6, 8.3, -0.75, -4.8, -6.6, 10.0), (-22.0, 8.8, -0.75, -5.2, -7.6, 11.0),
            (-19.4, 8.95, -0.75, -5.6, -9.3, 11.2), (-17.4, 8.95, -0.75, -5.8, -10.7, 11.2), (-15.4, 8.9, -0.75, -5.6, -9.4, 11.0),
            (-13.2, 8.0, -0.75, -5.2, -7.7, 10.5),
            (-11.9, 7.4, -0.75, -4.9, -7.0, 10.1), (-11.2, 7.2, -0.75, -2.0, -2.7, 9.9), (-7.0, 7.0, -0.75, -2.0, -2.8, 9.6),
            (-4.8, 6.8, -0.75, -2.7, -4.1, 9.4), (0.0, 6.4, -0.75, -2.9, -4.3, 9.0), (3.4, 5.6, -0.75, -2.9, -4.4, 8.4),
            (4.6, 5.0, -0.8, -3.1, -6.1, 7.9), (7.0, 3.3, -1.0, -3.5, -6.2, 6.7), (8.6, 1.0, -1.9, -4.0, -6.2, 5.3),
            (9.9, -1.0, -2.8, -4.4, -6.0, 4.2)]
CROWN_STEPS = 8             # (the crown's facets across, fine enough for the streaks' edges)
# The facets' shades, from the back wall over the crown and the fold to the keel and what lies under it.
# (STATION's light burns 0x6b and up on the crown to white; the belly, turned away from it, needs them.)
FACETS = {"back": 0x67, "slope": 0x68, "crown": 0x69, "front": 0x69, "fold": 0x63, "belly": 0x6a, "keel": 0x6c, "under": 0x68}
# The streaks on the crown: x, y, half length, half width (V 44's columns 9-15 of rows 7-9, V 46's 10-13 of rows 9-11).
STREAKS = [(-21.6, 5.6, 5.6, 1.7), (0.6, 3.7, 4.4, 1.5)]
STREAK_SHADES = [(0.0, 0x6b), (0.55, 0x6d)]
SLATS = (-2.0, 0.0, 1.5)    # the vent's red slats in the arm's front face (x)
HOT_LENS = (1.3, 1.15, 0.5)  # the ball's hot spot: radii across it and its depth

def materials():
    glow = k.level_palette()

    def lit(name, index, strength, **kw):
        return k.material(name, palette=index, emission=glow[index], emission_strength=strength, **kw)
    return {
        "deck": k.material("greyclaw_hull", palette=0x6a, metallic=0.12, roughness=0.42),
        "belly": k.material("greyclaw_belly", palette=0x6a, metallic=0.12, roughness=0.42),
        "fin": k.material("greyclaw_fin", palette=0x6f, metallic=0.05, roughness=0.45),
        "trim": k.material("greyclaw_trim", palette=0x6c, metallic=0.12, roughness=0.45),
        "seam": k.material("greyclaw_seam", palette=0x63, metallic=0.4, roughness=0.5),
        "collar": k.material("greyclaw_collar", palette=0x64, metallic=0.4, roughness=0.35),
        "ball": lit("greyclaw_ball", 0x76, 0.9, metallic=0.1, roughness=0.18),
        "hot": lit("greyclaw_ball_hot", 0x7b, 1.6, roughness=0.15),
        "lamp": lit("greyclaw_lamp", 0x76, 1.2, roughness=0.15),
        "vent": lit("greyclaw_vent", 0x74, 0.8, roughness=0.4),
    }


def section(x, yt, yf, yk, yp, zt):
    """One section of the body: its points from the back's foot over the crown to the keel's foot, and the facet that
    follows each."""
    f = min(1.0, (yt - yf) / 8.0)
    back, front = yt - 1.5 * f, yt - 5.4 * f
    out = [(yt, 0.5, "back"), (yt, zt * 0.66, "slope")]
    for i in range(CROWN_STEPS):
        t = i / CROWN_STEPS
        out.append((back + (front - back) * t, zt - 0.9 + 0.9 * math.sin(math.pi * (0.12 + 0.6 * t)), "crown"))
    out += [(front, zt - 0.2, "front"), (yf, zt - 1.7, "fold"), (yf - 0.4, zt - 2.8, "belly"), (yk, zt * 0.52, "keel"),
            (yp, zt * 0.22, "under"), (yp + 0.5, 0.5, "under")]
    return [(Vector((x, y, z)), facet) for y, z, facet in out]


def steel(side):
    """The body: shoulder, arm, hook and belly in one faceted solid, painted facet by facet, the streaks on its crown."""
    dense = []
    for a, b in zip(STATIONS, STATIONS[1:]):
        n = max(1, int(math.ceil((b[0] - a[0]) / 0.8)))
        dense += [tuple(p + (q - p) * i / n for p, q in zip(a, b)) for i in range(n)]
    rows = [section(*st) for st in dense + [STATIONS[-1]]]
    names = [facet for _, facet in rows[0]]
    count = len(names)
    shades = {name: k.material("greyclaw_%x" % index, palette=index, metallic=0.12, roughness=0.42)
              for name, index in FACETS.items()}
    streaks = [k.material("greyclaw_%x" % index, palette=index, metallic=0.12, roughness=0.42) for _, index in STREAK_SHADES]
    bm = bmesh.new()
    grid = [[bm.verts.new((side * p.x, p.y, p.z)) for p, _ in row] for row in rows]
    facet_of = bm.faces.layers.int.new("facet")
    for a, b in zip(grid, grid[1:]):
        for j in range(count):
            face = bm.faces.new((a[j], a[(j + 1) % count], b[(j + 1) % count], b[j]))
            face[facet_of] = j
    for ring in (grid[0], grid[-1]):
        bm.faces.new(ring)[facet_of] = 0
    bmesh.ops.triangulate(bm, faces=bm.faces[:])

    def streak(c):
        return max(1.0 - ((side * c.x - x) / half) ** 2 - ((c.y - y) / wide) ** 2 for x, y, half, wide in STREAKS)
    for threshold, _ in STREAK_SHADES:
        mk.split_along(bm, {v: streak(v.co) for v in bm.verts}, threshold)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    order = list(dict.fromkeys([shades[name] for name in names] + streaks))
    for face in bm.faces:
        name = names[face[facet_of]]
        mat = shades[name]
        if name == "crown":
            value = sum(streak(v.co) for v in face.verts) / 3
            for (threshold, _), light in zip(STREAK_SHADES, streaks):
                if value > threshold:
                    mat = light
        face.material_index = order.index(mat)
    mesh = bpy.data.meshes.new("housing")
    bm.to_mesh(mesh)
    bm.free()
    for mat in order:
        mesh.materials.append(mat)
    obj = bpy.data.objects.new("housing%d" % side, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return k.smooth(obj, 20)


def slats(m, side):
    """The vent in the arm's front face, under the fold: red slats, each in a dark frame."""
    hit = mk.surface([o for o in mk.meshes() if o.name.startswith("housing")])
    for i, x in enumerate(SLATS):
        x *= side
        (p, n) = hit(x, -1.75)[:2]
        turn = Matrix.Translation(p) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4()
        for name, half, rise, mat in (("frame", (0.72, 0.8), 0.12, m["seam"]), ("slat", (0.45, 0.5), 0.22, m["vent"])):
            plate = mk.box(f"{name}{i}", -half[0], half[0], -half[1], half[1], -0.4, rise, mat)
            plate.data.transform(turn)


def block(m, side):
    """polish_arm_bridge's block in grey on this claw's own body (steel()), without the ridge, its ball glowing."""
    s = side
    real = ab.housing
    ab.housing = lambda _side, _m, _shoulder: steel(side)
    try:
        ab.block(side, m, ridge=False)
    finally:
        ab.housing = real
    # The ball's hot spot, towards the sun (upper left) as the sprite's yellow (columns 4-5 of rows 9-10):
    # a round lens sunk into it.
    centre, r = ab.BALL
    centre = Vector((s * centre.x, centre.y, centre.z))
    hot = Vector((-0.3 * s, 0.4, 1.0)).normalized()
    lens = mk.ball(f"ball_hot{s}", (0.0, 0.0, 0.0), HOT_LENS, m["hot"], 24, 10)
    lens.data.transform(Matrix.Translation(centre + hot * (r - HOT_LENS[2] * 0.45)) @
                        hot.to_track_quat("Z", "Y").to_matrix().to_4x4())


def build_whole(side):
    m = materials()
    block(m, side)
    slats(m, side)
    return m


# --- Checks, export ---------------------------------------------------------------------------------

def sprite_mask(sheets, sprite):
    return k.sprite_mask(os.path.join(sheets, "enemy_V.png"), sprite)


def whole_mask(sheets, sprites):
    a, b = (sprite_mask(sheets, s) for s in sprites)
    return [a[y] + b[y] for y in range(28)]


def build():
    options = k.args()
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    for side, pieces in ((1, LEFT), (-1, RIGHT)):
        k.reset()
        bpy.context.scene.view_settings.view_transform = "Standard"
        m = build_whole(side)
        whole = mk.meshes()
        if side < 0:
            mk.transform(whole, Matrix.Translation((RIGHT_SHIFT, 0.0, 0.0)))
        bpy.context.view_layer.update()  # the objects' bounds, which cut() tests, follow the moves
        label = "left (V 44 beside V 46)" if side > 0 else "right (V 85 beside V 87)"
        print("whole %s: %d triangles, %d objects" % (label, mk.triangles(whole), len(whole)))
        if "check" in options:
            mk.compare("whole " + label, mk.coverage(whole, 48, 28, centre=(-12.0, 0.0)),
                       whole_mask(options["check"], [p[1] for p in pieces]))
        if "preview" in options:
            mk.preview(options["preview"] + ("claw_whole_l" if side > 0 else "claw_whole_r"), whole, size=(48, 28),
                       scale=10, distance=1.6, centre=(-12.0, 0.0))
            bpy.context.view_layer.update()
        for name, sprite, box, centre_x in pieces:
            if only and name not in only:
                continue
            parts = [p for p in (mk.cut(src, box, m["seam"]) for src in whole) if p is not None]
            mk.transform(parts, Matrix.Translation((-centre_x, 0.0, 0.0)))
            if "check" in options:
                mk.compare("%s (V %d)" % (name, sprite), mk.coverage(parts, 24, 28),
                           sprite_mask(options["check"], sprite))
            mk.report(name, parts, os.path.join(out, name + ".glb"))
            if "preview" in options:
                mk.preview(options["preview"] + name, parts)
            for obj in parts:
                bpy.data.objects.remove(obj)


if __name__ == "__main__":
    build()
