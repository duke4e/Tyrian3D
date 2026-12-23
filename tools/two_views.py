#!/usr/bin/env python3
"""Every level in 2D and in 3D, side by side at the same moments, to find what the 3D view shows wrong (needs PIL,
numpy and scipy).

usage: python tools/two_views.py run [<episode> | <episode:section> ...] [--frames 300,900,... | --count 12] [--again]
       python tools/two_views.py worst [<episode> | <episode:section> ...] [--least 0.12]
       python tools/two_views.py report
       common: [--out export/views] [--tree build/dev]

run: one run of the game a level (TYR3D_SHOTS, the autopilot, tools/pacing.py's guns). Each moment is taken in 3D and,
the tick after, as the original game draws it, with its sprites, shots and blasts (TYR3D_DUMP_2D): the same enemies in
the same places, a step of the scrolling on. tools/terrain_critic.py's 2D pictures are the maps alone. Without --frames,
--count of them spread over the level as long as pacing.py found it. <out>/boards/e<episode>s<section>_f<frame>.jpg
(2D left, 3D right), a level's on pages of eight in <out>/sheets, <out>/objects/<the same>.txt with the models in the
3D picture, and <out>/state.json: how far the two are apart, and where. A level that has its boards is left out
unless --again.

worst: the boards by how far apart the two pictures are, the worst first. The 3D picture is seen as the 2D one is (the
playfield's plane looked at from above), both without their overall brightness, and each piece of the 2D picture looked
for near its place in the 3D one: what stands high or low is moved a little by the camera, and that is not a fault. It
says where to look, not what is wrong.

report: <out>/findings/*.jsonl (a fault a line, by whoever looked at the boards) as <out>/report.md, the worst first.
"""
import collections
import glob
import json
import math
import os
import re
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pacing  # noqa: E402
import shot  # noqa: E402
import terrain_critic as TC  # noqa: E402

ROOT = shot.ROOT
PAGE = 8            # boards on a page
CELL = 16           # the comparison's blocks, game pixels
REACH = 12          # how far a piece may stand from its place in the other picture, game pixels
STOP = 9000         # no frames past it (a level that goes on until its boss is shot down)


def tag_of(start):
    return 'e' + start.replace(':', 's')


def length(start):
    """How many ticks the level lasts, by pacing.py's samples (Normal, else Easy); None when it was never flown."""
    for d in (2, 1):
        path = pacing.path(os.path.join(ROOT, 'export', 'critic', 'pacing'), d, start)
        if os.path.exists(path):
            samples = json.load(open(path))['samples']
            if samples:
                return samples[-1][0]
    return None


def spread(start, count):
    ticks = min(length(start) or 4000, STOP)
    first, last = 200, max(ticks - 120, 600)
    return sorted({int(first + (last - first) * i / (count - 1)) for i in range(count)})


def lab(rgb):
    """CIE Lab, near enough, of an 8-bit RGB picture."""
    c = np.asarray(rgb, np.float32) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    xyz = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]], np.float32)
    xyz /= np.array([0.9505, 1.0, 1.089], np.float32)
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def apart(flat, picture):
    """How far the 3D picture is from the 2D one: (the share of the playfield's blocks that are far off, [[x, y, how
    far]] of the worst places, game pixels)."""
    want = lab(ndimage.uniform_filter(np.asarray(flat, np.float32), (5, 5, 0)))
    have = lab(ndimage.uniform_filter(TC.seen_flat(picture), (5, 5, 0)))
    # (the 3D view's light and haze: its lightness brought to the 2D picture's middle and spread)
    for part in (want, have):
        part[..., 0] = (part[..., 0] - np.median(part[..., 0])) / max(float(part[..., 0].std()), 6.0) * 16
    best = np.full(want.shape[:2], 1e3, np.float32)
    for dy in range(-REACH, REACH + 1, 4):
        for dx in range(-REACH, REACH + 1, 4):
            moved = ndimage.shift(have, (dy, dx, 0), order=0, mode='nearest')
            best = np.minimum(best, ndimage.uniform_filter(np.sqrt(((moved - want) ** 2).sum(-1)), 5))
    h, w = best.shape[0] // CELL, best.shape[1] // CELL
    cells = best[:h * CELL, :w * CELL].reshape(h, CELL, w, CELL).mean((1, 3))
    far = cells > 20
    labels, count = ndimage.label(far, np.ones((3, 3)))
    places = []
    for i in range(1, count + 1):
        ys, xs = np.nonzero(labels == i)
        places.append([int(xs.mean() * CELL + CELL / 2), int(ys.mean() * CELL + CELL / 2), round(float(cells[ys, xs].sum()), 1)])
    return round(float(far.mean()), 3), sorted(places, key=lambda p: -p[2])[:5]


def pages(out, tag, title, made):
    for old in glob.glob(os.path.join(out, 'sheets', f'{tag}_*.jpg')):
        os.remove(old)
    w, h = 960, 300
    for n in range(0, len(made), PAGE):
        part = made[n:n + PAGE]
        page = Image.new('RGB', (w * 2 + 6, (h + 4) * math.ceil(len(part) / 2)), (90, 20, 90))
        draw = ImageDraw.Draw(page)
        for i, path in enumerate(part):
            x, y = i % 2 * (w + 6), i // 2 * (h + 4)
            page.paste(Image.open(path).resize((w, h), Image.LANCZOS), (x, y))
            draw.rectangle([x, y, x + 210, y + 13], fill=(0, 0, 0))
            draw.text((x + 4, y + 1), f"{title} {os.path.basename(path).split('_')[1][:-4]}", fill=(255, 230, 80))
        page.save(os.path.join(out, 'sheets', f'{tag}_{n // PAGE + 1}.jpg'), quality=88)


def board(flat, picture, path):
    im = Image.new('RGB', (1920, 600))
    im.paste(flat.resize((960, 552), Image.NEAREST), (0, 24))
    im.paste(picture.resize((960, 600), Image.LANCZOS), (960, 0))
    im.save(path, quality=90)


def fly(start, name, frames, tree, out, pilot='aim'):
    tag = tag_of(start)
    folder = tempfile.mkdtemp(prefix='views_')
    try:
        env = dict(TYR3D_START=start, TYR3D_AUTOPILOT=pilot, TYR3D_GODMODE='1', TYR3D_WEAPONS=pacing.WEAPONS,
                   TYR3D_WINDOW_SIZE='%dx%d' % TC.WINDOW, TYR3D_SHAKE='0', TYR3D_TURBO='32', TYR3D_LOG_OBJECTS='1',
                   TYR3D_DUMP_DIR=folder.replace('\\', '/'), TYR3D_DUMP_2D='1', TYR3D_SHOTS=','.join(map(str, frames)))
        log = shot.game_run(tree, env, folder, 240)
        # (after the level's end the next one starts: its frames are not this level's)
        ends = [m.start() for m in re.finditer(r'^level:', log, re.M)][1:2]
        mine = log[:ends[0]] if ends else log
        for sub in ('boards', 'sheets', 'objects'):
            os.makedirs(os.path.join(out, sub), exist_ok=True)
        for old in glob.glob(os.path.join(out, 'boards', f'{tag}_f*.jpg')) + glob.glob(os.path.join(out, 'objects', f'{tag}_f*.txt')):
            os.remove(old)
        made, state = [], {}
        for frame in frames:
            there = [ln for ln in mine.splitlines() if ln.startswith(f'object: frame {frame} ')]
            flat, solid = (os.path.join(folder, f'frame_{frame:06d}{end}.bmp') for end in ('_2d', ''))
            if not there or not os.path.exists(flat) or not os.path.exists(solid):
                continue
            flat, solid = Image.open(flat).convert('RGB'), Image.open(solid).convert('RGB')
            made.append(os.path.join(out, 'boards', f'{tag}_f{frame}.jpg'))
            board(flat, solid, made[-1])
            with open(os.path.join(out, 'objects', f'{tag}_f{frame}.txt'), 'w') as f:
                f.write('\n'.join(there) + '\n')
            share, places = apart(np.asarray(flat), np.asarray(solid))
            state[frame] = dict(apart=share, places=places)
        pages(out, tag, f'{start} {name}', made)
        return state, 'crash: ' in log
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def load(out):
    path = os.path.join(out, 'state.json')
    return json.load(open(path)) if os.path.exists(path) else {}


def run(out, names, frames, count, tree, again):
    os.makedirs(out, exist_ok=True)
    for start, name in pacing.wanted(names, pacing.levels()):
        if not again and load(out).get(start, {}).get('frames'):
            continue
        shown, crashed = fly(start, name, frames or spread(start, count), tree, out)
        table = load(out)
        table[start] = dict(name=name, frames=shown)
        with open(os.path.join(out, 'state.json'), 'w') as f:
            json.dump(table, f, indent=1)
        worst = max(shown.items(), key=lambda kv: kv[1]['apart'], default=None)
        print(f"{start} {name}: {len(shown)} moments" + (f", the furthest apart f{worst[0]} {worst[1]['apart']:.0%}" if worst else '')
              + (', CRASHED' if crashed else ''), flush=True)


def worst(out, names, least):
    rows = [(v['apart'], start, level['name'], frame, v['places']) for start, level in load(out).items()
            if not names or start in names or start.split(':')[0] in names for frame, v in level['frames'].items()]
    for share, start, name, frame, places in sorted(rows, reverse=True):
        if share >= least:
            print(f"{share:5.0%} {start} {name} f{frame}: " + ', '.join(f'{x},{y}' for x, y, _ in places[:3]))


def report(out):
    found = [json.loads(ln) for path in sorted(glob.glob(os.path.join(out, 'findings', '*.jsonl')))
             for ln in open(path, encoding='utf-8') if ln.strip()]
    causes = collections.defaultdict(list)
    for f in found:
        causes[f['cause_id']].append(f)
    order = sorted(causes, key=lambda c: -sum(f['severity'] ** 2 for f in causes[c]))
    lines = ['# 2D against 3D: what the 3D view shows wrong', '', f'{len(found)} faults of {len(causes)} causes.', '',
             '| cause | faults | worst | levels |', '|---|---|---|---|']
    for c in order:
        names = sorted({f"{f['start']} {f['level']}" for f in causes[c]})
        lines.append(f"| {c} | {len(causes[c])} | {max(f['severity'] for f in causes[c])} | {', '.join(names)} |")
    for c in order:
        lines += ['', f'## {c}', '', '| severity | level | frame | where | what | fix |', '|---|---|---|---|---|---|']
        for f in sorted(causes[c], key=lambda f: -f['severity']):
            lines.append(f"| {f['severity']} | {f['start']} {f['level']} | [{f['frame']}](boards/{tag_of(f['start'])}_f{f['frame']}.jpg) | "
                         f"{f['where']} | {f['what']} | {f.get('fix', '')} |")
    with open(os.path.join(out, 'report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print(f"{len(found)} faults of {len(causes)} causes in {os.path.join(out, 'report.md')}")


def main():
    args, plain, again, i = sys.argv[1:], [], False, 0
    opts = dict(out='export/views', tree='build/dev', frames='', count='12', least='0.12')
    while i < len(args):
        if args[i] == '--again':
            again = True
        elif args[i].startswith('--') and args[i][2:] in opts:
            opts[args[i][2:]] = args[i + 1]
            i += 1
        else:
            plain.append(args[i])
        i += 1
    if not plain or plain[0] not in ('run', 'worst', 'report'):
        sys.exit(__doc__)
    out = os.path.join(ROOT, opts['out'])
    if plain[0] == 'run':
        run(out, plain[1:], [int(f) for f in opts['frames'].split(',') if f], int(opts['count']), opts['tree'], again)
    elif plain[0] == 'worst':
        worst(out, plain[1:], float(opts['least']))
    else:
        report(out)


if __name__ == '__main__':
    main()
