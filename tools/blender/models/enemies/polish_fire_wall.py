"""The wall of fire that sweeps down FLEET and LAVA RUN (sheet K, 2x2 sprites, 24 x 28 pixels, one frame each;
indestructible), polished (2026-10-20; made again as one rolling body of fire on 2026-12-22, see the end). models.cfg:
model fire_head_l / fire_head_c / fire_head_r / fire_mid_l ... fire_tail_r ... origin; sprite k 89 fire_head_l yaw=0
glow=36:0.1:121:6:-5 and so on.

The game builds the wall from a row of three head sprites (K 89, 91, 93), rows of the three middle sprites (K 51, 53,
55) and a row of the three tail sprites (K 13, 15, 17), 72 pixels wide, all moving down the screen together (enemies
713-721, ymove 4). FLEET's events (2640-2652 and on, sky layer) put the head at the bottom, four middle rows above it
and the tail on top, every 24 pixels (the sprites are 28 high: the rows overlap by 4); LAVA RUN's (2040-2050, on the
ground layer, carried by its scroll) put the fourth middle row 28 pixels above the third and the tail 20 above it.
Episode 6's HOARD II places it as FLEET does.
The head sprites are the tail's upside down (K 89's row r is K 13's row 26 - r). One frame each: one model a piece.

As the sprites and their 4x upscales draw it: a long rounded column of fire, white-hot all down its middle (the
fire ramp 7's 7f), yellow and orange flame tongues streaking along its sides (7b-7e, 78-7a) and a ragged dark red rim
(73-77), its ends rounded, the tail's top and the head's bottom ending in two flame tips (the gap at columns 39-41 of
the 72).

The model: one billowing mass of fire rushing down the screen. Its body rolls up from the sprites' outline as a
quarter of an ellipse (body(): 6 pixels, 8 in the middle); out of it grow tongues of flame (Tongue) that lie along
the stream like overlapping scales: no front of their own, a crest that rises up the screen and a point that stands
clear of the next one's back, long and short, 2 to 5 pixels over the body (the whole 12.6 high), all bent by one
sway(). Small ones lean out over the rim and down to the layer (the red rim), eight trail off the tail's end to
uneven points, and the head's front curls down to the layer in lobes, seven tongues running back from them.

The heat (heat_of) is the fire ramp's shades: by how far inside the outline a point lies, hotter on the crests, cooler
towards the tongues' tips, in the creases behind them (what stands higher round a point: survey's "around") and at
the foot; cut into bands of the ramp's own palette indices (smooth contours, polish_orb_red.band_split).

The pieces: every row's top is worked out as a height over the layer on a fine raster (Fire.survey) and each piece is
the surface of that field over its own 24 x 24 cell (surface_net). Beyond the cell, on the sides where another piece
goes on, it sinks under the neighbour's surface, raggedly (sunk): drawn together only what lies in a cell shows, and
the neighbours' surfaces are the same field, so there is no seam, no cut face and nothing drawn twice at one height;
alone (on a board) a piece ends as fire does. Along the stream it sinks gently at first, so that LAVA RUN's rows 28
apart still meet, in a shallow crease. The middle's field repeats every 24 pixels exactly (the tongues' copies, the
outline, the sway), and within 14 pixels of the middle row's centre the head's and the tail's fields are the same.

The tongues are designed on a straight column (sides at s = +-W0) and bent to the sprites' outline: the middle
sprites' rows 2-25 repeating, the tail's above y 14 and the head's below -14, blended over 3 pixels; the tongues
follow a softened outline (the sprites' edge steps 3 pixels sideways each period: followed closely, every tongue
kinked at the same height and the wall had shelves across it).

Coordinates as in tyrkit: 1 unit = 1 game pixel, +X right, +Y up the screen, +Z up from the layer (the wall stands on
z = 0; on the sky layer, 22, its 12.6 stay under the player's 44); the whole's origin is the middle row's centre (the
middle sprites' pixel 12, 14), the head row's centre at y = -24, the tail's at +24, the columns' at x = -24, 0, 24.
Each piece's origin is its sprite's centre.

Earlier rounds:
- 2026-10-20: it replaced wave3_o.py's pillow lofted through the sprites' outline and painted with their pixels: a low
  bed cut along the sprites' edges with flame lobes on it.
- 2026-12-19, the critic's finding ("a flat see-through slab in tan and terracotta ... glassy teardrop bubbles"):
  opaque (models.cfg's nine model lines lost "flame", which let the ground show through and the overlaps show as
  seams), matte (roughness 0.9), the lobes all one size, the bed and the inner two thirds white-hot (0x7f, glow 0.42).
- 2026-12-22, the model critic's finding (rules 395-403, overall 2 to 4 of 10: "flat square plates with white eggs on
  them, burnt out to white"): the bed's straight cuts were the plates, the lobes' round fronts the eggs, and an all
  0x7f middle under nine glow discs had no form left. The bed and the lobes are gone, the body, the tongues, the
  sunk edges and the crease-darkened heat above replace them. White (0x7f) only on the crests, pale yellow and yellow
  between, orange in the creases, red at the rim; the bands glow 0.14 to 0.42 (below 0.2 all over, the wall looked like
  painted wood, its shaded sides olive). models.cfg: the glow orange (0x79: the automatic pale yellow turned olive
  over LAVA RUN's dark ground), wider and weaker and moved in from the sides (it stood out beside the tail's corners).
  Ideas that failed: tongues as chains of cones merged into the body (worms and horns), the head's front as separate
  curls (fingers), all tongues straight (corn on the cob).
Checked on the board (export/critic/fixes/fire2/models/page_0395.png), in LAVA RUN (4:4 f2180) and FLEET (3:12 f2765,
f2800); before and after: export/ratings/fix/fire.jpg.

Options after "--": --outdir <dir> (default assets/models/enemies), --check <sheets dir> (each piece's silhouette
against enemy_K.png), --preview <prefix> (the wall as a level places it and each piece, from above and tilted),
--only <name,...>, --whole <file.glb> (also exports the wall, for looking at it).
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import polish_machine_kit as mk  # noqa: E402
from polish_machine_kit import k  # noqa: E402
from polish_orb_red import band_split  # noqa: E402

PITCH = 24.0  # the game's rows are 24 pixels apart
# The rows and columns: (name, sprites left to right, the row's centre y in the whole), (name, the column's centre x).
ROWS = [("tail", (13, 15, 17), 24.0), ("mid", (51, 53, 55), 0.0), ("head", (89, 91, 93), -24.0)]
COLUMNS = [("l", -24.0), ("c", 0.0), ("r", 24.0)]
PIECES = [("fire_%s_%s" % (row, col), sprites[i], row, (cx, cy)) for row, sprites, cy in ROWS
          for i, (col, cx) in enumerate(COLUMNS)]
PERIODIC = 14.0  # |y| up to which the whole repeats every PITCH (the middle piece's box)
BLEND = 3.0      # over how many pixels beyond it the outline turns into the head's or the tail's


def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# --- The sprites' outline -----------------------------------------------------------------------------------------

# Each row's first column and the column after its last, in the 72 pixels of a row of three sprites (x = column - 36).
TAIL_EDGES = [(28, 55), (26, 57), (25, 58), (24, 59), (23, 59), (22, 60), (20, 61), (19, 63), (17, 64), (16, 65),
              (15, 66), (15, 66), (14, 66), (14, 66), (14, 65), (13, 65), (13, 65), (12, 66), (12, 66), (12, 67),
              (11, 68), (10, 68), (9, 68), (9, 68)]                     # K 13-17 rows 4-27 (y = 37.5 - row)
MID_EDGES = [(9, 67), (8, 67), (7, 66), (7, 66), (6, 66), (6, 67), (6, 68), (6, 69), (7, 69), (7, 69), (8, 69),
             (8, 70), (8, 70), (8, 69), (7, 68), (7, 69), (8, 70), (8, 70), (8, 70), (8, 70), (9, 71), (10, 71),
             (11, 71), (11, 70), (11, 70), (10, 69), (10, 68), (9, 68)]  # K 51-55 rows 0-27 (y = 13.5 - row)
Y_TOP, Y_BOTTOM = 34.0, -33.0   # the tail's first row's top edge, the head's last row's bottom edge


class Outline:
    """The column's left and right edges at y: the middle sprites' rows 2-25 repeating every 24 pixels, the tail's
    rows above y 14 and the head's (the tail's upside down) below -14, blended in over 3 pixels; each smoothed along
    y (a Gaussian) before blending, so the middle stays exactly periodic. repeating: the middle's alone, as under any
    number of middle rows (the middle pieces')."""

    STEP = 0.5

    def __init__(self, repeating):
        self.repeating = repeating
        self.ys = np.arange(-60.0, 60.0 + self.STEP / 2, self.STEP)
        edges = self.edges(1.1)
        self.left, self.right = edges[:, 0], edges[:, 1]
        edges = self.edges(4.0)      # (the tongues follow a softer line: the sprites' edge steps 3 pixels a period)
        self.soft_left, self.soft_right = edges[:, 0], edges[:, 1]

    def edges(self, sigma):
        offsets = np.arange(-2.0 * sigma, 2.0 * sigma + 0.01, 0.5)
        weights = np.exp(-offsets ** 2 / (2 * sigma ** 2))
        weights /= weights.sum()
        mid = np.array(MID_EDGES[2:26], float) - 36.0   # rows 2-25: y 11.5 ... -11.5
        tail = np.array(TAIL_EDGES, float) - 36.0

        def raw_mid(y):
            f = (11.5 - y) % PITCH
            i = np.floor(f).astype(int)
            t = (f - i)[:, None]
            return mid[i % 24] * (1 - t) + mid[(i + 1) % 24] * t

        def raw_end(rows):
            f = np.clip(rows, 0.0, 23.0)
            i = np.minimum(np.floor(f).astype(int), 22)
            t = (f - i)[:, None]
            return tail[i] * (1 - t) + tail[i + 1] * t

        def smoothed(fn):
            return sum(w * fn(self.ys + o) for o, w in zip(offsets, weights))

        edges = smoothed(raw_mid)
        if not self.repeating:
            ends = np.where((self.ys > 0)[:, None], smoothed(lambda y: raw_end(33.5 - y)),
                            smoothed(lambda y: raw_end(22.0 - np.clip(-10.5 - y, 0.0, 22.0))))
            w = smoothstep(PERIODIC, PERIODIC + BLEND, np.abs(self.ys))[:, None]
            edges = edges * (1 - w) + ends * w
        return edges

    def frame(self, y):
        """The middle and the half-width at y, softened."""
        left, right = np.interp(y, self.ys, self.soft_left), np.interp(y, self.ys, self.soft_right)
        return (left + right) / 2, (right - left) / 2

    def inside(self, x, y):
        """How far points lie inside the outline (negative outside)."""
        on = np.ones(len(self.ys), bool) if self.repeating else (self.ys >= Y_BOTTOM) & (self.ys <= Y_TOP)
        points = np.concatenate([np.stack([self.left[on], self.ys[on]], 1),
                                 np.stack([self.right[on], self.ys[on]], 1)[::-1]])
        a, b = points, np.roll(points, -1, axis=0)
        shape = x.shape
        p = np.stack([x.ravel(), y.ravel()], 1)
        best = np.full(len(p), 1e9)
        for i in range(len(a)):
            ab = b[i] - a[i]
            t = np.clip(((p - a[i]) @ ab) / max(ab @ ab, 1e-9), 0.0, 1.0)
            best = np.minimum(best, ((p - a[i] - t[:, None] * ab) ** 2).sum(1))
        best = np.sqrt(best).reshape(shape)
        within = (x >= np.interp(y, self.ys, self.left)) & (x <= np.interp(y, self.ys, self.right))
        if not self.repeating:
            within &= (y >= Y_BOTTOM) & (y <= Y_TOP)
        return np.where(within, best, -best)


W0 = 30.0  # the straight column's half-width


# --- The body: the rolling mass under the tongues ------------------------------------------------------------------

BODY_INSET = 1.8      # the body's edge lies this far inside the sprites' outline: the tongues' tips make the rim
BODY_HEIGHT = 6.0     # its height where it has rolled up
BODY_ROLL = 14.0      # over how many pixels from its edge it rolls up
BODY_CROWN = 1.8      # how much higher its middle is
FRONT_LOBES = 17      # the head's front curls down in this many lobes round its half circle


def body(x, y, inside, outline):
    """The body's top, smooth: rolled up from its edge as a quarter of an ellipse, crowned; the head's front in lobes
    side by side (creases between them), the tail's end uneven."""
    d = inside - BODY_INSET
    crease = 0.0
    if not outline.repeating:
        round_front = 16.6 * (1 - np.hypot((x - 4.0) / 26.0, (y + 17.0) / 16.6))
        d = np.where(y < -17.0, np.minimum(d, round_front), d)
        angle = np.arctan2(x - 4.0, -(y + 15.0))
        lobe = np.abs(np.cos(angle * FRONT_LOBES / 2 + 0.35 * np.sin(2.0 * angle + 0.6))) ** 0.55
        front = smoothstep(-20.0, -27.0, y)
        near = 1 - smoothstep(1.0, 9.0, inside)
        d = d + front * (3.2 * lobe - 1.7) * near
        crease = front * 2.6 * (1 - lobe) * smoothstep(0.0, 2.0, d) * (1 - smoothstep(6.0, 13.0, inside))
        d = d - smoothstep(22.0, 30.0, y) * (0.9 + 0.8 * np.sin(0.93 * x + 0.6) + 0.5 * np.sin(0.41 * x + 2.0))
    c, w = outline.frame(y)
    u = np.clip((x - c) / w, -1.0, 1.0)
    share = np.clip(d / BODY_ROLL, 0.0, 1.0)
    roll = np.sqrt(np.clip(1 - (1 - share) ** 2, 0.0, 1.0))
    return np.where(d > 0, BODY_HEIGHT * roll + BODY_CROWN * (1 - u * u) * share, 1.2 * d) - crease


# --- The tongues ---------------------------------------------------------------------------------------------------

def sway(x, y):
    """How far the stream bends across: one S a period, elsewhere at every x, so no two tongues bend level."""
    a = 2 * math.pi * y / PITCH
    return 1.7 * np.sin(a + 0.14 * x + 1.0) + 0.7 * np.sin(2 * a - 0.23 * x + 0.4)


class Tongue:
    """A tongue of flame lying along the stream: it grows out of the body (no front of its own), rises as it runs up
    the screen and ends in a point standing clear of what lies behind it. (s, y) its root in the straight column;
    its length, its half-width where it is widest, how far its crest rises over the body (rise), how far its tip
    leans sideways (out), its S-bend (wobble), the height over the layer its tip comes down to (tip: None, it stays
    over the body), and how much it cools towards its tip (cool)."""

    def __init__(self, s, y, length, width, rise, out=0.0, wobble=0.0, tip=None, cool=2.5):
        self.s, self.y, self.length, self.width, self.rise = s, y, length, width, rise
        self.out, self.wobble, self.tip, self.cool = out, wobble, tip, cool

    def moved(self, dy):
        return Tongue(self.s, self.y + dy, self.length, self.width, self.rise, self.out, self.wobble, self.tip, self.cool)

    def spine(self, t):
        """Where its spine runs across the straight column at t."""
        return self.s + self.out * t ** 1.5 + self.wobble * np.sin(1.75 * math.pi * t)

    def half_width(self, t):
        return self.width * (0.6 + 0.4 * smoothstep(0.0, 0.32, t)) * np.maximum(1 - t, 0.0) ** 0.95 + 0.3


LANES = [-25.0, -18.6, -11.2, -3.7, 3.9, 11.4, 18.4, 25.0]
ROOTS = (0.0, 7.4, 3.1, 10.2, 5.6, 1.4, 8.9, 4.3)   # how far each lane's roots are along: no two tips level


def middle_tongues():
    """The middle row's tongues, rooted within a period of its centre (they repeat every PITCH), seeded: eight lanes
    of long ones overlapping like scales, two to a lane, each of its own height, fanning out towards the rim; and the
    rim's own, seven to a side, small, leaning out and down to the layer."""
    rnd = random.Random(11)
    tongues = []
    for i, lane in enumerate(LANES):
        edge = abs(lane) / W0
        for j in range(2):
            y = -12.0 + 12.0 * j + ROOTS[i] + rnd.uniform(-1.6, 1.6)
            rise = (4.8 if (i + j) % 2 else 3.0) * (1 - 0.1 * edge) + rnd.uniform(-0.5, 0.5)
            tongues.append(Tongue(lane + rnd.uniform(-1.4, 1.4), y,
                                  (23.0 if (i + j) % 2 else 17.5) + rnd.uniform(-2.0, 2.0),
                                  (6.2 if (i + j) % 2 else 4.8) + rnd.uniform(-0.6, 0.6), rise,
                                  out=0.14 * lane + rnd.uniform(-1.8, 1.8),
                                  wobble=rnd.choice((-1, 1)) * rnd.uniform(0.0, 0.7), cool=2.4 + 1.6 * edge))
    # (Where the lanes fan apart, a shorter one between them.)
    for s, y, length, width, rise, out in ((15.4, 3.0, 16.0, 4.6, 3.6, 1.4), (15.0, -8.0, 13.0, 3.8, 2.6, 2.2),
                                           (21.8, -4.0, 14.0, 4.2, 3.4, 2.6), (-15.2, -5.0, 14.0, 4.0, 3.0, -1.6)):
        tongues.append(Tongue(s, y, length, width, rise, out=out, wobble=0.4, cool=3.4))
    for side in (-1, 1):
        for i in range(7):
            y = -12.0 + (i + (0.5 if side > 0 else 0.0)) * PITCH / 7 + rnd.uniform(-0.7, 0.7)
            large = i % 2 == 0
            tongues.append(Tongue(
                side * (25.6 + rnd.uniform(-0.7, 0.5)), y, rnd.uniform(9.5, 12.5) if large else rnd.uniform(6.5, 8.5),
                rnd.uniform(2.5, 3.1) if large else rnd.uniform(1.9, 2.3), rnd.uniform(1.4, 2.2),
                out=side * (rnd.uniform(4.6, 5.8) if large else rnd.uniform(3.6, 4.6)),
                wobble=side * rnd.uniform(-0.6, 0.6),
                tip=rnd.uniform(1.4, 2.4) if large else rnd.uniform(0.8, 1.6), cool=5.5))
    return tongues


def tail_tongues():
    """The tail's end: eight tongues trailing off the body's back to points of uneven length, the two longest the
    sprites' two tips (columns 28-38 and 42-55 of the 72)."""
    out = []
    for s, y, length, width, rise, lean, wobble, tip in (
            (-26.0, 18.5, 9.0, 3.0, 2.0, -1.2, 0.5, 1.6), (-19.5, 19.0, 12.2, 3.8, 3.0, -0.6, -0.8, 2.4),
            (-11.0, 18.5, 16.2, 4.6, 4.2, 0.8, 0.9, 3.4), (-3.0, 20.0, 11.6, 3.6, 2.8, -0.5, -0.7, 2.2),
            (4.0, 18.5, 13.4, 3.8, 3.4, -0.9, 0.7, 2.6), (12.0, 18.0, 16.6, 4.7, 4.4, 0.4, -1.0, 3.6),
            (20.0, 19.5, 11.8, 3.6, 2.8, 1.2, 0.8, 2.0), (26.0, 17.5, 10.0, 3.0, 2.2, 1.4, -0.5, 1.6)):
        out.append(Tongue(s, y, length, width, rise, out=lean, wobble=wobble, tip=tip, cool=6.0))
    return out


def head_tongues():
    """The head's: seven tongues growing out of its front's lobes and running back over it; they end below the
    middle rows' cells."""
    out = []
    for s, y, length, width, rise, lean, wobble in (
            (-27.0, -25.5, 10.0, 3.2, 2.2, -2.0, 0.3), (-20.0, -29.0, 13.0, 5.0, 3.4, -1.4, -0.6),
            (-11.5, -31.5, 15.5, 5.6, 4.4, -0.9, 0.7), (-2.5, -31.0, 13.0, 4.8, 3.2, 0.6, -0.6),
            (6.5, -31.5, 16.5, 5.8, 4.6, 0.2, 0.6), (16.0, -30.0, 13.0, 5.0, 3.4, 1.2, -0.5),
            (25.0, -27.0, 12.5, 4.0, 2.8, 2.0, 0.5)):
        out.append(Tongue(s, y, length, width, rise, out=lean, wobble=wobble, cool=3.0))
    return out


# --- The field -----------------------------------------------------------------------------------------------------

FINE = 0.15   # the survey's raster
CREASE = 1.8  # how far a crease's shade reaches
MERGE = 2.6   # how softly the tongues grow out of the body and of one another (per pixel: higher is sharper)


class Fire:
    """The fire of a row: its top over the layer, and its heat."""

    def __init__(self, row):
        self.row = row
        self.outline = Outline(row == "mid")
        self.tongues = []
        for tongue in middle_tongues():
            for dy in {"mid": (-48, -24, 0, 24, 48), "tail": (-24, 0, 24), "head": (-48, -24, 0)}[row]:
                y = tongue.y + dy
                long = tongue.tip is None
                if row == "tail" and y > (17.0 if long else 26.0):
                    continue   # (the tail's own tongues end it)
                if row == "head" and y < (-24.5 if long else -27.5) and y + tongue.length < -13.0:
                    continue   # (the head's own begin it; what reaches the middle row's cells stays)
                self.tongues.append(tongue.moved(dy))
        if row == "tail":
            self.tongues += tail_tongues()
        if row == "head":
            self.tongues += head_tongues()
        self.survey()

    def top(self, x, y):
        """At points (x, y): the fire's top; its body's; and what the tongues there make of the heat."""
        inside = self.outline.inside(x, y)
        base = body(x, y, inside, self.outline)
        c, w = self.outline.frame(y)
        bent = sway(x, y)
        total = np.ones(len(x))
        glow = np.zeros(len(x))
        for tongue in self.tongues:
            t = (y - tongue.y) / tongue.length
            at = np.nonzero((t > 0) & (t < 1.0))[0]
            if not len(at):
                continue
            t = t[at]
            squeeze = w[at] / W0
            v = x[at] - bent[at] - c[at] - tongue.spine(t) * squeeze
            lean = tongue.out * 1.5 * t ** 0.5 * squeeze / tongue.length
            across = np.abs(v) / np.sqrt(1 + lean * lean) / (tongue.half_width(t) * np.maximum(squeeze, 0.75))
            near = across < 2.5
            at, t, across = at[near], t[near], across[near]
            if not len(at):
                continue
            c1, w1 = self.outline.frame(y[at])
            sx = c1 + bent[at] + tongue.spine(t) * w1 / W0
            under = np.maximum(body(sx, y[at], self.outline.inside(sx, y[at]), self.outline), 0.0)
            wide = tongue.half_width(t)
            crest = under - 0.8 + (np.minimum(tongue.rise, 1.7 * wide) + 0.8) * smoothstep(-0.1, 0.7, t)
            if tongue.tip is not None:
                down = smoothstep(0.35, 1.0, t)
                crest = crest * (1 - down) + np.minimum(tongue.tip, 2.0 * wide) * down
            if self.row == "head":
                crest = crest - 6.0 * (1 - smoothstep(-32.0, -25.0, y[at]))   # (none of them over the front)
            height = crest - (np.minimum(tongue.rise, 2.2 * wide) + 1.0) * across ** 1.8
            weight = np.exp(MERGE * np.clip(height - base[at], -12.0, 14.0))
            total[at] += weight
            glow[at] += weight * (1.1 * (1 - across ** 1.5) * smoothstep(0.0, 0.3, t) -
                                  tongue.cool * smoothstep(0.42, 1.0, t))
        return base + np.log(total) / MERGE, base, glow / total, inside

    def survey(self):
        """The row's top, its heat's share from the tongues, the outline and the creases (how far what lies within
        CREASE pixels stands over each point), once, on a fine raster: what the pieces are made from."""
        cy = {"tail": 24.0, "mid": 0.0, "head": -24.0}[self.row]
        self.x0, self.y0 = -45.0, cy - 21.0
        nx, ny = int(90.0 / FINE) + 1, int(42.0 / FINE) + 1
        gx, gy = np.meshgrid(self.x0 + FINE * np.arange(nx), self.y0 + FINE * np.arange(ny), indexing="ij")
        height, _, glow, inside = (v.reshape(nx, ny) for v in self.top(gx.ravel(), gy.ravel()))
        around = np.zeros_like(height)
        for i in range(8):
            a = i * math.pi / 4
            dx, dy = int(round(CREASE * math.cos(a) / FINE)), int(round(CREASE * math.sin(a) / FINE))
            around += np.clip(np.roll(height, (dx, dy), (0, 1)) - height, 0.0, 4.0) / 8
        steep = np.gradient(height, FINE, axis=0) ** 2 + np.gradient(height, FINE, axis=1) ** 2
        slope = np.sqrt(1 + np.minimum(steep, 16.0))
        self.maps = np.stack([height, glow, inside, around, slope], -1)

    def at(self, x, y):
        """The survey at points: top, glow, inside, around, slope."""
        fx = np.clip((x - self.x0) / FINE, 0, self.maps.shape[0] - 1.001)
        fy = np.clip((y - self.y0) / FINE, 0, self.maps.shape[1] - 1.001)
        i, j = fx.astype(int), fy.astype(int)
        u, v = (fx - i)[:, None], (fy - j)[:, None]
        m = self.maps
        return ((m[i, j] * (1 - u) + m[i + 1, j] * u) * (1 - v) + (m[i, j + 1] * (1 - u) + m[i + 1, j + 1] * u) * v).T


# --- The pieces ----------------------------------------------------------------------------------------------------

STEP = 0.75           # the grid's step (a whole number of them in PITCH, so the pieces' grids agree)
MARGIN = 4.5          # how far the grid reaches over a piece's cell
SINK = 1.0            # how fast a piece sinks beyond its cell's sides (pixels per pixel squared)


def beyond(p, cx, cy):
    """How far points lie outside a piece's 24 x 24 cell, across and along (ragged: a tongued edge, not a line), on
    the sides where another piece goes on."""
    x, y = p[:, 0] - cx, p[:, 1] - cy

    def ragged(a, z):
        return np.clip(1.05 + 0.4 * np.sin(0.83 * a + 0.35 * z) + 0.35 * np.sin(1.47 * a + 1.9 + cx) +
                       0.25 * np.sin(0.41 * a + 4.0 + cy), 0.55, 2.0)
    ex = np.maximum(np.where(cx < 1, x - 12.0, 0.0), np.where(cx > -1, -x - 12.0, 0.0))
    ey = np.maximum(np.where(cy < 1, y - 12.0, 0.0), np.where(cy > -1, -y - 12.0, 0.0))
    return np.maximum(ex, 0.0) * ragged(p[:, 1], p[:, 2]), np.maximum(ey, 0.0) * ragged(p[:, 0], p[:, 2])


def sunk(p, cx, cy, inside):
    """How deep the surface of a piece lies under its neighbours' at points outside its cell (inside: how far the
    points lie inside the outline)."""
    ex, ey = beyond(p, cx, cy)
    # (Along the stream gently at first: LAVA RUN sets two rows 28 apart, which shows 2 pixels beyond either's cell;
    # at the rim fast, as the head and the tail there are narrower than a middle row.)
    rim = 1 - smoothstep(2.5, 7.0, inside)
    return SINK * ex * ex + (0.1 + 0.9 * rim) * ey * ey + 1.8 * np.maximum(ey - 2.4, 0.0) ** 2


def piece_field(fire, p, cx, cy):
    """A piece's field: the row's inside its cell; outside it sinks under its neighbours' surface, faster the
    farther, so that drawn together only what lies in a cell shows, and alone the piece ends as fire does."""
    height, _, inside, _, slope = fire.at(p[:, 0], p[:, 1])
    return np.maximum((p[:, 2] - height) / slope + sunk(p, cx, cy, inside), -0.3 - p[:, 2])


def surface_net(values, origin, step):
    """The zero surface of a field on a grid (naive surface nets): vertices, quads."""
    inside = values < 0
    nx, ny, nz = values.shape
    corner = [(i, j, l) for i in (0, 1) for j in (0, 1) for l in (0, 1)]
    count = sum(inside[i:nx - 1 + i, j:ny - 1 + j, l:nz - 1 + l].astype(int) for i, j, l in corner)
    cells = np.argwhere((count > 0) & (count < 8))
    index = -np.ones((nx - 1, ny - 1, nz - 1), int)
    index[tuple(cells.T)] = np.arange(len(cells))
    summed, hits = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for a in corner:
        for axis in range(3):
            if a[axis]:
                continue
            b = list(a)
            b[axis] = 1
            va, vb = values[tuple((cells + a).T)], values[tuple((cells + b).T)]
            on = (va < 0) != (vb < 0)
            f = np.where(on, va / np.where(on, va - vb, 1.0), 0.0)
            summed += (np.array(a, float) + f[:, None] * (np.array(b) - np.array(a))) * on[:, None]
            hits += on
    vertices = origin + (cells + summed / hits[:, None]) * step
    quads = []
    for axis in range(3):
        u, v = (axis + 1) % 3, (axis + 2) % 3
        shifted = np.roll(inside, -1, axis=axis)
        edge = inside != shifted
        edge[tuple(-1 if d == axis else slice(None) for d in range(3))] = False
        edge[tuple(0 if d == u else slice(None) for d in range(3))] = False
        edge[tuple(0 if d == v else slice(None) for d in range(3))] = False
        at = np.argwhere(edge)
        at = at[(at[:, u] < values.shape[u] - 1) & (at[:, v] < values.shape[v] - 1)]
        du, dv = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[v]
        q = np.stack([index[tuple((at - du - dv).T)], index[tuple((at - dv).T)], index[tuple(at.T)],
                      index[tuple((at - du).T)]], 1)
        out = inside[tuple(at.T)]
        quads.append(np.where(out[:, None], q, q[:, ::-1]))
    return vertices, np.concatenate(quads)


# --- Heat and materials -------------------------------------------------------------------------------------------

BANDS = [(-99.0, 0x72, 0.14), (3.4, 0x74, 0.17), (5.2, 0x76, 0.21),
         (7.0, 0x78, 0.25), (8.9, 0x79, 0.28), (9.9, 0x7a, 0.29), (10.9, 0x7b, 0.3), (11.9, 0x7c, 0.31),
         (12.9, 0x7d, 0.33), (13.9, 0x7e, 0.36), (14.8, 0x7f, 0.42)]


def materials():
    """The bands' materials: (lowest heat, material). Fire has no gloss: every band matte."""
    pal = k.level_palette()
    return [(lowest, k.material("fire_wall_%02x" % index, palette=index, metallic=0.0, roughness=0.9,
                                emission=pal[index], emission_strength=glow))
            for lowest, index, glow in BANDS]


def heat_of(fire, p, cx, cy):
    """The heat of points on the surface (the fire ramp's shades, 0-15): by how far inside the outline they lie
    (dark red at the rim, orange, yellow, nearly white from half way in), hotter on the tongues' crests, cooler
    towards their tips and in the creases behind them, at the foot and where a piece ends."""
    z = p[:, 2]
    _, glow, inside, around, _ = fire.at(p[:, 0], p[:, 1])
    base = np.interp(inside, [-1.5, 0.2, 2.0, 5.0, 9.0, 15.0, 24.0], [3.6, 5.8, 9.0, 11.6, 13.4, 14.6, 15.1])
    foot = 3.2 * (1 - smoothstep(0.0, 2.4, z)) ** 1.2
    end = 1.15 * np.sqrt(np.clip(sunk(p, cx, cy, inside) - 0.8, 0.0, 9.0))
    return base + glow * smoothstep(-1.0, 5.0, inside) - 2.6 * np.minimum(around, 1.5) - foot - end


DECIMATE = 0.38


def build_piece(name, fire, cx, cy, bands):
    n = int(round((24.0 + 2 * MARGIN) / STEP)) + 1
    zs = np.arange(-1.5, 16.6, STEP)
    xs = cx - 12.0 - MARGIN + STEP * np.arange(n)
    ys = cy - 12.0 - MARGIN + STEP * np.arange(n)
    grid = np.stack(np.meshgrid(xs, ys, zs, indexing="ij"), -1).reshape(-1, 3)
    f = piece_field(fire, grid, cx, cy).reshape(n, n, len(zs))
    f[[0, -1], :, :] = np.maximum(f[[0, -1], :, :], 0.01)
    f[:, [0, -1], :] = np.maximum(f[:, [0, -1], :], 0.01)
    f[:, :, [0, -1]] = np.maximum(f[:, :, [0, -1]], 0.01)
    vertices, quads = surface_net(f, np.array([xs[0], ys[0], zs[0]]), STEP)
    obj = k.mesh_object(name, vertices, quads.tolist())
    # Fewer faces where it is smooth, then every vertex back on the surface.
    modifier = obj.modifiers.new("fewer", "DECIMATE")
    modifier.ratio = DECIMATE
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = bpy.data.meshes.new_from_object(evaluated)
    obj.modifiers.clear()
    obj.data = mesh
    p = np.array([v.co for v in mesh.vertices], float)
    for _ in range(2):
        e = 0.12
        v = piece_field(fire, p, cx, cy)
        g = np.stack([(piece_field(fire, p + d, cx, cy) - piece_field(fire, p - d, cx, cy)) / (2 * e)
                      for d in np.eye(3) * e], 1)
        step = -v / np.maximum((g * g).sum(1), 0.25)
        p += g * np.clip(step, -0.4, 0.4)[:, None] * 0.8
    for v, co in zip(mesh.vertices, p):
        v.co = co
    # The flat underside goes: nothing sees it.
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm, geom=[face for face in bm.faces if all(v.co.z < -0.15 for v in face.verts)], context="FACES")
    # (and crumbs the grid leaves of the thinnest tips)
    bm.verts.ensure_lookup_table()
    seen, crumbs = set(), []
    for start in bm.verts:
        if start.index in seen:
            continue
        part, stack = [], [start]
        seen.add(start.index)
        while stack:
            v = stack.pop()
            part.append(v)
            for edge in v.link_edges:
                w = edge.other_vert(v)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
        if len(part) < 60:
            crumbs += part
    bmesh.ops.delete(bm, geom=crumbs, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if sum(face.normal.z * face.calc_area() for face in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    p = np.array([v.co for v in mesh.vertices], float)
    band_split(obj, heat_of(fire, p, cx, cy).tolist(), bands)
    return k.smooth(obj, 180)


def copy_of(obj):
    new = obj.copy()
    new.data = obj.data.copy()
    bpy.context.scene.collection.objects.link(new)
    return new


def wall(pieces, rows=2):
    """The pieces as a level places them: the head, `rows` middle rows, the tail (their middle at 0, 0)."""
    out = []
    for name, _, row, (cx, cy) in PIECES:
        for i in range(rows if row == "mid" else 1):
            y = {"head": 0.0, "mid": PITCH * (i + 1), "tail": PITCH * (rows + 1)}[row] - PITCH * (rows + 1) / 2
            new = copy_of(pieces[name])
            new.data.transform(Matrix.Translation((cx, y, 0.0)))
            out.append(new)
    return out


def tilted(path, objects, size, scale=8, angle=55.0):
    """A picture of the objects tilted, as the model critic's boards show them."""
    scene = bpy.context.scene
    hidden = [(o, o.hide_render) for o in scene.objects if o.type == "MESH"]
    for o, _ in hidden:
        o.hide_render = o not in objects
    data = bpy.data.cameras.new("tilted")
    data.type = "ORTHO"
    data.ortho_scale = size
    data.clip_end = 1000
    cam = bpy.data.objects.new("tilted", data)
    a = math.radians(angle)
    cam.location = Vector((0.0, -300 * math.sin(a), 300 * math.cos(a)))
    cam.rotation_euler = (a, 0.0, 0.0)
    scene.collection.objects.link(cam)
    scene.camera = cam
    scene.render.resolution_x = scene.render.resolution_y = int(size * scale)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for o, h in hidden:
        o.hide_render = h


def build():
    options = k.args()
    out = mk.outdir(options)
    only = options["only"].split(",") if "only" in options else None
    k.reset()
    bands = materials()
    bpy.context.scene.view_settings.view_transform = "Standard"  # previews in the game's colours
    fires = {row: Fire(row) for row, _, _ in ROWS}
    sheet = os.path.join(options["check"], "enemy_K.png") if "check" in options else None
    pieces = {}
    for name, sprite, row, (cx, cy) in PIECES:
        if only and name not in only:
            continue
        piece = build_piece(name, fires[row], cx, cy, bands)
        mk.transform([piece], Matrix.Translation((-cx, -cy, 0.0)))
        bpy.context.view_layer.update()
        pieces[name] = piece
        if sheet:
            mk.compare("%s (K %d)" % (name, sprite), mk.coverage([piece], 24, 28), k.sprite_mask(sheet, sprite))
        mk.report(name, [piece], os.path.join(out, name + ".glb"))
    if not only and ("preview" in options or "whole" in options):
        whole = wall(pieces)
        bpy.context.view_layer.update()
        if "whole" in options:
            mk.export(whole, options["whole"])
        if "preview" in options:
            mk.preview(options["preview"] + "whole", whole, size=(76, 104), scale=8)
            light = bpy.data.lights.new("sun2", "SUN")   # (mk.preview takes its own away)
            light.energy = 3.0
            sun = bpy.data.objects.new("sun2", light)
            sun.rotation_euler = Vector((0.6, -0.6, -1.0)).to_track_quat("-Z", "Y").to_euler()
            bpy.context.scene.collection.objects.link(sun)
            tilted(options["preview"] + "whole_tilt.png", whole, 104.0)
            for name, piece in pieces.items():
                tilted(options["preview"] + name + "_tilt.png", [piece], 34.0)
                tilted(options["preview"] + name + "_top.png", [piece], 34.0, angle=0.0)


if __name__ == "__main__":
    build()
