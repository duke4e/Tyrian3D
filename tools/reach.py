#!/usr/bin/env python3
"""Whether every enemy can be hit from the moment it shows, and every weapon reaches the window's end.

usage: python tools/reach.py enemies [<episode> | <episode:section> ...] [--tilt 20,35,0] [--jobs 3] [--tree build/dev]
       python tools/reach.py weapons [--tilt 35] [--tree build/dev]
       python tools/reach.py report
       common: [--out export/critic/reach]

enemies: each level flown unseen at TYR3D_TURBO in the 3D view (a 16:9 window; tilt: Standard 20, Steep 35, Overhead 0)
with TYR3D_PROBE_HITS: the game tries every enemy from the tick its middle shows in the window with a shot that does
nothing, until one is a hit (tyrian2.c reach_probe), through the same code as the player's shots. Reported: the levels
where an enemy took longer than LATE ticks, or was never hit, with why the game refused; and the bosses (a bar's link) that
the maps drawn over them hide (boss_cover_probe), more than HIDDEN of them on the average of a fight, those with no
checkpoint before them, and those no shot from below could hurt for SHUT seconds on end (boss_open_probe); and the enemies
the game took off above the screen while they were still coming down (GONE: probe_lost). All levels take a quarter of an
hour to half; tools/check.py --full flies REACH, a few of them.

weapons: every weapon there is (each port's at powers 1, 6 and 11, the sidekicks', the specials'), fired once each near the
bottom of a level with no enemies (TYR3D_PROBE_SHOTS, tyrian2.c shots_probe): where its topmost shot was last. Those that
fly up and end in the window are listed: CUT, when the game took them there, short when their own time was up.
"""
import argparse
import collections
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pacing  # noqa: E402
import shot  # noqa: E402

LATE = 3          # ticks from showing to the first hit: one to be seen, one for the shot, one to spare
LONGEST = 16000   # ticks of a level looked at
FLIES_UP = 60     # a shot that comes above this row (fired at 160) is one that flies up the screen
SIDES = (-60, 320)  # columns past which a shot has left the wide playfield by a side
HIDDEN = 0.25     # of a boss under a map: it isn't seen whole
SHUT = 30         # seconds of a boss's fight with nothing of it to hurt
TICK = 0.02875    # seconds of a tick
GONE = re.compile(r'^lost: (.+?) clock (\d+) enemy (\d+) link (\d+) at (-?\d+),(-?\d+)', re.M)
OPEN = re.compile(r'^open: (.+?) clock (\d+) link (\d+) open (\d+) of (\d+) weak (\d+)', re.M)
COVER = re.compile(r'^cover: (.+?) clock (\d+) link (\d+) pieces (\d+) layers (\d+) hidden (\d+) of (\d+)', re.M)
LINE = re.compile(r'^reach: (.+?) (hit|MISS|NOT MADE) clock (\d+) enemy (\d+) link (\d+) seen at (-?\d+),(-?\d+) hit at row (-?\d+) after (\d+) ticks: (.*)$', re.M)


def fly(start, tilt, tree, limit=150, more=()):
    folder = tempfile.mkdtemp(prefix='reach_')
    log = os.path.join(folder, 'log.txt')
    env = dict(os.environ, SDL_AUDIO_DRIVER='dummy', TYR3D_WINDOWED='1', TYR3D_SEED='1', TYR3D_START=start, TYR3D_AUTOPILOT='aim',
               TYR3D_GODMODE='1', TYR3D_LOG_BALANCE='1', TYR3D_LOG_SLOTS='1', TYR3D_LOG_CRASH='1', TYR3D_PROBE_HITS='1',
               TYR3D_TILT=str(tilt), TYR3D_TURBO='60', TYR3D_WEAPONS=pacing.WEAPONS, TYR3D_WINDOW_SIZE='640x360',
               TYR3D_EXIT_AFTER='1000000')
    env.update(more)
    try:
        with open(log, 'w') as f:
            p = subprocess.Popen([shot.exe(tree), '-x'], cwd=folder, env=env, stdout=f, stderr=subprocess.STDOUT)
            end = time.time() + limit
            while p.poll() is None and time.time() < end:
                time.sleep(0.4)
                said = open(log, errors='ignore').read()
                ticks = re.findall(r'^pace: tick (\d+)', said[-6000:], re.M)
                if 'level over: ' in said or (ticks and int(ticks[-1]) > LONGEST):
                    break
            if p.poll() is None:
                p.kill()
            p.wait()
        return open(log, errors='ignore').read()
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def enemies(args):
    names = dict(pacing.levels())
    wanted = [s for s in names if not args.what or s in args.what or s.split(':')[0] in args.what]
    tilts = [int(t) for t in args.tilt.split(',')]
    os.makedirs(args.out, exist_ok=True)
    began = time.time()

    def one(job):
        start, tilt = job
        log = fly(start, tilt, args.tree)
        over = log.find('level over: ')
        text = log if over < 0 else log[:over]
        found = [dict(zip(('level', 'what', 'clock', 'enemy', 'link', 'x', 'row', 'hit', 'ticks', 'why'), m)) for m in LINE.findall(text)]
        for f in found:
            for k in ('clock', 'enemy', 'link', 'x', 'row', 'hit', 'ticks'):
                f[k] = int(f[k])
        crash = [line for line in log.splitlines() if line.startswith('crash: ')]
        ticks = re.findall(r'^pace: tick (\d+)', text, re.M)
        lost = len(re.findall(r'^slots: .* lost', text, re.M))
        fights = {}
        for _, clock, link, pieces, layers, hidden, points in COVER.findall(text):
            fight = fights.setdefault(link, dict(link=int(link), clock=int(clock), pieces=int(pieces), layers=int(layers), hidden=0, points=0))
            fight['hidden'] += int(hidden)
            fight['points'] += int(points)
        gone = [tuple(map(int, m[1:4])) for m in GONE.findall(text)]
        for link, shut in shut_of(OPEN.findall(text)).items():
            if link in fights:
                fights[link]['shut'] = shut
        marks = [int(c) for c in re.findall(r'^checkpoint[^:]*: .*? clock (\d+)', text, re.M)]
        out = dict(start=start, name=names[start], tilt=tilt, found=found, crash=crash, ticks=int(ticks[-1]) if ticks else 0, lost=lost, gone=gone,
                   bosses=list(fights.values()), marks=marks)
        json.dump(out, open(os.path.join(args.out, f'{start.replace(":", "_")}_t{tilt}.json'), 'w'))
        return out

    jobs = [(s, t) for s in wanted for t in tilts]
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        for out in pool.map(one, jobs):
            print(line_of(out), flush=True)
    print(f'{len(jobs)} runs in {time.time() - began:.0f} s')
    return report(args)


def shut_of(said):
    """By link: the longest stretch of its fight, in seconds, that no shot from below could hurt it."""
    now, longest = {}, {}
    for _, _, link, n, of, _ in said:
        now[link] = 0 if int(n) else now.get(link, 0) + int(of)
        longest[link] = max(longest.get(link, 0), now[link] * TICK)
    return longest


def shut_bosses(out):
    return [b for b in out.get('bosses', []) if b.get('shut', 0) > SHUT]


def line_of(out):
    found = out['found']
    late = [f for f in found if f['what'] == 'hit' and f['ticks'] > LATE]
    miss = [f for f in found if f['what'] != 'hit' and f['ticks'] > LATE]
    why = collections.Counter(f['why'] for f in late + miss)
    said = ', '.join(f'{n} {w}' for w, n in why.most_common(4))
    return (f"{out['start']:>5} {out['name'][:16]:16} tilt {out['tilt']:2}: {len(found):4} seen, {len(late):3} late, {len(miss):3} never hit"
            f"{', longest ' + str(max(f['ticks'] for f in late + miss)) + ' ticks' if late + miss else ''}"
            f"{' (' + said + ')' if said else ''}{', lost ' + str(out['lost']) if out['lost'] else ''}{'  CRASH' if out['crash'] else ''}"
            + (f", {len(out['gone'])} GONE before they came (the first {out['gone'][0][1]} at {out['gone'][0][0]})" if out.get('gone') else '')
            + ''.join(f", boss {b['link']} at {b['clock']} shut for {b['shut']:.0f} s" for b in shut_bosses(out))
            + ''.join(f", boss {b['link']} at {b['clock']} {100 * b['hidden'] // b['points']}% hidden" for b in hidden_bosses(out))
            + ''.join(f", boss {b['link']} at {b['clock']} without a checkpoint" for b in unmarked_bosses(out)))


SHOT = re.compile(r'^shots: (port|sidekick|special) (\d+) power (\d+) weapon (\d+) top (-?\d+) at (-?\d+) left (-?\d+) (SHOWN|past) (stays|ended): (.*?)\s*$', re.M)


def weapons(args):
    """Every weapon's topmost shot: which end inside the window, though they fly up, and why."""
    os.makedirs(args.out, exist_ok=True)
    faults = 0
    for tilt in args.tilt.split(','):
        def part(k):
            return fly('1:3', tilt, args.tree, more=dict(TYR3D_PROBE_SHOTS=f'{k}/{args.jobs}', TYR3D_AUTOPILOT='ghost'))
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
            log = '\n'.join(pool.map(part, range(1, args.jobs + 1)))
        over = re.findall(r'^shots: over, .*$', log, re.M)
        found = [m for m in SHOT.findall(log)]
        json.dump(found, open(os.path.join(args.out, f'weapons_t{tilt}.json'), 'w'))
        # (one that left by a side flies on in the view: shots.c l3d_shot_departed)
        short = [m for m in found if m[7] == 'SHOWN' and int(m[4]) < FLIES_UP and SIDES[0] < int(m[5]) < SIDES[1]]
        # (left: ticks of its own life it still had; 1 or none, it ended by itself)
        cut = [m for m in short if int(m[6]) > 1 and m[8] == 'ended']
        print(f'tilt {tilt}: {len(found)} weapons, {len(short)} end in the window ({len(cut)} of them cut off, not by their own time);'
              f' {over[0].split("weapons, ")[1] if over else "a run did not end"}')
        for m in sorted(short, key=lambda m: int(m[4])):
            print(f"  {'CUT  ' if m in cut else 'short'} {m[0]} {m[1]} {m[9]} power {m[2]}: weapon {m[3]} last at row {m[4]}, {m[6]} ticks left")
        if len(over) != args.jobs:
            sys.exit('a run did not end')
        faults += len(cut)
    return faults


def unmarked_bosses(out):
    """The bosses with no checkpoint shortly before them (none is due in a level's first ten seconds)."""
    return [b for b in out.get('bosses', []) if b['clock'] > 500 and not any(0 <= b['clock'] - m < 700 for m in out.get('marks', []))]


def hidden_bosses(out):
    return [b for b in out.get('bosses', []) if b['hidden'] > HIDDEN * b['points']]


def report(args):
    bad = total = 0
    lines = []
    for name in sorted(os.listdir(args.out)):
        if name.endswith('.json') and '_t' in name and name[0].isdigit():
            out = json.load(open(os.path.join(args.out, name)))
            total += len(out['found'])
            n = sum(1 for f in out['found'] if f['ticks'] > LATE)
            bad += n
            if n or out['crash'] or not out['found'] or hidden_bosses(out) or unmarked_bosses(out) or out.get('gone') or shut_bosses(out):
                lines.append((n, line_of(out)))
    lines.sort(reverse=True)
    text = '\n'.join(x for _, x in lines)
    open(os.path.join(args.out, 'report.txt'), 'w').write(text + '\n')
    print(f'{total} enemies tried, {bad} not hit within {LATE} ticks of showing ({args.out}/report.txt)')
    return len(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('do', choices=('enemies', 'weapons', 'report'))
    p.add_argument('what', nargs='*')
    p.add_argument('--tilt', default='35')
    p.add_argument('--jobs', type=int, default=3)
    p.add_argument('--tree', default='build/dev')
    p.add_argument('--out', default=os.path.join(shot.ROOT, 'export', 'critic', 'reach'))
    args = p.parse_args()
    return 1 if dict(enemies=enemies, weapons=weapons, report=report)[args.do](args) else 0  # (1: a fault found)


if __name__ == '__main__':
    sys.exit(main())
