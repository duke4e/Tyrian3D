"""The station of STATION and TIME WAR (sheet L: its two halves, each an axle end and four 2x2 sprites, and their damaged
looks) and TIME WAR's grey capsule (sheet L 1 3 above 39 41 above 77 79). The halves rebuilt (2026-10-23, round 38, the
quality redo) as machined parts: round 36's halves (one heightfield of each half's picture on polish_gyges_wall.Plate's
grid, painted by the sprites' shades, the damaged looks the same heightfield dented where the wreck is darker) read as
a dark noisy relief, their damaged looks as noise. The capsule is round 36's (its code below; its outline, panel
lines and paint made again 2026-12-19, see below). Round 36's models replaced wave3_z_station.py,
wave3_ap_station.py and wave2_e.py's station_end.

Where they appear (as round 36 found it): TIME WAR (episode 4) t120, event 7 (the top layer): half A, 659 (L 11) and
660 (13) at x 10 and 34, y -28, 661 (49) and 662 (51) at x 10 and 34, y 0, 663 (its axle end, 34) at x 58, y -14 (link
26); half B, 664 (its axle end, 24) at x 236, y -14, 665 (7) and 666 (9) at x 260 and 284, y -28, 667 (45) and 668 (47)
at y 0 (link 25): each half 72 x 56, its end beside the middle of its side, the ends facing each other across the
screen; t6950 event 25 makes them mortal (armour 254); the ends fire (guns 151, 152). STATION (episode 5) t3420 the
same at x 20 ... 68 and 266 ... 314, swaying up and down the screen (events 19). Every piece switches to its damaged
sprite and stays so when the station is killed (dlevel -1): 11 13 49 51 34 -> 87 89 125 127 110, 24 7 9 45 47 -> 100
83 85 121 123. The capsule: TIME WAR t110, event 15 (the sky), 653-658 at x 64 and 88 (y -56, -28, 0), and again at x
136 and 160. Half A is half B's pixels mirrored (L 11 = 9, 13 = 7, 49 = 47, 51 = 45, 34 = 24 mirrored, and so are
their damaged sprites); no other enemy shows these sprites (launched ones included).

As the sprites and their 4x upscales draw half B (its picture's columns and rows): a steel axle along its middle (row
27.5) from its end (24) at the left: a rounded knob (columns 4-7), a shaft (7-12), two flanges (12-14 and 17-19, 21
pixels tall) with a disc between them carrying a red lamp above and below (column 15, rows 19 and 36), a collar
(19-29) with red pads above and below (columns 20-23), a hub (29-33), a blue band in the neck (33-37), the housing
(37-50) with a saddle over it above and below (columns 42-50), a red clamp (50-55) and a rod (to 60) into the docking
block (60-72 of rows 22-33) with a panel in its face; a strut curving from the hub out to a bar above (rows 15-18)
and below, a stem from each bar to a solar panel straight up (columns 34-46 of rows 0-12) and down, a spike from each
bar's end to a panel at 45 degrees (columns 52-67 of rows 3-17 and the mirror image). The damaged sprites shoot the
panels away (the top one to a shard hanging from its stem, the upper diagonal one to a stub, the lower one gone, the
bottom one torn at its outer side), tear the dock off to a stub on the rod and burn the axle black in patches.

Built as such a machine, in half B's picture's plane (x, y as the sprites draw them, z up from the axle's axis: the
station floats, its parts reach under it), cut along the sprites' edges and sheared along the game camera's line of
sight (polish_fleet_walker.export_pieces): the axle's parts turned about its axis (AXLE: each its own solid and
material, the steps between them chamfered; the sections ZT high above the axis, ZB deep under it: never seen), the
lamps red ellipsoids on the disc, the pads red tubes on the collar, the saddles bevelled blocks, the struts, stems and
spikes smooth tubes, each panel a dark plate with four bevelled cells on it (the dark grooves between them) and a
bevelled frame round them, hanging a little from its stem (DROOP: the upper panels face the sun, the lower ones turn
from it, as the sprites light them), the dock a bevelled body under such a panel. Half A is half B mirrored. The
damaged look is the same machine broken: the panels' fragments (TOP_SHARD, DIAG_SHARD, BOTTOM_TORN: torn plates with
what is left of their frames and cells, bent down about their stems), the lower spike broken off short, the dock torn
to a stub (DOCK_STUB), soot on the axle, the saddles and the struts where the damaged sprites draw them burnt (BURNS: a
scorched rim round a sooty middle, the metal sunk a little there). Materials by part, palette indices of the sprites'
ramps: the axle's steel 0x0a, its darker parts 0x07, the flanges 0x0b, the struts 0x08, the frames, saddles and dock
0x0a, the cells 0x09, the grooves 0x04, the reds 0x76 (glowing 0.45) and 0x73 (0.3), the blue band 0x39 (0.25), the
wreck's soot 0x02 and scorch 0x05, the torn plates 0x03. Heights: the halves z -4.7 to 7.5 (the flanges; the collar
5.4, the housing 4.0, the saddles 4.5, the panels up to 3.2), as round 36's (-4.7 to 6.5). Deterministic: no random
numbers, no booleans; every mesh triangulated before the export.

The slanted panels, 2026-12-19 (the critic's finding on rules 807, 809, 810 and 812: pale grey frames round four
big cells, the upper pair almost white (150 beside the sprite's 63), the lower pair mid grey (90 beside 29)). The
sprites draw them as dark plates with a fine grid, two-pixel cells between dark lines, lit only along their upper
left edge, the lower pair nearly black. Now each has a 4 x 4 grid of small cells (grid_boxes, SLANT_GRID) on a sooty
plate (0x02), matte: the upper pair's cells 0x05 in a frame of 0x07 (pv_cell, pv_frame: roughness 0.85, no metal),
the lower pair's cells 0x02 in a frame of 0x04 (SLANT_LOOK). The upper slanted panel's stub on the damaged look has
the same frame and cells. The panels that stand straight up and the dock are as they were. Exported: station_l_tr,
station_l_br, station_r_tl, station_r_bl, station_l_tr_damaged, station_r_tl_damaged (11 materials at most).

The capsule, 2026-12-19 (the critic's finding on rules 814-819: a lumpy hull covered in jagged patches of two greys
like camouflage, a stepped outline, a tangle of dark blobs in the lower part of 815, the red channel of 816 a flat
bright red band with darker blotches and no lamps; the sprite is smooth machined grey metal with clean panel lines and
a dark red channel with orange lamps). Its outline is its mask's smooth contour (polish_gyges_wall's Contour,
CAP_OUTLINE 0.9 pixels) given to the Plate as its outline (opt-in there; the helper itself is unchanged): the grid's
border points lie on the curve and the walls are evenly high. That contour closes the sprite's see-through slits a
pixel wide (between the body and the right channel, beside the right pod): those of CAP_SLIT pixels or more are cut
out again cell by cell, straight along the pixels as the sprite has them, the smaller ones are closed and painted as
panel lines. The hull was creased wherever a pixel was dark, which dented whole dark panels and the hull's shadowed
side (the lumps): now only the panel lines are creased (Capsule.line: dark pixels in lines up to two pixels wide that
are CAP_LINE shades darker than the hull round them, inside the outline, three pixels or more), CAP_GROOVE 0.4 deep.
The paint (CapPaint, the capsule's own; round 36's Paint and its inks, which nothing else used, are gone) is read at
the middle of each face's cell, so a cell's two triangles are one colour (read triangle by triangle, a border between
two shades was a comb: the jagged patches). The greys: the sprite's shades smoothed over CAP_SHADE_BLUR 2 pixels, the
panel lines left out of them, in every shade from 0x03 to 0x0f (they were every second one, a visible step), made
lighter where the game's sun lights the smooth hull less (not each face: the grooves' sides were flecks) and running
down 1.5 shades beside a line; the lines 0x01, matt. The channels: dark red 0x71-0x75 (metallic 0.6, roughness 0.7,
glowing 0.2-0.4 in their own colour: with less metal and no glow the game's light turned the dark red pale pink),
their lamps (the sprite's reds from shade 5 up, a streak down the channel's right side) orange 0x77-0x7a glowing
0.4-0.65, as the exhaust is. The materials are named capsule_* (they were station_*, the halves' names). Outline as
the camera sees it against the sprite: the whole 0.986 (0.999 with the pixels' steps), the pieces 0.962-1.000: the
smooth curve rounds the flanges' one-pixel tips. 15 materials a piece at most. Exported: grey_capsule_tl, _tr, _ml,
_mr, _bl, _br.

The capsule rebuilt, 2026-12-22 (the model critic's marks: grey_capsule_tl 4.8, "one soft lump with a slot", _tr 3.8,
"torn dents"): the heightfield is gone and everything above about it with it. It is built from solids as the halves are
(capsule_parts; exported by the same polish_fleet_walker.export_pieces), read off the sprites: the wide rounded head
with its two vents (a pocket each, three slats in it) on a neck; the fuselage's upper bullet and its flared foot with a
rib down them (CAP_TURNED: the turned parts), the block between them with its round dark hatch; the red channels either
side, five cells each between dark bridges, a lamp at the top of each bright one; the side pods with their seam and lit
strip; over each pod's shoulder the pipe that arches from the neck out and down into it and the smaller one inside it
(the sprite's hooks: L 3's was the torn part); the yoke over the throat, the two red lamps beside it, the two flanges
round the waist and the glowing exhaust. Height -8.9 to 9.1, as it was. All six pieces exported again.

The straight panels and the dock, 2026-12-23 (the view critic's finding, TIME WAR: "the solar panels are dark with a thin
light rim in 2D, except the upper one next to the body, which is grey; in 3D three of the five are light grey plates"):
the panel straight down and the dock's face have dark cells now (pv_dark, 0x03, matte; a finer grid on the panel) in a
rim of 0x07 and 0x09 (STRAIGHT_LOOK), the upper panel's cells are a shade the sprite's (0x07, matte; they were 0x09 and
shone white in the sun). The damaged look's fragments with them. All eight pieces of either half with a panel exported.

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z towards the camera. A half's origin is
its picture's middle (its pixel edge 36, 28): column c's left edge is x = c - 36, row r's top edge y = 28 - r; its
pieces' origins are their sprites' middles: half B's end (-24, 0), 7 (0, 14), 9 (24, 14), 45 (0, -14), 47 (24, -14);
half A's end (24, 0), 13 (0, 14), 11 (-24, 14), 51 (0, -14), 49 (-24, -14). The capsule's origin is its picture's middle
(24, 42): its pieces' at (-12, 28), (12, 28), (-12, 0), (12, 0), (-12, -28), (12, -28).

models.cfg: unchanged (the model and sprite lines, yaw=0, origin on all the pieces and the axle ends).

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each piece's outline as the
camera sees it against its sprite, intact and damaged, and the capsule's), --preview <prefix> --pieces 1 (each piece's
top and 3/4 views), --only <name,...> (pieces to export), --whole <prefix> (half B's uncut wholes, unsheared).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
import polish_fleet_walker as fw  # noqa: E402  (export_pieces: cut, check, shear, origin, join, export)
from polish_ring_machine import relief  # noqa: E402
from polish_orb_red import band_split  # noqa: E402
from polish_k_pod import triangulate  # noqa: E402

W, H = 72, 56                     # a half's picture (L 24 beside 7 9 above 45 47); its origin its middle, pixel edge (36, 28)
LEFT, TOP = -36.0, 28.0
AXIS_R = 27.5                     # the axle's axis (a pixel-edge row)


def X(c):
    return c - 36.0


def Y(r):
    return 28.0 - r


YA = Y(AXIS_R)                    # the axle's axis: y 0.5


def MR(r):
    """A row mirrored about the axle's axis (the half's lower side is its upper side mirrored)."""
    return 2 * AXIS_R - r


def rounded(t):
    t = min(1.0, max(0.0, t))
    return math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2))


def smooth01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# --- Materials ------------------------------------------------------------------------------------------------------
# key: (palette index, metallic, roughness, emission strength in its own colour)
MATS = {
    "axle": (0x0a, 0.5, 0.26, 0.0),       # the axle's machined steel: the collar, the housing, the knob
    "dark": (0x07, 0.5, 0.3, 0.0),        # its darker turned parts: the shaft, the spacer and its disc, the hub, the rod
    "flange": (0x0b, 0.5, 0.24, 0.0),     # the two flanges
    "strut": (0x08, 0.45, 0.3, 0.0),      # the struts and stems
    "frame": (0x0a, 0.3, 0.42, 0.0),      # the panels' frames, the saddles, the dock
    "cell": (0x07, 0.0, 0.7, 0.0),        # the upper straight panel's cells (matte)
    "pv_dark": (0x03, 0.0, 0.8, 0.0),     # the lower straight panel's and the dock's
    "dock_rim": (0x09, 0.1, 0.5, 0.0),    # the dock's rim
    "groove": (0x04, 0.2, 0.5, 0.0),      # the dark grooves between the cells; the lower slanted panels' frames
    "pv_frame": (0x07, 0.0, 0.85, 0.0),   # the upper slanted panels' frames (matte)
    "pv_cell": (0x05, 0.0, 0.85, 0.0),    # their cells
    "red": (0x76, 0.1, 0.3, 0.45),        # the lamps and the clamp at the axle's end
    "red_pad": (0x73, 0.15, 0.35, 0.3),   # the collar's red pads
    "blue": (0x39, 0.3, 0.25, 0.25),      # the blue band in the neck
    "soot": (0x02, 0.0, 0.85, 0.0),       # the wreck's burns
    "scorch": (0x05, 0.2, 0.7, 0.0),      # their scorched rims
    "torn": (0x03, 0.3, 0.6, 0.0),        # torn edges of broken plates
    "cap": (0x03, 0.2, 0.6, 0.0),         # cut faces
}


def materials():
    pal = k.level_palette()
    m = {}
    for key, (index, metallic, roughness, glow) in MATS.items():
        extra = dict(emission=pal[index], emission_strength=glow) if glow > 0 else {}
        m[key] = k.material("station_%s" % key, palette=index, metallic=metallic, roughness=roughness, **extra)
    return m


# --- The axle -----------------------------------------------------------------------------------------------------------
# Turned about the axle's axis (along x at y YA): each part's profile (column edge, radius); the sections are flattened
# below the axis (ZB: never seen) and a little above it (ZT).
ZT, ZB = 0.72, 0.45
AXLE = [  # (name, material, profile)
    ("knob", "axle", [(3.9, 0.02), (3.95, 1.3), (4.15, 2.2), (4.55, 2.85), (5.1, 3.3), (5.7, 3.5), (7.3, 3.5)]),
    ("shaft", "dark", [(7.1, 3.5), (7.2, 5.1), (7.45, 5.45), (12.4, 5.45)]),
    ("flange_a", "flange", [(12.2, 5.4), (12.25, 9.8), (12.6, 10.4), (13.85, 10.4), (14.2, 9.8), (14.25, 6.2)]),
    ("spacer", "dark", [(14.1, 6.2), (17.0, 6.2)]),
    ("disc", "dark", [(14.9, 6.0), (14.95, 8.9), (15.2, 9.35), (15.75, 9.35), (16.0, 8.9), (16.05, 6.0)]),
    ("flange_b", "flange", [(16.8, 6.2), (16.85, 9.8), (17.2, 10.4), (18.6, 10.4), (18.95, 9.8), (19.0, 7.4)]),
    ("collar", "axle", [(18.9, 7.3), (19.0, 7.5), (23.5, 7.5), (23.7, 7.0), (24.3, 7.0), (24.5, 7.5), (26.0, 7.5),
                        (26.2, 7.1), (26.7, 7.1), (26.9, 7.5), (28.6, 7.5), (29.0, 7.0)]),
    ("hub", "dark", [(28.9, 7.0), (29.0, 6.5), (32.6, 6.5), (33.0, 6.1), (33.1, 4.4)]),
    ("band", "blue", [(32.9, 4.2), (33.0, 4.5), (37.0, 4.5), (37.1, 4.2)]),
    ("housing", "axle", [(36.9, 4.6), (37.0, 5.2), (37.35, 5.6), (49.6, 5.6), (50.0, 5.2), (50.1, 3.2)]),
    ("clamp", "red", [(50.0, 3.1), (50.1, 3.3), (51.6, 3.3), (51.75, 2.9), (52.05, 2.9), (52.2, 3.3), (53.6, 3.3),
                      (53.75, 2.9), (54.05, 2.9), (54.2, 3.3), (55.2, 3.3), (55.3, 1.0)]),
    ("rod", "dark", [(55.2, 1.0), (60.4, 1.0)]),
]


def turned(name, profile, mat, segments=32):
    """A part turned about the axle: rings round x at each profile point, its ends closed to the axis."""
    rings = []
    for c, rad in profile:
        ring = []
        for j in range(segments):
            a = 2 * math.pi * j / segments
            ca, sa = math.cos(a), math.sin(a)
            ring.append(Vector((X(c), YA + rad * ca, (ZT if sa >= 0 else ZB) * rad * sa)))
        rings.append(ring)
    obj = k.loft(name, rings, mat, start_point=(X(profile[0][0]), YA, 0.0), end_point=(X(profile[-1][0]), YA, 0.0))
    return k.smooth(obj, 40)


def on_axle(c, rad, theta):
    """The point of a turned surface of radius rad at column c, theta from straight up round the axis (+: up the
    screen)."""
    return Vector((X(c), YA + rad * math.sin(theta), (ZT if math.cos(theta) >= 0 else ZB) * rad * math.cos(theta)))


def axle(m):
    parts = [turned(name, profile, m[key]) for name, key, profile in AXLE]
    # the red lamps round the disc between the flanges, where the sprite draws them (rows 19 and 36)
    for i, th in enumerate((1.08, -1.08)):
        p = on_axle(15.45, 9.5, th)
        lamp = k.ellipsoid("lamp_%d" % i, (p.x, p.y, p.z), (0.85, 1.1, 0.9), m["red"], 16, 8)
        k.smooth(lamp, 70)
        parts.append(lamp)
    # the collar's red pads (columns 20-23 of rows 21-22 and 33-34)
    for i, th in enumerate((0.95, -0.95)):
        pts = []
        for c in (19.8, 23.2):
            pts.append(on_axle(c, 7.75, th))
        pad = mk.tube("pad_%d" % i, [tuple(pts[0]), tuple(pts[1])], 1.0, m["red_pad"], 12)
        k.smooth(pad, 50)
        parts.append(pad)
    return parts


# --- The saddles, struts and panels --------------------------------------------------------------------------------------
# (columns, rows) of the upper side; the lower side is its mirror image about the axle's axis.
SADDLE = (42.4, 50.2, 17.6, 23.8, -0.6, 4.5)     # columns, rows, bottom, top
STRUT = [(28.8, 22.6, 2.0, 1.2), (28.7, 20.2, 2.2, 1.28), (29.6, 17.8, 2.4, 1.38), (31.8, 16.5, 2.5, 1.5),
         (40.0, 16.4, 2.5, 1.6), (48.4, 16.6, 2.5, 1.6)]           # column, row, height, radius: the hub to the bar
STEM = [(39.6, 16.0, 2.5, 1.0), (39.6, 13.6, 2.6, 0.9), (39.6, 11.5, 2.7, 0.85)]
CONE = [(48.0, 17.2, 2.4, 1.7), (50.2, 16.2, 2.5, 1.3), (52.4, 15.0, 2.6, 0.95), (54.6, 14.0, 2.7, 0.7)]
CONE_BROKEN = 0.55                # the wreck's lower cone: what is left of it (its panel shot away)
# The panels: middle (column, row), width, height, its turn in the picture (degrees), its tilt about its arm (degrees),
# its height; the dock a thick one at the axle's end.
PANEL_TOP = ((39.6, 6.0), 11.4, 11.6, 0.0, 0.0, 2.7)
PANEL_DIAG = ((59.2, 10.4), 10.6, 11.0, -45.0, 0.0, 2.7)
DOCK = ((65.6, 27.5), 12.0, 11.8, 0.0, 0.0, 1.8)
DROOP = -9.0                      # the panels' outer edges hang a little (degrees, about their stems' edge)
FRAME_W, DIVIDER, CORNER = 1.15, 0.42, 1.3       # the frames' width, the dividers' half-width, the corners' radius
FRAME_UP, GROOVE = 0.5, 0.22                     # the frames over the cells, the grooves between them under
PANEL_BASE = 0.55                                # the panels' thickness under their cells (the dock's: DOCK_BASE)
DOCK_BASE = 4.2


def strut_tube(name, pts_crzr, mat, lower=False):
    pts = [(X(c), Y(MR(r) if lower else r), z, rad) for c, r, z, rad in pts_crzr]
    obj = mk.smooth_tube(name, pts, mat, 14, 2)
    return k.smooth(obj, 50)


def rect_outline(w, h, n=6, inset=0.0):
    """A rounded rectangle's outline about the origin, counter-clockwise (its corners CORNER - inset round)."""
    pts = []
    hw, hh, r = w / 2 - inset, h / 2 - inset, max(0.2, CORNER - inset)
    for (cx, cy), a0 in (((hw - r, hh - r), 0), ((-hw + r, hh - r), 90), ((-hw + r, -hh + r), 180),
                         ((hw - r, -hh + r), 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ring_prism(name, outer, inner, z0, z1, mat):
    """A band between two outlines of equal point counts (a frame), from z0 to z1."""
    n = len(outer)
    verts = [(x, y, z0) for x, y in outer] + [(x, y, z1) for x, y in outer] + \
            [(x, y, z0) for x, y in inner] + [(x, y, z1) for x, y in inner]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))                       # outer wall
        faces.append((2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j))   # inner wall
        faces.append((n + i, n + j, 3 * n + j, 3 * n + i))       # top
        faces.append((j, i, 2 * n + i, 2 * n + j))               # bottom
    obj = k.mesh_object(name, verts, faces, mat)
    k.recalc_normals(obj)
    return obj


def bevelled(obj, width, segments=2, angle=30.0, smooth=35.0):
    mk.bevel(obj, width, segments, angle)
    mk.shade(obj, smooth)
    return obj


def tile_boxes(w, h):
    """The four cells' plans (u0, u1, v0, v1) inside a panel's frame, the grooves between them."""
    iu, iv = w / 2 - FRAME_W, h / 2 - FRAME_W
    return [(DIVIDER, iu, DIVIDER, iv), (-iu, -DIVIDER, DIVIDER, iv), (-iu, -DIVIDER, -iv, -DIVIDER),
            (DIVIDER, iu, -iv, -DIVIDER)]


def grid_boxes(w, h, across, along, gap):
    """A finer grid of cells inside a panel's frame (the slanted panels'): their plans (u0, u1, v0, v1)."""
    iu, iv = w / 2 - FRAME_W, h / 2 - FRAME_W
    cu, cv = (2 * iu - (across - 1) * gap) / across, (2 * iv - (along - 1) * gap) / along
    return [(-iu + i * (cu + gap), -iu + i * (cu + gap) + cu, -iv + j * (cv + gap), -iv + j * (cv + gap) + cv)
            for j in range(along) for i in range(across)]


# The slanted panels' looks (2026-12-19): the plate's, the cells' and the frame's materials, upper and lower panel,
# and their grid (cells across, along, the groove between them).
SLANT_LOOK = {False: ("soot", "pv_cell", "pv_frame"), True: ("soot", "soot", "groove")}
SLANT_GRID = (4, 4, 0.45)
# The straight panels', upper and lower, and the dock's (2026-12-23); the lower one's grid.
STRAIGHT_LOOK = {False: ("groove", "cell", "frame"), True: ("soot", "pv_dark", "pv_frame"), "dock": ("soot", "pv_dark", "dock_rim")}
LOWER_GRID = (3, 3, 0.45)


def panel_parts(name, w, h, m, base, fragment=None, look=None, grid=None):
    """A panel in its own plane (u across, v out along its arm; the cells' tops at 0): a dark plate, four cells on it
    with the dark grooves between them, a bevelled frame round them. fragment: (outline, frame bars kept as
    (side, from, to) fractions, cells kept): what is left of a panel shot to pieces, its plate torn and sooty.
    look: the plate's, the cells' and the frame's materials if not the usual ones; grid: a finer grid_boxes one (a
    whole panel only)."""
    parts = []
    plate_mat, cell_mat, frame_mat = [m[key] for key in (look or ("groove", "cell", "frame"))]
    outline = rect_outline(w, h) if fragment is None else fragment[0]
    plate = mk.prism("%s_plate" % name, outline, -base, -0.2, plate_mat if fragment is None else m["torn"])
    parts.append(bevelled(plate, 0.12, 1))
    boxes = tile_boxes(w, h) if grid is None or fragment is not None else grid_boxes(w, h, *grid)
    cells = range(len(boxes)) if fragment is None else fragment[2]
    for i in cells:
        u0, u1, v0, v1 = boxes[i]
        tile = mk.prism("%s_cell%d" % (name, i), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], -0.35, 0.0, cell_mat)
        parts.append(bevelled(tile, 0.14, 1))
    if fragment is None:
        ring = ring_prism("%s_frame" % name, rect_outline(w, h, 6), rect_outline(w, h, 6, FRAME_W), -0.3, FRAME_UP,
                          frame_mat)
        parts.append(bevelled(ring, 0.22, 2, 30.0, 40.0))
    else:
        hw, hh, fw_ = w / 2, h / 2, FRAME_W
        sides = {"bottom": ((-hw, -hh), (hw, -hh), (0, 1)), "top": ((-hw, hh), (hw, hh), (0, -1)),
                 "left": ((-hw, -hh), (-hw, hh), (1, 0)), "right": ((hw, -hh), (hw, hh), (-1, 0))}
        for side, t0, t1 in fragment[1]:
            (ax, ay), (bx, by), (nx, ny) = sides[side]
            p0 = (ax + (bx - ax) * t0, ay + (by - ay) * t0)
            p1 = (ax + (bx - ax) * t1, ay + (by - ay) * t1)
            q0, q1 = (p0[0] + nx * fw_, p0[1] + ny * fw_), (p1[0] + nx * fw_, p1[1] + ny * fw_)
            bar = mk.prism("%s_bar_%s" % (name, side), [p0, p1, q1, q0], -0.3, FRAME_UP, frame_mat)
            parts.append(bevelled(bar, 0.2, 2, 30.0, 40.0))
    for obj in parts:
        mk.apply(obj)
    return parts


def place_panel(objs, spec, lower=False, bend=None):
    """Turns a panel built in its own plane to its place: bent about its hinge (bend: (v of the hinge, degrees)),
    tilted about its arm, turned in the picture, moved to its middle (the lower side: mirrored)."""
    (c, r), w, h, turn, tilt, z = spec
    mats = []
    if bend is not None:
        hv, ang = bend
        mats.append(Matrix.Translation((0, hv, 0)) @ Matrix.Rotation(math.radians(ang), 4, "X") @
                    Matrix.Translation((0, -hv, 0)))
    mats.append(Matrix.Rotation(math.radians(tilt), 4, "Y"))
    mats.append(Matrix.Rotation(math.radians(turn), 4, "Z"))
    mats.append(Matrix.Translation((X(c), Y(r), z)))
    total = Matrix()
    for mt in mats:
        total = mt @ total
    if lower:
        total = Matrix.Translation((0, YA, 0)) @ Matrix.Scale(-1, 4, (0, 1, 0)) @ Matrix.Translation((0, -YA, 0)) @ total
    for obj in objs:
        mesh = obj.data
        normals = [Vector(cn.vector) for cn in mesh.corner_normals]
        rot = total.to_3x3()
        mesh.transform(total)
        out = [(rot @ n).normalized() for n in normals]
        if lower:
            corner = {}
            for poly in mesh.polygons:
                for li in poly.loop_indices:
                    corner[(poly.index, mesh.loops[li].vertex_index)] = tuple(out[li])
            mesh.flip_normals()
            out = [None] * len(mesh.loops)
            for poly in mesh.polygons:
                for li in poly.loop_indices:
                    out[li] = corner[(poly.index, mesh.loops[li].vertex_index)]
        mesh.normals_split_custom_set([tuple(n) for n in out])
        mesh.update()
    return objs


def saddle(m, lower=False):
    c0, c1, r0, r1, z0, z1 = SADDLE
    rows = (r0, r1) if not lower else (MR(r1), MR(r0))
    pts = [(X(c0), Y(rows[1])), (X(c1), Y(rows[1])), (X(c1), Y(rows[0])), (X(c0), Y(rows[0]))]
    obj = mk.prism("saddle_%s" % ("low" if lower else "up"), pts, z0, z1, m["frame"])
    mk.bevel(obj, 0.55, 3, 30.0)
    mk.shade(obj, 35.0)
    return obj


# --- The wreck's broken panels (their fragments' outlines in the panels' own planes: u across, v out along the arm) --
TOP_SHARD = ([(-5.7, -5.8), (5.7, -5.8), (5.7, 1.6), (4.6, 2.5), (3.7, 1.2), (2.4, 0.5), (1.6, 1.5), (0.2, 0.2),
              (-1.0, -0.9), (-2.4, -0.2), (-3.6, -2.0), (-4.6, -1.6), (-5.7, -2.8)],
             [("bottom", 0.0, 1.0), ("right", 0.0, 0.62), ("left", 0.0, 0.22)], [3])
TOP_BEND = (-5.8, -24.0)          # bent down about its stem (the hinge's v, degrees)
DIAG_SHARD = ([(-5.3, -5.5), (1.2, -5.5), (0.4, -3.8), (1.4, -2.6), (0.0, -1.6), (-0.6, -0.2), (-2.0, -0.9),
               (-3.0, 0.6), (-5.3, -0.4)], [("bottom", 0.0, 0.52), ("left", 0.0, 0.42)], [2])
DIAG_BEND = (-5.5, -32.0)
BOTTOM_TORN = ([(-5.7, -5.8), (5.7, -5.8), (5.7, -3.6), (4.3, -3.0), (3.1, -1.9), (3.7, -0.5), (2.6, 0.9),
                (3.4, 2.3), (4.5, 3.0), (5.7, 3.4), (5.7, 5.8), (-5.7, 5.8)],
               [("bottom", 0.0, 1.0), ("top", 0.0, 1.0), ("left", 0.0, 1.0), ("right", 0.0, 0.16),
                ("right", 0.82, 1.0)], [1, 2])
BOTTOM_BEND = (-5.8, -9.0)
DOCK_STUB = ([(-6.0, -4.2), (-3.0, -4.2), (-2.2, -3.0), (-0.8, -2.4), (0.6, -1.0), (-0.4, 0.2), (0.2, 1.2),
              (-1.8, 1.8), (-2.6, 2.6), (-6.0, 2.6)], [("left", 0.15, 0.62)], [])
DENT = 0.1                        # the burnt metal sunk this much
# Burns: soot patches on the wreck's axle, saddles and struts where the damaged sprites draw it burnt (column, row,
# half-width, half-height), their edges wavering a little (fixed sines).
BURNS = [(10.5, 27.0, 6.0, 3.2), (25.5, 26.6, 4.2, 3.4), (44.0, 27.4, 8.6, 4.4), (39.6, 16.0, 3.6, 2.4),
         (46.6, 20.4, 3.0, 2.4), (54.6, 13.4, 2.2, 3.0), (61.0, 28.0, 3.2, 3.2), (38.6, 37.2, 3.0, 1.8),
         (16.0, 29.0, 2.4, 3.0), (31.0, 30.5, 2.4, 2.0), (44.0, 33.5, 2.6, 1.8)]


def soot_value(x, y):
    best = -9.0
    for c, r, hw, hh in BURNS:
        u = ((x - X(c)) / hw) ** 2 + ((y - Y(r)) / hh) ** 2
        best = max(best, 1.0 - u)
    return best + 0.18 * math.sin(1.7 * x + 2.3 * y) + 0.12 * math.sin(3.1 * x - 1.3 * y)


def burn(obj, m):
    """The soot patches on a part of one material: a scorched rim round a sooty middle, the metal sunk a little there."""
    mat = obj.data.materials[0]
    values = [soot_value(v.co.x, v.co.y) for v in obj.data.vertices]
    if max(values) <= 0.0:
        return obj
    band_split(obj, values, [(-99.0, mat), (0.0, m["scorch"]), (0.42, m["soot"])])
    for v in obj.data.vertices:
        f = soot_value(v.co.x, v.co.y)
        if f > 0.0 and v.co.z > 0.0:
            v.co.z -= DENT * min(1.0, f / 0.6)
    obj.data.update()
    return k.smooth(obj, 40)


def dock_parts(m, fragment=None):
    """The docking block at the axle's end: a bevelled body under a panel (the wreck's: a torn stub)."""
    (_, w, h, _, _, _) = DOCK
    outline = rect_outline(w, h) if fragment is None else fragment[0]
    body = bevelled(mk.prism("dock_body", outline, -DOCK_BASE, -0.25, m["frame"]), 0.45, 2)
    mk.apply(body)
    return [body] + panel_parts("dock", w, h, m, 0.4, fragment, STRAIGHT_LOOK["dock"])


def half(m, damaged=False):
    """Half B of the station (its axle end on its left) as built in its picture's plane."""
    parts = axle(m)
    for lower in (False, True):
        parts.append(saddle(m, lower))
        parts.append(strut_tube("strut_%d" % lower, STRUT, m["strut"], lower))
        parts.append(strut_tube("stem_%d" % lower, STEM, m["strut"], lower))
        cone = CONE if not (damaged and lower) else [CONE[0], (
            CONE[0][0] + CONE_BROKEN * (CONE[1][0] - CONE[0][0]), CONE[0][1] + CONE_BROKEN * (CONE[1][1] - CONE[0][1]),
            CONE[1][2], 1.35)]
        parts.append(strut_tube("cone_%d" % lower, cone, m["strut"], lower))
    (_, w, h, _, _, _) = PANEL_TOP
    (_, wd, hd, _, _, _) = PANEL_DIAG
    if not damaged:
        for lower in (False, True):
            parts += place_panel(panel_parts("panel_top_%d" % lower, w, h, m, PANEL_BASE, None, STRAIGHT_LOOK[lower],
                                             LOWER_GRID if lower else None), PANEL_TOP, lower,
                                 (-h / 2, DROOP))
            parts += place_panel(panel_parts("panel_diag_%d" % lower, wd, hd, m, PANEL_BASE, None, SLANT_LOOK[lower],
                                             SLANT_GRID), PANEL_DIAG, lower, (-hd / 2, DROOP))
        parts += place_panel(dock_parts(m), DOCK)
    else:
        parts += place_panel(panel_parts("panel_top_0", w, h, m, PANEL_BASE, TOP_SHARD, STRAIGHT_LOOK[False]), PANEL_TOP, False, TOP_BEND)
        parts += place_panel(panel_parts("panel_top_1", w, h, m, PANEL_BASE, BOTTOM_TORN, STRAIGHT_LOOK[True]), PANEL_TOP, True,
                             BOTTOM_BEND)
        parts += place_panel(panel_parts("panel_diag_0", wd, hd, m, PANEL_BASE, DIAG_SHARD, SLANT_LOOK[False]),
                             PANEL_DIAG, False, DIAG_BEND)
        parts += place_panel(dock_parts(m, DOCK_STUB), DOCK)
        for obj in parts:
            if len(obj.data.materials) == 1 and obj.data.materials[0] not in (m["red"], m["blue"], m["red_pad"]):
                burn(obj, m)
    for obj in parts:
        mk.apply(obj)
    return parts


def mirrored(objects):
    """Half A: copies of half B's parts mirrored across x = 0 (faces turned back out, custom normals mirrored)."""
    out = []
    flip = Matrix.Scale(-1, 4, (1, 0, 0))
    for obj in objects:
        c = obj.copy()
        c.data = obj.data.copy()
        c.name = obj.name + "_a"
        bpy.context.scene.collection.objects.link(c)
        mesh = c.data
        corner = {}
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                n = mesh.corner_normals[li].vector
                corner[(poly.index, mesh.loops[li].vertex_index)] = (-n.x, n.y, n.z)
        mesh.transform(flip)
        mesh.flip_normals()
        normals = [None] * len(mesh.loops)
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                normals[li] = corner[(poly.index, mesh.loops[li].vertex_index)]
        mesh.normals_split_custom_set(normals)
        mesh.update()
        out.append(c)
    return out


# --- The pieces -----------------------------------------------------------------------------------------------------------
# (name, sprite, damaged name, damaged sprite, box in the half's plane, origin); half B's, and half A's (its mirror image).
PIECES_B = [("station_end_left", 24, "station_end_left_damaged", 100, (-36.0, -12.0, -14.0, 14.0)),
            ("station_l_tl", 7, "station_l_tl_damaged", 83, (-12.0, 12.0, 0.0, 28.0)),
            ("station_l_tr", 9, "station_l_tr_damaged", 85, (12.0, 36.0, 0.0, 28.0)),
            ("station_l_bl", 45, "station_l_bl_damaged", 121, (-12.0, 12.0, -28.0, 0.0)),
            ("station_l_br", 47, "station_l_br_damaged", 123, (12.0, 36.0, -28.0, 0.0))]
PIECES_A = [("station_end_right", 34, "station_end_right_damaged", 110, (12.0, 36.0, -14.0, 14.0)),
            ("station_r_tr", 13, "station_r_tr_damaged", 89, (-12.0, 12.0, 0.0, 28.0)),
            ("station_r_tl", 11, "station_r_tl_damaged", 87, (-36.0, -12.0, 0.0, 28.0)),
            ("station_r_br", 51, "station_r_br_damaged", 127, (-12.0, 12.0, -28.0, 0.0)),
            ("station_r_bl", 49, "station_r_bl_damaged", 125, (-36.0, -12.0, -28.0, 0.0))]


def export_list(pieces, damaged):
    """fw.export_pieces' (name, sprite, box, origin): the boxes reach out past the half's picture where it ends (the
    origin stays the sprite's middle)."""
    out = []
    for name, sprite, dname, dsprite, box in pieces:
        x0, x1, y0, y1 = box
        origin = ((x0 + x1) / 2, (y0 + y1) / 2)
        if x0 <= -36.0:
            x0 -= 10.0
        if x1 >= 36.0:
            x1 += 10.0
        if y1 >= 28.0:
            y1 += 10.0
        if y0 <= -28.0:
            y0 -= 10.0
        out.append((dname if damaged else name, dsprite if damaged else sprite, (x0, x1, y0, y1), origin))
    return out


def cap_key(m):
    def cap_of(src):
        return m["cap"]
    return cap_of


def build_halves(options, only, sheet):
    results = {}
    for damaged in (False, True):
        lists = [export_list(PIECES_B, damaged), export_list(PIECES_A, damaged)]
        if only is not None and not any(p[0] in only for lst in lists for p in lst):
            continue
        k.reset()
        m = materials()
        half_b = half(m, damaged)
        half_a = mirrored(half_b)
        for whole, lst in ((half_b, lists[0]), (half_a, lists[1])):
            triangulate(whole)
        bpy.context.view_layer.update()
        bpy.context.scene.view_settings.view_transform = "Standard"
        for label, whole in (("B", half_b), ("A", half_a)):
            low, high = mk.bounds(whole)
            print("== half %s%s: %d triangles, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
                label, " damaged" if damaged else "", mk.triangles(whole), low.x, high.x, low.y, high.y, low.z,
                high.z))
        if "whole" in options:
            mk.export(half_b, options["whole"] + ("station_b_damaged" if damaged else "station_b") + ".glb")
        for whole in (half_a,):
            for o in whole:
                o.hide_render = True
        results.update(fw.export_pieces(half_b, lists[0], cap_key(m), options, sheet, "L", only))
        for o in half_b:
            o.hide_render = True
        for o in half_a:
            o.hide_render = False
        results.update(fw.export_pieces(half_a, lists[1], cap_key(m), options, sheet, "L", only))
    return results


# --- TIME WAR's grey capsule (L 1 3 above 39 41 above 77 79: one 48 x 84 picture) ---------------------------------------
# Its picture's origin is its middle, the pixel edge (24, 42); its axis the pixel-edge column 24.5; z from its axis up.
CAP_AXIS = 24.5
CAPSULE_PIECES = [("grey_capsule_tl", 1, (-24.0, 0.0, 14.0, 42.0)), ("grey_capsule_tr", 3, (0.0, 24.0, 14.0, 42.0)),
                  ("grey_capsule_ml", 39, (-24.0, 0.0, -14.0, 14.0)), ("grey_capsule_mr", 41, (0.0, 24.0, -14.0, 14.0)),
                  ("grey_capsule_bl", 77, (-24.0, 0.0, -42.0, -14.0)),
                  ("grey_capsule_br", 79, (0.0, 24.0, -42.0, -14.0))]
# key: (palette index, metallic, roughness, emission strength in its own colour)
CAP_MATS = {
    "hull": (0x0a, 0.45, 0.3, 0.0),        # the head, the fuselage, the flanges
    "lit": (0x0c, 0.45, 0.28, 0.0),        # the ribs, rims and pipes
    "pod": (0x08, 0.45, 0.34, 0.0),        # the side pods, the neck, the waist
    "dark": (0x05, 0.4, 0.42, 0.0),        # the shoulders' housings, the grooves' floors
    "line": (0x02, 0.2, 0.6, 0.0),         # the vents' pockets, the chassis under the channels
    "glass": (0x04, 0.4, 0.1, 0.0),        # the hatch's window
    "red": (0x73, 0.2, 0.45, 0.32),        # the channels
    "red_dim": (0x71, 0.3, 0.6, 0.2),      # their dimmer cells
    "lamp": (0x78, 0.0, 0.35, 0.5),        # their lamps, the exhaust
    "hot": (0x7b, 0.0, 0.3, 0.65),         # the exhaust's middle
    "cap": (0x03, 0.2, 0.6, 0.0),          # cut faces
}
# The turned parts: name, material, how flat (their height of their radius), profile (row edge, radius).
CAP_TURNED = [
    ("head", "hull", 0.66, [(4.85, 0.05), (4.9, 5.4), (5.15, 8.2), (5.8, 10.6), (6.9, 12.3), (8.4, 13.3), (10.0, 13.5),
                            (10.9, 13.45), (11.05, 13.0), (11.55, 12.9), (11.7, 13.2), (12.6, 12.6), (13.6, 11.4),
                            (14.4, 9.8), (14.9, 8.4), (15.0, 0.05)]),
    ("neck", "pod", 0.62, [(14.6, 0.05), (14.7, 8.6), (15.0, 9.6), (16.4, 9.6), (16.7, 8.7), (17.0, 7.9), (18.0, 7.6),
                           (18.2, 0.05)]),
    ("fuse_top", "hull", 1.25, [(17.3, 0.05), (17.35, 4.5), (17.7, 5.0), (30.2, 5.15), (31.6, 4.85), (32.6, 4.1),
                                (33.2, 2.8), (33.4, 0.05)]),
    ("fuse_low", "hull", 1.2, [(45.5, 0.05), (45.6, 2.8), (46.2, 4.1), (47.2, 4.9), (48.6, 5.15), (54.6, 5.15), (56.4, 5.6),
                               (57.8, 6.6), (58.9, 7.7), (59.6, 7.7), (59.9, 7.2), (60.0, 0.05)]),
    ("throat", "dark", 0.85, [(59.6, 0.05), (59.7, 6.6), (63.4, 6.6), (63.5, 0.05)]),
    ("flange_a", "hull", 0.66, [(62.7, 0.05), (62.8, 6.8), (63.1, 9.2), (63.9, 11.1), (65.2, 12.2), (66.9, 12.5),
                                (67.7, 12.2), (68.0, 11.4), (68.1, 0.05)]),
    ("waist", "pod", 0.66, [(67.6, 0.05), (67.7, 10.0), (69.4, 10.0), (69.6, 9.3), (70.3, 9.3), (70.5, 10.0), (72.2, 10.0),
                            (72.3, 0.05)]),
    ("flange_b", "lit", 0.66, [(71.7, 0.05), (71.8, 9.6), (72.1, 11.4), (72.9, 12.2), (74.1, 12.1), (75.2, 11.0),
                               (76.1, 9.0), (76.4, 7.6), (76.5, 0.05)]),
    ("nozzle", "dark", 0.7, [(76.0, 0.05), (76.1, 7.0), (77.4, 7.0), (77.5, 0.05)]),
    ("exhaust", "lamp", 0.7, [(76.9, 0.05), (77.0, 7.2), (77.3, 7.7), (78.3, 7.7), (78.8, 7.2), (78.9, 5.9), (78.5, 5.5),
                              (78.4, 0.05)]),
    ("exhaust_hot", "hot", 0.7, [(78.2, 0.05), (78.3, 5.4), (78.75, 4.6), (79.0, 2.6), (79.1, 0.05)]),
]
VENT_COLS = [(19.0, 23.4), (25.6, 30.0)]                    # the head's two vents: columns
VENT_ROWS = (5.7, 11.0)                                     # their rows; three slats each
CHANNELS = [(16.2, 19.4), (29.6, 32.8)]                     # the red channels: columns
CHANNEL_CELLS = [(23.2, 31.6, "red"), (32.5, 36.2, "red_dim"), (37.1, 41.4, "red"), (42.3, 46.0, "red_dim"),
                 (46.9, 57.6, "red")]                       # their cells: rows; dark ribs between them
CHANNEL_LAMPS = [24.2, 38.2, 48.1]                          # a lamp at the top of each bright cell: row
PODS = [(11.9, 16.1), (32.9, 37.1)]                         # the side pods: columns
HATCH = ((24.5, 39.6), 4.6, 6.0, 6.7)                       # the block in the middle: centre, half width, half length, top


def cap_x(c):
    return c - 24.0


def cap_y(r):
    return 42.0 - r


def cap_materials():
    pal = k.level_palette()
    m = {}
    for key, (index, metallic, roughness, glow) in CAP_MATS.items():
        extra = dict(emission=pal[index], emission_strength=glow) if glow > 0 else {}
        m[key] = k.material("capsule_%s" % key, palette=index, metallic=metallic, roughness=roughness, **extra)
    return m


def cap_turned(name, profile, mat, flat, segments=36):
    """A part turned about the capsule's axis (along y), its sections flattened."""
    rings = [[Vector((cap_x(CAP_AXIS) + rad * math.cos(2 * math.pi * j / segments), cap_y(r),
                      flat * rad * math.sin(2 * math.pi * j / segments))) for j in range(segments)] for r, rad in profile]
    obj = k.loft(name, rings, mat, start_point=(cap_x(CAP_AXIS), cap_y(profile[0][0]), 0.0),
                 end_point=(cap_x(CAP_AXIS), cap_y(profile[-1][0]), 0.0))
    return k.smooth(obj, 38)


def cap_top(name, c, r):
    """The height of a turned part's top at the picture's column and row."""
    _, _, flat, profile = next(t for t in CAP_TURNED if t[0] == name)
    rad = profile[0][1]
    for (r0, a), (r1, b) in zip(profile, profile[1:]):
        if r0 <= r <= r1:
            rad = a + (b - a) * (r - r0) / max(r1 - r0, 1e-6)
    return flat * math.sqrt(max(0.0, rad * rad - (c - CAP_AXIS) ** 2))


def cap_box(name, c0, c1, r0, r1, z0, z1, mat, bevel=0.4, segments=2):
    obj = mk.box(name, cap_x(c0), cap_x(c1), cap_y(r1), cap_y(r0), z0, z1, mat)
    if bevel > 0:
        mk.bevel(obj, bevel, segments, 35)
    mk.shade(obj, 40)
    return obj


def cap_pipe(name, points, mat, segments=12):
    """A round pipe along (column, row, z, radius), its bends rounded."""
    obj = mk.smooth_tube(name, [(cap_x(c), cap_y(r), z, rad) for c, r, z, rad in points], mat, segments, 2)
    return k.smooth(obj, 55)


def capsule_parts(m):
    parts = []
    for name, key, flat, profile in CAP_TURNED:
        if name in ("head", "flange_a", "flange_b"):                # (their curves finer)
            profile = mk.chaikin(profile, 1, closed=False)
        parts.append(cap_turned(name, profile, m[key], flat))
    head = parts[0]
    # The head's vents: a pocket sunk into it, three slats across it, each lit along its edge.
    pockets = [mk.box("vent_cut%d" % i, cap_x(c0), cap_x(c1), cap_y(VENT_ROWS[1]), cap_y(VENT_ROWS[0]), 4.6, 20.0,
                      m["line"]) for i, (c0, c1) in enumerate(VENT_COLS)]
    mk.boolean(head, pockets, "DIFFERENCE")
    mk.shade(head, 38)
    step = (VENT_ROWS[1] - VENT_ROWS[0]) / 3
    for i, (c0, c1) in enumerate(VENT_COLS):
        for j in range(3):
            r = VENT_ROWS[0] + step * (j + 0.5)
            top = cap_top("head", (c0 + c1) / 2, r)
            parts.append(cap_box("vent%d%d" % (i, j), c0 + 0.15, c1 - 0.15, r - 0.55, r + 0.55, 4.4, top + 0.15, m["lit"],
                                 0.25))
    # The ribs down the head's and the fuselage's middle.
    for name, base, r0, r1, rad in (("rib_top", "fuse_top", 18.2, 31.0, 0.5), ("rib_low", "fuse_low", 47.4, 56.6, 0.5),
                                    ("rib_head", "head", 6.4, 14.0, 0.55)):
        pts = []
        for i in range(7):
            r = r0 + (r1 - r0) * i / 6
            pts.append((cap_x(CAP_AXIS), cap_y(r), cap_top(base, CAP_AXIS, r) + 0.05))
        rib = mk.tube(name, pts, rad, m["lit"], 10)
        parts.append(k.smooth(rib, 55))
    # The chassis under the channels, the channels' cells and lamps.
    parts.append(cap_box("chassis", 16.0, 33.0, 19.0, 58.4, -4.0, 1.9, m["line"], 0.6))
    for i, (c0, c1) in enumerate(CHANNELS):
        for j, (r0, r1, key) in enumerate(CHANNEL_CELLS):
            parts.append(cap_box("cell%d%d" % (i, j), c0, c1, r0, r1, 1.0, 2.9, m[key], 0.5))
        for j, r in enumerate(CHANNEL_LAMPS):
            c = c1 - 0.95 if i == 0 else c0 + 0.95
            parts.append(k.smooth(k.ellipsoid("lamp%d%d" % (i, j), (cap_x(c), cap_y(r), 3.0), (0.75, 1.0, 0.6),
                                              m["lamp"], 12, 7), 70))
        # dark ribs over the channel between its cells
        for j, (a, b) in enumerate(zip(CHANNEL_CELLS, CHANNEL_CELLS[1:])):
            r = (a[1] + b[0]) / 2
            parts.append(cap_box("bridge%d%d" % (i, j), c0 - 0.2, c1 + 0.2, r - 0.4, r + 0.4, 0.0, 3.7, m["dark"], 0.2, 1))
    # The side pods: a long rounded body, a seam near its foot, a lit strip along its top; the shoulder's housing over
    # it, and the two pipes arching over that: from the neck out and down into the pod.
    for i, (c0, c1) in enumerate(PODS):
        side = -1.0 if i == 0 else 1.0
        parts.append(cap_box("pod%d" % i, c0, c1, 28.6, 50.8, -5.4, 5.6, m["pod"], 1.5, 4))
        parts.append(cap_box("pod_foot%d" % i, c0 + 0.1, c1 - 0.1, 51.2, 57.2, -5.0, 5.1, m["pod"], 1.4, 4))
        parts.append(cap_box("pod_core%d" % i, c0 + 0.8, c1 - 0.8, 27.0, 56.0, -4.0, 3.6, m["line"], 0.0))
        mid = (c0 + c1) / 2
        strip = cap_pipe("pod_strip%d" % i, [(mid, 31.0, 5.45, 0.42), (mid, 49.0, 5.45, 0.42)], m["lit"], 8)
        parts.append(strip)
        parts.append(cap_box("shoulder%d" % i, min(mid - side * 3.6, mid + side * 1.4), max(mid - side * 3.6, mid + side * 1.4),
                             20.6, 28.4, -4.6, 2.6, m["dark"], 0.9, 3))
        out = mid + side * 0.7
        parts.append(cap_pipe("arch%d" % i, [(CAP_AXIS + side * 3.2, 18.9, 4.6, 1.25), (CAP_AXIS + side * 8.4, 18.9, 5.0, 1.25),
                                             (out - side * 0.6, 19.1, 5.2, 1.25), (out + side * 0.2, 20.6, 5.2, 1.25),
                                             (out, 24.0, 5.0, 1.25), (out, 28.4, 4.2, 1.25), (out, 30.0, 3.2, 1.2)], m["lit"], 14))
        for j, r in enumerate((21.6, 26.6)):                      # its clamps
            parts.append(cap_box("arch_clamp%d%d" % (i, j), out - 1.55, out + 1.55, r - 0.45, r + 0.45, 1.5, 6.55, m["pod"],
                                 0.3))
        inner = mid - side * 2.4
        parts.append(cap_pipe("hook%d" % i, [(CAP_AXIS + side * 4.4, 21.2, 3.2, 0.85), (inner - side * 1.0, 21.1, 4.0, 0.85),
                                             (inner, 21.6, 4.2, 0.85), (inner, 24.4, 3.6, 0.85), (inner, 26.6, 2.2, 0.85)],
                              m["hull"], 12))
    # The block in the middle: a rim round a dark round hatch.
    (hc, hr), hw, hl, top = HATCH
    parts.append(cap_box("block", hc - hw, hc + hw, hr - hl, hr + hl, -4.0, top, m["hull"], 0.9, 3))
    ring = mk.lathe("hatch_ring", [(3.1, top - 0.4), (3.2, top + 0.35), (3.5, top + 0.55), (3.85, top + 0.35), (4.0, top - 0.4)],
                    (cap_x(hc), cap_y(hr)), m["lit"], 32, squash=(1.0, 1.28))
    parts.append(k.smooth(ring, 50))
    glass = mk.lathe("hatch_glass", [(0.02, top + 0.55), (1.2, top + 0.5), (2.3, top + 0.3), (3.3, top - 0.1), (3.3, top - 0.6)],
                     (cap_x(hc), cap_y(hr)), m["glass"], 28, squash=(1.0, 1.28))
    parts.append(k.smooth(glass, 60))
    # The yoke from the fuselage's foot over the throat onto the flange; the two red lamps beside it.
    y = [(CAP_AXIS - 1.3, 57.0), (CAP_AXIS + 1.3, 57.0), (CAP_AXIS + 3.4, 60.0), (CAP_AXIS + 3.4, 64.4),
         (CAP_AXIS + 5.0, 65.6), (CAP_AXIS - 5.0, 65.6), (CAP_AXIS - 3.4, 64.4), (CAP_AXIS - 3.4, 60.0)]
    yoke = mk.prism("yoke", [(cap_x(c), cap_y(r)) for c, r in y][::-1], 0.0, 8.7, m["lit"])
    mk.bevel(yoke, 0.55, 3, 30)
    mk.shade(yoke, 40)
    parts.append(yoke)
    for i, side in enumerate((-1.0, 1.0)):
        parts.append(k.smooth(k.ellipsoid("side_lamp%d" % i, (cap_x(CAP_AXIS + side * 5.4), cap_y(61.5), 3.6), (1.1, 1.1, 1.0),
                                          m["lamp"], 14, 8), 70))
    for obj in parts:
        mk.apply(obj)
        k.recalc_normals(obj)
    return parts


def build_capsule(options, only, out, sheet):
    if only is not None and not any(name in only for name, _, _ in CAPSULE_PIECES):
        return
    k.reset()
    m = cap_materials()
    parts = capsule_parts(m)
    triangulate(parts)
    bpy.context.view_layer.update()
    bpy.context.scene.view_settings.view_transform = "Standard"
    low, high = mk.bounds(parts)
    print("== the capsule: %d triangles, x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
        mk.triangles(parts), low.x, high.x, low.y, high.y, low.z, high.z))
    lst = [(name, sprite, box, ((box[0] + box[1]) / 2, (box[2] + box[3]) / 2)) for name, sprite, box in CAPSULE_PIECES]
    fw.export_pieces(parts, lst, cap_key(m), options, sheet, "L", only)


def build():
    options = k.args()
    out = mk.outdir(options)
    only = set(options["only"].split(",")) if "only" in options else None
    sheet = None
    if "check" in options:
        sheets = options["check"]
        sheet = os.path.join(sheets, "enemy_L.png") if os.path.isdir(sheets) else sheets
    results = build_halves(options, only, sheet)
    if sheet:
        for name, score in results.items():
            if score is not None:
                print("overlap %-28s %.3f" % (name, score))
    build_capsule(options, only, out, sheet)



if __name__ == "__main__":
    build()
