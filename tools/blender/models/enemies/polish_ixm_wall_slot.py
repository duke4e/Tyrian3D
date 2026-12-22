"""The slot of IXMUCANE's and SAWBLADES' rock wall: a red machine in a shaft through the rock (sheet 8 sprites 277 above
203 above 241, 2x2 each: one 24 x 84 column, its pixels in rows 0-70; enemies 109 (277, animated: 277 279 281 165 281
279, the window brightening and dimming), 110 (203) and 111 (241, armour 0: it can't be shot); on the sky, ground or top
layer as the events put the wall; episode 7's LAVA II shows its two upper pieces). models.cfg: sprite 8 277
ixm_wall_slot_top yaw=0 glow=16:0.3:122:-1:18.6, frame 8 279 ixm_wall_slot_top_279, 8 281 ixm_wall_slot_top_281, 8 165
ixm_wall_slot_top_165 (the same model, the window's light changed), sprite 8 203 ixm_wall_slot_mid yaw=0, sprite 8 241
ixm_wall_slot_low yaw=0, drawn at their own origin.

As the sprites and their 4x upscales draw it (columns and rows of the 24 x 84 column): stones either side (columns 0-5
and 17-24), splinters under them (rows 45-70), black gaps, and between them the machine (reds of ramp 7, black at its
sides): a bright bar across the back (rows 6-8), a window in a dark frame (rows 14-24; the pane orange, brightening
through the frames to white-hot in 165), a second lamp (rows 29-31) with a rail hanging from its left part down into the
dark (rows 32-44), the shaft's right edge lit orange (rows 24-35), four rungs (rows 45-52), the foot (rows 53-60), its
middle red.

Built 2026-12-22 (the critic's findings: the low piece "two bare planks and a floor", 2 of 10; the others "a plain red
board", "an off-centre black hole", 5-6): the rock is single stones and splinters (stones(); how they are made and the
joint with the neighbours: polish_ixm_wall_stones.py), the machine stands sunk between them (DECK 6 under the stones):
at the back a glowing tube held between two lamps, a ribbed deck between black gutters, the window's dark frame standing
up round a pane 2.4 deeper with a hot plate and a core on it, its inner walls lit; the second lamp on the housing's
front edge, before it the shaft 8 deep, black, the rail falling through it in five lengths, each lower and dimmer; the
rungs stepping down the front 2 pixels each; the foot a hood leaning out, three slats over a glow, its lip lit. The
stones' sides in the shaft are red where a lamp shines on them (rock_piece). Emission stays under 1.2 (the bloom and the
glow halo add to it). Each piece holds what its own sprite draws, whole, nothing cut: the top one the housing back from
row 28, the middle one the shaft to row 52, the low one the foot between its splinters.

Before that (2026-10-21) the machine lay level with the rock's top in a channel cut through a slab, the pieces cut from
it by planes. The slot burnt out (polish_ixm_wall_slot_dmg.py) is built from this file's stones and machine. cut_planes
is kept for polish_ixm_maw.py, which takes it from here.

Options after "--": --outdir <dir> (default assets/models/enemies), --only <model,...>.
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_ixm_wall_stones as st  # noqa: E402
from polish_deli_boss import join  # noqa: E402
from polish_ixm_wall_stones import FRONT_Z, Y, boulder, splinter  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402
from polish_rock_arch import face_data  # noqa: E402

TARGET = {"top": 3400, "mid": 4000, "low": 2200}      # the rock's triangles
FRAMES = {"top": (277, 279, 281, 165), "mid": (203,), "low": (241,)}

# The dark core behind the stones either side of the shaft: blocks (x0, x1, y0, y1, z0, z1).
CORES = {
    "top": [(-12.0, -7.8, 3.5, 21.0, 1.0, 14.5), (5.8, 12.0, 3.5, 21.0, 1.0, 14.5)],
    "mid": [(-12.0, -7.8, -14.5, 1.0, 1.0, 13.5), (5.8, 12.0, -14.5, 1.0, 1.0, 13.5)],
    "low": [(-12.0, -7.8, -22.0, -15.0, 0.0, 5.5), (5.8, 12.0, -22.0, -15.0, 0.0, 5.5)],
}


def X(c):
    """Column c's left edge: x."""
    return c - 12.0


def stones():
    """The rock either side of the shaft (columns 0-5 and 17-24), piece by piece; the joint's stones come to it."""
    return [
        # Left of the shaft: the skyline's cobble, stones showing between the left neighbour's and the shaft.
        ("top", boulder(0.2, 5.0, 0.4, 8.4, 24.8, 4, -18, 0x19, 7, (-0.04, 0.03), glint=(2.4, 3.6, 1.0), seed=81,
                        slope=0.03)),
        ("top", boulder(1.6, 5.0, 7.0, 12.0, 20.4, 4, 0, 0x17, 6, seed=82, slope=0.0, glint=(4.2, 8.0, 0.5))),
        ("top", boulder(1.8, 5.1, 16.4, 22.4, 19.2, 3, 10, 0x18, 6, seed=83, slope=0.0, glint=(3.8, 18.6, 0.4))),
        ("top", boulder(-0.6, 5.0, 21.0, 31.0, 13.4, 0, 0, 0x17, 6, (0.0, 0.15), seed=80, slope=0.0)),
        ("mid", boulder(1.0, 4.9, 33.0, 39.0, 17.0, 3, 0, 0x17, 6, (0.0, 0.1), seed=84, slope=0.0)),
        ("mid", boulder(2.0, 5.2, 38.2, 50.0, 17.0, 3, -4, 0x18, 6, (0.0, 0.3), glint=(3.7, 42.6, 1.0), seed=85,
                        slope=0.0)),
        ("mid", splinter(3.4, 47.0, 3.6, 63.5, 3.4, 5.0, 1.4, 0x17, 0.2, seed=86)),
        ("low", splinter(2.0, 53.0, 1.8, 69.0, 4.4, 5.6, 1.0, 0x17, -0.2, seed=87, glint=(1.6, 61.0, 0.4))),
        ("low", splinter(4.6, 54.0, 4.6, 66.0, 2.6, 4.6, 0.5, 0x16, 0.2, seed=88)),
        ("low", boulder(0.2, 5.0, 46.0, 56.0, 8.8, 0, 0, 0x17, 7, (0.0, 0.1), seed=89, slope=0.0)),
        # Right of it: a whole flank of stones.
        ("top", boulder(17.0, 22.6, 0.6, 9.2, 24.6, 4, 0, 0x19, 7, (0.05, 0.04), glint=(19.0, 3.4, 0.7), seed=91,
                        slope=0.03)),
        ("top", boulder(17.0, 22.6, 16.6, 24.6, 20.6, 3, 12, 0x17, 7, (-0.05, 0.08), glint=(18.8, 19.4, 0.5), seed=92,
                        slope=0.02)),
        ("top", boulder(17.2, 24.4, 20.6, 31.0, 13.4, 0, 0, 0x17, 7, (0.0, 0.15), seed=90, slope=0.0)),
        ("top", boulder(17.0, 20.2, 8.4, 13.4, 19.0, 3, 0, 0x17, 6, seed=93, slope=0.0)),
        ("mid", boulder(17.4, 22.4, 23.6, 37.8, 20.8, 3, 0, 0x18, 7, (-0.03, 0.09), glint=(18.8, 26.4, 0.6), seed=94,
                        slope=0.02, cracks=[(-24, 1.4, 0.3, 0.8)])),
        ("mid", boulder(17.0, 20.8, 37.4, 47.4, 17.6, 3, 0, 0x18, 6, (0.0, 0.26), glint=(18.4, 41.6, 1.0), seed=95,
                        slope=0.02)),
        ("mid", splinter(18.6, 45.5, 18.2, 62.0, 3.6, 5.0, 1.4, 0x18, 0.0, seed=96, glint=(18.0, 51.0, 0.4))),
        ("mid", splinter(21.0, 46.0, 21.0, 65.5, 3.6, 4.8, 1.6, 0x17, -0.3, seed=97)),
        ("low", splinter(19.0, 53.0, 19.2, 72.0, 4.8, 6.0, 1.2, 0x18, 0.2, seed=98, glint=(18.6, 63.0, 0.4))),
        ("low", splinter(22.0, 55.0, 22.2, 68.0, 3.6, 4.8, 0.6, 0x17, -0.2, seed=99)),
        ("low", boulder(17.4, 23.4, 45.5, 56.0, 9.0, 0, 6, 0x17, 7, (0.0, 0.1), seed=100, slope=0.0)),
    ]


# The machine in the shaft (columns 5-17; heights: the rock beside it stands 19 to 25).
SHAFT = (X(5.1), X(16.9))
DECK = 14.2                  # the housing's top: some 6 under the stones either side
GUTTER = 10.5                # the black gaps along its sides
FLOOR = 6.0                  # the shaft's floor in front of the housing, 8 deeper
WINDOW = (8.2, 14.8, 13.2, 25.0)               # its frame (columns, rows)
PANE = (9.4, 13.6, 14.6, 23.8)
CORE = (10.3, 12.6, 16.2, 21.8)
LAMP = (8.0, 14.6, 28.9, 31.7)                 # the lamp across the housing's front edge
RAIL = (9.6, 12.2)                             # the rail hanging from it (columns)
RUNGS = [(45.6, 11.4), (47.8, 9.4), (50.0, 7.4), (52.2, 5.4)]        # (row, height of its top)
VENT = (6.2, 16.0, 53.4, 62.6)                 # the foot (columns, rows)

# The window's light in each frame: (pane: palette index, emission), (core: palette index, emission).
WINDOW_LIGHT = {277: ((0x77, 0.45), (0x7b, 0.8)), 279: ((0x79, 0.6), (0x7d, 0.95)),
                281: ((0x7b, 0.75), (0x7e, 1.1)), 165: ((0x7d, 0.9), (0x7f, 1.2))}

# The rock's shades here: eight, for the machine takes the other seven of a model's fifteen materials.
ROCK_SHADES = [0x12, 0x14, 0x16, 0x17, 0x18, 0x19, 0x1b, 0x1d]


def materials():
    pal = k.level_palette()

    def red(name, index, rough=0.5, metallic=0.2, glow=0.0):
        if glow > 0:
            return k.material(name, palette=index, metallic=metallic, roughness=rough, emission=pal[index],
                              emission_strength=glow)
        return k.material(name, palette=index, metallic=metallic, roughness=rough)
    m = {
        "black": red("slot_black", 0x70, 0.8, 0.0),
        "dark": red("slot_dark", 0x72, 0.6, 0.1, 0.06),
        "red": red("slot_red", 0x74, 0.5, 0.2, 0.22),
        "lit": red("slot_lit", 0x77, 0.45, 0.1, 0.5),
        "lamp": red("slot_lamp", 0x7a, 0.4, 0.0, 0.8),
        "rock": st.rock_materials(),
    }
    for f, ((pi, ps), (ci, cs)) in WINDOW_LIGHT.items():
        m[f"pane{f}"] = red(f"slot_pane{f}", pi, 0.4, 0.0, ps)
        m[f"core{f}"] = red(f"slot_core{f}", ci, 0.4, 0.0, cs)
    return m


# --- The machine ----------------------------------------------------------------------------------------------------

def finish(obj, width, segments=2, angle=35.0):
    mk.cleanup(obj)
    mk.bevel(obj, width, segments, angle)
    mk.shade(obj, 35)
    return obj


def block(name, c0, c1, r0, r1, z0, z1, mat, bevel=0.3):
    """A block over columns c0-c1 and rows r0-r1."""
    return finish(mk.box(name, X(c0), X(c1), Y(r1), Y(r0), z0, z1, mat), bevel)


def top_parts(m):
    """The housing in the rock: a black trough, a glowing tube held between two lamps at its back, the ribbed deck with
    its burning window sunk in a dark frame, its sides falling off into the dark."""
    parts = [block("trough", 5.3, 16.7, 4.4, 28.4, 1.0, GUTTER, m["black"], 0.2),
             block("back", 5.7, 16.3, 4.4, 6.0, 1.0, DECK + 3.8, m["black"], 0.4),
             block("back_rib", 7.2, 14.8, 4.9, 6.3, 1.0, DECK + 4.4, m["dark"], 0.4)]
    # The wings: a step lower than the deck, black, a rail of dark red along each.
    for i, (a, b) in enumerate(((5.8, 7.6), (15.0, 16.4))):
        parts.append(block(f"wing{i}", a, b, 6.0, 28.4, 2.0, DECK - 2.0, m["black"], 0.35))
        middle = (a + b) / 2
        parts.append(block(f"wing_rail{i}", middle - 0.35, middle + 0.35, 9.6, 28.0, 4.0, DECK - 1.4, m["dark"], 0.2))
    # The deck: ribs across it behind the window and in front of it, the ones by the lamps lit.
    deck = mk.box("deck", X(7.4), X(15.2), Y(28.8), Y(6.4), 2.0, DECK - 0.7, m["black"])
    p0, p1, q0, q1 = PANE
    mk.boolean(deck, mk.box("deck_cut", X(p0) - 0.2, X(p1) + 0.2, Y(q1) - 0.2, Y(q0) + 0.2, DECK - 2.4, DECK + 3),
               "DIFFERENCE")
    parts.append(finish(deck, 0.3))
    ribs = [(9.2, 10.6, 0.1, "red"), (11.0, 12.4, -0.1, "red"), (25.6, 26.8, 0.0, "red"), (27.2, 28.5, 0.2, "red")]
    for i, (a, b, up, tone) in enumerate(ribs):
        rib = block(f"rib{i}", 7.7, 14.9, a, b, 6.0, DECK + up, m[tone], 0.3)
        mk.paint(rib, lambda c, n: m["dark"] if n.z < 0.5 else None)
        parts.append(rib)
    # The glowing tube across the back, a lamp at each end in a dark clamp.
    y, z = Y(7.7), DECK + 1.9
    parts.append(mk.tube("tube", [(X(8.0), y, z), (X(14.4), y, z)], 0.9, m["lamp"], 12))
    for i, (c, out) in enumerate(((8.0, -1.0), (14.4, 1.0))):
        parts.append(block(f"clamp{i}", c - 0.4, c + 0.4, 6.4, 9.0, 2.0, z + 1.25, m["dark"], 0.25))
        parts.append(mk.ball(f"lamp{i}", (X(c + 0.95 * out), y, z), (0.95, 1.1, 1.1), m["lit"], 14, 8))
    # The window: a dark frame standing up, its inner walls lit by what burns at the bottom: the pane, a hotter plate on
    # it, a white-hot core.
    c0, c1, r0, r1 = WINDOW
    frame = mk.box("frame", X(c0), X(c1), Y(r1), Y(r0), DECK - 2.6, DECK + 0.9, m["black"])
    mk.boolean(frame, mk.box("pane_cut", X(p0), X(p1), Y(q1), Y(q0), DECK - 1.7, DECK + 3), "DIFFERENCE")
    finish(frame, 0.35)

    def frame_paint(c, n):
        inside = X(p0) - 0.15 < c.x < X(p1) + 0.15 and Y(q1) - 0.15 < c.y < Y(q0) + 0.15
        if inside:
            return m["lit"] if c.z < DECK - 0.1 else m["red"]
        return m["red"] if n.z > 0.3 else None
    mk.paint(frame, frame_paint)
    parts.append(frame)
    parts.append(mk.box("pane", X(p0) + 0.02, X(p1) - 0.02, Y(q1) + 0.02, Y(q0) - 0.02, DECK - 2.2, DECK - 1.4,
                        m["pane277"]))
    e0, e1, f0, f1 = CORE
    parts.append(block("hot", e0 - 0.55, e1 + 0.45, f0 - 0.7, f1 + 0.6, DECK - 2.0, DECK - 1.0, m["lamp"], 0.3))
    core = mk.prism("core", [(X(e0), Y(f1)), (X(e1 - 0.4), Y(f1)), (X(e1), Y(f1 - 1.6)), (X(e1 - 0.2), Y(f0)),
                             (X(e0 + 0.8), Y(f0)), (X(e0 + 0.2), Y(f0 + 2.4))], DECK - 2.0, DECK - 0.6, m["core277"])
    parts.append(finish(core, 0.3))
    # The light on the shaft's edges, as the sprite has it: red on the left, orange on the right.
    parts.append(block("edge0", 5.2, 5.8, 17.5, 28.4, 4.0, DECK + 0.2, m["red"], 0.2))
    parts.append(block("edge1", 16.4, 17.0, 23.8, 28.4, 4.0, DECK + 0.2, m["lit"], 0.2))
    return parts


def mid_parts(m):
    """The shaft in front of the housing: the lamp on its edge, the rail hanging down from it into the dark, plates
    beside it, the four rungs stepping down the front."""
    c0, c1, r0, r1 = LAMP
    parts = [block("sill", 5.7, 16.3, 28.4, 32.0, 1.0, DECK - 2.6, m["black"], 0.4),
             block("lamp_bed", c0 - 0.8, c1 + 0.8, r0 - 0.3, r1 + 0.5, 6.0, DECK + 0.1, m["red"], 0.45),
             block("lamp", c0, c1, r0 + 0.5, r1 - 0.4, 8.0, DECK + 1.0, m["lamp"], 0.5),
             block("floor", 5.2, 16.8, 31.8, 46.0, 1.0, FLOOR, m["black"], 0.2),
             block("edge2", 16.4, 17.0, 28.4, 35.0, 4.0, DECK - 0.8, m["lit"], 0.2)]
    # The rail: it falls in five lengths, each lower and dimmer, a lit line down its middle for as long as the lamp
    # reaches.
    steps = [(31.0, 34.2, 12.6, "red"), (33.8, 37.0, 11.4, "red"), (36.6, 39.8, 10.2, "dark"),
             (39.4, 42.6, 9.0, "dark"), (42.2, 45.4, 7.8, "dark")]
    for i, (a, b, z, tone) in enumerate(steps):
        parts.append(block(f"rail{i}", RAIL[0], RAIL[1], a, b, 3.0, z, m[tone], 0.3))
        if i < 4:
            middle = (RAIL[0] + RAIL[1]) / 2
            parts.append(block(f"line{i}", middle - 0.45, middle + 0.45, a + 0.4, b - 0.3, 3.0, z + 0.3,
                               m["lit" if i < 2 else "red"], 0.15))
    # Plates right of it, sinking into the dark.
    plates = [(32.4, 35.4, 10.2, "dark"), (35.8, 38.8, 8.8, "dark"), (39.2, 42.2, 7.6, "black"),
              (42.6, 45.2, 6.8, "black")]
    for i, (a, b, z, tone) in enumerate(plates):
        parts.append(block(f"plate{i}", 13.0, 16.0, a, b, 3.0, z, m[tone], 0.35))
    # The rungs.
    for i, (r, z) in enumerate(RUNGS):
        parts.append(block(f"step{i}", 5.4, 16.6, r - 0.4, r + 2.0, 0.6, z - 1.6, m["black"], 0.2))
        w = 0.4 * i
        rung = block(f"rung{i}", 6.4 + w, 15.8 - w, r - 0.5, r + 0.8, z - 1.4, z, m["red" if i < 3 else "dark"], 0.35)
        mk.paint(rung, lambda c, n: m["dark"] if n.z < 0.2 else None)
        parts.append(rung)
    return parts


def low_parts(m):
    """The foot: a hood flaring out over a vent, the glow behind three slats, its lower lip lit."""
    c0, c1, r0, r1 = VENT
    y1, y0 = Y(r0), Y(r1)
    z1, z0 = 5.8, 2.0
    # The housing: a wedge leaning out down the front.
    side = [(y1 + 3.0, 0.0), (y1 + 3.0, z1 + 0.6), (y1, z1), (y0, z0), (y0 - 0.9, z0 - 1.2), (y0 - 0.9, 0.0)]
    body = mk.prism("vent", side, X(c0), X(c1), m["black"], axis="x")
    along = Vector((0.0, y0 - y1, z0 - z1))
    length = along.length
    along.normalize()
    n = Vector((0.0, along.z, -along.y))                                # out of its sloping front
    centre = Vector((0.0, (y0 + y1) / 2, (z1 + z0) / 2))

    def slab(name, a, b, x0, x1, lo, hi, mat, bevel=0.0):
        """A slab lying on the slope: from a to b down it, lo to hi out of it."""
        pts = [centre + along * p + n * q for p, q in ((a, lo), (b, lo), (b, hi), (a, hi))]
        obj = mk.prism(name, [(p.y, p.z) for p in pts], x0, x1, mat, axis="x")
        return finish(obj, bevel) if bevel else obj
    half = length / 2
    mk.boolean(body, slab("mouth", -half + 0.5, half - 0.6, X(c0) + 0.9, X(c1) - 0.9, -2.0, 2.0, m["black"]),
               "DIFFERENCE")
    finish(body, 0.3)
    mk.paint(body, lambda c, nn: m["red"] if c.y < y0 + 0.5 and nn.z > 0.35 else m["dark"] if nn.dot(n) > 0.8 and
             (c - centre).dot(n) > -0.3 else m["red"] if abs(c.x - X(11.1)) < 4.2 and (c - centre).dot(n) < -0.3 and
             abs((c - centre).dot(along)) < half and nn.dot(n) < 0.5 else None)
    parts = [body, slab("glow", -half + 0.4, half - 0.5, X(c0) + 0.8, X(c1) - 0.8, -2.2, -1.75, m["lit"])]
    room = length - 1.1
    for i in range(3):
        at = -half + 0.5 + room * (i + 0.5) / 3
        slat = slab(f"slat{i}", at - 0.42, at + 0.42, X(c0) + 0.7, X(c1) - 0.7, -0.9, 0.15, m["dark"], 0.2)
        parts.append(slat)
    parts.append(block("vent_back", 5.4, 16.6, 47.0, 53.8, 0.0, 4.4, m["black"], 0.3))
    for i, (r, z) in enumerate(((49.0, 5.0), (51.4, 5.4))):      # its own ribs, seen when the shaft above is gone
        parts.append(block(f"vent_rib{i}", 6.6, 15.6, r, r + 1.3, 1.0, z, m["dark"], 0.3))
    return parts


def machine(m):
    parts = {"top": top_parts(m), "mid": mid_parts(m), "low": low_parts(m)}
    for some in parts.values():
        for obj in some:
            mk.apply(obj)
    return parts


# What the machine hides of the sky for the stones beside it (blocks).
MACHINE = [(X(5.2), X(16.8), Y(28.6), Y(4.4), 0.0, DECK), (X(5.2), X(16.8), Y(46.0), Y(28.6), 0.0, FLOOR),
           (X(5.4), X(16.6), Y(54.0), Y(46.0), 0.0, 4.0)]


# --- Cutting (polish_ixm_maw.py's) ------------------------------------------------------------------------------------

def cut_planes(source, planes, cap_mat, name):
    """The part of an object on the inner side of every plane (point, outward normal), its cuts capped with cap_mat
    (flat, facing out of their cut), the faces' winding kept, its normals the uncut object's. Returns the object and
    the indices of its vertices on the cuts, or (None, set())."""
    obj = source.copy()
    obj.data = source.data.copy()
    obj.name = obj.data.name = name
    bpy.context.scene.collection.objects.link(obj)
    cap_index = mk.slot_of(obj, cap_mat)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    caps = set()
    for co, no in planes:
        if not bm.faces:
            break
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=co,
                                     plane_no=no, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid]
        open_edges = [e for e in edges if len(e.link_faces) == 1]
        if open_edges:
            filled = bmesh.ops.holes_fill(bm, edges=open_edges, sides=0)
            if filled["faces"]:
                for f in bmesh.ops.triangulate(bm, faces=filled["faces"])["faces"]:
                    f.normal_update()
                    if f.normal.dot(Vector(no)) < 0:
                        f.normal_flip()
                    caps.add(f)
    caps = {f for f in caps if f.is_valid}
    if not bm.faces:
        bm.free()
        bpy.data.objects.remove(obj)
        return None, set()

    def on_plane(v):
        return any(abs((v - Vector(co)).dot(Vector(no))) < 1e-4 for co, no in planes)
    for f in caps:
        f.material_index = cap_index
        f.smooth = False
    bm.normal_update()
    bm.verts.index_update()
    bm.faces.index_update()
    rim = {v.index for v in bm.verts if on_plane(v.co)}
    cap_ids = {f.index for f in caps}
    bm.to_mesh(obj.data)
    bm.free()
    shading = mk.NormalSource(source)
    mesh = obj.data
    normals = []
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            n = None
            if poly.index not in cap_ids:
                n = shading.normal(mesh.vertices[mesh.loops[li].vertex_index].co, poly.center)
            normals.append(tuple(n if n is not None else poly.normal))
    mesh.normals_split_custom_set(normals)
    return obj, rim


# --- Build ----------------------------------------------------------------------------------------------------------

def rock_piece(col, piece, name, m):
    """The rock of a piece, the sides of its stones in the shaft red where the lamps shine on them."""
    obj = st.rock(col, piece, name + "_rock", TARGET[piece], m["rock"], ROCK_SHADES)
    centres, normals = face_data(obj)
    x, y, z = centres.T
    toward = np.where(x < -1.0, normals[:, 0], -normals[:, 0])
    off = np.where(x < -1.0, SHAFT[0] - x, x - SHAFT[1])
    lamps = [(Y(7.6), DECK + 2.0, 4.2), (Y(30.3), DECK + 0.8, 3.6), (Y(19.0), DECK + 0.5, 4.4), (Y(57.5), 4.0, 3.4)]
    near = np.max([1.0 - np.hypot(y - ly, z - lz) / reach for ly, lz, reach in lamps], axis=0)
    glow = (toward > 0.45) & (off < 1.3) & (near > 0.05)
    obj.data.materials.append(m["dark"])
    slot = len(obj.data.materials) - 1
    index = np.empty(len(obj.data.polygons), np.int64)
    obj.data.polygons.foreach_get("material_index", index)
    index[glow] = slot
    obj.data.polygons.foreach_set("material_index", index)
    return obj


def export_pieces(options, m, col, parts, suffix="", frames=None):
    """Each piece's rock and machine joined and written; frames(objects, frame) gives the parts a frame's light (the top
    piece's frames), None: one model a piece."""
    only = set(options["only"].split(",")) if "only" in options else None
    for piece in st.PIECES:
        base = "ixm_wall_slot_%s%s" % (piece, suffix)
        names = [(f, base if i == 0 else "%s_%d" % (base, f)) for i, f in enumerate(FRAMES[piece] if frames else (0,))]
        if only and not any(n in only for _, n in names):
            continue
        rock = rock_piece(col, piece, base, m)
        for frame, name in names:
            if only and name not in only:
                continue
            if frames:
                frames(parts[piece], frame)
            copies = []
            for obj in [rock] + parts[piece]:
                c = obj.copy()
                c.data = obj.data.copy()
                bpy.context.scene.collection.objects.link(c)
                copies.append(c)
            triangulate(copies)
            one = join(copies, name)
            st.write(options, name, piece, [one])
            bpy.data.objects.remove(one)
        bpy.data.objects.remove(rock)


def window_light(m):
    """frames() for export_pieces: the pane's and the core's materials of a frame."""
    def light(objects, frame):
        for obj in objects:
            for i, mat in enumerate(obj.data.materials):
                if mat is not None and mat.name.startswith(("slot_pane", "slot_core")):
                    kind = "pane" if mat.name.startswith("slot_pane") else "core"
                    obj.data.materials[i] = m[f"{kind}{frame}"]
    return light


def build():
    options = k.args()
    k.reset()
    bpy.context.scene.view_settings.view_transform = "Standard"
    m = materials()
    col = st.Column(st.column(stones()), CORES, st.box_distance(MACHINE))
    export_pieces(options, m, col, machine(m), frames=window_light(m))


if __name__ == "__main__":
    build()
