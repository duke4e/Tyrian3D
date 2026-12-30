#!/usr/bin/env python3
"""Can the player see what matters: how far enemy shots, enemies and the ship stand out from the ground they are over, in
every level (needs PIL and numpy).

usage: python tools/readability.py run [<episode> | <episode:section> ...] [--count 6] [--jobs 3] [--again]
       python tools/readability.py report [<episode> | <episode:section> ...]
       python tools/readability.py board [--what shot|enemy|ship] [--most 24]
       common: [--out export/readability] [--tree build/dev]

run: one run of the game a level (TYR3D_SHOTS, the autopilot, tools/pacing.py's guns, the Steep camera), --count moments
spread over it. Each object's place in the picture comes from the game (TYR3D_LOG_OBJECTS' box). A number says how far it
stands out: the distance in OKLab (0-100) between it (or its edge, whichever is farther) and the fifth of the ground round
it that is nearest to its colours, for the quarter of its pixels that stand out the most. Under FAINT a shot is hard to find
while flying. <out>/pictures, <out>/state.json.

report: the levels by the share of their shots that are faint, as <out>/report.md.
board: the faintest of a kind, cut out and enlarged, a level at most twice, as <out>/<what>.png.
"""
import argparse
import concurrent.futures
import glob
import json
import os
import re
import shutil
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pacing  # noqa: E402
import shot  # noqa: E402
import two_views  # noqa: E402

SIZE = (1280, 800)
FAINT = 15.0  # (looked at, 2026-12-30: at 17-22 an orange shot over grey stone is plain to see, at 10 over lava it is not)
KINDS = {1: 'enemy', 2: 'ship', 3: 'own', 4: 'shot'}
LINE = re.compile(r'^object: frame (\d+) (\S+) look .* standin (\d+) key ([0-9a-f]+) box ([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)')
HUD = [(0.0, 0.85, 0.14, 1.0), (0.74, 0.8, 1.0, 1.0), (0.74, 0.0, 1.0, 0.15), (0.3, 0.0, 0.7, 0.07), (0.38, 0.92, 0.62, 1.0)]


def oklab(rgb):
    a = np.asarray(rgb, dtype=np.float32) / 255
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    lms = np.cbrt(a @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376],
                                [.0514459054, .1073969566, .6299787005]], dtype=np.float32))
    return 100 * lms @ np.array([[.2104542553, 1.9779984951, .0259040371], [.793617785, -2.428592205, .7827717662],
                                 [-.0040720468, .4505937099, -.808675766]], dtype=np.float32)


def objects(lines):
    found = []
    for ln in lines:
        m = LINE.match(ln)
        kind = KINDS.get(int(m[4], 16) >> 16) if m else None
        if kind is None or kind == 'ship' and int(m[4], 16) >= 0x21000:
            continue
        box = [float(m[i]) / 1000 for i in range(5, 9)]
        found.append((kind, m[2], [box[0] * SIZE[0], box[1] * SIZE[1], box[2] * SIZE[0], box[3] * SIZE[1]]))
    return found


def stands_out(lab, taken, box):
    """How far the object in the box stands out from the ground round it; None where it can't be told."""
    x0, y0, x1, y1 = box
    w, h, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    r = max(w, h) / 2 + 14
    X0, Y0, X1, Y1 = (int(v) for v in (cx - r, cy - r, cx + r + 1, cy + r + 1))
    if X0 < 0 or Y0 < 0 or X1 > SIZE[0] or Y1 > SIZE[1] or w < 2 or h < 2:
        return None
    ys, xs = np.mgrid[Y0:Y1, X0:X1] + 0.5
    inner = ((xs - cx) / max(w / 2, 2)) ** 2 + ((ys - cy) / max(h / 2, 2)) ** 2 < 0.8
    edge = ~inner & (((xs - cx) / (w / 2 + 3)) ** 2 + ((ys - cy) / (h / 2 + 3)) ** 2 < 1)
    ring = ((abs(xs - cx) > w / 2 + 5) | (abs(ys - cy) > h / 2 + 5)) & ~taken[Y0:Y1, X0:X1]
    if ring.sum() < 60 or inner.sum() < 6 or edge.sum() < 6:
        return None
    patch = lab[Y0:Y1, X0:X1]
    b = patch[ring]
    b = b[::max(1, len(b) // 300)]
    out = []
    for a in patch[inner], patch[edge]:
        a = a[::max(1, len(a) // 150)]
        d = np.sort(np.linalg.norm(a[:, None] - b[None], axis=2), axis=1)
        out.append(float(np.percentile(d[:, :max(1, d.shape[1] // 5)].mean(axis=1), 75)))
    return max(out)


def look(picture, found):
    lab = oklab(np.asarray(picture))
    taken = np.zeros((SIZE[1], SIZE[0]), bool)
    for x0, y0, x1, y1 in HUD:
        taken[int(y0 * SIZE[1]):int(y1 * SIZE[1]), int(x0 * SIZE[0]):int(x1 * SIZE[0])] = True
    hud = taken.copy()
    for _, _, (x0, y0, x1, y1) in found:
        taken[max(0, int(y0) - 5):max(0, int(y1) + 6), max(0, int(x0) - 5):max(0, int(x1) + 6)] = True
    seen = []
    for kind, name, box in found:
        cx, cy = int((box[0] + box[2]) / 2), int((box[1] + box[3]) / 2)
        if kind == 'own' or not (0 <= cx < SIZE[0] and 0 <= cy < SIZE[1]) or hud[cy, cx]:
            continue
        out = stands_out(lab, taken, box)
        if out is not None:
            seen.append(dict(kind=kind, name=name, box=[round(v) for v in box], out=round(out, 1)))
    return dict(objects=seen)


def fly(start, count, tree, out):
    tag = two_views.tag_of(start)
    folder = tempfile.mkdtemp(prefix='readable_')
    try:
        frames = two_views.spread(start, count)
        env = dict(TYR3D_START=start, TYR3D_AUTOPILOT='aim', TYR3D_GODMODE='1', TYR3D_WEAPONS=pacing.WEAPONS,
                   TYR3D_WINDOW_SIZE='%dx%d' % SIZE, TYR3D_SHAKE='0', TYR3D_TURBO='32', TYR3D_LOG_OBJECTS='1', TYR3D_TILT='35',
                   TYR3D_DUMP_DIR=folder.replace('\\', '/'), TYR3D_SHOTS=','.join(map(str, frames)))
        log = shot.game_run(tree, env, folder, 240)
        ends = [m.start() for m in re.finditer(r'^level:', log, re.M)][1:2]
        lines = (log[:ends[0]] if ends else log).splitlines()
        os.makedirs(os.path.join(out, 'pictures'), exist_ok=True)
        for old in glob.glob(os.path.join(out, 'pictures', f'{tag}_f*.png')):
            os.remove(old)
        state = {}
        for frame in frames:
            there = [ln for ln in lines if ln.startswith(f'object: frame {frame} ')]
            bmp = os.path.join(folder, f'frame_{frame:06d}.bmp')
            if there and os.path.exists(bmp):
                picture = Image.open(bmp).convert('RGB')
                picture.save(os.path.join(out, 'pictures', f'{tag}_f{frame}.png'))
                state[frame] = look(picture, objects(there))
        return state
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def load(out):
    path = os.path.join(out, 'state.json')
    return json.load(open(path)) if os.path.exists(path) else {}


def run(out, names, count, jobs, tree, again):
    os.makedirs(out, exist_ok=True)
    todo = [(s, n) for s, n in pacing.wanted(names, pacing.levels()) if again or s not in load(out)]
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        flights = {pool.submit(fly, start, count, tree, out): (start, name) for start, name in todo}
        for done in concurrent.futures.as_completed(flights):
            start, name = flights[done]
            table = load(out)
            table[start] = dict(name=name, frames=done.result())
            with open(os.path.join(out, 'state.json'), 'w') as f:
                json.dump(table, f)
            print(start, name, summary(table[start]), flush=True)


def summary(level):
    of = {k: [o['out'] for f in level['frames'].values() for o in f['objects'] if o['kind'] == k] for k in ('shot', 'enemy', 'ship')}
    return dict(shots=len(of['shot']), faint=round(sum(v < FAINT for v in of['shot']) / max(1, len(of['shot'])), 2),
                shot=round(float(np.median(of['shot'])), 1) if of['shot'] else None,
                enemy=round(float(np.percentile(of['enemy'], 20)), 1) if of['enemy'] else None,
                ship=round(min(of['ship']), 1) if of['ship'] else None)


def report(out, names):
    rows = [(s, v['name'], summary(v)) for s, v in load(out).items() if not names or s in names or s.split(':')[0] in names]
    rows.sort(key=lambda r: (-r[2]['faint'] if r[2]['shots'] >= 4 else 0, r[2]['shot'] or 100))
    lines = ['# How far what matters stands out', '', f'Faint: under {FAINT:g}. shot: the middle one; enemy: the lowest fifth '
             'of its enemies; ship: the lowest.', '', '| level | shots | faint | shot | enemy | ship |', '|---|---|---|---|---|---|']
    lines += [f"| {s} {n} | {r['shots']} | {r['faint']:.0%} | {r['shot']} | {r['enemy']} | {r['ship']} |" for s, n, r in rows]
    with open(os.path.join(out, 'report.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


def board(out, what, most):
    rows = sorted((o['out'], s, f, o['name'], o['box']) for s, v in load(out).items() for f, p in v['frames'].items()
                  for o in p['objects'] if o['kind'] == what)
    used, cells = {}, []
    for value, s, f, name, box in rows:
        if used.get(s, 0) < 2 and len(cells) < most:
            used[s] = used.get(s, 0) + 1
            cells.append((value, s, f, name, box))
    side = 240
    sheet = Image.new('RGB', (side * 6, (side + 14) * -(-len(cells) // 6)))
    draw = ImageDraw.Draw(sheet)
    for i, (value, s, f, name, box) in enumerate(cells):
        picture = Image.open(os.path.join(out, 'pictures', f'{two_views.tag_of(s)}_f{f}.png'))
        r = max(60, int(max(box[2] - box[0], box[3] - box[1])))
        cx, cy = (box[0] + box[2]) // 2, (box[1] + box[3]) // 2
        x, y = i % 6 * side, i // 6 * (side + 14)
        sheet.paste(picture.crop((cx - r, cy - r, cx + r, cy + r)).resize((side, side), Image.LANCZOS), (x, y + 14))
        draw.text((x + 2, y + 1), f'{s} f{f} {name[:18]} {value:g}', fill=(255, 230, 80))
    path = os.path.join(out, f'{what}.png')
    sheet.save(path)
    print(path)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('command', choices=['run', 'report', 'board'])
    p.add_argument('names', nargs='*')
    p.add_argument('--count', type=int, default=6)
    p.add_argument('--jobs', type=int, default=3)
    p.add_argument('--again', action='store_true')
    p.add_argument('--what', default='shot', choices=['shot', 'enemy', 'ship'])
    p.add_argument('--most', type=int, default=24)
    p.add_argument('--out', default=os.path.join(shot.ROOT, 'export', 'readability'))
    p.add_argument('--tree', default='build/dev')
    a = p.parse_args()
    if a.command == 'run':
        run(a.out, a.names, a.count, a.jobs, a.tree, a.again)
    elif a.command == 'report':
        report(a.out, a.names)
    else:
        board(a.out, a.what, a.most)


if __name__ == '__main__':
    main()
