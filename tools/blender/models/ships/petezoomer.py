"""PeteZoomer (ship 17; sprite 119 of the Tyrian 2000 ships sheet): a joke ship, a golden tankard flying mouth first.

As the sprite draws it: a tin lying along the flight path (columns 6-19 of rows 1-26, its axis under column 13's left
edge, x 1.0): golden yellow down its middle, orange towards its sides, the outermost column red (a round tin's
shading), a grey metal rim at each end (row 1 light, row 26 darker). Two seams run round it (row 9, a shade darker;
row 14, darker still, dark at its ends) and part it in three: the upper drum (rows 2-8) with two small grey windows
near its rim (columns 8 and 17 of rows 3-4), a brighter band (rows 10-13), and the long lower drum (rows 15-25).
On its left a grey handle in a chequer of two greys (columns 1-3 of rows 12-19: out from the tin at rows 12-13, down
column 1-2, back in under the left tube), held to the tin by a steel-blue clamp (columns 4-5 of rows 11-13) with a
pink stud beside it. A yellow tube lies along each lower side (columns 3-5 and 20-22 of rows 15-23), a blue thruster
at its end (row 24).

Rebuilt 2026-12-19 after the critic's finding (models_1020: "petezoomer: a plain yellow tin with two plain yellow
tubes ... petezoomer's tin has seams, windows and rivets"; the model before, of 2026-10, was one smooth lathed mug
of a single yellow with a foam blob, a glass handle and two plain cans). It stays the joke it is, a tankard and not
a plated craft, with the sprite's fittings: the tin turned in three drums with bevelled ends, the two seams grooves
between them, a crimped grey rim at each end (the mouth's a lid set in, with a ring of rivets' studs); its faces
painted round as the sprite shades them (a pale stripe along the top, yellow, orange, red flanks, dark red
underneath: closed all round, for the ship banks), the band between the seams a shade brighter; the two windows
panes in grey frames let into the upper drum, rivets round the drums' ends; the handle a bent bar in the sprite's
chequer of two greys on a steel-blue clamp, the pink stud on the clamp; the tubes turned with a pointed cap, two
grey straps that hold them to the tin, and a nozzle with a blue glowing collar (emission 1.4: above about 1.5 the
game's bloom burns it white). The game's own engine glow comes behind the tin's lower rim.

Coordinates: plating_kit's (pixel edges; origin at the cell's centre).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plating_kit as pk  # noqa: E402
from plating_kit import Y, k, mk  # noqa: E402

CX = 1.0        # the tin's axis
RADIUS = 7.1
SQUASH = 0.62   # the tin's height over its width (flattened a little: the ship is seen from above)
TUBE = 8.5      # the tubes' axes, either side of the tin's


def drums(m):
    """The tin: three drums, two seams and the rims, turned about its axis (rows, radius)."""
    r = RADIUS
    profile = [(26.3, 0.0), (26.3, r - 0.9), (26.85, r - 0.6), (26.85, r + 0.05), (26.65, r + 0.25), (26.1, r + 0.25),
               (25.9, r + 0.02), (25.85, r - 0.18), (25.6, r), (15.05, r), (14.85, r - 0.2), (14.8, r - 0.5),
               (14.2, r - 0.5), (14.15, r - 0.2), (13.95, r + 0.05), (10.05, r + 0.05), (9.85, r - 0.2),
               (9.8, r - 0.5), (9.2, r - 0.5), (9.15, r - 0.2), (8.95, r), (2.4, r), (2.2, r - 0.18), (2.15, r + 0.02),
               (1.95, r + 0.25), (1.35, r + 0.25), (1.15, r + 0.05), (1.15, r - 0.6), (1.75, r - 0.9), (1.75, 0.0)]
    tin = pk.turned("tin", [(Y(row), radius) for row, radius in profile], m["tin"], x=CX, squash=SQUASH, segments=32)

    def pick(c, n):
        row = 14.0 - c.y
        out = math.hypot(c.x - CX, c.z / SQUASH)
        if row < 2.17 or row > 25.88:  # the rims and the ends
            if out < r - 0.65:
                return m["rim_dark"]
            return m["rim"] if n.z > 0.25 and (row < 14 or abs(n.y) < 0.6) else m["rim_dark"]
        groove = out < r - 0.3 and (9.1 < row < 9.9 or 14.1 < row < 14.9)
        if groove:
            dark = row > 12
            return (m["side"] if dark else m["slope"]) if n.z > 0.45 else m["under"]
        band = 9.8 < row < 14.2
        if n.z > 0.985 and not band:
            return m["shine"]
        if n.z > 0.8:
            return m["band"] if band else m["tin"]
        if n.z > 0.55:
            return m["tin"] if band else m["slope"]
        if n.z > 0.1:
            return m["side"]
        return m["under"]
    mk.paint(tin, pick)
    return tin


def on_tin(x, row, lift=0.0):
    """The point of the tin's upper surface over (x, row)."""
    u = (x - CX) / (RADIUS + lift)
    return (x, Y(row), (RADIUS + lift) * SQUASH * math.sqrt(max(0.0, 1.0 - u * u)))


def rivets(m):
    """Studs round the drums' ends and on the mouth's lid."""
    out = []
    for i, row in enumerate((2.9, 8.5, 15.5, 25.1)):
        for j, a in enumerate((-56, -28, 0, 28, 56)):
            if row == 2.9 and abs(a) == 28:  # (the windows stand there)
                continue
            x = CX + RADIUS * math.sin(math.radians(a))
            out.append(pk.lamp("rivet%d_%d" % (i, j), on_tin(x, row), (0.32, 0.32, 0.22), m["rim"], 6, 3))
    for j in range(8):
        a = math.radians(22.5 + 45 * j)
        out.append(pk.lamp("lid_rivet%d" % j, (CX + 5.0 * math.cos(a), Y(1.75), 5.0 * SQUASH * math.sin(a)),
                           (0.3, 0.2, 0.3), m["rim"], 6, 3))
    return out


def handle(m):
    """The handle on the left: a bent bar in a chequer of two greys, on its steel-blue clamp."""
    path = [(-6.4, Y(12.6), 0.2), (-8.6, Y(12.5), 0.3), (-9.9, Y(12.75), 0.3), (-10.6, Y(13.6), 0.3),
            (-10.75, Y(15.0), 0.3), (-10.75, Y(17.4), 0.2), (-10.5, Y(18.8), 0.0), (-9.6, Y(19.8), -0.3),
            (-8.0, Y(20.3), -0.6)]
    radii = [0.95, 1.0, 1.0, 1.0, 0.95, 0.9, 0.8, 0.7, 0.6]
    fine, fine_radii = [], []
    for i in range(len(path) - 1):  # short rings, for the chequer
        count = max(1, int(math.ceil(math.dist(path[i], path[i + 1]) / 0.5)))
        for j in range(count):
            t = j / count
            fine.append(tuple(a + (b - a) * t for a, b in zip(path[i], path[i + 1])))
            fine_radii.append(radii[i] + (radii[i + 1] - radii[i]) * t)
    fine.append(path[-1])
    fine_radii.append(radii[-1])
    bar = pk.rod("handle", fine, 1.0, m["rim"], segments=8, radii=fine_radii)
    mk.paint(bar, lambda c, n: m["grip"] if (math.floor(c.x + 0.25) + math.floor(c.y)) % 2 else None)
    clamp = pk.plate("clamp", [(-8.3, Y(13.7)), (-5.2, Y(13.7)), (-5.2, Y(10.9)), (-8.3, Y(10.9))], -1.0, 1.25,
                     m["clamp"])
    pk.edge(clamp, 0.22, segments=1)
    stud = pk.lamp("stud", (-8.1, Y(13.45), 1.3), (0.5, 0.5, 0.35), m["stud"], 8, 4)
    return [bar, clamp, stud]


def tube(m, x, tag):
    """A booster tube along the tin's lower side: pointed cap, two straps, a nozzle with a glowing collar."""
    z = -0.2
    profile = [(25.05, 0.0), (25.05, 1.0), (24.95, 1.3), (24.2, 1.45), (24.15, 1.6), (15.9, 1.6), (15.3, 1.3),
               (14.85, 0.75), (14.7, 0.0)]
    body = pk.turned("tube" + tag, [(Y(row), radius) for row, radius in profile], m["tin"], x=x, z=z, segments=14)

    def pick(c, n):
        row = 14.0 - c.y
        if row > 24.17:
            return m["dark"] if n.y < -0.7 else m["jet"]
        if n.z > 0.75:
            return m["band"]
        if n.z > 0.3:
            return m["tin"]
        return m["side"] if n.z > -0.3 else m["under"]
    mk.paint(body, pick)
    out = [body]
    for i, row in enumerate((17.2, 21.6)):  # the straps
        strap = pk.turned("strap%d%s" % (i, tag), [(Y(row + 0.4), 1.6), (Y(row + 0.3), 1.8), (Y(row - 0.3), 1.8),
                                                    (Y(row - 0.4), 1.6)], m["rim"], x=x, z=z, segments=14)
        mk.paint(strap, lambda c, n: m["rim_dark"] if n.z < 0.3 else None)
        out.append(strap)
    return out


def build():
    k.reset()
    m = {
        "shine": pk.pal("pete_shine", 0x7e, 0.3, 0.3),
        "band": pk.pal("pete_band", 0x7d, 0.45, 0.3),
        "tin": pk.pal("pete_tin", 0x7c, 0.5, 0.3),
        "slope": pk.pal("pete_slope", 0x7a, 0.5, 0.3),
        "side": pk.pal("pete_side", 0x78, 0.45, 0.35),
        "under": pk.pal("pete_under", 0x74, 0.4, 0.45),
        "rim": pk.pal("pete_rim", 0x0c, 0.5, 0.35),
        "rim_dark": pk.pal("pete_rim_dark", 0x07, 0.45, 0.4),
        "grip": pk.pal("pete_grip", 0x09, 0.4, 0.45),
        "glass": pk.pal("pete_window", 0x0e, 0.2, 0.1),
        "clamp": pk.pal("pete_clamp", 0x85, 0.4, 0.35),
        "stud": pk.pal("pete_stud", 0x4e, 0.2, 0.4),
        "jet": pk.pal("pete_jet", 0x9d, 0.1, 0.3, glow=0x9d, strength=1.4),
        "dark": pk.pal("pete_dark", 0x40, 0.2, 0.6),
    }
    parts = []
    tin = drums(m)
    parts.append(tin)

    # The windows: panes in grey frames, let into the upper drum near its rim.
    panels = []
    for sign, tag in ((-1, "l"), (1, "r")):
        x = CX + sign * 4.5
        panels.append(("window_frame_" + tag, [(x - 0.95, Y(5.05)), (x + 0.95, Y(5.05)), (x + 0.95, Y(2.75)),
                                               (x - 0.95, Y(2.75))], m["rim_dark"]))
    parts += pk.armour(tin, panels, lift=0.14, floor=1.0)
    panels = []
    for sign, tag in ((-1, "l"), (1, "r")):
        x = CX + sign * 4.5
        panels.append(("window_" + tag, [(x - 0.6, Y(4.7)), (x + 0.6, Y(4.7)), (x + 0.6, Y(3.1)), (x - 0.6, Y(3.1))],
                       m["glass"]))
    parts += pk.armour(tin, panels, lift=0.24, floor=1.0, bevel=0.0)

    parts += rivets(m)
    parts += handle(m)
    parts += tube(m, CX - TUBE, "_l") + tube(m, CX + TUBE, "_r")

    pk.finish("petezoomer", parts, "ships_t2000", 119)


build()
