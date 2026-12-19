"""Silver Ship (ship 11; sprite 81 of the ships sheet, 19 x 27 pixels in its 24 x 28 cell: columns 2-20, rows 0-26,
symmetric about column 11's middle, x -0.5).

As the sprite draws it: a silver fighter in plates. A pointed nose (rows 0-4) widening into an arrowhead: two short
swept winglets whose tips stand out at rows 8-9 (columns 4-5 and 17-18), a dark canopy between them (columns 10-13 of
rows 5-8, one light pixel in it). Behind the winglets a collar (rows 10-11, columns 7-15), then the hull at its
widest: a raised bright spine down the middle (columns 9-13 of rows 9-21, the brightest plates of the ship, lit along
its left edge and across its front edge, brightest at row 18) between two grey engine pods (columns 3-8 and 14-19 of
rows 12-21, a diagonal seam with a bright edge across each, the right one's inner side in shadow: a dark groove at
column 14) whose rear halves are engine blocks banded red and silver (red at rows 18, 20 and 22-25, columns 5-7 and
15-17) tapering in towards the tail. The tail: three pipes side by side (columns 9, 11 and 13 of rows 22-25, dark
between them) over a black base line (row 26).

Rebuilt 2026-12-19 after the critic's finding (models_1020: the player's ships bare smooth primitives, "silver: a
bullet with two bulbous pods"; the first model, of 2026-10, was one smooth loft with two lathed nacelles, flat
wings and thin stripe rings). Now built as the polished enemies are, with plating_kit: a hard-edged fuselage lofted
through chined sections (pointed nose, the canopy's wider section, the raised spine), the winglets wedges falling to
their tips, the collar and the pods chamfered blocks with sloping tops on a dark keel plate that shows round them as
the sprite's outline, the three tail pipes hollow nozzles; armour plates standing proud of the bodies with the body
dark between them: the nose's, three on the spine, two on each pod parted along the sprite's diagonal seam, and the
engine blocks' red and silver bands; a glass canopy in a dark frame. Materials are the sprite's palette greys (ramp
0) and reds (ramp 7), lighter on faces looking up and darker on the sides; the greys a shade or two above the
sprite's, which the game's light reads darker. The game adds the engines' glow and flame itself behind the tail's
middle (mainint.c), where the pipes end: they carry no light of their own.

Fourteen materials (the game's loader takes 15 a model: shades that were close share one; the winglets' plates are
the body's grey, matt enough not to burn out in the sun as a glossy bright plate there did).

Coordinates: plating_kit's (pixel edges; origin at the cell's centre). About 5700 triangles.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plating_kit as pk  # noqa: E402
from plating_kit import P, X, Y, k, mk  # noqa: E402

CX = -0.5  # the sprite's middle line


def build():
    k.reset()
    m = {
        "under": pk.pal("silver_under", 0x03, 0.3, 0.5),
        "side": pk.pal("silver_side", 0x07, 0.45, 0.32),
        "slope": pk.pal("silver_slope", 0x09, 0.5, 0.28),
        "body": pk.pal("silver_body", 0x0b, 0.45, 0.36),
        "plate": pk.pal("silver_plate", 0x0d, 0.45, 0.36),
        "bright": pk.pal("silver_bright", 0x0e, 0.45, 0.34),
        "pod_plate": pk.pal("silver_pod_plate", 0x0a, 0.45, 0.36),
        "pod_side": pk.pal("silver_pod_side", 0x06, 0.4, 0.36),
        "red": pk.pal("silver_red", 0x76, 0.2, 0.32),
        "red_dark": pk.pal("silver_red_dark", 0x72, 0.2, 0.4),
        "pipe": pk.pal("silver_pipe", 0x08, 0.5, 0.3),
        "dark": pk.pal("silver_dark", 0x01, 0.2, 0.6),
        "glass": pk.pal("silver_canopy", 0x02, 0.2, 0.06),
        "shine": pk.pal("silver_shine", 0x0c, 0.1, 0.1, glow=0x0d, strength=0.5),
    }
    parts = []

    # The keel plate: the silhouette's dark rim under the collar and the pods, and the black between the tail pipes.
    left = P([(9.0, 9.3), (6.5, 9.3), (6.5, 11.7), (5.3, 11.9), (2.6, 14.7), (2.6, 20.9), (4.7, 23.3), (8.1, 26.3)])
    keel = pk.plate("keel", left + pk.flip(left, CX), -0.8, 0.5, m["under"])
    pk.edge(keel, 0.3, segments=1)
    parts.append(keel)

    # The fuselage: (row, half-width, deck's height, deck's half-width), tail to nose.
    rows = [(22.6, 2.7, 2.3, 1.7), (21.2, 2.7, 2.8, 1.9), (18.0, 2.7, 3.15, 2.0), (12.5, 2.7, 3.0, 2.0),
            (9.4, 2.7, 2.9, 2.0), (8.9, 3.4, 2.8, 2.1), (5.3, 3.2, 2.5, 1.6), (3.3, 2.3, 2.0, 0.9),
            (1.3, 1.2, 1.3, 0.35)]
    stations = [(Y(r), [(hw * 0.55, -0.6), (hw, 0.1), (hw, zd - 1.1), (dw, zd)]) for r, hw, zd, dw in rows]
    fuselage = pk.hull("fuselage", stations, m["body"], x=CX, nose=(Y(0.3), 0.5))
    pk.edge(fuselage, 0.12)
    pk.paint_slopes(fuselage, m["body"], m["slope"], m["side"], m["under"])
    parts.append(fuselage)
    spine = [(name, [(CX - 2.25, Y(r0)), (CX + 2.25, Y(r0)), (CX + 2.25, Y(r1)), (CX - 2.25, Y(r1))], mat)
             for name, r0, r1, mat in (("spine_a", 9.6, 12.3, m["plate"]), ("spine_b", 12.7, 17.1, m["plate"]),
                                       ("spine_c", 17.5, 21.5, m["bright"]))]
    nose = [("nose_plate", [(CX - 1.75, Y(4.5)), (CX - 0.75, Y(1.5)), (CX + 0.75, Y(1.5)), (CX + 1.75, Y(4.5))],
             m["plate"])]
    parts += pk.armour(fuselage, spine + nose, lift=0.16, floor=1.4, sides=m["slope"])
    parts += pk.canopy("canopy", (CX, Y(6.8), 2.5), (1.35, 1.9, 1.0), m["glass"], m["dark"], m["shine"])

    # The winglets: wedges from the canopy's section out and back to their tips, falling towards them.
    wing_plan = P([(8.9, 5.0), (4.4, 8.0), (4.4, 9.1), (8.9, 9.3)])
    top = mk.plane((X(8.9), Y(5.0), 1.9), (X(8.9), Y(9.3), 1.9), (X(4.4), Y(8.5), 0.9))
    bottom = mk.plane((X(8.9), Y(5.0), 0.7), (X(8.9), Y(9.3), 0.7), (X(4.4), Y(8.5), 0.45))
    wing = pk.plate("winglet", wing_plan, 0, 0, m["slope"], top, bottom)
    pk.edge(wing, 0.1)
    pk.paint_slopes(wing, m["pod_plate"], m["slope"], m["pod_side"], m["under"])
    tip = pk.armour(wing, [("winglet_plate", P([(8.3, 6.2), (5.0, 8.3), (5.0, 8.8), (8.3, 8.9)]), m["body"])],
                    lift=0.12, floor=0.2)
    parts += [wing] + tip + pk.mirror([wing] + tip, CX)

    # The collar behind them: a chamfered block under the spine.
    collar = pk.plate("collar", P([(7.1, 9.5), (7.1, 12.4), (15.9, 12.4), (15.9, 9.5)]), -0.4, 2.0, m["slope"])
    pk.edge(collar, 0.45, segments=1)
    pk.paint_slopes(collar, m["pod_plate"], m["slope"], m["pod_side"], m["under"])
    parts.append(collar)

    # The left pod: a chamfered block whose top falls outwards and towards the tail, its rear tapering in.
    pod_plan = P([(8.9, 12.1), (5.9, 12.1), (3.3, 14.9), (3.3, 20.7), (5.2, 23.0), (7.3, 25.7), (8.9, 25.7)])
    top = mk.plane((X(8.9), Y(12.1), 2.25), (X(3.3), Y(16.0), 1.85), (X(8.9), Y(25.7), 1.45))
    pod = pk.plate("pod", pod_plan, -0.5, 0, m["slope"], top)
    pk.edge(pod, 0.5, segments=1)
    pk.edge(pod, 0.06)
    pk.paint_slopes(pod, m["slope"], m["slope"], m["pod_side"], m["under"])
    plates = [
        # the front plates, parted along the sprite's diagonal seam
        ("pod_plate_a", P([(8.3, 12.7), (6.2, 12.7), (4.6, 14.4), (4.6, 16.9), (8.3, 13.6)]), m["pod_plate"]),
        ("pod_plate_b", P([(8.3, 14.1), (4.6, 17.4), (8.3, 17.4)]), m["plate"]),
        # the engine block: red and silver bands
        ("band_a", P([(8.3, 17.8), (4.5, 17.8), (4.5, 18.8), (8.3, 18.8)]), m["red"]),
        ("band_b", P([(8.3, 19.0), (4.0, 19.0), (4.0, 19.7), (8.3, 19.7)]), m["plate"]),
        ("band_c", P([(8.3, 19.9), (4.5, 19.9), (4.5, 20.9), (8.3, 20.9)]), m["red"]),
        ("band_d", P([(8.3, 21.1), (4.4, 21.1), (4.9, 21.7), (8.3, 21.7)]), m["pod_plate"]),
        ("band_e", P([(8.3, 21.9), (5.1, 21.9), (5.6, 22.7), (7.5, 25.2), (8.3, 25.2)]), m["red"]),
    ]
    bands = pk.armour(pod, plates, lift=0.15, floor=0.9)
    for obj in bands:
        if obj.name in ("band_a", "band_c", "band_e"):
            mk.paint(obj, lambda c, n: m["red_dark"] if n.z < 0.5 else None)
    parts += [pod] + bands + pk.mirror([pod] + bands, CX)

    # The tail pipes.
    for i, dx in enumerate((-2.0, 0.0, 2.0)):
        parts += pk.nozzle("pipe%d" % i, CX + dx, Y(25.9), 1.15, 0.68, 3.8, m["pipe"], m["dark"], segments=14)

    pk.finish("silver", parts, "ships", 81)


build()
