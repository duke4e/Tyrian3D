"""The blue-grey gun emplacement in the fortress of SAVARA, SAVARA IV, SAVARA Y and SAVARA (episode 5), also DIG
SITE and REEF (sheet F sprites 43 above 81 above 119, 2x2 each: one 24 x 84 picture; ground layer; enemies 171,
172, 173 and their episode 6 copies; the animations 43 45 45 43, 81 83 83 81, 119 121 121 119), polished
(2026-10-19; it replaces wave3_s.py's silo_whole() and its pieces, pixel-painted slabs). models.cfg: model
gun_silo_43 / gun_silo_81 / gun_silo_119 / gun_silo_83 / gun_silo_121 ... origin; sprite f 43 gun_silo_43 yaw=0,
sprite f 81 gun_silo_81 yaw=0, sprite f 119 gun_silo_119 yaw=0, frame f 83 gun_silo_83, frame f 121 gun_silo_121.
The levels stack the three exactly (SAVARA's events 104 and 216, SAVARA Y's 2036, episode 5's 3492 and 4024: 43
at y - 56, 81 at y - 28, 119 at y, the same x; only SAVARA IV sets 43 six pixels right and six down, as its
sprite is drawn there too).

As the sprites draw it, from the top of the picture: the fortress' roof (rows 0-6) and its walls either side are
the map's (SAVARA's bay tiles 342 / 352 / 362, or the wreck 326 / 336 / 346 that the 3D view's erasures turn into
them), and so are the grey apron and the grating in front (rows 48-83 round the gun); the emplacement is what stands
in the bay: two tall blue armour blocks (columns 3-6 and 19-22 of rows 7-16) with a cyan lamp each, between them
a grey housing whose flat top (rows 9-13) breaks into a front sloping down the screen (rows 14-27), a blue panel and
a grey hatch on the slope and two blue light strips at its foot; the bay itself black, blue pillars in its corners
(rows 29-35 and 41-47); in it the gun's cradle, a blue cross bar with two cyan lamps braced back to the housing
and across to the right pillar (rows 36-47), and the gun lying in it pointing down the screen, its barrel with a
blue collar (rows 51-52) out over the apron to the muzzle ring round a dark bore (rows 56-61).

The second frames fire: 45 is 43 again; in 83 the gun has recoiled up the screen (its collar 2 rows up, its muzzle
4 rows, out of 119 into 83) and in 121 a flame bursts from it (ramp 7 from red to white-yellow, rows 57-66). So the
emplacement is built whole twice, cold and firing (the barrel back RECOIL pixels and a flame of three layers, the
hot ones inside, glowing), and each cut along the sprites' edges (polish_redjet.py's method, polish_arch.py's
cut(): the pieces keep the whole's shading across the cuts) into its three pieces, each moved so its sprite's
centre is its origin: cold 43 / 81 / 119 and firing 83 / 121 (45, like 43, needs no model of its own; the cut
leaves the top piece unchanged).

The bay is black in the sprite: a dark floor plate covers it (and hides what the map paints there), so the gun
lies over a dark pit as drawn; the gun points down the screen rising a little (GUN_RISE), so the game's slanted
camera looks into its bore.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up from the ground (z = 0); the
whole's origin is the middle sprite's centre (column c of the picture is x = c + 0.5 - 12, row r is y = 41.5 - r).

Replaces wave3_s.py's gun silo: remove SILO, silo_painter(), silo_whole(), silo_piece() and the s.pieced("gun_silo",
...) call (and wave3_s_art.py's SILO_A and SILO_B, which nothing else uses), so that it doesn't overwrite these
models.

The model critic's finding (2026-12-22, marks 4.8: "plain blue bricks"; of 119 "only the small muzzle is here"): the
armour blocks are pods now, round ended and round topped, in dark clamps on pylons, joined to the housing by
trunnions; the housing's sides slant in above a shoulder, its panel, hatch and strip are plates in light borders and
its back has a ribbed vent; the bay's pillars are clamps whose tops slant in towards the gun, on dark feet with stays,
the floor is laid with plates; the cross bar is round ended and lies on a turning collar with trunnions either side of
the gun. The greys and blues are less metal: the game's light showed them darker than the sprite. The flame's glow (it
was 1.8 to 3.4) is at most 1.5, its colours do the rest.

The map's ground stays the map's (the user, 2026-12-22): a gun port before the bay (the grey apron and the grating of
rows 49-67), put in that day, is out again: pixel for pixel the fortress wall of the map's tiles (342 / 352 / 362, 326
/ 336 / 346), and a piece of it in a model never matches the tile beside it. So that the muzzle doesn't hang loose out
there the emplacement carries it itself (rest()): a slide under the barrel from the breech out before the bay, braced by
two struts from the bay floor's front edge, a clamp round the barrel on it; the muzzle brake has a dark groove round it.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes of the
pieces against the emplacement's own pixels, written below, and of the whole), --preview <prefix> (the wholes' and
each piece's top and 3/4 views).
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


def XE(c):
    """The left edge of the picture's column c."""
    return c - 12.0


def YE(r):
    """The top edge of the picture's row r."""
    return 42.0 - r


# The pieces: (name, sprite, the rows of the picture it covers, firing).
PIECES = [("gun_silo_43", 43, 0, False), ("gun_silo_81", 81, 28, False), ("gun_silo_119", 119, 56, False),
          ("gun_silo_83", 83, 28, True), ("gun_silo_121", 121, 56, True)]

# The emplacement's own pixels in the 24 x 84 picture (the fortress round it left out), by rows: (first row, last
# row, [(first column, last column), ...]).
OWN = [(7, 16, [(3, 6), (19, 22)]), (9, 27, [(7, 17)]), (25, 48, [(1, 22)]), (49, 55, [(10, 12)]),
       (56, 61, [(9, 13)])]
# Firing: the muzzle 4 rows up (rows 52-55 of 83), the flame below it (rows 57-66 of 121).
OWN_FIRING = OWN[:3] + [(49, 51, [(10, 12)]), (52, 55, [(9, 13)]), (57, 62, [(9, 13)]), (63, 64, [(10, 13)]),
                        (65, 66, [(10, 12)])]


ARMOUR = [(XE(3), XE(7)), (XE(19), XE(23))]  # the blue pods' x (rows 7-16)
ARMOUR_Y = (YE(17), YE(7))
ARMOUR_Z, ARMOUR_R = 5.9, (2.1, 4.1)         # a pod's axis height, its half-width and half-height
ARMOUR_TOP = ARMOUR_Z + ARMOUR_R[1]
ARMOUR_BANDS = (0.27, 0.73)                  # its dark clamps (shares of its length)
HOUSING_X = (XE(7), XE(18))
HOUSING_BACK, HOUSING_EDGE, HOUSING_FOOT = YE(9), YE(14), YE(27) + 0.3   # its top from back to edge, its slope's foot
HOUSING_TOP, HOUSING_FOOT_Z = 9.3, 2.9
BAY = (XE(1), XE(23), YE(48) - 0.5, YE(25))                       # the dark floor
HOUSING_SHOULDER, HOUSING_LEAN = 0.45, 1.5      # where its sides begin to slant in (share of its height), how far
# The clamps in the bay's corners: x, y, the height of their outer and of their inner edge (their tops slant inward).
PILLARS = [((XE(1), XE(4.6)), (YE(36), YE(29)), 7.0, 4.6), ((XE(19.4), XE(23)), (YE(36), YE(29)), 7.0, 4.6),
           ((XE(1), XE(5.4)), (YE(48), YE(41)), 6.4, 3.9), ((XE(18.8), XE(23)), (YE(48), YE(41)), 6.4, 3.9)]
COLLAR_AT, COLLAR_R = (XE(11) + 0.5, YE(43.4)), 3.7                 # the turning collar the gun sits on: middle, radius
# The barrel's own rest before the bay (clear of the collar and the muzzle brake, cold and recoiled): the slide under the
# barrel (its rows), the clamp round the barrel on it (its row, half length, how far it stands out), the feet of the
# struts that brace the slide's end (x from the gun's axis, y, z) on the bay floor's front edge.
SLIDE_ROWS = (47.5, 53.0)
CLAMP_ROW, CLAMP_HALF, CLAMP_OUT = 50.2, 0.6, 0.65
STRUT_FOOT = (4.0, YE(47.6), 0.4)
CRADLE = (XE(7.6), XE(18), YE(44), YE(41), 2.5, 5.0)               # the cross bar (x0, x1, y0, y1, z0, z1)
CRADLE_LAMPS = [XE(8) + 0.5, XE(11) + 0.5]
GUN_X = XE(11) + 0.5        # the gun's axis
GUN_Z = 4.1                 # its height at the breech
GUN_BREECH = YE(44)         # where the barrel leaves the breech block
GUN_RISE = math.radians(8)  # the barrel rises towards the muzzle
MUZZLE_END = YE(62)         # the muzzle's front (cold)
RECOIL = 3.5                # how far the barrel goes back when it fires (83, 121)
# The barrel along its axis from the breech (distance, radius): the breech's ring, the barrel, the blue collar,
# the muzzle brake.
BARREL = [(0.0, 1.55), (0.6, 1.55), (0.9, 1.25), (6.8, 1.25), (7.0, 1.5), (9.2, 1.5), (9.4, 1.25), (12.6, 1.25),
          (13.0, 1.9), (13.3, 2.4), (13.9, 2.45), (14.1, 2.1), (14.6, 2.1), (14.8, 2.35), (16.3, 2.45), (16.9, 2.2)]
COLLAR = (6.9, 9.3)
MUZZLE_FROM = 12.8          # where the muzzle brake begins (lighter steel: the sprite's pale ring)
BORE_R = 1.15
# The flame (121) from the muzzle along the barrel, FLAME_LENGTH long, FLAME_W wide at most (half-width) and
# FLAME_H high (half-height), in three layers: (share of its length, of its width, of its height, palette index,
# glow); each inner layer shorter and narrower but a little taller, so it shows on top of the one round it, as the
# sprite's flame is hottest down its middle and at its root (rows 57-66 of the picture).
FLAME_LENGTH, FLAME_W, FLAME_H = 8.6, 2.5, 1.55
FLAME = [(1.0, 1.0, 1.0, 0x76, 1.2), (0.8, 0.72, 1.2, 0x7b, 1.4), (0.55, 0.45, 1.38, 0x7f, 1.5)]


def materials():
    glow = k.level_palette()

    def lit(name, index, strength, roughness=0.2):
        return k.material(name, palette=index, metallic=0.0, roughness=roughness, emission=glow[index],
                          emission_strength=strength)
    m = {
        "blue": k.material("silo_blue", palette=0x38, metallic=0.3, roughness=0.42),
        "deck": k.material("silo_deck", palette=0x05, metallic=0.25, roughness=0.55),
        "blue_top": k.material("silo_blue_top", palette=0x82, metallic=0.3, roughness=0.4),
        "grey": k.material("silo_grey", palette=0x07, metallic=0.3, roughness=0.48),
        "grey_top": k.material("silo_grey_top", palette=0x0a, metallic=0.3, roughness=0.45),
        "steel": k.material("silo_steel", palette=0x07, metallic=0.6, roughness=0.28),
        "muzzle": k.material("silo_muzzle", palette=0x0a, metallic=0.6, roughness=0.25),
        "dark": k.material("silo_dark", palette=0x03, metallic=0.2, roughness=0.6),
        "bore": k.material("silo_bore", palette=0x01, metallic=0.1, roughness=0.7),
        "lamp": lit("silo_lamp", 0x9d, 1.6),
        "strip": lit("silo_strip", 0x83, 0.7, 0.3),
    }
    for i, (_, _, _, index, strength) in enumerate(FLAME):
        m[("flame", i)] = lit(f"silo_flame_{index:x}", index, strength, 0.5)
    return m


def gun_axis():
    """The gun's axis: its breech point and its direction (down the screen, rising)."""
    start = Vector((GUN_X, GUN_BREECH, GUN_Z))
    d = Vector((0.0, -math.cos(GUN_RISE), math.sin(GUN_RISE)))
    return start, d


def along_x(name, x0, x1, y, z, r, mat, segments=16, edge=0.2):
    """A round bar along x, its ends' edges rounded."""
    rings = []
    for x, f in ((x0, 1 - edge / r), (x0 + edge, 1.0), (x1 - edge, 1.0), (x1, 1 - edge / r)):
        rings.append([Vector((x, y + r * f * math.cos(2 * math.pi * j / segments),
                              z + r * f * math.sin(2 * math.pi * j / segments))) for j in range(segments)])
    return k.smooth(k.loft(name, rings, mat), 40)


def armour(m):
    """The blue armour either side of the housing: a pod lying along each side, round ended and round topped, in two
    dark clamps, on a dark pylon, joined to the housing by a trunnion; a lighter plate along its back and a cyan lamp
    in a bezel at its middle."""
    y0, y1 = ARMOUR_Y
    hw, hh = ARMOUR_R
    for i, (x0, x1) in enumerate(ARMOUR):
        cx, side = (x0 + x1) / 2, (-1 if i == 0 else 1)
        rings = []
        for t, f in ((0.0, 0.42), (0.025, 0.66), (0.07, 0.84), (0.14, 0.95), (0.22, 1.0), (0.78, 1.0), (0.86, 0.95),
                     (0.93, 0.84), (0.975, 0.66), (1.0, 0.42)):
            rings.append(k.ring(y0 + (y1 - y0) * t, hw * (0.35 + 0.65 * f), hh * f, 22, z=ARMOUR_Z, x=cx, power=2.5))
        pod = k.smooth(k.loft(f"armour{i}", rings, m["blue"]), 60)
        mk.paint(pod, lambda c, n: m["blue_top"] if n.z > 0.93 else None)
        for j, t in enumerate(ARMOUR_BANDS):
            y = y0 + (y1 - y0) * t
            band = k.loft(f"clamp{i}{j}", [k.ring(y + dy, hw + g, hh + g, 22, z=ARMOUR_Z, x=cx, power=2.5)
                                           for dy, g in ((-0.55, 0.1), (-0.4, 0.3), (0.4, 0.3), (0.55, 0.1))], m["dark"])
            k.smooth(band, 40)
        pylon = mk.box(f"pylon{i}", cx - 1.35, cx + 1.35, y0 + 1.6, y1 - 1.6, 0.0, 3.6, m["dark"])
        mk.bevel(pylon, 0.3, 1, 35)
        along_x(f"trunnion{i}", *sorted((cx, HOUSING_X[i] - side * 0.8)), (y0 + y1) / 2 - 1.4, 5.4, 1.35, m["steel"])
        # The lamp (the sprite's columns 3 and 21 of row 12), on the pod's outer shoulder.
        x = cx + side * 0.75
        z = ARMOUR_Z + hh * 0.93
        mk.lathe(f"armour_bezel{i}", [(1.05, z - 0.6), (1.05, z + 0.05), (0.85, z + 0.22), (0.7, z + 0.1)],
                 (x, YE(12) - 0.5), m["dark"], 14)
        mk.dome(f"armour_lamp{i}", (x, YE(12) - 0.5), (0.68, 0.72, 0.5), z + 0.05, m["lamp"], 14, 4)


def housing_z(y):
    """The housing's top at y: flat to its edge, then the slope down to its foot."""
    if y >= HOUSING_EDGE:
        return HOUSING_TOP
    t = (HOUSING_EDGE - y) / (HOUSING_EDGE - HOUSING_FOOT)
    return HOUSING_TOP + (HOUSING_FOOT_Z - HOUSING_TOP) * t


def housing(m):
    """The housing: a casing on a darker foot, its sides slanting in above the shoulder, its flat back rounding over
    the edge into the slope down the screen; on the slope a blue armour plate in a light border, a grey hatch with a
    handle and a blue strip; on its back a ribbed vent; two light strips at its foot."""
    x0, x1 = HOUSING_X
    rings = []
    # Its cross-sections from the foot of the slope to its back (y, how much of its height).
    for y, f in ((HOUSING_FOOT, 1.0), (HOUSING_FOOT + 0.5, 1.0), (HOUSING_EDGE - 1.4, 1.0), (HOUSING_EDGE + 0.1, 0.975),
                 (HOUSING_EDGE + 1.0, 1.0), (HOUSING_BACK - 1.5, 1.0), (HOUSING_BACK - 0.6, 0.94), (HOUSING_BACK, 0.8)):
        h = housing_z(y) * f
        lean = HOUSING_LEAN * h / HOUSING_TOP
        shoulder = h * HOUSING_SHOULDER
        rings.append([Vector(p) for p in ((x0, y, 0.0), (x1, y, 0.0), (x1, y, shoulder), (x1 - lean, y, h),
                                          (x0 + lean, y, h), (x0, y, shoulder))])
    body = k.loft("housing", rings, m["grey"])
    mk.bevel(body, 0.4, 2, 25)
    mk.shade(body, 35)
    mk.paint(body, lambda c, n: m["grey_top"] if (n.z > 0.95 and c.y > HOUSING_EDGE - 0.6) or
             (0.35 < n.z < 0.9 and n.x < -0.3) else None)
    foot = mk.box("housing_foot", x0 - 0.35, x1 + 0.35, HOUSING_FOOT + 1.2, HOUSING_BACK + 0.1, 0.0, 1.5, m["dark"])
    mk.bevel(foot, 0.3, 1, 35)
    # The vent on its back: three ribs across.
    for i in range(3):
        y = HOUSING_EDGE + 1.35 + 1.15 * i
        rib = mk.box(f"vent{i}", x0 + 3.2, x1 - 3.2, y - 0.32, y + 0.32, HOUSING_TOP - 0.3, HOUSING_TOP + 0.4, m["steel"])
        mk.bevel(rib, 0.25, 2, 35)
        mk.shade(rib, 35)

    def on_slope(name, c0, c1, r0, r1, mat, proud=0.18):
        xa, xb = XE(c0) + 0.15, XE(c1) - 0.15
        ya, yb = YE(r1) + 0.15, YE(r0) - 0.15
        rise = (HOUSING_TOP - HOUSING_FOOT_Z) / (HOUSING_EDGE - HOUSING_FOOT)  # the slope: dz per pixel up the screen

        def top(x, y):
            return HOUSING_TOP + rise * (y - HOUSING_EDGE) + proud
        plate = mk.wedge(name, [(xa, ya), (xb, ya), (xb, yb), (xa, yb)], 0.0, top, mat,
                         bottom=lambda x, y: top(x, y) - 0.8)
        mk.bevel(plate, 0.14, 2, 30)
        mk.shade(plate, 35)
        return plate
    on_slope("panel_border", 8.1, 13.1, 17.6, 25.3, m["blue_top"], 0.3)
    on_slope("panel", 8.6, 12.6, 18.1, 24.8, m["blue"], 0.75)
    on_slope("hatch_border", 13.5, 17.0, 20.5, 25.3, m["grey_top"], 0.25)
    on_slope("hatch", 13.9, 16.6, 20.9, 24.9, m["steel"], 0.6)
    on_slope("handle", 14.5, 16.0, 22.4, 23.2, m["dark"], 1.0)
    on_slope("strip", 13.5, 17.0, 17.6, 19.6, m["blue_top"], 0.45)
    # Light strips along its foot (row 26).
    for i, (c0, c1) in enumerate(((8, 12), (14, 18))):
        bar = mk.box(f"foot_light{i}", XE(c0) + 0.1, XE(c1) - 0.1, HOUSING_FOOT - 0.55, HOUSING_FOOT + 0.25, 0.0,
                     HOUSING_FOOT_Z * 0.55, m["strip"])
        mk.bevel(bar, 0.12, 1, 35)


def bay(m):
    """The bay's dark floor in a low kerb, plates laid on it; the blue clamps in its corners: each a block on a dark
    foot, its top slanting in towards the gun, a lighter plate on it; a cyan lamp on the upper right one."""
    x0, x1, y0, y1 = BAY
    floor = mk.box("bay_floor", x0, x1, y0, y1, 0.0, 0.12, m["dark"])
    mk.bevel(floor, 0.05, 1, 35)
    for i, (xa, xb) in enumerate(((x0, x0 + 0.7), (x1 - 0.7, x1))):
        kerb = mk.box(f"kerb{i}", xa, xb, y0 + 0.2, y1, 0.0, 1.3, m["deck"])
        mk.bevel(kerb, 0.25, 1, 35)
    for i, (r0, r1) in enumerate(((28.4, 32.6), (33.0, 37.2), (37.6, 40.6))):
        for j, (c0, c1) in enumerate(((5.4, 11.3), (11.7, 18.6))):
            tile = mk.box(f"tile{i}{j}", XE(c0), XE(c1), YE(r1), YE(r0), 0.0, 0.42, m["deck"])
            mk.bevel(tile, 0.2, 1, 35)
    for i, ((px0, px1), (py0, py1), outer, inner) in enumerate(PILLARS):
        left = px0 < 0
        za, zb = (outer, inner) if left else (inner, outer)

        def top(x, y, px0=px0, px1=px1, za=za, zb=zb):
            return za + (zb - za) * (x - px0) / (px1 - px0)
        block = mk.wedge(f"pillar{i}", [(px0, py0), (px1, py0), (px1, py1), (px0, py1)], 1.4, top, m["blue"])
        mk.bevel(block, 0.6, 3, 35)
        mk.shade(block, 35)
        g = 0.85
        plate = mk.wedge(f"pillar_plate{i}", [(px0 + g, py0 + g), (px1 - g, py0 + g), (px1 - g, py1 - g), (px0 + g, py1 - g)],
                         1.4, lambda x, y: top(x, y) + 0.35, m["blue_top"])
        mk.bevel(plate, 0.25, 1, 35)
        mk.shade(plate, 35)
        joint = mk.box(f"pillar_foot{i}", px0 + 0.3, px1 - 0.3, py0 + 0.3, py1 - 0.3, 0.0, 1.8, m["dark"])
        # A stay from the clamp in to the floor, a round knuckle where it is hinged.
        xk = px1 - 0.2 if left else px0 + 0.2
        ym = (py0 + py1) / 2
        k.smooth(mk.tube(f"stay{i}", [(xk, ym, 3.0), (xk + (2.0 if left else -2.0), ym, 0.5)], 0.6, m["steel"], 8), 50)
        joint.name = f"pillar_foot{i}"
    x = PILLARS[1][0][0] + 1.3
    z = PILLARS[1][3] + (PILLARS[1][2] - PILLARS[1][3]) * 1.3 / (PILLARS[1][0][1] - PILLARS[1][0][0])
    mk.dome("pillar_lamp", (x, YE(29) - 1.3), (0.65, 0.65, 0.5), z + 0.2, m["lamp"], 12, 4)


def cradle(m):
    """The gun's cradle: a turning collar (a dark drum with a blue ring) on the bay's floor, on it the blue cross bar
    with round ends and two cyan lamps, trunnions either side of the gun; two arms back to the housing's foot, a brace
    across to the right clamp."""
    x0, x1, y0, y1, z0, z1 = CRADLE
    r = COLLAR_R
    drum = mk.lathe("collar_drum", [(r + 0.35, 0.0), (r + 0.35, 0.7), (r, 1.0), (r, 1.9), (r - 0.4, 2.2), (r - 0.9, 2.2),
                                    (r - 1.1, 1.9), (0.1, 1.9)], COLLAR_AT, m["steel"], 28)
    k.smooth(drum, 35)
    mk.paint(drum, lambda c, n: m["blue_top"] if 1.0 < c.z and math.hypot(c.x - COLLAR_AT[0], c.y - COLLAR_AT[1]) > r - 1.15
             and n.z > 0.3 else m["dark"] if c.z < 1.0 or n.z > 0.9 else None)
    ym, half = (y0 + y1) / 2, (y1 - y0) / 2
    rings = []
    for x, f in ((x0, 0.55), (x0 + 0.3, 0.85), (x0 + 0.9, 1.0), (x1 - 0.9, 1.0), (x1 - 0.3, 0.85), (x1, 0.55)):
        rings.append([Vector((x, ym + half * f * u, (z0 + z1) / 2 + (z1 - z0) / 2 * f * v))
                      for u, v in (mk.superellipse_point(2 * math.pi * j / 20, 3.0) for j in range(20))])
    bar = k.smooth(k.loft("cradle", rings, m["blue"]), 50)
    mk.paint(bar, lambda c, n: m["blue_top"] if n.z > 0.85 else None)
    for i, (xa, xb) in enumerate(((GUN_X - 3.0, GUN_X - 1.7), (GUN_X + 1.7, GUN_X + 3.0))):
        along_x(f"gun_trunnion{i}", xa, xb, ym - 0.4, 4.0, 1.75, m["steel"], 18)
    for i, x in enumerate(CRADLE_LAMPS):
        mk.dome(f"cradle_lamp{i}", (x - (0.6 if i else 0.0), YE(43) - 0.5 + 1.2), (0.55, 0.5, 0.35), z1 - 0.1, m["lamp"], 12, 4)
    for i, (x, r) in enumerate(((XE(9) + 0.6, 0.8), (XE(14) + 0.5, 0.8), (XE(16) + 0.5, 0.6))):
        arm = mk.smooth_tube(f"arm{i}", [(x, y1 - 0.3, z1 - 0.8, r), (x, YE(39), z1 - 0.2, r), (x, YE(36.5), 3.6, r),
                                         (x, HOUSING_FOOT - 0.2, HOUSING_FOOT_Z * 0.8, r)], m["blue"], 10)
        k.smooth(arm, 60)
        sleeve = mk.tube(f"arm_sleeve{i}", [(x, YE(39.6), z1 - 0.3), (x, YE(38.2), z1 - 0.35)], r + 0.32, m["steel"], 12)
        k.smooth(sleeve, 40)
    brace = mk.smooth_tube("brace", [(x1 - 0.4, YE(39), z1 - 0.6, 0.5), (XE(19), YE(39), z1 - 0.3, 0.5),
                                     (XE(20.5), YE(41) - 0.3, PILLARS[3][3] - 0.2, 0.5)], m["blue"], 10)
    k.smooth(brace, 60)


def rest(m):
    """What carries the barrel out before the bay: a slide under it from the breech block, a clamp round the barrel on the
    slide, and two struts from shoes on the bay floor's front edge to the slide's end."""
    start, d = gun_axis()

    def on_axis(row):
        return start + d * ((GUN_BREECH - YE(row)) / math.cos(GUN_RISE))
    up = Vector((0.0, math.sin(GUN_RISE), math.cos(GUN_RISE)))
    at = on_axis(CLAMP_ROW)
    side = Vector((1.0, 0.0, 0.0))
    seg, r = 20, 1.25
    rings = [[at + d * t + (side * math.cos(2 * math.pi * j / seg) + up * math.sin(2 * math.pi * j / seg)) * (r + out)
              for j in range(seg)] for t, out in ((-CLAMP_HALF, 0.05), (-CLAMP_HALF + 0.2, CLAMP_OUT),
                                                  (CLAMP_HALF - 0.2, CLAMP_OUT), (CLAMP_HALF, 0.05))]
    k.smooth(k.loft("rest_clamp", rings, m["grey_top"]), 40)
    for i, s in enumerate((-1, 1)):
        x, y, z = STRUT_FOOT
        foot = Vector((GUN_X + s * x, y, z))
        head = on_axis(SLIDE_ROWS[1] - 0.7) + side * (s * 0.75) - up * 1.8
        k.smooth(mk.tube(f"rest_strut{i}", [tuple(foot), tuple(head)], 0.55, m["steel"], 10), 50)
        mk.ball(f"rest_joint{i}", tuple(head), (0.7, 0.7, 0.7), m["grey_top"], 12, 6)
        shoe = mk.box(f"rest_shoe{i}", foot.x - 0.95, foot.x + 0.95, y - 0.6, y + 1.3, 0.0, 1.05, m["dark"])
        mk.bevel(shoe, 0.3, 2, 35)
        mk.shade(shoe, 35)
    a, b = (on_axis(row) - up * 1.75 for row in SLIDE_ROWS)
    slide = [[p + side * u + up * v for u, v in ((-0.8, -0.45), (0.8, -0.45), (0.8, 0.6), (-0.8, 0.6))] for p in (a, b)]
    bar = k.loft("rest_slide", slide, m["dark"])
    mk.bevel(bar, 0.15, 1, 35)
    mk.shade(bar, 35)


def gun(m, firing):
    """The gun: the breech block in the cradle, the barrel (back RECOIL when firing) with its blue collar and the
    muzzle brake round a dark bore; when firing, the flame from the muzzle."""
    start, d = gun_axis()
    if firing:
        start = start - d * RECOIL
    # The breech block, fixed in the cradle (the barrel slides back through it).
    breech = mk.box("breech", GUN_X - 1.9, GUN_X + 1.9, YE(48), CRADLE[2] + 0.4, GUN_Z - 1.9, GUN_Z + 1.5, m["steel"])
    mk.bevel(breech, 0.45, 3, 35)
    mk.shade(breech, 35)
    mk.paint(breech, lambda c, n: m["grey_top"] if n.z > 0.85 else None)
    length = (Vector((GUN_X, MUZZLE_END, 0)) - Vector((GUN_X, GUN_BREECH, 0))).length / math.cos(GUN_RISE)
    scale = length / BARREL[-1][0]
    profile = [(t * scale, r) for t, r in BARREL]
    # A frame along the axis.
    side = Vector((1, 0, 0))
    up = Vector((0.0, math.sin(GUN_RISE), math.cos(GUN_RISE)))
    seg = 24

    def ring(t, r):
        c = start + d * t
        return [c + (side * math.cos(2 * math.pi * j / seg) + up * math.sin(2 * math.pi * j / seg)) * r
                for j in range(seg)]
    rings = [ring(t, r) for t, r in profile]
    # Into the bore: the muzzle's face turns in and down the bore.
    t_end = profile[-1][0]
    rings.append(ring(t_end - 0.05, BORE_R + 0.15))
    rings.append(ring(t_end - 0.2, BORE_R))
    rings.append(ring(t_end - 1.8, BORE_R * 0.95))
    barrel = k.loft("barrel", rings, m["steel"], end_point=tuple(start + d * (t_end - 1.8)))
    collar = (COLLAR[0] * scale, COLLAR[1] * scale)

    def pick(c, n):
        t = (Vector(c) - start).dot(d)
        radial = (Vector(c) - (start + d * t)).length
        if t > t_end - 2.2 and radial < BORE_R + 0.08:  # down the bore
            return m["bore"]
        if collar[0] < t < collar[1]:
            return m["blue"]
        if 14.02 * scale < t < 14.68 * scale:           # the groove round the muzzle brake
            return m["dark"]
        if t > MUZZLE_FROM * scale:
            return m["muzzle"]
        return None
    mk.paint(barrel, pick)
    k.smooth(barrel, 45)
    if firing:
        mouth = start + d * (t_end - 0.4)
        seg = 14
        for i, (reach, wide, tall, _, _) in enumerate(FLAME):
            end = FLAME_LENGTH * reach
            rings = []
            count = 12
            for j in range(1, count):
                t = j / count
                # Out of the bore, widest a quarter along, then to a point; the inner layers to their own tips.
                w = FLAME_W * (0.6 + 0.4 * math.sin(math.pi * min(1.0, t / 0.3) / 2)) * \
                    (1 - (max(0.0, t - 0.3) / 0.7) ** 1.6) ** 0.7
                w = max(0.05, w * wide)
                h = max(0.05, FLAME_H * tall * min(1.0, w / (FLAME_W * wide)) ** 0.6)
                c = mouth + d * (end * t)
                ring = []
                for q in range(seg):
                    a = 2 * math.pi * q / seg
                    u = math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a))
                    ring.append(c + side * (w * u) + up * (h * math.sin(a)))
                rings.append(ring)
            cone = k.loft(f"flame{i}", rings, m[("flame", i)], start_point=tuple(mouth - d * 0.2),
                          end_point=tuple(mouth + d * end))
            k.smooth(cone, 70)


def build_whole(m, firing):
    armour(m)
    housing(m)
    bay(m)
    cradle(m)
    rest(m)
    gun(m, firing)
    whole = mk.meshes()
    for obj in whole:
        mk.apply(obj)
    return whole


def own_mask(r0, rows=28, firing=False):
    mask = [[False] * 24 for _ in range(84)]
    spans_by_row = OWN_FIRING if firing else OWN
    for first, last, spans in spans_by_row:
        for r in range(first, last + 1):
            for c0, c1 in spans:
                for c in range(c0, c1 + 1):
                    mask[r][c] = True
    return mask[r0:r0 + rows]


def build():
    options = k.args()
    out = mk.outdir(options)
    for firing in (False, True):
        k.reset()
        m = materials()
        whole = build_whole(m, firing)
        state = "firing" if firing else "cold"
        print("whole emplacement (%s): %d triangles, %d objects" % (state, mk.triangles(whole), len(whole)))
        bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
        if "check" in options and not firing:
            mk.compare("whole (43 + 81 + 119, the emplacement's own pixels)", mk.coverage(whole, 24, 84, (0.0, 0.0)),
                       own_mask(0, 84))
        if "preview" in options:
            mk.preview(options["preview"] + "gun_silo_whole_" + state, whole, size=(24, 84), scale=6, distance=1.8)
        for name, sprite, r0, piece_firing in PIECES:
            if piece_firing != firing:
                continue
            y1 = 42.0 - r0
            box = (-12.0, 12.0, y1 - 28.0, y1)
            pieces = [p for p in (cut(src, box, m["dark"]) for src in whole) if p is not None]
            mk.transform(pieces, Matrix.Translation((0, -(y1 - 14.0), 0)))
            bpy.context.view_layer.update()
            for src in whole:
                src.hide_render = True
            if "check" in options:
                mk.compare("%s (F %d)" % (name, sprite), mk.coverage(pieces, 24, 28), own_mask(r0, firing=firing))
            mk.report(name, pieces, os.path.join(out, name + ".glb"))
            if "preview" in options:
                mk.preview(options["preview"] + name, pieces)
            for obj in pieces:
                bpy.data.objects.remove(obj)
            for src in whole:
                src.hide_render = False


if __name__ == "__main__":
    build()
