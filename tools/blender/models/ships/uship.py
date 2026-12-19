"""U-Ship (ship 10; sprite 271 of the ships sheet, 15 x 19 pixels in its 24 x 28 cell: columns 4-18, rows 7-25,
symmetric about column 11's middle, x -0.5).

As the sprite draws it: a cabin hung between two long rods, a chain in a loop behind it. The rods (columns 5 and 17
of rows 8-19, one lit pixel wide in a dark outline) are light grey in three lengths: a long one (rows 8-12, palette
0x09) ending in a bright collar (row 13: 0x0b, 0x0c) over a dark joint (row 14), a shorter one (rows 15-17: 0x0a,
0x0b) ending in a bright collar (row 18: 0x0c) over a dark joint (row 19), and a tan end (rows 20-21) where the
chain hangs. A short grey strut (row 16, columns 6-7 and 15-16) joins each rod to the cabin: a tan box (columns 9-13
of rows 13-19) whose front (rows 13-15) is dark brown glass and whose roof is ribbed lengthwise: a bright rib
(column 10: 0x1c, 0x1d), mid ones (columns 9, 11 and 13) and a dark groove (column 12: 0xa2, 0xa3). The chain: tan
links, light and dark by turns (row 24: 0x1a 0x19 0x1c 0x15 0x1c 0x19 0x18), from the left rod's end down and in
(rows 22-23), along row 24 and up to the right rod's end.

Rebuilt 2026-12-19 after the critic's findings (models_1020: "uship: two plain rods, a rounded tan barrel and a thin
smooth arc" where the sprite's "cabin is a ribbed box on a chain loop", and its colours: "the two rods glossy near-
black with a white streak where the sprite's are light grey, in three segments"; the model before, of 2026-10, had
arms of palette 0x03 with a light stripe, a lofted bullet and a flat arc). Now: the rods turned in one piece each
with their collars, joints, a muzzle ring and a bore at the front, light grey (a shade above the sprite's, which the
game's light reads darker) and as thick as the sprite's lit pixel and half its outline, the joints dark, the ends
tan; the cabin a hard-edged loft whose roof is five ribs with grooves between them (the ribs' tops light tan, the
grooves' flanks brown, so that the sun shades them as the sprite's columns; dark brown grooves read as a cage's
bars), its front a glass wedge sloping down to the nose in a tan frame, its sides panelled, a dark skid plate under
it (the sprite's outline); the struts bevelled bars; the chain eleven links, lying and standing by turns, light and
dark tan by turns. No lights: the sprite has none. Thirteen materials (the game's loader takes 15 a model): the
muzzle rings are the struts' grey, the light links the ribs' tan. The game's own engine glow and flame come behind
the middle of the cell's lower edge, under the chain.

Coordinates: plating_kit's (pixel edges; origin at the cell's centre).
"""
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plating_kit as pk  # noqa: E402
from plating_kit import P, X, Y, k, mk  # noqa: E402

CX = -0.5       # the sprite's middle line
ROD_X = 6.0     # the rods' distance from it
ROD_Z = 1.2
# A rod from its tan end up to its muzzle: (row, radius, what it is there).
ROD = [(21.6, 0.6, "end"), (21.4, 1.0, "end"), (20.1, 1.0, "end"), (20.05, 0.62, "joint"), (19.1, 0.62, "joint"),
       (19.05, 1.18, "collar"), (18.1, 1.18, "collar"), (18.05, 0.92, "rod"), (15.1, 0.92, "rod"),
       (15.05, 0.62, "joint"), (14.1, 0.62, "joint"), (14.05, 1.18, "collar"), (13.1, 1.18, "collar"),
       (13.05, 0.92, "rod"), (8.3, 0.92, "rod"), (8.25, 1.08, "strut"), (7.4, 1.08, "strut"), (7.35, 0.68, "bore"),
       (8.4, 0.62, "bore")]


def rod(m):
    rings = [k.ring(Y(r), radius, radius, 14, z=ROD_Z, x=CX - ROD_X) for r, radius, _ in ROD]
    obj = k.loft("rod", rings, m["rod"], start_point=(CX - ROD_X, Y(21.75), ROD_Z),
                 end_point=(CX - ROD_X, Y(8.4), ROD_Z))
    k.smooth(obj, 40)
    spans = [(Y(a[0]), Y(b[0]), a[2]) for a, b in zip(ROD, ROD[1:])]

    def pick(c, n):
        if c.y > Y(7.5) or (c.y > Y(8.45) and math.hypot(c.x - CX + ROD_X, c.z - ROD_Z) < 0.7):
            return m["bore"]
        for y0, y1, what in spans:
            if min(y0, y1) - 1e-3 <= c.y <= max(y0, y1) + 1e-3:
                return m[what]
        return None
    mk.paint(obj, pick)
    return obj


def link(name, centre, along, upright, mat, half_len=0.98, half_wid=0.58, tube=0.25, segments=12, sides=6):
    """A chain link: an oval ring about centre, its long axis `along` (in plan), lying flat or standing upright."""
    along = Vector((along[0], along[1], 0.0)).normalized()
    across = Vector((0, 0, 1)) if upright else Vector((-along.y, along.x, 0.0))
    normal = along.cross(across).normalized()
    verts, faces = [], []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        c = Vector(centre) + along * (half_len * math.cos(a)) + across * (half_wid * math.sin(a))
        out = (along * (half_wid * math.cos(a)) + across * (half_len * math.sin(a))).normalized()
        for j in range(sides):
            b = 2 * math.pi * j / sides
            verts.append(c + (out * math.cos(b) + normal * math.sin(b)) * tube)
    for i in range(segments):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            c, d = ((i + 1) % segments) * sides + (j + 1) % sides, ((i + 1) % segments) * sides + j
            faces.append((a, b, c, d))
    obj = k.mesh_object(name, verts, faces, mat)
    k.recalc_normals(obj)
    return k.smooth(obj, 60)


def chain(m):
    path = [(CX - ROD_X, Y(21.3)), (X(8.2), Y(24.5)), (X(14.8), Y(24.5)), (CX + ROD_X, Y(21.3))]
    path = mk.chaikin(path, 2, closed=False)
    lengths = [math.dist(a, b) for a, b in zip(path, path[1:])]
    total = sum(lengths)
    count = 11
    out = []
    for i in range(count):
        target = total * (i + 0.5) / count
        j = 0
        while j < len(lengths) - 1 and target > lengths[j]:
            target -= lengths[j]
            j += 1
        a, b = path[j], path[j + 1]
        t = target / lengths[j]
        centre = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ROD_Z)
        out.append(link("link%d" % i, centre, (b[0] - a[0], b[1] - a[1]), i % 2 == 1,
                        m["rib"] if i % 2 == 0 else m["chain_dark"]))
    return out


def build():
    k.reset()
    m = {
        "rod": pk.pal("uship_rod", 0x0b, 0.45, 0.32),
        "collar": pk.pal("uship_collar", 0x0d, 0.5, 0.3),
        "joint": pk.pal("uship_joint", 0x04, 0.3, 0.5),
        "bore": pk.pal("uship_bore", 0x01, 0.2, 0.6),
        "end": pk.pal("uship_end", 0x1b, 0.3, 0.4),
        "strut": pk.pal("uship_strut", 0x08, 0.45, 0.35),
        "rib": pk.pal("uship_rib", 0x1c, 0.25, 0.4),
        "groove": pk.pal("uship_groove", 0x18, 0.2, 0.5),
        "tan": pk.pal("uship_tan", 0x19, 0.3, 0.4),
        "tan_dark": pk.pal("uship_tan_dark", 0x16, 0.3, 0.45),
        "under": pk.pal("uship_under", 0x12, 0.2, 0.5),
        "glass": pk.pal("uship_glass", 0xa2, 0.2, 0.08),
        "chain_dark": pk.pal("uship_chain_dark", 0x17, 0.4, 0.4),
    }
    parts = []

    # The rods and their struts.
    side = [rod(m)]
    strut = pk.plate("strut", P([(5.9, 16.0), (5.9, 17.0), (9.2, 17.0), (9.2, 16.0)]), 0.7, 1.7, m["strut"])
    pk.edge(strut, 0.15)
    pk.paint_slopes(strut, m["strut"], m["strut"], m["joint"], m["joint"])
    side.append(strut)
    parts += side + pk.mirror(side, CX)

    # The cabin: a box whose roof is five ribs, the right half's corners from the keel up to the middle rib.
    section = [(1.6, -0.5), (2.5, 0.2), (2.5, 2.25), (2.25, 2.8), (1.66, 2.8), (1.5, 2.55), (1.34, 2.8), (0.66, 2.8),
               (0.5, 2.55), (0.34, 2.8)]
    stations = [(Y(20.0), section), (Y(15.5), section)]
    cabin = pk.hull("cabin", stations, m["tan"], x=CX)
    pk.edge(cabin, 0.07, angle=25.0)
    pk.paint_slopes(cabin, m["rib"], m["groove"], m["tan_dark"], m["under"])
    mk.paint(cabin, lambda c, n: m["tan_dark"] if abs(n.y) > 0.7 else None)  # its ends
    parts.append(cabin)
    # Panels on its sides.
    for i, (r0, r1) in enumerate(((15.9, 17.6), (17.9, 19.6))):
        panel = mk.box("side_panel%d" % i, CX - 2.62, CX + 2.62, Y(r1), Y(r0), 0.55, 1.95, m["tan"])
        pk.edge(panel, 0.06)
        parts.append(panel)
    # Its front: a glass wedge sloping down to the nose, on a tan sill.
    plan = P([(9.0, 15.55), (9.0, 14.2), (10.2, 13.0), (12.8, 13.0), (14.0, 14.2), (14.0, 15.55)])
    top = mk.plane((X(9.0), Y(15.55), 2.7), (X(14.0), Y(15.55), 2.7), (X(11.5), Y(13.0), 1.25))
    front = pk.plate("windscreen", plan, -0.5, 0, m["tan_dark"], top)
    pk.edge(front, 0.12)
    pk.paint_slopes(front, m["glass"], m["glass"], m["tan_dark"], m["under"], limits=(0.75, 0.6, -0.3))
    mk.paint(front, lambda c, n: m["tan"] if c.z < 0.9 and n.z > -0.3 else None)  # the sill under the glass
    parts.append(front)
    hit = pk.surface([cabin, front])
    parts.append(pk.seam("windscreen_frame", [(CX - 2.5, Y(15.45)), (CX + 2.5, Y(15.45))], hit, m["tan"], half=0.16,
                         lift=0.1))
    parts.append(pk.seam("windscreen_post", [(CX, Y(15.4)), (CX, Y(13.15))], hit, m["tan"], half=0.13, lift=0.08))
    # The skid plate under it: the sprite's dark outline round the cabin.
    skid = pk.plate("skid", P([(8.45, 20.45), (8.45, 14.0), (10.0, 12.45), (13.0, 12.45), (14.55, 14.0),
                               (14.55, 20.45)]), -0.75, 0.25, m["under"])
    pk.edge(skid, 0.25, segments=1)
    parts.append(skid)

    parts += chain(m)
    pk.finish("uship", parts, "ships", 271)


build()
