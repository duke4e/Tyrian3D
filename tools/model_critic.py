#!/usr/bin/env python3
"""The models' critic: every model of the game measured, shown from above and tilted beside its sprite, given marks, and
put in the order they are worth making better (needs numpy and PIL; tools/critic.py finds what falls out of line
instead).

usage: python tools/model_critic.py measure
       python tools/model_critic.py boards [--jobs 2] [--blender <blender.exe>]
       python tools/model_critic.py report
       common: [--out export/ratings] [--tree build/dev]

measure: <out>/measures.json, for every model of models.cfg, from its .glb as the game's camera sees it (from above):
  relief   how far its surface reaches down from its top, of its size (a ball 0.45, a plate 0)
  level    the share of it facing straight up
  plateau  the share of it at one height
  wall     the share of its outline that ends in a drop from near its top: 1 a cut-out, 0 a body rounding off
  depth    0 to 10, the four together: 0 a sprite cut out of a board, 10 a full body
  triangles, materials, and how often the game's levels make an enemy that shows it (count, episodes)

boards: <out>/boards/board_<n>.png, 32 models each, each from above as the game shows it, tilted 55 degrees, and its
  sprite; what no enemy, ship or sidekick shows (shots, the store, Destruct) as Blender renders it, from above and
  tilted. boards.json says what stands where, thumbs/ holds each model's strip. The first board, board_00.png, is the
  same for every reviewer: how each marks it sets their marks side by side.

report: <out>/marks/*.jsonl (a model a line, by the model-critic agents, .claude/agents/model-critic.md) as
  <out>/report.md and <out>/report.html, the ones most worth the work first: how far from good, how often seen.
"""
import argparse
import collections
import concurrent.futures
import glob
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'content')]
import critic  # noqa: E402
import shot  # noqa: E402

ROOT = shot.ROOT
MODELS = os.path.join(ROOT, 'assets', 'models')
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
TILT = 55
COLUMNS, ROWS = 4, 8
VIEW = 128                     # a view's side on the boards
SYMBOLS = {'^': 'x5e', '#': 'x23', "'": 'x27', '%': 'x25', '@': 'x40'}


# ---- the models' files ----------------------------------------------------------------------------------------------

def read_glb(path):
    """(json, binary chunk) of a .glb."""
    data = open(path, 'rb').read()
    length = struct.unpack('<I', data[12:16])[0]
    return json.loads(data[20:20 + length]), data[28 + length:]


KINDS = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
PARTS = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def accessor(doc, blob, index):
    a = doc['accessors'][index]
    view = doc['bufferViews'][a['bufferView']]
    kind, parts = np.dtype('<' + KINDS[a['componentType']]), PARTS[a['type']]
    start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = view.get('byteStride', 0) or kind.itemsize * parts
    if stride == kind.itemsize * parts:
        return np.frombuffer(blob, kind, a['count'] * parts, start).reshape(-1, parts)
    rows = np.frombuffer(blob, 'u1', stride * (a['count'] - 1) + kind.itemsize * parts, start)
    at = np.arange(a['count'])[:, None] * stride + np.arange(kind.itemsize * parts)[None]
    return rows[at].copy().view(kind).reshape(-1, parts)


def node_matrix(node):
    if 'matrix' in node:
        return np.array(node['matrix'], float).reshape(4, 4).T
    m = np.eye(4)
    x, y, z, w = node.get('rotation', (0, 0, 0, 1))
    m[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                 [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                 [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    m[:3, :3] *= node.get('scale', (1, 1, 1))
    m[:3, 3] = node.get('translation', (0, 0, 0))
    return m


def triangles(path):
    """(n x 3 x 3 corners, number of materials used) of a .glb, its nodes' places applied."""
    doc, blob = read_glb(path)
    out, materials = [], set()

    def walk(index, parent):
        node = doc['nodes'][index]
        m = parent @ node_matrix(node)
        for p in doc['meshes'][node['mesh']]['primitives'] if 'mesh' in node else ():
            if p.get('mode', 4) != 4:
                continue
            at = accessor(doc, blob, p['attributes']['POSITION']).astype(float) @ m[:3, :3].T + m[:3, 3]
            order = accessor(doc, blob, p['indices'])[:, 0].astype(int) if 'indices' in p else np.arange(len(at))
            out.append(at[order[:len(order) // 3 * 3]].reshape(-1, 3, 3))
            materials.add(p.get('material', -1))
        for child in node.get('children', ()):
            walk(child, m)

    for root in doc['scenes'][doc.get('scene', 0)]['nodes']:
        walk(root, np.eye(4))
    return (np.concatenate(out) if out else np.zeros((0, 3, 3))), len(materials)


GRID = 72
PASSING = 8  # how many of each of its passing enemies (made at random) a level counts as


def measure_file(path):
    """What `measure` says of one model."""
    tri, materials = triangles(path)
    if len(tri) == 0:
        return None
    low, high = tri.min((0, 1)), tri.max((0, 1))
    span = max(high[0] - low[0], high[2] - low[2], 1e-6)
    cell = span / GRID
    normal = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    size = np.linalg.norm(normal, axis=1)
    up = np.abs(normal[:, 1]) / np.maximum(size, 1e-12)
    # Points over each triangle, four to a cell of what it covers from above: the highest in each cell is what is seen.
    count = np.ceil(np.abs(normal[:, 1]) / 2 / cell ** 2 * 4).astype(int) + 1
    which = np.repeat(np.arange(len(tri)), count)
    k = np.arange(len(which)) + 1.0
    a, b = (k * 0.7548776662466927) % 1, (k * 0.5698402909980532) % 1
    over = a + b > 1
    a[over], b[over] = 1 - a[over], 1 - b[over]
    t = tri[which]
    point = t[:, 0] + a[:, None] * (t[:, 1] - t[:, 0]) + b[:, None] * (t[:, 2] - t[:, 0])
    cx = np.minimum(((point[:, 0] - low[0]) / cell).astype(int), GRID - 1)
    cz = np.minimum(((point[:, 2] - low[2]) / cell).astype(int), GRID - 1)
    at = cz * GRID + cx
    order = np.lexsort((point[:, 1], at))
    last = np.r_[at[order][1:] != at[order][:-1], True]
    seen = order[last]
    height = np.full(GRID * GRID, np.nan)
    facing = np.zeros(GRID * GRID)
    height[at[seen]], facing[at[seen]] = point[seen, 1], up[which[seen]]
    height, facing = height.reshape(GRID, GRID), facing.reshape(GRID, GRID)
    mask = ~np.isnan(height)
    area = mask.sum()
    side = np.sqrt(area) * cell  # the side of a square as large as what is seen of it
    h = height[mask]
    relief = (np.percentile(h, 96) - np.percentile(h, 4)) / side
    level = float((facing[mask] > 0.985).mean())
    bins = np.bincount(((h - h.min()) / (0.03 * side)).astype(int))
    plateau = float(max(bins[i:i + 2].sum() for i in range(len(bins))) / area)
    padded = np.pad(mask, 1)
    inner = padded[:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, :-2] & padded[1:-1, 2:]
    rim = mask & ~inner
    tall = max(high[1] - low[1], 1e-6)
    edge = (height[rim] - low[1]) / tall
    wall = float((edge > 0.6).mean()) if rim.any() else 1.0
    thick = tall / side
    # (a ball: relief 0.45, level 0.03, plateau 0.2, wall 0; a plate: 0, 1, 1, 1)
    depth = 10 * (0.5 * min(relief / 0.32, 1) + 0.2 * (1 - level) + 0.2 * min((1 - plateau) / 0.7, 1) + 0.1 * (1 - wall))
    return dict(span=round(float(span), 1), off=[round(float(low[k] + high[k]) / 2, 1) for k in (0, 2)], relief=round(float(relief), 3), level=round(level, 3), plateau=round(plateau, 3), wall=round(wall, 3),
                thick=round(float(thick), 3), depth=round(float(depth), 1), triangles=int(len(tri)), materials=materials,
                area=round(float(area * cell ** 2), 1))


# ---- how often they are seen ----------------------------------------------------------------------------------------

def config():
    """(model -> file, [(rule, sheet, sprite, model)], {(sheet, sprite): model of a frame line})"""
    files, rules, frames = critic.model_files(), [], {}
    for line in open(os.path.join(MODELS, 'models.cfg'), encoding='utf-8', errors='ignore'):
        t = line.split('#', 1)[0].split()
        if len(t) >= 4 and t[0] == 'sprite':
            rules.append((len(rules), t[1], int(t[2]), t[3]))
        elif len(t) >= 4 and t[0] == 'frame':
            frames[(t[1], int(t[2]))] = t[3]
    return files, rules, frames


def sheet_name(bank, names):
    """A shape bank as models.cfg names it."""
    if bank in (21, 26):
        return 'coins' if bank == 21 else 'powerups'
    if not 1 <= bank <= len(names):
        return None
    letter = names[bank - 1].lower()
    return SYMBOLS.get(letter, letter)


def sightings():
    """(sheet, sprite) -> [how many enemies showing it the levels make, {episodes}], for the first sprite of their
    animation and for its other frames. Those the game makes by itself count too: the ones launched, dropped or left
    behind with their maker, a level's passing ones as PASSING."""
    import critic_code
    import tyrdata
    import tyrevents
    out = collections.defaultdict(lambda: [0, set()])
    for ep in range(1, 8):
        folder, n = critic_code.episode_dir(ep)
        enemies = tyrdata.load_items(n, folder)['enemies'] if ep > 3 else tyrdata.load_items(ep)['enemies']

        def made(number, times, depth=0):
            d = enemies.get(number)
            if d is None or not d['egraphic'][0] or depth > 2:
                return
            name = sheet_name(d['shapebank'], tyrevents.SHAPE_FILE)
            for sprite in set(d['egraphic'][:max(1, min(20, d['ani']))]) - {0, 999}:
                seen = out[(name, sprite)]
                seen[0] += times
                seen[1].add(ep)
            if d['elaunchtype'] and d['elaunchfreq']:
                made(d['elaunchtype'] % 1000, times, depth + 1)
            if d['eenemydie']:
                made(d['eenemydie'], times, depth + 1)

        for _, _, level in critic_code.episode_levels(ep):
            for number in set(level.level_enemy):
                made(number, PASSING)
            for e in level.events:
                if e['type'] in critic_code.SPAWNS:
                    for number in critic_code.spawned(e):
                        made(number, 1)
                elif e['type'] == 33:
                    made(e['d1'], 1)
    return out


def family(name):
    """What the pieces, frames and states of one thing have in common: the start of their names."""
    short = re.sub(r'(_(damaged|wreck|left|right|grey|open|closed|low|top|body|[a-z]{1,2}|\d+|r\d+c\d+))+$', '', name)
    return short or name


def measure(a):
    files, rules, frames = config()
    seen = sightings()
    count, episodes = collections.Counter(), collections.defaultdict(set)
    for _, sheet, sprite, model in rules:
        n, eps = seen.get((sheet, sprite), (0, ()))
        count[model] += n
        episodes[model] |= set(eps)
    for place, model in frames.items():
        n, eps = seen.get(place, (0, ()))
        count[model] += n
        episodes[model] |= set(eps)
    used = {m for _, _, _, m in rules} | set(frames.values())
    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        names = [m for m in files if os.path.exists(os.path.join(MODELS, files[m])) and files[m].endswith('.glb')]
        found = dict(zip(names, pool.map(measure_file, [os.path.join(MODELS, files[m]) for m in names], chunksize=20)))
    out = {}
    for m, v in found.items():
        if v is not None:
            out[m] = dict(v, file=files[m], kind=files[m].split('/')[0], family=family(m), count=count[m],
                          episodes=sorted(episodes[m]), used=m in used or not files[m].startswith('enemies/'))
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, 'measures.json'), 'w'), indent=0, sort_keys=True)
    print(f'{len(out)} models measured ({len(files) - len(out)} without a .glb), {sum(1 for v in out.values() if v["count"])} '
          f'of them made by the levels')
    return out


# ---- the boards -----------------------------------------------------------------------------------------------------

# Where the viewer's window of 1600x1000 shows a game point (a homography fitted to a page's labels, within 3 pixels).
VIEWER = (4.61566, -0.639078, 80.2957, -0.00147511, 3.96232, 124.595, -7.60992e-06, -0.000785789)


def viewer_point(x, y):
    a, b, c, d, e, f, g, h = VIEWER
    w = g * x + h * y + 1
    return (a * x + b * y + c) / w, (d * x + e * y + f) / w


def viewer_page(tree, what, first, tilt):
    """(the viewer's page as a picture, its entries, the rule the next page starts at or -1)"""
    from PIL import Image
    folder = tempfile.mkdtemp(prefix='ratings_')
    try:
        env = dict(TYR3D_VIEWER=what, TYR3D_WINDOW_SIZE='1600x1000', TYR3D_DUMP_DIR=folder.replace('\\', '/'),
                   TYR3D_DUMP_EVERY='3', TYR3D_EXIT_AFTER='4', TYR3D_VIEWER_ROLL=str(tilt))
        if what == 'enemies':
            env.update(TYR3D_VIEWER_FIRST=str(first), TYR3D_VIEWER_COUNT=str(critic.PAGE))
        for _ in range(4):  # (no picture: the game couldn't show, a locked screen or a busy computer; wait, again)
            log = shot.game_run(tree, env, folder, 180)
            pics = sorted(glob.glob(os.path.join(folder, 'frame_*.bmp')))
            if pics:
                break
            time.sleep(20)
        else:
            return None, [], -1
        entries = [dict(rule=int(m[0]), sheet=m[1], sprite=int(m[2]), model=m[3], x=int(m[4]), y=int(m[5]), pair=int(m[6]))
                   for m in re.findall(r'^viewer: \d+ rule (-?\d+) sheet (\S) sprite (\d+) model (\S+) at (-?\d+) (-?\d+) '
                                       r'cell (\d+) \d+', log, re.M)]
        following = re.search(r'^viewer: next (-?\d+)', log, re.M)
        return Image.open(pics[-1]).convert('RGB').copy(), entries, int(following[1]) if following else -1
    finally:
        shutil.rmtree(folder, ignore_errors=True)


REACH = 17                     # game pixels from a sprite's centre the viewer's cells have room for


def strip(flat, tilted, e, reach):
    """A model's strip: from above, tilted, its sprite; `reach`: how far the views go from its middle (game pixels)."""
    from PIL import Image
    out = Image.new('RGB', (VIEW * 3 + 4, VIEW), (40, 40, 40))
    for k, (picture, dx) in enumerate(((flat, 0), (tilted, 0), (flat, (e['pair'] - 14) // 2 + 4))):
        x, y = viewer_point(e['x'] + dx, e['y'])
        r = viewer_point(e['x'] + dx + reach, e['y'])[0] - x
        view = picture.crop((round(x - r), round(y - r), round(x + r), round(y + r))).resize((VIEW, VIEW), Image.LANCZOS)
        out.paste(view, (k * (VIEW + 2), 0))
    return out


def viewer_strips(a, measures, thumbs):
    """Strips of all that enemies, ships and sidekicks show: [id-less entries of boards.json]."""
    rule_count = len(config()[1])
    span = (rule_count + a.jobs - 1) // a.jobs

    def stretch(job):
        what, start, end = job
        made, rule = [], start
        while 0 <= rule < end:
            flat, entries, following = viewer_page(a.tree, what, rule, 0)
            tilted = viewer_page(a.tree, what, rule, TILT)[0]
            if flat is None or tilted is None:
                print(f'{what} {rule}: no picture', flush=True)
                break
            for e in entries:
                m = measures.get(e['model'])
                if m is None:
                    continue
                name = f"{e['model']}.png"
                if not os.path.exists(os.path.join(thumbs, name)):
                    # As far from the sprite's centre as the model goes; one that goes into its neighbours' cells (a
                    # piece drawn from the whole's middle) is Blender's, beside its sprite.
                    reach = (max(map(abs, m['off'])) + m['span'] / 2) * 1.08
                    strip(flat, tilted, e, min(max(reach, 6), REACH)).save(os.path.join(thumbs, name))
                    made.append(dict(model=e['model'], rule=e['rule'] if what == 'enemies' else -1, far=reach > REACH))
            print(f'{what} {rule}: {len(entries)}', flush=True)
            if what != 'enemies' or following <= rule:
                break
            rule = following
        return made

    jobs = [('enemies', s, min(s + span, rule_count)) for s in range(0, rule_count, span)] + [('ships', 0, 1), ('sidekicks', 0, 1)]
    if a.only is not None:
        jobs = [('enemies', a.only, a.only + 1)]
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        return [e for made in pool.map(stretch, jobs) for e in made]


def blender_strips(a, measures, thumbs, names):
    """Strips of models no viewer shows whole, as Blender renders them: from above and tilted; the sprite's picture stays
    if there is one."""
    from PIL import Image
    work = os.path.join(a.out, 'blender')
    shutil.rmtree(work, ignore_errors=True)

    def render(job):
        view, part = job
        folder = os.path.join(work, view)
        os.makedirs(folder, exist_ok=True)
        listing = os.path.join(work, f'{view}_{part}.txt')
        with open(listing, 'w') as f:
            f.write('\n'.join(os.path.join(MODELS, measures[n]['file']) for n in names[part::2]))
        subprocess.run([a.blender, '-b', '--factory-startup', '--python', os.path.join(HERE, 'blender', 'render_models.py'), '--',
                        '--out', folder, '--size', str(VIEW), '--view', view, '--list', listing],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)

    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(render, [(v, k) for v in ('top', '3q') for k in range(2)]))
    made = []
    for n in names:
        stem = os.path.splitext(os.path.basename(measures[n]['file']))[0] + '.png'
        pictures = [os.path.join(work, view, stem) for view in ('top', '3q')]
        if not all(map(os.path.exists, pictures)):
            print('no render of', n)
            continue
        path = os.path.join(thumbs, n + '.png')
        out = Image.open(path).convert('RGB') if os.path.exists(path) else Image.new('RGB', (VIEW * 3 + 4, VIEW), (40, 40, 40))
        for k, picture in enumerate(pictures):
            r = Image.open(picture).convert('RGBA')
            back = Image.new('RGBA', r.size, (18, 18, 22, 255))
            back.alpha_composite(r)
            out.paste(back.convert('RGB').resize((VIEW, VIEW)), (k * (VIEW + 2), 0))
        out.save(path)
        made.append(dict(model=n, rule=-1))
    shutil.rmtree(work, ignore_errors=True)
    return made


def draw_board(path, entries, measures, thumbs):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype('arialbd.ttf', 15)
    small = ImageFont.truetype('arial.ttf', 12)
    w, h = VIEW * 3 + 12, VIEW + 38
    board = Image.new('RGB', (COLUMNS * w, ROWS * h), (64, 64, 70))
    draw = ImageDraw.Draw(board)
    for i, e in enumerate(entries):
        x, y = i % COLUMNS * w + 4, i // COLUMNS * h + 2
        m = measures[e['model']]
        draw.text((x, y), f"{e['id']}  {e['model']}"[:40], font=font, fill=(255, 235, 120))
        draw.text((x, y + 18), f"depth {m['depth']}  thick {m['thick']}  flat {round(100 * m['level'])}%  {m['span']:.0f} px"
                  + (f"  x{m['count']}" if m['count'] else ''), font=small, fill=(210, 210, 215))
        board.paste(Image.open(os.path.join(thumbs, e['model'] + '.png')), (x, y + 33))
    board.save(path)


def boards(a):
    path = os.path.join(a.out, 'measures.json')
    measures = json.load(open(path)) if os.path.exists(path) else measure(a)
    thumbs, folder = os.path.join(a.out, 'thumbs'), os.path.join(a.out, 'boards')
    for f in (thumbs, folder):
        shutil.rmtree(f, ignore_errors=True)
        os.makedirs(f)
    entries = viewer_strips(a, measures, thumbs)
    # Of the shots, which come in frames and headings, the first two of each kind; the store and Destruct whole.
    shown, kinds, rest = {e['model'] for e in entries}, collections.Counter(), []
    for n, m in measures.items():
        if n not in shown and m['kind'] in ('shots', 'store', 'destruct', 'rail'):
            kinds[(m['kind'], m['family'])] += 1
            if m['kind'] != 'shots' or kinds[(m['kind'], m['family'])] <= 2:
                rest.append(n)
    far = [e['model'] for e in entries if e.pop('far')]
    shown = {e['model'] for e in entries}
    entries += [e for e in blender_strips(a, measures, thumbs, far + (rest if a.only is None else rest[:8]))
                if e['model'] not in shown]
    entries.sort(key=lambda e: (measures[e['model']]['kind'], e['rule'] < 0, measures[e['model']]['family'], e['model']))
    for i, e in enumerate(entries):
        e['id'] = i + 1
    size = COLUMNS * ROWS
    ranked = sorted((e for e in entries if e['rule'] >= 0), key=lambda e: measures[e['model']]['depth'])
    common = [ranked[round(i * (len(ranked) - 1) / (size - 1))] for i in range(size)]
    pages = [common] + [entries[i:i + size] for i in range(0, len(entries), size)]
    for i, page in enumerate(pages):
        draw_board(os.path.join(folder, f'board_{i:02d}.png'), page, measures, thumbs)
    shared = {e['model'] for e in common}
    json.dump([dict(e, board=i // size + 1, common=e['model'] in shared) for i, e in enumerate(entries)], open(os.path.join(a.out, 'boards.json'), 'w'), indent=0)
    print(f'{len(entries)} models on {len(pages) - 1} boards, and the common one')


# ---- the report -----------------------------------------------------------------------------------------------------

MARKS = ('form', 'detail', 'finish', 'likeness', 'overall')
GOOD = 8  # a model at this mark is left as it is


def read_marks(a, ids):
    """{model: its marks}, each reviewer's set level with the others by the board they all rated."""
    common = {}
    given = {}
    for path in sorted(glob.glob(os.path.join(a.out, 'marks', '*.jsonl'))):
        rows = {}
        for number, line in enumerate(open(path, encoding='utf-8'), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError:
                print(f'{os.path.basename(path)}:{number}: not JSON')
                continue
            if row.get('model') in ids and all(isinstance(row.get(k), (int, float)) for k in MARKS):
                rows.setdefault(row['model'], []).append(row)
            else:
                print(f"{os.path.basename(path)}:{number}: no such model or no marks: {row.get('model')}")
        given[path] = rows
        common[path] = {m: r[0]['overall'] for m, r in rows.items() if m in ids and ids[m].get('common')}
    shared = set.intersection(*map(set, common.values())) if common else set()
    level = {m: float(np.mean([c[m] for c in common.values()])) for m in shared}
    out = {}
    for path, rows in given.items():
        off = float(np.mean([level[m] - common[path][m] for m in shared])) if shared else 0.0
        print(f'{os.path.basename(path)}: {sum(map(len, rows.values()))} marks, {off:+.2f} to the others')
        for model, found in rows.items():
            for row in found:
                out.setdefault(model, []).append(dict(row, overall=float(np.clip(row['overall'] + off, 1, 10))))
    return out


def report(a):
    import base64
    import html
    measures = json.load(open(os.path.join(a.out, 'measures.json')))
    entries = {e['model']: e for e in json.load(open(os.path.join(a.out, 'boards.json')))}
    marks = read_marks(a, entries)
    rows = []
    for model, found in marks.items():
        m = measures[model]
        if m['triangles'] < 4: # blank on purpose (field_gun_flash)
            continue
        row = {k: float(np.mean([f[k] for f in found])) for k in MARKS}
        worst = min(found, key=lambda f: (not f.get('fix'), f['overall']))
        rows.append(dict(row, model=model, family=m['family'], kind=worst.get('kind', 'other'), fault=worst.get('fault', 'none'),
                         fix=worst.get('fix', ''), count=m['count'], depth=m['depth'], span=m['span'], episodes=m['episodes'],
                         group=m['kind'], file=m['file']))
    # Families: the pieces, frames and states of one thing are made better together.
    families = collections.defaultdict(list)
    for r in rows:
        families[(r['group'], r['family'])].append(r)
    ranked = []
    for (group, name), members in families.items():
        overall = float(np.mean([r['overall'] for r in members]))
        count = max(r['count'] for r in members)
        # How much of the game it is: how often, by how large it is on the screen (its area against a 24-pixel one's);
        # the player's own things (ships, sidekicks, shots, the store's) are looked at all the time.
        times = count if group == 'enemies' else 150 if group in ('ships', 'sidekicks', 'shots') else max(count, 40)
        size = float(np.median([r['span'] for r in members])) * (len(members) ** 0.25)
        weight = np.log2(2 + times) * min((size / 24) ** 0.7, 2)
        gain = max(0.0, GOOD - overall)
        shown = min(members, key=lambda r: (not r['fix'], r['overall']))
        form = float(np.mean([r['form'] for r in members]))
        ranked.append(dict(name=name, group=group, overall=overall, count=count, flat=max(0.0, 6.5 - form) ** 1.5 * weight, members=sorted(members, key=lambda r: r['overall']),
                           priority=gain ** 1.5 * weight, shown=shown, episodes=sorted({e for r in members for e in r['episodes']}),
                           form=form, depth=float(np.mean([r['depth'] for r in members]))))
    ranked.sort(key=lambda f: -f['priority'])
    json.dump(rows, open(os.path.join(a.out, 'ratings.json'), 'w'), indent=0)
    overall = np.array([r['overall'] for r in rows])
    form, depth = np.array([r['form'] for r in rows]), np.array([r['depth'] for r in rows])
    faults = collections.Counter(r['fault'] for r in rows if r['overall'] < 6.5)
    lines = ['# The models, rated', '',
             f'{len(rows)} models in {len(ranked)} families; mean mark {overall.mean():.1f}; '
             f'{int((overall < 4.5).sum())} weak (under 4.5), {int((overall >= 7.5).sum())} good (7.5 and more); '
             f'{int((form < 4.5).sum())} flat by form. The mesh\'s depth against the form marks: r = '
             f'{np.corrcoef(form, depth)[0, 1]:.2f}.', '', 'Faults of those under 6.5: ' +
             ', '.join(f'{k} {v}' for k, v in faults.most_common()) + '.', '']
    by = collections.defaultdict(list)
    for r in rows:
        by[r['group'] if r['group'] != 'enemies' else r['kind']].append(r['overall'])
    lines += ['| Kind | Models | Mark | Weak |', '|---|---|---|---|']
    lines += [f'| {k} | {len(v)} | {np.mean(v):.1f} | {sum(x < 4.5 for x in v)} |' for k, v in sorted(by.items(), key=lambda q: np.mean(q[1]))]
    lines += ['', '## Most worth the work', '', '| # | Family | Models | Mark | Form | Seen | Episodes | What to do |', '|---|---|---|---|---|---|---|---|']
    for i, f in enumerate(ranked[:120], 1):
        lines.append(f"| {i} | {f['name']} | {len(f['members'])} | {f['overall']:.1f} | {f['form']:.1f} | {f['count']} | "
                     f"{' '.join(map(str, f['episodes']))} | {f['shown']['fix'].replace('|', '/')} |")
    lines += ['', '## The flat ones', '', 'By the form mark alone (volume from above and tilted), in the order they are worth raising.', '',
              '| # | Family | Models | Form | Mark | Seen | Episodes | The flattest, and what to do |', '|---|---|---|---|---|---|---|---|']
    for i, f in enumerate(sorted((f for f in ranked if f['flat'] > 0), key=lambda f: -f['flat'])[:60], 1):
        worst = min(f['members'], key=lambda r: (r['form'], r['overall']))
        lines.append(f"| {i} | {f['name']} | {len(f['members'])} | {f['form']:.1f} | {f['overall']:.1f} | {f['count']} | "
                     f"{' '.join(map(str, f['episodes']))} | {worst['model']}: {(worst['fix'] or '-').replace('|', '/')} |")
    open(os.path.join(a.out, 'report.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

    def picture(model):
        from PIL import Image
        import io
        path = os.path.join(a.out, 'thumbs', model + '.png')
        data = io.BytesIO()
        Image.open(path).convert('RGB').save(data, 'JPEG', quality=80)
        return 'data:image/jpeg;base64,' + base64.b64encode(data.getvalue()).decode()

    cards = []
    for i, f in enumerate(ranked, 1):
        s = f['shown']
        rest = ', '.join(f"{r['model']} {r['overall']:.0f}" for r in f['members'][:40])
        cards.append(
            f'<article data-m="{f["overall"]:.1f}" data-v="{f["form"]:.2f}" data-l="{f["flat"]:.2f}" data-k="{html.escape(s["kind"] if f["group"] == "enemies" else f["group"])}" '
            f'data-e="{" ".join(map(str, f["episodes"]))}" data-f="{html.escape(s["fault"])}" data-n="{html.escape(f["name"])}">'
            f'<header><b>{i}. {html.escape(f["name"])}</b><i style="--v:{f["overall"]:.1f}">{f["overall"]:.1f}</i></header>'
            f'<img loading="lazy" width="388" height="128" src="{picture(s["model"])}" alt="{html.escape(s["model"])}">'
            f'<p class="n">form {f["form"]:.1f} &middot; detail {s["detail"]:.0f} &middot; finish {s["finish"]:.0f} &middot; '
            f'likeness {s["likeness"]:.0f} &middot; depth {f["depth"]:.1f} &middot; seen {f["count"]}x &middot; '
            f'ep. {" ".join(map(str, f["episodes"])) or "-"} &middot; {html.escape(s["fault"])}</p>'
            f'<p>{html.escape(s["fix"])}</p>' + (f'<details><summary>{len(f["members"])} models</summary>{html.escape(rest)}</details>'
                                                if len(f['members']) > 1 else '') + '</article>')
    page = PAGE.replace('@@CARDS@@', '\n'.join(cards)).replace('@@SUMMARY@@', html.escape(lines[2]))
    open(os.path.join(a.out, 'report.html'), 'w', encoding='utf-8').write(page)
    print(lines[2])
    missing = [m for m in entries if m not in marks]
    print(f'{len(missing)} without marks' + (': ' + ', '.join(missing[:12]) if missing else ''))


PAGE = """<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Tyrian3D: the models, rated</title><style>
body{margin:0;background:#16181d;color:#dfe3ea;font:14px/1.45 system-ui,sans-serif}
main{max-width:1680px;margin:auto;padding:20px}h1{font-size:22px;margin:0 0 6px}
nav{position:sticky;top:0;background:#16181dee;padding:10px 0;display:flex;gap:10px;flex-wrap:wrap;z-index:2}
select,input{background:#252932;color:inherit;border:1px solid #3a404d;border-radius:6px;padding:6px 8px;font:inherit}
section{display:grid;grid-template-columns:repeat(auto-fill,minmax(400px,1fr));gap:12px}
article{background:#1f232b;border-radius:8px;padding:10px;content-visibility:auto;contain-intrinsic-size:400px 260px}
header{display:flex;justify-content:space-between;margin-bottom:6px}
header i{font-style:normal;font-weight:700;color:hsl(calc((var(--v) - 2) * 20) 75% 60%)}
img{width:100%;height:auto;border-radius:4px;display:block}p{margin:6px 0 0}.n{color:#98a1b0;font-size:12px}
details{color:#98a1b0;font-size:12px;margin-top:6px}</style><main><h1>Tyrian3D: the models, rated</h1><p>@@SUMMARY@@
Each strip: from above, tilted 55 degrees, the original sprite. In the order they are worth the work: how far from good, how
often and how large they are seen.</p>
<nav><input id="q" placeholder="Name"><select id="k"><option value="">Every kind</option></select><select id="f"><option value="">Every fault</option></select>
<select id="e"><option value="">Every episode</option></select><select id="m"><option value="11">Every mark</option><option value="4.5">Under 4.5</option>
<option value="6">Under 6</option></select><select id="s"><option value="p">By priority</option><option value="a">Worst first</option><option value="d">Best first</option><option value="l">The flat ones first</option></select><span id="c"></span></nav>
<section>@@CARDS@@</section></main><script>
const all=[...document.querySelectorAll('article')],box=document.querySelector('section'),g=i=>document.getElementById(i);
const fill=(id,key)=>[...new Set(all.flatMap(a=>a.dataset[key].split(' ')).filter(Boolean))].sort().forEach(v=>g(id).add(new Option(v,v)));
fill('k','k');fill('f','f');fill('e','e');
function show(){let n=0;for(const a of all){const d=a.dataset,ok=d.n.includes(g('q').value.toLowerCase())&&(!g('k').value||d.k===g('k').value)&&
(!g('f').value||d.f===g('f').value)&&(!g('e').value||d.e.split(' ').includes(g('e').value))&&+d.m<+g('m').value;a.hidden=!ok;n+=ok}
const s=g('s').value;box.append(...(s==='p'?all:s==='l'?[...all].sort((a,b)=>b.dataset.l-a.dataset.l):[...all].sort((a,b)=>(s==='a'?1:-1)*(a.dataset.m-b.dataset.m))));g('c').textContent=n+' families'}
document.querySelector('nav').addEventListener('input',show);show()</script></html>
"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('what', choices=('measure', 'boards', 'report'))
    p.add_argument('--out', default=os.path.join(ROOT, 'export', 'ratings'))
    p.add_argument('--tree', default='build/dev')
    p.add_argument('--jobs', type=int, default=2)
    p.add_argument('--blender', default=BLENDER)
    p.add_argument('--only', type=int, help='boards: only the viewer page from this rule on (a look at the boards)')
    a = p.parse_args()
    a.out = os.path.abspath(a.out)
    globals()[a.what](a)


if __name__ == '__main__':
    main()
