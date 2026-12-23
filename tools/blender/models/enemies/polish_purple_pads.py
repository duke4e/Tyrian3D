"""TYRIAN's panel of purple pads (sheet 2 sprites 279, 281, 283 above 245, 169, 207 above 273, 275, 277, 2x2 each: one
72 x 84 picture; top layer; one frame each; TYRIAN and TYRIAN X, enemies 32-39 and 41 of episodes 1 and 3), polished
(2026-10-21; it replaces wave3_p_ground.py's pad_tile() and eye_block(), each sprite a ribbed heightfield on boulders of
its own). models.cfg: model purple_pad_tl / purple_pad_t / purple_pad_tr / purple_pad_l / eye_block / purple_pad_r /
purple_pad_bl / purple_pad_b / purple_pad_br ... origin (unchanged); the sprite lines get height=-6 (below).

How the levels lay it out (event 7, top enemies, all at the tile grid's x, one row of sprites every 9-10 events, 28
pixels): the full panel (279 281 283 above 245 169 207 above 273 275 277: TYRIAN 3088-3107), the corners alone (279 283
above 273 277: 2659-2668, 2995-3004), three wide without the middle row (279 281 283 above 273 275 277: 2771-2780,
3210-3219), five wide (279 281 281 281 283 above 273 275 275 275 277: 3294-3303) and a ring of corners round an empty
middle (279 283 / 279 . . 283 / 273 . . 277 / 273 277, 2892-2920). They lie on background 3's outcrops, exactly over
map tiles 156-158, 166, 150, 168, 176-178 (and 159, 160, 169, 170 inside the ring), which draw the same panel wrecked
(cracked pads, the eye broken): the sprites' grey cobbles and tan stones round the purple are those tiles' own pixels,
the map's ground, so the models leave them out; and since 2026-12-22 the purple floor between the pads too (its slabs
and studs: below). A model is its pad alone, or the housing with the eye.

None of the nine is another's pixels mirrored, turned or in other ramps (the left and right ones are nearly mirror
images, but the light from the upper left shades them differently: 273 / 277 match 70%). What the art is instead is
periodic: every pad sprite has its pad at the same place, and the floor between them repeats every 24 pixels across
and 28 down, so that the sprites meet in all those layouts (281's left columns are 283's, 279's right columns 281's,
279's bottom rows 245's, and so on).

As the sprites draw it (columns and rows of the 72 x 84 picture; purples of ramp 5): in each pad sprite a bevelled
octagonal pad (its columns 3-20 of rows 4-19, the corners cut 5 pixels, a flat top in shade 8, its upper and left
bevels lit (10-11), the right and lower ones darker, its front a dark row (19)); round each corner where four sprites
meet a junction: the floor (shade 9) running down between the pads from their middles (row 11 of the upper sprite, a
lit bevel at its top end) to the middles of the pads below (row 10 of the lower one), widening between the pad rows into
a band (rows 19-31 of the upper sprite and the top of the lower one) on which stand two raised blocks, A (shade 9, lit
on its left) under the upper left pad and B (shade 10, lit on its right) under the upper right one, and between them a
round boss (8 pixels across, centred on the corner, its rim lit at the upper left), and below the band a light block
between the lower pads (rows 33-38, a lit lower edge). In the middle sprite (169) a purple housing (its columns 2-21 of
rows 1-24): a frame round a dark blue glass eye (columns 6-18 of rows 6-15, a white glint at its upper left, a light
crescent inside its lower right), a tab in the frame's top (columns 11-13), and below the eye two blue glass capsules
slanting in like cheeks (columns 1-7 and 17-22 of rows 16-22) either side of a grille (columns 8-16 of rows 18-24): a
lit lip over four teeth in a dark slot.

Built as machined blocks (polish_machine_kit): the pads octagonal, lofted; the housing an octagonal block with the eye's socket and
the grille's slot cut into it by exact booleans, a rounded bezel ring round the socket, a glass dome in it
(the crescent painted in a band as polish_balls.painted_ball paints, the glint thin turned dabs on the dome, a white
core in a light blue halo; the glass glowing a little, well under 1), the capsules lofted glass lozenges with a light
streak, the teeth and the lip rounded bars. Built whole as the full panel and cut along the sprites' edges (polish_arch.py's
cut()), each piece moved so its sprite's centre is its origin.
Every mesh is triangulated before the export (polish_k_pod.triangulate: the same split every run).

Where it stands: the top layer's enemies are drawn 6 pixels above background 3 (layer heights 38 and 32), whose
outcrops are a solid with its plane at its layer's height (polish_hood_turret.py); "height=-6" on the sprite lines sets
the panel on that plane (the walls reach SKIRT below it).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up from background 3's plane (z = 0);
the whole's origin is the middle of the picture (the middle of 169): column c's left edge is x = c - 36, row r's top
edge y = 42 - r.

Replaces wave3_p_ground.py's panel: remove OCTAGON, purple_mats(), purple_floor(), octagon_pad(), pad_tile(), the loop
registering purple_pad_tl ... purple_pad_br, PX() (only eye_block() uses it), eye_block() with its @model("eye_block",
[169]) registration, and the purple_pad / eye_block lines of its docstring; and wave3_p_art.py's EYE, PAD_ML, PAD_MR,
PAD_TL, PAD_TM, PAD_TR, PAD_BL, PAD_BM and PAD_BR (only wave3_p_ground.py reads them), so that they don't overwrite
these models. The gold domes, the gold pyramid and the red works stay in wave3_p_ground.py (np, ramp(), shade(), art
and the kit's helpers with them).

The model critic's finding (2026-12-22, marks 4.1): the pads were bare plates, flat octagons with a thin chamfer on a
flat floor. Now each pad is a block with battered walls, a rim standing round a sunk deck with a bolt in each corner.
Outlines, places and colours as they were; the wreck (207's) is broken from these.

The map's ground stays the map's (the user, 2026-12-22): the purple floor between the pads (a plate with the raised
slabs A and B, the light slabs and the round studs on it) is out of the models, though the first ones had it. It is
pixel for pixel what the map's tiles 156-178 paint in the same places, the pads and the eye broken on it, and a piece
of it in a model never matches the tile beside it. (The 3D view's clean ground shows cobbles there: the pads stand on
them, each by itself, 1:3 at t2700.) So a pad is its octagon alone, its walls down to SKIRT. The pad's middle, which
rose to a crown that read as a cut gem, is a plain sunk deck now with a ring laid into it as a landing mark
(PAD_MARK).

2026-12-23, the critic of the views (2D beside 3D: "purple in 2D, near black brown in 3D"): the pads were a third metal,
which mirrors the game's dark sky. They are painted now, no metal, matt, with a fifth of their own purple as light. The eye
block and the wreck take the same materials.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes of the whole
and of each piece against enemy_2.png's purple and blue), --preview <prefix> (the whole's and each piece's top and 3/4
views), --only <model,...>, --whole <file.glb> (the uncut panel as well, for looking at).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402
from polish_arch import cut  # noqa: E402  (polish_machine_kit.cut without its material indices shifted twice)
from polish_balls import Ellipsoid, painted_ball  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402

# The pieces: (name, sprite, the box it covers in the whole's coordinates (x0, x1, y0, y1)).
PIECES = [("purple_pad_tl", 279, (-36.0, -12.0, 14.0, 42.0)), ("purple_pad_t", 281, (-12.0, 12.0, 14.0, 42.0)),
          ("purple_pad_tr", 283, (12.0, 36.0, 14.0, 42.0)), ("purple_pad_l", 245, (-36.0, -12.0, -14.0, 14.0)),
          ("eye_block", 169, (-12.0, 12.0, -14.0, 14.0)), ("purple_pad_r", 207, (12.0, 36.0, -14.0, 14.0)),
          ("purple_pad_bl", 273, (-36.0, -12.0, -42.0, -14.0)), ("purple_pad_b", 275, (-12.0, 12.0, -42.0, -14.0)),
          ("purple_pad_br", 277, (12.0, 36.0, -42.0, -14.0))]
LAYOUT = [[279, 281, 283], [245, 169, 207], [273, 275, 277]]
PAD_SPRITES = (279, 281, 283, 245, 207, 273, 275, 277)

SKIRT = -3.0                 # how far everything reaches below background 3's plane
PAD_TOP = 5.4                # the pads: their rim
# The pad: its plan about its sprite's centre (pixel edges: columns 3-21, rows 4-20, the corners cut through the
# middles of the stair-stepped corner pixels), the chamfer round its top.
PAD = [(-3.5, 10.0), (3.5, 10.0), (9.0, 4.5), (9.0, -0.5), (3.5, -6.0), (-3.5, -6.0), (-9.0, -0.5), (-9.0, 4.5)]
# The pad from its foot up: (how far in from its plan, height, material): a battered wall, the outer bevel, the rim, its
# inner slope, the sunk deck.
PAD_PROFILE = [(0.0, SKIRT, "wall"), (0.0, 1.0, "wall"), (0.75, 4.3, "wall"), (1.05, 4.95, "bevel"), (1.45, PAD_TOP, "rim"),
               (2.2, PAD_TOP, "rim"), (2.5, 5.1, "inner"), (2.85, 4.4, "inner"), (4.6, 4.4, "deck"), (5.6, 4.4, "deck")]
PAD_MIDDLE = (0.0, 2.0)      # the pad's middle (its plan's)
PAD_BOLTS = (3.6, 4.4, 0.45)  # the bolts on the sunk deck, one a corner: how far in, their foot, their radius
PAD_MARK = (2.55, 3.15, 0.14)  # the ring laid on the deck, a landing mark: its inner and outer radius, its height
# The housing (the middle sprite's own coordinates): its plan, its top; the eye's socket (middle, radii, depth); the
# tab in the frame's top; the eye's glass dome (radii, its middle's height); the grille's slot (x0, x1, y0, y1, depth),
# its lip and teeth; the capsules (ends, radius, height).
HOUSING = [(-7.4, 13.0), (7.6, 13.0), (10.5, 10.1), (10.5, 0.6), (11.4, -2.6), (6.2, -9.6), (5.6, -11.0), (-4.6, -11.0),
           (-5.2, -9.6), (-11.4, -2.6), (-10.5, 0.6), (-10.5, 10.1)]
HOUSING_TOP = 3.9
EYE_AT, EYE_R = (0.5, 3.0), (6.55, 5.45)
SOCKET_R, SOCKET_DEPTH = (7.25, 6.2), 1.2
BEZEL = (0.6, 0.62, 0.8)                        # the rounded ring round the socket: its offset out, its radius, squash
TAB = (-1.0, 2.0, 9.6, 13.0, 0.5)               # x0, x1, y0, y1, height over the housing
DOME_RZ, DOME_Z = 3.4, HOUSING_TOP - 1.3
GRILLE = (-4.05, 5.05, -10.7, -5.05, 1.5)
LIP = (-3.2, 4.25, -5.15, -3.85, 0.5)
TEETH_X, TEETH_Y, TEETH_HW = (-2.5, -0.5, 1.5, 3.5), (-10.35, -5.45), 0.5
CAPSULES = [((-9.25, -3.35), (-5.75, -7.95)), ((9.55, -3.85), (6.95, -7.6))]
CAPSULE_R, CAPSULE_Z = 1.5, HOUSING_TOP + 0.35
# The eye's light: the glint (its middle's offset from the eye's seen from above, its halo's and its white core's
# radii: columns 8-11 of rows 8-10, the core columns 9-10 of rows 8-9), the crescent painted inside the
# lower right of its rim (round the direction CRESCENT_AT seen from above, spread, how far out (a part of the eye's
# radii) and its width: rows 12-15, columns 13-17).
GLINT_AT, GLINT_SIZE, GLINT_CORE = (-2.4, 2.1), 1.65, 1.0
CRESCENT_AT, CRESCENT_SPREAD, CRESCENT_Q = -48.0, 42.0, (0.68, 0.13)


def materials():
    def purple(name, index, roughness=0.42):
        return k.material(name, palette=index, metallic=0.0, roughness=max(roughness, 0.55),
                          emission=k.level_palette()[index], emission_strength=0.2)

    def glass(name, index, glow, roughness=0.06):
        return k.material(name, palette=index, metallic=0.2, roughness=roughness, emission=k.level_palette()[index],
                          emission_strength=glow)
    return {
        "seam": purple("pads_seam", 0x54, 0.6),
        "wall": purple("pads_wall", 0x55, 0.5),
        "dark": purple("pads_dark", 0x56, 0.46),
        "top": purple("pads_top", 0x58),
        "floor": purple("pads_floor", 0x59),
        "light": purple("pads_light", 0x5a, 0.4),
        "lit": purple("pads_lit", 0x5b, 0.36),
        "bright": purple("pads_bright", 0x5d, 0.34),
        "recess": purple("pads_recess", 0x52, 0.6),
        "socket": k.material("pads_socket", palette=0x66, metallic=0.4, roughness=0.3),
        "eye": glass("pads_eye", 0x34, 0.3),
        "capsule": glass("pads_capsule", 0x36, 0.25),
        "crescent": glass("pads_crescent", 0x3b, 0.42),
        "glint": glass("pads_glint", 0x3e, 0.55, 0.04),
    }


# --- Helpers --------------------------------------------------------------------------------------------------------

def ccw(pts):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    return pts if area > 0 else pts[::-1]


def rrect(x0, x1, y0, y1, r, steps=4):
    """A rectangle's plan with its corners rounded (radius r)."""
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90.0), (x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, 90.0), (x0 + r, y0 + r, 180.0)):
        for i in range(steps + 1):
            a = math.radians(a0 + 90.0 * i / steps)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def sprite_centre(sprite):
    for j, row in enumerate(LAYOUT):
        if sprite in row:
            return (24.0 * row.index(sprite) - 24.0, 28.0 - 28.0 * j)
    raise KeyError(sprite)


def paint_by_normal(obj, m, top="top", lit="lit", mid="floor", dark="dark", front="wall", side="dark"):
    """Faces facing up keep top; the bevels lit where they face the upper left, darker to the lower right (as the
    sprites shade them); the walls dark, the front ones (down the screen, which the camera sees) darkest."""
    def pick(c, n):
        if n.z > 0.92:
            return m[top]
        if n.z > 0.3:
            if n.x < -0.25 or n.y > 0.25:
                return m[lit] if not (n.x > 0.2) else m[mid]
            if n.x > 0.25 and n.y < -0.1:
                return m[dark]
            return m[mid]
        if n.z < -0.5:
            return m["seam"]
        return m[front] if n.y < -0.35 else m[side]
    mk.paint(obj, pick)


def slab(name, outline, z0, z1, m, chamfer, segments=2, mat="top", **paint):
    """A prism of a plan, its top edges chamfered (and its corners, where they are sharper than 50 degrees), shaded
    flat on its flat faces, painted by normal."""
    obj = mk.prism(name, ccw(list(outline)), z0, z1, m[mat])
    mk.bevel(obj, chamfer, segments, 50)
    mk.shade(obj, 35)
    paint_by_normal(obj, m, top=mat, **paint)
    return obj


# --- The parts ------------------------------------------------------------------------------------------------------

def inset(points, d):
    """A counter-clockwise plan moved in by d along its corners' bisectors."""
    out = []
    for i, p in enumerate(points):
        p0, p1, p2 = Vector(points[i - 1]), Vector(p), Vector(points[(i + 1) % len(points)])
        e1, e2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-e1.y, e1.x)), Vector((-e2.y, e2.x))
        mv = (n1 + n2).normalized()
        out.append(tuple(p1 + mv * (d / mv.dot(n1))))
    return out


def pads(m):
    """The pads: each lofted through its plan moved in ring by ring (PAD_PROFILE), so that it is a battered block with
    a raised rim round a sunk deck, a bolt in each corner of the deck and a ring laid on its middle; the rim lit where it
    faces the upper left (the sprites' light edge)."""
    plan = ccw(list(PAD))
    bolt_in, bolt_z, bolt_r = PAD_BOLTS
    for sprite in PAD_SPRITES:
        cx, cy = sprite_centre(sprite)
        rings = [[Vector((x + cx, y + cy, z)) for x, y in inset(plan, d)] for d, z, _ in PAD_PROFILE]
        mid = (PAD_MIDDLE[0] + cx, PAD_MIDDLE[1] + cy)
        pad = k.loft(f"pad{sprite}", rings, m["top"], start_point=(*mid, SKIRT), end_point=(*mid, PAD_PROFILE[-1][1]))
        mk.shade(pad, 25)
        r_in = PAD_PROFILE[7][0]

        def pick(c, n, cx=cx, cy=cy):
            lit = n.x < -0.2 or n.y > 0.3
            x, y = c.x - cx, c.y - cy
            # How far in from the plan's edge the face lies.
            d = min((Vector((x, y)) - Vector(p)).dot(Vector((-(q[1] - p[1]), q[0] - p[0])).normalized())
                    for p, q in zip(plan, plan[1:] + plan[:1]))
            if n.z < -0.5:
                return m["seam"]
            if d < 0.95 and n.z < 0.6:
                return m["wall"] if n.y < -0.35 else m["dark"]
            if d < 1.5:
                return m["lit"] if lit else m["top"]
            if d < 2.25:
                return m["light"]
            if d < r_in + 0.01:                  # the rim's inner slope: in shadow at the upper left
                return m["dark"] if (n.x > 0.2 or n.y < -0.3) else m["floor"]
            return m["top"]                      # the sunk deck
        mk.paint(pad, pick)
        for i, (x, y) in enumerate(inset(plan, bolt_in)):
            mk.dome(f"pad_bolt{sprite}_{i}", (x + cx, y + cy), (bolt_r, bolt_r, 0.45), bolt_z - 0.05, m["lit"], 8, 2)
        r0, r1, h = PAD_MARK
        z = PAD_PROFILE[-1][1]
        ring = mk.lathe(f"pad_mark{sprite}", [(r1, z - 0.1), (r1, z + h * 0.5), (r1 - 0.12, z + h), (r0 + 0.12, z + h),
                                              (r0, z + h * 0.5), (r0, z - 0.1)], mid, m["lit"], 32)
        mk.shade(ring, 40)


def housing(m):
    """The middle sprite's housing: an octagonal block, the eye's socket and the grille's slot cut into it, the tab in
    its top, the glass dome in the socket, the lip and the teeth in the slot, the capsules on its lower corners."""
    body = mk.prism("housing", ccw(list(HOUSING)), SKIRT, HOUSING_TOP, m["top"])
    ex, ey = EYE_AT
    sock = mk.lathe("socket_cut", [(1.0, HOUSING_TOP - SOCKET_DEPTH), (1.0, HOUSING_TOP + 2.0)], EYE_AT, None, 48,
                    squash=(1.0, SOCKET_R[1] / SOCKET_R[0]))
    for v in sock.data.vertices:          # (the lathe's radius 1 drawn out to the socket's radii)
        v.co.x = ex + (v.co.x - ex) * SOCKET_R[0]
        v.co.y = ey + (v.co.y - ey) * SOCKET_R[0]
    sock.data.materials.append(m["socket"])
    g0, g1, gy0, gy1, gd = GRILLE
    slot = mk.prism("slot_cut", ccw(rrect(g0, g1, gy0, gy1, 0.5)), HOUSING_TOP - gd, HOUSING_TOP + 2.0, m["recess"])
    mk.boolean(body, [sock, slot], "DIFFERENCE")
    mk.cleanup(body)
    mk.bevel(body, 0.5, 2, 50)
    mk.shade(body, 35)

    def pick(c, n):
        r = math.hypot((c.x - ex) / SOCKET_R[0], (c.y - ey) / SOCKET_R[1])
        if r < 1.04 and c.z < HOUSING_TOP - 0.1:
            return m["socket"]                    # the socket's wall and floor
        if g0 - 0.1 < c.x < g1 + 0.1 and gy0 - 0.1 < c.y < gy1 + 0.1 and c.z < HOUSING_TOP - 0.1:
            return m["recess"]                    # the slot
        if n.z > 0.92:
            return m["top"]
        if n.z > 0.3:
            if n.x < -0.25 or n.y > 0.25:
                return m["lit"]
            return m["dark"] if (n.x > 0.25 and n.y < -0.1) else m["floor"]
        if n.z < -0.5:
            return m["seam"]
        return m["wall"] if n.y < -0.35 else m["dark"]
    mk.paint(body, pick)
    # The tab in the frame's top.
    t0, t1, ty0, ty1, th = TAB
    slab("tab", rrect(t0, t1, ty0, ty1, 0.35), HOUSING_TOP - 0.6, HOUSING_TOP + th, m, 0.28, 2, mat="light")
    # The lip over the slot and the teeth in it.
    l0, l1, ly0, ly1, lh = LIP
    slab("lip", rrect(l0, l1, ly0, ly1, 0.5), HOUSING_TOP - 0.6, HOUSING_TOP + lh, m, 0.35, 2, mat="lit", lit="bright")
    for j, tx in enumerate(TEETH_X):
        slab(f"tooth{j}", rrect(tx - TEETH_HW, tx + TEETH_HW, TEETH_Y[0], TEETH_Y[1], 0.42), HOUSING_TOP - gd - 0.2,
             HOUSING_TOP - 0.15, m, 0.3, 2, mat="lit", lit="bright", mid="light", dark="light", front="light",
             side="light")
    # The bezel round the socket: a rounded ring, lit at its upper left.
    off, rad, squash = BEZEL
    ring = [(ex + (SOCKET_R[0] + off) * math.cos(2 * math.pi * i / 52),
             ey + (SOCKET_R[1] + off) * math.sin(2 * math.pi * i / 52), HOUSING_TOP + 0.05) for i in range(53)]
    bezel = mk.tube("bezel", ring, rad, m["top"], 10)
    for v in bezel.data.vertices:
        v.co.z = HOUSING_TOP + 0.05 + (v.co.z - HOUSING_TOP - 0.05) * squash
    k.recalc_normals(bezel)
    k.smooth(bezel, 60)
    mk.paint(bezel, lambda c, n: m["lit"] if (n.z > 0.3 and (n.x < -0.3 or n.y > 0.3)) else
             m["dark"] if (n.z > 0.3 and n.x > 0.3 and n.y < 0.0) else m["socket"] if n.z <= 0.3 and
             math.hypot((c.x - ex) / SOCKET_R[0], (c.y - ey) / SOCKET_R[1]) < 1.0 + off / SOCKET_R[0] else None)
    eye(m)
    for j, (a, b) in enumerate(CAPSULES):
        capsule(f"capsule{j}", a, b, m)


def eye(m):
    """The glass dome in the socket: dark blue, the glint at its upper left, the crescent inside its lower right."""
    ex, ey = EYE_AT
    shape = Ellipsoid((ex, ey, DOME_Z), (EYE_R[0], EYE_R[1], DOME_RZ))

    def crescent(p, n):
        u, w = (p.x - ex) / EYE_R[0], (p.y - ey) / EYE_R[1]
        off = (math.degrees(math.atan2(w, u)) - CRESCENT_AT + 180.0) % 360.0 - 180.0
        return math.exp(-(off / CRESCENT_SPREAD) ** 2 - ((math.hypot(u, w) - CRESCENT_Q[0]) / CRESCENT_Q[1]) ** 2)
    paint = [(crescent, (0.38,), ("eye", "crescent"))]
    dome = painted_ball("eye", shape, paint, m, subdivisions=4)
    # The glint: a white core in a light blue halo, thin turned dabs on the dome (smoother than bands of its faces).
    d = Vector((GLINT_AT[0] / EYE_R[0], GLINT_AT[1] / EYE_R[1], 0.0))
    d.z = math.sqrt(max(0.0, 1.0 - d.x * d.x - d.y * d.y))
    at, normal = shape.point(d.normalized())
    place = Matrix.Translation(at) @ Vector((0.0, 0.0, 1.0)).rotation_difference(normal).to_matrix().to_4x4()
    for name, radius, lift, mat in (("glint_halo", GLINT_SIZE, 0.07, "crescent"), ("glint", GLINT_CORE, 0.16, "glint")):
        dab = mk.lathe(name, [(radius, -0.25), (radius * 0.97, lift - 0.1), (radius * 0.7, lift - 0.03), (0.02, lift)],
                       (0.0, 0.0), m[mat], 28, squash=(1.0, 0.85))
        dab.data.transform(place)
        k.smooth(dab, 60)
    # Only its top half stands out of the socket: the rest is cut away.
    bm = bmesh.new()
    bm.from_mesh(dome.data)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                                 plane_co=(0, 0, HOUSING_TOP - SOCKET_DEPTH + 0.05), plane_no=(0, 0, -1),
                                 clear_outer=True)
    edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bm.to_mesh(dome.data)
    bm.free()
    return dome


def capsule(name, a, b, m):
    """A glass lozenge lying on the housing from a to b (seen from above): a round bar with rounded ends, a light
    streak along its upper left."""
    a, b = Vector((a[0], a[1], CAPSULE_Z)), Vector((b[0], b[1], CAPSULE_Z))
    d = (b - a).normalized()
    pts, radii = [], []
    n_end, n_mid = 6, 6
    length = (b - a).length
    for i in range(n_end + 1):                       # the round end at a
        t = math.pi / 2 * (1 - i / n_end)
        pts.append(a - d * CAPSULE_R * math.sin(t) * 0.9)
        radii.append(max(0.02, CAPSULE_R * math.cos(t)))
    for i in range(1, n_mid):
        pts.append(a + d * length * i / n_mid)
        radii.append(CAPSULE_R)
    for i in range(n_end + 1):                       # the round end at b
        t = math.pi / 2 * i / n_end
        pts.append(b + d * CAPSULE_R * math.sin(t) * 0.9)
        radii.append(max(0.02, CAPSULE_R * math.cos(t)))
    obj = mk.tube(name, pts, CAPSULE_R, m["capsule"], 14, radii=radii)
    for v in obj.data.vertices:                      # flattened a little: a lozenge
        v.co.z = CAPSULE_Z + (v.co.z - CAPSULE_Z) * 0.75
    k.recalc_normals(obj)
    k.smooth(obj, 70)
    side = Vector((-d.y, d.x, 0.0))
    if side.x > 0:
        side = -side                                 # towards the upper left
    mk.paint(obj, lambda c, n: m["crescent"] if (n.z > 0.55 and n.dot(side) > 0.25) else None)
    return obj


# --- Build ----------------------------------------------------------------------------------------------------------

def build_whole(m):
    pads(m)
    housing(m)
    whole = mk.meshes()
    for obj in whole:
        mk.apply(obj)
    bpy.context.view_layer.update()
    return [o for o in whole if len(o.data.polygons) > 0]


def inside(points, x, y):
    """Whether a point lies in a plan."""
    hit = False
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
    return hit


def object_mask(sheet, sprite):
    """The sprite's own pixels: purple, blue and the eye's grey-blue (ramps 5, 3, 6) and what they enclose; the grey
    cobbles and tan stones round them are the map's."""
    from sprite_profile import sprite_indices
    idx = sprite_indices(sheet, sprite)
    keep = [[v is not None and (v >> 4) in (3, 5, 6) for v in row] for row in idx]
    h, w = len(keep), len(keep[0])
    outside = [[False] * w for _ in range(h)]
    todo = [(x, y) for x in range(w) for y in (0, h - 1)] + [(x, y) for y in range(h) for x in (0, w - 1)]
    while todo:
        x, y = todo.pop()
        if 0 <= x < w and 0 <= y < h and not keep[y][x] and not outside[y][x]:
            outside[y][x] = True
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    plan = PAD if sprite in PAD_SPRITES else HOUSING        # (the floor between them is the map's too)
    return [[(keep[y][x] or not outside[y][x]) and inside(plan, x + 0.5 - 12.0, 14.0 - y - 0.5) for x in range(w)]
            for y in range(h)]


def whole_mask(sheet):
    mask = [[False] * 72 for _ in range(84)]
    for j, row in enumerate(LAYOUT):
        for i, sprite in enumerate(row):
            part = object_mask(sheet, sprite)
            for y in range(28):
                for x in range(24):
                    if part[y][x]:
                        mask[28 * j + y][24 * i + x] = True
    return mask


def build():
    options = k.args()
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    k.reset()
    m = materials()
    whole = build_whole(m)
    print("whole panel: %d triangles, %d objects" % (mk.triangles(whole), len(whole)))
    bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
    sheet = os.path.join(options["check"], "enemy_2.png") if "check" in options else None
    if sheet:
        sys.path.insert(0, os.path.join(HERE, "..", ".."))
        mk.compare("whole (2 279 281 283 / 245 169 207 / 273 275 277)", mk.coverage(whole, 72, 84), whole_mask(sheet))
    if "preview" in options:
        mk.preview(options["preview"] + "pads_whole", whole, size=(72, 84), scale=8, distance=2.2)
    if "whole" in options:  # the uncut panel, for looking at
        mk.export(whole, options["whole"])
    for name, sprite, box in PIECES:
        if only and name not in only:
            continue
        pieces = [p for p in (cut(src, box, m["seam"]) for src in whole) if p is not None]
        mk.transform(pieces, Matrix.Translation((-(box[0] + box[1]) / 2, -(box[2] + box[3]) / 2, 0)))
        triangulate(pieces)
        bpy.context.view_layer.update()
        for src in whole:
            src.hide_render = True
        if sheet:
            mk.compare("%s (2 %d)" % (name, sprite), mk.coverage(pieces, 24, 28), object_mask(sheet, sprite))
        mk.report(name, pieces, os.path.join(out, name + ".glb"))
        if "preview" in options:
            mk.preview(options["preview"] + name, pieces)
        for obj in pieces:
            bpy.data.objects.remove(obj)
        for src in whole:
            src.hide_render = False


if __name__ == "__main__":
    build()
