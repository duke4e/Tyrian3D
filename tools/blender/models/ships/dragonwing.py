"""Dragonwing, the second player's ship in two-player arcade games (models.cfg: ship dragonwing; the game draws it in
two halves, sprites 13 and 51 of the ships sheet side by side, 48 x 28 pixels, with banking frames 9-17 and 47-55).

As the sprite draws it (columns and rows of the 48 x 28 pair; symmetric about column 24.5; lit from the left, so its
right half is the shaded one): a wide tan-gold warship (ramp 1) of three blocks. In the middle a boxy hull (columns
17-31, rows 9-21): two light rails down its deck (columns 19-20 and 28-29, rows 8-18) whose ends stand out of its
front as two prongs (rows 7-8); between them a dark bay (rows 9-13) with a light bar across it (row 11, columns
22-26) over a black window (rows 12-13); behind the bay a light plate with a ridge down its middle (rows 15-18).
Under the hull's rear a dark red engine block (columns 19-29, rows 21-24) with five lights in a row (columns 20, 22,
24, 26 and 28), red at the ends and orange to yellow in the middle. At each side an engine pod (columns 5-13 and
35-43, rows 7-20): a tall block with a light ridge down its top (column 8), its front end narrower (rows 6-8), plate
edges across it at rows 13 and 17; outside it a small swept fin (columns 1-4 and 44-47, rows 13-17), light in front
and dark behind. Pods and hull are tied by two spars each (columns 14-17 and 32-34: rows 10-13 and 15-18, a dark
line between them at row 14).

Built (2026-12-19, the critic's finding: the model read as a teddy bear's face between two cushions, a rounded head
with two ear nubs, a dark oval nose and one glowing oval under it; it was three smooth lofts, two ellipsoid ridges
and an ellipsoid of exhaust) from hard-edged parts, bevelled, as the polished enemies are (the helpers are
talon.py's): the hull and the pods are bodies lofted through cross-sections with chines (the pods with a ridge), the
rails, spars, fins and the engine block prisms with flat or sloping tops; armour plates stand a little proud of the
pods (three each: the sprite's plate edges are the gaps between them; down their middle a light bar in three
lengths, the sprite's ridge), the spars and the fins, the bodies showing between them as dark panel lines. The ear
nubs are now the rails' prongs; the dark oval is the bay: a dark floor on the deck, the light bar a brow over a
wedge of dark glass. The one glowing oval is the engine block with five
glowing half-round bars along it, hotter in their middles (palette ramp 7, emission at most 1.3; the game adds the
engines' glow and flame behind it, mainint.c). Palette materials of ramp 1: lighter above, darker at the sides and
underneath. Every part is closed underneath (the ship banks and the camera looks 20 degrees off straight down).
Its outline runs through the middle of the sprite's dark outline pixels. 5928 triangles, 11 materials (the game
takes at most 15 a model).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera. The ship is
built about its own middle line (U(column edge) = column - 24.5, Y(row edge) = 14 - row) and moved half a pixel
right at the end: the origin is the pair's centre, column 24, row 14. The game centres the model in height.

Options after "--": --out <file.glb> (default assets/models/ships/dragonwing.glb), --check <sheets dir> (the top
view's coverage against the two sprites' pixels), --preview <prefix>, --stats 1 (the parts' triangles).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import talon as t  # noqa: E402
from talon import k, mk  # noqa: E402


def U(col):
    return col - 24.5


def Y(row):
    return 14.0 - row


def rect(u0, u1, row0, row1):
    return [(u0, Y(row1)), (u1, Y(row1)), (u1, Y(row0)), (u0, Y(row0))]


def plan(corners):
    """(u, row) corners as plan points."""
    return [(u, Y(r)) for u, r in corners]


# The hull by row: half-width, the deck's height. Its sides' corners come from these.
HULL = [(8.55, 6.5, 1.3), (9.7, 7.8, 2.3), (18.7, 7.8, 2.3), (20.4, 7.9, 1.55), (22.3, 7.3, 1.0)]
HULL_KEEL = -1.4
# The right rail: its plan (u, row), from z to z.
RAIL = [(3.55, 18.8), (5.55, 18.8), (5.7, 8.8), (5.3, 7.2), (3.8, 7.2), (3.4, 8.8)]
RAIL_Z = (1.2, 3.3)
RAIL_SEAMS = (11.6, 15.0)
# The bay between the rails, the brow across it and the glass under the brow.
BAY = (-3.7, 3.7, 9.75, 14.1)
BROW = (-3.0, 3.0, 10.35, 11.45, 3.05)
GLASS = (-2.8, 2.8, 11.45, 13.8, 3.0, 2.42)
# The ridged plate behind the bay: rows, half-width, edge and ridge heights.
RIDGE = (14.5, 18.75, 3.45, 2.5, 3.0)
# The dark slot over the engine block, and the block: u, rows, heights; its five bars' radius.
VENT = (-5.2, 5.2, 19.45, 20.6)
ENGINE = (-5.9, 5.9, 20.6, 25.4, -1.0, 1.25)
BARS = (-4.0, -2.0, 0.0, 2.0, 4.0)
BAR_RADIUS = 0.52

# The right pod by row: its middle line (u), half-width, how tall (1: full height). Then its plates' rows.
POD = [(6.1, 15.5, 1.7, 0.5), (6.9, 15.5, 2.9, 0.74), (8.1, 15.4, 3.4, 0.93), (9.0, 15.0, 4.5, 1.0),
       (18.7, 15.0, 4.6, 1.0), (19.5, 15.0, 4.0, 0.95), (21.25, 15.0, 3.8, 0.85)]
POD_PLATES = ((9.1, 12.72), (13.28, 16.72), (17.28, 20.8))
POD_CAP = [(13.0, 8.55), (17.9, 8.55), (17.4, 7.0), (13.6, 7.0)]
POD_RIDGE = ((7.5, 12.6), (13.4, 16.6), (17.4, 20.2))   # the bar down its top: rows of its three lengths
POD_RIDGE_U, POD_RIDGE_Z = (14.45, 15.75), 3.55
# The right fin: its plan (u, row), its heights at the root and at the tip; the plate on its front.
FIN = [(18.9, 12.5), (23.3, 14.6), (23.3, 17.3), (21.0, 17.6), (18.9, 18.65)]
FIN_Z = ((-0.55, 1.5), (0.05, 0.6))
FIN_PLATE = [(19.75, 13.35), (22.85, 14.85), (22.85, 15.9), (19.75, 15.9)]
# The right spars (u from the hull to the pod; rows), the web between them.
SPARS = ((9.55, 13.65), (14.35, 18.95))
SPAR_U = (7.0, 11.2)
SPAR_Z = (-0.45, 1.5)
WEB_Z = (-0.3, 0.95)


def materials():
    return {
        "hull": t.pal("dragonwing_hull", 23, 0.4, 0.3),
        "slope": t.pal("dragonwing_slope", 21, 0.4, 0.34),
        "side": t.pal("dragonwing_side", 19, 0.35, 0.4),
        "under": t.pal("dragonwing_under", 17, 0.3, 0.5),
        "plate": t.pal("dragonwing_plate", 26, 0.42, 0.26),
        "trim": t.pal("dragonwing_trim", 28, 0.45, 0.22),
        "dark": t.pal("dragonwing_dark", 17, 0.2, 0.6),
        "glass": t.pal("dragonwing_canopy", 16, 0.0, 0.06),
        "engine": t.pal("dragonwing_engine", 114, 0.3, 0.5),
        "bar": t.pal("dragonwing_bar", 117, 0.0, 0.4, glow=119, strength=1.0),
        "hot": t.pal("dragonwing_hot", 121, 0.0, 0.4, glow=123, strength=1.3),
    }


def shaded(obj, m, top="hull"):
    return t.shade_slopes(obj, m[top], m["slope"], m["side"], m["under"])


def hull(m):
    stations = []
    for row, hw, deck in reversed(HULL):
        stations.append((Y(row), [(0.0, HULL_KEEL), (hw - 1.4, HULL_KEEL), (hw, HULL_KEEL + 1.0), (hw, deck - 0.75),
                                  (hw - 0.75, deck), (0.0, deck)]))
    obj = t.edge(t.chined("hull", stations, m["hull"]), 0.16)
    return shaded(obj, m)


def middle(m, body):
    """What stands on the hull's deck and under its rear: the bay, the brow and the glass, the ridged plate, the
    engine block with its bars."""
    parts = t.armour(body, [("bay", rect(*BAY), m["dark"]), ("vent", rect(*VENT), m["dark"])], lift=0.04, bevel=0.0)
    u0, u1, r0, r1, top = BROW
    parts.append(t.edge(t.block("brow", rect(u0, u1, r0, r1), 2.0, top, m["trim"]), 0.2))
    u0, u1, r0, r1, z0, z1 = GLASS
    glass = t.block("glass", rect(u0, u1, r0, r1), 2.0, None, m["glass"],
                    top=mk.plane((0, Y(r0), z0), (1, Y(r0), z0), (0, Y(r1), z1)))
    parts.append(t.edge(glass, 0.16))
    r0, r1, hw, low, high = RIDGE
    section = [(0.0, 2.0), (hw, 2.0), (hw, low), (0.0, high)]
    ridge = t.edge(t.chined("ridge", [(Y(r1), section), (Y(r0), section)], m["plate"]), 0.12)
    parts.append(t.shade_slopes(ridge, None, None, m["slope"], m["slope"], limits=(0.9, 0.6, -2)))
    u0, u1, r0, r1, z0, z1 = ENGINE
    block = t.edge(t.block("engine", rect(u0, u1, r0, r1), z0, z1, m["engine"]), 0.2)
    parts.append(block)
    for i, u in enumerate(BARS):
        profile = [(Y(r1 + 0.18), BAR_RADIUS * 0.55), (Y(r1), BAR_RADIUS), (Y(r0 + 0.5), BAR_RADIUS),
                   (Y(r0 + 0.25), BAR_RADIUS * 0.55)]
        parts.append(t.turned("bar%d" % i, profile, m["bar"], x=u, z=z1 - 0.08, segments=12))
        hot = [(Y(23.75), BAR_RADIUS * 0.6), (Y(23.5), BAR_RADIUS + 0.07), (Y(22.1), BAR_RADIUS + 0.07),
               (Y(21.85), BAR_RADIUS * 0.6)]
        if i in (1, 2, 3):
            parts.append(t.turned("hot%d" % i, hot, m["hot"], x=u, z=z1 - 0.08, segments=12))
    return parts


def rail(m, body_hit):
    obj = t.edge(t.block("rail_r", plan(RAIL), RAIL_Z[0], RAIL_Z[1], m["trim"]), 0.3)
    t.shade_slopes(obj, None, None, m["hull"], m["side"], limits=(0.8, 0.45, -0.3))
    parts = [obj]
    hit = t.surface([obj])
    for i, row in enumerate(RAIL_SEAMS):
        parts.append(t.seam("rail_seam%d_r" % i, [(3.95, Y(row)), (5.25, Y(row))], hit, m["dark"], width=0.5))
    # Lines across the deck outside the rail.
    for i, row in enumerate((12.0, 15.2, 17.6)):
        parts.append(t.seam("deck_seam%d_r" % i, [(5.75, Y(row)), (6.6, Y(row))], body_hit, m["dark"], width=0.45))
    return parts


def pod(m):
    stations = []
    for row, mid, hw, f in reversed(POD):
        stations.append((Y(row), mid, [(0.0, -1.4 * f), (0.55 * hw, -1.4 * f), (hw, -0.45 * f), (hw, 1.2 * f),
                                       (0.68 * hw, 2.45 * f), (0.24 * hw, 3.0 * f), (0.0, 3.2 * f)]))
    # (chined takes one middle line: the pod's shifts a little along it, so its rings are moved one by one)
    rings = []
    for y, mid, corners in stations:
        right = [t.Vector((mid + u, y, z)) for u, z in corners]
        left = [t.Vector((mid - u, y, z)) for u, z in reversed(corners)]
        rings.append(right + left[1:-1])
    obj = t.edge(k.loft("pod_r", rings, m["hull"]), 0.14, angle=28)
    shaded(obj, m)
    panels = [("pod_plate%d_r" % i, rect(11.2, 18.8, r0, r1), m["plate"]) for i, (r0, r1) in enumerate(POD_PLATES)]
    panels.append(("pod_cap_r", plan(POD_CAP), m["plate"]))
    parts = [obj] + t.armour(obj, panels, lift=0.16, sides=m["slope"])
    # The light ridge down the pod's top: a bar in three lengths, as the plates.
    for i, (r0, r1) in enumerate(POD_RIDGE):
        bar = t.block("pod_ridge%d_r" % i, rect(POD_RIDGE_U[0], POD_RIDGE_U[1], r0, r1), 2.4, POD_RIDGE_Z, m["trim"])
        t.edge(bar, 0.22)
        parts.append(t.shade_slopes(bar, None, None, m["hull"], m["side"], limits=(0.8, 0.45, -0.3)))
    return parts


def fin(m):
    (b0, t0), (b1, t1) = FIN_Z
    root, tip = FIN[0][0], FIN[1][0]
    top = mk.plane((root, 0, t0), (tip, 0, t1), (root, 1, t0))
    bottom = mk.plane((root, 0, b0), (tip, 0, b1), (root, 1, b0))
    obj = t.edge(t.block("fin_r", plan(FIN), 0.0, None, m["slope"], top=top, bottom=bottom), 0.12)
    t.shade_slopes(obj, None, None, m["side"], m["under"], limits=(0.8, 0.45, -0.3))
    return [obj] + t.armour(obj, [("fin_plate_r", plan(FIN_PLATE), m["plate"])], lift=0.14, floor=0.3,
                            sides=m["slope"])


def spars(m):
    parts = []
    u0, u1 = SPAR_U
    for i, (r0, r1) in enumerate(SPARS):
        obj = t.edge(t.block("spar%d_r" % i, rect(u0, u1, r0, r1), SPAR_Z[0], SPAR_Z[1], m["hull"]), 0.2)
        shaded(obj, m)
        parts.append(obj)
        parts += t.armour(obj, [("spar_plate%d_r" % i, rect(8.25, 10.05, r0 + 0.45, r1 - 0.45), m["plate"])], lift=0.13,
                          sides=m["slope"])
    web = t.block("web_r", rect(u0, u1, SPARS[0][1] - 0.2, SPARS[1][0] + 0.2), WEB_Z[0], WEB_Z[1], m["dark"])
    parts.append(mk.shade(web, 30))
    return parts


def build():
    k.reset()
    m = materials()
    body = hull(m)
    parts = [body] + middle(m, body)
    right = rail(m, t.surface([body])) + pod(m) + fin(m) + spars(m)
    parts += right + t.mirror(right)
    t.finish("dragonwing", parts, [13, 51], size=(48, 28), distance=1.7, shift=0.5)


if __name__ == "__main__":
    build()
