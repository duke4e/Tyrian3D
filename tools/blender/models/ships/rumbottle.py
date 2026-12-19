"""Rum Bottle (ship 18; sprite 157 of the Tyrian 2000 ships sheet): a joke ship, a brown glass bottle flying neck
first on two stepped wings.

As the sprite draws it (symmetric about column 12's left edge, x 0): a tan cork (columns 10-13 of rows 1-2), the
mouth's dark lip (row 3), the neck (rows 4-7), a lighter ring where it meets the shoulder (row 8); the shoulder
widening over rows 9-13 with the glass's highlight on it (columns 11-13, the palest tan); the body (columns 7-16 of
rows 14-24, its outermost columns nearly black: a round bottle's flanks), lighter on the right than on the left; a
pale foot ring at the base (rows 25-26). The wings stand out from the body's lower half in steps: one column wide at
rows 15-16, two at row 17, four at row 18, six from row 19 down to row 23 (columns 1-6 and 17-22); their stair tops
are the lightest pixels, the wings themselves the bottle's own golden brown (shades 0x14-0x17 of the brown ramp),
and each carries a dark slot near its tip (columns 2 and 21 of rows 20-22).

Rebuilt 2026-12-19 after the critic's findings (models_1020: finish, "rumbottle: a smooth bottle with two flat
plates for fins ... rumbottle's wings step and carry slots"; colour, "the fins are flat grey-brown plates
(saturation about 0.36) where the sprite's wings are the bottle's own golden brown (0.58)": the model before, of
2026-10, was a lathed bottle of one brown with two bevelled slabs of a darker, rough brown, which the game's light
washed out to grey). It stays the bottle it is, with the sprite's fittings: the bottle turned with a lip, a neck
ring, the shoulder and a pale foot ring, its glass painted round as the sprite shades it (lighter above, nearly
black flanks) with the highlight's patch on the shoulder; the cork a stopper with a chamfered head. Each wing four
terraces that step down and back from the body as the sprite's stairs do, each with a sloping leading face and
chamfered edges of a lighter brown (the sprite's light stair tops), the outer terrace cut through by the slot; the
wings' browns are the bottle's, of the ramp's darker, more saturated shades (palette 0x16 above, saturation 0.68:
the game's light pales them; with 0x17 the wings came out at 0.50), metallic enough that the sun's sheen on them is
golden and not white. No lights: the sprite has none. The game's own engine glow comes behind the foot.

Coordinates: plating_kit's (pixel edges; origin at the cell's centre).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plating_kit as pk  # noqa: E402
from plating_kit import X, Y, k, mk  # noqa: E402

SQUASH = 0.8  # the bottle's height over its width


def bottle(m):
    profile = [(24.95, 0.0), (24.95, 4.75), (24.6, 4.95), (15.2, 5.0), (14.2, 4.85), (13.2, 4.5), (12.2, 4.1),
               (11.2, 3.7), (10.2, 3.25), (9.4, 2.8), (8.8, 2.35), (8.6, 2.1), (8.55, 2.35), (7.75, 2.35), (7.7, 2.0),
               (3.55, 2.0), (3.5, 2.3), (2.85, 2.3), (2.7, 2.1), (2.7, 0.0)]
    glass = pk.turned("bottle", [(Y(row), radius) for row, radius in profile], m["glass"], squash=SQUASH, segments=32,
                      angle=50.0)

    def pick(c, n):
        row = 14.0 - c.y
        if 7.72 < row < 8.58 and math.hypot(c.x, c.z / SQUASH) > 2.15:
            return m["ring"] if n.z > 0.2 else m["glass_side"]  # the neck's ring
        if row < 3.53:
            return m["glass_side"] if n.z > -0.3 else m["under"]  # the lip
        if 9.0 < row < 13.3 and n.z > 0.72 and -1.3 < c.x < 2.0:
            return m["shine"] if 9.6 < row < 12.4 and -0.6 < c.x < 1.6 else m["glass_top"]
        if n.z > 0.86:
            return m["glass_top"]
        if n.z > 0.5:
            return m["glass"]
        if n.z > -0.2:
            return m["glass_side"]
        return m["under"]
    mk.paint(glass, pick)

    foot = pk.turned("foot", [(Y(26.9), 0.0), (Y(26.9), 2.9), (Y(26.6), 3.7), (Y(25.9), 4.5), (Y(25.3), 4.85),
                              (Y(24.9), 4.85), (Y(24.9), 0.0)], m["foot"], squash=SQUASH, segments=28)
    mk.paint(foot, lambda c, n: m["foot_dark"] if n.z < 0.25 or n.y < -0.8 else None)
    # (the sprite's foot is pale at its corners and along its end, the glass's brown between)
    mk.paint(foot, lambda c, n: m["glass"] if abs(c.x) < 2.0 and c.y > Y(26.0) and n.z > 0.5 else None)

    cork = pk.turned("cork", [(Y(2.9), 0.0), (Y(2.9), 1.75), (Y(2.0), 1.8), (Y(1.9), 2.05), (Y(1.1), 2.05),
                              (Y(0.85), 1.8), (Y(0.85), 0.0)], m["cork"], squash=SQUASH, segments=16)
    mk.paint(cork, lambda c, n: m["cork_dark"] if n.z < 0.3 and n.y < 0.8 else None)
    return [glass, foot, cork]


def wing(m):
    """The left wing: four terraces stepping down and back from the body, the outer one slotted."""
    out = []
    steps = [(5.95, 7.5, 14.8, 1.3), (4.95, 6.05, 16.85, 1.0), (2.95, 5.05, 17.85, 0.72), (0.7, 3.05, 18.8, 0.45)]
    for i, (c0, c1, r0, top) in enumerate(steps):
        low = -0.55 + 0.1 * i
        # (y, z): flat on top, its leading face sloping up from the stair's edge, the trailing edge cut a little
        section = [(Y(24.2), low), (Y(r0), low), (Y(r0), low + 0.25), (Y(r0 + 1.0), top), (Y(23.7), top),
                   (Y(24.2), top - 0.3)]
        part = mk.prism("wing%d" % i, section, X(c0), X(c1), m["wing"], axis="x")
        if i == 3:
            cutter = mk.box("slot_cutter", X(2.05), X(2.95), Y(22.95), Y(20.05), -2.0, 2.0, m["slot"])
            mk.boolean(part, cutter, "DIFFERENCE")
        pk.edge(part, 0.1, segments=1)

        def pick(c, n, i=i, r0=r0):
            if i == 3 and X(2.0) < c.x < X(3.0) and Y(23.0) < c.y < Y(20.0) and abs(n.z) < 0.5:
                return m["slot"]  # the slot's walls
            if n.z > 0.25 and (n.y > 0.2 and c.y > Y(r0 + 1.1) or n.z < 0.9):
                return m["wing_edge"]  # the leading face and the chamfers
            if n.z > 0.25:
                return m["wing"]
            return m["wing_side"] if n.z > -0.3 else m["under"]
        mk.paint(part, pick)
        out.append(part)
    return out


def build():
    k.reset()
    m = {
        "shine": pk.pal("rum_shine", 0x1a, 0.3, 0.15),
        "glass_top": pk.pal("rum_glass_top", 0x17, 0.5, 0.12),
        "glass": pk.pal("rum_glass", 0x15, 0.5, 0.12),
        "glass_side": pk.pal("rum_glass_side", 0x13, 0.45, 0.15),
        "under": pk.pal("rum_under", 0x11, 0.3, 0.4),
        "ring": pk.pal("rum_ring", 0x18, 0.45, 0.2),
        "cork": pk.pal("rum_cork", 0xba, 0.0, 0.8),
        "cork_dark": pk.pal("rum_cork_dark", 0xb6, 0.0, 0.8),
        "foot": pk.pal("rum_foot", 0xed, 0.1, 0.5),
        "foot_dark": pk.pal("rum_foot_dark", 0xeb, 0.1, 0.5),
        "wing": pk.pal("rum_wing", 0x16, 0.7, 0.35),
        "wing_edge": pk.pal("rum_wing_edge", 0x18, 0.7, 0.35),
        "wing_side": pk.pal("rum_wing_side", 0x13, 0.6, 0.4),
        "slot": pk.pal("rum_slot", 0x10, 0.2, 0.6),
    }
    parts = bottle(m)
    side = wing(m)
    parts += side + pk.mirror(side, 0.0)
    pk.finish("rumbottle", parts, "ships_t2000", 157)


build()
