"""The slot of IXMUCANE's and SAWBLADES' rock wall burnt out (sheet 8 sprites 163 above 201 above 239: the slot column's
pieces, enemies 109-111, switch to them when hit hard: 277 -> 163, 203 -> 201, 241 -> 239, dlevel 30; the wall's pieces
share a link, so the whole slot switches together). models.cfg: sprite 8 163 ixm_wall_slot_top_damaged yaw=0
glow=12:0.15:120:-1:18.6, sprite 8 201 ixm_wall_slot_mid_damaged yaw=0, sprite 8 239 ixm_wall_slot_low_damaged yaw=0.

As the sprites draw it (the column's columns and rows, as polish_ixm_wall_slot.py's): the machine burnt black, the red
gone but for glowing cracks running through it (reds and oranges of ramp 7: across its back, round the window (now dark)
and down its left side, a hot patch at the right of the lamp under it (rows 28-31), cracks down the rail and across the
rungs); its foot gone but for a stub at the left; black holes among the stones of the right flank (rows 10-21 and
32-38).

Built from polish_ixm_wall_slot.py's stones and machine (2026-12-22, with them: the critic's findings on the wall): the
stones shot off (BROKEN) are gone, low dark stubs of them left in the holes; of the machine the window's pane and core,
the second lamp of each pair, the foot with its slats and the glow are gone (GONE), a stub of the foot left, the ribs,
rungs, rail and plates knocked askew (bent); then it is painted by the sprite's heat (HEAT: the cracks' shades of ramp 7
under each point, Y of polish_ixm_wall_stones turned round: row()): the faces that look up or to the front cut into a
grid GRID wide where the heat reaches them, in bands with smooth borders (polish_orb_red.band_split): charred black,
dull embers, red, orange, hot (EMBERS).

2026-12-23, the view critic's finding (LAVA II shows this column alone, its neighbours shot: "straight, narrow stone
strips on both sides of an open shaft with bright red machinery" in the sprite, "heaps of big round boulders, a third
wider, the machinery almost black" in the model): the flanks are strips of small stones of their own now (stones()),
inside the sprite's columns 0-5 and 17-24 and 5 pixels lower, so they shade the shaft less; the joint's boulders are
left to the neighbours, who bring them both (polish_ixm_wall_stones.column()). In the shaft the burst pipes the sprite
draws run over the deck, red and glowing (PIPES), and the heat painted on the machine is stronger (HEAT_GAIN, EMBERS).

Options after "--": --outdir <dir> (default assets/models/enemies), --only <model,...>.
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
import polish_ixm_wall_slot as ws  # noqa: E402
import polish_ixm_wall_stones as st  # noqa: E402
from polish_ixm_wall_stones import boulder, splinter  # noqa: E402
from polish_orb_red import band_split  # noqa: E402

# The machine's heat as the damaged sprites draw it (columns 5-16 of rows 0-63): ramp 7's shade (0-c), ramp 4's pinks a
# third of theirs, '-' black, '.' nothing.
HEAT = """
............
............
-..........-
-..........-
------------
----1503332-
----0836664-
--01499aba52
------012317
-----068753a
-0--0-2c7647
-00-1--8a644
-00-3--28832
-00-3--00552
02114--01341
-0--4--00041
0---43220052
1---2-----72
3---10--0-62
450-10--0073
17601---0-73
00880----051
-01a3----021
0012a-----23
301161----22
30103-----22
401220----22
401230---033
401243333233
201256444533
10125a776522
001257110002
--0026210--1
--002560---1
--00174----0
--02450-----
--0320------
--12--------
-0010-------
----10-----0
---012----00
--02220---21
-01310---320
-242----1500
053----24000
-30---120--0
02---0433210
00---0------
----0444442-
----0----0--
----012221--
------------
--------000-
---------00-
---------00-
----------0-
-0010-...-0-
-0100.....1-
-0-........-
--.........-
-..........-
-..........-
-..........-
...........-
"""
HEAT_COL0 = 5
GRID = 1.2                  # the burnt faces are cut into a grid this fine before they are painted (the bevels' narrow
GRID_MIN_AREA = 0.3          # faces, smaller than this, are left: their corners carry the paint)
# The heat's bands: (lowest heat, palette index, emission strength).
EMBERS = [(-99.0, 0x70, 0.0), (1.2, 0x73, 0.3), (3.4, 0x76, 0.65), (5.8, 0x79, 0.85), (8.4, 0x7b, 1.0)]
GONE = ("pane", "core", "hot", "glow", "vent", "slat", "line2", "line3", "rung3", "lamp1", "clamp1")   # burnt away
# The dark core behind the strips (as polish_ixm_wall_slot.CORES, lower and inside the columns).
CORES = {
    "top": [(-11.6, -7.8, 0.0, 26.0, 1.0, 12.5), (5.8, 11.6, 0.0, 26.0, 1.0, 12.5)],
    "mid": [(-11.6, -7.8, -14.5, 0.5, 1.0, 11.5), (5.8, 11.6, -14.5, 0.5, 1.0, 11.5)],
    "low": [(-11.6, -7.8, -22.0, -15.0, 0.0, 5.0), (5.8, 11.6, -22.0, -15.0, 0.0, 5.0)],
}
HEAT_GAIN = 1.45             # the soft field's peaks brought back to the sprite's shades
# The burst pipes over the machine: (piece, points (column, row, z), radius, palette index of its ember).
PIPES = [
    ("top", [(15.9, 6.6, 15.4), (15.7, 12.0, 15.9), (16.0, 19.0, 15.5), (15.7, 28.6, 14.9)], 0.62, 0x76),
    ("top", [(12.2, 7.8, 16.4), (13.4, 10.6, 16.6), (15.2, 13.6, 16.0)], 0.7, 0x79),
    ("top", [(5.6, 16.6, 15.6), (7.4, 19.4, 16.2), (9.6, 23.6, 15.6), (10.0, 25.4, 14.6)], 0.62, 0x79),
    ("top", [(9.4, 9.4, 14.9), (9.2, 13.4, 15.2), (9.6, 17.2, 14.8)], 0.5, 0x73),
    ("mid", [(12.6, 29.8, 15.2), (10.6, 31.4, 15.0), (10.4, 34.6, 13.6), (8.2, 38.4, 12.0), (6.8, 43.2, 10.2)], 0.68, 0x76),
    ("mid", [(16.0, 36.4, 13.0), (14.2, 40.0, 12.4), (11.4, 43.6, 11.4)], 0.6, 0x76),
    ("mid", [(9.6, 45.2, 12.0), (12.6, 45.8, 12.4), (16.0, 45.4, 12.0)], 0.5, 0x76),
]


def stones():
    """The flanks: two straight strips of small stones, inside the sprite's columns; black holes where some are gone."""
    return [
        # Left of the shaft (columns 0-5).
        ("top", boulder(0.3, 4.9, 0.4, 8.4, 20.4, 4, -10, 0x1a, 7, (-0.04, 0.03), glint=(2.0, 3.8, 1.1), seed=81, slope=0.02)),
        ("top", boulder(0.1, 4.6, 7.8, 14.4, 18.2, 4, 6, 0x18, 6, seed=122, slope=0.0)),
        ("top", boulder(1.2, 4.9, 13.8, 18.4, 17.2, 4, 0, 0x17, 6, seed=123, slope=0.0, glint=(3.4, 15.0, 0.5))),
        ("top", boulder(0.1, 3.4, 17.6, 22.2, 14.2, 3, 0, 0x14, 5, (0.3, 0.1), seed=124, slope=0.0)),
        ("top", boulder(0.2, 4.8, 21.6, 28.6, 17.6, 4, 8, 0x19, 7, seed=125, slope=0.0, glint=(3.6, 25.4, 0.7))),
        ("mid", boulder(0.1, 4.7, 28.0, 34.6, 17.0, 3, -8, 0x18, 6, seed=126, slope=0.0)),
        ("mid", boulder(0.3, 3.4, 34.0, 39.6, 15.4, 3, 0, 0x17, 5, seed=127, slope=0.0)),
        ("mid", boulder(2.4, 5.0, 34.8, 44.0, 16.4, 3, -4, 0x19, 6, (0.0, 0.2), glint=(3.9, 40.8, 1.0), seed=85, slope=0.0)),
        ("mid", boulder(0.1, 3.0, 39.2, 46.4, 14.6, 3, 0, 0x17, 6, (0.0, 0.25), seed=128, slope=0.0)),
        ("mid", splinter(3.6, 45.0, 3.8, 60.5, 2.4, 4.4, 1.2, 0x18, 0.2, seed=86)),
        ("mid", splinter(1.3, 45.6, 1.2, 62.0, 2.4, 4.4, 1.2, 0x19, -0.1, seed=129, glint=(0.8, 51.0, 0.5))),
        ("low", splinter(1.4, 53.0, 1.3, 67.5, 2.6, 4.6, 0.9, 0x18, -0.2, seed=87)),
        ("low", splinter(3.7, 53.0, 3.6, 64.0, 2.3, 4.2, 0.6, 0x17, 0.2, seed=88)),
        ("low", boulder(0.3, 4.8, 46.0, 55.0, 8.0, 0, 0, 0x17, 7, (0.0, 0.1), seed=89, slope=0.0)),
        # Right of it (columns 17-24).
        ("top", boulder(17.1, 22.6, 0.6, 9.2, 20.4, 4, 0, 0x1a, 7, (0.05, 0.04), glint=(19.0, 3.4, 0.9), seed=91, slope=0.02)),
        ("top", boulder(20.4, 23.9, 6.4, 12.6, 18.2, 4, 0, 0x18, 6, seed=130, slope=0.0, glint=(21.4, 9.0, 0.6))),
        ("top", boulder(17.2, 20.8, 10.0, 15.6, 14.0, 2, 0, 0x14, 5, (-0.3, 0.1), seed=111, slope=0.0)),
        ("top", boulder(20.0, 23.9, 12.2, 18.4, 17.4, 4, 0, 0x17, 6, seed=131, slope=0.0)),
        ("top", boulder(17.2, 21.2, 15.4, 21.6, 17.0, 4, 8, 0x18, 6, seed=132, slope=0.0, glint=(18.8, 17.8, 0.5))),
        ("top", boulder(20.6, 23.9, 18.2, 24.8, 15.0, 3, 0, 0x16, 5, (-0.2, 0.05), seed=112, slope=0.0)),
        ("top", boulder(17.2, 22.2, 21.4, 28.8, 17.6, 4, -6, 0x19, 7, seed=133, slope=0.0, glint=(18.8, 24.2, 0.6))),
        ("mid", boulder(18.6, 23.9, 28.4, 34.4, 16.8, 3, 0, 0x17, 6, seed=134, slope=0.0)),
        ("mid", boulder(17.2, 20.6, 32.4, 37.8, 13.4, 2, -8, 0x14, 5, (-0.3, 0.3), seed=113, slope=0.0)),
        ("mid", boulder(19.4, 23.9, 34.0, 40.6, 17.0, 3, 0, 0x1a, 7, (0.0, 0.1), glint=(21.0, 37.0, 1.1), seed=135, slope=0.0)),
        ("mid", boulder(17.1, 20.6, 38.0, 46.0, 16.0, 3, 0, 0x18, 6, (0.0, 0.24), glint=(18.4, 41.6, 0.9), seed=95, slope=0.0)),
        ("mid", boulder(20.4, 23.9, 40.2, 47.0, 15.0, 3, 0, 0x17, 6, (0.0, 0.24), seed=136, slope=0.0)),
        ("mid", splinter(18.4, 45.5, 18.3, 62.0, 2.7, 4.6, 1.2, 0x19, 0.0, seed=96, glint=(18.0, 51.0, 0.5))),
        ("mid", splinter(20.6, 46.0, 20.6, 65.5, 2.5, 4.4, 1.4, 0x18, -0.3, seed=97)),
        ("mid", splinter(22.7, 46.0, 22.6, 62.5, 2.3, 4.4, 1.2, 0x17, 0.2, seed=137)),
        ("low", splinter(19.2, 53.0, 19.8, 71.0, 3.8, 5.2, 1.0, 0x18, 0.2, seed=98, glint=(18.8, 63.0, 0.4))),
        ("low", splinter(22.2, 54.0, 21.9, 68.5, 3.0, 4.6, 0.6, 0x17, -0.2, seed=99)),
        ("low", boulder(17.3, 23.6, 45.5, 55.0, 8.4, 0, 0, 0x17, 7, (0.0, 0.1), seed=100, slope=0.0)),
    ]


def pipes(m, parts):
    """The burst pipes, laid over the deck and down the shaft, their torn ends open."""
    for i, (piece, points, radius, index) in enumerate(PIPES):
        path = [Vector((ws.X(c), ws.Y(r), z)) for c, r, z in points]
        obj = mk.smooth_tube(f"pipe{i}", [tuple(p) + (radius,) for p in path], m["ember"][index], 10, 2)
        parts[piece].append(k.smooth(obj, 50))
        for j, (end, before) in enumerate(((path[0], path[1]), (path[-1], path[-2]))):   # a collar at each end
            d = (end - before).normalized()
            collar = mk.lathe(f"pipe_end{i}{j}", [(radius * 0.5, -0.5), (radius + 0.28, -0.5), (radius + 0.28, 0.25),
                                                  (radius * 0.6, 0.35)], (0.0, 0.0), m["black"], 10)
            collar.data.transform(Matrix.Translation(end) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4())
            parts[piece].append(k.smooth(collar, 40))


def row(y):
    """The sprite's row at y on the wall (polish_ixm_wall_stones.Y turned round)."""
    return 28.0 - y if y >= -16.0 else 44.0 + (-16.0 - y) / 0.5


def heat_field():
    rows = HEAT.strip("\n").split("\n")
    a = np.zeros((len(rows), len(rows[0])))
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            a[r, c] = int(ch, 16) if ch not in "-." else 0.0
    # A little soft: the cracks a pixel wide spread a little over the faces round them.
    return np.minimum(ws_blur(a, 0.45) * HEAT_GAIN, 12.0)


def ws_blur(a, sigma):
    r = int(math.ceil(3 * sigma))
    kern = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    kern /= kern.sum()
    out = a
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (r, r)
        p = np.pad(out, pad, mode="edge")
        acc = np.zeros_like(out)
        for i, w in enumerate(kern):
            acc += w * (p[i:i + out.shape[0], :] if axis == 0 else p[:, i:i + out.shape[1]])
        out = acc
    return out


def heat_at(field, co):
    """The heat under a point of the machine: the sprite's pixel there."""
    x, y, _ = co
    rows, cols = field.shape
    uu, vv = x + 12.0 - HEAT_COL0 - 0.5, row(y) - 0.5
    c0, r0 = int(math.floor(uu)), int(math.floor(vv))
    fu, fv = uu - c0, vv - r0

    def at(r, c):
        return field[min(max(r, 0), rows - 1), min(max(c, 0), cols - 1)]
    return ((1 - fu) * (1 - fv) * at(r0, c0) + fu * (1 - fv) * at(r0, c0 + 1) + (1 - fu) * fv * at(r0 + 1, c0) +
            fu * fv * at(r0 + 1, c0 + 1))


def warm(field, f):
    """Whether any heat lies under a face."""
    x0, x1 = min(v.co.x for v in f.verts), max(v.co.x for v in f.verts)
    y0, y1 = min(v.co.y for v in f.verts), max(v.co.y for v in f.verts)
    nx, ny = int((x1 - x0) / 0.7) + 2, int((y1 - y0) / 0.7) + 2
    return any(heat_at(field, (x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1), 0.0)) > EMBERS[1][0] - 0.5
               for i in range(nx) for j in range(ny))


def grid_cut(obj, field):
    """Cuts the faces that look up or to the front, where the heat reaches them, into a GRID-wide grid."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    lo, hi = Vector(obj.bound_box[0]), Vector(obj.bound_box[6])
    for axis in range(3):
        n = Vector((1.0 if axis == 0 else 0.0, 1.0 if axis == 1 else 0.0, 1.0 if axis == 2 else 0.0))
        start = math.floor(lo[axis] / GRID) * GRID
        steps = int(math.ceil((hi[axis] - start) / GRID)) + 1
        for i in range(1, steps):
            value = start + i * GRID
            faces = [f for f in bm.faces if f.calc_area() > GRID_MIN_AREA and
                     ((f.normal.z > 0.7 and axis != 2) or (f.normal.y < -0.7 and axis != 1))]
            faces = [f for f in faces if min(v.co[axis] for v in f.verts) < value < max(v.co[axis] for v in f.verts)]
            faces = [f for f in faces if warm(field, f)]
            if not faces:
                continue
            edges = list({e for f in faces for e in f.edges})
            verts = list({v for f in faces for v in f.verts})
            bmesh.ops.bisect_plane(bm, geom=verts + edges + faces, dist=1e-5, plane_co=n * value, plane_no=n)
            bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return obj


def burn(parts, m, field):
    """The machine burnt: its parts cut into the grid and painted by the heat in bands (charred to hot)."""
    for obj in parts:
        if not obj.name.startswith("trough"):            # (it lies under the deck)
            grid_cut(obj, field)
        values = [heat_at(field, v.co) for v in obj.data.vertices]
        band_split(obj, values, [(lowest, m["ember"][index]) for lowest, index, _ in EMBERS])
        mk.shade(obj, 35)


def bent(obj, seed):
    """A part knocked out of its place: sunk, tilted and shifted a little."""
    rng = np.random.default_rng(900 + seed)
    lo, hi = mk.bounds([obj])
    c = (lo + hi) / 2
    turn = Matrix.Rotation(math.radians(rng.uniform(-9, 9)), 4, "Z")
    turn = turn @ Matrix.Rotation(math.radians(rng.uniform(-6, 6)), 4, "Y")
    move = Vector((rng.uniform(-0.3, 0.3), rng.uniform(-0.3, 0.3), rng.uniform(-0.9, -0.2)))
    obj.data.transform(Matrix.Translation(c + move) @ turn @ Matrix.Translation(-c))


def damaged_machine(m):
    """polish_ixm_wall_slot's machine without what burnt away, its ribs, rungs and rail bent, a stub of its foot."""
    parts = ws.machine(m)
    for piece in parts:
        keep = []
        for i, obj in enumerate(parts[piece]):
            if obj.name.startswith(GONE) and not obj.name.startswith("vent_"):
                bpy.data.objects.remove(obj)
                continue
            if obj.name.startswith(("rib", "rung", "rail", "plate", "tube", "vent_rib", "wing_rail", "lamp0")):
                bent(obj, i)
            keep.append(obj)
        parts[piece] = keep
    stub = [(ws.X(5.8), ws.Y(54.0)), (ws.X(9.4), ws.Y(54.0)), (ws.X(8.6), ws.Y(57.0)), (ws.X(7.4), ws.Y(58.2)),
            (ws.X(7.0), ws.Y(61.0)), (ws.X(5.8), ws.Y(60.0))]
    obj = mk.prism("stub", stub, 0.0, 3.4, m["black"])
    parts["low"].append(ws.finish(obj, 0.35))
    return parts


def materials():
    m = ws.materials()
    pal = k.level_palette()
    m["ember"] = {index: k.material(f"slot_ember_{index:02x}", palette=index, metallic=0.0 if glow == 0 else 0.1,
                                    roughness=0.85 if glow == 0 else 0.5, emission=pal[index] if glow > 0 else None,
                                    emission_strength=glow) for _, index, glow in EMBERS}
    m["dark"] = m["ember"][EMBERS[1][1]]
    m["black"] = m["ember"][0x70]
    return m


def build():
    options = k.args()
    k.reset()
    bpy.context.scene.view_settings.view_transform = "Standard"
    m = materials()
    col = st.Column(st.column(stones(), left=False, right=False), CORES, st.box_distance(ws.MACHINE))
    parts = damaged_machine(m)
    field = heat_field()
    for some in parts.values():
        burn(some, m, field)
    pipes(m, parts)
    ws.export_pieces(options, m, col, parts, suffix="_damaged")


if __name__ == "__main__":
    build()
