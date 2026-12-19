"""Gencore II (ship 16; sprite 81 of the Tyrian 2000 ships sheet, the whole 24 x 28 cell: columns 0-23, rows 0-27,
symmetric about x 0).

As the sprite draws it: a grey fighter with wings swept forward. A bright nose cap (rows 1-3), a large dark canopy in
a light frame (columns 9-14 of rows 4-8, a light streak in it), a narrow neck (columns 10-13 of rows 9-11) with a
blue lamp either side of it (columns 9 and 14 of rows 10-11), then the fuselage (columns 9-14 of rows 12-23): bright
plates down its middle in two lengths (rows 12-15 and 17-23, the brightest at rows 12 and 17) parted by a dark band
(row 16), dark along its sides, and a round grey engine at its end (columns 9-14 of rows 25-26). The wings' leading
edges, bright, run from the fuselage at row 15 forward and out to the tips at row 10 (columns 1 and 22), which end in
points (rows 8-9); the tips' outer edges run straight down to row 18, the trailing edges back in to rows 21-23. Each
wing from the tip inwards: a dark tip panel with a strip of blue light (columns 2 and 21 of rows 14-16), an engine
nacelle shaded as a round bar (dark, light, dark: columns 4-6 of rows 14-23, a bright band at row 17) ending in a
blue exhaust (row 25, columns 4-6 and 17-19), and a mid-grey root block (columns 7-8).

Rebuilt 2026-12-19 after the critic's finding (models_1020: "gencore2: three smooth pods"; the model before, of
2026-10, was three smooth lofts joined by slabs, with ellipsoids for canopy and lights). Now built in plates with
plating_kit: a hard-edged fuselage lofted through chined sections (nose, canopy section, neck, the long body), the
wings wedges swept forward, thinning to their tips, the nacelles eight-sided lofts lying on them with hollow nozzles
glowing blue, the tail engine a wide hollow nozzle; armour plates proud of the bodies with the body dark between
them: the nose cap, the fuselage's two lengths (the dark band the gap between them), four bands on each nacelle, and
on each wing a bright strip along the leading edge, a dark tip panel and a mid-grey root panel; the canopy faceted
dark glass on a light sill, the blue lamps and strips glowing at 1.2. Greys of ramp 0 a shade or two above the
sprite's (the game's light reads them darker), lighter on faces looking up. The game's own engine glow and flame
come behind the tail engine.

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
        "under": pk.pal("gencore2_under", 0x03, 0.3, 0.5),
        "dark": pk.pal("gencore2_dark", 0x04, 0.4, 0.4),
        "side": pk.pal("gencore2_side", 0x06, 0.45, 0.34),
        "slope": pk.pal("gencore2_slope", 0x08, 0.5, 0.3),
        "body": pk.pal("gencore2_body", 0x0a, 0.5, 0.3),
        "plate": pk.pal("gencore2_plate", 0x0c, 0.45, 0.36),
        "bright": pk.pal("gencore2_bright", 0x0d, 0.45, 0.36),
        "tip": pk.pal("gencore2_tip", 0x06, 0.4, 0.4),
        "root": pk.pal("gencore2_root", 0x09, 0.45, 0.36),
        "black": pk.pal("gencore2_black", 0x01, 0.2, 0.6),
        "glass": pk.pal("gencore2_glass", 0x02, 0.2, 0.06),
        "blue": pk.pal("gencore2_lights", 0x9d, 0.1, 0.2, glow=(89, 158, 239), strength=1.2),
        "jet": pk.pal("gencore2_jet", 0x9e, 0.0, 0.3, glow=(89, 158, 239), strength=1.4),
    }
    parts = []

    # The fuselage: (row, half-width, deck's height, deck's half-width), tail to nose.
    rows = [(24.0, 2.6, 2.2, 1.5), (22.5, 3.0, 2.8, 1.9), (17.0, 3.0, 3.1, 2.0), (12.3, 3.0, 3.0, 2.0),
            (11.7, 2.1, 2.7, 1.3), (9.3, 2.1, 2.7, 1.3), (8.6, 3.0, 2.9, 1.9), (4.5, 3.0, 2.6, 1.8),
            (3.4, 2.2, 2.2, 1.2), (1.5, 1.2, 1.5, 0.5)]
    stations = [(Y(r), [(hw * 0.55, -0.6), (hw, 0.1), (hw, zd - 1.2), (dw, zd)]) for r, hw, zd, dw in rows]
    fuselage = pk.hull("fuselage", stations, m["body"], nose=(Y(0.5), 0.8))
    pk.edge(fuselage, 0.12)
    pk.paint_slopes(fuselage, m["body"], m["slope"], m["side"], m["under"])
    parts.append(fuselage)
    plates = [
        ("nose_cap", [(-1.7, Y(3.7)), (-0.8, Y(1.5)), (0.8, Y(1.5)), (1.7, Y(3.7))], m["bright"]),
        ("deck_a", [(-2.2, Y(12.5)), (2.2, Y(12.5)), (2.2, Y(15.7)), (-2.2, Y(15.7))], m["bright"]),
        ("deck_b", [(-2.2, Y(16.9)), (2.2, Y(16.9)), (2.2, Y(20.0)), (-2.2, Y(20.0))], m["bright"]),
        ("deck_c", [(-2.2, Y(20.4)), (2.2, Y(20.4)), (1.8, Y(23.6)), (-1.8, Y(23.6))], m["plate"]),
        ("neck_plate", [(-1.4, Y(9.5)), (1.4, Y(9.5)), (1.4, Y(11.5)), (-1.4, Y(11.5))], m["plate"]),
    ]
    parts += pk.armour(fuselage, plates, lift=0.16, floor=1.5, sides=m["slope"])
    parts += pk.cockpit("canopy", 0.0, Y(8.3), Y(4.1), 1.7, 2.85, 0.95, m["glass"], m["plate"])
    # The tail engine: a wide hollow nozzle (the game's flame comes out of it).
    parts += pk.nozzle("engine", 0.0, Y(27.0), 1.0, 2.7, 3.2, m["root"], m["black"], squash=0.62, segments=20)

    side = []
    # The left wing: a wedge swept forward, thinning to its tip.
    plan = P([(9.3, 14.7), (7.0, 13.8), (4.2, 11.8), (1.1, 9.6), (0.4, 8.6), (0.4, 18.7), (3.6, 21.9), (3.6, 23.8),
              (9.3, 23.8)])
    top = mk.plane((X(9.3), Y(15.0), 1.45), (X(9.3), Y(23.8), 1.45), (X(0.4), Y(14.0), 0.95))
    bottom = mk.plane((X(9.3), Y(15.0), 0.0), (X(9.3), Y(23.8), 0.0), (X(0.4), Y(14.0), 0.4))
    wing = pk.plate("wing", plan, 0, 0, m["dark"], top, bottom)
    pk.edge(wing, 0.1)
    pk.paint_slopes(wing, m["dark"], m["dark"], m["dark"], m["under"])
    side.append(wing)
    side += pk.armour(wing, [
        ("wing_edge", P([(8.9, 15.1), (4.2, 12.3), (1.2, 10.2), (0.9, 9.9), (0.9, 11.2), (4.1, 13.5), (8.9, 16.3)]),
         m["plate"]),
        ("wing_tip", P([(0.9, 11.7), (3.8, 13.8), (3.8, 21.4), (0.9, 18.5)]), m["tip"]),
        ("wing_root", P([(7.3, 15.8), (8.9, 16.8), (8.9, 23.4), (7.3, 23.4)]), m["root"]),
    ], lift=0.13, floor=0.6)
    # The strip of blue light on the tip, the lamp beside the neck.
    side.append(pk.lamp("tip_light", (X(2.5), Y(15.5), 1.2), (0.5, 1.5, 0.32), m["blue"]))
    side.append(pk.lamp("neck_lamp", (X(9.4), Y(11.0), 1.7), (0.62, 1.0, 0.6), m["blue"]))
    # The nacelle on the wing: eight-sided, with its blue exhaust.
    nx = X(5.5)
    rows = [(24.3, 1.25, 1.9, 0.45), (23.2, 1.5, 2.15, 0.6), (15.6, 1.5, 2.25, 0.6), (14.5, 1.15, 1.95, 0.4)]
    stations = [(Y(r), [(hw * 0.4, -0.45), (hw, 0.35), (hw, zd - 0.85), (dw, zd)]) for r, hw, zd, dw in rows]
    nacelle = pk.hull("nacelle", stations, m["slope"], x=nx, nose=(Y(13.6), 1.0))
    pk.edge(nacelle, 0.1)
    pk.paint_slopes(nacelle, m["slope"], m["side"], m["dark"], m["under"])
    side.append(nacelle)
    bands = [("nacelle_band%d" % i, [(nx - 1.2, Y(r0)), (nx + 1.2, Y(r0)), (nx + 1.2, Y(r1)), (nx - 1.2, Y(r1))], mat)
             for i, (r0, r1, mat) in enumerate(((14.9, 16.2, m["root"]), (16.6, 17.8, m["bright"]),
                                                (18.2, 20.5, m["root"]), (20.9, 23.6, m["body"])))]
    side += pk.armour(nacelle, bands, lift=0.13, floor=1.0)
    side += pk.nozzle("thruster", nx, Y(26.1), 0.85, 1.3, 2.0, m["side"], m["black"], m["jet"], segments=14)
    side.append(pk.lamp("thruster_flame", (nx, Y(26.25), 0.85), (0.95, 0.5, 0.7), m["jet"]))  # seen from above too
    parts += side + pk.mirror(side)

    pk.finish("gencore2", parts, "ships_t2000", 81)


build()
