"""The glass hatch of DELI (sheet C sprite 1, 2x2: 24 x 28 pixels; enemy 142 and its episode 6 copies 1583, 1584;
DELI and VAULT on the ground, BONUS in the sky, HARVEST on the top layer, a few in episode 2's skies; its animation
1 3 5 9 11 13 11 9 7 5 3 1), polished (2026-10-19; it replaces wave3_x.py's glass_hatch(), a frame round a
see-through pane with the machine shown under it in every frame). models.cfg: sprite c 1 glass_hatch yaw=0,
frame c 3 glass_hatch_3, frame c 5 glass_hatch_5, frame c 7 glass_hatch_7, frame c 9 glass_hatch_9, frame c 11
glass_hatch_11, frame c 13 glass_hatch_13 (and a model line for each, see the report).

As the sprites and their 4x upscales draw it: a square of glass let into the floor, the pale frame round it
(columns 2-20 of rows 3-24) and the floor's blue-grey bricks round that; through the glass the bricks of a shallow
pit, and a broad glint running over the glass from its upper left to its lower right. The frames open it: in 3 the
glint breaks into a crack and something red pushes up through it (rows 7-10), in 5 the glass is gone and a machine
stands in the pit, dim: a head of three red pods side by side (columns 7-15 of rows 6-14; joined at the back,
apart at their front ends), and either side a grey claw reaching out and down the screen to the pit's floor
(columns 4-7 and 15-18 of rows 10-20); in 7 it is fully up, its pods dark red with orange slots down their middles;
in 9, 11 and 13 the slots glow, brighter each time, the middle one white-yellow in 13; then back down the same way.

The bricks round the frame are the map's: DELI, BONUS, HARVEST and VAULT lay a hatch tile there (shape 581: the same
frame and floor, its glass broken, a red speck in it; the enemies stand on it). The frame is the model's own since
2026-12-22 (the critic's finding: a road on a grey slab): the levels lay the hatches on raised ground, which the
slanted camera shows some 10 pixels further up the screen than the enemy standing on it, so the model lay beside the
map's frame, a bare plate. So it is a whole hatch: a raised frame (FRAME: its foot, its bevelled top, its inner wall
down to the pit), a bolt at each corner and two hinge lugs on either side; the pit's floor in it (PIT), the machine's
own lift (pit_floor()), in the dark navy the map's floor shows in play (ramp 3: ramp 6, the sprite's, showed grey under
the game's light); the glass, and the machine.

The glass is one pane, bulging a little out of the frame, clear and nearly colourless (a tinted one laid a grey veil
over the pit); the glint a streak across it, bright in its upper half as the sprite's, thinning out to its ends, a
soft halo either side of it and a short thin streak beside it, as glass shines. (Until 2026-12-22 the pane was two
leaves in every frame: their bevelled edges down the middle of the glint made it a road with a dashed line.) In 3 the
pane is cracked along the glint: two leaves that part and tilt up at it, pushed open by the pods' crowns coming up
between them; in 5 the leaves are gone (folded away) and the machine is up to RISE_5 of its height (sunk into the pit:
what would be below the floor is cut away). One model per frame: glass_hatch (1), glass_hatch_3, _5, _7, _9, _11 and
_13; the machine's colours and glow change with the frames.

All the frames have the same bounds, z 0 to PIN_Z: each carries a speck at PIN_Z (a triangle a thousandth of a
pixel across, invisible) above the machine's top, so the closed frames, whose glass lies low, reach as high as the
open ones. The game centres a model in height on its layer and lifts it to 0.3 if it would reach lower; as half of
PIN_Z is more than the ground enemies' layer height (4) less 0.3, every frame is placed alike, on the ground.

The machine is symmetric about the sprite's column 11 (x = -0.5 here; it is built about x = 0 and moved there); so
are the pit and the glass (columns 3-19, built where they are).
Origin at the sprite's centre (pixel 12, 14); +Y up the sprite, +Z up from the ground (z = 0).

Replaces wave3_x.py's glass_hatch() (and its @x.model entry; wave3_x_art.py's HATCH, HATCH_OPEN and HATCH_HOT go
with it): remove it so that it doesn't overwrite these models.

The model critic's finding (2026-12-22, mark 5.8: flat, "a pale cone of glare" at the left edge): the frame is 3.8
high over the pit instead of 2.4 (its wall slanting in), so the pit is 3 deep under the pane; the pane is a dome 1.7
high over its edge, rougher (the sun's glare lay on it as a pale cone) and faintly navy, its glint about twice as
broad in the middle, as the sprite's; the pods come up further in 3 (their crowns between the leaves), and no slot
glows over 1.5. In play (1:19 at t2430) the floor's relief stood through the pit over its bricks and cut the claws'
tips: the pit, the machine, the frame's top and the pane lie RAISE (1.7) higher over the foot now, and PIN_Z with
them. All seven frames have the same frame, pit and bounds, and the machine the same rise in 5 to 13 as before.

The map's ground stays the map's (the user, 2026-12-22): the pit's floor was laid with bricks as the sprite draws them
through the glass; they are the bricks of the map's floor going on under the frame (its tile 581 paints the same), and a
piece of it in a model never matches the tile round it. The pit has a floor of its own now: a dark plate with two
rails that the claws' feet stand on, a grating between them and the round head of the machine's lift.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each frame's silhouette
against the frame, columns 1-21 of rows 2-25), --preview <prefix>, --only <name,...>.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402

AXIS_X = -0.5
PIT = (-9.0, 8.0, -10.0, 10.0)        # the frame's opening: columns 3-19, rows 4-23
RAISE = 1.7                           # how far the pit's floor lies over the model's foot: the ground's relief stands that high
FLOOR_TOP = RAISE + 0.08
# The frame round it: (half width, half depth, corner radius, z) from its foot outside over its top to the pit's floor.
FRAME = [(10.6, 12.1, 1.6, 0.0), (10.45, 11.95, 1.55, 2.4), (10.2, 11.7, 1.45, 4.5), (9.95, 11.45, 1.3, 5.05),
         (9.75, 11.25, 1.2, 5.2), (8.95, 10.45, 0.7, 5.2), (8.6, 10.1, 0.5, 4.75), (8.5, 10.0, 0.4, 0.0)]
FRAME_TOP = 5.2
BOLT = (0.5, 0.35)                    # the corner bolts' radius and height
LUGS = (4.6, 1.5, 0.65)               # the hinge lugs: their y either way, half length, height over the frame
# The pit's floor, the machine's lift: two rails (their middle either side of the machine's axis, half-width, half-length,
# top), the grating's slats between them (half-width, pitch, top) and the lift's round head (its middle's y, radius, top).
RAILS = (5.7, 1.0, 9.2, RAISE + 0.6)
SLATS = (0.42, 1.7, RAISE + 0.4)
LIFT = (1.5, 3.3, RAISE + 0.62)
# The glass: the height of its edge, how far it bulges, its thickness (the cracked leaves' edges), the glint's middle
# through its points (x, y) (the leaves' seam in 3), its half-width along it and its halo's (times that, and more).
GLASS_Z, GLASS_BULGE, GLASS_T = 4.45, 1.7, 0.3
SEAM = [(-9.6, 10.6), (-6.4, 8.4), (-3.4, 5.6), (-1.2, 2.6), (0.4, -0.8), (2.6, -3.6), (5.4, -6.4), (8.6, -10.6)]
GLINT_W = [(0.0, 0.0), (0.08, 0.1), (0.24, 0.6), (0.4, 1.1), (0.54, 0.6), (0.68, 0.25), (0.84, 0.45), (1.0, 0.0)]
HALO = (1.6, 0.35)
SECOND = (2.15, [(0.0, 0.0), (0.2, 0.0), (0.34, 0.26), (0.5, 0.26), (0.62, 0.0), (1.0, 0.0)])  # a thin one beside it
LEAF_GAP_3 = 0.2                      # how far each leaf moves back from the seam in 3
LEAF_TILT_3 = math.radians(9.0)       # and tilts up at the seam
# The machine (built about x = 0, moved to AXIS_X): its pods (x, y of the back end, y of the front end, half-width,
# top height, half-height), egg-shaped, broadest towards the back, lying on a dark base.
PODS = [(-3.45, 7.0, -0.4, 1.55, 5.5, 1.55), (0.0, 7.6, -1.2, 1.95, 6.3, 1.9), (3.45, 7.0, -0.4, 1.55, 5.5, 1.55)]
POD_WIDEST = 0.62                     # where along a pod (0 front .. 1 back) it is broadest
SLOT_W = 0.4                          # the slot's half-width, a share of the pod's
BASE = (0.0, 3.4, 3.9, 3.3, 2.6)      # x, y, half-width, half-depth, height
# The left claw (mirrored for the right): an arm out of the base's side to its elbow (x, y, z, radius), then the
# blade down the screen to its tip: sections (x, y, z, half-width, half-height), broad at the elbow, pointed at the
# tip on the floor (the sprite's columns 4-5 of rows 11-13, then 4-7 of rows 14-18 and 6-7 of rows 19-20).
CLAW_ARM = [(-3.0, 3.4, 2.9, 0.62), (-4.8, 3.1, 3.55, 0.6), (-6.0, 2.5, 3.75, 0.62), (-6.55, 1.6, 3.65, 0.7)]
CLAW_BLADE = [(-6.6, 1.9, 3.6, 0.85, 0.75), (-6.75, 0.6, 3.5, 1.35, 0.7), (-6.6, -1.4, 3.05, 1.6, 0.62),
              (-6.2, -3.2, 2.2, 1.35, 0.55), (-5.75, -4.8, 1.25, 0.95, 0.45), (-5.4, -6.0, 0.5, 0.5, 0.32),
              (-5.2, -6.6, 0.15, 0.15, 0.15)]
RISE_5 = 0.62                         # how far up the machine is in 5
RISE_3 = 0.48                         # and in 3 (the pods' crowns between the leaves)
MACHINE_LIFT = RAISE + 0.55                   # the machine stands this much higher than built: its claws on the rails
PIN_Z = 9.4

# The frames: (model, sprite, glass state, machine rise, the pods' body (palette index, glow), the three slots
# (left, middle, right): (palette index, glow)).
FRAMES = [
    ("glass_hatch", 1, "closed", None, None, None),
    ("glass_hatch_3", 3, "cracked", RISE_3, (0x43, 0.25), [(0x46, 0.3)] * 3),
    ("glass_hatch_5", 5, None, RISE_5, (0xa4, 0.0), [(0x46, 0.15), (0x47, 0.2), (0x46, 0.15)]),
    ("glass_hatch_7", 7, None, 1.0, (0x44, 0.0), [(0x7a, 0.9), (0x73, 0.5), (0x75, 0.6)]),
    ("glass_hatch_9", 9, None, 1.0, (0x71, 0.35), [(0x7b, 1.1), (0x75, 0.8), (0x78, 1.0)]),
    ("glass_hatch_11", 11, None, 1.0, (0x72, 0.45), [(0x7b, 1.2), (0x7c, 1.4), (0x78, 1.1)]),
    ("glass_hatch_13", 13, None, 1.0, (0x73, 0.55), [(0x7b, 1.4), (0x7f, 1.5), (0x7b, 1.4)]),
]


# --- The frame and the pit --------------------------------------------------------------------------------------

def frame(m):
    """The raised frame, its bolts and its hinge lugs."""
    cx = (PIT[0] + PIT[1]) / 2
    count = 48
    rings = [mk.rounded_rect_ring((cx, 0.0), hw, hh, r, z, count) for hw, hh, r, z in FRAME]
    vertices = [tuple(p) for ring in rings for p in ring]
    faces = []
    for i in range(len(rings) - 1):
        for j in range(count):
            a, b = i * count + j, i * count + (j + 1) % count
            faces.append((a, b, b + count, a + count))
    obj = k.mesh_object("frame", vertices, faces, m["frame_dark"])
    mk.paint(obj, lambda c, n: m["frame"] if c.z > FRAME_TOP - 0.6 and n.z > 0.1 else None)
    k.smooth(obj, 35)
    made = [obj]
    x, y = (FRAME[4][0] + FRAME[5][0]) / 2, (FRAME[4][1] + FRAME[5][1]) / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            bolt = mk.lathe("bolt", [(BOLT[0], FRAME_TOP - 0.05), (BOLT[0], FRAME_TOP + BOLT[1] * 0.6),
                                     (BOLT[0] * 0.6, FRAME_TOP + BOLT[1]), (0.01, FRAME_TOP + BOLT[1])],
                            (cx + sx * x, sy * y), m["frame_dark"], 10)
            made.append(k.smooth(bolt, 40))
        for sy in (-1, 1):
            ly, half, high = LUGS
            lug = mk.box("lug", cx + sx * x - 0.62, cx + sx * x + 0.62, sy * ly - half, sy * ly + half,
                         FRAME_TOP - 0.3, FRAME_TOP + high, m["frame_dark"])
            made.append(mk.bevel(lug, 0.25, 2, 30))
    return made


def pit_floor(m):
    """The pit's floor: a dark plate filling the opening, on it the lift the machine rides on: two rails, a grating
    between them and the lift's round head."""
    x0, x1, y0, y1 = PIT
    made = [mk.box("pit_floor", x0, x1, y0, y1, 0.0, FLOOR_TOP, m["seam"])]
    at, half, long, top = RAILS
    for side in (-1, 1):
        rail = mk.box("rail", AXIS_X + side * at - half, AXIS_X + side * at + half, -long, long, 0.0, top, m["floor"])
        made.append(mk.bevel(rail, 0.25, 2, 30))
    slat_half, pitch, slat_top = SLATS
    count = int(2 * (long - 0.6) / pitch)
    for i in range(count + 1):
        y = (i - count / 2) * pitch
        slat = mk.box("slat", AXIS_X - at + half + 0.1, AXIS_X + at - half - 0.1, y - slat_half, y + slat_half, 0.0, slat_top,
                      m["floor_dark"])
        made.append(mk.bevel(slat, 0.18, 1, 30))
    y, r, z = LIFT
    head = mk.lathe("lift", [(r + 0.25, 0.0), (r + 0.25, z - 0.3), (r, z), (r - 0.55, z), (r - 0.7, z - 0.25), (0.01, z - 0.25)],
                    (AXIS_X, y), m["floor"], 32)
    k.smooth(head, 35)
    mk.paint(head, lambda c, n: m["floor_dark"] if n.z > 0.9 and c.z < z - 0.1 else None)
    made.append(head)
    return made


# --- The glass ------------------------------------------------------------------------------------------------

def seam_point(t):
    """The point at t (0 at the upper left, 1 at the lower right) along the seam (a smooth curve through SEAM)."""
    pts = [Vector((x, y, 0)) for x, y in SEAM]
    n = len(pts) - 1
    f = min(n - 1e-6, max(0.0, t * n))
    i = int(f)
    u = f - i
    p0, p1 = pts[max(i - 1, 0)], pts[i]
    p2, p3 = pts[i + 1], pts[min(i + 2, n)]
    u2, u3 = u * u, u * u * u
    return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)


def seam_polyline(count=40):
    return [seam_point(i / count) for i in range(count + 1)]


def seam_distance(x, y, line):
    """Signed distance from the seam: positive on the upper right leaf's side; and where along it (0..1)."""
    p = Vector((x, y, 0))
    best = (1e9, 0.0, 1.0)
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        q = a + ab * t
        d = (p - q).length
        if d < best[0]:
            side = 1.0 if ab.x * (p.y - a.y) - ab.y * (p.x - a.x) > 0 else -1.0
            best = (d, (i + t) / (len(line) - 1), side)
    return best[0] * best[2], best[1]


def width_at(widths, t):
    for (t0, w0), (t1, w1) in zip(widths, widths[1:]):
        if t0 <= t <= t1:
            return w0 + (w1 - w0) * mk.smoothstep(t0, t1, t)
    return widths[-1][1]


def streak(d, t):
    """How far a point (its distance from the seam, its place along it) lies outside the glint's streaks (inside: < 0)."""
    return min(abs(d) - width_at(GLINT_W, t), abs(d - SECOND[0]) - width_at(SECOND[1], t))


def halo(d, t):
    """The same of the halo round the glint."""
    return abs(d) - width_at(GLINT_W, t) * HALO[0] - HALO[1] * mk.smoothstep(0.0, 0.12, min(t, 1 - t))


def glass_z(x, y):
    """The pane's height: its edge in the frame, bulging out of it."""
    u, v = (x - (PIT[0] + PIT[1]) / 2) / (PIT[1] - PIT[0]) * 2, y / PIT[3]
    return GLASS_Z + GLASS_BULGE * (1 - u * u) * (1 - v * v)


def pane(name, m, keep=None):
    """The pane, the glint on it a bright streak with a soft halo; keep (1 or -1): the leaf on that side of the seam
    only, its edges GLASS_T thick."""
    inset = 0.0 if keep is None else 0.45   # (the tilted leaves clear of the frame)
    x0, x1, y0, y1 = PIT[0] + inset, PIT[1] - inset, PIT[2] + inset, PIT[3] - inset
    nx, ny = 16, 19
    line = seam_polyline()
    bm = bmesh.new()
    grid = [[bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, 0.0)) for i in range(nx + 1)]
            for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))

    # Cut along the seam (and the second streak's middle), then along the streaks' and the halo's borders.
    for value in (lambda d, t: d, lambda d, t: d - SECOND[0], streak, halo):
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        mk.split_along(bm, {v: value(*seam_distance(v.co.x, v.co.y, line)) for v in bm.verts}, 0.0)
    if keep is not None:
        gone = [f for f in bm.faces
                if seam_distance(*f.calc_center_median().to_2d(), line)[0] * keep < 0]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
    for v in bm.verts:
        v.co.z = glass_z(v.co.x, v.co.y)
    top = set(bm.faces)
    if keep is not None:
        rim = [e for e in bm.edges if len(e.link_faces) == 1]
        made = bmesh.ops.extrude_edge_only(bm, edges=rim)["geom"]
        bmesh.ops.translate(bm, verts=[g for g in made if isinstance(g, bmesh.types.BMVert)], vec=(0, 0, -GLASS_T))
    obj = k.mesh_object(name, [], [])
    for key in ("glass", "glint", "halo", "glass_edge"):
        obj.data.materials.append(m[key])
    for f in bm.faces:
        d, t = seam_distance(*f.calc_center_median().to_2d(), line)
        f.material_index = 3 if f not in top else 1 if streak(d, t) < 0 else 2 if halo(d, t) < 0 else 0
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    return k.smooth(obj, 35)


def glass(m, state):
    """The glass: whole, or cracked into its two leaves, each moved back from the seam and tilted up at it."""
    if state == "closed":
        return [pane("pane", m)]
    made = []
    line = seam_polyline()
    direction = (line[-1] - line[0]).normalized()
    for keep in (1, -1):
        leaf = pane("leaf%d" % keep, m, keep)
        away = Vector((-direction.y, direction.x, 0)) * keep     # towards the leaf, away from the seam
        far = max((Vector((x, y, 0)) for x in PIT[:2] for y in PIT[2:]), key=lambda q: (q - line[0]).dot(away))
        pivot = Vector((far.x, far.y, GLASS_Z))
        tilt = Matrix.Translation(pivot) @ Matrix.Rotation(LEAF_TILT_3 * -keep, 4, direction) @ \
            Matrix.Translation(-pivot)
        if (tilt @ Vector((*line[20].to_2d(), GLASS_Z))).z < GLASS_Z:
            tilt = Matrix.Translation(pivot) @ Matrix.Rotation(LEAF_TILT_3 * keep, 4, direction) @ \
                Matrix.Translation(-pivot)
        leaf.data.transform(Matrix.Translation(away * LEAF_GAP_3) @ tilt)
        made.append(leaf)
    return made


# --- The machine ------------------------------------------------------------------------------------------------

def pod(name, x, y_back, y_front, half_w, top, half_h, mat_body, mat_slot):
    """An egg-shaped pod lying along y, broadest towards its back, its top at `top`, its slot (a band down its
    middle) painted."""
    rings = []
    steps = 16
    for i in range(steps + 1):
        s = i / steps                     # 0 at the front tip .. 1 at the back
        y = y_front + (y_back - y_front) * s
        # The egg's profile: rises fast at the back, tapers long to the front.
        if s <= POD_WIDEST:
            f = math.sin((math.pi / 2) * (s / POD_WIDEST)) ** 0.85
        else:
            f = math.cos((math.pi / 2) * ((s - POD_WIDEST) / (1 - POD_WIDEST))) ** 0.6
        f = max(f, 0.02)
        rings.append(k.ring(y, half_w * f, half_h * f, 20, z=top - half_h, x=x))
    obj = k.loft(name, rings[1:-1], mat_body, start_point=(x, y_front, top - half_h * 1.1),
                 end_point=(x, y_back, top - half_h))
    width = half_w * SLOT_W
    floor = top - half_h * 0.45          # the slot runs over the pod's upper part only
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    mk.split_along(bm, {v: abs(v.co.x - x) - width for v in bm.verts}, 0.0)
    mk.split_along(bm, {v: floor - v.co.z for v in bm.verts}, 0.0)
    bm.to_mesh(obj.data)
    bm.free()
    k.smooth(obj, 70)
    if mat_slot is not None:
        mk.paint(obj, lambda c, n: mat_slot if abs(c.x - x) < width and c.z > floor else None)
    return obj


def machine(m, rise):
    """The pods, the base under them, the claws; moved down by (1 - rise) of its height and cut at the floor."""
    parts = []
    for i, (x, yb, yf, hw, top, hh) in enumerate(PODS):
        parts.append(pod(f"pod{i}", x, yb, yf, hw, top, hh, m["pod"], m[("slot", i)]))
    bx, by, bw, bd, bh = BASE
    base = mk.lathe("base", [(0.01, 0.0), (1.0, 0.0), (1.0, bh * 0.7), (0.85, bh), (0.01, bh)], (bx, by), m["base"],
                    32, squash=(bw, bd))
    k.smooth(base, 40)
    parts.append(base)
    arm = mk.smooth_tube("claw", CLAW_ARM, m["claw"], 12)
    k.smooth(arm, 60)
    parts.append(arm)
    # The blade: rounded-box sections along its path, turned to face along it, lit along its top.
    pts = mk.chaikin([tuple(p) for p in CLAW_BLADE], 2, closed=False)
    rings = []
    for i, (x, y, z, hw, hh) in enumerate(pts):
        a, b = Vector(pts[max(i - 1, 0)][:3]), Vector(pts[min(i + 1, len(pts) - 1)][:3])
        t = (b - a).normalized()
        side = Vector((-t.y, t.x, 0)).normalized()
        up = side.cross(t).normalized()
        if up.z < 0:
            up = -up
        ring = []
        for j in range(16):
            u, v = mk.superellipse_point(2 * math.pi * j / 16, 2.6)
            ring.append(Vector((x, y, z)) + side * (u * hw) + up * (v * hh))
        rings.append(ring)
    blade = k.loft("blade", rings, m["claw"], end_point=tuple(pts[-1][:3]))
    k.smooth(blade, 50)
    mk.paint(blade, lambda c, n: m["claw_dark"] if n.z < -0.3 else None)
    parts.append(blade)
    for obj in list(parts):
        if obj.name in ("claw", "blade"):
            parts.append(k.mirror_x(obj, obj.name + "_r"))
    height = max(p[4] for p in PODS)
    drop = (1.0 - rise) * height - MACHINE_LIFT
    for obj in parts:
        mk.apply(obj)
        obj.data.transform(Matrix.Translation((AXIS_X, 0, -drop)))
        if min(v.co.z for v in obj.data.vertices) < FLOOR_TOP * 0.5:  # what is below the pit's floor is cut away
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                                   plane_co=(0, 0, FLOOR_TOP * 0.5), plane_no=(0, 0, -1), clear_outer=True)
            bm.to_mesh(obj.data)
            bm.free()
    return [o for o in parts if len(o.data.polygons) > 0]


def pin(m):
    """A speck at PIN_Z (a triangle a thousandth of a pixel across, in the pit's middle): every frame reaches as
    high, so all have the same bounds."""
    e = 0.001
    x = AXIS_X
    return k.mesh_object("pin", [(x, 0, PIN_Z), (x + e, 0, PIN_Z), (x, e, PIN_Z)], [(0, 1, 2)], m["floor"])


# --- Build --------------------------------------------------------------------------------------------------------

def materials(body, slots):
    glow = k.level_palette()

    def mat(name, index, strength=0.0, metallic=0.1, roughness=0.3):
        if strength > 0:
            return k.material(name, palette=index, metallic=metallic, roughness=roughness, emission=glow[index],
                              emission_strength=strength)
        return k.material(name, palette=index, metallic=metallic, roughness=roughness)
    m = {
        "frame": mat("hatch_frame", 0x69, metallic=0.1, roughness=0.45),
        "frame_dark": mat("hatch_frame_dark", 0x66, metallic=0.1, roughness=0.5),
        "floor": mat("hatch_floor", 0x34, metallic=0.05, roughness=0.6),
        "floor_dark": mat("hatch_floor_dark", 0x33, metallic=0.05, roughness=0.6),
        "seam": mat("hatch_floor_seam", 0x60, metallic=0.0, roughness=0.8),
        "glass": k.material("hatch_glass", palette=0x35, metallic=0.0, roughness=0.42, alpha=0.14),
        "glint": k.material("hatch_glint", palette=0x6d, metallic=0.0, roughness=0.42, alpha=0.6),
        "halo": k.material("hatch_halo", palette=0x6a, metallic=0.0, roughness=0.42, alpha=0.2),
        "glass_edge": k.material("hatch_glass_edge", palette=0x6b, metallic=0.0, roughness=0.2, alpha=0.7),
        "claw": mat("hatch_claw", 0x08, metallic=0.55, roughness=0.3),
        "claw_dark": mat("hatch_claw_dark", 0x03, metallic=0.5, roughness=0.4),
        "base": mat("hatch_base", 0x02, metallic=0.4, roughness=0.5),
    }
    if body is not None:
        m["pod"] = mat(f"hatch_pod_{body[0]:x}", body[0], body[1], roughness=0.25)
        for i, (index, strength) in enumerate(slots):
            m[("slot", i)] = mat(f"hatch_slot_{index:x}", index, strength, roughness=0.2)
    return m


def frame_mask():
    mask = [[False] * 24 for _ in range(28)]
    for r in range(2, 26):
        for c in range(1, 22):
            mask[r][c] = True
    return mask


def build():
    options = k.args()
    out = mk.outdir(options)
    only = options.get("only", "").split(",") if "only" in options else None
    for name, sprite, state, rise, body, slots in FRAMES:
        if only and name not in only:
            continue
        k.reset()
        m = materials(body, slots)
        made = frame(m) + pit_floor(m)
        if state is not None:
            made += glass(m, state)
        if rise is not None:
            made += machine(m, rise)
        made.append(pin(m))
        parts = mk.meshes()
        for obj in parts:
            mk.apply(obj)
        bpy.context.view_layer.update()
        if "check" in options:
            mk.compare("%s (C %d, the frame)" % (name, sprite), mk.coverage(parts, 24, 28), frame_mask())
        bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
        mk.report(name, parts, os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, parts)


if __name__ == "__main__":
    build()
