"""The rock column of IXMUCANE's and SAWBLADES' wall (sheet 8 sprites 167 above 205 above 243, 2x2 each: one 24 x 84
column, its rock rows 0-69; enemies 112, 113, 114, on the sky, ground or top layer as the events put the wall; episode
7's LAVA II shows its two upper pieces). models.cfg: sprite 8 167 ixm_wall_rock_top yaw=0, sprite 8 205
ixm_wall_rock_mid yaw=0, sprite 8 243 ixm_wall_rock_low yaw=0, the models drawn at their own origin.

The levels build the wall from columns of three sprites, 24 pixels apart: a left end (169 / 207 / 245,
polish_ixm_wall_ends.py), a slot (277 / 203 / 241, polish_ixm_wall_slot.py), one or three of these rock columns, a slot
and a right end (161 / 199 / 237).

As the sprites and their 4x upscales draw it (columns and rows of the 24 x 84 column; tans of ramp 1): four round
cobbles standing against the sky (rows 0-9), stones of every size under them with dark clefts between, the largest lying
across the middle (rows 13-24) and below it to the right (rows 23-39), glints on the crests; a front row of taller
stones (rows 36-52), and from under it a curtain of upright splinters with pointed lower ends at different heights (rows
45-69).

Built 2026-12-22 (the critic's finding: "the upper row of stones is a stretched smear from above and the front below is
bare planes", "torn stripes on the side wall", "stones' flat tops with steps", form 5-6 of 10): each of those stones and
splinters is a solid of its own, listed in stones() where the sprite has it, belonging to one of the three pieces. How a
stone is made, the joint with the next column and the colours: polish_ixm_wall_stones.py. Heights: the cobbles 23 to 25,
the big stones 22 to 23, the small ones between them 17 to 20, the front row 17 to 18, the splinters falling from 16 to
the ground 12 pixels in front of them. Under the front of the top piece lie stones that only show when it is seen alone
(the critic's boards). Before that (2026-10-20) the wall was one weathered slab with a bed of domes 2 pixels high on it
and an upright cliff, cut into pieces by planes.

This file also keeps the helpers that polish_ixm_maw.py and polish_claw_dome.py take from it (fill, sample, blur2,
decimate, shade_like, assign).

Options after "--": --outdir <dir> (default assets/models/enemies), --only <model,...>.
"""
import math
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_ixm_wall_stones as st  # noqa: E402
from polish_ixm_wall_stones import boulder, splinter  # noqa: E402

TARGET = {"top": 4600, "mid": 5400, "low": 3000}      # triangles
NAMES = {"top": "ixm_wall_rock_top", "mid": "ixm_wall_rock_mid", "low": "ixm_wall_rock_low"}

# The dark core behind the stones: blocks (x0, x1, y0, y1, z0, z1).
CORES = {
    "top": [(-12.0, 12.0, 3.5, 21.0, 1.0, 15.5)],
    "mid": [(-12.0, 12.0, -14.5, 1.0, 1.0, 14.5)],
    "low": [(-12.0, 12.0, -22.5, -15.0, 0.0, 6.0)],
}


def stones():
    """The column's own stones (columns c0-c1, rows r0-r1 of the sprite, crest), piece by piece."""
    return [
        # The skyline: four cobbles standing free at the back.
        ("top", boulder(0.4, 4.4, 1.6, 7.6, 22.9, 5, 24, 0x18, 6, (0.05, 0.05), glint=(2.0, 5.0, 0.8), seed=11)),
        ("top", boulder(4.7, 10.3, 1.0, 6.9, 24.4, 5, 0, 0x19, 7, (0.05, 0.0), glint=(6.7, 3.4, 0.8), seed=12)),
        ("top", boulder(11.2, 16.3, 0.2, 8.6, 25.6, 5, 0, 0x19, 7, (0.08, -0.05), glint=(13.4, 3.2, 1.0), seed=13)),
        ("top", boulder(16.2, 22.2, 1.0, 9.6, 24.6, 5, 8, 0x19, 7, (-0.05, 0.05), glint=(18.6, 4.0, 0.5), seed=14)),
        # The second row, and the big stone lying across the middle.
        ("top", boulder(3.1, 11.8, 5.6, 14.2, 21.4, 3, 20, 0x17, 7, (0.05, 0.1), glint=(5.5, 7.4, 0.7), seed=15)),
        ("top", boulder(14.4, 18.6, 7.6, 11.9, 21.2, 5, 0, 0x18, 6, seed=16, glint=(16.3, 9.4, 0.4))),
        ("top", boulder(1.6, 18.6, 12.8, 23.8, 23.0, 2, 33, 0x18, 8, (-0.06, 0.12), 0.5, glint=[(12.0, 14.0, 0.8),
                        (10.2, 17.4, 0.4)], seed=17, cracks=[(75, 2.2, 0.32, 0.9), (20, -2.6, 0.26, 0.7)])),
        ("top", boulder(15.8, 23.0, 17.2, 25.0, 19.8, 3, -20, 0x17, 7, (-0.1, 0.1), glint=(18.5, 19.4, 0.3), seed=18)),
        # Seen only when the piece stands alone: the stones under its front.
        ("top", boulder(-0.5, 7.5, 21.0, 31.0, 13.0, 0, 8, 0x17, 7, (0.0, 0.15), seed=26, slope=0.08)),
        ("top", boulder(6.6, 15.4, 20.5, 32.0, 14.6, 0, -6, 0x17, 7, (0.0, 0.15), seed=27, slope=0.06)),
        ("top", boulder(14.6, 24.4, 21.0, 30.6, 12.4, 0, 10, 0x17, 7, (0.0, 0.15), seed=28, slope=0.08)),
        ("mid", boulder(3.6, 8.4, 21.4, 29.6, 16.6, 3, 10, 0x17, 6, (0.0, 0.05), seed=25)),
        ("mid", boulder(6.6, 11.0, 23.6, 30.6, 18.2, 3, -8, 0x17, 6, (0.0, 0.1), seed=19)),
        ("mid", boulder(10.2, 22.8, 22.8, 39.4, 21.8, 2, 0, 0x18, 8, (0.02, 0.09), 0.55, glint=(13.8, 25.6, 0.7),
                        seed=20, cracks=[(105, 2.4, 0.32, 1.0), (30, -4.2, 0.28, 0.8)])),
        ("mid", boulder(3.4, 11.4, 31.0, 38.6, 18.9, 2, 14, 0x18, 7, (0.0, 0.12), glint=(6.2, 33.2, 0.5), seed=21)),
        # The front row: stones stepping down and forward between the splinters.
        ("mid", boulder(2.4, 12.0, 36.6, 52.4, 17.9, 3, -14, 0x18, 7, (0.02, 0.3), glint=[(5.4, 42.4, 1.0),
                        (9.0, 38.8, 0.4)], seed=22, cracks=[(100, -1.6, 0.3, 0.9)])),
        ("mid", boulder(9.8, 15.2, 39.4, 51.4, 16.8, 3, 6, 0x18, 6, (0.0, 0.32), glint=(11.9, 44.4, 1.0), seed=23)),
        ("mid", boulder(14.6, 20.8, 37.6, 47.0, 17.8, 3, 24, 0x18, 6, (-0.04, 0.22), glint=(17.2, 41.0, 0.8), seed=24)),
        # The curtain of splinters.
        ("mid", splinter(6.2, 48.0, 6.6, 68.0, 5.0, 5.0, 0.6, 0x16, 0.2, seed=31)),
        ("mid", splinter(10.6, 47.5, 10.0, 63.5, 3.6, 4.6, 1.8, 0x18, -0.3, seed=32, glint=(10.0, 53.5, 0.5))),
        ("mid", splinter(16.4, 44.5, 14.8, 64.0, 7.4, 6.4, 2.4, 0x18, -0.25, seed=33, glint=(14.8, 49.0, 0.5))),
        ("mid", splinter(20.8, 46.0, 20.2, 65.5, 4.0, 4.6, 1.2, 0x17, 0.3, seed=34)),
        # The foot, coming out from under the curtain.
        ("low", splinter(2.6, 53.0, 3.0, 67.5, 4.4, 5.4, 0.9, 0x17, -0.3, seed=41)),
        ("low", splinter(6.6, 55.0, 6.2, 72.0, 4.2, 5.4, 1.2, 0x17, 0.35, seed=42, glint=(7.0, 63.0, 0.3))),
        ("low", splinter(11.0, 52.0, 11.6, 72.0, 5.2, 5.6, 1.0, 0x18, -0.2, seed=43, glint=(10.8, 65.0, 0.3))),
        ("low", splinter(15.2, 55.5, 14.8, 69.0, 3.6, 4.8, 0.5, 0x16, 0.2, seed=44)),
        ("low", splinter(18.6, 51.5, 18.0, 72.5, 5.4, 6.0, 1.3, 0x18, 0.3, seed=45, glint=(18.0, 64.0, 0.3))),
        ("low", splinter(21.8, 56.0, 22.2, 69.0, 3.4, 4.8, 0.6, 0x17, -0.3, seed=46)),
        ("low", boulder(7.8, 13.6, 47.0, 57.0, 8.2, 0, 10, 0x16, 6, (0.05, 0.1), seed=47)),
        ("low", boulder(13.0, 19.6, 45.5, 56.0, 9.4, 0, -12, 0x16, 7, (-0.05, 0.1), seed=48)),
        ("low", boulder(1.0, 7.4, 46.0, 55.5, 9.0, 0, 0, 0x16, 7, (0.0, 0.1), seed=49)),
    ]


# --- What polish_ixm_maw.py and polish_claw_dome.py share -------------------------------------------------------------

def fill(a, steps=12):
    """The pixels without a value take their neighbours' (step by step outwards)."""
    a = a.copy()
    for _ in range(steps):
        known = ~np.isnan(a)
        if known.all():
            break
        v = np.pad(np.where(known, a, 0.0), 1)
        kn = np.pad(known.astype(np.float64), 1)
        acc = v[:-2, 1:-1] + v[2:, 1:-1] + v[1:-1, :-2] + v[1:-1, 2:]
        cnt = kn[:-2, 1:-1] + kn[2:, 1:-1] + kn[1:-1, :-2] + kn[1:-1, 2:]
        new = ~known & (cnt > 0)
        a[new] = acc[new] / cnt[new]
    a[np.isnan(a)] = 0.0
    return a


def sample(a, u, v):
    """Bilinear sample of a pixel array a[row, column] at pixel coordinates u (column, edges) and v (row, edges)."""
    rows, cols = a.shape
    uu, vv = np.asarray(u, float) - 0.5, np.asarray(v, float) - 0.5
    c0, r0 = np.floor(uu).astype(int), np.floor(vv).astype(int)
    fu, fv = uu - c0, vv - r0

    def at(r, c):
        return a[np.clip(r, 0, rows - 1), np.clip(c, 0, cols - 1)]
    return ((1 - fu) * (1 - fv) * at(r0, c0) + fu * (1 - fv) * at(r0, c0 + 1) + (1 - fu) * fv * at(r0 + 1, c0) +
            fu * fv * at(r0 + 1, c0 + 1))


def blur2(a, sigma, step):
    """A Gaussian blur of a 2D field sampled step pixels apart."""
    s = sigma / step
    r = int(math.ceil(3 * s))
    kernel = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    kernel /= kernel.sum()
    out = a
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (r, r)
        p = np.pad(out, pad, mode="edge")
        acc = np.zeros_like(out)
        for i, w in enumerate(kernel):
            acc += w * (p[i:i + out.shape[0], :] if axis == 0 else p[:, i:i + out.shape[1]])
        out = acc
    return out


def decimate(obj, rim, target):
    """Collapses the rock's triangles to about target, the vertices on the cuts kept where they are."""
    n = len(obj.data.polygons)
    if n <= target:
        return obj
    group = obj.vertex_groups.new(name="free")
    group.add([i for i in range(len(obj.data.vertices)) if i not in rim], 1.0, "REPLACE")
    if rim:
        group.add(sorted(rim), 0.0, "REPLACE")
    mod = obj.modifiers.new("decimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = target / n
    mod.use_collapse_triangulate = True
    mod.vertex_group = "free"
    mod.vertex_group_factor = 1000.0
    mk.apply(obj)
    obj.vertex_groups.clear()
    return obj


def shade_like(obj, shading):
    """The piece's normals those of the dense whole at the same points, the caps flat."""
    mesh = obj.data
    normals = []
    for poly in mesh.polygons:
        flat = poly.material_index == 1
        for li in poly.loop_indices:
            n = None if flat else shading.normal(mesh.vertices[mesh.loops[li].vertex_index].co, poly.center)
            normals.append(tuple(n if n is not None else poly.normal))
    mesh.normals_split_custom_set(normals)


def assign(obj, indices, mats):
    mesh = obj.data
    used = sorted(set(indices.tolist()))
    mesh.materials.clear()
    for u in used:
        mesh.materials.append(mats[u])
    slot = {u: s for s, u in enumerate(used)}
    mesh.polygons.foreach_set("material_index", [slot[u] for u in indices.tolist()])
    mesh.update()


# --- Models -----------------------------------------------------------------------------------------------------------

def build():
    options = k.args()
    only = set(options["only"].split(",")) if "only" in options else None
    k.reset()
    bpy.context.scene.view_settings.view_transform = "Standard"
    mats = st.rock_materials()
    col = st.Column(st.column(stones()), CORES)
    for piece in st.PIECES:
        name = NAMES[piece]
        if only and name not in only:
            continue
        obj = st.rock(col, piece, name, TARGET[piece], mats)
        st.write(options, name, piece, [obj])
        bpy.data.objects.remove(obj)


if __name__ == "__main__":
    build()
