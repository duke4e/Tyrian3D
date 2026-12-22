"""The rock of IXMUCANE's and SAWBLADES' wall (episode 7's LAVA II too), stone by stone: what the wall's four scripts
build with (polish_ixm_wall_rock.py the rock column, polish_ixm_wall_ends.py the two ends, polish_ixm_wall_slot.py and
polish_ixm_wall_slot_dmg.py the slot and the slot burnt out). Written 2026-12-22 for the critic's findings ("bare
extruded outlines", "stones on a straight-walled box", "flat"): the wall was a slab of one section, its pieces cut out
of it by planes.

The wall is now a heap of single stones, each a convex solid of its own, placed by hand from the sprites' 4x upscales:
boulders (boulder()) on top, standing 2 to 6 pixels over one another with clefts down to the dark core between them, and
splinters (splinter()) down the front, long wedges with pointed lower ends that lean out from under the boulders to the
ground. A column (24 pixels, three sprites) is a list of stones, each belonging to one of its pieces (top, mid, low): a
piece is its stones whole, not a cut out of a block, so it stands as rock by itself (the wall's foot stays when the rest
is shot; LAVA II shows walls without their foot) and the pieces lock into one another when they stand together.

The joint: the sprites draw the same stones across every column's edge (rows 9-18, 21-35, 36-44 and a splinter from row
46). They are joint() here: a column holds them whole at its right edge, reaching up to 5 pixels into the next one, and a
little smaller and lower (SHRUNK) at its left edge, where they lie inside the left neighbour's: no seam shows between
two columns, and a column alone still has whole stones on both sides.

Where things are (columns c and rows r are pixel edges of the 24 x 84 column, as the sprites draw it): x = c - 12; Y(r)
= 28 - r on top (rows 0-44: as the wall always had it), and down the front (rows 44-70) Y and FRONT_Z go out and down
together: the front leans out 12 pixels over its 17 of height, so the splinters are seen from above, where the old
upright cliff showed only its edge. z 0 is the ground.

The surface: each stone's signed distance (the smooth maximum of its planes) weathered by its own noise, the boulders'
steep sides by the beds of the sandstone (layers standing out differently, BED), the splinters by a grain along them;
the union on a grid STEP apart, its surface by surface nets, reduced to a piece's share of triangles, with the dense
surface's normals. Colours (ramp 1, the sprite's): the stone's own shade, its light side, how much sky a point sees (the
clefts dark), the beds, and the pale glints where the sprite has them.
"""
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import tyrkit as k  # noqa: E402
import polish_machine_kit as mk  # noqa: E402
from polish_rock_arch import face_data, finish_whole, mesh_object, noise3, surface_nets  # noqa: E402

STEP = 0.2
LO = np.array([-19.4, -31.0, -0.6])
SHAPE = (195, 303, 145)
FAR = 3.0                        # the distances are kept up to this far from a stone
PIECES = ("top", "mid", "low")
CENTRES = {"top": 28.0, "mid": 0.0, "low": -28.0}      # each piece's sprite's centre (y)
SHRUNK = 0.93                    # the joint's stones at a column's left edge (inside its left neighbour's)

NOISE = ((0.34, 3.0), (0.20, 1.2))       # the boulders' weathering: (how far, scale)
GRAIN = ((0.24, 1.1, 8.0), (0.10, 0.5, 4.0))   # the splinters': (how far, scale across, along)
BED_N = np.array([0.14, 0.2, 1.0]) / math.sqrt(0.14 ** 2 + 0.2 ** 2 + 1.0)
BED = (2.1, 0.42, 0.30)          # the beds: thickness, how far they stand out, the groove between them
LIGHT = np.array([-0.5, 0.45, 0.74]) / math.sqrt(0.5 ** 2 + 0.45 ** 2 + 0.74 ** 2)

CLEFT = (1.8, 5.0)               # clefts up to twice this wide are filled from this far under their edges down
FILL_FROM = 1.0

# How the shades are made (in steps of the ramp).
LIT, SKY, DEEP, SPECK, BEDS, GLINT = 2.2, 4.0, 0.08, 0.8, 0.9, 4.5
RAISED = {"boulder": 0.7, "splinter": 1.5}   # the game's light shows them darker than the sprite is
SHADES = list(range(0x12, 0x1f))


def Y(r):
    """The sprite's row r: y on the wall."""
    return 28.0 - r if r <= 44.0 else -16.0 - 0.5 * (r - 44.0)


def FRONT_Z(r):
    """The height of the front's surface at the sprite's row r (rows 44-70)."""
    return 16.5 - 0.62 * (r - 44.0)


# --- Stones -----------------------------------------------------------------------------------------------------------

class Stone:
    """A convex stone: the planes round it (normals N, distances D), how round its edges are, its shade, its glints
    ((x, y, 0), strength), its top; kind "boulder" or "splinter" (which has an axis)."""

    def __init__(self, normals, distances, centre, reach, soft, shade, glints, top, kind, seed, axis=None):
        self.n = np.asarray(normals, np.float64)
        self.d = np.asarray(distances, np.float64)
        self.centre = np.asarray(centre, np.float64)
        self.reach, self.soft, self.shade, self.glints = np.asarray(reach, np.float64), soft, shade, glints
        self.top, self.kind, self.seed, self.axis = top, kind, seed, axis
        self.cracks = []

    def moved(self, dx, scale=1.0, lower=0.0):
        """The stone dx to the right, smaller round its centre, lower."""
        c = self.centre
        shift = np.array([dx, 0.0, -lower])
        d = (self.d - self.n @ c) * scale + self.n @ (c + shift)
        glints = [(tuple(np.asarray(p) + shift), g) for p, g in self.glints]
        out = Stone(self.n, d, c + shift, self.reach * scale, self.soft, self.shade, glints, self.top - lower,
                    self.kind, self.seed, self.axis)
        out.cracks = [(n, dist + n @ shift, w, h) for n, dist, w, h in self.cracks]
        out.origin = getattr(self, "origin", np.zeros(3)) + shift
        return out

    def mirrored(self):
        """The stone mirrored in x."""
        m = np.array([-1.0, 1.0, 1.0])
        glints = [((-p[0], p[1], p[2]), g) for p, g in self.glints]
        out = Stone(self.n * m, self.d, self.centre * m, self.reach, self.soft, self.shade, glints, self.top,
                    self.kind, self.seed, None if self.axis is None else self.axis * m)
        out.cracks = [(n * m, dist, w, h) for n, dist, w, h in self.cracks]
        return out


def boulder(c0, c1, r0, r1, top, bottom=4.0, turn=0.0, shade=0x18, sides=7, tilt=(0.0, 0.0), flat=0.45, soft=0.2,
            glint=None, seed=0, slope=0.13, cracks=()):
    """A boulder over the columns c0-c1 and rows r0-r1 (before it is turned, degrees anticlockwise), its crest at z top:
    a flat, tilted top (flat: its share of the width), two rings of shoulders, steep sides down to z bottom."""
    rng = np.random.default_rng(1000 + seed)
    y1, y0 = Y(r0), Y(r1)
    cx, cy, rx, ry = (c0 + c1) / 2 - 12.0, (y0 + y1) / 2, (c1 - c0) / 2, (y1 - y0) / 2
    small = min(rx, ry)
    planes = []
    t = np.array([-tilt[0], -tilt[1], 1.0])
    t /= np.linalg.norm(t)
    planes.append((t, np.array([0.0, 0.0, 0.0])))
    turn = math.radians(turn)
    base = rng.uniform(0, 2 * math.pi)

    def rim(a, share):
        """The point of the (turned) ellipse, share of its size, whose normal points to a."""
        b = a - turn
        nx, ny = math.cos(b), math.sin(b)
        s = math.sqrt((rx * nx) ** 2 + (ry * ny) ** 2)
        px, py = rx * rx * nx / s * share, ry * ry * ny / s * share
        return px * math.cos(turn) - py * math.sin(turn), px * math.sin(turn) + py * math.cos(turn)
    high = min(small * 0.95, 4.2)
    rings = [(1.0, slope, sides), (0.86, 0.62, sides), (flat + 0.18, 1.45, sides - 1)]
    for ring, (share, lift, count) in enumerate(rings):
        for i in range(count):
            a = base + (i + 0.5 * (ring % 2) + rng.uniform(-0.22, 0.22)) * 2 * math.pi / count
            rise = lift * rng.uniform(0.75, 1.3)
            n = np.array([math.cos(a), math.sin(a), rise])
            n /= np.linalg.norm(n)
            px, py = rim(a, share * rng.uniform(0.95, 1.04))
            pz = (-high * rng.uniform(0.85, 1.05), -high * 0.55, -high * 0.16)[ring]
            pz += (tilt[0] * px + tilt[1] * py) * 0.8
            planes.append((n, np.array([px, py, pz])))
    planes.append((np.array([0.0, 0.0, -1.0]), np.array([0.0, 0.0, bottom - top])))
    c = np.array([cx, cy, top])
    normals = [n for n, _ in planes]
    distances = [float(n @ (p + c)) for n, p in planes]
    r = max(rx, ry) if turn else 0.0
    rise = abs(tilt[0]) * rx + abs(tilt[1]) * ry
    grow = 1.6 + (top - bottom) * slope
    reach = (max(rx, r) + grow, max(ry, r) + grow, (top - bottom) / 2 + rise + 0.6)
    glints = []
    for g in ([glint] if isinstance(glint, tuple) else glint or []):
        glints.append(((g[0] - 12.0, Y(g[1]), 0.0), g[2] if len(g) > 2 else 1.0))
    stone = Stone(normals, distances, (cx, cy, (top + bottom) / 2), reach, soft, shade, glints, top + rise * 0.5,
                  "boulder", seed)
    for angle, at, width, depth in cracks:       # a crack across it: its direction, how far from the middle
        a = math.radians(angle)
        n = np.array([-math.sin(a), math.cos(a), 0.15])
        n /= np.linalg.norm(n)
        stone.cracks.append((n, float(n @ (c + np.array([-math.sin(a) * at, math.cos(a) * at, 0.0]))), width, depth))
    return stone


def splinter(c_top, r_top, c_tip, r_tip, width, depth, out=0.0, shade=0x15, ridge=0.0, soft=0.08, seed=0, glint=None,
             point=0.45, thin=0.12):
    """A splinter of rock leaning down the front: from (column c_top, row r_top) to its pointed tip, width across, depth
    thick, out: how far it stands out of the front's surface; ridge -1..1: where the edge runs down its front;
    point: from where (share of its length) it narrows to the tip."""
    rng = np.random.default_rng(5000 + seed)
    a = np.array([c_top - 12.0, Y(r_top), FRONT_Z(r_top)])
    b = np.array([c_tip - 12.0, Y(r_tip), max(0.2, FRONT_Z(r_tip))])
    axis = b - a
    length = float(np.linalg.norm(axis))
    axis /= length
    u = np.array([1.0, 0.0, 0.0]) - axis * axis[0]
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    if v[2] < 0:
        v = -v                                            # out of the front (and up)
    a = a + v * (out - depth / 2)
    b = b + v * (out - depth / 2)
    hw, hd = width / 2, depth / 2
    planes = []

    def add(n, p):
        n = n / np.linalg.norm(n)
        planes.append((n, float(n @ p)))
    # Its length: two faces falling away from the ridge, the sides, the back; opening a little downwards.
    crest = a + v * hd + u * ridge * hw
    for sign in (-1.0, 1.0):
        lean = rng.uniform(0.6, 1.0) * (1.0 + sign * ridge * 0.45)
        add(v + u * sign * lean + axis * rng.uniform(-0.03, 0.03), crest)
        add(u * sign + v * rng.uniform(0.05, 0.3) + axis * rng.uniform(-0.05, 0.02), a + u * sign * hw)
        add(u * sign - v * 0.6, a + u * sign * hw * 0.95)
    add(-v, a - v * hd)
    # Its tip: from point on the sides, the front and the back run together.
    taper = length * (1.0 - point)
    for sign in (-1.0, 1.0):
        add(u * sign * taper + axis * hw * rng.uniform(0.9, 1.1) + v * 0.12 * taper, b + u * sign * thin * hw)
    add(v * taper * 0.8 + axis * hd * 1.3 + u * rng.uniform(-0.2, 0.2) * taper, b + v * thin * hd)
    add(-v * taper + axis * hd * 0.6, b - v * hd * 0.4)
    # Its broken top.
    add(-axis + v * rng.uniform(0.25, 0.7) + u * rng.uniform(-0.6, 0.6), a + v * hd * 0.3)
    add(-axis * 0.8 + v * 1.2 + u * rng.uniform(-0.3, 0.3), a + v * hd * 0.95 + axis * 0.4)
    add(-axis, a - axis * 0.5)
    centre = (a + b) / 2
    reach = np.abs(b - a) / 2 + max(hw, hd) + 1.2
    glints = []
    for g in ([glint] if isinstance(glint, tuple) else glint or []):
        glints.append(((g[0] - 12.0, Y(g[1]), 0.0), g[2] if len(g) > 2 else 1.0))
    return Stone([n for n, _ in planes], [d for _, d in planes], centre, reach, soft, shade, glints, a[2] + hd,
                 "splinter", seed, axis)


# The stones across every joint (columns measured from a column's right edge at 24): (piece, stone).
def joint():
    return [
        ("top", boulder(17.6, 28.2, 8.6, 18.6, 21.6, 2.0, 8, 0x18, 7, (0.05, -0.06), slope=0.02,
                        glint=(20.5, 11.5, 0.5), seed=1, cracks=[(62, 1.6, 0.32, 0.9)])),
        ("mid", boulder(20.0, 28.6, 20.4, 35.4, 20.4, 2.0, 0, 0x18, 7, (-0.03, 0.05), slope=0.02,
                        glint=(22.5, 23.5, 0.5), seed=2, cracks=[(12, -2.4, 0.3, 0.8)])),
        ("mid", boulder(20.2, 27.0, 35.4, 45.0, 18.2, 3.0, 12, 0x18, 6, (0.0, 0.16), slope=0.04,
                        glint=(22.4, 39.0, 0.9), seed=3)),
        ("mid", splinter(23.3, 44.5, 24.6, 64.5, 5.4, 5.0, 1.6, 0x18, -0.35, seed=4, glint=(23.0, 50.0, 0.4))),
        ("low", splinter(24.6, 53.5, 24.2, 69.0, 4.6, 5.0, 0.3, 0x17, 0.25, seed=5)),
    ]


def column(own, left=True, right=True):
    """A column's stones: its own, the joint's whole at its right edge, a little smaller at its left one."""
    stones = list(own)
    if right:
        stones += joint()
    if left:
        stones += [(piece, stone.moved(-24.0, SHRUNK, 0.35)) for piece, stone in joint()]
    return stones


# --- The solid --------------------------------------------------------------------------------------------------------

def grid_axes(lo, hi):
    i0 = np.clip(np.floor((np.asarray(lo) - LO) / STEP).astype(int), 0, np.array(SHAPE) - 2)
    i1 = np.clip(np.ceil((np.asarray(hi) - LO) / STEP).astype(int) + 1, i0 + 2, SHAPE)
    axes = [LO[a] + STEP * np.arange(i0[a], i1[a]) for a in range(3)]
    return tuple(slice(i0[a], i1[a]) for a in range(3)), axes


def hashed(i, seed):
    """A steady random number -1..1 for each whole number."""
    h = (np.asarray(i, np.int64) * 73856093 ^ (seed * 19349663 + 77)) & 0xFFFFFFFF
    h = ((h >> 16) ^ h) * 0x45D9F3B & 0xFFFFFFFF
    h = ((h >> 16) ^ h) * 0x45D9F3B & 0xFFFFFFFF
    return ((h >> 16) ^ h) / float(0xFFFFFFFF) * 2.0 - 1.0


def bed_phase(p, seed):
    """Where a point lies in the beds (whole numbers: the grooves between them)."""
    warp = 0.5 * noise3(p[:, 0] / 6.0, p[:, 1] / 6.0, p[:, 2] / 6.0 + 0.37, 91)
    return (p @ BED_N + warp) / BED[0] + 0.37 * (seed % 7)


def stone_distance(s):
    """The stone's signed distance on its part of the grid: (slices, distances)."""
    sl, axes = grid_axes(s.centre - s.reach - FAR * 0.6, s.centre + s.reach + FAR * 0.6)
    gx, gy, gz = np.meshgrid(*axes, indexing="ij", sparse=True)
    # The smooth maximum of the planes' distances (log of the sum of exponentials).
    values = [n[0] * gx + n[1] * gy + n[2] * gz - d for n, d in zip(s.n, s.d)]
    peak = values[0] + 0.0
    for v in values[1:]:
        peak = np.maximum(peak, v)
    acc = np.zeros(peak.shape)
    nz = np.zeros(peak.shape)
    for n, v in zip(s.n, values):
        w = np.exp((v - peak) / s.soft)
        acc += w
        nz += w * n[2]
    d = peak + s.soft * np.log(acc)
    nz /= acc
    near = np.nonzero(np.abs(d) < 1.3)
    p = np.stack([axes[a][near[a]] for a in range(3)], 1) - getattr(s, "origin", np.zeros(3))
    steep = np.clip(1.55 - 1.5 * np.abs(nz[near]), 0.0, 1.0)
    detail = np.zeros(len(p))
    if s.kind == "boulder":
        for i, (amp, scale) in enumerate(NOISE):
            detail += amp * noise3(p[:, 0] / scale, p[:, 1] / scale, p[:, 2] / scale, s.seed * 7 + i)
        phase = bed_phase(p, s.seed)
        layer = np.floor(phase)
        f = phase - layer
        edge = np.minimum(f, 1.0 - f)
        here, other = hashed(layer, s.seed), hashed(np.where(f < 0.5, layer - 1, layer + 1), s.seed)
        blend = 0.5 + 0.5 * np.clip(edge / 0.1, 0.0, 1.0)
        detail += steep * (-BED[1] * (here * blend + other * (1.0 - blend)) + BED[2] * np.exp(-(edge / 0.09) ** 2))
    else:
        a = s.axis
        u = np.array([1.0, 0.0, 0.0]) - a * a[0]
        u /= np.linalg.norm(u)
        v = np.cross(a, u)
        pu, pv, pt = p @ u, p @ v, p @ a
        for i, (amp, across, along) in enumerate(GRAIN):
            detail += amp * noise3(pu / across, pv / across, pt / along, s.seed * 7 + i)
        detail += 0.10 * noise3(p[:, 0] / 2.4, p[:, 1] / 2.4, p[:, 2] / 2.4, s.seed * 7 + 5)
    d[near] += detail
    for n, dist, width, deep in s.cracks:
        q = d[near]
        g = np.abs((p + getattr(s, "origin", np.zeros(3))) @ n - dist +
                   0.55 * noise3(p[:, 0] / 2.2, p[:, 1] / 2.2, p[:, 2] / 2.2, s.seed * 7 + 9))
        q = np.maximum(q, 0.7 * (width * (1.0 + np.minimum(q, 0.0) / deep) - g))
        d[near] = q
    return sl, np.minimum(d, FAR).astype(np.float32)


def core_distance(blocks):
    """The dark core behind and under the stones: rough blocks (x0, x1, y0, y1, z0, z1), on the whole grid."""
    sl, axes = grid_axes(LO, LO + STEP * np.array(SHAPE))
    gx, gy, gz = np.meshgrid(*axes, indexing="ij", sparse=True)
    out = np.full(SHAPE, FAR, np.float32)
    for x0, x1, y0, y1, z0, z1 in blocks:
        d = np.maximum(np.maximum(np.maximum(x0 - gx, gx - x1), np.maximum(y0 - gy, gy - y1)),
                       np.maximum(z0 - gz, gz - z1 + 0.28 * np.maximum(0.0, -6.0 - gy)))
        out = np.minimum(out, d.astype(np.float32))
    near = np.nonzero(np.abs(out) < 1.5)
    p = np.stack([axes[a][near[a]] for a in range(3)], 1)
    out[near] += (0.9 * noise3(p[:, 0] / 2.6, p[:, 1] / 2.6, p[:, 2] / 2.6, 321)).astype(np.float32)
    return out


def box_distance(blocks):
    """Plain blocks (x0, x1, y0, y1, z0, z1) as a distance on the grid (what stands between the stones, shading
    them)."""
    sl, axes = grid_axes(LO, LO + STEP * np.array(SHAPE))
    gx, gy, gz = np.meshgrid(*axes, indexing="ij", sparse=True)
    out = np.full(SHAPE, FAR, np.float32)
    for x0, x1, y0, y1, z0, z1 in blocks:
        out = np.minimum(out, np.maximum(np.maximum(np.maximum(x0 - gx, gx - x1), np.maximum(y0 - gy, gy - y1)),
                                         np.maximum(z0 - gz, gz - z1)).astype(np.float32))
    return out


def spread(a, reach, pick):
    """The greatest (np.maximum) or the least height within reach (pixels) of each point of the plan."""
    n = int(round(reach / STEP))
    out = a.copy()
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if (i or j) and i * i + j * j <= n * n:
                q = np.pad(a, n, mode="edge")[n + i:n + i + a.shape[0], n + j:n + j + a.shape[1]]
                out = pick(out, q)
    return out


def closing(a, reach):
    return spread(spread(a, reach, np.maximum), reach, np.minimum)


def soften(a, times=3):
    for _ in range(times):
        p = np.pad(a, 1, mode="edge")
        a = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * p[1:-1, 1:-1]) / 6.0
    return a


class Column:
    """A column's stones as solids: each piece's distances and which stone is nearest, and all of them together (what
    shades them)."""

    def __init__(self, stones, cores, extra=None):
        """stones: (piece, Stone) pairs; cores: piece -> blocks; extra: a distance on the grid that shades the stones
        but is not of rock (the slot's machine)."""
        t0 = time.time()
        self.stones = [s for _, s in stones]
        self.field, self.owner = {}, {}
        for piece in PIECES:
            if any(q == piece for q, _ in stones):
                self.field[piece] = core_distance(cores.get(piece, []))
                self.owner[piece] = np.full(SHAPE, -1, np.int16)
        for i, (piece, s) in enumerate(stones):
            sl, d = stone_distance(s)
            part = self.field[piece][sl]
            nearer = d < part
            self.owner[piece][sl][nearer] = i
            self.field[piece][sl] = np.minimum(part, d)
        gz = LO[2] + STEP * np.arange(SHAPE[2])
        whole = np.full(SHAPE, FAR, np.float32)
        for piece in self.field:
            # The clefts filled where nobody sees into them (CLEFT under the stones beside them): no triangles there.
            solid = self.field[piece] < 0
            high = np.where(solid.any(axis=2), gz[SHAPE[2] - 1 - np.argmax(solid[:, :, ::-1], axis=2)], -20.0)
            floor = soften(closing(high, CLEFT[0])) - CLEFT[1]
            fill = 0.7 * (gz[None, None, :] - floor[:, :, None])
            fill = np.where(gz[None, None, :] > FILL_FROM, fill, FAR).astype(np.float32)
            self.owner[piece][fill < self.field[piece]] = -1
            self.field[piece] = np.minimum(self.field[piece], fill)
            self.field[piece] = np.maximum(self.field[piece], -gz[None, None, :]).astype(np.float32)
            whole = np.minimum(whole, self.field[piece])
        if extra is not None:
            whole = np.minimum(whole, extra)
        # The highest solid over each point of the plan: how much sky the stones see.
        solid = whole < 0
        self.height = np.where(solid.any(axis=2), gz[SHAPE[2] - 1 - np.argmax(solid[:, :, ::-1], axis=2)], 0.0)
        print("column: %d stones (%.1f s)" % (len(stones), time.time() - t0))

    def heights(self, x, y):
        i = np.clip(np.round((x - LO[0]) / STEP).astype(int), 0, SHAPE[0] - 1)
        j = np.clip(np.round((y - LO[1]) / STEP).astype(int), 0, SHAPE[1] - 1)
        return self.height[i, j]

    def sky(self, p):
        """The share of the sky a point sees (from the heights round it)."""
        total = np.zeros(len(p))
        count = 12
        for i in range(count):
            a = 2 * math.pi * (i + 0.5) / count
            horizon = np.zeros(len(p))
            for r in (0.7, 1.3, 2.1, 3.2, 4.8):
                h = self.heights(p[:, 0] + r * math.cos(a), p[:, 1] + r * math.sin(a)) - p[:, 2] - 0.15
                horizon = np.maximum(horizon, h / np.sqrt(h * h + r * r))
            total += 1.0 - horizon
        return total / count

    def nearest(self, piece, p):
        i = [np.clip(np.round((p[:, a] - LO[a]) / STEP).astype(int), 0, SHAPE[a] - 1) for a in range(3)]
        return self.owner[piece][i[0], i[1], i[2]]

    def mesh(self, piece, name, target):
        """The piece's rock: its surface, reduced to about target triangles, the dense one's normals."""
        t0 = time.time()
        d = self.field[piece]
        inside = np.argwhere(d < 0)
        lo, hi = np.maximum(inside.min(0) - 2, 0), np.minimum(inside.max(0) + 3, SHAPE)
        verts, quads = surface_nets(d[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]], LO + STEP * lo, STEP)
        dense = finish_whole(mesh_object(name + "_dense", verts, quads))
        drop_crumbs(dense)
        shading = mk.NormalSource(dense)
        obj = dense
        obj.name = obj.data.name = name
        n = len(obj.data.polygons)
        # What the sky doesn't see (undersides, the clefts' bottoms) gives up its triangles first.
        count = len(obj.data.vertices)
        co, no = np.empty(3 * count), np.empty(3 * count)
        obj.data.vertices.foreach_get("co", co)
        obj.data.vertices.foreach_get("normal", no)
        co, no = co.reshape(-1, 3), no.reshape(-1, 3)
        seen = np.clip((self.sky(co + no * 0.25) - 0.08) / 0.3, 0.0, 1.0) * np.clip((no[:, 2] + 0.45) / 0.3, 0.0, 1.0)
        group = obj.vertex_groups.new(name="hidden")
        level = np.round((1.0 - 0.85 * seen) * 10).astype(int)
        for w in np.unique(level):
            group.add(np.nonzero(level == w)[0].tolist(), float(w / 10.0), "REPLACE")
        mod = obj.modifiers.new("decimate", "DECIMATE")
        mod.vertex_group = "hidden"
        mod.vertex_group_factor = 40.0
        mod.decimate_type = "COLLAPSE"
        mod.ratio = min(1.0, target / n)
        mod.use_collapse_triangulate = True
        mk.apply(obj)
        obj.vertex_groups.clear()
        mesh = obj.data
        normals = []
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                v = shading.normal(mesh.vertices[mesh.loops[li].vertex_index].co, poly.center)
                normals.append(tuple(v if v is not None and v.dot(poly.normal) > 0.2 else poly.normal))
        mesh.normals_split_custom_set(normals)
        print("%s: %d triangles of %d (%.1f s)" % (name, len(mesh.polygons), n, time.time() - t0))
        return obj

    def shades(self, piece, centres, normals, choices=None):
        """Each face's palette index."""
        p, n = centres, normals
        own = self.nearest(piece, p + n * -0.15)
        base = np.array([s.shade + RAISED[s.kind] for s in self.stones] + [0x14], float)[own]
        tops = np.array([s.top for s in self.stones] + [16.0], float)[own]
        s = base + LIT * (n @ LIGHT - 0.70)
        s -= SKY * (1.0 - self.sky(p + n * 0.25)) ** 1.15
        s -= DEEP * np.clip(tops - p[:, 2] - 2.0, 0.0, 14.0)
        s += SPECK * noise3(p[:, 0] / 1.7, p[:, 1] / 1.7, p[:, 2] / 1.7, 41)
        s += SPECK * 0.8 * noise3(p[:, 0] / 0.7, p[:, 1] / 0.7, p[:, 2] / 0.7, 43)
        for i, stone in enumerate(self.stones):
            mine = own == i
            if not mine.any():
                continue
            q = p[mine]
            if stone.kind == "boulder":
                layer = np.floor(bed_phase(q - getattr(stone, "origin", np.zeros(3)), stone.seed))
                s[mine] += BEDS * hashed(layer, stone.seed + 3) * np.clip(1.3 - np.abs(n[mine, 2]), 0.25, 1.0)
            else:                                     # a splinter's grain: streaks along it, its left side in the light
                a = stone.axis
                u = np.array([1.0, 0.0, 0.0]) - a * a[0]
                u /= np.linalg.norm(u)
                s[mine] += 1.1 * noise3((q @ u) / 0.8, np.full(len(q), 0.5), (q @ a) / 6.0, stone.seed) - \
                    2.0 * np.clip(n[mine, 0], -1.0, 1.0)
            for (gx, gy, _), strength in stone.glints:
                r = np.hypot(q[:, 0] - gx, q[:, 1] - gy)
                s[mine] += GLINT * strength * np.exp(-(r / 1.25) ** 2) * np.clip(n[mine, 2] * 1.6 - 0.3, 0.0, 1.0)
        choices = np.array(choices or SHADES)
        return choices[np.argmin(np.abs(s[:, None] - choices[None, :]), axis=1)]


def drop_crumbs(obj, share=0.02):
    """Loose crumbs the noise broke off the solid, and hollows inside it, are dropped."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    seen, islands = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        stack, island = [f], []
        seen.add(f)
        while stack:
            g = stack.pop()
            island.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen:
                        seen.add(h)
                        stack.append(h)
        islands.append(island)
    most = max(len(i) for i in islands)
    for island in islands:
        volume = sum(f.calc_center_median().dot(f.normal) * f.calc_area() for f in island)
        if len(island) < most * share or volume < 0:
            bmesh.ops.delete(bm, geom=island, context="FACES")
    bm.to_mesh(obj.data)
    bm.free()


# --- Models -----------------------------------------------------------------------------------------------------------

def rock_materials():
    return {i: k.material("ixm_rock", palette=i, metallic=0.0, roughness=0.86) for i in range(0x10, 0x20)}


def assign(obj, indices, mats):
    mesh = obj.data
    used = sorted(set(indices.tolist()))
    mesh.materials.clear()
    for u in used:
        mesh.materials.append(mats[u])
    slot = {u: s for s, u in enumerate(used)}
    mesh.polygons.foreach_set("material_index", [slot[u] for u in indices.tolist()])
    mesh.update()


def rock(col, piece, name, target, mats, choices=None):
    """The rock of a column's piece, painted, in the whole column's coordinates."""
    obj = col.mesh(piece, name, target)
    centres, normals = face_data(obj)
    assign(obj, col.shades(piece, centres, normals, choices), mats)
    return obj


def write(options, name, piece, objects):
    """Exports a piece (its rock, and the machine's parts joined to it) with its sprite's centre at the origin."""
    mk.transform(objects, Matrix.Translation((0.0, -CENTRES[piece], 0.0)))
    for obj in objects:
        obj.data.validate()
    bpy.context.view_layer.update()
    mk.report(name, objects, os.path.join(mk.outdir(options), name + ".glb"))
    mk.transform(objects, Matrix.Translation((0.0, CENTRES[piece], 0.0)))
