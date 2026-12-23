"""The grey block house of the asteroid levels (sheet P sprites 153 and 155 above 191 and 193, 2x2 each: one 48 x 56
picture; ground layer; enemies 313-316 in ASTEROID2, ASTEROID?, ASTCITY and AST. CITY, 1567-1570 in GREY MOON),
polished (2026-10-19; it replaces wave3_w.py's block_house_whole(), a slab with raised plates and the three hatches
always half sunk). models.cfg: model block_house_tl / block_house_tr / block_house_bl / block_house_br ... origin
and their frame models (below); sprite p 153 block_house_tl yaw=0 height=-4, sprite p 155 block_house_tr yaw=0
height=-4, sprite p 191 block_house_bl yaw=0 height=-4, sprite p 193 block_house_br yaw=0 height=-4. The levels
always put the four together (event 12, "4-part enemy": 313 (191) at (x, y), 314 (193) at (x + 24, y), 315 (153) at
(x, y - 28), 316 (155) at (x + 24, y - 28)). None of these sprites is another sprite's pixels mirrored or recoloured
(191's frames 195 and 199 are nearly it).

As the sprites and their 4x upscales draw it (all of it in the grey ramp 0): a block, its roof columns 4-42 of rows
0-42 of the picture (its corners rounded, most at the bottom left), laid with fifteen raised slabs (pixels 09; the
model's are 0a, as the game's light dims them; their top and left edges lit 0a-0e, dark grooves between them: the
slabs of wave3_w_kit.py's HOUSE_PANELS); its front
(rows 43-52) a dark wall ribbed every four columns (columns 12-40); the asteroid floor round it (left of column 4,
below row 52) and its shadow on it (right of column 42) are the map's and the game's, left out. Animated (enemies
313-316 run frames 1 1 1 1 2 2 3 3 2 2 1 ... over and over): three of the slabs are hatches that sink into the roof,
a little in the second frames (157, 159, 195, 197: they darken to 08 in dark rims) and deep in the third (161, 163,
199, 201: 05-06, shadowed along their upper and left edges by the wells' walls): d (columns 12-25 of rows 7-19), f
(38-42 of 11-18) and l (20-32 of 27-34). d spans the two top pieces, l all four: every piece changes.

Built as such a block of armoured concrete: its body lofted from rounded rectangles (the corners' radii as the
sprites round them), its back and sides upright, its front a battered glacis from the roof's edge (row 43) down to
its foot on the floor (row 53), so that the game's slanted camera sees it as the sprites' front wall; ribs down the
glacis where the sprites draw them; the roof's edge rounded (lit along the back and the left in the game's sun); the
slabs raised plates with chamfered edges (painted lit towards the upper left and shaded towards the lower right, as
the sprites draw them), bolted at their corners; slab j, three pixels wide (columns 16-18 of rows 21-42), a conduit
in clamps; a vent on slab b; the hatches plates in wells cut into the roof (dark walls), hinged along their upper
edge, flush with the slabs in the first frame, HATCH_DROP lower in the others and darker as the sprites draw them.
The walls reach SKIRT below the floor (z = 0), so the house stands on the terrain with height=-4 or without it.

Built whole and cut along the sprites' edges into the four pieces (polish_arch.py's cut(): the pieces keep the
whole's shading across the cuts), each moved so its sprite's centre is its origin; one set of pieces per frame:
block_house_tl, _tr, _bl, _br (frames 153, 155, 191, 193), block_house_tl_157, _tr_159, _bl_195, _br_197 and
block_house_tl_161, _tr_163, _bl_199, _br_201 (models.cfg: frame p 157 block_house_tl_157 and so on).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up from the floor (z = 0); the
whole's origin is the corner where the four sprites meet: P(c, r) turns the picture's pixel edges (column c, row r)
into these coordinates (x = c - 24, y = 28 - r).

Replaces wave3_w.py's block house: remove HOUSE, block_house_whole() and its kit.pieced("block_house", ...)
registration; wave3_w_kit.py's house() and its HOUSE_* tables stay (wave3_w_works.py builds the pump, the cargo pod
and the drilling rig on them).

The model critic's finding (2026-12-22, marks 5.0: the roof "flat", the walls "dark", straight and bare): the roof has
levels now (LIFTS: each slab its own height and shade, the higher ones with wider chamfers), its edge is rounded 1.5
pixels wide over a cornice; the vent is a slanted hood, slab g carries a domed cap, slab o a manhole, the conduit is a
round pipe in clamps that bends down over the edge; the side walls are battered (BATTER) and carry half round buttress
pipes, as does the glacis instead of its thin ribs; the greys are less metal, walls and glacis a shade up, the slabs a
shade down (in play the roof was near white and the walls near black). The hatches, their wells and frames are as they
were. The bronze pump, the cargo pod and the drilling rig stand on the same house (body(), wells(), ribs(), slabs()
with a part of the lifts) and were exported again with it, with the wrecks.

The map's ground stays the map's (the user, 2026-12-22): a course of stones along the glacis' foot, put in that day, is
out again. The sprites' rows 48-55 are pixel for pixel the map's tiles 431-434, and a piece of its paving in a model
never matches the tile beside it. The glacis, its ribs and the side walls end at the ground themselves (SKIRT).

2026-12-23, the critic of the views (ASTEROID?: "the raised slab is a smooth light grey block of paving stones in 2D; in
3D a darker machine box with a vent grille, bolts and a pipe"): the bare house is what the sprites draw again, a block
of plain flat stones in one light grey (0x0a) with thin dark joints and light upper and left edges: no vent, cap,
manhole, bolts, hinges, conduit (slab j is a stone as the others) or buttresses down its sides; the hatches sink as
they did; the outer stones reach the roof's edge (PAVING_INSET), as the sprite's do. conduit(), vent() and fittings() and the levelled, bolted roof (slabs() without paving) stay for the pump,
the rig and the cargo pod, whose houses are as they were (materials() without paving: the same greys). The wreck
(polish_block_house_wreck.py) is made from the plain house too.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes of the
whole and of each piece against the house's pixels in enemy_P.png), --preview <prefix> (the whole's and each piece's
top and 3/4 views), --only <model,...> (pieces by model name), --frames 1,2,3.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402
from polish_arch import cut  # noqa: E402  (polish_machine_kit.cut without its material indices shifted twice)

# The pieces: (name, its sprite in each frame, the box it covers in the whole's coordinates (x0, x1, y0, y1)).
PIECES = [("block_house_tl", (153, 157, 161), (-24.0, 0.0, 0.0, 28.0)),
          ("block_house_tr", (155, 159, 163), (0.0, 24.0, 0.0, 28.0)),
          ("block_house_bl", (191, 195, 199), (-24.0, 0.0, -28.0, 0.0)),
          ("block_house_br", (193, 197, 201), (0.0, 24.0, -28.0, 0.0))]
SPRITE_AT = {"tl": (0, 0), "tr": (24, 0), "bl": (0, 28), "br": (24, 28)}  # top left corners in the picture
# The frames: how far the hatches are sunk below the slabs, their shade.
FRAMES = [(0.0, 0x0a), (1.0, 0x09), (2.7, 0x07)]


def P(c, r):
    """A pixel edge of the 48 x 56 picture (column c, row r) in the whole's coordinates."""
    return (c - 24.0, 28.0 - r)


X0, X1 = P(4, 0)[0], P(43, 0)[0]       # the house's sides
Y_BACK = P(0, 0.05)[1]                 # its back (just inside the top pieces' edge)
Y_FRONT = P(0, 43)[1]                  # the roof's front edge
Y_FOOT = P(0, 53)[1]                   # the glacis' foot
RADII = (5.0, 4.0, 2.4, 2.0)           # the corners' radii: bottom left, bottom right, top right, top left
H = 10.0                               # the roof
EDGE = 1.5                             # the roof's rounded edge: its width and drop
LIP, LIP_H = 0.45, 0.9                 # the cornice under it: how far it stands out of the walls, its height
BATTER = 1.7                           # how far the side walls' foot stands out of the roof's edge
SKIRT = -4.0                           # how far the walls reach below the floor
PANEL_H, PANEL_CHAMFER = 0.62, 0.3     # the slabs: how far they stand above the roof, their chamfer
PAVING_INSET = 0.15                    # the bare house's outer stones reach this near the roof's edge
# How much higher the slabs stand than that, each its own (the roof's levels; all of it on the bare house, a part of it
# where another machine stands on the roof: slabs()).
LIFTS = {"a": 0.5, "b": 1.5, "c": 0.0, "d": 0.0, "e": 0.0, "f": 0.0, "g": 1.9, "h": 0.6, "i": 1.3, "k": 0.0, "l": 0.0,
         "m": 0.9, "n": 0.2, "o": 0.4}
SHADES = {"c": "conduit", "g": "roof", "h": "conduit", "k": "conduit", "e": "shade", "n": "conduit", "i": "roof"}
# The slabs (pixel columns and rows, inclusive), as the sprites lay them; hatches are marked.
PANELS = [
    ("a", 4, 25, 0, 5), ("b", 27, 42, 0, 9), ("c", 4, 10, 7, 19), ("d", 12, 25, 7, 19, "hatch"),
    ("e", 27, 36, 11, 14), ("f", 38, 42, 11, 18, "hatch"), ("g", 27, 36, 16, 25), ("h", 38, 42, 20, 25),
    ("i", 4, 14, 21, 29), ("k", 20, 25, 21, 25), ("l", 20, 32, 27, 34, "hatch"), ("m", 34, 42, 27, 42),
    ("n", 20, 32, 36, 42), ("o", 4, 14, 31, 42),
]
CONDUIT = (16, 18, 21, 42)             # slab j: the conduit (columns, rows)
WELL_DEPTH = 3.6                       # the hatches' wells below the roof
WELL_GAP = 0.18                        # the gap round a hatch in its well
RIB_COLUMNS = (12, 16, 20, 24, 28, 32, 36)  # the ribs down the glacis (their pixel columns)
RIB_R = 0.95                           # they are half round pipes, this thick (their radius)
SIDE_RIBS = (3.6, 9.4, 15.2, 21.0, 26.8, 32.6)   # the buttresses down both sides (their rows)
VENT = ("b", 4)                        # the vent: a slanted hood on slab b, with this many slats
MAST, COVER = "g", "o"                 # the slabs with the round lamp-like cap and the manhole


def materials(hatch_shade, paving=False):
    """The house's greys; paving: the bare house's (since 2026-12-23), plain stone, no metal, the slabs one light grey."""
    def mat(name, index, metallic=0.15, roughness=0.6):
        return k.material(name, palette=index, metallic=0.0 if paving else metallic,
                          roughness=max(roughness, 0.7) if paving else roughness)
    if paving:
        return {
            "roof": mat("house_roof", 0x0a), "lit": mat("house_lit", 0x0d), "shade": mat("house_shade", 0x07),
            "groove": mat("house_groove", 0x05), "slab": mat("house_slab", 0x0a), "wall": mat("house_wall", 0x07),
            "glacis": mat("house_glacis", 0x04), "well": mat("house_well", 0x02),
            "hatch": mat(f"house_hatch_{hatch_shade:x}", hatch_shade), "seam": mat("house_seam", 0x03),
        }
    return {
        "roof": mat("house_roof", 0x0a),
        "lit": mat("house_lit", 0x0c),
        "shade": mat("house_shade", 0x07),
        "groove": mat("house_groove", 0x05),
        "slab": mat("house_slab", 0x09),
        "wall": mat("house_wall", 0x07),
        "glacis": mat("house_glacis", 0x05, 0.1, 0.65),
        "well": mat("house_well", 0x02, 0.2, 0.7),
        "hatch": mat(f"house_hatch_{hatch_shade:x}", hatch_shade),
        "conduit": mat("house_conduit", 0x08, 0.3, 0.45),
        "seam": mat("house_seam", 0x03, 0.2, 0.7),
    }


# --- Helpers ------------------------------------------------------------------------------------------------------

def rrect(x0, x1, y0, y1, radii, z, steps=7):
    """A rectangle with rounded corners (radii: bottom left, bottom right, top right, top left) at height z,
    counter-clockwise from its bottom left corner's arc; every corner gets steps + 1 points (equal counts, for
    lofting)."""
    out = []
    for (cx, cy, r, a0) in ((x0, y0, radii[0], 180), (x1, y0, radii[1], 270), (x1, y1, radii[2], 0),
                            (x0, y1, radii[3], 90)):
        r = max(r, 0.02)
        ox = cx + (r if a0 in (180, 90) else -r)
        oy = cy + (r if a0 in (180, 270) else -r)
        for i in range(steps + 1):
            a = math.radians(a0 + 90 * i / steps)
            out.append(Vector((ox + r * math.cos(a), oy + r * math.sin(a), z)))
    return out


def paint_plate(obj, m, top):
    """A raised plate's faces: its top `top`, its chamfers lit towards the upper left and shaded towards the lower
    right (as the sprites draw the slabs' edges), its sides as the walls."""
    def pick(c, n):
        if n.z > 0.95:
            return top
        if n.z > 0.3:
            return m["lit"] if (n.x < -0.25 or n.y > 0.25) else m["shade"]
        return m["wall"]
    mk.paint(obj, pick)


def panel_box(spec, inset=EDGE + 0.12):
    """A slab's plan: its pixels less a little (the grooves), kept inside the roof's rounded edge, its outer corners
    rounded with the roof's where it reaches them."""
    name, c0, c1, r0, r1 = spec[:5]
    (x0, y1), (x1, y0) = P(c0, r0), P(c1 + 1, r1 + 1)
    x0, x1, y0, y1 = x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08
    x0, x1 = max(x0, X0 + inset), min(x1, X1 - inset)
    y0, y1 = max(y0, Y_FRONT + inset), min(y1, Y_BACK - inset)
    radii = []
    for (cx, cy), r in zip(((X0, Y_FRONT), (X1, Y_FRONT), (X1, Y_BACK), (X0, Y_BACK)), RADII):
        px = x0 if cx == X0 else x1
        py = y0 if cy == Y_FRONT else y1
        near = abs(px - (cx + (inset if cx == X0 else -inset))) < 0.05 and \
            abs(py - (cy + (inset if cy == Y_FRONT else -inset))) < 0.05
        radii.append(max(r - inset, 0.25) if near else 0.25)
    return x0, x1, y0, y1, radii


def plate(name, x0, x1, y0, y1, radii, z0, z1, m, top, chamfer=PANEL_CHAMFER):
    outline = [(p.x, p.y) for p in rrect(x0, x1, y0, y1, radii, 0.0, 4)]
    obj = mk.prism(name, outline, z0, z1, m["wall"])
    mk.bevel(obj, chamfer, 1, 35, profile=0.5)
    mk.shade(obj, 35)
    paint_plate(obj, m, top)
    return obj


# --- The parts ----------------------------------------------------------------------------------------------------

def body(m):
    """The block: lofted from rounded rectangles, from below the floor up its upright back and sides and its battered
    front, over the roof's rounded edge to the roof."""
    rings = []
    top_z = H - EDGE
    wall_z = top_z - LIP_H

    def ring(out, y0, z, back=0.0):
        """The plan grown by `out` at its sides (its back stays), its front at y0."""
        return rrect(X0 - out, X1 + out, y0, Y_BACK - back, [max(r + out, 0.05) for r in RADII[:2]] +
                     [max(r - back, 0.05) for r in RADII[2:]], z)
    rings.append(ring(BATTER, Y_FOOT, SKIRT))
    for i in range(5):  # the glacis, the back and the battered sides
        f = i / 4
        rings.append(ring(BATTER * (1 - f), Y_FOOT + (Y_FRONT - Y_FOOT) * f, wall_z * f))
    rings.append(ring(LIP, Y_FRONT - LIP, wall_z + 0.12))      # the cornice
    rings.append(ring(LIP, Y_FRONT - LIP, top_z))
    for a in (22, 45, 68, 90):  # the rounded edge
        t = math.radians(a)
        inset = EDGE * (1 - math.cos(t))
        rings.append(ring(LIP - inset, Y_FRONT - LIP + inset, top_z + EDGE * math.sin(t), inset))
    obj = k.loft("house", rings, m["wall"], start_point=(0.0, 0.0, SKIRT),
                 end_point=((X0 + X1) / 2, (Y_FRONT + Y_BACK) / 2, H))
    return obj


def wells(m, hatches):
    """Cuts the hatches' wells into the roof (dark walls)."""
    house = bpy.data.objects["house"]
    for name, (x0, x1, y0, y1, radii) in hatches.items():
        outline = [(p.x, p.y) for p in rrect(x0 - WELL_GAP, x1 + WELL_GAP, y0 - WELL_GAP, y1 + WELL_GAP,
                                            [r + WELL_GAP for r in radii], 0.0, 4)]
        cutter = mk.prism(f"well_{name}", outline, H - WELL_DEPTH, H + 2.0, m["well"])
        mk.boolean(house, cutter, "DIFFERENCE")
    mk.cleanup(house)
    k.smooth(house, 40)

    def pick(c, n):
        top = c.z > H - 0.02 and n.z > 0.95
        g = WELL_GAP + 0.01
        for x0, x1, y0, y1, _ in hatches.values():
            if x0 - g <= c.x <= x1 + g and y0 - g <= c.y <= y1 + g and c.z < H - 0.01:
                return m["well"]
        if top:
            return m["groove"]
        if n.z > 0.3 and c.z > H - EDGE - 0.05:  # the roof's rounded edge
            return m["lit"] if (n.x < -0.3 or n.y > 0.3) else m["shade"]
        if n.z < -0.3 and c.z > 1.0:              # under the cornice
            return m["well"]
        if n.y < -0.4 and n.z > 0.2 and c.z > -0.01:
            return m["glacis"]
        return None
    mk.paint(house, pick)


def slabs(m, drop, lift=0.3, paving=False):
    """The slabs and the hatches (drop: how far the hatches are sunk; lift: how much of their LIFTS the slabs take),
    bolts at the slabs' corners. paving: plain stones, all one grey, level but for a hair (lift), slab j one of them,
    no bolts and no hinges, the outer ones out to the roof's edge."""
    hatches = {}
    for spec in PANELS + ([("j", *CONDUIT)] if paving else []):
        x0, x1, y0, y1, radii = panel_box(spec, PAVING_INSET) if paving else panel_box(spec)
        if len(spec) > 5:
            hatches[spec[0]] = (x0, x1, y0, y1, radii)
            continue
        if paving:
            plate(f"slab_{spec[0]}", x0, x1, y0, y1, radii, H - EDGE - 0.1, H + PANEL_H +
                  LIFTS.get(spec[0], 0.0) * lift, m, m["slab"])
            continue
        top = H + PANEL_H + LIFTS[spec[0]] * lift
        plate(f"slab_{spec[0]}", x0, x1, y0, y1, radii, H - 0.1, top, m, m[SHADES.get(spec[0], "slab")],
              PANEL_CHAMFER + 0.18 * LIFTS[spec[0]] * lift)
        if min(x1 - x0, y1 - y0) > 3.2:
            for i, (bx, by) in enumerate(((x0 + 0.8, y0 + 0.8), (x1 - 0.8, y0 + 0.8), (x1 - 0.8, y1 - 0.8),
                                          (x0 + 0.8, y1 - 0.8))):
                mk.dome(f"bolt_{spec[0]}{i}", (bx, by), (0.3, 0.3, 0.2), top - 0.04, m["lit"], 6, 2)
    for name, (x0, x1, y0, y1, radii) in hatches.items():
        z0 = H - 0.1 - drop
        plate(f"hatch_{name}", x0, x1, y0, y1, radii, z0, H + PANEL_H - drop, m, m["hatch"])
        if paving:
            continue
        # Hinges along its upper edge: short rods lying across it.
        spots = (x0 + 1.4, x1 - 1.4) if x1 - x0 >= 4.0 else ((x0 + x1) / 2,)
        for j, hx in enumerate(spots):
            hz = H + PANEL_H - drop + 0.05
            round_ = [(0.3 * math.cos(2 * math.pi * q / 10), 0.3 * math.sin(2 * math.pi * q / 10)) for q in range(10)]
            rod = [[Vector((hx + dx, y1 - 0.55 + u, hz + v)) for u, v in round_] for dx in (-0.6, 0.6)]
            k.smooth(k.loft(f"hinge_{name}{j}", rod, m["conduit"]), 50)
    return hatches


def conduit(m):
    """Slab j: a conduit along the roof in clamps."""
    c0, c1, r0, r1 = CONDUIT
    x = (P(c0, 0)[0] + P(c1 + 1, 0)[0]) / 2
    y_top = P(0, r0)[1] - 0.2
    y_end = Y_FRONT + EDGE + 0.4
    z = H + 0.95
    pipe = mk.smooth_tube("conduit", [(x, y_top, z, 1.15), (x, (y_top + y_end) / 2, z, 1.15), (x, y_end, z, 1.15),
                                      (x, y_end - 1.1, z - 0.3, 1.15), (x, y_end - 1.5, z - 1.5, 1.15)], m["conduit"], 14, 2)
    k.smooth(pipe, 50)
    for i in range(4):
        y = y_top - 1.2 - i * (y_top - y_end - 2.4) / 3
        rings = [[Vector((x + (1.15 + g) * math.cos(2 * math.pi * q / 14), y + dy, z + (1.15 + g) * math.sin(2 * math.pi * q / 14)))
                  for q in range(14)] for dy, g in ((-0.5, 0.05), (-0.38, 0.32), (0.38, 0.32), (0.5, 0.05))]
        k.smooth(k.loft(f"clamp{i}", rings, m["shade"]), 40)
        foot = mk.box(f"clamp_foot{i}", x - 1.6, x + 1.6, y - 0.42, y + 0.42, H - 0.05, H + 0.5, m["shade"])
        mk.bevel(foot, 0.15, 1, 35)
    return pipe


def slab_top(name, lift=1.0):
    return H + PANEL_H + LIFTS[name] * lift


def vent(m):
    """The vent on slab b: a hood rising to the back, its slanted top open, slats across the opening."""
    spec = next(s for s in PANELS if s[0] == VENT[0])
    x0, x1, y0, y1, _ = panel_box(spec)
    cx, cy = (x0 + x1) / 2 + 2.0, (y0 + y1) / 2 - 0.2
    w, d, low, high = 6.6, 5.4, 0.5, 2.9
    z = slab_top(VENT[0])

    def top(x, y):
        return z + low + (high - low) * min(1.0, (y - (cy - d / 2)) / (d - 1.0))
    outline = [(cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2 - 1.0), (cx + w / 2, cy + d / 2),
               (cx - w / 2, cy + d / 2), (cx - w / 2, cy + d / 2 - 1.0)]
    hood = mk.wedge("vent", outline, z - 0.1, top, m["shade"])
    mk.bevel(hood, 0.25, 2, 25)
    mk.shade(hood, 35)
    mk.paint(hood, lambda c, n: m["slab"] if n.z > 0.95 or (n.z > 0.3 and n.x < -0.2) else None)
    rise = math.atan2(high - low, d - 1.0)
    run = (d - 1.0) / math.cos(rise)
    place = Matrix.Translation((cx, cy - d / 2, z + low)) @ Matrix.Rotation(rise, 4, "X")
    pit = mk.box("vent_pit", -w / 2 + 0.7, w / 2 - 0.7, 0.6, run - 0.4, -0.3, 0.05, m["well"])
    pit.data.transform(place)
    for i in range(VENT[1]):
        sy = 0.95 + i * (run - 1.6) / (VENT[1] - 1)
        slat = mk.box(f"vent_slat{i}", -w / 2 + 0.65, w / 2 - 0.65, sy - 0.34, sy + 0.34, -0.2, 0.42, m["lit"])
        mk.bevel(slat, 0.2, 2, 35)
        slat.data.transform(place)
        mk.shade(slat, 35)
        mk.paint(slat, lambda c, n: m["shade"] if n.y < -0.5 else None)
    return pit


def fittings(m):
    """A domed cap in a collar on slab g, a manhole with a grip ring on slab o."""
    for name, r in ((MAST, 2.7), (COVER, 3.1)):
        spec = next(s for s in PANELS if s[0] == name)
        x0, x1, y0, y1, _ = panel_box(spec)
        at, z = ((x0 + x1) / 2, (y0 + y1) / 2 - 0.2), slab_top(name)
        if name == MAST:
            collar = mk.lathe("slab_cap_collar", [(r, z - 0.1), (r, z + 0.35), (r - 0.3, z + 0.6), (r - 0.65, z + 0.6), (r - 0.7, z + 0.3),
                                             (0.1, z + 0.3)], at, m["shade"], 24)
            k.smooth(collar, 40)
            mk.dome("slab_cap", at, (r - 0.75, r - 0.75, 1.5), z + 0.25, m["slab"], 20, 6)
        else:
            cover = mk.lathe("slab_cover", [(r, z - 0.1), (r, z + 0.25), (r - 0.25, z + 0.45), (r - 0.6, z + 0.45), (r - 0.75, z + 0.15),
                                            (r - 1.0, z + 0.15), (r - 1.15, z + 0.4), (0.9, z + 0.62), (0.1, z + 0.66)], at,
                             m["conduit"], 24)
            k.smooth(cover, 40)
            mk.paint(cover, lambda c, n: m["groove"] if c.z < z + 0.2 and n.z > 0.9 else None)
            for i in range(6):
                a = math.radians(60 * i + 30)
                mk.dome(f"slab_cover_bolt{i}", (at[0] + (r - 1.6) * math.cos(a), at[1] + (r - 1.6) * math.sin(a)), (0.28, 0.28, 0.22),
                        z + 0.44, m["lit"], 6, 2)


def ribs(m, sides=True):
    """Half round pipes down the glacis, where the sprites draw them, and down both battered sides (sides)."""
    wall_z = H - EDGE - LIP_H
    made = []

    def pipe(name, foot, top):
        """From below the floor up a wall to the cornice, half sunk in it."""
        foot, top = Vector(foot), Vector(top)
        d = (top - foot).normalized()
        obj = mk.tube(name, [foot - d * 1.6, foot + d * 0.2, top + d * 0.1], RIB_R, m["shade"], 10,
                      radii=[RIB_R + 0.25, RIB_R + 0.1, RIB_R])
        made.append(k.smooth(obj, 60))
    for c in RIB_COLUMNS:
        x = P(c + 0.5, 0)[0]
        pipe(f"rib{c}", (x, Y_FOOT, 0.0), (x, Y_FRONT, wall_z))
    for r in SIDE_RIBS if sides else ():
        y = P(0, r)[1]
        for side, x in (("l", X0), ("r", X1)):
            out = -1 if side == "l" else 1
            pipe(f"rib_{side}{int(r)}", (x + out * BATTER, y, 0.0), (x, y, wall_z))
    return made


# --- Build --------------------------------------------------------------------------------------------------------

def build_whole(m, drop):
    body(m)
    hatches = slabs(m, drop, 0.1, paving=True)
    wells(m, hatches)
    ribs(m, sides=False)
    whole = mk.meshes()
    for obj in whole:
        mk.apply(obj)
    bpy.context.view_layer.update()
    return whole


def house_mask():
    """The house's pixels: its roof and its front wall (columns 4-42 of rows 0-52), corners rounded."""
    outline = [(p.x, p.y) for p in rrect(X0, X1, Y_FOOT, Y_BACK + 0.05, RADII, 0.0, 8)]

    def inside(x, y):
        hit = False
        j = len(outline) - 1
        for i in range(len(outline)):
            (ax, ay), (bx, by) = outline[i], outline[j]
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                hit = not hit
            j = i
        return hit
    return [[inside(c + 0.5 - 24.0, 28.0 - r - 0.5) for c in range(48)] for r in range(56)]


def piece_mask(corner):
    c0, r0 = SPRITE_AT[corner]
    return [row[c0:c0 + 24] for row in house_mask()[r0:r0 + 28]]


def build():
    options = k.args()
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    frames = [int(f) for f in options.get("frames", "1,2,3").split(",")]
    for f in frames:
        drop, shade = FRAMES[f - 1]
        k.reset()
        m = materials(shade, paving=True)
        whole = build_whole(m, drop)
        print("whole block house, frame %d: %d triangles, %d objects" % (f, mk.triangles(whole), len(whole)))
        bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
        if "check" in options and f == 1:
            mk.compare("whole (P 153 + 155 above 191 + 193, the house)", mk.coverage(whole, 48, 56), house_mask())
        if "preview" in options:
            mk.preview(options["preview"] + "block_house_whole_%d" % f, whole, size=(48, 56), scale=8, distance=1.8)
        for name, sprites, box in PIECES:
            model = name if f == 1 else "%s_%d" % (name, sprites[f - 1])
            if only and model not in only and name not in only:
                continue
            pieces = [p for p in (cut(src, box, m["seam"]) for src in whole) if p is not None]
            mk.transform(pieces, Matrix.Translation((-(box[0] + box[1]) / 2, -(box[2] + box[3]) / 2, 0)))
            bpy.context.view_layer.update()
            for src in whole:
                src.hide_render = True
            if "check" in options and f == 1:
                mk.compare("%s (P %d)" % (model, sprites[f - 1]), mk.coverage(pieces, 24, 28),
                           piece_mask(name.rsplit("_", 1)[1]))
            mk.report(model, pieces, os.path.join(out, model + ".glb"))
            if "preview" in options:
                mk.preview(options["preview"] + model, pieces)
            for obj in pieces:
                bpy.data.objects.remove(obj)
            for src in whole:
                src.hide_render = False


if __name__ == "__main__":
    build()
