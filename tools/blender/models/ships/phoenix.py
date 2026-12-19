"""Gencore Phoenix and Gencore Maelstrom (ships 3 and 4; sprite 157 of the ships sheet, 24 x 28 pixels, its banking
frames 153-161).

As the sprite draws it (columns and rows of its cell; symmetric about the line between columns 11 and 12, x 0): a
dark grey rocket (ramp 0) between two blades. The fuselage widens in steps: a pointed nose cone (rows 1-5, columns
10-13), the cockpit section (rows 6-8, columns 9-14: a dark line across it at row 6, the canopy's glint at row 7, its
dark glass in rows 8-9), the main body (rows 9-16, columns 8-15): a lit hump across it (rows 10-12, brightest in the
middle), a dark line (row 13), then darker plates with a thin light ridge down the middle (column 11 of rows 14-17);
the rear narrows again (rows 17-22, columns 9-14) and carries two engine humps side by side (columns 9-10 and 13-14
of rows 17-19) with a dark trench between them; a nozzle at the tail (rows 23-24, columns 11-12). At each side, clear
of the fuselage, a long blade (columns 1-5 and 18-22, rows 9-24): pointed at the front, its inner edge straight and
the brightest line of the ship, its outer edge stepping out towards the rear (one pixel wide at rows 10-11, two at
12-13, three from row 14), pointed again at the tail (row 23); a bar joins each blade to the fuselage at rows 20-21,
light along its front.

Built (2026-12-19, the critic's finding: a smooth bowling-pin body with two plain banana-shaped pods, where the
sprite is an angular plated craft) from hard-edged parts, bevelled, as the polished enemies are (the helpers are
talon.py's): the fuselage one body lofted through eight-cornered cross-sections, stepping out and in where the
sprite's outline does; the blades lofted through six-cornered sections, high along their inner edge and falling
outwards, their outer edge in the sprite's steps; the bars wedges falling to the rear. Armour plates stand a little
proud of them (on the fuselage: the cockpit section, the lit hump, the two darker plates behind it, the rear; four
on each blade, one on each bar), the bodies showing between them as dark panel lines; on the hump a lighter block,
behind it the thin ridge, on the rear the two engine humps (half-round, turned). The canopy is a dark glass blister
with a small glint in a light frame; the nozzle a bell, hollow and dark with a faint glow inside, where the game
draws the engines' glow and flame (mainint.c: 12 pixels under the sprite's centre). A light rail runs along each
blade's inner edge. Palette materials of ramp 0 in the sprite's own shades (a shade lighter was too light beside
the sprite on the critic's board): lighter above, darker at the sides and underneath. Every part is closed
underneath (the ship banks and the camera looks 20 degrees off straight down). Its outline runs through the middle
of the sprite's dark outline pixels.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen (the nose), +Z towards the camera; origin
at the sprite's centre (pixel 12, 14): x = column edge - 12, Y(row edge) = 14 - row. The game centres the model in
height.

Options after "--": --out <file.glb> (default assets/models/ships/phoenix.glb), --check <sheets dir> (the top view's
coverage against the sprite's pixels), --preview <prefix>, --stats 1 (the parts' triangles).

5756 triangles, 11 materials (the game takes at most 15 a model). Earlier: a slim lofted fuselage with an ellipsoid
canopy, two lofted nacelles and a slab of wing (5728 triangles).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import talon as t  # noqa: E402
from talon import k, mk  # noqa: E402


def Y(row):
    return 14.0 - row


def rect(x0, x1, row0, row1):
    return [(x0, Y(row1)), (x1, Y(row1)), (x1, Y(row0)), (x0, Y(row0))]


# The fuselage by row: half-width, the deck's height, the keel's. It steps out at rows 6 and 9 and in at row 17.
FUSELAGE = [(1.3, 0.5, 0.5, -0.3), (3.9, 1.7, 1.25, -0.8), (5.8, 2.5, 1.7, -1.05), (6.2, 3.35, 1.95, -1.15),
            (8.8, 3.55, 2.2, -1.3), (9.2, 4.6, 2.3, -1.35), (16.6, 4.6, 2.3, -1.35), (17.0, 3.75, 2.1, -1.3),
            (22.4, 3.65, 1.9, -1.2), (22.9, 2.7, 1.5, -1.0), (23.6, 2.0, 1.2, -0.8)]
NOSE_TIP = (0.85, 0.1)
# Its armour: (name, x half-width, first row, last row, material).
ARMOUR = (("cockpit_plate", 3.2, 6.45, 8.6, "plate"), ("hump_plate", 4.3, 9.45, 12.75, "plate"),
          ("engine_plate", 4.3, 13.3, 16.4, "hull"), ("rear_plate", 3.45, 17.25, 19.55, "hull"))
NOSE_SEAM = 3.9
HUMP = (-1.75, 1.75, 10.3, 12.55, 2.95)            # the lighter block on the hump: x, rows, its top
RIDGE = (-0.42, 0.42, 13.5, 17.6, 2.75, 3.05)      # the thin ridge: x, rows, its top in front and behind
LOBES = (1.85, 17.3, 20.3, 1.38, 1.55)             # the engine humps: |x|, rows, radius, the axis' height
CANOPY = (8.45, (1.5, 1.3, 0.72))                  # its middle row, its radii and height
CANOPY_FRAME = (8.4, (2.05, 1.85, 0.4))
CANOPY_SHINE = (-0.5, 7.85, (0.45, 0.28, 0.12))
NOZZLE = (0.0, 25.2, 0.15, 1.5, 2.3)               # x, mouth row, z, radius, length

# The right blade by row: its inner and outer edges (x), its height along the inner edge and at the outer one, how
# deep it reaches under.
BLADE = [(9.2, 6.9, 8.0, 0.9, 0.5, -0.3), (10.2, 6.45, 8.6, 1.6, 1.0, -0.7), (11.8, 6.45, 8.6, 1.9, 1.15, -0.85),
         (12.2, 6.45, 9.6, 1.95, 0.95, -0.9), (13.8, 6.45, 9.6, 2.05, 0.95, -0.9),
         (14.2, 6.45, 10.6, 2.1, 0.75, -0.9), (21.6, 6.45, 10.6, 2.2, 0.8, -0.9), (22.5, 6.45, 9.7, 1.9, 0.8, -0.8),
         (23.5, 6.8, 8.6, 1.3, 0.6, -0.5), (24.3, 7.1, 8.0, 0.7, 0.4, -0.2)]
BLADE_PLATES = ((7.45, 8.3, 10.4, 11.7), (7.45, 9.3, 12.35, 13.7), (7.45, 10.3, 14.4, 17.65), (7.45, 10.3, 18.05, 21.4))
BLADE_RAIL = (6.4, 7.1, 10.6, 22.3)                # the light rail along its inner edge: x, rows
# The right bar from the fuselage to the blade: x, rows, its top in front and behind, its underside.
BAR = (3.2, 7.0, 19.6, 22.3, 1.5, 0.85, -0.5)


def materials():
    return {
        "hull": t.pal("phoenix_body", 7, 0.45, 0.32),
        "slope": t.pal("phoenix_slope", 5, 0.45, 0.36),
        "side": t.pal("phoenix_side", 4, 0.4, 0.42),
        "under": t.pal("phoenix_under", 3, 0.3, 0.5),
        "plate": t.pal("phoenix_plate", 9, 0.5, 0.28),
        "light": t.pal("phoenix_light", 11, 0.5, 0.24),
        "dark": t.pal("phoenix_dark", 2, 0.2, 0.6),
        "glass": t.pal("phoenix_canopy", 1, 0.0, 0.05),
        "shine": t.pal("phoenix_shine", 13, 0.0, 0.2, glow=13, strength=0.35),
        "nozzle": t.pal("phoenix_nozzle", 4, 0.55, 0.35),
        "glow": k.material("phoenix_exhaust", (255, 170, 70), roughness=0.4, emission=(255, 140, 40),
                           emission_strength=1.4),
    }


def shaded(obj, m, top="slope"):
    """A body's faces by where they look. Its top is a shade darker than the plates lying on it: the panel lines."""
    return t.shade_slopes(obj, m[top], m["side"], m["side"], m["under"])


def fuselage(m):
    stations = []
    for row, hw, deck, keel in reversed(FUSELAGE):
        h = deck - keel
        stations.append((Y(row), [(0.0, keel), (0.5 * hw, keel), (hw, keel + 0.3 * h), (hw, keel + 0.62 * h),
                                  (0.6 * hw, deck), (0.0, deck + 0.12)]))
    body = t.chined("fuselage", stations, m["slope"], nose=(Y(NOSE_TIP[0]), NOSE_TIP[1]))
    t.edge(body, 0.12)
    shaded(body, m)
    # The nose cone in the plates' grey: it is one piece.
    mk.paint(body, lambda c, n: m["plate"] if c.y > Y(5.9) and n.z > 0.75 else
             m["hull"] if c.y > Y(5.9) and n.z > 0.2 else None)
    parts = [body]
    panels = [(name, rect(-hw, hw, r0, r1), m[mat]) for name, hw, r0, r1, mat in ARMOUR]
    parts += t.armour(body, panels, lift=0.16, sides=m["side"])
    for plate in parts[1:]:  # the plates' shoulders a shade darker, as the body's
        if plate.name in ("engine_plate", "rear_plate"):
            t.shade_slopes(plate, None, m["slope"], None, None, limits=(0.8, 0.3, -2))
        else:
            t.shade_slopes(plate, None, m["hull"], None, None, limits=(0.8, 0.3, -2))
    hit = t.surface([body])
    w = 1.6
    parts.append(t.seam("nose_seam", [(-w, Y(NOSE_SEAM)), (w, Y(NOSE_SEAM))], hit, m["dark"], width=0.5, step=0.3))

    x0, x1, r0, r1, top = HUMP
    parts.append(t.edge(t.block("hump", rect(x0, x1, r0, r1), 2.0, top, m["light"]), 0.22))
    x0, x1, r0, r1, z0, z1 = RIDGE
    ridge = t.block("ridge", rect(x0, x1, r0, r1), 2.0, None, m["light"],
                    top=mk.plane((0, Y(r0), z0), (1, Y(r0), z0), (0, Y(r1), z1)))
    parts.append(t.edge(ridge, 0.12))
    x, r0, r1, radius, z = LOBES
    for side in (-1, 1):
        profile = [(Y(r1), radius * 0.45), (Y(r1 - 0.35), radius * 0.86), (Y(r1 - 0.9), radius),
                   (Y(r0 + 0.9), radius), (Y(r0 + 0.3), radius * 0.8), (Y(r0), radius * 0.35)]
        lobe = t.turned("lobe_r" if side > 0 else "lobe_l", profile, m["plate"], x=side * x, z=z, squash=0.92)
        parts.append(t.shade_slopes(lobe, None, m["hull"], m["side"], m["under"], limits=(0.7, 0.2, -0.3)))

    row, radii = CANOPY_FRAME
    z = hit(0.0, Y(row))[0].z
    parts.append(t.blister("canopy_frame", (0, Y(row), z - 0.05), radii, m["light"], plan=2.6, power=2.6, foot=0.5))
    row, radii = CANOPY
    parts.append(t.blister("canopy", (0, Y(row), z + 0.05), radii, m["glass"], plan=2.4, power=2.2, foot=0.4))
    x, row, radii = CANOPY_SHINE
    parts.append(t.lamp("canopy_shine", (x, Y(row), z + 0.05 + CANOPY[1][2] * 0.84), radii, m["shine"], 10, 6))

    x, row, z, radius, length = NOZZLE
    parts += t.nozzle("nozzle", x, Y(row), z, radius, length, m["nozzle"], m["dark"], m["glow"], squash=0.9,
                      segments=16)
    return parts


def blade(m):
    rings = []
    for row, xi, xo, zi, zo, under in reversed(BLADE):
        y = Y(row)
        corners = ((xi, y, under * 0.4), (xi + 0.35, y, under), (xo - 0.5, y, under), (xo, y, under * 0.25),
                   (xo, y, zo), (xi + 0.4, y, zi), (xi, y, zi - 0.45))
        rings.append([t.Vector(p) for p in corners])
    body = t.edge(k.loft("blade_r", rings, m["slope"]), 0.12)
    shaded(body, m)
    parts = [body]
    panels = [("blade_plate%d_r" % i, rect(x0, x1, r0, r1), m["hull"])
              for i, (x0, x1, r0, r1) in enumerate(BLADE_PLATES)]
    parts += t.armour(body, panels, lift=0.15, sides=m["side"], floor=0.0)
    x0, x1, r0, r1 = BLADE_RAIL
    top = t.Curve([(Y(row), zi) for row, xi, xo, zi, zo, under in BLADE])
    rail = t.block("blade_rail_r", [(x0, Y(r1)), (x1, Y(r1)), (x1, Y(16.0)), (x1, Y(r0)), (x0, Y(r0)), (x0, Y(16.0))],
                   0.6, None, m["light"], top=lambda x, y: top(y) + 0.24)
    parts.append(t.edge(rail, 0.14))
    return parts


def bar(m):
    x0, x1, r0, r1, z0, z1, under = BAR
    obj = t.block("bar_r", rect(x0, x1, r0, r1), under, None, m["slope"],
                  top=mk.plane((0, Y(r0), z0), (1, Y(r0), z0), (0, Y(r1), z1)))
    t.edge(obj, 0.14)
    shaded(obj, m)
    return [obj] + t.armour(obj, [("bar_plate_r", rect(4.75, 6.3, r0 + 0.3, r1 - 0.3), m["plate"])], lift=0.13,
                            sides=m["side"], floor=0.0)


def build():
    k.reset()
    m = materials()
    parts = fuselage(m)
    right = blade(m) + bar(m)
    parts += right + t.mirror(right)
    t.finish("phoenix", parts, 157)


if __name__ == "__main__":
    build()
