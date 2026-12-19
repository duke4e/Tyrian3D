"""MicroCorp Stalker, Stalker-B, Prototype Stalker-C, Stalker and The Stalker 21.126 (ships 5-8 and 13; sprite 195 of
the ships sheet, 24 x 28 pixels, its banking frames 191-199).

As the sprite draws it (columns and rows of its cell; symmetric about column 11, half a pixel left of the cell's
middle): a light grey craft (ramp 0) with wings swept forward. A bright needle of a nose (rows 0-6: one pixel wide
at rows 1-2, three at 3-4, five at 5-6, near white down its middle); a head (rows 7-10, columns 8-14, light at its
sides) with a black canopy ring in its middle (columns 10-12) and grey glass in the ring; a narrow neck (rows 11-13,
columns 10-12) with a red fitting at each side (columns 8 and 14 of rows 12-13, black around them); a hump (rows
14-16, columns 9-13, lit along its front); the main block (rows 17-22, columns 8-14, a bright line down it) between
two thin engine barrels (bright lines down columns 7 and 15 of rows 17-20, dark where they end at row 21); the tail
(row 23) between two small fins (rows 21-24, slanting inwards to columns 6-8 and 14-16, light along their outer
edges); a red engine light under it (columns 10-12 of row 25). The wings are triangles reaching forward (columns 2-7
and 15-20, their tips at row 12 beside the neck): an outer edge straight down the screen (rows 12-17), a bright
leading edge running diagonally in to the barrel (row 17), a short dark slot parallel to it inside the wing, grey
plates; the trailing edge runs in and back to the fins (rows 17-21).

Built (2026-12-19, the critic's finding: a peanut-shaped body with flat rectangular slabs for wings, where the
sprite is an angular plated craft) from hard-edged parts, bevelled, as the polished enemies are (the helpers are
talon.py's): the fuselage one body lofted through eight-cornered cross-sections: a cone of a nose in the light metal
with a bright ridge down it, stepping out at the head, in at the neck, out again at the hump (which falls to the
rear) and at the main block; armour plates on the head, the hump, the main block (two) and the rear, the body
showing between them as dark panel lines; a light spine down the main block. The canopy is a black ring with a
glass blister and a small glint in it; the red fittings are lamps on dark sockets beside the neck, glowing a little.
The wings are wedges thinning towards the outer edge, dark on top, with a rail along the outer edge, a light one
along the leading edge and three armour plates between them (the gap between two of them is the sprite's slot). The
engine barrels are turned parts with a dark intake in front and a hollow nozzle behind; the tail fins wedges high
along their outer edges, a rail on each; the engine a bell nozzle with a red glow inside (emission 1.3; the game
adds the engines' glow and flame behind it, mainint.c: 12 pixels under the sprite's centre). Palette materials of
ramp 0 (the lamps of ramp 7), about two shades lighter than the sprite's pixels (the game's light reads palette
greys darker, and with the sprite's own shades the model was darker than the sprite on the critic's board): lighter
above, darker at the sides and underneath. Every part is closed underneath (the ship banks and the camera looks 20
degrees off straight down). Its outline runs through the middle of the sprite's dark outline pixels.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen (the nose), +Z towards the camera. The
ship is built about its own middle line (u = column edge - 11.5, Y(row edge) = 14 - row) and moved half a pixel left
at the end: the origin is the sprite's centre (pixel 12, 14). The game centres the model in height.

Options after "--": --out <file.glb> (default assets/models/ships/stalker.glb), --check <sheets dir> (the top view's
coverage against the sprite's pixels), --preview <prefix>, --stats 1 (the parts' triangles).

6996 triangles, 12 materials (the game takes at most 15 a model). Earlier: a lofted fuselage with ellipsoids for
the canopy, its ring, the fittings and the engine, slabs for the wings, their tips and the tail fins (4440
triangles).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import talon as t  # noqa: E402
from talon import k, mk  # noqa: E402


def Y(row):
    return 14.0 - row


def rect(u0, u1, row0, row1):
    return [(u0, Y(row1)), (u1, Y(row1)), (u1, Y(row0)), (u0, Y(row0))]


def plan(corners):
    """(u, row) corners as plan points."""
    return [(u, Y(r)) for u, r in corners]


# The fuselage by row: half-width, the deck's height, the keel's. A cone of a nose, the head (rows 7-11), its rear
# falling to the neck (12-14), the hump (14-17, falling to the rear), the main block (17-23), the tail.
FUSELAGE = [(2.0, 1.0, 0.85, -0.45), (4.0, 2.0, 1.45, -0.8), (6.0, 3.0, 2.0, -1.1), (6.85, 3.4, 2.2, -1.2),
            (7.1, 4.1, 2.45, -1.3), (10.9, 4.1, 2.5, -1.3), (11.2, 2.9, 2.2, -1.25), (11.8, 2.9, 2.15, -1.25),
            (12.0, 2.0, 2.0, -1.2), (13.8, 2.0, 2.0, -1.2), (14.0, 3.1, 2.55, -1.3), (16.7, 3.1, 2.15, -1.3),
            (17.0, 3.55, 2.75, -1.35), (20.9, 3.55, 2.6, -1.3), (22.8, 3.55, 2.3, -1.25), (23.1, 2.6, 2.0, -1.15),
            (24.45, 2.4, 1.6, -0.95)]
NOSE_TIP = (0.4, 0.15)
NOSE_END = 6.95             # the nose, in the light metal, ends here
NOSE_SEAM = 4.0
NOSE_RIDGE = (0.36, 1.3, 6.7, 0.22)         # the bright ridge down the nose: half-width, rows, how far it stands out
# Its armour: (name, half-width, first row, last row, material).
ARMOUR = (("head_plate", 3.8, 7.4, 10.6, "plate"), ("hump_plate", 2.8, 14.3, 16.45, "plate"),
          ("block_plate0", 3.25, 17.3, 18.95, "plate"), ("block_plate1", 3.25, 19.35, 20.75, "hull"),
          ("rear_plate", 3.25, 21.2, 22.55, "hull"))
SPINE = (0.5, 17.15, 22.7, 0.42)            # the light spine down the main block: half-width, rows, over the deck
CANOPY_RING = (9.0, (1.65, 1.9, 0.5))       # its middle row, radii in plan and height
CANOPY = (8.9, (0.85, 1.1, 0.75))
CANOPY_SHINE = (-0.25, 8.45, (0.34, 0.28, 0.12))
LAMP = (3.0, 12.95, (0.6, 1.0, 0.5))        # the right red fitting: u, row, radii; its socket (u, rows, heights)
SOCKET = (1.7, 4.1, 11.6, 13.95, -0.5, 1.5)
ENGINE = (0.0, 26.4, 0.2, 1.5, 2.3)         # the nozzle: u, mouth row, z, radius, length

# The right wing: its plan (u, row), from the tip round the outer edge, the trailing edge and the root; its top at
# the root and at the outer edge, its underside.
WING = [(8.9, 11.35), (10.15, 11.35), (10.15, 17.6), (7.1, 21.3), (3.0, 21.3), (3.0, 17.3), (3.55, 16.85)]
WING_Z = ((3.0, 1.2), (10.15, 0.7), -0.35)
OUTER_RAIL = [(8.7, 11.55), (10.1, 11.55), (10.1, 17.5), (8.7, 19.0)]
LEADING_RAIL = [(8.7, 11.65), (8.7, 12.9), (4.65, 17.1), (3.75, 17.1), (3.75, 16.7)]
RAIL_LIFT = 0.32
# Its plates: one along the leading rail, the corner behind the slot, the rear.
WING_PLATES = (([(8.5, 13.3), (8.5, 14.75), (6.4, 16.9), (4.9, 16.9)], "hull"),
               ([(8.5, 15.2), (8.5, 16.9), (6.85, 16.9)], "plate"),
               ([(5.4, 17.35), (8.5, 17.35), (8.5, 19.0), (7.2, 20.75), (5.4, 20.75)], "hull"))
# The right engine barrel: u, its axis' height, radius, rows; its nozzle's mouth row.
BARREL = (4.25, 1.0, 0.95, 16.85, 21.2, 22.0)
# The right tail fin: its plan (u, row), its top at its inner and outer edges, its underside; the rail along its
# outer edge.
FIN = [(5.5, 21.2), (6.9, 21.2), (6.0, 25.35), (2.4, 25.35), (2.4, 24.0), (4.2, 22.2)]
FIN_Z = ((2.4, 0.75), (6.4, 1.5), -0.4)
FIN_RAIL = [(6.15, 21.4), (6.82, 21.4), (5.95, 25.2), (5.25, 25.2)]


def materials():
    return {
        "hull": t.pal("stalker_body", 9, 0.5, 0.3),
        "slope": t.pal("stalker_slope", 7, 0.5, 0.34),
        "side": t.pal("stalker_side", 5, 0.4, 0.42),
        "under": t.pal("stalker_under", 3, 0.3, 0.5),
        "plate": t.pal("stalker_plate", 11, 0.55, 0.26),
        "light": t.pal("stalker_light", 13, 0.6, 0.2),
        "dark": t.pal("stalker_dark", 2, 0.2, 0.6),
        "glass": t.pal("stalker_canopy", 6, 0.0, 0.05),
        "shine": t.pal("stalker_shine", 14, 0.0, 0.2, glow=14, strength=0.35),
        "red": t.pal("stalker_red", 116, 0.0, 0.35, glow=118, strength=0.7),
        "nozzle": t.pal("stalker_nozzle", 6, 0.55, 0.35),
        "glow": k.material("stalker_engine", (150, 30, 4), roughness=0.5, emission=(255, 70, 20),
                           emission_strength=1.3),
    }


def shaded(obj, m, top="slope"):
    """A body's faces by where they look. Its top is darker than the plates lying on it: the panel lines."""
    return t.shade_slopes(obj, m[top], m["side"], m["side"], m["under"])


def fuselage(m):
    stations = []
    for row, hw, deck, keel in reversed(FUSELAGE):
        h = deck - keel
        stations.append((Y(row), [(0.0, keel), (0.5 * hw, keel), (hw, keel + 0.3 * h), (hw, keel + 0.62 * h),
                                  (0.6 * hw, deck), (0.0, deck + 0.14)]))
    body = t.chined("fuselage", stations, m["slope"], nose=(Y(NOSE_TIP[0]), NOSE_TIP[1]))
    t.edge(body, 0.12)
    shaded(body, m)
    mk.paint(body, lambda c, n: m["light"] if c.y > Y(NOSE_END) and n.z > 0.7 else
             m["plate"] if c.y > Y(NOSE_END) and n.z > 0.1 else None)
    parts = [body]
    plates = t.armour(body, [(name, rect(-hw, hw, r0, r1), m[mat]) for name, hw, r0, r1, mat in ARMOUR], lift=0.16,
                      sides=m["side"])
    for plate in plates:  # the plates' shoulders a shade darker
        t.shade_slopes(plate, None, m["hull"] if plate.material_slots[0].name.startswith("stalker_plate")
                       else m["slope"], None, None, limits=(0.8, 0.3, -2))
    parts += plates
    hit = t.surface([body])
    parts.append(t.seam("nose_seam", [(-1.6, Y(NOSE_SEAM)), (1.6, Y(NOSE_SEAM))], hit, m["dark"], width=0.5, step=0.3))

    def over(lift):
        return lambda x, y: hit(0.0, y)[0].z + lift

    hw, r0, r1, lift = NOSE_RIDGE
    ridge = t.block("nose_ridge", [(-hw, Y(r1)), (hw, Y(r1)), (hw * 0.45, Y(r0)), (-hw * 0.45, Y(r0))], 0.3, None,
                    m["shine"], top=over(lift))
    parts.append(t.edge(ridge, 0.1))
    hw, r0, r1, lift = SPINE
    spine = t.block("spine", rect(-hw, hw, r0, r1), 1.5, None, m["light"], top=over(lift))
    parts.append(t.edge(spine, 0.14))

    row, radii = CANOPY_RING
    z = hit(0.0, Y(row))[0].z + 0.1
    parts.append(t.blister("canopy_ring", (0, Y(row), z), radii, m["dark"], power=2.8, foot=0.5, segments=24))
    row, radii = CANOPY
    parts.append(t.blister("canopy", (0, Y(row), z + 0.22), radii, m["glass"], power=2.2, foot=0.3))
    u, row, radii = CANOPY_SHINE
    parts.append(t.lamp("canopy_shine", (u, Y(row), z + 0.22 + CANOPY[1][2] * 0.82), radii, m["shine"], 10, 6))

    u, row, z, radius, length = ENGINE
    parts += t.nozzle("engine", u, Y(row), z, radius, length, m["nozzle"], m["dark"], m["glow"], squash=0.85,
                      segments=16)
    return parts


def wing(m):
    (u0, z0), (u1, z1), under = WING_Z
    top = mk.plane((u0, 0, z0), (u1, 0, z1), (u0, 1, z0))
    body = t.block("wing_r", plan(WING), under, None, m["dark"], top=top)
    t.edge(body, 0.12)
    shaded(body, m, "dark")  # dark between its rails and plates: the panel lines and the slot
    parts = [body]
    for name, outline, mat in (("outer_rail_r", OUTER_RAIL, "plate"), ("leading_rail_r", LEADING_RAIL, "light")):
        rail = t.block(name, plan(outline), 0.2, None, m[mat], top=lambda x, y: top(x, y) + RAIL_LIFT)
        parts.append(t.edge(rail, 0.13))
    parts += t.armour(body, [("wing_plate%d_r" % i, plan(p), m[mat]) for i, (p, mat) in enumerate(WING_PLATES)],
                      lift=0.15, sides=m["side"], floor=0.2)
    return parts


def fittings(m):
    """The right side's: the red lamp on its socket at the neck, the engine barrel, the tail fin."""
    u0, u1, r0, r1, z0, z1 = SOCKET
    socket = t.edge(t.block("socket_r", rect(u0, u1, r0, r1), z0, z1, m["dark"]), 0.16)
    u, row, radii = LAMP
    parts = [socket, t.blister("lamp_r", (u, Y(row), z1 - 0.05), radii, m["red"], plan=2.6, power=2.4, foot=0.2,
                               segments=14)]

    u, z, radius, r0, r1, mouth = BARREL
    profile = [(Y(r1 + 0.1), radius * 0.86), (Y(r1 - 0.3), radius), (Y(r0 + 0.55), radius),
               (Y(r0 + 0.2), radius * 0.92), (Y(r0), radius * 0.7)]
    barrel = t.turned("barrel_r", profile, m["plate"], x=u, z=z, segments=16)
    t.shade_slopes(barrel, m["light"], None, m["hull"], m["under"], limits=(0.86, 0.45, -0.3))
    mk.paint(barrel, lambda c, n: m["dark"] if n.y > 0.6 else None)  # the intake
    parts.append(barrel)
    parts += t.nozzle("barrel_nozzle_r", u, Y(mouth), z, radius * 0.86, 1.2, m["nozzle"], m["dark"], segments=14)

    (u0, z0), (u1, z1), under = FIN_Z
    top = mk.plane((u0, 0, z0), (u1, 0, z1), (u0, 1, z0))
    fin = t.block("fin_r", plan(FIN), under, None, m["hull"], top=top)
    t.edge(fin, 0.14)
    t.shade_slopes(fin, None, None, m["side"], m["under"], limits=(0.8, 0.4, -0.3))
    rail = t.block("fin_rail_r", plan(FIN_RAIL), 0.3, None, m["plate"], top=lambda x, y: top(x, y) + 0.22)
    parts += [fin, t.edge(rail, 0.1)]
    return parts


def build():
    k.reset()
    m = materials()
    parts = fuselage(m)
    right = wing(m) + fittings(m)
    parts += right + t.mirror(right)
    t.finish("stalker", parts, 195, shift=-0.5)


if __name__ == "__main__":
    build()
