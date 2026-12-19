"""Red Dragon (ship 15; sprite 43 of the Tyrian 2000 ships sheet): a red dragon flying head first.

As the sprite draws it (symmetric about column 12's left edge, x 0; lit from the right): an arrow-shaped head (the
snout at rows 1-3, its tip the brightest red; the skull widest at row 5 with a dark hollow down its middle, a horn
swept out and back from each side to rows 6-7); a thin neck (rows 7-9) with a hot spot at row 7; the chest (rows
10-15, four columns wide); the back swelling to rows 17-20 with the hottest spot on it (orange and yellow, columns
11-13 of rows 16-19); a hind leg splayed out and back from each hip (rows 21-23); the tail, two columns wide, down
to row 27, a last bright spot at row 26. The wings spread across the whole cell at rows 8-15: an arm from each
shoulder out and forward to a wrist (columns 4-5 and 18-19 of row 8: the wing joints, orange), from which the
fingers fan: one to the wing's tip (rows 10-12 of the outermost column), two back to the points of the trailing
edge (columns 2 and 6, 17 and 21, at row 14); bright red fingers, the membrane between them darker, cut in between
the points (row 13). Reds of the fire ramp throughout: 0x72-0x77 (dark to bright red), 0x78-0x7a (orange) on the hot
spots.

Rebuilt 2026-12-19 after the critic's findings (models_1020: colour, "a dull matt brick red all over (about
124,39,35) where the sprite is a fiery saturated red (about 128,11,3) with orange and yellow hot spots down its
spine and on the wing joints; the model has no orange or yellow but its two eye dots"; and the ships' finish: the
model before, of 2026-10, was one smooth loft with slab wings, in three rough reds that the game's light paled).
Now in angular masses with plating_kit: the body and tail one hard-edged loft with a ridge down the back, its faces
painted lighter above and darker at the sides; the head its own wedge with brow and snout plates over a dark
hollow and two horns; the legs tapered six-sided limbs; the spine a row of scutes (small eight-faced studs) from
the neck to the tail's end, the sprite's hot ones orange and yellow and glowing faintly (emission 0.7-1.2: above
about 1.5 the game's bloom burns it white), with an ember plate under the hottest and one on the snout's tip. Each
wing a faceted membrane, a fan of flat panels from the wrist that sag between the fingers, closed underneath (the
ship banks), with six-sided tapering bones along the arm and the fingers and a glowing orange knuckle at the
wrist. The reds are the ramp's saturated ones, metallic enough that the light's sheen stays red, with a faint glow
of their own red so that the game's light does not pale them to brick. The eyes' yellow dots are gone: the sprite
has none. The game's own engine glow comes behind the hips, over the tail.

Coordinates: plating_kit's (pixel edges; origin at the cell's centre).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plating_kit as pk  # noqa: E402
from plating_kit import X, Y, k, mk  # noqa: E402

# The body from the tail's end to the neck: (row, half-width, the ridge's height).
BODY = [(27.6, 0.35, 0.3), (26.5, 0.8, 0.6), (24.5, 1.0, 0.8), (22.8, 1.1, 0.95), (21.7, 1.4, 1.2), (20.9, 3.4, 1.7),
        (19.8, 4.2, 2.0), (18.6, 3.8, 2.25), (17.2, 3.2, 2.2), (16.0, 2.3, 1.85), (14.5, 2.15, 1.7), (12.0, 2.05, 1.7),
        (10.2, 2.15, 1.75), (9.1, 1.75, 1.5), (7.9, 1.4, 1.3), (6.4, 1.3, 1.3)]
# The head, from its back to the snout.
HEAD = [(7.1, 1.3, 1.2), (6.5, 2.0, 1.65), (5.5, 2.8, 2.05), (4.4, 2.85, 1.95), (3.3, 2.15, 1.55), (2.2, 1.8, 1.2),
        (1.2, 1.2, 0.85)]


def section(hw, zt):
    """A cross-section's right half, keel to ridge: a flat keel, the flank's edge, the shoulder, the ridge."""
    return [(0.35 * hw, -0.6 * zt), (hw, 0.0), (0.55 * hw, 0.72 * zt), (0.13, zt)]


def ridge(row):
    """The back's height at a row."""
    rows = sorted(BODY)
    for (r0, _, z0), (r1, _, z1) in zip(rows, rows[1:]):
        if r0 <= row <= r1:
            return z0 + (z1 - z0) * (row - r0) / (r1 - r0)
    return rows[0][2] if row < rows[0][0] else rows[-1][2]


def scute(name, row, mat, size=1.0, z=None):
    """A stud of the spine: eight faces, standing on the ridge."""
    z = ridge(row) if z is None else z
    return pk.lamp(name, (0.0, Y(row), z + 0.05), (0.62 * size, 0.6 * size, 0.42 * size), mat, 4, 2)


def wing(m):
    """The left wing: the membrane a fan of flat panels from the wrist, and its bones."""
    def at(col, row, z):
        return (X(col), Y(row), z)
    wrist = at(5.0, 8.4, 1.05)
    edge = [at(10.5, 9.9, 0.9), at(7.4, 8.9, 1.0), at(5.7, 7.65, 1.0), at(4.3, 7.65, 1.0), at(3.0, 8.5, 0.85),
            at(1.4, 9.5, 0.62), at(0.1, 10.5, 0.42), at(0.0, 12.9, 0.3), at(1.0, 13.8, 0.25), at(2.5, 15.1, 0.25),
            at(4.5, 13.1, -0.05), at(6.5, 15.1, 0.25), at(8.5, 13.2, -0.05), at(10.5, 14.3, 0.4)]
    count = len(edge)
    faces = [(0, 1 + (i + 1) % count, 1 + i) for i in range(count)]
    skin = k.mesh_object("membrane", [wrist] + edge, faces, m["membrane"])
    k.recalc_normals(skin)
    mod = skin.modifiers.new("thickness", "SOLIDIFY")
    mod.thickness = 0.24
    mod.offset = -1.0
    mk.apply(skin)
    k.recalc_normals(skin)
    mk.shade(skin, 20)
    mk.paint(skin, lambda c, n: m["membrane"] if n.z > 0.3 else m["under"])
    out = [skin]

    def bone(name, points, radii):
        out.append(pk.rod(name, [at(*p) for p in points], radii[0], m["red"], segments=6, radii=radii))
    bone("arm", [(10.6, 10.7, 0.95), (7.6, 9.4, 1.1), (5.0, 8.4, 1.15)], [0.62, 0.55, 0.5])
    bone("finger0", [(5.0, 8.4, 1.15), (2.6, 9.2, 0.9), (1.2, 10.1, 0.7), (0.35, 11.6, 0.45), (0.3, 12.7, 0.38)],
         [0.45, 0.4, 0.34, 0.26, 0.14])
    bone("finger1", [(5.0, 8.4, 1.15), (3.6, 11.0, 0.78), (2.7, 13.4, 0.42), (2.5, 14.9, 0.32)],
         [0.45, 0.38, 0.28, 0.13])
    bone("finger2", [(5.0, 8.4, 1.15), (5.7, 11.2, 0.75), (6.3, 13.4, 0.42), (6.5, 14.9, 0.32)],
         [0.45, 0.38, 0.28, 0.13])
    out.append(pk.lamp("wrist", at(5.0, 8.35, 1.25), (0.95, 0.8, 0.6), m["hot"], 6, 3))
    return out


def leg(m):
    """The left hind leg: out and back from the hip, ending in a claw."""
    points = [(-2.9, Y(20.1), 0.5), (-4.25, Y(21.4), 0.45), (-3.75, Y(22.6), 0.25), (-3.6, Y(23.2), 0.1)]
    limb = pk.rod("leg", points, 1.0, m["slope"], segments=6, radii=[1.15, 0.85, 0.5, 0.15])
    pk.paint_slopes(limb, m["red"], m["slope"], m["side"], m["under"])
    return [limb]


def horn(m):
    """The left horn: a wedge swept out and back from the skull's side."""
    plan = [(-2.0, Y(4.5)), (-4.1, Y(5.4)), (-4.95, Y(7.15)), (-3.3, Y(6.35)), (-1.8, Y(6.2))]
    top = mk.plane((-2.0, Y(4.5), 1.7), (-1.8, Y(6.2), 1.7), (-4.95, Y(7.15), 0.75))
    bottom = mk.plane((-2.0, Y(4.5), 0.1), (-1.8, Y(6.2), 0.1), (-4.95, Y(7.15), 0.45))
    part = pk.plate("horn", plan, 0, 0, m["slope"], top, bottom)
    pk.edge(part, 0.1, segments=1)
    pk.paint_slopes(part, m["red"], m["slope"], m["side"], m["under"])
    mk.paint(part, lambda c, n: m["under"] if c.x < -4.2 else None)  # its dark tip
    return [part]


def build():
    k.reset()
    red = k.level_palette()[0x74]
    m = {
        "bright": pk.pal("dragon_bright", 0x77, 0.75, 0.35, glow=red, strength=0.3),
        "red": pk.pal("dragon_red", 0x76, 0.75, 0.38, glow=red, strength=0.3),
        "slope": pk.pal("dragon_slope", 0x75, 0.75, 0.4, glow=red, strength=0.25),
        "side": pk.pal("dragon_side", 0x73, 0.7, 0.45, glow=red, strength=0.15),
        "under": pk.pal("dragon_under", 0x71, 0.4, 0.5),
        "membrane": pk.pal("dragon_membrane", 0x74, 0.65, 0.5, glow=red, strength=0.3),
        "hollow": pk.pal("dragon_hollow", 0x72, 0.4, 0.5),
        "ember": pk.pal("dragon_ember", 0x78, 0.3, 0.4, glow=0x78, strength=0.7),
        "hot": pk.pal("dragon_hot", 0x79, 0.2, 0.4, glow=0x79, strength=1.0),
        "yellow": pk.pal("dragon_yellow", 0x7b, 0.2, 0.4, glow=0x7b, strength=1.2),
    }
    parts = []

    # The body and the tail.
    body = pk.hull("body", [(Y(r), section(hw, zt)) for r, hw, zt in BODY], m["slope"], tail=(Y(28.0), 0.0))
    pk.edge(body, 0.08)
    pk.paint_slopes(body, m["red"], m["slope"], m["side"], m["under"], limits=(0.8, 0.3, -0.3))
    parts.append(body)

    # The head: a wedge with a dark hollow down its middle between the brow plates, a plate on the snout.
    head = pk.hull("head", [(Y(r), section(hw, zt)) for r, hw, zt in HEAD], m["slope"], tail=(Y(7.5), 0.5),
                   nose=(Y(0.4), 0.3))
    pk.edge(head, 0.08)
    pk.paint_slopes(head, m["slope"], m["slope"], m["side"], m["under"], limits=(0.8, 0.3, -0.3))
    mk.paint(head, lambda c, n: m["hollow"] if n.z > 0.8 and abs(c.x) < 0.75 and Y(6.3) < c.y < Y(3.3) else None)
    parts.append(head)
    plates = []
    for sign, tag in ((-1, "l"), (1, "r")):
        plates.append(("brow_" + tag, [(sign * 0.5, Y(6.6)), (sign * 2.6, Y(6.1)), (sign * 2.9, Y(4.6)),
                                       (sign * 1.9, Y(3.45)), (sign * 0.5, Y(3.6))], m["red"]))
    plates.append(("snout", [(-0.45, Y(3.3)), (-1.6, Y(3.1)), (-1.3, Y(1.7)), (-0.5, Y(0.9)), (0.5, Y(0.9)),
                             (1.3, Y(1.7)), (1.6, Y(3.1)), (0.45, Y(3.3))], m["red"]))
    plates.append(("nostrils", [(-0.75, Y(1.9)), (-0.6, Y(1.05)), (0.6, Y(1.05)), (0.75, Y(1.9))], m["ember"]))
    parts += pk.armour(head, plates[:3], lift=0.14, floor=0.3)
    parts += pk.armour(head, plates[3:], lift=0.24, floor=0.3)

    # The spine: scutes from the neck to the tail's end, the sprite's hot ones glowing.
    hot = {7.3: ("ember", 1.15), 10.3: ("bright", 1.0), 15.4: ("ember", 1.0), 16.5: ("hot", 1.3), 17.6: ("yellow", 1.5),
           18.7: ("hot", 1.3), 19.8: ("ember", 1.1), 26.2: ("ember", 0.75)}
    rows = [7.3, 8.4, 9.4, 10.3, 11.3, 12.3, 13.3, 14.35, 15.4, 16.5, 17.6, 18.7, 19.8, 20.8, 21.8, 22.9, 24.0, 25.1,
            26.2]
    for i, row in enumerate(rows):
        name, size = hot.get(row, ("bright", 0.9 if row < 21 else 0.7))
        parts.append(scute("scute%d" % i, row, m[name], size))
    # The ember plate under the hottest scutes.
    parts += pk.armour(body, [("back_plate", [(0.0, Y(15.7)), (1.7, Y(17.0)), (1.9, Y(18.6)), (0.0, Y(20.4)),
                                              (-1.9, Y(18.6)), (-1.7, Y(17.0))], m["ember"])], lift=0.12, floor=0.8)

    side = wing(m) + leg(m) + horn(m)
    parts += side + pk.mirror(side, 0.0)

    pk.finish("dragon", parts, "ships_t2000", 43)


build()
