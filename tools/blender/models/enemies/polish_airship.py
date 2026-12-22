"""SAVARA's grey airship (SAVARA, SAVARA V, SAVARA Y; episodes 1, 3 and 5), polished (2026-10-20; it replaces
wave3_k.py's zeppelin_whole(), a plain egg with lat-long lines, and wave3_ar_beasts.py's zeppelin_fan()). Sheet I,
seventeen 2x2 sprites, each an enemy of its own (349-365; 1089-1105 in episode 5), which the levels always place
as one 96 x 140 picture and move together (SAVARA's events 2000-2014 and 2500-2514: 39 41 43 45 at x, x + 24, x + 48,
x + 72, the rows 77-83 and 115-121 28 and 56 pixels below them, 154 156 158 at x + 12, x + 36, x + 60 below those,
and 14 frames later 3 and 5 at x + 24 and x + 48 above the first row): the stern I 3, 5 (columns 24-71 of rows 0-27
of the picture), the rows I 39-45, 77-83 and 115-121 (columns 0-95 of rows 28-111) and the nose I 154, 156, 158
(columns 12-83 of rows 112-139). All are ground enemies: the airship floats a little above the ground layer, its
nose down the screen. models.cfg: model zeppelin_<sprite> enemies/zeppelin_<sprite>.glb origin; sprite i <sprite>
zeppelin_<sprite> yaw=0 (as before). I 3, 5, 41 and 43 alternate with 17, 55, 93 and 131, the fan turning: frame
models zeppelin_17, 55, 93, 131 (frame i 17 zeppelin_17 ...), the same pieces with the fan turned by half a blade.
Its damaged look (the dgr sprites 8 further on) is polish_airship_damaged.py's, built from this one.

As the sprites and the whole sheet's 4x upscale draw it, built as an airship in the round:
- The envelope: a long egg of grey fabric, widest (69 pixels) over its middle, rounder at the stern than at the
  nose, its cross-section a flattened ellipse (built floating from 1 to 35 pixels up, the duct's bridge reaching 38;
  exported at 0.72 of that, see below). Its hull is plated (2026-12-22, below) in the sprite's greys: lightest along the
  band left of the crown, darker towards the outline, soonest on the right and towards the nose. Over it lie the
  sprite's few lines as light battens: a contour
  along the flanks that turns round above the nose, three lines either side of the crown's and the crown's own that
  bend in to meet at a small boss ten rows above the outline's foot (where the sprite draws the nose's end) and run
  on to the outline, and two hoops across the back.
- The stern: a grey metal cowl over the envelope's tail with two rounded shoulders either side of a long hub
  fairing (the sprite's grey dome between the red brackets), seams round the shoulders, its front edge swept back
  in a chevron (the sprite's diagonal bands from the brackets to the flanks) with a broad rim. Behind it the fan: a
  red duct round eight broad pale blades on a hub, its axis tilted 30 degrees towards the nose (its back raised),
  so that seen from above its back is the sprite's arch and its sides the arch's legs, which run into the cowl's
  flanks (fairings there); the game's camera looks almost down its axis and sees its broad inlet face (the
  sprite's red band, light along its outer edge). Its front passes under the envelope's belly, where nothing sees
  it, and is left out. The grey bridge rises from the hub fairing's end over the blades to a clamp on the duct's
  back, a dark channel along it with five lamps glowing red to orange (a little).
- On its back: red brackets either side of the hub fairing, the red gate in front of it (a crossbar on a stem,
  four legs, feet on the outer ones) and the red sensor pod on the envelope's crown with its dark visor.
- The gun pods at its sides (the left one built, the right one its mirror image): a red mount (lit along its top)
  on a grey strut from the envelope's flank, a red rod under the strut and a grey coupling across it into which a
  red hose curves down from the cowl's flank; hanging along the envelope a dark steel core in a stack of four red
  rings, a grey box on its outer side, a red hook on its inner one, the broad red band, a grey recoil tube, a red
  clamp, a thin red barrel to its outer side and a grey flared muzzle whose bore, lip and end glow orange (a little:
  the game's bloom burns strong emission white). (A smooth grey bottle with bands until 2026-12-22.)

The envelope's mesh is finer over its top than underneath and coarser on its smaller rings (rings stitched
together), and left out under the cowl. The airship is built whole and cut along the sprites' edges into the
seventeen pieces (polish_arch.cut: the pieces keep the whole's shading across the cuts, their cuts capped), each
moved so that its sprite's centre is its origin (its base on the layer: z = 0 is the ground layer): drawn at their
own places they meet again. The fan's frames are the same cut with the blades turned by 22.5 degrees (eight blades:
the sprites' frames show them at 45 and 135 degrees round the duct, then at 22.5, 67.5, 112.5 and 157.5).

The envelope's look and the pieces' place, 2026-12-19 (the critic's findings on rules 286-300, pieces 39-158: a
raised net of white diamonds that the sprite does not have on a pale flat grey hull, and the pieces a third larger
than their sprites, up the screen from them, with a bare plate beside each netted patch). The net is gone (its
ropes, knots, pillows, the nose hoop, the load ropes, the gores' bulges): the hull is smooth, painted in four greys
as the sprite shades it (FABRIC_ENDS; the mesh is cut along the greys' borders, so they are smooth lines; matte,
roughness 0.85, was one grey 0x0a at 0.72), with the sprite's seams as thin half-round tapes (SEAM_*, HOOPS; radius
0.3, the ropes were 0.34 and 0.42 and of 0x0c) (all of it plated since 2026-12-22, below). The plate beside each patch was the piece's cut face and the shift
its height: the game's camera looks 20 degrees off straight down, so the envelope's top, 35 pixels up, was seen 12
pixels up the screen from its place in the picture, and the cut's face below it. Now each piece is pressed to six
tenths of its height and sheared along the camera's line of sight after the cut (to_camera, as polish_lemon_beetle
and the later pieced bosses do): the camera sees each piece on its own sprite and the cuts' faces edge on (seen from
the playfield's edges a top 21 pixels up still leans a few pixels outward). The --check silhouettes are of the
unsheared pieces from straight above, as before (the whole 0.929, was 0.930). The damaged look's pieces
(polish_airship_damaged.py) are built from this envelope and exported by export_pieces too: exported again with it.
On the critic's board (export/critic/fixes/colour2/models/page_0284.png) each piece now lies on its sprite's box,
the light band, the dark flanks and nose and the seams where the sprite has them.

The hull plated, 2026-12-22 (the model critic's round 2: every hull piece 4-5 of 10, "two grey sheets with faint
lines"). What it was: the four greys lay in hard-edged contour bands across a bare smooth skin, the seams were
hairlines, and the pieces were hollow from their sides (the envelope was left open under the cowl, so no cut through
it closed into a loop that could be capped). Now:
- the skin is plates (plate(), relief()): the sprite's lengthwise lines are light battens in seams pressed 1.9 in,
  the gores bulging between them; narrow joints every nine pixels or so (JOINTS, the sprite's two hoops among them)
  part the gores into plates, each one grey: the sprite's mean there (GREY_MAP, read off the picture; 11 greys, 0x03 to
  0x0d) with a small step to its neighbours; crisp edges (the mesh is cut along every seam and joint);
- rivets along the battens (studs()), three hatches and four vents of the hull's own steel (FITTINGS), a stepped
  mooring boss where the battens meet at the nose, the red gate heavier over a sunk dark well (the sprite's black
  between its legs), a glowing band round the muzzles that shows from above;
- the envelope is closed under the cowl (close()), so every piece is a full body, its cuts capped;
- the pieces keep 0.72 of their height (0.6 before): the hull's top 26 pixels up, its flanks rounder;
- at most 15 materials a piece (spare_materials() gives a piece's least used hull greys to the nearest).
The seams' tables are eased (eased(): they stepped with the sprite's pixels).

Coordinates: 1 unit = 1 game pixel; x = the picture's column edge - 48 (it is symmetric about the middle of column
48: the parts are built about X = x - 0.5 = 0 and moved there, AXIS_X), y = 70 - the row edge, +Z up from the
ground layer. Colours are the sprites' palette indices (palette materials).

Replaces wave3_k.py's airship (zeppelin_whole and its helpers that the red fighter doesn't use, ZEPPELIN_PIECES,
OBJECTS["zeppelin"]), wave3_ar_beasts.py's zeppelin_fan, and with polish_airship_damaged.py wave3_ao_zeppelin.py and
wave3_ao_art.py's ZEP and ZEP_DMG.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (the silhouettes of the
whole and of each piece against enemy_I.png), --preview <prefix> (the whole's and each piece's top and 3/4 views),
--only <model,...> (pieces to export, frames by their own names; "none": none), --whole <file.glb> (the uncut
airship as well, for looking at), --frames 0 (no fan frames).
"""
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
from polish_arch import cut  # noqa: E402  (polish_machine_kit.cut without its material indices shifted twice)

AXIS_X = 0.5
# name, sprite, the box it covers in the whole's coordinates (x0, x1, y0, y1)
PIECES = [(f"zeppelin_{s}", s, box) for s, box in (
    (3, (-24, 0, 42, 70)), (5, (0, 24, 42, 70)),
    (39, (-48, -24, 14, 42)), (41, (-24, 0, 14, 42)), (43, (0, 24, 14, 42)), (45, (24, 48, 14, 42)),
    (77, (-48, -24, -14, 14)), (79, (-24, 0, -14, 14)), (81, (0, 24, -14, 14)), (83, (24, 48, -14, 14)),
    (115, (-48, -24, -42, -14)), (117, (-24, 0, -42, -14)), (119, (0, 24, -42, -14)), (121, (24, 48, -42, -14)),
    (154, (-36, -12, -70, -42)), (156, (-12, 12, -70, -42)), (158, (12, 36, -70, -42)))]
# The fan's frames: the pieces they replace while the fan turns.
FAN_FRAMES = {3: 17, 5: 55, 41: 93, 43: 131}


def cell_of(box):
    """A piece's top left corner in the 96 x 140 picture."""
    return (int(box[0] + 48), int(70 - box[3]))


# --- Numbers ---------------------------------------------------------------------------------------------------

def smoothstep(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def monotone(xs, ys):
    """A smooth curve through (xs, ys) that never overshoots them (monotone cubic)."""
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [(d[i - 1] + d[i]) / 2 if d[i - 1] * d[i] > 0 else 0.0 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
            continue
        a, b = m[i] / d[i], m[i + 1] / d[i]
        if a * a + b * b > 9:
            t = 3 / math.sqrt(a * a + b * b)
            m[i], m[i + 1] = t * a * d[i], t * b * d[i]

    def f(x):
        x = min(max(x, xs[0]), xs[-1])
        i = max(0, min(n - 2, next((j for j in range(n - 1) if x <= xs[j + 1]), n - 2)))
        h = xs[i + 1] - xs[i]
        t = (x - xs[i]) / h
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] +
                (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1])
    return f


def frame_of(t):
    """Two unit vectors perpendicular to t and to each other."""
    ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
    a = t.cross(ref).normalized()
    return a, t.cross(a).normalized()


# --- Materials -------------------------------------------------------------------------------------------------

def materials():
    pal = k.level_palette()

    def mat(name, index, metallic=0.0, roughness=0.5, **kw):
        return k.material("zep_" + name, palette=index, metallic=metallic, roughness=roughness, **kw)
    skin = {"fabric_%d" % i: mat("fabric", i, 0.0, 0.8) for i in FABRIC_GREYS}
    return {
        **skin,
        "fabric": skin["fabric_10"],
        "rope": skin["fabric_13"],
        "steel": mat("steel", 0x08, 0.55, 0.36),
        "steel_light": mat("steel_light", 0x0a, 0.55, 0.3),
        "dark": mat("dark", 0x03, 0.4, 0.5),
        "red": mat("red", 0x46, 0.35, 0.34),
        "red_dark": mat("red_dark", 0x43, 0.35, 0.4),
        "red_light": mat("red_light", 0x49, 0.3, 0.28),
        "blade": mat("blade", 0x0f, 0.1, 0.5),
        "cowl": mat("cowl", 0x0a, 0.35, 0.4),
        "lamp": mat("lamp", 0x74, 0.0, 0.3, emission=pal[0x75], emission_strength=0.5),
        "lamp_hot": mat("lamp_hot", 0x77, 0.0, 0.3, emission=pal[0x78], emission_strength=0.5),
        "fire": mat("fire", 0x78, 0.0, 0.4, emission=pal[0x78], emission_strength=0.6),
        "glass": mat("glass", 0x01, 0.6, 0.08),
    }


# --- The envelope ------------------------------------------------------------------------------------------------
# Its half-width along y (the outline's runs of pixels: the middle of each run, a fifth of a pixel inside), from
# the nose (y -70.35) to the stern's end under the cowl (42.6).
PROFILE = [(-70.35, 0.0), (-70.1, 2.9), (-69.6, 5.1), (-69.0, 7.0), (-68.3, 8.6), (-67.5, 10.2), (-66.5, 11.95),
           (-65.5, 13.5), (-64.5, 14.95), (-63.5, 16.2), (-62.5, 17.35), (-61.5, 18.35), (-60.5, 19.35),
           (-59.5, 20.3), (-58.5, 21.25), (-57.5, 22.2), (-56.0, 23.3), (-54.5, 24.35), (-53.5, 25.15),
           (-52.5, 25.95), (-51.0, 27.05), (-49.0, 28.2), (-46.5, 29.3), (-43.5, 30.35), (-41.0, 31.3), (-38.5, 32.25),
           (-35.0, 33.2), (-31.0, 34.0), (-26.0, 34.28), (-14.0, 34.3), (1.0, 34.28), (4.5, 34.0), (7.0, 33.45),
           (12.0, 32.4), (19.5, 30.3), (25.0, 27.9), (30.0, 24.6), (34.0, 20.9), (37.0, 17.2), (39.5, 13.0),
           (41.2, 8.8), (42.15, 5.0), (42.6, 0.0)]
NOSE_Y, STERN_Y = PROFILE[0][0], PROFILE[-1][0]
R_MAX = 34.3
ZC = 17.0                     # the envelope's axis height
SQ_TOP, SQ_BOT = 0.5, 0.46    # its cross-section: the upper and lower halves' heights over its half-width
_radius = monotone([p[0] for p in PROFILE], [p[1] for p in PROFILE])


def radius(y):
    return max(0.0, _radius(y)) if NOSE_Y < y < STERN_Y else 0.0


def radius_slope(y, h=0.02):
    return (radius(min(y + h, STERN_Y)) - radius(max(y - h, NOSE_Y))) / (min(y + h, STERN_Y) - max(y - h, NOSE_Y))


# The cross-section by arc length: psi runs from -pi to pi round it in equal lengths (0 at the top, +-pi/2 about
# its widest, positive towards +x).
_TH = np.linspace(-math.pi, math.pi, 4001)
_SQ = np.where(np.cos(_TH) >= 0, SQ_TOP, SQ_BOT)
_SX, _SZ = np.sin(_TH), _SQ * np.cos(_TH)
_S = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(_SX), np.diff(_SZ)))])
PERIMETER = _S[-1]            # the unit section's perimeter
_PSI = -math.pi + 2 * math.pi * _S / PERIMETER


def section(psi):
    """The unit section at psi (arrays): x, z and its outward normal (nx, nz) in the XZ plane."""
    th = np.interp(psi, _PSI, _TH)
    c, s = np.cos(th), np.sin(th)
    sq = np.where(c >= 0, SQ_TOP, SQ_BOT)
    nx, nz = sq * s, c
    length = np.hypot(nx, nz)
    return s, sq * c, nx / length, nz / length


def surface(y, psi):
    """The plain envelope (no gores, no net) at y and the angles psi (an array): points and normals (n x 3)."""
    r, dr = radius(y), radius_slope(y)
    sx, sz, nx, nz = section(np.asarray(psi, dtype=float))
    pts = np.stack([r * sx, np.full_like(sx, y), ZC + r * sz], axis=1)
    ny = -dr * (nx * sx + nz * sz)
    nrm = np.stack([nx, ny, nz], axis=1)
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    return pts, nrm


# --- The hull's plating (2026-12-22) ----------------------------------------------------------------------------
# The sprite's lengthwise lines (SEAM_*, below) are battens in pressed seams: between them the skin bulges, a gore each,
# RELIEF deep at a seam; across it narrow joints every nine pixels or so (JOINTS: the sprite's two hoops among them)
# part the gores into plates. Every plate has one grey, the sprite's mean there (GREY_MAP) a little lighter or darker
# than its neighbour's.
RELIEF, RELIEF_SHARP, RELIEF_BROAD = 1.9, 1.1, 5.0
JOINT_DEPTH, JOINT_WIDTH = 0.42, 0.5
# The joints across: the crown's y, how far they fall to |x| = their span, the power of the fall.
JOINTS = [(26.0, 6.0, 25.0, 1.7), (17.5, 7.0, 25.0, 1.7), (9.3, 8.0, 25.0, 1.7), (0.5, 11.5, 26.0, 1.7),
          (-9.5, 11.5, 26.0, 1.7), (-19.0, 11.5, 26.0, 1.7), (-28.0, 11.5, 26.0, 1.7), (-36.5, 11.0, 24.0, 1.7),
          (-44.5, 10.0, 20.0, 1.7), (-52.0, 9.0, 16.0, 1.7)]
# The dark well the red gate stands in (the sprite's black between its legs): its middle, half-size, corners, depth.
WELL = (0.0, 16.6, 6.9, 6.6, 1.6, 2.0)
# The sprite's greys over the hull (the pod, the gate and the lines left out), tenths of a palette index, every 6
# pixels: rows y 36 to -72, columns x -36 to 36.
GREY_MAP = """
20 60 80 100 105 105 105 95 85 70 55 40 20
20 60 80 100 105 105 105 95 85 70 55 40 20
20 60 80 100 105 105 105 95 85 70 55 40 20
20 60 85 100 105 105 105 95 85 70 55 40 20
20 60 85 100 105 110 105 95 85 70 55 40 20
20 65 90 100 110 110 105 95 85 70 55 40 20
20 70 90 100 110 110 110 95 85 70 55 40 20
20 70 90 100 110 110 110 95 85 70 50 40 20
20 70 90 100 110 110 110 90 80 65 45 35 20
20 70 90 100 110 110 110 90 75 60 45 35 20
20 60 80 95 100 100 100 80 70 55 40 30 20
20 60 70 90 90 90 90 75 60 50 40 30 15
20 50 70 80 80 80 75 65 55 45 35 25 10
15 40 60 70 75 75 70 55 45 35 25 20 10
15 30 45 55 65 65 60 45 40 30 20 15 10
15 25 35 45 55 55 50 40 30 25 15 10 10
15 20 30 35 40 40 35 30 20 20 10 10 10
15 20 20 30 30 30 20 20 15 10 10 10 10
10 10 10 10 10 10 10 10 10 10 10 10 10"""
FABRIC_GREYS = (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)
FABRICS = tuple("fabric_%d" % i for i in FABRIC_GREYS)       # dark to light
_GREY = np.array([[float(v) / 10 for v in row.split()] for row in GREY_MAP.strip().splitlines()])


def grey_at(x, y):
    """The hull's grey at (x, y) (x from its axis) as a palette index (a float): the sprite's, lighter by a shade and
    more in its darkest parts (the game's light reads the greys darker, and nothing of it may drown in the black)."""
    c = min(max((x + 36.0) / 6.0, 0.0), 11.999)
    r = min(max((36.0 - y) / 6.0, 0.0), 17.999)
    i, j = int(r), int(c)
    f, g = r - i, c - j
    v = ((_GREY[i, j] * (1 - g) + _GREY[i, j + 1] * g) * (1 - f) + (_GREY[i + 1, j] * (1 - g) + _GREY[i + 1, j + 1] * g) * f)
    return 3.6 + 0.77 * v


def fabric_key(value):
    """The hull material nearest to a grey."""
    return "fabric_%d" % min(FABRIC_GREYS, key=lambda i: abs(i - value))


def joint_y(joint, x):
    y0, fall, span, power = joint
    return y0 - fall * (np.abs(x) / span) ** power


_LINES = None


def lines_of():
    """The lengthwise seams for the relief and the plates: a list of (y ascending, x at them), and the U's (|x|)."""
    global _LINES
    if _LINES is None:
        def line(points):
            pts = sorted((y, x) for x, y in chaikin(eased([(x, y) for y, x in points])))
            return np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
        top = 33.0
        foot = (POLE[1], POLE[0])
        crown = [(top, 0.0), (-50.0, 0.0), foot, (-69.5, POLE[0])]
        half = [(top, 9.6)] + [(y, x * 0.5) for y, x in SEAM_D[1:-1]] + [foot]
        side = [(y, min(30.0, radius(y) - 2.0)) for y in np.arange(top, -20.5, -3.0)] + SEAM_U
        _LINES = ([line([(top, SEAM_B[0][1])] + SEAM_B[1:] + [foot]), line([(top, SEAM_C[0][1])] + SEAM_C[1:] + [foot]),
                   line(crown), line(half), line([(top, SEAM_D[0][1])] + SEAM_D[1:] + [foot])], line(side))
    return _LINES


def seam_fields(x, y):
    """Signed distances across the hull at (x, y) (arrays) to each lengthwise seam (columns; the U's last), and which
    of them count there (a seam ends at the pole)."""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    straight, side = lines_of()
    out, ok = [], []
    for ys, xs in straight:
        out.append(x - np.interp(y, ys, xs))
        ok.append(y > ys[0])
    ys, xs = side
    foot = ys[0]
    out.append(np.where(y > foot, np.abs(x) - np.interp(y, ys, xs), np.abs(x) + (foot - y)))
    ok.append(np.ones(len(x), bool))
    return np.stack(out, 1), np.stack(ok, 1)


_SEGMENTS = None


def seam_distance(x, y):
    """How far (x, y) (arrays) lies from the nearest lengthwise seam."""
    global _SEGMENTS
    if _SEGMENTS is None:
        straight, (ys, xs) = lines_of()
        polylines = [np.stack([lx, ly], 1) for ly, lx in straight]
        polylines += [np.stack([xs * s, ys], 1) for s in (-1, 1)]
        polylines += [np.array([POLE] + ray) for ray in SEAM_RAYS]
        _SEGMENTS = (np.concatenate([p[:-1] for p in polylines]), np.concatenate([p[1:] for p in polylines]))
    a, b = _SEGMENTS
    p = np.stack([np.atleast_1d(x), np.atleast_1d(y)], 1).astype(float)
    d = b - a
    best = np.full(len(p), 1e9)
    for i in range(0, len(p), 4000):
        q = p[i:i + 4000, None, :] - a[None]
        t = np.clip((q * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
        best[i:i + 4000] = np.linalg.norm(q - t[..., None] * d[None], axis=2).min(1)
    return best


def well_distance(x, y):
    cx, cy, hw, hh, r, _ = WELL
    qx, qy = np.abs(np.asarray(x) - cx) - (hw - r), np.abs(np.asarray(y) - cy) - (hh - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def relief(x, y):
    """How far the plated skin lies off the plain envelope at (x, y) (arrays; negative: pressed in): full at the
    plates' middles, RELIEF down at the seams, the joints pressed in, the gate's well sunk."""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
    d = seam_distance(x, y)
    out = -RELIEF * (0.55 * np.exp(-d / RELIEF_SHARP) + 0.45 * np.exp(-(d / RELIEF_BROAD) ** 2))
    for joint in JOINTS:
        dj = np.abs(y - joint_y(joint, x)) / np.hypot(1.0, joint[1] / joint[2] * joint[3] * (np.abs(x) / joint[2]) ** 0.7)
        out -= JOINT_DEPTH * np.exp(-(dj / JOINT_WIDTH) ** 2)
    w = np.clip(-well_distance(x, y) / 0.8, 0.0, 1.0)
    return out * (1 - w) - (WELL[5] + 0.0) * w


def pillow(y, psi):
    """The relief at y and the angles psi (an array)."""
    pts, _ = surface(y, np.atleast_1d(np.asarray(psi, dtype=float)))
    return relief(pts[:, 0], pts[:, 1])


def split_top(bm, top, values, ok=None):
    """polish_machine_kit.split_along at 0 for the hull's upper skin only (top: a set of vertices); ok: the vertices
    where the line runs."""
    made = set()
    for e in list(bm.edges):
        a, b = e.verts
        if a not in top or b not in top or (ok is not None and not (ok[a] and ok[b])):
            continue
        fa, fb = values[a], values[b]
        if fa * fb < 0 and min(abs(fa), abs(fb)) > 1e-4:
            _, v = bmesh.utils.edge_split(e, a, fa / (fa - fb))
            top.add(v)
            made.add(v)
            values[v] = 0.0
            if ok is not None:
                ok[v] = True
    zero = made | {v for v in top if abs(values.get(v, 1.0)) <= 1e-4 and (ok is None or ok.get(v))}
    for f in list(bm.faces):
        ends = [v for v in f.verts if v in zero]
        if len(ends) == 2 and not any(ends[1] in e.verts for e in ends[0].link_edges):
            bmesh.utils.face_split(f, ends[0], ends[1])


SNAP = 0.3                    # a vertex this near a seam is moved onto it


def plate(obj, m):
    """The plain envelope plated: its upper skin cut along the seams, the joints and the well's edge, every plate
    painted its grey, then the relief pressed in."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.normal_update()
    top = {v for v in bm.verts if v.co.z >= ZC - 0.01 and NOSE_Y + 0.3 < v.co.y < STERN_Y - 0.3}
    count = len(lines_of()[0]) + 1
    for i in range(count):
        verts = [v for v in bm.verts if v in top]
        f, ok = seam_fields([v.co.x for v in verts], [v.co.y for v in verts])
        for v, fv, good in zip(verts, f[:, i], ok[:, i]):          # onto the seam, those next to it
            if good and 1e-4 < abs(fv) < SNAP and v.co.y > -52.0:
                x = v.co.x - (fv if i < count - 1 else math.copysign(fv, v.co.x))
                r = radius(v.co.y)
                if abs(x) < r - 0.4:
                    z = ZC + SQ_TOP * math.sqrt(r * r - x * x)
                    v.co = Vector((x, v.co.y, z))
        f, ok = seam_fields([v.co.x for v in verts], [v.co.y for v in verts])
        split_top(bm, top, dict(zip(verts, f[:, i])), dict(zip(verts, ok[:, i])))
    for joint in JOINTS:
        split_top(bm, top, {v: float(v.co.y - joint_y(joint, v.co.x)) for v in top})
    split_top(bm, top, {v: float(well_distance(v.co.x, v.co.y)) for v in top})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.normal_update()
    faces = list(bm.faces)
    centres = np.array([f.calc_center_median() for f in faces])
    f, ok = seam_fields(centres[:, 0], centres[:, 1])
    bits = ((f > 0) & ok) @ (1 << np.arange(count))
    rows = sum((centres[:, 1] > joint_y(j, centres[:, 0])).astype(int) for j in JOINTS)
    well = well_distance(centres[:, 0], centres[:, 1]) < 0
    cells = {}
    for i, face in enumerate(faces):
        side = 1 if centres[i, 0] > 0 else 0
        cells.setdefault((int(bits[i]), int(rows[i]), side, face.normal.z < -0.02), []).append(i)
    for key, members in cells.items():
        area = np.array([faces[i].calc_area() for i in members])
        grey = float((np.array([grey_at(*centres[i, :2]) for i in members]) * area).sum() / area.sum())
        tone = (0.55, -0.25, 0.1, -0.5, 0.35)[(key[0] * 3 + key[1] * 2 + key[2]) % 5]
        slot = mk.slot_of(obj, m[fabric_key(grey + tone if not key[3] else 4)])
        for i in members:
            faces[i].material_index = slot if not well[i] else mk.slot_of(obj, m["fabric_3"])
    # The relief, along the plain hull's normals.
    verts = list(bm.verts)
    normals = [v.normal.copy() for v in verts]
    lift = relief([v.co.x for v in verts], [v.co.y for v in verts])
    for v, n, d in zip(verts, normals, lift):
        v.co += n * float(d)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return obj


def envelope_point(y, psi, lift=0.0, with_pillow=True):
    """Points of the envelope as built (with_pillow: its plates' relief), lifted off it along its normal."""
    psi = np.atleast_1d(np.asarray(psi, dtype=float))
    pts, nrm = surface(y, psi)
    out = np.full(len(psi), float(lift))
    if with_pillow:
        out = out + pillow(y, psi)
    return pts + nrm * out[:, None], nrm


def envelope_stations(y_end, step_at=None):
    """The envelope's rings from its nose to y_end: about ENV_STEP (or step_at(y)) pixels apart along its
    outline."""
    ys = []
    y = NOSE_Y
    while True:
        base = step_at(y) if step_at else ENV_STEP
        step = base / math.sqrt(1 + radius_slope(min(max(y, NOSE_Y + 0.05), STERN_Y - 0.05)) ** 2)
        y += max(step, 0.1)
        if y >= y_end:
            break
        ys.append(y)
    return ys


ENV_STEP = 1.0                # the envelope's mesh: about this many pixels apart over its top and flanks
ENV_TOP = math.radians(118.0)  # (|psi| up to this), three times coarser underneath


def ring_angles(y):
    """The angles round the ring at y, fewer on the smaller rings; always starting at -pi, with -ENV_TOP and
    ENV_TOP among them, so that the rings' regions line up."""
    arc = PERIMETER * max(radius(y), 0.3) / (2 * math.pi)       # pixels per unit of psi
    n_top = max(8, int(round(2 * ENV_TOP * arc / ENV_STEP)))
    half = max(2, int(round((math.pi - ENV_TOP) * arc / (ENV_STEP * 3.0))))
    out = [-math.pi + (math.pi - ENV_TOP) * i / half for i in range(half)]
    out += [-ENV_TOP + 2 * ENV_TOP * i / n_top for i in range(n_top)]
    out += [ENV_TOP + (math.pi - ENV_TOP) * i / half for i in range(half)]
    return out


def stitch(faces, a, b, ta, tb):
    """Triangles between two closed rings of vertex indices a and b at the angles ta, tb (both from -pi up)."""
    na, nb = len(a), len(b)
    ta = list(ta) + [ta[0] + 2 * math.pi]
    tb = list(tb) + [tb[0] + 2 * math.pi]
    i = j = 0
    while i < na or j < nb:
        if j >= nb or (i < na and ta[i + 1] <= tb[j + 1]):
            faces.append((a[i], a[(i + 1) % na], b[j % nb]))
            i += 1
        else:
            faces.append((a[i % na], b[(j + 1) % nb], b[j]))
            j += 1


_COWL_PSI = np.linspace(-math.pi, math.pi, 361)
_COWL_FRONT = None


def cowl_front_at(psi):
    """cowl_front, interpolated."""
    global _COWL_FRONT
    if _COWL_FRONT is None:
        _COWL_FRONT = np.array([cowl_front(a) for a in _COWL_PSI])
    return np.interp(psi, _COWL_PSI, _COWL_FRONT)


def envelope(m, step_at=None, angles_at=None):
    """The fabric: rings stitched together, fewer points on the smaller rings; under the cowl it is left out.
    step_at(y) and angles_at(y) may make it finer in places (the damaged look's wounds)."""
    y_end = COWL_TIP + 3.0
    verts, faces, rings, hidden = [Vector((0.0, NOSE_Y, ZC))], [], [], []
    for y in envelope_stations(y_end, step_at):
        ta = angles_at(y) if angles_at else ring_angles(y)
        pts, _ = envelope_point(y, ta, with_pillow=False)
        start = len(verts)
        verts += [Vector(p) for p in pts]
        rings.append((list(range(start, start + len(ta))), ta))
        hidden += [y > f + 2.2 for f in cowl_front_at(np.array(ta))]
    hidden = [False] + hidden
    first, ta = rings[0]
    for i in range(len(first)):
        faces.append((0, first[(i + 1) % len(first)], first[i]))
    for (a, ta), (b, tb) in zip(rings, rings[1:]):
        stitch(faces, a, b, ta, tb)
    faces = [f for f in faces if not all(hidden[v] for v in f)]
    body = k.mesh_object("envelope", verts, faces, m["fabric"])
    close(body)
    plate(body, m)
    return k.smooth(body, CREASE)


CREASE = 33.0                 # the plates' edges are sharper than this


def close(obj):
    """The hole under the cowl filled, so that the envelope is a closed body and its cuts can be capped."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    rim = [e for e in bm.edges if e.is_boundary]
    if rim:
        filled = bmesh.ops.holes_fill(bm, edges=rim, sides=0)
        bmesh.ops.triangulate(bm, faces=filled["faces"])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()


# --- The net's ropes -------------------------------------------------------------------------------------------

def rope_mesh(name, paths, radius_, mat, lift=0.06):
    """Half-round ropes lying on the envelope along paths of (y, psi): one object."""
    verts, faces = [], []
    for path in paths:
        if len(path) < 2:
            continue
        pts, nrms = [], []
        for y, psi in path:
            p, n = envelope_point(y, [psi], lift=lift)
            pts.append(Vector(p[0]))
            nrms.append(Vector(n[0]))
        ring_start = len(verts)
        for i, (p, n) in enumerate(zip(pts, nrms)):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            t = (t - n * t.dot(n)).normalized()
            b = t.cross(n).normalized()
            for a in (0.0, 62.0, 118.0, 180.0):   # half round, its feet a little in the fabric
                ar = math.radians(a)
                sink = 0.08 if a in (0.0, 180.0) else 0.0
                verts.append(p + b * math.cos(ar) * radius_ + n * (math.sin(ar) * radius_ * 1.05 - sink))
        n_ring = 4
        count = len(pts)
        for i in range(count - 1):
            for j in range(n_ring - 1):
                a = ring_start + i * n_ring + j
                faces.append((a, a + 1, a + 1 + n_ring, a + n_ring))
        # the ends rounded off: a point beyond each end
        for end, step in ((0, 1), (count - 1, -1)):
            p, n = pts[end], nrms[end]
            t = (pts[end] - pts[end + step]).normalized()
            verts.append(p + t * radius_ * 0.8 + n * radius_ * 0.3)
            c = len(verts) - 1
            base = ring_start + end * n_ring
            for j in range(n_ring - 1):
                faces.append((base + j, c, base + j + 1) if step == 1 else (base + j + 1, c, base + j))
    obj = k.mesh_object(name, verts, faces, mat)
    k.recalc_normals(obj)
    return k.smooth(obj, 70)


def resample_path(points, spacing):
    """A path of (y, psi) resampled about `spacing` pixels apart on the envelope."""
    xyz = []
    for y, psi in points:
        p, _ = surface(y, np.array([psi]))
        xyz.append(Vector(p[0]))
    lengths = [0.0]
    for a, b in zip(xyz, xyz[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    total = lengths[-1]
    if total < 1e-6:
        return []
    count = max(1, int(math.ceil(total / spacing)))
    out, j = [], 0
    for i in range(count + 1):
        s = total * i / count
        while j < len(lengths) - 2 and lengths[j + 1] < s:
            j += 1
        seg = lengths[j + 1] - lengths[j]
        t = (s - lengths[j]) / seg if seg > 1e-9 else 0.0
        (y0, p0), (y1, p1) = points[j], points[j + 1]
        out.append((y0 + (y1 - y0) * t, p0 + (p1 - p0) * t))
    return out


# The seams (2026-12-19; a diamond net of ropes lay here before): the sprite's few thin lines, each a shade lighter
# than the fabric under it, as (x, y) in the picture (x from the axis) laid on the envelope's top. Lengthways: a
# contour 30 from the axis (the columns 18 and 78) that turns round above the nose in a U (its foot in row 128),
# and the lines B (25 left of the axis), C (14 left), the crown's (from under the pod), D (19 right), which bend in
# towards the nose and meet in row 129 (POLE: the sprite draws the nose's end there, ten rows up from the outline's
# foot), from where three short ones run on down to the outline. Across: two hoops, arcs whose middles lie up the
# screen (rows 61 and 69 at the crown).
SEAM_R = 0.45
POLE = (0.6, -59.5)
SEAM_U = [(-20.5, 30.0), (-30.5, 28.3), (-35.5, 26.5), (-40.5, 24.5), (-45.5, 21.0), (-48.5, 19.5), (-50.5, 17.5),
          (-52.5, 15.5), (-54.5, 12.5), (-55.5, 10.5), (-56.5, 8.0), (-57.5, 5.0), (-58.5, 2.0), (-58.9, 0.0)]  # y, |x|
SEAM_B = [(30.0, -25.0), (-11.5, -25.0), (-16.0, -24.0), (-23.0, -23.0), (-28.0, -22.0), (-31.0, -21.0),
          (-33.5, -20.0), (-36.0, -19.0), (-38.0, -18.0), (-40.0, -17.0), (-41.5, -16.0), (-43.0, -15.0),
          (-44.5, -14.0), (-46.0, -13.0), (-48.5, -11.5), (-49.5, -10.0), (-50.5, -9.0), (-51.5, -8.0), (-52.5, -7.0),
          (-53.5, -6.0), (-54.5, -4.5)]                                                                       # y, x
SEAM_C = [(30.0, -14.0), (-9.5, -14.0), (-13.0, -13.5), (-20.5, -12.0), (-26.5, -11.0), (-31.5, -10.0), (-34.5, -9.0),
          (-38.0, -8.0), (-40.5, -7.0), (-43.5, -6.0), (-46.0, -5.0), (-48.0, -4.0), (-51.0, -3.0), (-53.5, -2.0),
          (-54.5, -1.0)]
SEAM_D = [(30.0, 19.0), (-10.5, 19.0), (-21.5, 18.5), (-24.5, 18.0), (-30.0, 17.0), (-32.5, 16.0), (-34.5, 15.5),
          (-38.0, 14.5), (-39.5, 13.5), (-41.0, 13.0), (-44.0, 12.0), (-46.5, 11.0), (-48.5, 10.0), (-49.5, 8.5),
          (-50.5, 8.0), (-51.5, 7.5), (-52.5, 6.5), (-53.5, 5.5), (-56.5, 4.0)]
SEAM_RAYS = [[(-2.0, -60.5), (-4.0, -61.5), (-8.0, -62.5), (-12.0, -63.3), (-14.5, -63.7)],
             [(3.5, -60.5), (4.2, -61.5), (5.2, -62.5), (7.0, -63.5), (8.6, -64.5), (11.0, -65.5)],
             [(0.6, -64.0), (0.6, -68.6)]]                                                                    # x, y
# The hoops: the crown's y, how far they fall to |x| = their span, the power of the fall, from x to x.
HOOPS = [(9.3, 8.0, 25.0, 1.7, -25.0, 19.0), (0.5, 11.5, 26.0, 1.7, -25.0, 29.0)]


def eased(points, passes=4):
    """A line read off the sprite's pixels with its steps smoothed out (its ends kept)."""
    pts = [tuple(p) for p in points]
    for _ in range(passes):
        pts = [pts[0]] + [tuple((a + 2 * b + c) / 4 for a, b, c in zip(p, q, r))
                          for p, q, r in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
    return pts


def chaikin(points, times=2):
    """An open line of points with its corners cut (the ends kept)."""
    for _ in range(times):
        out = [points[0]]
        for a, b in zip(points, points[1:]):
            out.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            out.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        out.append(points[-1])
        points = out
    return points


def seam_path(points, spacing=0.9):
    """A line of the picture (x, y) as a path (y, psi) on the envelope's top: kept inside its outline, left out
    where the cowl covers it."""
    runs, run = [], []
    for x, y in chaikin(eased(points)):
        y = min(max(y, NOSE_Y + 0.9), STERN_Y - 0.9)
        reach = max(radius(y) - 0.8, 0.1)
        x = min(max(x, -reach), reach)
        if y < cowl_edge(x) - 0.4:
            run.append((y, psi_at(x, y)))
        elif run:
            runs.append(run)
            run = []
    if run:
        runs.append(run)
    return [resample_path(r, spacing) for r in runs if len(r) > 1]


def seam_shade(m, x, y):
    """A batten's grey at (x, y): two shades lighter than the plates there."""
    return m[fabric_key(grey_at(x, y) + 1.8)]


def net(m):
    """The envelope's seams (the objects are still named net_*: the damaged look takes them away over its
    wounds by that name) and the boss where they meet."""
    straight, (sy, sx) = lines_of()
    lines = []
    for i, (ly, lx) in enumerate(straight):
        if i != 3:                                                       # (the half line is a joint only)
            low = -6.4 if i == 2 else 27.0
            at = np.linspace(min(low, ly[-1]), max(ly[0], POLE[1]), 70)
            lines.append([(float(np.interp(y, ly, lx)), float(y)) for y in at])
    turn = [(float(x), float(y)) for y, x in zip(sy, sx) if y < 27.0]
    lines.append([(-x, y) for x, y in reversed(turn)] + turn[1:])
    for ray in SEAM_RAYS:
        lines.append([POLE] + ray)
    paths = [p for line in lines for p in seam_path(line)]
    seams = rope_mesh("net_seams", paths, SEAM_R, m["rope"])
    hoops = []
    studs(m)
    for y0, fall, span, power, x0, x1 in HOOPS:
        count = int(round(x1 - x0))
        xs = [x0 + (x1 - x0) * i / count for i in range(count + 1)]
        hoops += seam_path([(x, y0 - fall * (abs(x) / span) ** power) for x in xs])
    hoop = rope_mesh("net_hoop", hoops, SEAM_R, m["rope"])
    for obj in (seams, hoop):
        mk.paint(obj, lambda c, n: seam_shade(m, c.x, c.y))
    boss(m)
    fittings(m)


def on_hull(obj, x, y, lift=0.0):
    """Moves a part built standing on z = 0 round (0, 0) onto the hull's nominal skin at (x, y)."""
    p, n = envelope_point(y, [psi_at(x, y)], lift=lift, with_pillow=False)
    p, n = Vector(p[0]), Vector(n[0])
    along = (Vector((0, 1, 0)) - n * n.y).normalized()
    across = along.cross(n).normalized()
    obj.data.transform(Matrix(((across.x, along.x, n.x, p.x), (across.y, along.y, n.y, p.y),
                               (across.z, along.z, n.z, p.z), (0, 0, 0, 1))))
    return obj


def boss(m):
    """The mooring boss where the battens meet at the nose: a stepped steel cap with a dark socket."""
    ring_ = mk.lathe("nose_cap", [(3.1, -2.2), (3.1, -0.9), (2.75, -0.45), (2.0, -0.35), (1.75, -0.75), (1.35, -0.75)],
                     (0.0, 0.0), m["steel_light"], 16)
    mk.paint(ring_, lambda c, n: m["dark"] if math.hypot(c.x, c.y) < 1.8 else None)
    knob = mk.dome("nose_knob", (0.0, 0.0), (1.2, 1.2, 1.3), -0.8, m["steel_light"], segments=12, steps=4)
    for obj in (ring_, knob):
        on_hull(k.smooth(obj, 40), *POLE)


def studs(m):
    """Rivets along the battens, a row either side: four-sided studs (small lights from above)."""
    verts, faces, greys = [], [], []
    straight, (sy, sx) = lines_of()
    rows = [(ly, lx, side) for i, (ly, lx) in enumerate(straight) if i != 3 for side in (-1, 1)]
    rows += [(sy, sx * s, side) for s in (-1, 1) for side in (-1, 1)]
    for ly, lx, side in rows:
        lo = max(ly[0], -50.0 if (ly is not sy) else -46.0)
        y = lo + 0.9
        while y < 27.0:
            x = float(np.interp(y, ly, lx)) + side * STUD_AT
            y += STUD_PITCH
            if (y > cowl_edge(x) - 1.6 or abs(x) > radius(y) - 1.4 or well_distance(x, y) < 0.8 or
                    (abs(x) < 4.6 and y > -9.0) or min(abs(y - float(joint_y(j, x))) for j in JOINTS) < 0.7):
                continue
            p, n = envelope_point(y, [psi_at(x, y)], lift=-0.05)
            p, n = Vector(p[0]), Vector(n[0])
            a, b = frame_of(n)
            base = len(verts)
            verts += [p + a * STUD_R, p + b * STUD_R, p - a * STUD_R, p - b * STUD_R, p + n * STUD_R * 1.1]
            faces += [(base + i, base + (i + 1) % 4, base + 4) for i in range(4)]
            greys += [seam_shade(m, x, y)] * 4
    obj = k.mesh_object("net_studs", verts, faces, m["rope"])
    k.recalc_normals(obj)
    for poly, mat in zip(obj.data.polygons, greys):
        poly.material_index = mk.slot_of(obj, mat)
    return k.smooth(obj, 180)


STUD_AT, STUD_PITCH, STUD_R = 1.35, 2.9, 0.34
# Hatches and vents let into the plates (the hull's own steel): (kind, x, y, half-width, half-length).
FITTINGS = [("hatch", -16.6, -28.7, 2.6, 2.9), ("vent", 13.9, -18.3, 2.5, 2.8), ("hatch", 26.6, -4.1, 1.8, 2.5),
            ("vent", -19.5, 8.6, 2.4, 2.6), ("vent", 24.6, -47.2, 1.7, 2.1), ("vent", -24.6, -47.2, 1.7, 2.1)]


def fittings(m):
    for i, (kind, x, y, hw, hh) in enumerate(FITTINGS):
        light = m[fabric_key(grey_at(x, y) + 1.6)]
        low = m[fabric_key(grey_at(x, y) - 0.6)]
        parts = []
        if kind == "hatch":
            coaming = mk.box("fit%d_rim" % i, -hw, hw, -hh, hh, -1.0, 0.35, light)
            mk.bevel(coaming, 0.55, segments=2, angle=60)
            lid = mk.box("fit%d_lid" % i, -hw + 0.75, hw - 0.75, -hh + 0.75, hh - 0.75, 0.0, 0.75, low)
            mk.bevel(lid, 0.35, segments=1, angle=60)
            grip = mk.box("fit%d_grip" % i, -hw * 0.4, hw * 0.4, -0.3, 0.3, 0.6, 1.15, light)
            parts = [coaming, lid, grip]
        else:
            frame = mk.box("fit%d_rim" % i, -hw, hw, -hh, hh, -1.0, 0.5, light)
            hole = mk.box("fit%d_hole" % i, -hw + 0.6, hw - 0.6, -hh + 0.6, hh - 0.6, -0.4, 2.0, m["fabric_3"])
            mk.boolean(frame, hole, "DIFFERENCE")
            parts = [frame]
            count = 3
            for j in range(count):
                yy = -hh + 0.6 + (2 * hh - 1.2) * (j + 0.5) / count
                slat = mk.box("fit%d_slat%d" % (i, j), -hw + 0.55, hw - 0.55, yy - 0.5, yy + 0.5, -0.05, 0.12, low)
                slat.data.transform(Matrix.Translation((0, yy, 0)) @ Matrix.Rotation(math.radians(32), 4, "X") @
                                    Matrix.Translation((0, -yy, 0)))
                parts.append(slat)
        for obj in parts:
            on_hull(obj, x, y)


# --- The stern: the cowl and the hub fairing --------------------------------------------------------------------
# The cowl: a metal shell COWL_OFF off the envelope over its tail, its front edge level at y COWL_TIP out to |X|
# COWL_FLAT and swept forward beyond (a chevron: the sprite's diagonal bands from the brackets to the flanks), with a
# rolled rim; two shoulders on it either side of the middle (centre (|X|, y), half-width, half-length, height).
COWL_TIP, COWL_FLAT, COWL_SWEEP = 30.5, 6.0, 0.29
COWL_OFF = 1.15
SHOULDER = ((10.5, 35.2), 8.2, 6.6, 2.4)
# The hub fairing along the middle (the sprite's grey dome between the brackets): from y HUB_Y[0] to HUB_Y[1].
HUB_Y = (25.4, 40.2)


def cowl_edge(x):
    """The cowl's front edge (y) over x."""
    return COWL_TIP - COWL_SWEEP * max(0.0, abs(x) - COWL_FLAT)


def shoulder(x, y):
    (cx, cy), a, b, h = SHOULDER
    d2 = ((abs(x) - cx) / a) ** 2 + ((y - cy) / b) ** 2
    return h * (1 - d2) ** 2 if d2 < 1 else 0.0


def cowl_point(y, psi, lift=0.0):
    p, n = surface(y, np.array([psi]))
    p, n = Vector(p[0]), Vector(n[0])
    return p + n * (COWL_OFF + shoulder(p.x, p.y) + lift), n


def cowl_front(psi):
    """The y where the cowl begins at psi."""
    y = COWL_TIP
    for _ in range(40):
        x = surface(y, np.array([psi]))[0][0][0]
        y = 0.5 * y + 0.5 * cowl_edge(x)
    return y


def cowl(m):
    top = math.radians(100.0)
    angles = [-top + 2 * top * i / 66 for i in range(66)]
    angles += [top + (2 * math.pi - 2 * top) * i / 12 for i in range(12)]
    angles = [a if a <= math.pi else a - 2 * math.pi for a in angles]
    angles.sort()
    fronts = [cowl_front(a) for a in angles]
    rows = 21
    rings = []
    for i in range(rows):
        t = i / rows
        s = t ** 1.15
        ring = []
        for a, y0 in zip(angles, fronts):
            y = y0 + (STERN_Y - 0.05 - y0) * s
            ring.append(cowl_point(y, a)[0])
        rings.append(ring)
    shell = k.loft("cowl", rings, m["cowl"], cap_start=False, end_point=(0, STERN_Y + COWL_OFF, ZC))
    k.smooth(shell, 60)
    # The rim along its front edge, over the top and flanks.
    path, ups = [], []
    for i in range(91):
        a = -top + 2 * top * i / 90
        p, n = cowl_point(cowl_front(a), a, lift=-0.15)
        path.append(p)
        ups.append(n)
    k.smooth(mk.bar("cowl_rim", path, ups, 1.3, 0.85, 0.7, m["steel"], segments=8, power=3.0), 70)
    # Seams round the shoulders.
    (cx, cy), a_, b_, _ = SHOULDER
    for side in (-1, 1):
        pts = []
        for j in range(37):
            ang = 2 * math.pi * j / 36
            x, y = side * (cx + 0.93 * a_ * math.cos(ang)), cy + 0.93 * b_ * math.sin(ang)
            pts.append(cowl_point(y, psi_at(x, y), lift=-0.05)[0])
        k.smooth(mk.tube("cowl_seam_%s" % ("l" if side < 0 else "r"), pts, 0.24, m["dark"], segments=4), 100)
    hub_fairing(m)
    return shell


def psi_at(x, y):
    """The angle psi of the envelope's top at (x, y) (|x| below its half-width there)."""
    r = max(radius(y), 1e-3)
    lo, hi = -math.pi / 2, math.pi / 2
    for _ in range(40):
        mid = (lo + hi) / 2
        if r * section(np.array([mid]))[0][0] < x:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def hub_fairing(m):
    """A long rounded fairing on the cowl's middle from the gate's stem to the bridge's foot."""
    y0, y1 = HUB_Y
    rings = []
    count = 22
    for i in range(1, count):
        y = y0 + (y1 - y0) * i / count
        f = math.sqrt(max(0.0, 1 - ((y - (y0 + 5.0)) / 5.0) ** 2)) if y < y0 + 5.0 else 1.0
        w = 3.5 * f * (1 - 0.12 * smoothstep(y0 + 5, y1, y))
        h = 2.9 * f * (1 - 0.1 * smoothstep(y0 + 5, y1, y))
        z = cowl_point(y, 0.0)[0].z
        rings.append(k.ring(y, max(w, 0.08), 1.0, 16, z=z - 0.4, top=max(h + 0.4, 0.1), bottom=1.6, power=2.2))
    z0 = cowl_point(y0, 0.0)[0].z
    z1 = cowl_point(y1, 0.0)[0].z
    body = k.loft("hub_fairing", rings, m["steel_light"], start_point=(0, y0, z0 - 0.2), end_point=(0, y1 + 0.3, z1))
    return k.smooth(body, 60)


# --- The fan -------------------------------------------------------------------------------------------------------
# The duct: a ring of airfoil section round FAN_C, its axis tilted FAN_TILT from the vertical towards the nose (its
# back raised): in the ring's frame a point is FAN_C + X rho cos(phi) + B rho sin(phi) + A h (phi 0 at +X, 90 at the
# back; h along the axis, its inlet lip up).
FAN_C = Vector((0.0, 37.4, 20.4))
FAN_TILT = math.radians(30.0)
FX = Vector((1.0, 0.0, 0.0))
FB = Vector((0.0, math.cos(FAN_TILT), math.sin(FAN_TILT)))
FA = Vector((0.0, -math.sin(FAN_TILT), math.cos(FAN_TILT)))
# Its section (rho, h), closed: from the exit's trailing edge up the inner wall, over the broad inlet face (which
# the game's camera sees almost face on: the sprite's band), down the outside. Its edges up to DUCT_INNER are the
# inner wall (dark red), then the inlet face (red), the outer edge (light red) up to DUCT_RIM, the rest red.
DUCT = [(20.2, -5.0), (19.75, -3.6), (19.5, -1.8), (19.4, 0.2), (19.45, 2.2), (19.6, 3.6), (19.9, 4.45), (20.4, 4.9),
        (21.2, 5.08), (22.2, 5.15), (23.2, 5.08), (23.95, 4.85), (24.45, 4.35), (24.68, 3.6), (24.72, 2.2),
        (24.6, 0.4), (24.3, -1.4), (23.75, -3.0), (22.95, -4.3), (21.9, -5.1)]
DUCT_INNER, DUCT_RIM = 6, 14
DUCT_SEGMENTS = 96
DUCT_HIDDEN = (math.radians(215.0), math.radians(325.0))   # its front under the envelope's belly: left out
BLADES = 8
BLADE_ROOT, BLADE_TIP = 3.0, 18.9


def fan_point(rho, phi, h):
    return FAN_C + FX * (rho * math.cos(phi)) + FB * (rho * math.sin(phi)) + FA * h


def duct(m):
    n = len(DUCT)
    verts, faces, mats = [], [], []
    for j in range(DUCT_SEGMENTS):
        phi = 2 * math.pi * j / DUCT_SEGMENTS
        verts += [fan_point(rho, phi, h) for rho, h in DUCT]
    for j in range(DUCT_SEGMENTS):
        phi = 2 * math.pi * (j + 0.5) / DUCT_SEGMENTS
        if DUCT_HIDDEN[0] < phi < DUCT_HIDDEN[1]:
            continue
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            c, d = ((j + 1) % DUCT_SEGMENTS) * n + (i + 1) % n, ((j + 1) % DUCT_SEGMENTS) * n + i
            faces.append((a, b, c, d))
            mats.append(2 if i < DUCT_INNER else 1 if 12 <= i < DUCT_RIM else 0)
    # the open ends closed
    for phi0 in DUCT_HIDDEN:
        j = int(round(phi0 / (2 * math.pi) * DUCT_SEGMENTS))
        faces.append(tuple(j * n + i for i in range(n)))
        mats.append(2)
    obj = k.mesh_object("duct", verts, faces, m["red"])
    obj.data.materials.append(m["red_light"])
    obj.data.materials.append(m["red_dark"])
    for poly, mi in zip(obj.data.polygons, mats):
        poly.material_index = mi
    k.recalc_normals(obj)
    return k.smooth(obj, 50)


def blade(name, phi0, mat):
    """One broad blade at angle phi0: sections across the radius, pitched, twisted and cambered."""
    stations = [BLADE_ROOT, 4.5, 7.0, 10.0, 12.8, 15.4, 17.3, 18.4, BLADE_TIP]
    rings = []
    for rho in stations:
        f = (rho - BLADE_ROOT) / (BLADE_TIP - BLADE_ROOT)
        chord = 4.2 + 3.0 * f ** 0.8
        if rho > 17.3:
            chord *= 0.8 + 0.2 * math.sqrt(max(0.0, (BLADE_TIP - rho) / (BLADE_TIP - 17.3)))
        pitch = math.radians(30.0 - 12.0 * f)
        thick = 0.75 - 0.38 * f
        camber = 0.3 * chord / 6.0
        er = FX * math.cos(phi0) + FB * math.sin(phi0)
        et = -FX * math.sin(phi0) + FB * math.cos(phi0)
        along = et * math.cos(pitch) + FA * math.sin(pitch)
        normal = -et * math.sin(pitch) + FA * math.cos(pitch)
        centre = FAN_C + er * rho
        ring = []
        for j in range(12):
            a = 2 * math.pi * j / 12
            u = math.cos(a)                       # along the chord, -1..1
            v = math.sin(a)
            shape = math.sqrt(max(0.0, 1 - u * u))
            d = camber * (1 - u * u) + v * thick / 2 * (0.35 + 0.65 * shape)
            ring.append(centre + along * (u * chord / 2) + normal * d)
        rings.append(ring)
    tip = FAN_C + (FX * math.cos(phi0) + FB * math.sin(phi0)) * (BLADE_TIP + 0.12)
    obj = k.loft(name, rings, mat, end_point=tip)
    return k.smooth(obj, 50)


def fan_blades(m, phase=0):
    """The eight blades; phase 1: turned half a blade (the sprites' second frame)."""
    blades = []
    for i in range(BLADES):
        phi = 2 * math.pi * i / BLADES + (math.pi / BLADES if phase else 0.0)
        blades.append(blade("blade_%d" % i, phi, m["blade"]))
    return blades


def fan_hub(m):
    """The fan's hub (inside the cowl's tail)."""
    hub = k.lathe("fan_hub", [(-2.4, 0.0), (-2.4, 3.2), (-1.8, 3.6), (1.2, 3.6), (1.8, 3.1), (2.6, 1.8), (3.0, 0.0)],
                  m["steel"], segments=24)
    # the lathe runs along Y: its Y becomes the fan's axis (X stays, Z goes to -B)
    hub.data.transform(Matrix(((FX.x, FA.x, -FB.x, FAN_C.x), (FX.y, FA.y, -FB.y, FAN_C.y), (FX.z, FA.z, -FB.z, FAN_C.z),
                               (0, 0, 0, 1))))
    return k.smooth(hub, 50)


def frame_matrix(origin, along, up):
    """Local (x across, y along, z up) to world."""
    along = along.normalized()
    up = (up - along * up.dot(along)).normalized()
    across = along.cross(up).normalized()
    return Matrix(((across.x, along.x, up.x, origin.x), (across.y, along.y, up.y, origin.y),
                   (across.z, along.z, up.z, origin.z), (0, 0, 0, 1)))


# The bridge from the hub fairing's back (BRIDGE[0]) up over the blades to the duct's back rim (BRIDGE[1]), and the
# lamps in its channel (y of their middles, lengths along it; the lowest two the hottest).
BRIDGE = (Vector((0.0, 39.4, 28.4)), Vector((0.0, 51.7, 36.5)))
LAMPS = [(50.2, 1.4, "lamp"), (48.2, 1.4, "lamp"), (46.2, 1.4, "lamp"), (44.2, 1.4, "lamp_hot"),
         (42.2, 1.4, "lamp_hot")]


def bridge(m):
    p0, p1 = BRIDGE
    d = (p1 - p0)
    length = d.length
    up = Vector((0.0, -d.normalized().z, d.normalized().y))
    to_world = frame_matrix(p0, d, up)
    parts = []

    def box(name, x0, x1, y0, y1, z0, z1, mat, bevel=0.0):
        obj = mk.box(name, x0, x1, y0, y1, z0, z1, mat)
        if bevel:
            mk.bevel(obj, bevel, segments=2)
        parts.append(obj)
        return obj
    box("bridge_base", -4.2, 4.2, -1.0, length + 0.6, -1.8, -0.2, m["steel"], 0.45)
    box("bridge_rail_l", -4.2, -2.0, -0.6, length + 0.4, -0.5, 1.35, m["steel_light"], 0.5)
    box("bridge_rail_r", 2.0, 4.2, -0.6, length + 0.4, -0.5, 1.35, m["steel_light"], 0.5)
    box("bridge_channel", -2.05, 2.05, 0.4, length - 0.4, -0.5, 0.25, m["dark"])
    for i, (y, h, mat) in enumerate(LAMPS):
        t = (y - p0.y) / d.normalized().y
        box("lamp_%d" % i, -1.65, 1.65, t - h / 2, t + h / 2, 0.1, 0.62, m[mat], 0.12)
    box("bridge_foot", -4.5, 4.5, -2.0, 2.2, -2.6, 0.9, m["steel"], 0.5)
    for obj in parts:
        obj.data.transform(to_world)
    # The clamp over the duct's back rim: a block in the duct's own frame, wrapping its lip.
    c = mk.box("bridge_clamp", -4.4, 4.4, 20.4, 25.5, -3.4, 6.3, m["steel"])
    mk.bevel(c, 0.7, segments=2)
    c.data.transform(Matrix(((1, 0, 0, FAN_C.x), (0, FB.y, FA.y, FAN_C.y), (0, FB.z, FA.z, FAN_C.z), (0, 0, 0, 1))))
    parts.append(c)
    return parts


def duct_boots(m):
    """Fairings where the duct's sides run into the cowl's flanks."""
    for side in (-1, 1):
        # walk the duct's middle line forward from its side until it is inside the cowl
        phi = 0.0
        while phi > -math.radians(70):
            q = fan_point(22.8, (math.pi - phi) if side < 0 else phi, 0.0)
            if inside_cowl(q):
                break
            phi -= math.radians(1.0)
        j = fan_point(22.8, (math.pi - phi) if side < 0 else phi, 0.0)
        tangent = (fan_point(22.8, (math.pi - phi + 0.01) if side < 0 else phi - 0.01, 0.0) - j).normalized()
        radial = (j - FAN_C - FA * (j - FAN_C).dot(FA)).normalized()
        boot = k.ellipsoid("duct_boot_%s" % ("l" if side < 0 else "r"), (0, 0, 0), (2.4, 3.6, 5.6), m["cowl"], 14, 8)
        mat_ = Matrix(((radial.x, tangent.x, FA.x, j.x), (radial.y, tangent.y, FA.y, j.y),
                       (radial.z, tangent.z, FA.z, j.z), (0, 0, 0, 1)))
        boot.data.transform(mat_)
        k.smooth(boot, 60)


def inside_cowl(p):
    """Whether p is inside the cowl's shell (or the envelope)."""
    r = radius(p.y)
    if r <= 0:
        return False
    x, z = p.x, p.z - ZC
    sq = SQ_TOP if z >= 0 else SQ_BOT
    rr = r + COWL_OFF
    return (x / rr) ** 2 + (z / (sq * r + COWL_OFF)) ** 2 < 1.0


# --- On its back: the brackets, the gate, the sensor pod ----------------------------------------------------------

def top_point(x, y, lift=0.0, pillows=True):
    """The envelope's top as built at (x, y) (or without the net's pillows), lifted along its normal: point and
    normal."""
    p, n = envelope_point(y, [psi_at(x, y)], lift=lift, with_pillow=pillows)
    return Vector(p[0]), Vector(n[0])


def bar_on(name, a, b, half_width, top, bottom, mat, on_cowl=False, step=1.2, power=3.0):
    """A red bar along the straight line a-b (x, y) standing on the envelope (or the cowl)."""
    length = math.dist(a, b)
    count = max(2, int(math.ceil(length / step)))
    path, ups = [], []
    for i in range(count + 1):
        x = a[0] + (b[0] - a[0]) * i / count
        y = a[1] + (b[1] - a[1]) * i / count
        if on_cowl and y > cowl_edge(x) - 0.2:
            p, n = cowl_point(y, psi_at(x, y), lift=0.7)
        else:
            p, n = top_point(x, y, lift=1.0, pillows=False)
        path.append(p)
        ups.append(n)
    obj = mk.bar(name, path, ups, half_width, top, bottom, mat, segments=10, power=power)
    return k.smooth(obj, 50)


def frames(m):
    red, dark_red = m["red"], m["red_dark"]
    for side, tag in ((-1, "l"), (1, "r")):
        bar_on("bracket_%s" % tag, (side * 10.2, 26.7), (side * 10.2, 33.6), 1.05, 1.5, 1.4, red, on_cowl=True)
        bar_on("bracket_prong_%s" % tag, (side * 10.2, 31.0), (side * 5.8, 31.0), 1.2, 1.25, 1.4, red, on_cowl=True)
    bar_on("gate_bar", (-7.6, 23.0), (7.6, 23.0), 1.85, 2.4, 1.8, red)
    bar_on("gate_stem", (0.0, 23.5), (0.0, 27.8), 1.5, 1.7, 1.2, red, on_cowl=True)
    for side in (-1, 1):
        tag = "l" if side < 0 else "r"
        bar_on("gate_leg_in_%s" % tag, (side * 3.6, 22.6), (side * 3.6, 9.0), 1.25, 1.7, 1.8, red)
        bar_on("gate_leg_out_%s" % tag, (side * 8.4, 22.6), (side * 8.4, 11.6), 1.2, 1.7, 1.8, red)
        bar_on("gate_foot_%s" % tag, (side * 5.6, 10.9), (side * 10.5, 10.9), 1.2, 1.3, 1.8, dark_red)
    # The sensor pod on the crown with its dark visor, on a darker collar.
    base = top_point(0.0, 0.2, pillows=False)[0].z - 0.4
    mk.dome("pod", (0.0, 0.0), (2.9, 6.0, 2.9), base - 0.5, red, segments=28, steps=9, power=2.3)
    mk.dome("pod_collar", (0.0, 0.0), (3.6, 6.8, 1.25), base - 0.6, dark_red, segments=28, steps=5, power=2.6)
    visor = k.ellipsoid("pod_visor", (0.0, -1.9, base + 1.95), (1.2, 1.6, 0.85), m["glass"], 16, 8)
    k.smooth(visor, 60)


# --- The gun pods ----------------------------------------------------------------------------------------------------
GUN_X, GUN_Z = -42.7, 12.6      # the left pod's axis
BARREL_X, BARREL_Z = -45.0, 11.7


def gun(m):
    """The left gun pod (the right one is its mirror image)."""
    parts = []
    lathe = lambda name, prof, mat, x, z, seg=28: parts.append(k.smooth(k.lathe(name, prof, mat, segments=seg,
                                                                                 axis_x=x, axis_z=z), 50))
    # A steel core with a stack of red cooling rings round its upper half, the broad red band, the grey recoil tube
    # below it and a clamp where the barrel starts (2026-12-22: a smooth bottle before, "a fire extinguisher").
    lathe("gun_body", [(-19.4, 0.0), (-19.3, 1.9), (-18.7, 2.5), (-8.2, 2.5), (-7.6, 3.1), (-7.4, 2.5), (7.6, 2.5),
                       (8.15, 0.0)], m["steel_light"], GUN_X, GUN_Z, 20)
    mk.paint(parts[-1], lambda c, n: m["dark"] if c.y > -7.0 else None)
    for i, y in enumerate((5.6, 3.1, 0.6, -1.9)):
        lathe("gun_ring%d" % i, [(y - 0.85, 2.3), (y - 0.75, 3.45), (y - 0.4, 3.8), (y + 0.4, 3.8), (y + 0.75, 3.45),
                                 (y + 0.85, 2.3)], m["red"], GUN_X, GUN_Z, 22)
    lathe("gun_band", [(-7.9, 2.4), (-7.7, 4.0), (-7.2, 4.4), (-5.2, 4.4), (-4.7, 4.0), (-4.5, 2.4)], m["red"], GUN_X, GUN_Z, 24)
    lathe("gun_tube_ring", [(-13.6, 2.4), (-13.5, 2.85), (-12.7, 2.85), (-12.6, 2.4)], m["steel"], GUN_X, GUN_Z, 20)
    lathe("gun_band2", [(-20.4, 0.0), (-20.3, 2.6), (-19.9, 3.0), (-18.0, 3.0), (-17.6, 2.6), (-17.5, 2.4)], m["red_dark"],
          GUN_X, GUN_Z, 20)
    # The ammunition box along the pod's outer side.
    drum = mk.box("gun_box", -47.6, -45.6, -3.4, 5.6, GUN_Z - 2.6, GUN_Z + 2.4, m["steel"])
    mk.bevel(drum, 0.55, segments=2)
    parts.append(drum)
    lathe("gun_barrel", [(-30.0, 0.0), (-30.0, 1.15), (-19.0, 1.15), (-18.6, 0.0)], m["red"],
          BARREL_X, BARREL_Z, 16)
    lathe("gun_barrel_ring", [(-23.6, 1.0), (-23.4, 1.45), (-22.2, 1.45), (-22.0, 1.0)], m["red_dark"],
          BARREL_X, BARREL_Z, 16)
    lathe("gun_muzzle", [(-34.2, 1.5), (-35.3, 1.62), (-35.6, 2.05), (-35.45, 2.55), (-35.0, 2.78), (-33.2, 2.6),
                         (-32.9, 2.1), (-32.3, 2.1), (-32.0, 2.55), (-30.4, 2.55), (-29.9, 1.9), (-29.4, 0.0)], m["steel_light"], BARREL_X, BARREL_Z, 24)
    lathe("gun_bore", [(-34.3, 0.0), (-34.3, 1.52), (-35.25, 1.6)], m["dark"], BARREL_X, BARREL_Z, 24)
    lathe("gun_fire", [(-34.85, 0.0), (-34.75, 1.05), (-34.35, 1.45), (-34.2, 0.0)], m["fire"], BARREL_X, BARREL_Z, 16)
    lathe("gun_fire_ring", [(-35.66, 1.62), (-35.72, 1.85), (-35.66, 2.15), (-35.5, 2.0)], m["fire"],
          BARREL_X, BARREL_Z, 24)
    lathe("gun_fire_band", [(-35.25, 2.55), (-35.2, 2.95), (-34.3, 2.95), (-34.2, 2.55)], m["fire"],
          BARREL_X, BARREL_Z, 24)                  # (seen from above: the sprite's orange muzzle)
    # The red pipe down its inner side.
    side_pipe = [(GUN_X + 4.0, -0.6, GUN_Z + 1.4), (GUN_X + 4.6, -1.8, GUN_Z + 0.6), (GUN_X + 4.6, -9.5, GUN_Z + 0.6),
                 (GUN_X + 4.0, -10.6, GUN_Z + 1.2)]
    parts.append(k.smooth(mk.tube("gun_pipe_side", side_pipe, 0.6, m["red"], segments=10), 50))
    # The mount at the pod's upper end, its cap, the strut to the envelope's flank with a red rod under it.
    mount = mk.box("gun_mount", -47.3, -39.7, 8.4, 15.6, 9.2, 17.4, m["red"])
    mk.bevel(mount, 1.5, segments=3)
    parts.append(mount)
    mk.paint(mount, lambda c, n: m["red_light"] if n.z > 0.8 else None)
    cap = k.lathe("gun_cap", [(-41.4, 0.0), (-41.3, 1.5), (-40.9, 2.0), (-33.4, 2.0), (-33.0, 1.5), (-32.9, 0.0)],
                  m["steel"], segments=16)
    cap.data.transform(Matrix(((0, 1, 0, 0), (1, 0, 0, 17.3), (0, 0, -1, 15.9), (0, 0, 0, 1))))   # along X at (y, z)
    k.recalc_normals(cap)
    parts.append(k.smooth(cap, 50))
    strut = mk.box("gun_strut", -40.2, -30.4, 11.2, 15.6, 12.2, 15.4, m["steel"])
    mk.bevel(strut, 0.6, segments=2)
    parts.append(strut)
    rod = mk.box("gun_rod", -46.9, -33.0, 9.9, 11.1, 10.6, 12.0, m["red"])
    mk.bevel(rod, 0.35, segments=1)
    parts.append(rod)
    # The hose from the cowl's flank down to the cap.
    x0, y0 = -25.6, 24.6
    start = cowl_point(y0, psi_at(x0, y0))[0]
    hose = [(start.x, start.y, start.z - 0.4, 1.15), (-29.8, 24.0, start.z + 0.5, 1.15),
            (-33.6, 23.0, start.z - 0.6, 1.15), (-36.0, 21.2, 20.6, 1.15), (-36.6, 19.2, 18.5, 1.15),
            (-36.7, 17.8, 17.2, 1.15)]
    parts.append(k.smooth(mk.smooth_tube("gun_hose", hose, m["red"], segments=10, iterations=2), 60))
    collar = k.ellipsoid("gun_hose_collar", (start.x, start.y, start.z - 0.2), (1.9, 1.9, 0.9), m["red_dark"], 16, 6)
    parts.append(k.smooth(collar, 60))
    return parts


def mirror_x(objects):
    out = []
    for obj in objects:
        name = obj.name[:-2] + "_r" if obj.name.endswith("_l") else obj.name + "_r"
        copy = k.mirror_x(obj, name)
        copy.data.name = name
        out.append(copy)
    return out


# --- Build -------------------------------------------------------------------------------------------------------

def shift(objects):
    for obj in objects:
        mk.apply(obj)
        obj.data.transform(Matrix.Translation((AXIS_X, 0, 0)))


def build_whole(fan_phase=0):
    """The whole airship, its parts as objects (moved onto the picture's axis); returns them and the materials."""
    m = materials()
    envelope(m)
    net(m)
    cowl(m)
    duct(m)
    fan_hub(m)
    fan_blades(m, fan_phase)
    bridge(m)
    duct_boots(m)
    frames(m)
    mirror_x(gun(m))
    whole = mk.meshes()
    shift(whole)
    bpy.context.view_layer.update()
    return whole, m


def turn_fan(whole, m, phase):
    """The whole with its blades replaced by the fan turned to `phase`."""
    kept = []
    for obj in whole:
        if obj.name.startswith("blade_"):
            bpy.data.objects.remove(obj)
        else:
            kept.append(obj)
    blades = fan_blades(m, phase)
    shift(blades)
    bpy.context.view_layer.update()
    return kept + blades


def whole_mask(sheet):
    """The seventeen sprites' silhouettes placed as the levels place them: 96 x 140."""
    mask = [[False] * 96 for _ in range(140)]
    for _, sprite, box in PIECES:
        c0, r0 = cell_of(box)
        part = k.sprite_mask(sheet, sprite)
        for y in range(28):
            for x in range(24):
                if part[y][x]:
                    mask[r0 + y][c0 + x] = True
    return mask


# For the game's camera (2026-12-19): it looks down the screen's length, VIEW_TILT off straight down, so it saw the
# envelope's top (35 pixels up) twelve pixels up the screen from where the sprite draws it, and each piece that much
# out of its sprite's box. The pieces are pressed to PRESS of their height (the envelope's top at 26) and each point
# is moved along the camera's line of sight to its height (y - z tan T: polish_lemon_beetle's shear, the normals with
# it), after the cut: the camera sees each piece on its own sprite, the cuts' faces edge on.
VIEW_TILT = 20.0
PRESS = 0.72
TAN_T = math.tan(math.radians(VIEW_TILT))


def to_camera(objects):
    for obj in objects:
        mesh = obj.data
        normals = [Vector(cn.vector) for cn in mesh.corner_normals]
        for v in mesh.vertices:
            v.co.z *= PRESS
            v.co.y -= v.co.z * TAN_T
        out = [Vector((n.x, n.y, n.z / PRESS + TAN_T * n.y)).normalized() for n in normals]
        mesh.normals_split_custom_set([tuple(n) for n in out])
        mesh.update()


MOST_MATERIALS = 15           # the game keeps 15 a model


def spare_materials(objects):
    """No more than MOST_MATERIALS on a piece: its least used hull greys go to the nearest grey it has."""
    def used():
        area = {}
        for obj in objects:
            for poly in obj.data.polygons:
                mat = obj.data.materials[poly.material_index]
                area[mat.name] = area.get(mat.name, 0.0) + poly.area
        return area
    while True:
        area = used()
        greys = {int(n.rsplit("@", 1)[1]): n for n in area if n.startswith("zep_fabric@")}
        if len(area) <= MOST_MATERIALS or len(greys) < 3:
            return
        least = min(greys, key=lambda i: area[greys[i]])
        nearest = min((i for i in greys if i != least), key=lambda i: (abs(i - least), i))
        for obj in objects:
            names = [mat.name if mat else "" for mat in obj.data.materials]
            if greys[least] in names:
                slot = mk.slot_of(obj, bpy.data.materials[greys[nearest]])
                old = names.index(greys[least])
                for poly in obj.data.polygons:
                    if poly.material_index == old:
                        poly.material_index = slot


def export_pieces(whole, m, pieces, out, sheet=None, preview=None, names=None):
    """Cuts the whole into the given pieces (name, sprite, box) and exports them, pressed and sheared for the game's
    camera (to_camera; the check against the sprite is of the piece from straight above, before that); names: the
    models' names (by sprite) if not the pieces' own."""
    for name, sprite, box in pieces:
        model = names.get(sprite, name) if names else name
        parts = [p for p in (cut(src, box, m["dark"]) for src in whole) if p is not None]
        mk.transform(parts, Matrix.Translation((-(box[0] + box[1]) / 2, -(box[2] + box[3]) / 2, 0)))
        bpy.context.view_layer.update()
        for src in whole:
            src.hide_render = True
        if sheet:
            mk.compare("%s (I %d)" % (model, sprite), mk.coverage(parts, 24, 28), k.sprite_mask(sheet, sprite))
        spare_materials(parts)
        to_camera(parts)
        mk.report(model, parts, os.path.join(out, model + ".glb"))
        if STATS:
            for obj in sorted(parts, key=lambda o: -mk.triangles([o]))[:10]:
                print("    %-20s %6d" % (obj.name, mk.triangles([obj])))
        if preview:
            mk.preview(preview + model, parts)
        for obj in parts:
            bpy.data.objects.remove(obj)
        for src in whole:
            src.hide_render = False


STATS = False


def build():
    global STATS
    k.reset()
    options = k.args()
    STATS = "stats" in options
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    whole, m = build_whole()
    print("whole airship: %d triangles, %d objects" % (mk.triangles(whole), len(whole)))
    for obj in sorted(whole, key=lambda o: -mk.triangles([o]))[:12]:
        print("   %-18s %6d" % (obj.name, mk.triangles([obj])))
    sheet = os.path.join(options["check"], "enemy_I.png") if "check" in options else None
    if sheet:
        mk.compare("whole (I 3 5 / 39-45 / 77-83 / 115-121 / 154-158)", mk.coverage(whole, 96, 140), whole_mask(sheet))
    bpy.context.scene.view_settings.view_transform = "Standard"
    if "preview" in options:
        mk.preview(options["preview"] + "zeppelin_whole", whole, size=(96, 140), scale=6, distance=4.0)
    if "whole" in options:
        mk.export(whole, options["whole"])
    pieces = [p for p in PIECES if not only or p[0] in only]
    export_pieces(whole, m, pieces, out, sheet, options.get("preview"))
    if options.get("frames", "1") != "0":
        names = {s: "zeppelin_%d" % f for s, f in FAN_FRAMES.items()}
        frames_ = [p for p in PIECES if p[1] in FAN_FRAMES and (not only or names[p[1]] in only)]
        if frames_:
            whole = turn_fan(whole, m, 1)
            if "whole" in options:
                mk.export(whole, options["whole"].replace(".glb", "_fan.glb"))
            export_pieces(whole, m, frames_, out, None, options.get("preview"), names)


if __name__ == "__main__":
    build()
