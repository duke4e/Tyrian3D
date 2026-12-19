"""The companion ships and big cannons: 2x2 sprites of the power-ups sheet (24 x 28 pixels), seen beside
the player's ship.

- sk_warfly (sprite 87): Companion Ship Warfly, a red flying wing with a glass dome and a glowing engine
- sk_frontblaster (83): MicroSol FrontBlaster (I and II) and BattleShip-Class Firebomb, a white
  horseshoe craft, red lamps on its shoulders and arms, a bronze beak in the middle
- sk_gerund (49): Companion Ship Gerund, a round steel-blue craft with a big glass eye, curved fins
  and rounded wings
- sk_indigo (45): Protron Cannon Indigo, two teal crystal shields on curved legs round a small hull
- sk_quicksilver (47): Companion Ship Quicksilver, a blue fighter between two pods with glowing tips
- sk_tangerine (85): Protron Cannon Tangerine, a grey beetle with white arms curving down into claws
  with red lamps and bronze tips, a bronze keel in the middle
- sk_beno (43): Beno Wallop Beam and Beno Protron System -B- (and the unnamed sidekicks 33-37 that
  share the sprite), a long grey cannon with a glowing muzzle lying in a slot of a purple disc
  2026-12-19, the critic's finding ("the cannon's barrel is dark olive-grey (brightness about 0.29) where the
  sprite's is bright silver steel (0.45), and the disc is a darker purple (0.25 against 0.39); the muzzle's red,
  yellow and white heat is a thin orange rim"): the barrel was 0x08 and the disc 0x57 at metallic 0.35-0.45 and
  roughness about 0.2, which the game's light shows dark and greyed. Now the barrel is silver (0x0c, matt), its
  rings dark steel (0x06: the sprite's bands across the barrel are dark), the disc lilac (0x59, its tongue 0x5b,
  its fins 0x5c, its groove and slot 0x54; matt, glowing 0.25 in their own colour); the muzzle is a red-hot cap
  over the barrel's last pixel and a half (glowing 1.0, dark red at its very end, a yellow-hot patch on its top
  where the sprite's row 1 is yellow; the old one was a rim 0.8 long and a white disc of strength 2.8 on the end
  face, which the camera does not see). Shape, size and place as before but for the cap; 10 materials.

Pixel (column c, row r) covers x = c - 12 .. c - 11, y = 13 - r .. 14 - r (sx, sy with large=True).
Run: Blender -b --factory-startup -P sidekicks_ships.py -- [--only ...] [--preview <dir>] [--check <sheets dir>]
"""
import math
import os
import sys

from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sidekick_kit as s  # noqa: E402
from sidekick_kit import k, model  # noqa: E402


def mirrored(points, axis):
    """Points of a left half mirrored to the right across x = axis (reversed, so an outline runs on)."""
    return [(2 * axis - x, y) for x, y in reversed(points)]


# --- Armour in plates (the FrontBlaster and the Tangerine) -----------------------------------------

def plate(name, outline, z0, z1, mat, bevel=0.22):
    """A flat armour plate: the outline raised from z0 to z1, its edges chamfered (one flat bevel)."""
    return s.slab(name, outline, z0, z1, mat, bevel=bevel, segments=1, smooth_angle=20)


def block(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.18):
    return plate(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat, bevel)


def faceted(name, outline, a, b, z0, zs, mats):
    """A body of flat facets: straight sides from z0 to zs over the outline, then a facet from each of its edges up
    to a ridge from a to b ((x, y, z) each; a corner goes to the ridge's nearer end). mats: the facets looking left
    (-x), right, up the screen and down it, and the sides."""
    outline = s.ccw(outline)
    n = len(outline)
    verts = ([Vector((x, y, z0)) for x, y in outline] + [Vector((x, y, zs)) for x, y in outline] +
             [Vector(a), Vector(b)])

    def end(i):
        point = Vector(outline[i])
        return 2 * n if (point - Vector(a[:2])).length <= (point - Vector(b[:2])).length else 2 * n + 1
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        faces.append((n + i, n + j, end(i)) if end(i) == end(j) else (n + i, n + j, end(j), end(i)))
    faces.append(tuple(reversed(range(n))))
    obj = k.mesh_object(name, verts, faces, mats[0])
    k.recalc_normals(obj)
    for mat in mats[1:]:
        obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        normal = poly.normal
        if normal.z < 0.2:
            poly.material_index = 4
        elif abs(normal.x) >= abs(normal.y):
            poly.material_index = 0 if normal.x < 0 else 1
        else:
            poly.material_index = 2 if normal.y > 0 else 3
    return obj


def set_lamp(name, plate_obj, cx, cy, size, top, lamp, frame):
    """A square lamp set into a plate (its top at `top`): a square recess cut into the plate, a dark frame in it and
    the lamp inside the frame, a little under the plate's top."""
    half = size / 2
    s.cut(plate_obj, k.box(name + "_cut", (cx, cy, top), (size, size, 1.2)))
    return [block(name + "_frame", cx - half, cx + half, cy - half, cy + half, top - 0.9, top - 0.32, frame, 0.0),
            block(name, cx - half + 0.28, cx + half - 0.28, cy - half + 0.28, cy + half - 0.28, top - 0.8, top - 0.12,
                  lamp, 0.12)]


# --- Warfly ---------------------------------------------------------------------------------------

@model("sk_warfly", "powerups", 87, large=True)
def warfly():
    """A red flying wing (rows 7-22, its tips at columns 3 and 20, rows 15-16): a glass dome at the
    front (columns 10-14, rows 10-12), a keel down the middle, puffed wing lobes with panels, the
    engine glowing at the tail (rows 18-21)."""
    red = s.pal("warfly", 0x47, metallic=0.35, roughness=0.25)
    light = s.pal("warfly_light", 0x4a, metallic=0.35, roughness=0.22)
    dark = s.pal("warfly_dark", 0x43, metallic=0.3, roughness=0.35)
    keel = s.pal("warfly_keel", 0x44, metallic=0.35, roughness=0.25)
    blue = s.pal("warfly_blue", 0x37, metallic=0.45, roughness=0.25)
    dome = s.pal("warfly_dome", 0x6c, metallic=0.2, roughness=0.06, glow=(120, 170, 190), strength=0.2)
    fire = s.pal("warfly_fire", 0x7a, metallic=0.0, roughness=0.3, glow=(255, 130, 20), strength=0.8)
    hot = s.light("warfly_hot", (255, 235, 120), 2.6)
    vent = s.pal("warfly_vent", 0xa3, metallic=0.3, roughness=0.4)
    ax = 0.5
    left = [(ax, 7.3), (-2.5, 4.4), (-5.5, 1.6), (-8.0, -0.4), (-9.4, -1.5), (-8.2, -3.0), (-6.6, -4.6), (-3.0, -4.9),
            (-1.4, -5.6), (-0.6, -7.4)]
    wing = left + [(ax, -8.8)] + mirrored(left[1:], ax)
    s.puff("wing", s.smooth_outline(wing, 0.8), -0.6, 2.0, red, side=0.25, power=1.7, centre=(ax, -0.6), steps=6)
    for side in (-1, 1):
        lobe = s.superellipse(0, 0, 3.9, 2.6, power=2.3, count=32)
        obj = s.puff("lobe", lobe, 0.0, 1.4, light, side=0.2, power=2.2, steps=6)
        obj.data.transform(Matrix.Translation((ax + side * 4.6, -1.2, 0.9)) @ Matrix.Rotation(math.radians(side * -35), 4, "Z"))
        ring = s.hoop("panel", (0, 0, 0), 2.6, 1.6, 0.18, dark, 32, 6)
        ring.data.transform(Matrix.Translation((ax + side * 4.8, -1.3, 2.15)) @ Matrix.Rotation(math.radians(side * -35), 4, "Z"))
        s.sphere("vent", (ax + side * 1.6, -4.4, 1.5), (0.6, 0.9, 0.4), vent, 10, 6)
        s.sphere("intake", (ax + side * 1.5, -2.6, 1.95), (0.55, 0.9, 0.35), blue, 10, 6)
    s.lathe_y("keel", [(-7.0, 0.0), (-6.6, 0.9), (-5.0, 1.3), (-1.0, 1.4), (2.0, 1.3), (3.5, 1.0), (4.2, 0.0)], keel,
              x=ax, z=0.9, squash=0.9, segments=16)
    s.sphere("dome", (ax, 2.1, 1.9), (2.4, 2.1, 1.7), dome, 24, 12)
    s.hoop("dome_ring", (ax, 2.1, 1.9), 2.35, 2.05, 0.28, dark, 32, 6)
    s.lathe_y("engine", [(-8.6, 0.0), (-8.3, 1.0), (-7.2, 1.7), (-5.6, 1.8), (-4.6, 1.2), (-4.3, 0.0)], fire, x=ax,
              z=0.9, squash=0.8, segments=20)
    s.sphere("engine_hot", (ax, -6.3, 2.0), (0.9, 1.5, 0.5), hot, 12, 8)


# --- FrontBlaster ---------------------------------------------------------------------------------

@model("sk_frontblaster", "powerups", 83, large=True)
def frontblaster():
    """A white horseshoe (columns 3-22, centred on x = 1): two shoulders (rows 3-14) with red lamps
    (rows 7-9), arms down to row 21 with red lamps (row 17), a bronze beak between the shoulders
    (columns 9-16, rows 9-17), two gun barrels at the top.
    In armour plates (2026-12-19, the critic's finding on sk_frontblaster and sk_tangerine: "smooth balloon shapes
    with no plating ... a pale grey horseshoe of two swollen arms with flat red discs laid on them and a plain tan
    cone between"; the sprite: "white-grey armour in angular plates with dark gaps between, square red lamps set
    into the plates, and banded claws with red-and-white joints"). It was two puffed shoulders, tube arms, lamps as
    flattened balls and a puffed beak. Now a dark body (the gaps) under flat chamfered plates, a side: the gun's
    strip with a bright rail under the barrel (columns 15-17), the shoulder's cap with the lamp square in a recess
    (columns 18-20 of rows 7-9), the lower shoulder along the beak's edge; the arm below it a dark joint (row 15),
    a white band (16), a red band (17) and a tapered tip (18-21); the beak a diamond of four flat facets under a
    ridge, the left ones lighter; two small blocks in the slot between the guns. The plates' greys are matt
    (roughness 0.45 and more: small flat faces mirror the sun otherwise)."""
    white = s.pal("fb_white", 0x0d, metallic=0.3, roughness=0.46)
    bright = s.pal("fb_bright", 0x0e, metallic=0.3, roughness=0.45)
    grey = s.pal("fb_grey", 0x0b, metallic=0.35, roughness=0.5)
    dark = s.pal("fb_dark", 0x02, metallic=0.3, roughness=0.55)
    bronze = s.pal("fb_bronze", 0x18, metallic=0.4, roughness=0.45)
    bronze_light = s.pal("fb_bronze_light", 0x1c, metallic=0.4, roughness=0.45)
    bronze_dark = s.pal("fb_bronze_dark", 0x14, metallic=0.35, roughness=0.5)
    lamp = s.pal("fb_lamp", 0x75, metallic=0.1, roughness=0.3, glow=(255, 30, 10), strength=1.0)
    muzzle = s.light("fb_muzzle", (255, 150, 40), 3.0)
    ax = 1.0

    def at(points):
        return [(ax + u, y) for u, y in points]
    side = [plate("body", at([(0.0, 9.7), (4.9, 9.7), (7.3, 8.9), (10.1, 6.1), (10.1, -5.0), (7.5, -8.0), (5.6, -8.0),
                              (5.6, -1.0), (2.1, 3.0), (0.0, 3.0)]), -0.8, 1.5, dark, 0.3)]
    side.append(block("gun_strip", ax + 2.0, ax + 4.6, 3.45, 9.5, 1.0, 2.7, grey))
    side.append(block("gun_rail", ax + 2.0, ax + 3.1, 3.6, 9.6, 1.0, 3.3, bright, 0.15))
    cap = plate("cap", at([(4.95, 8.6), (7.1, 8.6), (9.9, 5.9), (9.9, 3.45), (4.95, 3.45)]), 1.0, 3.0, white)
    side.append(cap)
    side += set_lamp("lamp", cap, ax + 6.75, 5.35, 2.9, 3.0, lamp, dark)
    side.append(plate("shoulder", at([(2.5, 3.1), (9.9, 3.1), (9.9, -1.0), (5.75, -1.0)]), 1.0, 2.6, grey))
    side.append(block("joint", ax + 6.3, ax + 8.9, -2.2, -0.8, 0.2, 1.9, dark, 0.0))
    side.append(block("band", ax + 5.95, ax + 9.2, -2.95, -2.05, 0.4, 2.7, bright))
    side.append(block("band_lamp", ax + 6.1, ax + 9.05, -3.95, -3.05, 0.4, 2.55, lamp))
    side.append(plate("tip", at([(5.9, -4.1), (9.15, -4.1), (9.15, -5.0), (7.3, -7.7), (5.9, -7.7)]), 0.2, 2.3, grey, 0.3))
    side.append(s.lathe_axis("gun", [(0, 0.85), (1.6, 0.75), (1.7, 0.9), (2.2, 0.9), (2.25, 0.6)], grey,
                             (ax + 2.55, 9.4, 2.7), (0, 1, 0.1), segments=14))
    side.append(s.sphere("gun_flash", (ax + 2.55, 11.7, 2.92), (0.45, 0.12, 0.45), muzzle, 10, 6))
    s.mirror(side, ax)
    faceted("beak", [(ax, 5.2), (ax + 1.4, 4.1), (ax + 3.3, 0.7), (ax + 3.3, -0.5), (ax + 1.2, -3.2), (ax, -3.9),
                     (ax - 1.2, -3.2), (ax - 3.3, -0.5), (ax - 3.3, 0.7), (ax - 1.4, 4.1)],
            (ax, 3.4, 4.2), (ax, -1.8, 3.3), 0.2, 1.7, [bronze_light, bronze, bronze, bronze_dark, bronze_dark])
    block("slot_top", ax - 0.95, ax + 0.95, 7.05, 7.95, 1.0, 2.5, grey)
    block("slot_low", ax - 0.95, ax + 0.95, 5.25, 6.15, 1.0, 2.6, white)


# --- Gerund ---------------------------------------------------------------------------------------

@model("sk_gerund", "powerups", 49, large=True)
def gerund():
    """A round steel-blue body (columns 8-16, rows 7-18, centred on x = 0.5) with a big glass eye
    (columns 10-14, rows 10-14), curved fins (columns 7 and 17, rows 8-15), rounded wings out to
    columns 3 and 21 (rows 10-15) and two exhausts below (rows 15-18)."""
    steel = s.pal("ge_steel", 0x39, metallic=0.45, roughness=0.25)
    pale = s.pal("ge_pale", 0x3c, metallic=0.5, roughness=0.18)
    dark = s.pal("ge_dark", 0x33, metallic=0.4, roughness=0.4)
    fin = s.pal("ge_fin", 0x5b, metallic=0.4, roughness=0.2)
    eye = s.pal("ge_eye", 0x66, metallic=0.3, roughness=0.05, glow=(60, 140, 200), strength=0.25)
    shine = s.light("ge_shine", (215, 240, 255), 1.6)
    exhaust = s.light("ge_exhaust", (255, 140, 40), 2.6)
    bronze = s.pal("ge_engine", 0xa4, metallic=0.4, roughness=0.3)
    ax = 0.5
    s.puff("body", s.superellipse(ax, 1.0, 4.6, 5.8, power=2.2, count=40), -1.0, 3.4, steel, side=0.3, power=2.2,
           steps=6)
    s.sphere("eye", (ax, 1.6, 2.9), (2.6, 2.6, 1.6), eye, 24, 12)
    s.hoop("eye_ring", (ax, 1.6, 2.95), 2.6, 2.6, 0.38, pale, 36, 8)
    s.sphere("eye_shine", (ax - 0.7, 2.5, 4.3), (0.8, 0.7, 0.3), shine, 10, 6)
    for side in (-1, 1):
        x = ax + side * 5.0
        wing = s.smooth_outline([(ax + side * 3.6, 3.4), (ax + side * 6.6, 2.9), (ax + side * 8.6, 1.4), (ax + side * 9.7, -0.4),
                                 (ax + side * 8.8, -1.8), (ax + side * 6.0, -2.0), (ax + side * 3.6, -1.6)], 0.8)
        s.puff("wing", wing, -0.6, 1.6, steel, side=0.3, power=1.6, centre=(ax + side * 6.4, 0.4), steps=6)
        s.tube("wing_edge", s.catmull([(ax + side * 6.0, 2.6, 1.0), (ax + side * 8.6, 1.0, 0.9),
                                       (ax + side * 8.9, -1.0, 0.7)], 0.5), 0.3, pale, 8)
        crescent = s.catmull([(x - side * 0.2, 5.6, 1.2), (x + side * 0.4, 3.4, 3.0), (x + side * 0.5, 0.4, 3.4),
                              (x + side * 0.2, -2.4, 2.6), (x - side * 0.4, -3.6, 1.2)], 0.5)
        s.tube("fin", crescent, [0.35, 0.65, 0.75, 0.6, 0.3], fin, 10, squash=1.4)
        s.lathe_axis("nozzle", [(0, 0.9), (1.6, 0.85), (2.0, 0.6)], bronze, (ax + side * 1.05, -2.6, 1.6),
                     (side * 0.08, -1, -0.1), segments=12)
        s.sphere("exhaust", (ax + side * 1.2, -4.65, 1.4), (0.5, 0.2, 0.5), exhaust, 10, 6)
    s.rbox("keel", (ax, -3.0, 1.9), (1.0, 3.2, 1.6), dark, bevel=0.4)


# --- Protron cannon Indigo ------------------------------------------------------------------------

@model("sk_indigo", "powerups", 45, large=True)
def indigo():
    """Two teal crystal shields (columns 2-10 and 15-23, rows 7-14, centred on x = 1) with raised inner
    panels, legs curving down from them (rows 15-21), a small blue hull between them (columns
    9-16, rows 10-17)."""
    teal = s.pal("in_teal", 0x84, metallic=0.35, roughness=0.12)
    panel = s.pal("in_panel", 0x87, metallic=0.35, roughness=0.08, glow=(110, 200, 210), strength=0.15)
    edge = s.pal("in_edge", 0x8c, metallic=0.4, roughness=0.1)
    deep = s.pal("in_deep", 0x81, metallic=0.35, roughness=0.2)
    blue = s.pal("in_blue", 0x37, metallic=0.45, roughness=0.25)
    pale = s.pal("in_pale", 0x3d, metallic=0.5, roughness=0.18)
    lamp = s.light("in_lamp", (140, 230, 255), 2.2)
    ax = 1.0
    shield = [(-5.0, 7.3), (-7.4, 4.9), (-9.7, 2.4), (-9.7, -1.4), (-6.5, -1.4), (-3.4, -1.0), (-1.4, 2.1), (-2.6, 4.6)]
    parts = [s.puff("shield", shield, -0.5, 2.0, teal, side=0.5, power=1.4, centre=(-5.4, 2.4))]
    inner = [(-5.2, 5.2), (-7.9, 2.4), (-7.8, 0.0), (-4.2, 0.2), (-2.9, 2.2)]
    parts.append(s.puff("panel", inner, 1.2, 3.1, panel, side=0.3, power=1.5, centre=(-5.4, 2.0)))
    parts.append(s.tube("rim", s.catmull([(-5.0, 6.7, 1.7), (-7.2, 4.6, 1.75), (-9.1, 2.4, 1.6)], 0.5), 0.32, edge, 8))
    leg = s.smooth_outline([(-8.6, -0.8), (-4.4, -0.8), (-4.4, -4.0), (-4.6, -7.4), (-5.6, -7.9), (-7.4, -6.6),
                            (-8.6, -4.4)], 0.5)
    parts.append(s.puff("leg", leg, -0.4, 2.0, teal, side=0.45, power=2.2, centre=(-6.4, -3.6)))
    parts.append(s.tube("leg_band", [(-8.4, -3.6, 1.4), (-6.5, -3.5, 2.25), (-4.6, -3.6, 1.4)], 0.3, deep, 8))
    parts.append(s.tube("leg_rib", s.catmull([(-5.4, -1.4, 2.0), (-5.4, -4.4, 2.1), (-5.8, -6.8, 1.6)], 0.5), 0.3, edge, 8))
    s.mirror(parts, ax)
    hull = s.smooth_outline([(ax, 4.2), (ax + 3.8, 0.4), (ax + 1.0, -4.0), (ax - 1.0, -4.0), (ax - 3.8, 0.4)], 0.5)
    s.puff("hull", hull, -0.3, 3.0, blue, side=0.35, power=1.8, centre=(ax, 0.2))
    s.tube("spine", s.catmull([(ax, 3.4, 2.4), (ax, 0.6, 3.15), (ax, -3.2, 2.0)], 0.5), 0.45, pale, 10)
    s.sphere("lamp", (ax, 1.0, 3.15), (0.7, 0.9, 0.35), lamp, 12, 6)


# --- Quicksilver ----------------------------------------------------------------------------------

@model("sk_quicksilver", "powerups", 47, large=True)
def quicksilver():
    """A blue fighter (columns 9-15, rows 6-18, centred on x = 0.5) with a dark canopy (rows 10-12) and
    two tail prongs with red lamps (row 17), wings out to pods (columns 3-5 and 19-21, rows 6-17) with
    glowing pink tips (rows 7-9) and red lamps (rows 12-14), small fins at the wing tips."""
    steel = s.pal("qs_steel", 0x3a, metallic=0.45, roughness=0.25)
    pale = s.pal("qs_pale", 0x3c, metallic=0.5, roughness=0.18)
    dark = s.pal("qs_dark", 0x34, metallic=0.4, roughness=0.35)
    canopy = s.pal("qs_canopy", 0x65, metallic=0.3, roughness=0.05, glow=(80, 120, 160), strength=0.2)
    tip = s.pal("qs_tip", 0x4a, metallic=0.2, roughness=0.15, glow=(255, 110, 90), strength=0.6)
    lamp = s.pal("qs_lamp", 0x77, metallic=0.1, roughness=0.1, glow=(255, 70, 10), strength=1.2)
    strut = s.pal("qs_strut", 0x56, metallic=0.4, roughness=0.3)
    engine = s.light("qs_engine", (255, 150, 50), 2.6)
    ax = 0.5
    rows = [(-4.8, 1.0, 0.8, 0.6), (-3.6, 2.4, 1.8, 0.9), (-1.8, 3.0, 2.5, 1.1), (0.5, 3.2, 2.8, 1.2), (3.0, 3.0, 2.7, 1.1),
            (4.6, 2.3, 2.2, 0.9), (6.2, 1.3, 1.4, 0.6), (7.4, 0.5, 0.7, 0.4)]
    samples = k.profile(rows, step=0.4)
    body = k.loft("body", [k.ring(y, w, 1.0, 22, x=ax, top=t, bottom=b, power=2.4, crest=0.25) for y, w, t, b in samples],
                  steel, start_point=(ax, -5.0, 0.3), end_point=(ax, 7.6, 0.3))
    k.smooth(body, 50)
    s.sphere("canopy", (ax, 2.0, 2.2), (1.6, 2.4, 1.0), canopy, 18, 10)
    s.sphere("canopy_shine", (ax - 0.4, 2.8, 3.05), (0.5, 0.7, 0.2), s.light("qs_shine", (220, 240, 255), 1.4), 8, 6)
    s.sphere("engine", (ax, -4.2, 1.3), (1.0, 0.9, 0.6), engine, 12, 6)
    for side in (-1, 1):
        px = ax + side * 8.0
        prong = s.catmull([(ax + side * 1.6, -0.5, 1.6), (ax + side * 2.0, -2.8, 1.3), (ax + side * 2.1, -4.6, 1.0)], 0.5)
        s.tube("prong", prong, [0.9, 0.8, 0.6], dark, 10)
        s.sphere("prong_lamp", (ax + side * 2.1, -4.0, 1.75), (0.55, 0.55, 0.35), lamp, 10, 6)
        wing = [(ax + side * 2.6, 3.4), (px - side * 1.0, 3.0), (px - side * 1.0, -2.6), (ax + side * 2.6, -2.2)]
        s.slab("wing", wing, 0.0, 1.0, steel, bevel=0.35)
        s.tube("wing_edge", [(ax + side * 2.8, 3.2, 1.0), (px - side * 1.2, 2.8, 1.0)], 0.3, pale, 8)
        s.slab("strut", [(ax + side * 4.6, 3.6), (ax + side * 5.4, 3.6), (ax + side * 5.4, 1.4), (ax + side * 4.6, 1.4)],
               0.8, 2.0, strut, bevel=0.25)
        s.lathe_y("pod", [(-4.4, 0.0), (-4.2, 1.0), (-3.2, 1.5), (3.8, 1.55), (4.4, 1.4)], steel, x=px, z=1.4,
                  segments=18)
        s.lathe_y("pod_tip", [(4.2, 1.42), (5.4, 1.35), (6.6, 1.0), (7.4, 0.5), (7.7, 0.0)], tip, x=px, z=1.4,
                  segments=18)
        s.sphere("pod_lamp", (px, 0.5, 2.7), (0.7, 1.6, 0.45), lamp, 12, 8)
        fin = [(px + side * 1.2, 1.4), (px + side * 3.3, -0.4), (px + side * 3.3, -1.8), (px + side * 1.2, -1.6)]
        s.slab("tip_fin", fin, 0.4, 1.3, dark, bevel=0.25)
        s.sphere("fin_lamp", (px + side * 2.9, -1.2, 1.3), (0.4, 0.5, 0.3), lamp, 8, 6)


# --- Protron cannon Tangerine ---------------------------------------------------------------------

@model("sk_tangerine", "powerups", 85, large=True)
def tangerine():
    """A grey beetle (columns 2-22, rows 3-14, centred on x = 0.5): a bronze keel down its middle
    (columns 11-13, rows 5-13), white arms from the top curving down into claws (rows 13-21) with red
    lamps (row 17) and bronze tips (rows 19-21), two gun barrels at the top (row 3-4).
    In armour plates (2026-12-19, the critic's finding on sk_frontblaster and sk_tangerine: "a dark grey blob with
    two smooth pale tubes curling down as claws and four red dots"; the sprite: angular plates with dark gaps, square
    red lamps, "banded claws with red-and-white joints and brown tips"). It was one puffed body, tube arms and
    lamps as flattened balls. Now a dark body (the gaps) under flat chamfered plates, a side: the head (rows 4-6)
    above the seam of row 7, in which a small square lamp sits at its outer end; the arm as a white rail from the
    gun down over the head to a white block (columns 15-17 of rows 8-10), the side plate beyond a gap (columns
    19-21); below the body the arm's angled plate out to the claw (rows 11-14), a dark joint (15), a white band
    (16), a red band (17), the claw's plate (18-19) and its bronze tip turned in (19-21: flat facets under a ridge);
    the keel a bronze roof of flat facets (the left lighter) with a darker nose, a grey hatch across it (rows 6-8).
    The plates' greys are matt (roughness 0.45 and more)."""
    grey = s.pal("tg_grey", 0x0a, metallic=0.35, roughness=0.5)
    wing = s.pal("tg_wing", 0x08, metallic=0.35, roughness=0.52)
    white = s.pal("tg_white", 0x0d, metallic=0.3, roughness=0.45)
    light = s.pal("tg_light", 0x0c, metallic=0.3, roughness=0.48)
    dark = s.pal("tg_dark", 0x02, metallic=0.3, roughness=0.55)
    bronze = s.pal("tg_bronze", 0x17, metallic=0.4, roughness=0.45)
    bronze_light = s.pal("tg_bronze_light", 0x1b, metallic=0.4, roughness=0.45)
    bronze_dark = s.pal("tg_bronze_dark", 0x13, metallic=0.35, roughness=0.5)
    lamp = s.pal("tg_lamp", 0x76, metallic=0.1, roughness=0.3, glow=(255, 30, 10), strength=1.0)
    ember = s.pal("tg_ember", 0x73, metallic=0.1, roughness=0.3, glow=(255, 30, 10), strength=0.45)
    muzzle = s.light("tg_muzzle", (255, 150, 40), 3.0)
    ax = 0.5

    def at(points):
        return [(ax + u, y) for u, y in points]
    side = [plate("body", at([(0.0, 9.9), (5.9, 9.9), (8.3, 7.8), (8.3, 6.2), (10.4, 6.2), (10.4, 2.9), (8.8, 1.9),
                              (7.4, 0.9), (0.0, 0.9)]), -0.8, 1.5, dark, 0.3)]
    side.append(plate("head", at([(1.9, 9.7), (5.7, 9.7), (8.0, 7.6), (8.0, 7.2), (1.9, 7.2)]), 1.0, 2.5, grey))
    side.append(block("top_lamp", ax + 6.2, ax + 7.4, 6.05, 7.1, 1.0, 2.2, ember, 0.12))
    side.append(plate("side_plate", at([(6.7, 5.9), (10.05, 5.9), (10.05, 3.3), (8.8, 2.2), (6.7, 2.2)]), 1.0, 2.2, wing))
    side.append(block("arm_rail", ax + 2.6, ax + 3.7, 5.6, 9.75, 1.0, 3.2, white, 0.15))
    side.append(block("arm_block", ax + 2.6, ax + 5.4, 3.1, 6.0, 1.0, 3.3, white))
    side.append(plate("arm", at([(2.6, 2.85), (5.4, 2.85), (7.6, 0.2), (8.5, -1.0), (6.3, -1.0), (4.6, 0.8),
                                 (2.6, 1.6)]), 0.6, 2.9, light))
    side.append(block("joint", ax + 6.5, ax + 8.4, -2.2, -0.8, 0.2, 1.9, dark, 0.0))
    side.append(block("band", ax + 6.1, ax + 8.85, -2.95, -2.05, 0.4, 2.8, white))
    side.append(block("band_lamp", ax + 6.25, ax + 8.7, -3.95, -3.05, 0.4, 2.65, lamp))
    side.append(plate("claw", at([(5.7, -4.1), (8.85, -4.1), (8.85, -5.2), (7.6, -6.5), (5.9, -6.8), (5.4, -5.4)]),
                      0.2, 2.4, grey, 0.3))
    side.append(faceted("claw_tip", at([(6.0, -5.1), (6.3, -6.9), (4.2, -7.75), (2.2, -7.9), (3.9, -6.5),
                                        (5.0, -5.5)]), (ax + 5.6, -6.2, 2.0), (ax + 3.3, -7.45, 1.1), 0.0, 0.8,
                        [bronze_light, bronze, bronze_light, bronze_dark, bronze_dark]))
    side.append(s.lathe_axis("gun", [(0, 0.9), (1.4, 0.8), (1.5, 0.95), (2.0, 0.95), (2.05, 0.6)], grey,
                             (ax + 3.1, 9.6, 2.6), (0, 1, 0.1), segments=14))
    side.append(s.sphere("gun_flash", (ax + 3.1, 11.65, 2.8), (0.45, 0.12, 0.45), muzzle, 10, 6))
    s.mirror(side, ax)
    facets = [bronze_light, bronze, bronze, bronze_dark, bronze_dark]
    faceted("keel", [(ax - 1.5, 9.1), (ax + 1.5, 9.1), (ax + 1.5, 2.9), (ax - 1.5, 2.9)], (ax, 8.5, 3.9),
            (ax, 2.9, 3.9), -0.6, 2.3, facets)
    faceted("keel_nose", [(ax - 1.5, 3.0), (ax + 1.5, 3.0), (ax + 1.4, 1.4), (ax, -0.7), (ax - 1.4, 1.4)],
            (ax, 3.0, 3.9), (ax, 0.7, 2.5), -0.6, 1.8, [bronze, bronze_dark, bronze, bronze_dark, bronze_dark])
    block("keel_slot", ax - 1.3, ax + 1.3, 9.1, 10.1, 1.0, 3.6, dark, 0.2)
    block("hatch_top", ax - 1.35, ax + 1.35, 7.05, 7.95, 2.0, 4.2, light)
    block("hatch_seam", ax - 1.4, ax + 1.4, 6.0, 7.0, 2.0, 3.95, dark, 0.0)
    block("hatch_low", ax - 1.35, ax + 1.35, 5.05, 5.95, 2.0, 4.2, white)


# --- Beno -----------------------------------------------------------------------------------------

@model("sk_beno", "powerups", 43, large=True)
def beno():
    """A purple disc (columns 2-21, rows 6-25, centred on (0, -2)) with a slot down its upper half where
    a long grey cannon lies (columns 9-15, rows 0-16, centred on x = 0.5), its muzzle glowing (rows 0-1);
    raised fins either side of the slot (columns 6-8 and 16-18, rows 9-14), a groove across the disc
    (rows 16-17) and a tongue below it (columns 9-14, rows 19-24)."""
    # (2026-12-19, see the docstring: the disc's lilacs up to two shades and the barrel's silver four shades up, matt,
    # the purples glowing a little in their own colour, which the game's warm light greys; the rings dark, as the
    # sprite's bands across the barrel are; the muzzle a glowing cap)
    def lilac(name, index, roughness):
        return s.pal(name, index, metallic=0.15, roughness=roughness, glow=k.level_palette()[index], strength=0.25)
    purple = lilac("bn_purple", 0x59, 0.5)
    light = lilac("bn_light", 0x5b, 0.5)
    pale = lilac("bn_pale", 0x5c, 0.45)
    deep = lilac("bn_deep", 0x54, 0.6)
    grey = s.pal("bn_grey", 0x0c, metallic=0.3, roughness=0.45)
    steel = s.pal("bn_steel", 0x06, metallic=0.3, roughness=0.5)
    dark = s.pal("bn_dark", 0x03, metallic=0.3, roughness=0.45)
    muzzle = s.light("bn_muzzle", (228, 62, 0), 1.0, color=(0, 0, 0), roughness=1.0)
    muzzle_tip = s.light("bn_muzzle_tip", (130, 6, 0), 0.9, color=(0, 0, 0), roughness=1.0)
    hot = s.light("bn_hot", (255, 228, 90), 1.3, color=(0, 0, 0), roughness=1.0)
    bx = 0.5
    zc = 3.4

    def disc_top(x, y):
        r2 = (x / 10.0) ** 2 + ((y + 2.0) / 10.0) ** 2
        return 0.8 + 2.6 * math.sqrt(max(0.0, 1 - r2 ** 1.2))

    disc = s.puff("disc", s.superellipse(0, -2.0, 10.0, 10.0, power=2.0, count=64), -1.0, 3.4, purple, side=0.3,
                  power=2.4)
    cutter = s.rbox("cutter", (bx, 5.6, 4.0), (7.6, 9.6, 6.0), dark, bevel=0.6)
    s.cut(disc, cutter)
    k.smooth(disc, 50)
    s.rbox("slot_floor", (bx, 5.6, 0.6), (7.2, 9.0, 0.8), deep, bevel=0.3)
    # The cannon: its breech at the disc's middle, the barrel with rings, the glowing muzzle.
    s.lathe_y("breech", [(-3.4, 0.0), (-3.2, 2.0), (-2.6, 2.6), (2.6, 2.6), (3.2, 2.3)], grey, x=bx, z=zc - 0.2,
              squash=0.9, segments=24)
    s.lathe_y("barrel", [(2.4, 2.7), (12.0, 2.95), (12.3, 3.1), (12.45, 3.0)], grey, x=bx, z=zc,
              squash=0.9, segments=28)
    for y in (11.0, 8.2, 5.4, 2.7):
        s.lathe_y("ring", [(y - 0.45, 2.85), (y - 0.3, 3.2), (y + 0.3, 3.2), (y + 0.45, 2.85)], steel, x=bx, z=zc,
                  squash=0.9, segments=28)
    # The muzzle: a red-hot cap over the barrel's end (the sprite's rows 0-1), dark red at its very end, yellow-hot
    # on its top where the sprite's row 1 is.
    s.lathe_y("muzzle", [(12.35, 3.05), (12.5, 3.25), (13.35, 3.25), (13.5, 3.05)], muzzle, x=bx, z=zc,
              squash=0.9, segments=28)
    s.lathe_y("muzzle_tip", [(13.45, 3.1), (13.8, 2.95), (14.05, 1.9), (14.1, 0.0)], muzzle_tip, x=bx, z=zc,
              squash=0.9, segments=28)
    s.sphere("muzzle_hot", (bx - 0.4, 12.95, zc + 3.25 * 0.9 - 0.15), (1.7, 0.5, 0.35), hot, 16, 8)
    s.tube("barrel_shine", [(bx - 1.2, 3.0, zc + 2.55), (bx - 1.3, 8.0, zc + 2.62), (bx - 1.3, 12.6, zc + 2.65)], 0.35,
           s.pal("bn_shine", 0x0e, metallic=0.5, roughness=0.1), 8)
    # Fins either side of the slot, the groove across the disc and the tongue below it.
    for side in (-1, 1):
        x = bx + side * 5.0
        fin = s.catmull([(x - side * 0.2, 5.4, disc_top(x, 5.4)), (x + side * 0.3, 2.8, disc_top(x, 2.8) + 0.8),
                         (x + side * 0.8, -0.6, disc_top(x, -0.6) + 0.4)], 0.5)
        s.tube("fin", fin, [0.45, 0.85, 0.5], pale, 10, squash=1.3)
    groove = [(x, -3.0 - 0.9 * (1 - (x / 9.4) ** 2), disc_top(x, -3.0 - 0.9 * (1 - (x / 9.4) ** 2)) + 0.05)
              for x in [-9.0 + 18.0 * i / 24 for i in range(25)]]
    s.tube("groove", groove, 0.35, deep, 8)
    tongue = s.superellipse(bx, -8.3, 2.8, 2.6, power=2.4, count=40)
    s.puff("tongue", tongue, 0.0, 1.0, light, side=0.3, power=2.2,
           z_fn=lambda x, y, z: z + disc_top(x, y) - 0.6)
    s.hoop("tongue_rim", (bx, -8.3, 0), 2.8, 2.6, 0.25, deep, 36, 6).data.transform(
        Matrix.Translation((0, 0, disc_top(bx, -8.3) - 0.25)))


s.run()
