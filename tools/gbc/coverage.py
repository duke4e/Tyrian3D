#!/usr/bin/env python3
"""How much of what the GBC game shows, when and where, episode 7 shows too.

usage: python tools/gbc/coverage.py gbc [<GBC level> ...]       flies the GBC levels (needs the ROM): each enemy's way
       python tools/gbc/coverage.py pc [<GBC level> ...]        flies ours, by a ship that hits nothing
       python tools/gbc/coverage.py report [<GBC level> ...] [-v]
       common: [--tree build/dev] [--jobs 3]

versus.py sets the two games' numbers beside each other; this one their pictures: of the time each GBC enemy is on the
screen before the boss, the share in which one of ours is near the same place (NEAR px) at the same moment (or, moving
the same way, up to SHIFT ticks away). -v: the GBC types that lack most and the positions they come at. Found so on
2026-12-24: enemies that left or came at the wrong time on stretched maps, launched ones, FLEET's opening ship. What stays
short is mostly one PC look for several GBC pieces side by side. Flights are kept in export/gbc/coverage.
"""
import argparse
import collections
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gbc'), os.path.join(ROOT, 'tools')]
import moves  # noqa: E402
import pacing  # noqa: E402
import versus  # noqa: E402

OUT = os.path.join(ROOT, 'export', 'gbc', 'coverage')
NEAR, NEAR_SHIFTED = 48, 36     # PC px, x and y each
SHIFT = 56                      # ticks
STEP = 4                        # GBC frames between two looks
FRAME = 0.375                   # ticks a GBC frame (script.py)
FAR = 10 ** 6


def fly_gbc(level):
    clock = []
    paths = moves.gbc_paths(level, 0, 6000, clock)
    json.dump(dict(clock=clock, paths=paths), open(os.path.join(OUT, f'gbc_L{level:02d}.json'), 'w'))
    return f'L{level:02d}'


def fly_pc(job):
    start, level, tree = job
    os.environ['TYR3D_LOG_MOVES'] = '1'
    log = pacing.fly(start, 2, tree, 100, pilot='ghost', fight=100)
    with open(os.path.join(OUT, f'pc_L{level:02d}.txt'), 'w') as f:
        f.write('\n'.join(line for line in log.splitlines() if line.startswith('move:')))
    return f'L{level:02d}'


def pc_ticks(path):
    """Ours, tick by tick: (clock, [enemies' middles])."""
    ticks, cur, last = [], None, -1
    for line in open(path, errors='replace'):
        m = moves.MOVE.match(line)
        if not m:
            continue
        clock, slot, _, x, y, _ = (int(v) for v in m.groups())
        if clock != cur or slot <= last:  # (the clock stands on a stopped map: a tick starts at the first slot again)
            ticks.append((clock, []))
            cur = clock
        last = slot
        ticks[-1][1].append((x + 12, y + 14))
    return ticks


def tick_of_frame(clock, ticks, place):
    """Each GBC frame's tick of ours: where the map is as far along."""
    import numpy as np
    at = np.maximum.accumulate(np.array([place(c) for c, _ in ticks], float)) + np.arange(len(ticks)) * 1e-6
    pos = np.array(clock, float)
    within = np.zeros(len(pos))
    i = 0
    while i < len(pos):  # (between two positions; a map that stands: none)
        j = i
        while j < len(pos) and pos[j] == pos[i]:
            j += 1
        if j - i < 40:
            within[i:j] = np.arange(j - i) / max(j - i, 4)
        i = j
    return np.interp(pos + within, at, np.arange(len(at)))


def report(stages, verbose):
    total = [0, 0]
    for start, level, name, data in stages:
        files = [os.path.join(OUT, f'gbc_L{level:02d}.json'), os.path.join(OUT, f'pc_L{level:02d}.txt')]
        if not all(os.path.exists(f) for f in files):
            continue
        gbc, place = json.load(open(files[0])), versus.place_of(data)
        ticks = pc_ticks(files[1])
        when = tick_of_frame(gbc['clock'], ticks, place)
        # (JUNGLE II is its boss's fight from its start: the whole of it)
        fights = [(data.get('gbc_boss') or {}).get('start') or FAR] + [p['start'] for p in data['placements'] if p['kind'] == 'boss']
        end = min(FAR if f < 500 or f == FAR else place(f) for f in fights)
        types = collections.defaultdict(lambda: [0, 0, 0, []])
        for e in gbc['paths']:
            if e['pos'] >= end - 2:
                continue
            way = moves.unwrapped(e['path'])
            up = 256 if way[0][1] >= 0xd0 else 0  # (made above the screen: the byte under 0)
            track = [(k, 1.5 * way[k][0], 1.5 * (way[k][1] - up - 16) + 12) for k in range(0, len(way), STEP)
                     if 12 <= way[k][1] - up < 144 and 0 <= way[k][0] <= 168 and e['f0'] + k < len(when)]
            if not track:
                continue

            def seen(tick, x, y, near):
                return 0 <= tick < len(ticks) and any(abs(a - x) <= near and abs(b - y) <= near for a, b in ticks[tick][1])
            hit = sum(seen(round(when[e['f0'] + k]), x, y, NEAR) for k, x, y in track)
            base = when[e['f0'] + track[0][0]]
            for shift in range(-SHIFT, SHIFT + 1, 8) if hit < len(track) else ():
                hit = max(hit, sum(seen(round(base + shift + (k - track[0][0]) * FRAME), x, y, NEAR_SHIFTED) for k, x, y in track))
            r = types[e['rec'][1]]
            r[0] += hit
            r[1] += len(track)
            r[2] += 1
            if hit < 0.4 * len(track):
                r[3].append(e['pos'])
        hit, all_ = sum(r[0] for r in types.values()), sum(r[1] for r in types.values())
        total = [total[0] + hit, total[1] + all_]
        print(f"{start} {name} L{level:02d}: {100 * hit / max(all_, 1):.0f} % of {all_ * STEP / 59.7:.0f} s")
        for t, r in sorted(types.items(), key=lambda q: q[1][0] - q[1][1])[:9] if verbose else ():
            if r[1] - r[0] > 40:
                print(f"    {t:02x}, {r[2]} of them: {100 * r[0] / r[1]:.0f} % of {r[1] * STEP / 59.7:.0f} s, lacking at "
                      f"{sorted(set(r[3]))[:14]}")
    print(f"all: {100 * total[0] / max(total[1], 1):.1f} %")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=['gbc', 'pc', 'report'])
    ap.add_argument('levels', nargs='*', type=int)
    ap.add_argument('-v', dest='verbose', action='store_true')
    ap.add_argument('--tree', default='build/dev')
    ap.add_argument('--jobs', type=int, default=3)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    stages = [s for s in versus.stages() if not args.levels or s[1] in args.levels]
    if args.what == 'report':
        return report(stages, args.verbose)
    with ProcessPoolExecutor(args.jobs) as pool:
        jobs = pool.map(fly_gbc, [s[1] for s in stages]) if args.what == 'gbc' else pool.map(fly_pc, [(s[0], s[1], args.tree) for s in stages])
        for done in jobs:
            print(done, end=' ', flush=True)
    print()


if __name__ == '__main__':
    main()
