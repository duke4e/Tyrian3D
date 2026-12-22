"""The two ends of IXMUCANE's and SAWBLADES' rock wall (sheet 8: the left end 169 above 207 above 245, the right end 161
above 199 above 237; 2x2 sprites, one 24 x 84 column each, its rock in rows 4-69; enemies 115, 116, 117 and 118, 119,
120, the low ones armour 0, the others 254; on the sky, ground or top layer as the events put the wall; episode 7's LAVA
II shows the two upper pieces of each). models.cfg: sprite 8 169 ixm_wall_end_l_top yaw=0, 8 207 ixm_wall_end_l_mid, 8
245 ixm_wall_end_l_low, 8 161 ixm_wall_end_r_top, 8 199 ixm_wall_end_r_mid, 8 237 ixm_wall_end_r_low, drawn at their own
origin. Each end meets a slot (polish_ixm_wall_slot.py): the left end's right edge the slot's left one, the right end's
left edge the slot's right one.

The right end is the left end's pixels mirrored and one row higher, shade for shade: here its stones are the left end's
mirrored (Stone.mirrored), without the row, and the joint's stones, which are not mirrored, at its left edge.

As the sprites and their 4x upscales draw the left end (columns and rows of its column): rock in the right half only. A
stone running back to the slot's skyline (rows 5-12), the large six-sided one with its lit top (rows 10-24, columns
12-21), two small ones with glints (rows 24-31 and 30-37, the second standing on its corner), then two long ones upright
side by side with a dark cleft between (rows 36-53 and 43-61), and the last splinter, tapering to a point (rows 54-70).

Built 2026-12-22 (the critic's findings: the low pieces "flat", "a plain brown slab", 2-3 of 10, the others "stones on a
straight-walled box", 5-6): each of these is a stone of its own (stones()), standing from the ground, more of them lower
down the outer side, so the end is a pile of rock on all its sides. The low piece is what its sprite draws, two
splinters and the stones that hold them, 11 pixels high; it was the whole end's stump up to height 11 (44 pixels deep,
its cut top flat), out of its sprite's place. How a stone is made, the joint and the colours: polish_ixm_wall_stones.py.
Before that (2026-10-22) the end was the slab of the rock column rounded off and cut by planes.

Options after "--": --outdir <dir> (default assets/models/enemies), --only <model,...>.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_ixm_wall_stones as st  # noqa: E402
from polish_ixm_wall_stones import boulder, splinter  # noqa: E402

TARGET = {"top": 3200, "mid": 4200, "low": 2200}      # triangles

# The dark core behind the left end's stones: blocks (x0, x1, y0, y1, z0, z1).
CORES = {
    "top": [(5.0, 12.0, 3.5, 17.5, 1.0, 14.5)],
    "mid": [(6.5, 12.0, -14.5, 1.0, 1.0, 13.0)],
    "low": [(8.0, 12.0, -21.5, -15.0, 0.0, 5.0)],
}


def stones():
    """The left end's own stones (columns c0-c1, rows r0-r1 of the sprites, crest), piece by piece."""
    return [
        # The top: a stone running back to the slot's skyline, the big six-sided one with its lit top, its flank below.
        ("top", boulder(18.4, 25.4, 4.6, 12.0, 19.6, 1, 38, 0x17, 6, (0.12, -0.05), seed=61, slope=0.05)),
        ("top", boulder(12.4, 21.4, 9.8, 24.2, 22.8, 1, -8, 0x18, 6, (-0.10, -0.03), 0.62, glint=[(15.6, 12.4, 0.9),
                        (17.8, 15.0, 0.5)], seed=62, slope=0.04, cracks=[(-28, -1.6, 0.34, 1.0)])),
        ("top", boulder(12.3, 17.4, 19.6, 27.0, 14.6, 0, 10, 0x17, 6, (-0.2, 0.0), seed=63, slope=0.1)),
        ("top", boulder(13.6, 19.6, 7.6, 15.0, 13.4, 0, -20, 0x17, 6, (-0.2, -0.15), seed=64, slope=0.12)),
        ("top", boulder(16.4, 24.6, 20.6, 30.6, 13.6, 0, 6, 0x17, 7, (0.0, 0.15), seed=59, slope=0.06)),
        # The middle: two small stones with glints, then the long ones standing down the front, a cleft between them.
        ("mid", boulder(13.6, 19.4, 24.0, 31.4, 18.4, 0, 12, 0x18, 6, (-0.1, 0.02), glint=(16.4, 27.2, 1.0), seed=65,
                        slope=0.06)),
        ("mid", boulder(15.6, 22.4, 30.2, 37.0, 19.8, 1, 45, 0x18, 4, (-0.05, 0.05), 0.4, glint=(19.4, 32.2, 1.1),
                        seed=66)),
        ("mid", boulder(13.0, 18.2, 31.0, 40.0, 12.0, 0, 0, 0x17, 6, (-0.25, 0.05), seed=67, slope=0.12)),
        ("mid", boulder(14.2, 19.4, 36.4, 53.6, 17.6, 0, 3, 0x18, 6, (0.0, 0.42), 0.4, glint=(16.8, 42.6, 1.1), seed=68,
                        slope=0.04)),
        ("mid", splinter(20.9, 43.0, 20.6, 61.5, 3.8, 5.0, 1.0, 0x18, -0.3, seed=69, glint=(20.4, 49.0, 0.6))),
        # The foot: the last splinters, tapering to a point, and the stones that hold them.
        ("low", splinter(21.4, 51.5, 21.4, 71.0, 4.6, 5.6, 1.0, 0x19, -0.2, seed=70, glint=(21.6, 62.0, 0.4))),
        ("low", splinter(18.2, 52.0, 19.2, 67.0, 3.8, 4.8, 0.6, 0x18, 0.3, seed=71)),
        ("low", boulder(14.8, 20.0, 45.5, 56.0, 7.2, 0, 8, 0x17, 6, (-0.15, 0.15), seed=72)),
        ("low", boulder(18.6, 24.6, 44.5, 54.5, 9.6, 0, -6, 0x17, 7, (-0.05, 0.1), seed=73, glint=(20.4, 47.0, 0.4))),
    ]


def ends():
    """(the models' name, the column's stones, its core): the left end; the right one its stones mirrored, the joint's
    (which are not mirrored) at its left edge."""
    left = stones()
    right = [(piece, s.mirrored()) for piece, s in left]
    mirror = {piece: [(-x1, -x0, *rest) for x0, x1, *rest in blocks] for piece, blocks in CORES.items()}
    return [("ixm_wall_end_l", st.column(left, left=False), CORES),
            ("ixm_wall_end_r", st.column(right, right=False), mirror)]


def build():
    options = k.args()
    only = set(options["only"].split(",")) if "only" in options else None
    k.reset()
    bpy.context.scene.view_settings.view_transform = "Standard"
    mats = st.rock_materials()
    for base, own, cores in ends():
        if only and not any(n.startswith(base) for n in only):
            continue
        col = st.Column(own, cores)
        for piece in st.PIECES:
            name = "%s_%s" % (base, piece)
            if only and name not in only:
                continue
            obj = st.rock(col, piece, name, TARGET[piece], mats)
            st.write(options, name, piece, [obj])
            bpy.data.objects.remove(obj)


if __name__ == "__main__":
    build()
