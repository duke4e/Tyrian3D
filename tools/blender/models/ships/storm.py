"""Storm (ship 14; sprite 5 of the Tyrian 2000 ships sheet, 22 x 28 pixels in its 24 x 28 cell: columns 1-22, rows
0-27, symmetric about x 0).

As the sprite draws it: a black stealth craft, nearly all of it the blackest shades of three ramps (0x30 blue-black
round its edge and along its inner lines, 0x01 and 0x02 black, 0xf0 and 0xf1 purple-black towards the leading edges).
A long narrow neck (columns 10-13 of rows 1-8, a pale grey lamp at its tip: rows 3-4, columns 11-12; a little wider
at rows 9-11 with a dim purple window) runs on as a spine over a delta body, dark lines either side of it (columns
9 and 14 of rows 13-19): the leading edges sweep back at 45 degrees from row 12 to the tips (rows 19-22, columns 1
and 22), the rear is rounded to a short tail (row 27). What is lit, all of it steel blue (ramp 6) and cyan: a
windscreen across the spine (row 16, columns 10-13, cyan-white), a rail either side of the spine (columns 8 and 15
of rows 16-20, a teal spot at row 17), a pod on each wing (columns 4-5 and 18-19 of rows 17-21, with two light blue
lenses: rows 18 and 20), an engine block at the spine's end (columns 9-13 of rows 19-22, a bright spot at its left)
and a bar of teal light across the tail (row 24, columns 9-14).

Rebuilt 2026-12-19 after the critic's finding (models_1020: "storm: a featureless glossy black bell with blue
lenses"; the model before, of 2026-10, was one smooth loft with a crest, two lathed pods and ellipsoids for the
lights). Now built faceted, as a stealth craft is, with plating_kit: the delta a hard-edged loft with a knife edge all
round and two facets a side rising to the middle, the neck and spine a second loft with sloping sides and a narrow
deck; armour plates on the delta (a strip along each leading edge in purple-black, an inner and a rear plate in
blacks, the body blue-black between them) and on the neck (two plates and the purple window), the engine block and
the rails in steel blue; the pods faceted blisters with two glowing lenses each, the windscreen glowing glass in a
dark frame, the tail's light bar in a dark housing, the nose's lamp a pale dome. The blacks are two shades above the
sprite's and glossy, so that the game's sun draws the facets and their bevelled edges; the lights glow at 1.3 or
less. The game's own engine glow and flame come behind the tail's middle, under the light bar.

Coordinates: plating_kit's (pixel edges; origin at the cell's centre).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plating_kit as pk  # noqa: E402
from plating_kit import P, X, Y, k, mk  # noqa: E402


def build():
    k.reset()
    m = {
        "base": pk.pal("storm_base", 0x30, 0.5, 0.3),
        "under": pk.pal("storm_under", 0x01, 0.3, 0.5),
        "black": pk.pal("storm_black", 0x03, 0.6, 0.26),
        "plate": pk.pal("storm_plate", 0x04, 0.6, 0.24),
        "purple": pk.pal("storm_purple", 0xf2, 0.6, 0.24),
        "window": pk.pal("storm_window", 0x53, 0.4, 0.1),
        "steel": pk.pal("storm_steel", 0x68, 0.55, 0.28),
        "steel_light": pk.pal("storm_steel_light", 0x6a, 0.55, 0.25),
        "steel_dark": pk.pal("storm_steel_dark", 0x64, 0.5, 0.35),
        "glass": pk.pal("storm_glass", 0xdb, 0.1, 0.08, glow=0xdc, strength=0.8),
        "lens": pk.pal("storm_lens", 0x3d, 0.1, 0.1, glow=0xd9, strength=1.1),
        "teal": pk.pal("storm_lights", 0x85, 0.1, 0.3, glow=(77, 150, 170), strength=1.3),
        "lamp": pk.pal("storm_nose", 0x0b, 0.2, 0.15, glow=0x0c, strength=0.5),
        "spot": pk.pal("storm_spot", 0x8d, 0.1, 0.15, glow=0x8d, strength=1.0),
    }
    parts = []

    # The delta: (row, half-width, how thick: 1 in the middle), tail to front.
    rows = [(26.9, 2.6, 0.5), (25.8, 5.6, 0.72), (24.8, 8.1, 0.9), (23.6, 10.1, 1.0), (22.2, 11.0, 1.0),
            (19.2, 11.0, 1.0), (18.0, 9.9, 1.0), (16.0, 7.9, 1.0), (14.0, 5.9, 0.95), (12.0, 3.9, 0.85),
            (11.3, 3.2, 0.8)]
    stations = [(Y(r), [(hw * 0.5, -0.7 * f), (hw, 0.0), (hw * 0.55 + 0.6, 1.0 * f), (1.6, 1.6 * f)])
                for r, hw, f in rows]
    delta = pk.hull("delta", stations, m["base"], tail=(Y(27.5), 0.15), nose=(Y(10.9), 0.4))
    pk.edge(delta, 0.1)
    pk.paint_slopes(delta, m["base"], m["base"], m["base"], m["under"])
    parts.append(delta)
    left = [
        ("wing_edge", P([(8.7, 12.5), (1.7, 19.5), (1.7, 21.2), (2.9, 21.2), (2.9, 20.3), (8.7, 14.5)]), m["purple"]),
        ("wing_inner", P([(8.7, 15.1), (3.4, 20.4), (3.4, 22.7), (8.7, 22.7)]), m["plate"]),
        ("wing_rear", P([(1.9, 21.7), (2.9, 23.3), (5.4, 24.9), (8.7, 25.7), (8.7, 23.2), (3.5, 23.2), (3.0, 21.7)]),
         m["black"]),
    ]
    plates = pk.armour(delta, left, lift=0.14, floor=0.15)
    parts += plates + pk.mirror(plates)

    # The neck and the spine over the delta: (row, half-width, deck's height), tail to nose.
    rows = [(22.8, 2.0, 1.9), (21.5, 2.3, 2.5), (19.0, 2.4, 2.9), (16.2, 2.3, 3.0), (12.6, 2.3, 2.6),
            (11.7, 3.1, 2.45), (9.2, 3.1, 2.35), (8.6, 2.35, 2.2), (3.0, 2.3, 2.0), (1.4, 1.4, 1.3)]
    stations = [(Y(r), [(hw * 0.5, -0.6), (hw, 0.5), (0.5, zd)]) for r, hw, zd in rows]
    spine = pk.hull("spine", stations, m["black"], tail=(Y(23.3), 1.2), nose=(Y(0.2), 0.6))
    pk.edge(spine, 0.1)
    pk.paint_slopes(spine, m["plate"], m["black"], m["black"], m["under"])
    parts.append(spine)
    neck = [
        ("neck_a", [(-1.5, Y(5.3)), (1.5, Y(5.3)), (1.5, Y(6.8)), (-1.5, Y(6.8))], m["plate"]),
        ("neck_b", [(-1.5, Y(7.1)), (1.5, Y(7.1)), (1.5, Y(8.5)), (-1.5, Y(8.5))], m["plate"]),
        ("neck_window", [(-1.5, Y(9.4)), (1.5, Y(9.4)), (1.5, Y(11.5)), (-1.5, Y(11.5))], m["window"]),
        ("spine_a", [(-1.7, Y(12.9)), (1.7, Y(12.9)), (1.7, Y(15.1)), (-1.7, Y(15.1))], m["plate"]),
        ("engine_block", [(-2.0, Y(18.6)), (2.0, Y(18.6)), (1.8, Y(22.5)), (-1.8, Y(22.5))], m["steel"]),
    ]
    parts += pk.armour(spine, neck, lift=0.14, floor=1.2)
    hit = pk.surface(parts)
    for i, r in enumerate((20.0, 21.2)):  # the engine block's slots
        parts.append(pk.seam("engine_slot%d" % i, [(-1.3, Y(r)), (1.3, Y(r))], hit, m["under"], half=0.16))
    parts.append(pk.lamp("engine_spot", (-1.2, Y(21.6), hit(-1.2, Y(21.6))[0].z), (0.4, 0.4, 0.26), m["spot"]))

    # The windscreen across the spine, the nose's lamp.
    parts += pk.canopy("windscreen", (0.0, Y(16.5), 2.8), (1.8, 0.78, 0.62), m["glass"], m["under"], None, rim=0.28)
    parts.append(pk.lamp("nose_lamp", (0.0, Y(3.9), 1.85), (0.95, 1.05, 0.6), m["lamp"]))

    # The rails either side of the spine, each with a teal spot.
    side = []
    top = mk.plane((X(8.0), Y(15.6), 1.75), (X(8.0), Y(21.0), 2.2), (X(9.0), Y(21.0), 2.2))
    rail = pk.plate("rail", P([(8.1, 15.5), (8.1, 21.0), (9.0, 21.0), (9.0, 15.5)]), 0.5, 0, m["steel"], top)
    pk.edge(rail, 0.12)
    pk.paint_slopes(rail, m["steel_light"], m["steel"], m["steel_dark"], m["under"])
    side += [rail, pk.lamp("rail_spot", (X(8.55), Y(17.5), 1.98), (0.36, 0.5, 0.25), m["teal"])]

    # The pods on the wings: faceted blisters with two lenses.
    px = X(5.0)
    rows = [(21.7, 0.5, 1.15), (20.9, 1.2, 1.75), (18.0, 1.3, 1.9), (17.0, 1.0, 1.6), (16.4, 0.45, 1.2)]
    stations = [(Y(r), [(hw * 0.6, 0.1), (hw, 0.85), (0.3, zd)]) for r, hw, zd in rows]
    pod = pk.hull("pod", stations, m["steel"], x=px, tail=(Y(22.0), 0.8), nose=(Y(16.1), 0.8))
    pk.edge(pod, 0.08)
    pk.paint_slopes(pod, m["steel_light"], m["steel"], m["steel_dark"], m["under"])
    side.append(pod)
    for i, r in enumerate((18.4, 20.4)):
        side.append(pk.lamp("pod_lens%d" % i, (px, Y(r), 1.74), (0.58, 0.52, 0.36), m["lens"]))
    parts += side + pk.mirror(side)

    # The tail's light bar in its housing.
    housing = pk.plate("bar_housing", P([(8.6, 23.75), (8.6, 25.3), (15.4, 25.3), (15.4, 23.75)]), 0.2, 1.5,
                       m["steel_dark"])
    pk.edge(housing, 0.2, segments=1)
    bar = pk.plate("light_bar", P([(9.1, 24.1), (9.1, 24.95), (14.9, 24.95), (14.9, 24.1)]), 1.0, 1.68, m["teal"])
    pk.edge(bar, 0.1)
    parts += [housing, bar]

    pk.finish("storm", parts, "ships_t2000", 5)


build()
