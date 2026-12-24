#!/usr/bin/env python3
"""The critic of the 3D terrain: every level's three background maps against the terrain they are shown as (needs PIL,
numpy and scipy).

usage: python tools/terrain_critic.py layers [<episode> | <episode:section> ...]
       python tools/terrain_critic.py run [<episode> | <episode:section> ...] [--frames 300,900,... | --at 3:480,2:510]
                                          [--sheet] [--again]
       python tools/terrain_critic.py place <episode:section> <layer> <row> [--rows 14]
       python tools/terrain_critic.py report
       common: [--out export/terrain] [--tree build/dev] [--work <folder for the runs' files>]

layers: nothing is run. Each level's maps drawn from its tiles (own columns, the rows its events scroll through) and
set against their .ter: how much of what the map shows has no terrain (cut away round the ground enemies, or black
that was taken for space), where, and how high and deep the terrain goes; which layers have none and are drawn flat.
Beside the map, whose generated columns (assets/sides) the wide view shows too: `stale`, how much of the first of them
the terrain has otherwise (it was made with other columns), and `cuts`, where the ground ends straight at the edge.
<out>/layers.json and a line a layer. Cheap, so it covers everything; but only what the player can see counts.

run: one run of the game a level (TYR3D_SHOTS, the autopilot, TYR3D_TURBO), which gives for each frame the 3D view and
the game's own layers as it drew them in 2D (TYR3D_DUMP_LAYERS), so 2D and 3D are of the same moment:
<out>/boards/e<episode>s<section>_f<frame>.jpg (2D left, 3D right), and <out>/state.json: how each background is drawn
there (its layer, blended, filtered, composed, terrain or not), which row of its map is on the screen, and which places
of the 2D picture the 3D one does not show: `dark` (the 2D has ground, the 3D black), `other` (the 2D shows a solid's
rock, the 3D the ground under it). Without --frames, eight spread over the level's length; --at gives a frame a place
instead (layer:row of its map, found from the rows of an earlier run in state.json). --sheet also puts a level's boards
on one page (<out>/sheets). With --work the runs' pictures stay in that folder, and --again measures them again
without the game (delete it when done).

place: a piece of a map beside its terrain (heights as grey, holes red), by layer and row, to look at a suspect.

report: <out>/findings.jsonl (a fault a line, written by the reviewer: see .claude/agents/terrain-critic.md) and
layers.json and state.json as <out>/report.md: the faults by cause, then every layer, how it is drawn and why.
"""
import collections
import glob
import json
import math
import os
import re
import shutil
import struct
import sys
import tempfile
import zlib

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'content')]
import critic_code  # noqa: E402
import shot  # noqa: E402
import tyrdata  # noqa: E402

ROOT = shot.ROOT
TERRAIN = os.path.join(ROOT, 'assets', 'terrain')
EPISODES = [1, 2, 3, 4, 5, 6, 7, 'camanis2']
TILE_W, TILE_H = 24, 28
MAPS = {1: (14, 300), 2: (14, 600), 3: (15, 600)}        # a map's columns and rows
SHAPES = {1: 72, 2: 71, 3: 70}                           # how many of its tiles the game loads (JE_loadMap)
COLUMN_X = {1: -16, 2: -14, 3: -24}                      # game x of its first column, wide playfield (WIDE_OFS1-3)
SIDE_COLUMNS, SAMPLE, HOLE = 16, 2, -128
SIDES_VERSION, SIDES_BAND = 6, 24                        # background3d.c SIDE_CACHE_VERSION, SIDE_BAND_ROWS
WINDOW = (1280, 800)
TURBO = '16'


# ---- the maps and their terrain ---------------------------------------------------------------------------------

def palette():
    lines = [ln.split() for ln in open(os.path.join(HERE, 'blender', 'palette_levels.txt')) if ln.strip()]
    return np.array([[int(v) for v in ln[-3:]] for ln in lines], np.uint8)


_shapes = {}


def tile_shapes(letter):
    """shapes<letter>.dat: the tiles by their number (1-600), None for a blank one."""
    letter = letter.lower()
    if letter not in _shapes:
        raw = open(os.path.join(tyrdata.DATA, f'shapes{letter}.dat'), 'rb').read()
        out, o = [None], 0
        for _ in range(600):
            if o >= len(raw):
                break
            blank = raw[o]
            o += 1
            out.append(None if blank else np.frombuffer(raw[o:o + 672], np.uint8).reshape(TILE_H, TILE_W))
            o += 0 if blank else 672
        _shapes[letter] = out
    return _shapes[letter]


def clear_arch_feet(tiles):
    """Episode 7's maps of the tileset ')' as the 3D view has them (background3d.c clear_arch_feet): sand where the feet
    of its stone arches are painted, whose models are whole. Without it OASIS and DESERT were looked for by names no
    asset has, and called flat (2026-12-24)."""
    feet = (27, 28, 29, 30, 9, 10, 37, 38, 39, 40, 19, 20)
    if 1 in tiles:
        for r in range(tiles.shape[0] - 1):
            for c in range(tiles.shape[1]):
                if tiles[r, c] == 27 and tiles[r + 1, c] == 37:
                    box = tiles[r:r + 2, c:c + 7]
                    box[np.isin(box, feet)] = 1


def map_mask(picture, background):
    """Where a map's picture shows something (Layer.shown)."""
    if background > 1:
        mask = ndimage.binary_opening(picture > 0, np.ones((3, 3), bool))
    else:
        mask = ~ndimage.binary_opening(palette()[picture].max(2) < 0.045 * 255, np.ones((5, 5), bool))
    return mask[::SAMPLE, ::SAMPLE]


class Layer:
    """One of a level's maps: its name (b3d_map_hash), tiles, picture (palette indices, its own columns) and terrain."""

    def __init__(self, level, background):
        self.background = background
        width, rows = MAPS[background]
        shapes = tile_shapes(level.shape_file)
        table = np.zeros(256, int)
        for i, s in enumerate(level.map_sh[background - 1]):
            blank = not 1 <= s < len(shapes) or (background > 1 and shapes[s] is None)
            table[i] = 0 if i >= SHAPES[background] or blank else s
        self.tiles = table[np.frombuffer(bytes(level.maps[background - 1]), np.uint8)].reshape(rows, width)
        if background == 1 and level.shape_file == ')' and getattr(level, 'episode', 0) == 7:
            clear_arch_feet(self.tiles)
        h = 14695981039346656037
        h = ((h ^ ord(level.shape_file)) * 1099511628211) & (2 ** 64 - 1)
        for s in self.tiles.ravel().tolist():
            h = ((h ^ s) * 1099511628211) & (2 ** 64 - 1)
        self.hash = f'{h:016x}'
        self.picture = np.zeros((rows * TILE_H, width * TILE_W), np.uint8)
        for s in np.unique(self.tiles):
            if s and shapes[s] is not None:
                for r, c in zip(*np.nonzero(self.tiles == s)):
                    self.picture[r * TILE_H:(r + 1) * TILE_H, c * TILE_W:(c + 1) * TILE_W] = shapes[s]
        self.heights, self.version = read_terrain(self.hash)
        if self.heights is not None:  # (its own columns, without the grid's last line)
            at = SIDE_COLUMNS * TILE_W // SAMPLE
            self.heights = self.heights[:-1, at:at + width * TILE_W // SAMPLE]

    def shown(self):
        """Where the map shows something (the samples' grid): a pixel; on background 1 what isn't black space."""
        return map_mask(self.picture, self.background)

    def holes(self):
        return (self.heights == HOLE) & (self.version >= 2)


def read_terrain(name):
    path = os.path.join(TERRAIN, f'{name}.ter')
    if not os.path.exists(path):
        return None, 0
    raw = open(path, 'rb').read()
    _, version, width, height, _, _ = struct.unpack_from('<4sIIIII', raw)
    return np.frombuffer(zlib.decompress(raw[24:]), np.int8).reshape(height, width), version


def scrolled(level):
    """(ticks, [how many rows of each map pass the screen]), by the level's speed events in order (not its jumps)."""
    pos, speed, wait, k, loc = [0.0, 0.0, 0.0], [1, 1, 1], [1, 1, 1], 0, 0
    forced = False
    ev = level.events
    for t in range(40000):
        while k < len(ev) and ev[k]['t'] <= loc:
            e = ev[k]
            k += 1
            if e['type'] in (2, 30):
                speed, wait = [max(e[f], 0) for f in ('d1', 'd2', 'd3')], [1, 1, 1]
            elif e['type'] == 3:
                speed, wait = [1, 1, 1], [3, 2, 1]
            elif e['type'] == 53:
                forced = e['d1'] != 99
            elif e['type'] in (11, 36):
                k = len(ev)
        if k >= len(ev):
            break
        for i in range(3):
            pos[i] += speed[i] if t % wait[i] == 0 else 0
        loc += speed[0] if speed[0] > 0 and not forced and t % wait[0] == 0 else speed[0] <= 0 or forced
    return t, [p / TILE_H for p in pos]


def side_columns(level, layer):
    """The picture of the generated columns beside a map (background3d.c make_sides): (left, right), or None."""
    width, rows = MAPS[layer.background]
    count, shapes = SHAPES[layer.background], tile_shapes(level.shape_file)
    numbers = level.map_sh[layer.background - 1]
    kinds = np.full(256, count)
    for i, s in enumerate(numbers[:count]):
        if 1 <= s < len(shapes) and (layer.background == 1 or shapes[s] is not None):
            kinds[i] = i
    h = 14695981039346656037
    for v in [SIDES_VERSION, SIDE_COLUMNS, SIDES_BAND, count, width, rows,
              *kinds[np.frombuffer(bytes(level.maps[layer.background - 1]), np.uint8)].tolist()]:
        h = ((h ^ v) * 1099511628211) & (2 ** 64 - 1)
    path = os.path.join(ROOT, 'assets', 'sides', f'{h:016x}.bin')
    if not os.path.exists(path):
        return None
    grid = np.frombuffer(zlib.decompress(open(path, 'rb').read()), np.int16).reshape(rows, 2, SIDE_COLUMNS)
    out = np.zeros((2, rows * TILE_H, SIDE_COLUMNS * TILE_W), np.uint8)
    for r, side, c in zip(*np.nonzero((grid >= 0) & (grid < count))):
        shape = numbers[grid[r, side, c]]
        if 1 <= shape < len(shapes) and shapes[shape] is not None:
            out[side, r * TILE_H:(r + 1) * TILE_H, c * TILE_W:(c + 1) * TILE_W] = shapes[shape]
    return out


def beside(level, layer, first, columns=5):
    """The terrain beside a map with holes, in its first few generated columns: how much of it differs from their
    picture (in percent), and where the ground ends straight at the map's edge ([(rows, side, row)], longest first)."""
    pictures = side_columns(level, layer)
    if pictures is None or not layer.holes().any():
        return {}
    holes = read_terrain(layer.hash)[0][:-1] == HOLE
    left, right = SIDE_COLUMNS * TILE_W // SAMPLE, holes.shape[1] - SIDE_COLUMNS * TILE_W // SAMPLE
    top, reach = first * TILE_H // SAMPLE, columns * TILE_W // SAMPLE
    wrong = []
    for picture, there in ((pictures[0][:, -columns * TILE_W:], holes[:, left - reach:left]),
                           (pictures[1][:, :columns * TILE_W], holes[:, right:right + reach])):
        shown = map_mask(picture, layer.background)[top:]
        wrong.append(ndimage.binary_opening(shown == there[top:], np.ones((5, 5), bool)).mean())
    cuts = []
    for side, inner, outer in (('left', left + 1, left - 2), ('right', right - 2, right + 1)):
        cut = ~holes[:, inner] & holes[:, outer]
        cut[:top] = False
        turns = np.flatnonzero(np.diff(np.concatenate([[0], cut.astype(int), [0]])))
        cuts += [(round((b - a) * SAMPLE / TILE_H, 1), side, round(a * SAMPLE / TILE_H, 1))
                 for a, b in zip(turns[::2].tolist(), turns[1::2].tolist()) if (b - a) * SAMPLE >= 1.5 * TILE_H]
    return dict(stale=round(100 * float(np.mean(wrong)), 1), cuts=sorted(cuts, reverse=True)[:12])


def level_list(which):
    """[(start, name, Level)] of the levels asked for."""
    out = []
    for ep in EPISODES:
        for section, name, level in critic_code.episode_levels(ep):
            start = f'{ep}:{section}'
            if not which or start in which or str(ep) in which:
                level.episode = ep
                out.append((start, name, level))
    return out


def regions(mask, least, first=0):
    """The connected places of a mask of samples with at least `least` pixels: [(pixels, row, column, height, width)]
    (row and column in tiles, the mask starting at the map's row `first`; the size in pixels), the largest first."""
    labels, count = ndimage.label(mask)
    out = []
    if count:
        sizes = np.bincount(labels.ravel())[1:] * SAMPLE * SAMPLE
        for i, box in enumerate(ndimage.find_objects(labels)):
            if sizes[i] >= least:
                y, x = box
                row, column = first + y.start * SAMPLE / TILE_H, x.start * SAMPLE / TILE_W
                size = (y.stop - y.start) * SAMPLE, (x.stop - x.start) * SAMPLE
                out.append((int(sizes[i]), round(row, 1), round(column, 1), *size))
    return sorted(out, reverse=True)


def measure(layer, rows, settings):
    """What a layer's terrain does with what its map shows, in the rows the level scrolls through and a screen more."""
    total = MAPS[layer.background][1]
    first = max(int(total - 8 - rows - 8), 0)
    cut = first * TILE_H // SAMPLE
    shown = layer.shown()[cut:]
    own = settings.get(layer.hash, {})
    out = dict(map=layer.hash, background=layer.background, first_row=first, shown=round(100 * float(shown.mean()), 1),
               settings={k: v for k, v in own.items() if k not in ('level', 'background', 'episode')})
    if layer.heights is None:
        return dict(out, kind='flat')
    heights, holes = layer.heights[cut:].astype(int), layer.holes()[cut:]
    ground = heights[~holes]
    missing = ndimage.binary_opening(shown & holes, np.ones((3, 3), bool))
    # Pits: small places without ground, all round shut in by it; and small ones much deeper than what is round them.
    labels, _ = ndimage.label(holes)
    edge = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    pits = holes & ~np.isin(labels, edge)
    lower = ndimage.median_filter(np.where(holes, 0, heights), 25) - heights
    deep = ndimage.binary_opening(~holes & (lower > 8), np.ones((3, 3), bool))
    # Slivers: rock the clearance leaves thinner than 16 pixels between what it cuts.
    solid = ~holes
    thin = solid & ~ndimage.binary_opening(solid, np.ones((8, 8), bool))
    slivers = thin & ndimage.binary_dilation(missing, iterations=10)
    out.update(kind='solid' if own.get('solid') else 'ground', low=int(np.percentile(ground, 1)) if ground.size else 0,
               high=int(np.percentile(ground, 99)) if ground.size else 0, holes=round(100 * float(holes.mean()), 1),
               missing=round(100 * float(missing.sum()) / max(int(shown.sum()), 1), 1),
               missing_at=regions(missing, 400, first)[:12],
               pits=[p for p in regions(pits, 60, first) if p[0] <= 4000][:12], deep=regions(deep, 200, first)[:8],
               slivers=int(slivers.sum()) * SAMPLE * SAMPLE)
    return out


def layers(out, which):
    settings = json.load(open(os.path.join(HERE, 'terrain', 'levels.json')))
    table = {}
    for start, name, level in level_list(which):
        ticks, rows = scrolled(level)
        if ticks < 1000:  # (its events jump: all of the map)
            rows = [MAPS[b][1] for b in (1, 2, 3)]
        table[start] = dict(name=name, layers=[])
        for background in (1, 2, 3):
            layer = Layer(level, background)
            m = measure(layer, rows[background - 1], settings)
            if layer.heights is not None:
                m.update(beside(level, layer, m['first_row']))
            if background > 1 and m['shown'] < 0.05:
                continue  # (empty where the level goes)
            table[start]['layers'].append(m)
            say = f"{start} {name} bg{background} {m['map'][:6]} shows {m['shown']}%: {m['kind']}"
            if m['kind'] != 'flat':
                say += (f", {m['low']}..{m['high']}, holes {m['holes']}%, not shown {m['missing']}%, "
                        f"{len(m['pits'])} pits, {len(m['deep'])} deep spots, slivers {m['slivers']} px, "
                        f"beside the map {m.get('stale', 0)}% other, "
                        f"{len(m.get('cuts', []))} straight cuts")
            print(say, flush=True)
    path = os.path.join(out, 'layers.json')
    old = json.load(open(path)) if os.path.exists(path) and which else {}
    old.update(table)
    json.dump(old, open(path, 'w'), indent=1)
    print(f'{len(table)} levels in {path}')


# ---- the game's pictures ----------------------------------------------------------------------------------------

def window_map(tilt=20.0, fov=30.0):
    """The game's points (x, y) of the wide playfield -> the window's pixels, as render_gpu_3d.c fit_camera shows them
    (the layers are aligned, so it is the same for a point of any layer's plane): a function of arrays."""
    w, h = WINDOW
    scale = min(w / 320, h / 184)
    x0, y0, pw, ph = (w - 320 * scale) / 2, (h - 184 * scale) / 2, 320 * scale, 184 * scale
    t, aspect = math.tan(math.radians(fov / 2)), pw / ph
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    depth = 160 / (t * aspect)
    height = -t * depth
    # From the bottom edge's middle on the plane: back along the view and up the picture (y up, z down the screen).
    cam_y, cam_z = -(height * s - depth * c), 184 - (-height * c - depth * s)

    def points(x, y):
        dy, dz = -cam_y, np.asarray(y, float) - cam_z
        u, f = dy * s - dz * c, -dy * c - dz * s
        nx, ny = (np.asarray(x, float) - 160) / (f * t * aspect), u / (f * t)
        return x0 + (nx + 1) / 2 * pw, y0 + (1 - ny) / 2 * ph

    return points


def seen_flat(picture):
    """The 3D picture seen as the 2D one is: its pixels at the playfield's points (184 x 320 x 3)."""
    y, x = np.mgrid[0:184, 0:320]
    wx, wy = window_map()(x + 0.5, y + 0.5)
    soft = np.stack([ndimage.uniform_filter(picture[..., c].astype(np.float32), 4) for c in range(3)], 2)
    at = [np.clip(wy, 0, WINDOW[1] - 1), np.clip(wx, 0, WINDOW[0] - 1)]
    return np.stack([ndimage.map_coordinates(soft[..., c], at, order=1) for c in range(3)], 2)


def map_row(layer, picture, cover, top_y):
    """The map's row at the screen's top in a captured layer: where the layer's brightness is most like the map's."""
    lum = picture.astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
    grid = palette()[layer.picture].astype(np.float32) @ np.array([0.3, 0.59, 0.11], np.float32)
    x0 = COLUMN_X[layer.background]
    left, right = max(0, x0), min(320, x0 + grid.shape[1])
    want, have = lum[8:176:3, left:right:3], cover[8:176:3, left:right:3]
    if have.mean() < 0.02:
        return None
    best = (-9.0, None)
    shape = grid.shape[0]
    clear = layer.picture > 0
    for y in range((-top_y) % TILE_H, shape - 184, TILE_H):
        got = grid[y + 8:y + 176:3, left - x0:right - x0:3]
        there = clear[y + 8:y + 176:3, left - x0:right - x0:3] if layer.background > 1 else np.ones(got.shape, bool)
        both = have & there
        n = int(both.sum())
        if n < 0.6 * max(int(have.sum()), int(there.sum())):
            continue
        a, b = want[both] - want[both].mean(), got[both] - got[both].mean()
        score = float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-3))
        if score > best[0]:
            best = (score, y / TILE_H)
    return None if best[1] is None or best[0] < 0.5 else round(best[1], 2)


BACKGROUNDS = ('ground', 'bg2-low', 'bg2', 'bg3', 'bg2-over', 'bg3-over', 'bg3-low')
OBJECTS = ('ground-enemy', 'sky-enemy', 'top-enemy', 'player', 'explosion')


def read_frame(folder, frame, log):
    """The frame's layers as the game drew them: (the 2D picture, the topmost layer's number, the layers, the maps)."""
    planes = {}
    for path in glob.glob(os.path.join(folder, f'frame_{frame:06d}_layer*.png')):
        number, kind = re.search(r'_layer(\d+)_(.+)\.png$', path).groups()
        image = np.asarray(Image.open(path).convert('RGB'))[64:64 + 184]
        planes[int(number)] = (kind, image, ~((image[..., 0] == 255) & (image[..., 1] == 0) & (image[..., 2] == 255)))
    flat = np.zeros((184, 320, 3), np.uint8)
    top = np.full((184, 320), -1)
    for number in sorted(planes):
        kind, image, cover = planes[number]
        if kind not in ('overlay', 'hud'):
            flat[cover] = image[cover]
            top[cover] = number
    backgrounds = []
    line = rf'^frame {frame}: background (\d) in layer (\d+) \((\S+)\)( blended)? at (-?\d+),(-?\d+), (\d+) effects'
    for m in re.finditer(line, log, re.M):
        number = int(m[2])
        if number in planes:
            backgrounds.append(dict(set=int(m[1]), layer=m[3], number=number, blend=bool(m[4]), top_y=int(m[6]),
                                    effects=int(m[7])))
    return flat, top, planes, backgrounds


def blocks(values, size=8):
    h, w = values.shape[0] // size * size, values.shape[1] // size * size
    return values[:h, :w].reshape(h // size, size, w // size, size, *values.shape[2:]).mean((1, 3))


def compare(flat, top, planes, backgrounds, seen, solids):
    """Where the 3D view doesn't show what the 2D one does (game x, y of the places' middles, their size in blocks of 8
    pixels): dark: a background in 2D, black in 3D; other: the 2D shows a solid's rock, the 3D what is under it."""
    lum = np.array([0.3, 0.59, 0.11], np.float32)
    numbers = {b['number']: b for b in backgrounds}
    is_map = np.isin(top, list(numbers))
    share = blocks(is_map.astype(np.float32))
    want = blocks((flat * is_map[..., None]).astype(np.float32) @ lum) / np.maximum(share, 0.01)
    got = blocks(seen @ lum)
    near = ndimage.maximum_filter(got, 3)
    found = {}
    dark = (share > 0.7) & (want > 22) & (near < np.minimum(want * 0.4, 20))
    found['dark'] = places(dark)
    other = np.zeros(dark.shape, bool)
    now, rock = blocks(seen), blocks(flat.astype(np.float32))
    for b in backgrounds:
        if b['set'] not in solids:
            continue
        under = np.zeros(flat.shape, np.float32)
        for number in sorted(planes):
            if number < b['number'] and number in numbers:
                under[planes[number][2]] = planes[number][1][planes[number][2]]
        part = blocks((top == b['number']).astype(np.float32)) > 0.85
        ground = blocks(under)
        # (the 3D view's light: how much brighter it shows each, from the blocks where it is sure to be on top)
        bare = blocks(np.isin(top, [n for n in numbers if n < b['number']]).astype(np.float32)) > 0.95
        light = [np.median(now[m].sum(1) / (what[m].sum(1) + 6)) if m.sum() > 8 else 1.0
                 for m, what in ((part, rock), (bare, ground))]
        far = np.abs(rock - ground).sum(2)
        to_rock, to_ground = (np.abs(now - what * k).sum(2) for what, k in ((rock, light[0]), (ground, light[1])))
        other |= part & (far > 40) & (to_ground < 0.6 * to_rock)
    found['other'] = places(other)
    return found


def places(mask, least=3):
    labels, count = ndimage.label(mask, np.ones((3, 3)))
    out = []
    for i in range(1, count + 1):
        ys, xs = np.nonzero(labels == i)
        if len(ys) >= least:
            out.append([int(xs.mean() * 8 + 4), int(ys.mean() * 8 + 4), len(ys)])
    return sorted(out, key=lambda p: -p[2])


def capture(start, frames, tree, folder):
    """The game's run of a level into `folder`: log.txt, its frames and their layers as PNGs."""
    env = dict(TYR3D_START=start, TYR3D_AUTOPILOT='1', TYR3D_GODMODE='1', TYR3D_WINDOW_SIZE='%dx%d' % WINDOW,
               TYR3D_SHAKE='0', TYR3D_TURBO=TURBO, TYR3D_DUMP_DIR=folder.replace('\\', '/'), TYR3D_DUMP_LAYERS='1',
               TYR3D_SHOTS=','.join(map(str, frames)), TYR3D_DEBUG_TERRAIN='1', TYR3D_LOG_GROUND_MODE='1')
    shot.game_run(tree, env, folder, 240)
    for bmp in glob.glob(os.path.join(folder, 'frame_*.bmp')):
        shot.to_png(bmp, bmp[:-4] + '.png')
        os.remove(bmp)


def frames_at(at, state):
    """The frames that have the places (layer:row) in the upper half of the screen, by an earlier run's rows."""
    out = []
    for item in at:
        background, row = (int(v) for v in item.split(':'))
        known = sorted((b['row'], int(f)) for f, v in state.get('frames', {}).items() for b in v['backgrounds']
                       if b['set'] == background and b.get('row') is not None)
        if len(known) < 2:
            sys.exit(f'--at {item}: run the level without it first')
        rows, frames = zip(*known)
        want = row - 2  # (rows fall as the level goes on; past the ends at the nearest pair's speed)
        i = min(max(int(np.searchsorted(rows, want)), 1), len(rows) - 1)
        speed = (frames[i] - frames[i - 1]) / max(rows[i] - rows[i - 1], 0.1)
        out.append(max(int(frames[i - 1] + (want - rows[i - 1]) * speed), 60))
    return sorted(set(out))


def run(out, which, frames, tree, work, sheet, again, at=()):
    os.makedirs(os.path.join(out, 'boards'), exist_ok=True)
    path = os.path.join(out, 'state.json')
    for start, name, level in level_list(which):
        maps = {b: Layer(level, b) for b in (1, 2, 3)}
        before = json.load(open(path)).get(start, {}) if os.path.exists(path) else {}
        if at:
            frames = frames_at(at, before)
        tag = 'e' + start.replace(':', 's')
        folder = os.path.join(work, tag) if work else tempfile.mkdtemp(prefix='terrain_')
        try:
            if not again:
                ticks = min(scrolled(level)[0], 9000)
                shutil.rmtree(folder, ignore_errors=True)
                capture(start, frames or [int(250 + (max(ticks, 1500) - 400) * i / 7) for i in range(8)], tree, folder)
            log = open(os.path.join(folder, 'log.txt'), errors='ignore').read()
            # (after the level's end the next one starts: its frames are not this level's)
            ends = [m.start() for m in re.finditer(r'^level:', log, re.M)][1:2]
            mine = log[:ends[0]] if ends else log
            state = dict(name=name, frames={}, ground=sorted(set(re.findall(r'^ground mode: (.*?) \(3D', mine, re.M))),
                         ways=ways(mine))
            made = []
            for frame in sorted(int(f) for f in set(re.findall(r'^frame (\d+): ', mine, re.M))):
                shown = os.path.join(folder, f'frame_{frame:06d}.png')
                if not os.path.exists(shown):
                    continue
                picture = np.asarray(Image.open(shown).convert('RGB'))
                flat, top, planes, backgrounds = read_frame(folder, frame, mine)
                solids = {b['set'] for b in backgrounds if b['set'] > 1 and maps[b['set']].heights is not None}
                found = compare(flat, top, planes, backgrounds, seen_flat(picture), solids)
                for b in backgrounds:
                    _, image, cover = planes[b['number']]
                    b['row'] = map_row(maps[b['set']], image, cover, b['top_y'])
                    b['shown'] = round(100 * float((top == b['number']).mean()))
                state['frames'][frame] = dict(backgrounds=backgrounds, **found)
                board = Image.new('RGB', (1920, 600))
                board.paste(Image.fromarray(flat).resize((956, 550), Image.LANCZOS), (0, 25))
                board.paste(Image.fromarray(picture).resize((960, 600), Image.LANCZOS), (960, 0))
                made.append(os.path.join(out, 'boards', f'{tag}_f{frame}.jpg'))
                board.save(made[-1], quality=90)
            table = json.load(open(path)) if os.path.exists(path) else {}
            if frames and not again:  # (a closer look: the level's earlier frames stay)
                seen = {**before.get('frames', {}), **{str(k): v for k, v in state['frames'].items()}}
                state['frames'] = dict(sorted(seen.items(), key=lambda kv: int(kv[0])))
                state['ways'] = before.get('ways') or state['ways']
            table[start] = state
            json.dump(table, open(path, 'w'), indent=1)
            if sheet and made:
                level_sheet(out, tag, f'{start} {name}', made)
            worst = ', '.join(f'f{f} {k} {sum(p[2] for p in v[k])}' for f, v in state['frames'].items()
                              for k in ('dark', 'other') if v[k])
            print(f'{start} {name}: {len(made)} frames; {worst or "nothing missing by the numbers"}', flush=True)
        finally:
            if not work:
                shutil.rmtree(folder, ignore_errors=True)


def ways(log):
    """How each background was drawn over the run's ticks (TYR3D_DEBUG_TERRAIN): {set: {its layer and flags: ticks}}."""
    seen = collections.defaultdict(collections.Counter)
    for m in re.finditer(r'\[set (\d) blend (\d) effects (\d+) layer (\S+) composed (\d)\]', log):
        flags = [word for word, on in (('blended', m[2]), ('filtered', m[3]), ('composed', m[5])) if on != '0']
        seen[m[1]][' '.join([m[4], *flags])] += 1
    return {k: dict(v.most_common()) for k, v in sorted(seen.items())}


def level_sheet(out, tag, title, made, across=2):
    """A level's boards on a page, two across."""
    os.makedirs(os.path.join(out, 'sheets'), exist_ok=True)
    w, h = 960, 300
    page = Image.new('RGB', (w * across + 6, (h + 4) * math.ceil(len(made) / across)), (90, 20, 90))
    draw = ImageDraw.Draw(page)
    for i, path in enumerate(made):
        x, y = i % across * (w + 6), i // across * (h + 4)
        page.paste(Image.open(path).resize((w, h), Image.LANCZOS), (x, y))
        draw.text((x + 4, y), f"{title} {os.path.basename(path).split('_')[1][:-4]}", fill=(255, 230, 80))
    page.save(os.path.join(out, 'sheets', f'{tag}.jpg'), quality=88)


def place(out, start, background, row, rows):
    """A piece of a map beside its terrain."""
    _, name, level = level_list([start])[0]
    layer = Layer(level, background)
    y0, y1 = max(row, 0) * TILE_H, (row + rows) * TILE_H
    colour = palette()[layer.picture[y0:y1]]
    colour[(layer.picture[y0:y1] == 0)] = (60, 0, 60)
    parts = [colour]
    if layer.heights is not None:
        h = np.repeat(np.repeat(layer.heights[y0 // 2:y1 // 2], 2, 0), 2, 1).astype(int)
        grey = np.repeat(np.clip(128 + h * 4, 0, 255)[..., None], 3, 2).astype(np.uint8)
        grey[h == HOLE] = (150, 20, 20)
        lost = np.repeat(np.repeat((layer.shown() & layer.holes())[y0 // 2:y1 // 2], 2, 0), 2, 1)
        grey[lost] = (255, 220, 0)  # (the map shows something, the terrain has nothing)
        parts.append(grey)
    os.makedirs(os.path.join(out, 'places'), exist_ok=True)
    path = os.path.join(out, 'places', f"e{start.replace(':', 's')}_bg{background}_r{row}.png")
    image = Image.fromarray(np.concatenate(parts, 1))
    image.resize((image.width * 2, image.height * 2), Image.NEAREST).save(path)
    print(f'{start} {name} bg{background} {layer.hash} rows {row}-{row + rows}: {path}')


# ---- the report -------------------------------------------------------------------------------------------------

def why_flat(start, layer, state):
    """Why a layer is drawn flat, by its asset and how the game drew it in the run."""
    drawn = state.get('ways', {}).get(str(layer['background']), {})
    how = ', '.join(f'{k} ({v})' for k, v in list(drawn.items())[:3]) or 'not drawn in the frames looked at'
    asset = 'no .ter' if layer['kind'] == 'flat' else 'its .ter is not drawn'
    if layer['settings'].get('vegetation'):
        asset += ' (plants only)'
    return f'{asset}; {how}'


def report(out):
    found = [json.loads(ln) for ln in open(os.path.join(out, 'findings.jsonl'), encoding='utf-8') if ln.strip()]
    table = json.load(open(os.path.join(out, 'layers.json')))
    states = json.load(open(os.path.join(out, 'state.json')))
    lines = ['# The 3D terrain: what is wrong with it', '']
    kinds = collections.Counter(f['kind'] for f in found)
    lines += [f"{len(found)} faults: " + ', '.join(f'{n} {k}' for k, n in kinds.most_common()) + '.', '']
    causes = collections.defaultdict(list)
    for f in found:
        causes[f['cause_id']].append(f)
    order = sorted(causes, key=lambda c: -sum(f['severity'] ** 2 for f in causes[c]))
    lines += ['## The causes, by how much the player sees of each', '', '| cause | faults | worst | levels |',
              '|---|---|---|---|']
    for c in order:
        fs = causes[c]
        names = sorted({f"{f['episode']}:{f['section']} {f['level']}" for f in fs})
        lines.append(f"| {c} | {len(fs)} | {max(f['severity'] for f in fs)} | {', '.join(names)} |")
    for c in order:
        fs = sorted(causes[c], key=lambda f: -f['severity'])
        lines += ['', f'### {c}', '', f"Cause: {fs[0]['cause']}", '', f"Fix: {fs[0]['fix']}", '',
                  '| severity | level | layer | place | kind | what | picture |', '|---|---|---|---|---|---|---|']
        lines += [f"| {f['severity']} | {f['episode']}:{f['section']} {f['level']} | {f['layer']} | {f['place']} | "
                  f"{f['kind']} | {f['what']} | "
                  f"[{os.path.basename(f['picture'])}]({f['picture']}) |" for f in fs]
    notes = os.path.join(out, 'notes.md')
    if os.path.exists(notes):  # (the reviewer's own words: what is flat by nature, what was looked at and left)
        lines += ['', open(notes, encoding='utf-8').read().strip()]
    lines += ['', '## Every layer', '',
              'Shows: how much of the rows the level scrolls through has something. Not shown: the share of that the '
              'terrain leaves out. Heights in game pixels.', '',
              '| level | layer | map | shows | drawn as | heights | holes | not shown | drawn in the run (ticks) |',
              '|---|---|---|---|---|---|---|---|---|']
    for start, level in table.items():
        state = states.get(start, {})
        for m in level['layers']:
            drawn = state.get('ways', {}).get(str(m['background']), {})
            how = ', '.join(f'{k} ({v})' for k, v in list(drawn.items())[:3])
            # (a solid that the game draws under the ground's enemies stays flat: background3d.c b3d_solid_background)
            low = m['kind'] == 'solid' and drawn and all(k.startswith('bg2-low') for k in drawn)
            if m['kind'] == 'flat' or low:
                kind, rest = 'flat: ' + why_flat(start, m, state).split(';')[0], '| | |'
            else:
                flat = 'nearly flat ' if m['high'] - m['low'] <= 3 and m['kind'] == 'ground' else ''
                kind, rest = flat + m['kind'], f"{m['low']}..{m['high']} | {m['holes']}% | {m['missing']}% |"
            lines.append(f"| {start} {level['name']} | {m['background']} | {m['map'][:8]} | {m['shown']}% | {kind} | "
                         f"{rest} {how} |")
    with open(os.path.join(out, 'report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print(f"{len(found)} faults, {len(causes)} causes in {os.path.join(out, 'report.md')}")


def main():
    args = sys.argv[1:]
    opts = dict(out='export/terrain', tree='build/dev', work=None, frames='', at='', rows='14')
    plain, sheet, again, i = [], False, False, 0
    while i < len(args):
        if args[i] == '--sheet':
            sheet = True
        elif args[i] == '--again':
            again = True
        elif args[i].startswith('--') and args[i][2:] in opts:
            opts[args[i][2:]] = args[i + 1]
            i += 1
        else:
            plain.append(args[i])
        i += 1
    if not plain or plain[0] not in ('layers', 'run', 'place', 'report'):
        sys.exit(__doc__)
    out = os.path.join(ROOT, opts['out'])
    os.makedirs(out, exist_ok=True)
    if plain[0] == 'layers':
        layers(out, plain[1:])
    elif plain[0] == 'run':
        run(out, plain[1:], [int(f) for f in opts['frames'].split(',') if f], opts['tree'], opts['work'], sheet, again,
            [p for p in opts['at'].split(',') if p])
    elif plain[0] == 'place':
        place(out, plain[1], int(plain[2]), int(plain[3]), int(opts['rows']))
    else:
        report(out)


if __name__ == '__main__':
    main()
