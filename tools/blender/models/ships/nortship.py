"""Nort Ship (ship 12; the game draws it in two halves, sprites 220 and 222 of the ships sheet, side by side: 48 x 28
pixels, centred like the other ships; the ship fills columns 5-41 of the pair, symmetric about column 23's middle,
x -0.5). It does not bank (models.cfg: banking=off).

As the pair draws it: a wide grey delta in plates. The nose (rows 1-3) is a light rim round a darker middle, a small
steel-blue block at each of its shoulders (columns 19 and 27 of rows 2-3); behind it a dark canopy (columns 22-24 of
rows 4-6, blue down its right side) between bright cheek plates, and a bright band across (row 7). From the nose the
leading edges run out and back at about 45 degrees to the tips (row 17, columns 5 and 41); the tips' outer edges run
straight down to row 20, their ends taper back in (rows 21-24). A red gun barrel stands ahead of each shoulder
(columns 15 and 31 of rows 6-8, a red spot behind it at row 12). A dark band crosses the hull at row 11; behind it
each wing carries stripes along its leading edge: the grey edge, two pixels of steel blue (rows 13-18), a bright
stripe that runs on down the tip (column 8 of rows 18-20), a mid one, a dark groove, then a panel with a bright
front edge. Down the middle stands the fuselage (columns 19-27): a ridge with dark grooves either side at rows 8-10,
a dark slot at rows 12-13, then a bright deck (columns 22-24 of rows 14-20, brightest at rows 16-17) between flanks
(the left in shadow, the right lit). At the tail two engines (columns 12-20 and 27-35): a housing with a dark
grille (rows 21-22) and a light bar (row 23), then a nozzle tapering to row 27; black between them.

Rebuilt 2026-12-19 after the critic's finding (models_1020: "nortship: one capsule on flat hexagonal plates"; the
model before, of 2026-10, was a smooth lofted fuselage on two flat slabs with stripe slabs, lathed guns and booms).
Now built in plates with plating_kit: each wing a wedge of the sprite's plan, thinning to its tip, its edges
chamfered; the fuselage a hard-edged loft through chined sections (nose, the canopy's wider section, the long body
with sloping flanks and a flat deck); armour plates proud of the bodies with the body dark between them: on each
wing the steel-blue strip, the bright, mid and second bright stripes parallel to the leading edge (the gaps the
sprite's grooves), the inner panel in two, the tip's and the tapered end's plates and the bright shoulder plate ahead of
the dark band; on the fuselage the nose's rim plates, the cheeks, the ridge and its flank plates, the two deck
plates and the flanks behind the dark slot (left bare: the dark body shows). The canopy faceted dark glass on a
sill, its right panes blue; the blue blocks small wedges; the guns red barrels in grey housings with a red stud
behind; the engines chamfered housings with three slots and a light bar, their nozzles hollow tapering bells. Greys
of ramp 0 a shade or two above the sprite's (the game's light reads them darker). No lights: the sprite has none.
The game's own engine glow and flame come behind the middle of the pair's lower edge, between the nozzles.

Coordinates: plating_kit's, of the 48 x 28 pair (pixel edges; origin at the pair's centre: column 24, row 14).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plating_kit as pk  # noqa: E402
from plating_kit import Y, k, mk  # noqa: E402

CX = -0.5  # the pair's middle line


def NX(col):
    return col - 24.0


def NP(points):
    """An outline in the pair's (column, row) pixel edges, in model units."""
    return [(NX(c), Y(r)) for c, r in points]


def edge_col(row):
    """The left leading edge's column at a row (rows 6.4-17.2), the tip's outer edge below."""
    return 18.0 - 12.4 * (min(row, 17.2) - 6.4) / 10.8


def stripe(a, b, r0=12.6, r1=None):
    """A stripe of the left wing between a and b columns in from the leading edge, from row r0; r1: how far it runs
    on down the tip."""
    out = [(edge_col(r0) + a, r0), (edge_col(17.2) + a, 17.2 + 0.4 * a / 3)]
    if r1 is not None:
        out += [(edge_col(17.2) + a, r1), (edge_col(17.2) + b, r1)]
    out += [(edge_col(17.2) + b, 17.2 + 0.4 * b / 3), (edge_col(r0) + b, r0)]
    return NP(out)


def build():
    k.reset()
    m = {
        "under": pk.pal("nort_under", 0x03, 0.3, 0.5),
        "base": pk.pal("nort_base", 0x05, 0.4, 0.42),
        "side": pk.pal("nort_side", 0x06, 0.45, 0.36),
        "slope": pk.pal("nort_slope", 0x08, 0.5, 0.32),
        "body": pk.pal("nort_body", 0x0b, 0.45, 0.36),
        "mid": pk.pal("nort_mid", 0x0a, 0.45, 0.38),
        "mid_dark": pk.pal("nort_mid_dark", 0x09, 0.45, 0.38),
        "plate": pk.pal("nort_plate", 0x0c, 0.45, 0.38),
        "bright": pk.pal("nort_bright", 0x0e, 0.4, 0.4),
        "blue": pk.pal("nort_blue", 0x3b, 0.25, 0.5),  # (matt: a glossy block burnt out white in the viewer's sun)
        "blue_dark": pk.pal("nort_blue_dark", 0x38, 0.25, 0.5),
        "red": pk.pal("nort_gun", 0x47, 0.35, 0.35),
        "red_dark": pk.pal("nort_gun_dark", 0x44, 0.3, 0.45),
        "black": pk.pal("nort_black", 0x01, 0.2, 0.6),
        "glass": pk.pal("nort_canopy", 0x31, 0.2, 0.06),
    }
    parts = []
    side = []

    # The left wing: a wedge of the sprite's plan, from the middle line out to the tip.
    plan = NP([(23.5, 6.4), (18.0, 6.4), (5.6, 17.2), (5.6, 20.8), (9.4, 24.6), (10.8, 24.6), (10.8, 21.3),
               (23.5, 21.3)])
    top = mk.plane((NX(23.5), Y(6.0), 1.3), (NX(23.5), Y(21.0), 1.3), (NX(5.6), Y(17.0), 0.8))
    bottom = mk.plane((NX(23.5), Y(6.0), -0.35), (NX(23.5), Y(21.0), -0.35), (NX(5.6), Y(17.0), 0.1))
    wing = pk.plate("wing", plan, 0, 0, m["base"], top, bottom)
    pk.edge(wing, 0.2, segments=1)  # (a chamfer wider than the tip is thick broke the bevel: corners thrown far out)
    pk.paint_slopes(wing, m["base"], m["side"], m["side"], m["under"])
    side.append(wing)
    side += pk.armour(wing, [
        ("wing_blue", stripe(1.0, 2.9, r1=18.9), m["blue"]),
        ("wing_bright", stripe(3.2, 4.2, r1=20.7), m["bright"]),
        ("wing_mid", stripe(4.45, 5.3, r1=20.7), m["mid"]),
        ("wing_bright2", stripe(6.3, 7.1, r1=20.7), m["plate"]),
        ("wing_inner_a", NP([(15.7, 14.95), (12.95, 17.5), (12.95, 20.7), (15.7, 20.7)]), m["mid"]),
        ("wing_inner_b", NP([(edge_col(12.6) + 7.35, 12.6), (16.1, 14.6), (16.1, 20.7), (18.9, 20.7), (18.9, 12.6)]),
         m["mid_dark"]),
        ("wing_tip", NP([(6.6, 19.2), (6.6, 20.7), (8.5, 20.7), (8.5, 19.2)]), m["mid"]),
        ("wing_end", NP([(7.2, 21.3), (9.7, 23.9), (10.4, 23.9), (10.4, 21.3)]), m["body"]),
        ("shoulder", NP([(18.7, 7.3), (edge_col(10.7) + 0.9, 10.7), (18.7, 10.7)]), m["plate"]),
    ], lift=0.14, floor=0.45, bevel=0.0)

    # The gun ahead of the shoulder: a red barrel in a grey housing, a red stud behind it.
    gx = NX(15.5)
    housing = pk.plate("gun_housing", NP([(14.5, 8.3), (14.5, 10.7), (16.5, 10.7), (16.5, 8.3)]), 0.4, 2.1, m["slope"])
    pk.edge(housing, 0.3, segments=1)
    pk.paint_slopes(housing, m["body"], m["slope"], m["side"], m["under"])
    barrel = pk.rod("gun_barrel", [(gx, Y(8.7), 1.5), (gx, Y(5.6), 1.5)], 0.55, m["red"])
    muzzle = pk.rod("gun_muzzle", [(gx, Y(5.62), 1.5), (gx, Y(5.3), 1.5)], 0.36, m["black"])
    side += [housing, barrel, muzzle, pk.lamp("gun_stud", (gx, Y(12.5), 1.3), (0.5, 0.5, 0.32), m["red_dark"], 8, 4)]

    # The steel-blue block at the nose's shoulder.
    plan = NP([(18.7, 2.0), (20.3, 1.9), (20.8, 4.3), (18.7, 3.9)])
    top = mk.plane((NX(20.8), Y(2.0), 1.6), (NX(20.8), Y(4.3), 1.6), (NX(18.7), Y(3.0), 1.0))
    block = pk.plate("nose_block", plan, 0.3, 0, m["blue_dark"], top)
    pk.edge(block, 0.1)
    pk.paint_slopes(block, m["blue"], m["blue_dark"], m["blue_dark"], m["under"])
    side.append(block)

    # The left engine: a chamfered housing with three slots and a light bar, and its nozzle.
    housing = pk.plate("engine_housing", NP([(12.3, 20.5), (12.3, 23.5), (20.7, 23.5), (20.7, 20.5)]), -0.5, 2.0,
                       m["side"])
    pk.edge(housing, 0.4, segments=1)
    pk.paint_slopes(housing, m["side"], m["side"], m["base"], m["under"])
    side.append(housing)
    side += pk.armour(housing, [("engine_bar", NP([(12.9, 22.85), (12.9, 23.35), (20.1, 23.35), (20.1, 22.85)]),
                                 m["body"])], lift=0.14, floor=1.0)
    for i, r in enumerate((21.05, 21.65, 22.25)):
        side.append(pk.slot("engine_slot%d" % i, NX(13.3), NX(19.7), Y(r + 0.16), Y(r - 0.16), 1.5, 2.04, m["black"]))
    side += pk.nozzle("engine", NX(17.3), Y(27.5), 0.75, 2.9, 4.1, m["slope"], m["black"], squash=0.6, segments=18,
                      flare=0.46)
    parts += side + pk.mirror(side, CX)

    # The fuselage: (row, half-width, deck's height, deck's half-width), tail to nose.
    rows = [(20.9, 4.2, 2.5, 1.9), (19.5, 4.5, 3.0, 2.1), (14.0, 4.5, 3.1, 2.1), (11.5, 4.5, 2.9, 2.1),
            (7.4, 4.5, 2.9, 2.1), (6.4, 5.2, 2.7, 2.3), (4.6, 4.6, 2.5, 2.0), (3.3, 3.4, 2.1, 1.4),
            (2.2, 2.4, 1.7, 0.9), (1.2, 1.4, 1.2, 0.45)]
    stations = [(Y(r), [(hw * 0.5, -0.5), (hw, 0.4), (hw, 1.15), (dw, zd)]) for r, hw, zd, dw in rows]
    fuselage = pk.hull("fuselage", stations, m["base"], x=CX, nose=(Y(0.45), 0.7))
    pk.edge(fuselage, 0.1)
    pk.paint_slopes(fuselage, m["base"], m["base"], m["side"], m["under"])
    parts.append(fuselage)

    def box(x0, x1, r0, r1):
        return [(CX + x0, Y(r0)), (CX + x1, Y(r0)), (CX + x1, Y(r1)), (CX + x0, Y(r1))]
    plates = [
        ("ridge", box(-1.45, 1.45, 7.6, 11.0), m["bright"]),
        ("deck_a", box(-1.7, 1.7, 14.0, 17.0), m["bright"]),
        ("deck_b", box(-1.7, 1.7, 17.35, 20.5), m["plate"]),
    ]
    for sign, tag in ((-1, "l"), (1, "r")):
        plates += [
            ("ridge_flank_" + tag, box(sign * 2.35, sign * 4.2, 7.6, 11.0), m["body"]),
            ("deck_flank_" + tag, box(sign * 2.45, sign * 4.2, 13.9, 20.4), m["slope"]),
            ("cheek_" + tag, [(CX + sign * 4.4, Y(6.9)), (CX + sign * 1.95, Y(6.9)), (CX + sign * 1.95, Y(4.6)),
                              (CX + sign * 3.7, Y(4.6))], m["plate"]),
            ("nose_rim_" + tag, [(CX + sign * 2.7, Y(3.5)), (CX + sign * 0.5, Y(3.5)), (CX + sign * 0.5, Y(1.5)),
                                 (CX + sign * 1.25, Y(1.5))], m["body"]),
        ]
    parts += pk.armour(fuselage, plates, lift=0.15, floor=1.3)
    cockpit = pk.cockpit("canopy", CX, Y(6.9), Y(3.6), 1.5, 2.5, 0.95, m["glass"], m["side"])
    mk.paint(cockpit[0], lambda c, n: m["blue"] if n.x > 0.35 and n.z > 0.1 else None)
    parts += cockpit

    pk.finish("nortship", parts, "ships", [220, 222], size=(48, 28))


build()
