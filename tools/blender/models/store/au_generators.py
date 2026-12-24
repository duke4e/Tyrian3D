"""The store illustration's generators (batch AU): the pictures the store draws in the middle of
the ship for the generator (store.json "generators"), as models standing on the ship's deck (their
base at z = 0, models.cfg `origin`; au_rear_kit.py has the conventions). Each stands on a pipe
running back down the ship's middle towards the rear gun; their energy glows (emission).

- store_generator_16 (weapon picture 16, 31 x 35): Standard MR-9, Advanced MR-12. A reactor block
  with two glowing blue U-shaped channels.
- store_generator_17 (28 x 29): Gencore Custom MR-12. A steel helmet over a glowing blue visor.
- store_generator_18 (21 x 34): Standard MicroFusion. A tall capsule of blue light in a frame.
- store_generator_19 (22 x 35): Advanced MicroFusion. A steel head and a round body with three
  blue lenses.
- store_generator_20 (29 x 35): Gravitron Pulse-Wave. A sphere of fire in a steel gimbal.
- store_generator_new_1 (no picture of the original's: on picture 20's frame): the Keeper Core (assets/content/items.cfg
  generator 7). A sphere of blue energy between two crossed gold rings, four claws holding it.

usage: Blender -b --factory-startup -P au_generators.py -- [--only store_generator_16,...]
           [--preview <directory>] [--check] [--refs <store sheets directory>] [--out <directory>]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import au_rear_kit as a  # noqa: E402

PICTURES = {
    "store_generator_16": (31, 35, """
5-25
4-26
3-27
2-28
2-28
2-28
2-28
2-28
2-28
2-28
2-28
2-28
2-28
2-28
2-28
2-28
2-28
1-28
1-29
1-29
0-30
0-30
0-30
0-30
0-30
1-29
2-28
3-27
5-25
7-23
7-20
8-20
8-20
8-20
8-20
"""),
    "store_generator_17": (28, 29, """
9-18
8-19
7-20
6-21
5-22
4-23
4-23
4-23
4-23
4-23
4-24
0-27
0-27
0-27
0-27
0-27
1-26
2-25
3-24
3-23
3-23
3-23
3-23
3-23
3-23
4-23
5-22
6-21
5 7-20
"""),
    "store_generator_18": (21, 34, """
8-13
7-14
6-15
5-16
5-16
1-19
0-20
0-20
0-20
0-20
0-20
0-3 5-20
0-20
0-20
0-20
0-3 5-20
0-20
0-20
0-20
0-20
0-20
0-20
0-20
0-20
0-20
0-20
0-20
0-20
0-20
0-20
1-19
2-18
3-16
3-16
"""),
    "store_generator_19": (22, 35, """
0-21
0-21
0-21
0-21
0-21
0-21
0-21
0-21
0-21
0-21
0-21
2-19
4-17
6 9-13
8-13
6-16
5-17
5-17
4-18
2-20
1-21
1-21
1-21
1-21
1-21
1-21
1-21
3-20
4-19
5-18
6-17
7-14
7-14
7-14
7-14
"""),
    "store_generator_20": (29, 35, """
4-24
4-24
4-24
4-24
4-24
4-24
4-24
4-24
4-24
2-26
1-27
0-28
0-28
0-28
1-27
2-26
2-26
2-26
3-25
3-25
3-25
3-25
3-25
3-25
4-24
5-23
8-19
9-18
9-18
10-17
10-18
10-18
10-18
10-18
10-18
"""),
}

# Where the store draws each picture (top-left x, y and size), for the --refs ship preview.
PLACEMENTS = {
    "store_generator_16": (62, 84, 31, 35),
    "store_generator_17": (64, 85, 28, 29),
    "store_generator_18": (67, 86, 21, 34),
    "store_generator_19": (66, 84, 22, 35),
    "store_generator_20": (63, 97, 29, 35),
    "store_generator_new_1": (63, 97, 29, 35),
}

M = {}


def mirrored(parts, dx=0.0):
    """Mirror images of the left side's parts across x = dx (the right side)."""
    out = []
    for o in parts:
        copy = a.mirror(o)
        copy.data.transform(a.Matrix.Translation((2 * dx, 0, 0)))
        out.append(copy)
    return out


def path(v, points, z):
    """Pixel-centre points [(column, row)] of view v to model points at heights z (one per point,
    or one for all)."""
    zs = z if isinstance(z, (list, tuple)) else [z] * len(points)
    return [v.at(c, r, h) for (c, r), h in zip(points, zs)]


def stalk(v, c0, c1, r0, r1, gold=None):
    """The pipe the generator stands on, down the middle to the rear gun (columns c0-c1, rows
    r0-r1), and gold pipes beside it (gold: their columns' middles)."""
    x = (v.xe(c0) + v.xe(c1 + 1)) / 2
    r = (v.xe(c1 + 1) - v.xe(c0)) / 2
    a.lathe_axis("stalk", (x, v.ye(r0), 1.4), (x, v.ye(r1 + 1) - 0.4, 1.4),
                 [(0, r * 0.8), (0.1, r), (1, r)], M["steel_light"], 16, squash=0.8)
    for r_ in (r0 + 2.0, r0 + 4.6):
        a.cylinder("stalk_band", (x, v.ye(r_), 1.4), (x, v.ye(r_ + 0.8), 1.4), r + 0.25, M["steel_dark"], segments=16,
                   squash=0.8)
    for gx in gold or ():
        a.lathe_axis("gold_pipe", v.at(gx, r0 - 0.5, 1.0), (v.x(gx), v.ye(r1 + 1) - 0.4, 1.0),
                     [(0, 1.2), (0.12, 1.6), (1, 1.6)], M["gold"], 10)


def generator_16():
    """Standard MR-9 and Advanced MR-12 (picture 16, 31 x 35): a reactor block with a raised
    middle and two vented shoulders at the front, two glowing blue U-shaped channels behind them
    with a bright band between, standing on its pipe."""
    p = a.Picture(PICTURES["store_generator_16"])
    v = p.view()
    a.slab("body", v.outline(rows=(0, 27), epsilon=1.0), -1.5, 2.2, M["steel_mid"], bevel=1.0, segments=2)
    a.block("middle", v.xe(9.4), v.xe(21.6), v.ye(0), v.ye(10.6), -0.5, 5.2, M["steel_light"], 1.0, 3)
    a.block("middle_top", v.xe(11), v.xe(20), v.ye(1.6), v.ye(9.2), 4.6, 5.6, M["steel"], 0.4)
    left = []
    left.append(a.block("shoulder", v.xe(2.2), v.xe(9.6), v.ye(0.8), v.ye(11.4), -0.5, 4.4, M["steel"], 1.4, 3))
    left.append(a.block("vent", v.xe(3.8), v.xe(8.6), v.ye(4.6), v.ye(10.4), 3.4, 4.7, M["black"], 0.3))
    for r in (6.2, 8.2):
        left.append(a.block("vent_slat", v.xe(3.6), v.xe(8.8), v.ye(r), v.ye(r + 0.6), 3.5, 4.6, M["steel_mid"], 0.0))
    # Blue dots beside the channels (columns 4-6, rows 18-20) and in the band (columns 7-8).
    left.append(a.ellipsoid("dot", v.at(5.0, 19.0, 2.6), (1.3, 1.4, 1.0), M["energy"], 10, 6))
    left.append(a.ellipsoid("dot", v.at(7.6, 22.4, 3.6), (1.0, 1.0, 0.8), M["energy"], 10, 6))
    mirrored(left, v.xe(15.5))
    # The upper channel: a U of blue energy in a dark trough (rows 12-20).
    upper = path(v, [(6.4, 12.0), (6.8, 14.2), (8.4, 16.4), (11.2, 17.6), (15.5, 17.9), (19.8, 17.6), (22.6, 16.4),
                     (24.2, 14.2), (24.6, 12.0)], [3.0, 2.8, 2.6, 2.5, 2.5, 2.5, 2.6, 2.8, 3.0])
    a.tube("trough", [(x, y, z - 0.6) for x, y, z in upper], 2.2, M["black"], 10,
           radii=[1.6, 2.2, 2.7, 3.0, 3.1, 3.0, 2.7, 2.2, 1.6], squash=0.7)
    a.tube("channel", upper, 1.8, M["energy"], 12, radii=[1.1, 1.6, 2.1, 2.4, 2.5, 2.4, 2.1, 1.6, 1.1], squash=0.75)
    a.ellipsoid("channel_hot", v.at(10.4, 16.2, 4.2), (1.4, 0.9, 0.5), M["energy_hot"], 10, 6)
    # The bright band (rows 20-23) and the lower channel (rows 22-26).
    a.block("band", v.xe(0.6), v.xe(30.4), v.ye(20.2), v.ye(23.0), -0.5, 3.6, M["steel_light"], 0.9, 2)
    lower = path(v, [(8.0, 22.8), (9.6, 24.6), (12.4, 25.6), (15.5, 25.8), (18.6, 25.6), (21.4, 24.6), (23.0, 22.8)],
                 [3.0, 2.7, 2.6, 2.6, 2.6, 2.7, 3.0])
    a.tube("channel", lower, 1.4, M["energy"], 12, radii=[0.9, 1.3, 1.6, 1.7, 1.6, 1.3, 0.9], squash=0.75)
    stalk(v, 11, 17, 27, 34, gold=(8.6, 20.4))


def generator_17():
    """Gencore Custom MR-12 (picture 17, 28 x 29): a steel helmet of three shells over a glowing blue visor, pointed
    wings to the sides, a second blue arch below in a body split down its middle, a lobe at each of its sides. Until
    2026-12-22 the lower half was an empty flat plate with two blue handles on it (the models' critic); the body, its
    lobes, the wells under the arches, the collar and the helmet's shells are new, the arches stand up as arches."""
    p = a.Picture(PICTURES["store_generator_17"])
    v = p.view()
    cx = v.xe(14)
    # The floor under it all, dark, and the lower body (rows 17-28): two rounded halves, a trench between them.
    a.slab("base", v.outline(rows=(11, 28), epsilon=1.0), -1.5, 1.4, M["steel_dark"], bevel=0.8, segments=1)
    a.block("trench", v.xe(11.4), v.xe(15.6), v.ye(19), v.ye(28.4), 0.0, 1.9, M["black"], 0.2, 1)
    left = [a.loft_y("half", [a.section(v.ye(r), v.xe(c), w, -0.6, z, power=3.2, segments=18) for r, c, w, z in
                              ((28.6, 9.9, 1.4, 1.6), (28.0, 9.7, 2.4, 3.0), (26.4, 9.0, 3.3, 4.3), (24.4, 8.6, 3.8, 4.7),
                               (22.0, 8.4, 4.0, 3.4), (19.6, 8.4, 4.0, 3.6), (17.2, 8.4, 3.8, 3.2))], M["steel_mid"])]
    # The side lobes (columns 3-6, rows 19-26), each with a band and a pale stud.
    left.append(a.ellipsoid("lobe", v.at(4.4, 22.4, 1.9), (2.1, 4.3, 2.9), M["steel"], 14, 9))
    left.append(a.tube("lobe_band", [v.at(4.4 + 2.15 * math.cos(math.radians(d)), 22.4,
                                          1.9 + 2.95 * math.sin(math.radians(d))) for d in range(0, 181, 30)],
                       0.45, M["steel_dark"], 6))
    left.append(a.ellipsoid("lobe_stud", v.at(4.2, 20.2, 4.2), (0.8, 0.9, 0.6), M["steel_light"], 8, 5))
    # The pale cheeks holding the arches (columns 6-7 and 19-20, rows 17-24).
    left.append(a.tube("cheek", [v.at(6.7, 17.0, 3.0), v.at(6.5, 19.0, 3.6), v.at(6.9, 21.8, 3.7), v.at(7.4, 24.4, 3.2)],
                       0.8, M["steel_light"], 7, radii=[0.7, 0.95, 0.95, 0.7]))
    # The wings (rows 11-18): fins sweeping up to pale points, a groove along each.
    wing = [v.at(6.6, 14.4, 1.6), v.at(4.4, 14.2, 2.4), v.at(2.4, 13.2, 3.0), v.at(0.9, 11.9, 3.4)]
    left.append(a.tube("wing", wing, 2.0, M["steel"], 10, radii=[3.2, 2.7, 1.8, 0.9], squash=0.75))
    left.append(a.ellipsoid("wing_tip", v.at(0.7, 11.4, 3.5), (0.95, 0.85, 0.8), M["steel_light"], 10, 6))
    left.append(a.tube("wing_edge", [v.at(5.0, 12.4, 3.6), v.at(3.2, 11.9, 3.9), v.at(1.4, 11.2, 3.8)], 0.5,
                       M["steel_light"], 6, radii=[0.3, 0.55, 0.4]))
    mirrored(left, cx)
    # The upper arch (rows 12-17): a thick arch of blue glass standing over a black well, its light brightest at the
    # upper left; the lamp between its feet (row 17).
    a.block("well", v.xe(7.0), v.xe(20.0), v.ye(12.4), v.ye(18.8), 0.6, 2.2, M["black"], 0.5, 1)
    visor = path(v, [(8.1, 17.2), (8.0, 15.4), (9.2, 13.8), (11.4, 13.2), (13.5, 13.1), (15.6, 13.2), (17.8, 13.8),
                     (19.0, 15.4), (18.9, 17.2)], [2.2, 3.8, 4.9, 5.5, 5.7, 5.5, 4.9, 3.8, 2.2])
    a.tube("visor", visor, 1.6, M["energy"], 12, radii=[1.3, 1.5, 1.65, 1.75, 1.75, 1.75, 1.65, 1.5, 1.3])
    a.tube("visor_core", [(x, y, z + 1.25) for x, y, z in visor[1:8]], 0.7, M["energy_hot"], 8,
           radii=[0.25, 0.75, 0.95, 0.9, 0.7, 0.55, 0.2])
    a.lathe_axis("lamp_socket", v.at(13.5, 17.6, 1.6), v.at(13.5, 17.6, 3.2), [(0, 1.9), (0.8, 1.9), (1, 1.5)],
                 M["steel"], 12)
    a.ellipsoid("lamp", v.at(13.5, 17.6, 3.1), (1.3, 1.1, 0.9), M["energy_hot"], 10, 6)
    # The lower arch (rows 20-23), smaller, over a well of its own; the core in the trench below it.
    a.block("well_low", v.xe(8.4), v.xe(18.6), v.ye(20.2), v.ye(24.6), 1.0, 3.9, M["black"], 0.5, 1)
    arch = path(v, [(9.2, 23.4), (9.2, 22.0), (10.6, 21.0), (13.5, 20.6), (16.4, 21.0), (17.8, 22.0), (17.8, 23.4)],
                [3.4, 4.7, 5.7, 6.2, 5.7, 4.7, 3.4])
    a.tube("arch", arch, 1.4, M["energy"], 12, radii=[1.2, 1.35, 1.45, 1.5, 1.45, 1.35, 1.2])
    a.tube("arch_core", [(x, y, z + 1.05) for x, y, z in arch[1:6]], 0.6, M["energy_hot"], 8,
           radii=[0.3, 0.7, 0.65, 0.5, 0.2])
    a.lathe_axis("core", v.at(13.5, 24.4, 2.6), v.at(13.5, 28.2, 2.2), [(0, 0.9), (0.2, 1.3), (0.9, 1.3), (1, 0.9)],
                 M["steel"], 10)
    # The helmet (rows 0-11): a middle shell high over two side shells, a dark seam either side of it, a rolled collar
    # round its foot.
    a.dome("helmet", cx, v.ye(6.0), 1.4, 9.6, 6.1, 4.0, M["steel"], 28, 7, skirt=1.8)
    crown = [a.section(v.ye(r), v.xe(13.6), w, 1.0, z, power=2.4, segments=18)
             for r, w, z in ((0.2, 2.6, 3.0), (1.0, 3.5, 4.8), (2.6, 4.0, 6.3), (4.8, 4.2, 7.1), (7.2, 4.1, 6.9),
                             (9.2, 3.8, 5.7), (10.6, 3.2, 3.8))]
    a.loft_y("crown", list(reversed(crown)), M["steel_light"], 60)
    for c in (8.9, 18.1):
        seam = path(v, [(c + (0.6 if c < 13 else -0.6), 0.9), (c, 3.0), (c - (0.1 if c < 13 else -0.1), 5.6), (c, 8.2),
                        (c + (0.5 if c < 13 else -0.5), 10.4)], [3.0, 4.6, 5.2, 4.6, 2.9])
        a.tube("seam", seam, 0.42, M["black"], 6)
    collar = path(v, [(4.6, 7.4), (5.6, 9.4), (8.2, 10.9), (11.0, 11.5), (13.5, 11.6), (16.0, 11.5), (18.8, 10.9),
                      (21.4, 9.4), (22.4, 7.4)], [2.4, 2.6, 2.9, 3.4, 3.6, 3.4, 2.9, 2.6, 2.4])
    a.tube("collar", collar, 0.9, M["steel_light"], 8, radii=[0.5, 0.8, 0.95, 1.0, 1.0, 1.0, 0.95, 0.8, 0.5])


def generator_18():
    """Standard MicroFusion (picture 18, 21 x 34): a tall capsule of blue light in a steel frame,
    side rails with red panels, gold feet and the pipe below."""
    p = a.Picture(PICTURES["store_generator_18"])
    v = p.view()
    a.slab("base", v.outline(rows=(2, 30), epsilon=1.0), -1.5, 1.4, M["steel_mid"], bevel=0.8, segments=2)
    cx = v.xe(10.5)
    a.lathe_axis("core", (cx, v.ye(3.0), 2.6), (cx, v.ye(24.0), 2.6),
                 [(0, 0.0), (0.06, 2.6), (0.14, 3.3), (0.86, 3.3), (0.94, 2.6), (1, 0.0)], M["energy"], 20, squash=0.9)
    a.lathe_axis("core_hot", (v.xe(9.6), v.ye(5.4), 4.6), (v.xe(9.6), v.ye(13.0), 4.6),
                 [(0, 0.0), (0.2, 0.7), (0.8, 0.7), (1, 0.0)], M["energy_hot"], 8, squash=0.6)
    a.block("cap", v.xe(5.2), v.xe(15.8), v.ye(0), v.ye(4.4), -0.5, 5.4, M["steel_light"], 1.4, 3)
    a.block("foot_block", v.xe(5.6), v.xe(15.4), v.ye(22.6), v.ye(25.4), -0.5, 4.6, M["steel"], 0.8)
    left = []
    left.append(a.block("frame", v.xe(5.0), v.xe(7.2), v.ye(3.0), v.ye(24.0), -0.5, 4.4, M["steel_light"], 0.6))
    left.append(a.block("rail", v.xe(0.2), v.xe(4.6), v.ye(4.6), v.ye(30.4), -0.5, 3.2, M["steel"], 1.0, 2))
    left.append(a.block("rail_panel", v.xe(1.4), v.xe(3.8), v.ye(10.6), v.ye(18.6), 2.0, 3.6, M["red"], 0.4))
    left.append(a.cylinder("pipe", v.at(4.6, 5.0, 2.0), v.at(4.6, 23.0, 2.0), 0.55, M["gold_dark"], segments=8))
    foot = v.poly([(0.6, 23.8), (6.2, 23.8), (7.2, 34), (2.8, 34), (0.6, 30)])
    left.append(a.slab("foot", foot, -1.0, 2.8, M["gold"], bevel=0.8, segments=2))
    mirrored(left, cx)
    stalk(v, 7, 13, 25, 33)


def generator_19():
    """Advanced MicroFusion (picture 19, 22 x 35): a steel head with two blue lights and a raised
    middle, a neck with red lamps, a round body with three blue lenses, the pipe below."""
    p = a.Picture(PICTURES["store_generator_19"])
    v = p.view()
    cx = v.xe(11)
    a.slab("head", v.outline(rows=(0, 12), epsilon=1.0), -1.0, 3.4, M["steel"], bevel=1.2, segments=3)
    a.block("head_middle", v.xe(7.2), v.xe(14.8), v.ye(0.4), v.ye(12.6), 0.0, 5.0, M["steel_light"], 1.0, 3)
    left = []
    left.append(a.block("light_frame", v.xe(3.4), v.xe(8.4), v.ye(2.4), v.ye(5.6), 2.0, 3.9, M["steel_dark"], 0.4))
    left.append(a.ellipsoid("light", v.at(5.6, 3.6, 3.7), (2.0, 1.2, 0.8), M["energy"], 12, 6))
    left.append(a.ellipsoid("lamp", v.at(6.4, 13.6, 2.8), (0.7, 0.8, 0.6), M["lamp"], 8, 5))
    mirrored(left, cx)
    a.block("neck", v.xe(6.2), v.xe(15.8), v.ye(12.4), v.ye(15.6), -0.5, 2.6, M["steel_dark"], 0.6)
    a.ellipsoid("lamp", v.at(9.6, 13.4, 2.8), (0.7, 0.8, 0.6), M["lamp"], 8, 5)
    # The body (rows 15-30): a round shell with three lenses.
    a.dome("body", cx, v.ye(22.6), -0.5, 10.4, 8.0, 3.8, M["steel"], 28, 8, skirt=1.0)
    for c, r, radius in ((6.0, 22.4, 3.0), (16.0, 22.4, 3.0), (11.0, 27.0, 2.5)):
        x, y = v.x(c), v.y(r)
        z = 2.4 if r < 25 else 1.8
        a.cylinder("lens_ring", (x, y, 0.5), (x, y, z + 0.4), radius * 1.15 + 0.5, M["steel_light"], segments=18,
                   squash=(radius * 0.85 + 0.5) / (radius * 1.15 + 0.5))
        a.dome("lens", x, y, z + 0.3, radius * 1.15, radius * 0.85, 1.5, M["energy"], 18, 5)
        a.ellipsoid("lens_hot", (x - radius * 0.3, y + radius * 0.25, z + 1.5), (0.8, 0.6, 0.3), M["energy_hot"], 8, 4)
    stalk(v, 7, 13, 30, 34)


def generator_20():
    """Gravitron Pulse-Wave (picture 20, 29 x 35): a sphere of red and gold fire held in a steel
    gimbal, its pivots at the sides, flames glowing under it, the pipe below."""
    p = a.Picture(PICTURES["store_generator_20"])
    v = p.view()
    cx = v.xe(14.5)
    cy = v.ye(11.4)
    a.slab("base", v.outline(rows=(8, 26), keep=lambda c, r: 3 <= c <= 25, epsilon=1.0), -1.5, 0.6, M["steel_dark"],
           bevel=0.6)
    # The glow under the sphere (rows 17-25), wider than its gimbal there.
    a.dome("flames", cx, v.ye(21.4), 0.0, 11.8, 4.4, 2.2, M["fire_dim"], 24, 5, skirt=1.0)
    centre, radii = (cx, cy, 0.6), (9.6, 10.6, 5.4)
    a.dome("sphere", centre[0], centre[1], centre[2], *radii, M["fire"], 56, 14, skirt=1.2)
    a.glow_spot("sphere_spot", centre, radii, (v.x(10.4), v.y(6.6)),
                [(6.4, 0.14, M["fire_warm"]), (4.4, 0.28, M["fire_hot"]), (2.4, 0.42, M["fire_core"])])
    a.glow_spot("sphere_spot_low", centre, radii, (v.x(11.0), v.y(16.4)),
                [(3.8, 0.14, M["fire_warm"]), (2.0, 0.28, M["fire_hot"])])
    # The gimbal: a band over the sphere's outline, pivots at the sides, a chin band in front.
    ring = []
    for i in range(41):
        t = math.pi * (-0.12 + 1.24 * i / 40)  # from the right pivot over the top to the left one
        ring.append((cx + 10.4 * math.cos(t), cy + 11.0 * math.sin(t), 1.6 + 1.4 * math.sin(t)))
    a.tube("gimbal", ring, 1.1, M["steel"], 10, squash=0.9)
    chin = path(v, [(4.6, 15.6), (6.6, 19.6), (10.4, 22.6), (14.5, 23.2), (18.6, 22.6), (22.4, 19.6), (24.4, 15.6)],
                [1.6, 2.6, 3.4, 3.6, 3.4, 2.6, 1.6])
    a.tube("chin", chin, 1.4, M["steel_light"], 10, radii=[1.2, 1.4, 1.6, 1.8, 1.6, 1.4, 1.2], squash=0.85)
    left = [a.lathe_axis("pivot", v.at(0.2, 11.6, 2.0), v.at(5.6, 11.6, 2.0),
                         [(0, 1.6), (0.15, 2.4), (0.7, 2.6), (1, 2.0)], M["steel_light"], 16, squash=0.9)]
    mirrored(left, cx)
    stalk(v, 10, 16, 25, 34, gold=(9.0,))


def generator_new_1():
    """The Keeper Core: a sphere of blue energy held by four steel claws between two crossed gold rings, on a dark
    round base with a ring of lamps, the pipe below."""
    p = a.Picture(PICTURES["store_generator_new_1"])
    v = p.view()
    cx, cy = v.xe(14.5), v.ye(12.5)
    a.dome("base", cx, cy, -1.5, 14.2, 14.2, 2.6, M["steel_dark"], 40, 6)
    for i in range(12):
        t = 2 * math.pi * (i + 0.5) / 12
        a.ellipsoid("lamp", (cx + 12.4 * math.cos(t), cy + 12.4 * math.sin(t), 0.6), (0.9, 0.9, 0.7), M["energy_hot"], 10, 6)
    centre, radii = (cx, cy, 1.0), (8.6, 8.6, 7.4)
    a.dome("core", centre[0], centre[1], centre[2], *radii, M["energy"], 56, 16, skirt=1.2)
    a.glow_spot("core_spot", centre, radii, (cx - 2.6, cy + 3.0),
                [(5.4, 0.14, M["energy_hot"]), (2.6, 0.30, M["glass"])])
    # Two rings crossed over the core, a third lying round it.
    for turn in (math.pi / 4, -math.pi / 4):
        arc = [(cx + 10.8 * math.cos(s) * math.cos(turn), cy + 10.8 * math.cos(s) * math.sin(turn), 1.0 + 9.4 * math.sin(s))
               for s in [math.pi * i / 32 for i in range(33)]]
        a.tube("ring", arc, 1.0, M["gold"], 10, squash=0.9)
    a.tube("ring_low", [(cx + 11.0 * math.cos(2 * math.pi * i / 48), cy + 11.0 * math.sin(2 * math.pi * i / 48), 2.0)
                        for i in range(48)], 1.2, M["steel_light"], 10, closed=True, squash=0.85)
    # The claws, from the base's rim up over the core's shoulders.
    for i in range(4):
        t = math.pi / 2 * i
        c, s = math.cos(t), math.sin(t)
        claw = [(cx + r * c, cy + r * s, z) for r, z in ((13.6, 0.4), (13.0, 3.6), (10.6, 6.6), (7.4, 8.6))]
        a.tube("claw", claw, 1.6, M["steel"], 10, radii=[2.2, 2.0, 1.6, 0.7], squash=0.9)
    stalk(v, 10, 16, 25, 34, gold=(9.0,))


# (The new one has the frame of the Gravitron's picture: nothing of the original's to check it against.)
PICTURES["store_generator_new_1"] = PICTURES["store_generator_20"]

MODELS = {
    "store_generator_new_1": generator_new_1,
    "store_generator_16": generator_16,
    "store_generator_17": generator_17,
    "store_generator_18": generator_18,
    "store_generator_19": generator_19,
    "store_generator_20": generator_20,
}


def build(name):
    M.clear()
    M.update(a.materials())
    MODELS[name]()


if __name__ == "__main__":
    # The ship preview shows each generator with the most common rear gun (store_gun_8).
    gun = (os.path.join(a.OUT_DIR, "store_gun_8.glb"), 41, 92, 73, 50)
    a.run({name: (lambda name=name: build(name)) for name in MODELS},
          {name: a.Picture(spec) for name, spec in PICTURES.items()}, PLACEMENTS, lambda name: gun)
