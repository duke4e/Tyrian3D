"""The red ring MARKERS' eye beetle launches (sheet V sprites 190 209 228, 1x1; episode 2's enemy 816 (the same in the
data of episodes 1-5), launched every 20 game frames by the eye beetle V 197 (enemy 815, polish_eye_beetle.py: its eye
flares, 199 201, each time it fires), 7 beetles in MARKERS' sky, and aimed at the player at launch, speed 4; armour
3). Polished (2026-10-22; nothing replaced: no generator made a model of V 190 and models.cfg had no line for it, so
the game drew it as its sprite with volume). No other enemy shows V 190, 209 or 228 (launched ones included).

The sprite (columns 2-9 of rows 3-10, an 8 x 8 picture round the cell's middle): a thin ring of ramp 4's dark reds,
one pixel wide (its corners cut as an octagon: a squircle in plan), brightest along its inner side at the upper right
(0x45) and darkest on its outer corners (0x41), and inside it two crescents of a smaller ring (about 1.6 pixels out):
the upper right one (from column 5 of row 5 round to column 7 of row 7) fat in its middle, a dark nub (column 6 of row
6) towards the ring's middle and its outer corner (column 7 of row 5) the sprite's brightest pixel (0x47), touching the
band there (a pixel corner to corner); the lower left one (columns 4-5 of rows 7-8) thin and dimmer (0x44 at its
corner), touching the band at the lower left. The hole shows the ground. Its frames 190 190 190 209 209 209 228 228
228 209 209 209 brighten it: 209 every shade one up (the bright corner two), 228 two or three up (the crescents three
to five) and the lower left crescent longer by a pixel at each end (column 4 of row 6, column 6 of row 8): then the
two crescents are each other turned half round, the upper right one lit, the other in shadow. A frame model each, the
same band, brighter materials and more emission; 228's lower crescent longer (the band sets the bounds, so they are
equal: the game, which centres them in height, keeps them in place). V 209 is, pixel for pixel, I 114, SAVARA's pulse
ring's damaged graphic (polish_launched_flames.py leaves I 114 to the base model on purpose: catalogue enemy 0 shows it
as a 2x2 sprite). Not a twin of anything with a model: the small sister of that pulse ring (I 19: the same ramp, a
band ring with a crescent ledge inside joining it at its upper right).

Built as such a ring in the pulse ring's manner: the band a rounded section (superellipse) turned about the ring's
axis (polish_launched_flames.revolve) round a squircle (PLAN_POWER: the sprite's octagon, a little wider on the
diagonals, BAND_CORNER, so that its corner pixels are covered); each crescent lofted along its arc of the inner squircle
(elliptical sections across it, their outer side tilted up like a ledge, widest at the arc's middle and running out to
points at its ends: the upper one fat, the lower one thin), a thin neck from its middle out to the band's inner side
(where the sprite's pixels touch corner to corner), and on the upper one's inner edge a dark tooth pointing in (the
nub). Painted as the sprite shades it, in seven classes (190's shades 0x41-0x47; each frame gives a class its own
palette index and emission): the band brightest at the upper right (value RING_BASE + RING_SWING * cos(angle -
RING_PEAK)), darker over its outer edge and underneath; each crescent brightest at its middle along its outer edge (a
peak falling off over CRESCENT_FALL degrees), its neck bright, the tooth dark, the lower crescent dimmer; the crescents
gain more in the brighter frames (as the sprite's do). Every class glows a little in its own colour (0-0.22 in 190 up
to 0.06-0.42 in 228; the bloom adds on top), satin rather than glossy (roughness 0.44-0.62: the
sky's reflection greys a glossy dark red). The parts are joined into one mesh and triangulated
(polish_k_pod.triangulate: the same output with and without --check).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera; origin at the
sprite's centre (pixel 6, 7 of the cell: column c is x = c + 0.5 - 6, row r is y = 6.5 - r): the ring's middle. A
flying object (the sky): the game centres it in height.

models.cfg (new): model beetle_ring (and beetle_ring_209, _228) enemies/beetle_ring*.glb, sprite v 190 beetle_ring yaw=0
(no glow= since 2026-12-19, see below), frame v 209 beetle_ring_209, frame v 228 beetle_ring_228.

The ring's halo dropped (2026-12-19, the critic's finding on rule 103: "the launched ring reads as a filled brownish
pad: its middle is not open, and its glow lies over it"). The mesh is open between the crescents and its band is the
sprite's one pixel wide (1.12); what filled it was models.cfg's glow=10:0.15, a halo added a little above the layer,
so over the whole of this thin ring, brightest at its middle. The line (and sprite i 114's, the pulse ring's damaged
look, which shows beetle_ring_209) has no glow= now; the frames' own materials glow (0-0.22 in 190 up to 0.06-0.42
in 228). The models are as they were, not exported again.

A thicker, brighter ring (2026-12-22, the critic's marks: 3.0, "dark", "a round-section frame 2 px thick in glowing rust
red"; "the thin black claws are invisible at game size"): the band is a round tube 1.6 wide and 1.9 high (it was 1.12
by 1.0; its outside stays the sprite's), the crescents are fat round pieces with stout necks, the dark tooth is gone, the
paint is four shades from 0x43 up (the game's light had made 0x41-0x43 black) that glow 0.12-0.6 in 190 up to 0.26-1.0
in 228. The middle stays open. About 1,500 triangles instead of 5,500. (The paragraphs above describe the paint in seven
classes and the tooth as they were.)

An octagon, no round ring (2026-12-22, the critic's second marks: 5, "the sprite is an eight-sided frame with straight
sides", "pink"): the sprite as it is drawn smooth. All of the above about squircles, tubes, crescents and paint is the
older models'. Now a frame of eight straight bars with flat faces (OUTER, CORNER_AT, SECTION: a side, a slanted outer
bevel, a flat top, an inner bevel that glows), its four corners (the sprite's darkest pixels) held by dark clamps with a
bolt each (CLAMP), and in it, a pixel lower, two flat three-cornered wedges in the upper right and lower left corner
(WEDGES: the sprite's pixels, corner to corner with the frame), bevelled, a hot plate on each, the slot between them
running from the upper left to the lower right. Rust brown (ramp 4 up to 0x46: from 0x48 up it is pink) that glows in
orange (GLOW: ramp f and 7); the frames 209 and 228 as before a step brighter each, 228's lower wedge longer.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each frame's silhouette against
enemy_V.png), --preview <prefix>, --only <name,...>.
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
from polish_deli_boss import join  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402
from polish_launched_flames import check_frames, lit, turn  # noqa: E402

# The frame's plan: half its width, and how far from the middle its corners are cut (the octagon's points are at
# (OUTER, CORNER_AT) and so on); its section, bar by bar the same: (how far in from the outside, height), from the
# underside round the outside; and which paint each of its faces has.
OUTER, CORNER_AT = 4.0, 2.5
SECTION = [(1.25, -0.85), (0.3, -0.85), (0.0, -0.5), (0.0, 0.3), (0.5, 0.95), (1.0, 0.95), (1.6, 0.25), (1.6, -0.5)]
SECTION_PAINT = ["dark", "dark", "dark", "side", "top", "inner", "dark", "dark"]
# The clamps over the cut corners: from, to (how far in), how far past the corner's points along the frame, their top;
# their bolts' radius.
CLAMP = (0.12, 1.42, 0.3, 1.22)
CLAMP_BOLT = 0.3
# The wedges (their corners, counter-clockwise, the right-angled one first; per frame where they differ), their top and
# underside, the width of the bevel round it; the hot plate on each: how far in, how high over the top.
WEDGES = {
    "upper": {None: [(2.0, 2.0), (-1.15, 2.0), (2.0, -1.15)]},
    "lower": {None: [(-2.0, -2.0), (0.25, -2.0), (-2.0, 0.25)], 228: [(-2.0, -2.0), (1.1, -2.0), (-2.0, 1.1)]},
}
WEDGE_TOP, WEDGE_LOW, WEDGE_BEVEL = 0.05, -0.75, 0.24
HOT = {"upper": (0.5, 0.14), "lower": (0.42, 0.14)}
# Per frame: each paint's (palette index, emission strength); GLOW: the colour it glows in (another index's: rust brown
# lit orange, never the pink of ramp 4's upper half).
GLOW = {"dark": 0x44, "side": 0xf6, "top": 0xf7, "inner": 0x78, "clamp": 0x44, "bolt": 0xf8, "wedge": 0xf7, "hot": 0x79,
        "warm": 0x78}
ROUGH = {"hot": 0.4, "warm": 0.4, "clamp": 0.5, "bolt": 0.4}
RING_FRAMES = {
    190: {"dark": (0x43, 0.12), "side": (0x44, 0.2), "top": (0x45, 0.22), "inner": (0x46, 0.2), "clamp": (0x43, 0.1),
          "bolt": (0x46, 0.3), "wedge": (0x45, 0.26), "hot": (0x46, 0.55), "warm": (0x45, 0.35)},
    209: {"dark": (0x43, 0.2), "side": (0x45, 0.3), "top": (0x46, 0.42), "inner": (0x46, 0.55), "clamp": (0x44, 0.14),
          "bolt": (0x46, 0.45), "wedge": (0x46, 0.4), "hot": (0x79, 0.8), "warm": (0x78, 0.45)},
    228: {"dark": (0x44, 0.25), "side": (0x46, 0.4), "top": (0x46, 0.6), "inner": (0x78, 0.75), "clamp": (0x45, 0.2),
          "bolt": (0x47, 0.6), "wedge": (0x46, 0.6), "hot": (0x7a, 1.05), "warm": (0x79, 0.8)},
}


def octagon(inset):
    """The frame's eight corners, `inset` in from its outside all round, counter-clockwise from the right's lower."""
    h, a = OUTER - inset, CORNER_AT - inset * math.tan(math.radians(22.5))
    return [(h, -a), (h, a), (a, h), (-a, h), (-h, a), (-h, -a), (-a, -h), (a, -h)]


def faceted(name, verts, faces, bevel):
    """A mesh of flat faces [(corners, material)], its edges cut by a fine bevel so that they catch the light."""
    obj = k.mesh_object(name, verts, [f for f, _ in faces])
    used = []
    for _, mat in faces:
        if mat not in used:
            used.append(mat)
    for mat in used:
        obj.data.materials.append(mat)
    for poly, (_, mat) in zip(obj.data.polygons, faces):
        poly.material_index = used.index(mat)
    k.recalc_normals(obj)
    if bevel:
        mk.bevel(obj, bevel, segments=1, angle=12.0)
    return k.smooth(obj, 12)


def frame_mesh(name, m):
    rings = [octagon(inset) for inset, _ in SECTION]
    n = len(SECTION)
    verts = [(x, y, z) for ring, (_, z) in zip(rings, SECTION) for x, y in ring]
    faces = []
    for i in range(n):
        for j in range(8):
            a, b = i * 8 + j, i * 8 + (j + 1) % 8
            c, d = ((i + 1) % n) * 8 + (j + 1) % 8, ((i + 1) % n) * 8 + j
            faces.append(((a, b, c, d), m[SECTION_PAINT[i]]))
    return faceted(name, verts, faces, 0.07)


def slab(name, outline, top, low, bevel, side, face, fine=0.05):
    """A flat piece with a slanted edge round its top: outline (counter-clockwise), its top `bevel` in from it."""
    n = len(outline)
    inner = inset_polygon(outline, bevel)
    verts = [(x, y, low) for x, y in outline] + [(x, y, top - bevel) for x, y in outline] + [(x, y, top) for x, y in inner]
    faces = [(tuple(range(n - 1, -1, -1)), side), (tuple(range(2 * n, 3 * n)), face)]
    for j in range(n):
        q = (j + 1) % n
        faces.append(((j, q, n + q, n + j), side))
        faces.append(((n + j, n + q, 2 * n + q, 2 * n + j), side))
    return faceted(name, verts, faces, fine)


def inset_polygon(points, d):
    """A convex counter-clockwise polygon moved in by d on every side."""
    out = []
    n = len(points)
    for i in range(n):
        a, b, c = (Vector(points[(i + q) % n]) for q in (-1, 0, 1))
        u, v = (b - a).normalized(), (c - b).normalized()
        na, nb = Vector((-u.y, u.x)), Vector((-v.y, v.x))
        out.append(tuple(b + (na + nb) * (d / (1.0 + na.dot(nb)))))
    return out


def clamps(name, m):
    out = []
    t0, t1, past, top = CLAMP
    for i in range(4):
        q = 2 * i + 1                                      # the cut corner between the octagon's points q and q + 1
        a0, b0, a1, b1 = (Vector(octagon(t)[w % 8]) for t in (t0, t1) for w in (q, q + 1))
        before = (Vector(octagon(t0)[q]) - Vector(octagon(t0)[q - 1])).normalized()
        after = (Vector(octagon(t0)[(q + 2) % 8]) - Vector(octagon(t0)[(q + 1) % 8])).normalized()
        outline = [a0 - before * past, a0, b0, b0 + after * past, b1 + after * past, a1 - before * past]
        out.append(slab(f"{name}_clamp{i}", [tuple(p) for p in outline], top, 0.2, 0.16, m["dark"], m["clamp"]))
        mid = (a0 + b0 + a1 + b1) / 4
        out.append(k.smooth(mk.dome(f"{name}_bolt{i}", tuple(mid), (CLAMP_BOLT, CLAMP_BOLT, 0.34), top - 0.12, m["bolt"],
                                    segments=8, steps=3), 60))
    return out


def beetle_ring(name, frame):
    m = {key: lit(f"bring{frame}_{key}", index, glow, roughness=ROUGH.get(key, 0.55), emission_index=GLOW[key])
         for key, (index, glow) in RING_FRAMES[frame].items()}
    objects = [frame_mesh(name + "_frame", m)] + clamps(name, m)
    for key, outlines in WEDGES.items():
        outline = outlines.get(frame, outlines[None])
        objects.append(slab(f"{name}_{key}", outline, WEDGE_TOP, WEDGE_LOW, WEDGE_BEVEL, m["side"], m["wedge"]))
        inset, up = HOT[key]
        objects.append(slab(f"{name}_{key}_hot", inset_polygon(outline, inset), WEDGE_TOP + up, WEDGE_TOP - 0.2, 0.1,
                            m["warm"], m["hot" if key == "upper" else "warm"]))
        # the lug that holds it in the frame's corner
        s = 1.0 if key == "upper" else -1.0
        lug = [(1.45, 1.95), (1.95, 1.45), (2.65, 2.15), (2.15, 2.65)]
        objects.append(slab(f"{name}_{key}_lug", [(s * x, s * y) for x, y in lug], 0.42, -0.6, 0.12, m["side"], m["top"],
                            0))
    return [join(objects, name)]


# --- Build ------------------------------------------------------------------------------------------------------------

MODELS = [("beetle_ring", 190), ("beetle_ring_209", 209), ("beetle_ring_228", 228)]


def build():
    options = k.args()
    only = set(options["only"].split(",")) if "only" in options else None
    for name, frame in MODELS:
        if only is not None and name not in only:
            continue
        k.reset()
        objects = beetle_ring(name, frame)
        triangulate(objects)
        bpy.context.view_layer.update()
        if "check" in options:
            check_frames(objects, os.path.join(options["check"], "enemy_V.png"), [(frame, turn(0), f"V {frame}")],
                         move_to_frame=False)
        bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
        mk.report(name, objects, os.path.join(mk.outdir(options), name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, objects, size=(12, 14), scale=32, distance=0.42)


if __name__ == "__main__":
    build()
