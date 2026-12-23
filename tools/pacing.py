#!/usr/bin/env python3
"""The critic of how the levels play: every level flown by the autopilot and set against the original episodes' levels.

usage: python tools/pacing.py run [<episode> | <episode:section> ...] [--difficulty 1,2,3] [--jobs 3] [--tree build/dev]
       python tools/pacing.py report [<episode> | <episode:section> ...] [--difficulty 1]
       python tools/pacing.py gaps <episode:section> [--difficulty 1]      a level's empty stretches, where they are
       common: [--out export/critic/pacing]

run: each level (tools/levels.py; all of them without names) in one unseen run at TYR3D_TURBO, seed 1, the ship unable
to die and armed alike everywhere (WEAPONS), with TYR3D_LOG_BALANCE; what the player had before them every 5 ticks goes
to <out>/d<difficulty>/e<episode>s<section>.json. About a minute for an episode.

report: each level's numbers, and what falls outside the original episodes' (1-5) own range at that difficulty: the
worst first, as <out>/report_d<difficulty>.md. The measures, before the boss (the boss's fight is measured alone):
  empty    the longest stretch with nothing on the screen to shoot, in seconds as played (episode 7's ticks are longer)
  idle     the share of the time with nothing to shoot
  foes     how many are on the screen on average
  kills    how many are shot down a minute
  fire     enemy shots flying on average
  hurt     damage that hits the weaving ship a minute (it doesn't dodge: a measure to compare levels by)
  boss     how long its bar is up, and whether it was shot down or just went (DIG SITE's flew by, 2026-12-21)
  end      a level that never ends is cut at LONGEST ticks and said so; a crash with where (TYR3D_LOG_CRASH)
"""
import argparse
import collections
import concurrent.futures
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot  # noqa: E402

ROOT = shot.ROOT
TICK = {7: 0.0359}      # seconds a tick at Normal speed (tyrian2.c GBC_PACE: episode 7's are 1.25 times as long)
PC_TICK = 0.02875
TURBO = '40'
WEAPONS = '1,15,4'      # Pulse-Cannon and Vulcan at power 4, everywhere
LONGEST = 30000         # ticks: longer than any original level
EMPTY = 5.0             # seconds with nothing to shoot worth listing
ORIGINALS = (1, 2, 3, 4, 5)
# (not levels one is measured against: the bonus levels, the secret ones without enemies)
NOT_MEASURE = {'BONUS', 'GEM WAR', '** ALE **', 'TIME WAR', 'SQUADRON', 'MISTAKES', 'MARKERS'}


def levels():
    out = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'levels.py')], capture_output=True, text=True).stdout
    found = []
    for line in out.splitlines():
        start, name = line.split(' ', 1)
        if start.split(':')[0].isdigit():
            found.append((start, name.strip()))
    return found


def fly(start, difficulty, tree, limit=100, pilot='aim', fight=None):
    """One level's log, from its start to its end (or LONGEST ticks; fight: ticks into its boss's fight, for a ship that
    doesn't shoot it down)."""
    folder = tempfile.mkdtemp(prefix='pace_')
    log = os.path.join(folder, 'log.txt')
    env = dict(os.environ, SDL_AUDIO_DRIVER='dummy', TYR3D_WINDOWED='1', TYR3D_SEED='1', TYR3D_START=start,
               TYR3D_AUTOPILOT=pilot, TYR3D_GODMODE='1', TYR3D_LOG_BALANCE='1', TYR3D_LOG_SLOTS='1', TYR3D_LOG_CRASH='1', TYR3D_2D='1',
               TYR3D_DIFFICULTY=str(difficulty), TYR3D_TURBO=TURBO, TYR3D_WEAPONS=WEAPONS,
               TYR3D_WINDOW_SIZE='320x200', TYR3D_EXIT_AFTER='1000000')
    try:
        with open(log, 'w') as f:
            p = subprocess.Popen([shot.exe(tree), '-x'], cwd=folder, env=env, stdout=f, stderr=subprocess.STDOUT)
            end, said = time.time() + limit, ''
            while p.poll() is None and time.time() < end:
                time.sleep(0.4)
                said = open(log, errors='ignore').read()
                ticks = re.findall(r'^pace: tick (\d+)', said[-4000:], re.M)
                if 'level over: ' in said or (ticks and int(ticks[-1]) > LONGEST):
                    break
                boss = re.search(r'^pace: tick (\d+) .* boss 1', said, re.M) if fight else None
                if boss and ticks and int(ticks[-1]) - int(boss.group(1)) > fight:
                    break
            if p.poll() is None:
                p.kill()
            p.wait()
        return open(log, errors='ignore').read()
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def measure(log, episode):
    """What the log says of the level: its samples and events, cut at its end."""
    over = log.find('level over: ')
    text = log if over < 0 else log[:over]
    first = text.find('pace: tick 0 ')
    text = text[max(first, 0):]
    samples, counts, damage, tick = [], collections.Counter(), collections.Counter(), 0
    sums = collections.Counter()    # (what of the counted things have a value that adds up)
    hits = []
    for line in text.splitlines():
        m = re.match(r'pace: tick (\d+) clock (\d+) foes (\d+) walls (\d+) items (\d+) shots (\d+) boss (\d)(.*)', line)
        if m:
            # (then what tools/parameters.py reads: its EXTRA)
            samples.append([int(x) for x in m.groups()[:7]] + [int(x) for x in re.findall(r'\d+', m.group(8))])
            tick = samples[-1][0]
            continue
        m = re.match(r'balance: (\w+) (-?\d+) clock', line)
        if m:
            what, value = m.group(1), int(m.group(2))
            boss = samples[-1][6] if samples else 0
            counts[('boss ' if boss else '') + what] += 1
            if what in ('dealt', 'cash'):
                sums[('boss ' if boss else '') + what] += value
            if what == 'damage':
                damage[boss] += value
            elif what in ('kill', 'dealt'):
                hits.append(tick)
    crash = [line[7:] for line in log.splitlines() if line.startswith('crash: ')]
    lost = sum(1 for line in text.splitlines() if 'slot' in line and 'no ' in line)
    bar = [x[0] for x in samples if x[6]]
    # (whether the last boss was shot down: something hit as its bar goes)
    fell = any(abs(t - bar[-1]) <= 7 for t in hits) if bar else None
    return dict(fell=fell, samples=samples, counts=dict(counts), sums=dict(sums), damage={str(k): v for k, v in damage.items()}, lost=lost,
                ended=over >= 0, crash=crash, tick_s=TICK.get(episode, PC_TICK))


def stretches(data):
    """The stretches before the boss with nothing on the screen to shoot: (seconds, first tick, clock, last clock)."""
    out, start = [], None
    s = [x for x in data['samples'] if not x[6]]
    for x, after in zip(s, s[1:] + [None]):
        if x[2] == 0 and start is None:
            start = x
        if start is not None and (x[2] > 0 or after is None or after[0] - x[0] > 5):
            out.append(((x[0] - start[0]) * data['tick_s'], start[0], start[1], x[1]))
            start = None
    return sorted(out, reverse=True)


def numbers(data):
    s = [x for x in data['samples'] if not x[6]]
    if len(s) < 20:
        return None
    minutes = len(s) * 5 * data['tick_s'] / 60
    c, empty = data['counts'], stretches(data)
    boss = [x for x in data['samples'] if x[6]]
    return dict(empty=empty[0][0] if empty else 0.0, idle=100 * sum(x[2] == 0 for x in s) / len(s),
                foes=statistics.mean(x[2] for x in s), kills=c.get('kill', 0) / minutes,
                fire=statistics.mean(x[5] for x in s), hurt=data['damage'].get('0', 0) / minutes,
                fell=data.get('fell'), minutes=minutes, boss=len(boss) * 5 * data['tick_s'], lost=data['lost'], ended=data['ended'], crash=data.get('crash'),
                voids=sum(1 for e in empty if e[0] >= EMPTY))


def path(out, difficulty, start):
    return os.path.join(out, f'd{difficulty}', 'e' + start.replace(':', 's') + '.json')


def wanted(names, all_levels):
    return [(s, n) for s, n in all_levels if not names or s in names or s.split(':')[0] in names]


def run(a, chosen):
    jobs = [(s, n, d) for d in a.difficulty for s, n in chosen]

    def one(job):
        start, name, difficulty = job
        data = measure(fly(start, difficulty, a.tree), int(start.split(':')[0]))
        data['name'] = name
        os.makedirs(os.path.dirname(path(a.out, difficulty, start)), exist_ok=True)
        with open(path(a.out, difficulty, start), 'w') as f:
            json.dump(data, f)
        n = numbers(data)
        return f'{start} {name} d{difficulty}: ' + ('no samples' if n is None else
               f"empty {n['empty']:.0f} s, idle {n['idle']:.0f}%, {n['foes']:.1f} foes" + (', CRASHED' if n['crash'] else '' if n['ended'] else ', NEVER ENDS'))
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        for said in pool.map(one, jobs):
            print(said, flush=True)


# measure: whether more of it is the fault (else less), what a fault is called
FAULTS = {'empty': (True, 'nothing to shoot for too long'), 'idle': (True, 'empty too much of the time'),
          'foes': (False, 'too few enemies'), 'kills': (False, 'too little to shoot down'),
          'fire': (False, 'hardly shot at'), 'hurt': (False, 'no threat')}
TOO_HARD = {'hurt': 'far harder than the originals'}


def quantile(values, q):
    v = sorted(values)
    at = q * (len(v) - 1)
    lo = int(at)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (at - lo)


def report(a, all_levels):
    for difficulty in a.difficulty:
        table = {}
        for start, name in all_levels:
            p = path(a.out, difficulty, start)
            if os.path.exists(p):
                data = json.load(open(p))
                n = numbers(data)
                if n:
                    table[start] = (name, n, data)
        base = [n for s, (name, n, _) in table.items() if int(s.split(':')[0]) in ORIGINALS and name not in NOT_MEASURE]
        if not base:
            sys.exit(f'no originals measured at difficulty {difficulty}: run episodes 1-5 first')
        mid = {k: statistics.median(n[k] for n in base) for k in FAULTS}
        # (the originals' own worst tenth is the line)
        line = {k: quantile([n[k] for n in base], 0.9 if FAULTS[k][0] else 0.1) for k in FAULTS}
        high = {k: quantile([n[k] for n in base], 0.95) for k in TOO_HARD}
        rows, faults = [], []
        chosen = {s for s, _ in wanted(a.names, all_levels)}
        for start, (name, n, data) in table.items():
            if start not in chosen or (not a.names and int(start.split(':')[0]) in ORIGINALS):
                continue
            said = [f"{FAULTS[k][1]} ({n[k]:.1f}, originals {mid[k]:.1f}, their worst tenth {line[k]:.1f})" for k in FAULTS
                    if (n[k] > line[k] if FAULTS[k][0] else n[k] < line[k])]
            said += [f"{what} ({n[k]:.1f}, originals {mid[k]:.1f})" for k, what in TOO_HARD.items() if n[k] > high[k]]
            if n['crash']:
                said.insert(0, 'CRASHES: ' + ' < '.join(n['crash'][1:4]))
            elif not n['ended']:
                said.insert(0, 'NEVER ENDS')
            if n['fell'] is False:
                said.append(f"its boss is gone after {n['boss']:.0f} s without being shot down")
            if n['lost']:
                said.append(f"{n['lost']} enemies lost for want of slots")
            rows.append((start, name, n))
            if said:
                faults.append((len(said), start, name, said, stretches(data)))
        with open(os.path.join(a.out, f'report_d{difficulty}.md'), 'w', encoding='utf-8') as f:
            def say(text=''):
                print(text)
                f.write(text + '\n')
            say(f'# How the levels play, difficulty {difficulty}\n')
            say('| level | min | empty s | voids | idle % | foes | kills/min | fire | hurt/min | boss s |')
            say('|---|---|---|---|---|---|---|---|---|---|')
            say(f"| originals' median | {statistics.median(n['minutes'] for n in base):.1f} | {mid['empty']:.1f} | "
                f"{statistics.median(n['voids'] for n in base):.0f} | {mid['idle']:.0f} | {mid['foes']:.1f} | {mid['kills']:.0f} | "
                f"{mid['fire']:.1f} | {mid['hurt']:.0f} | {statistics.median(n['boss'] for n in base):.0f} |")
            say(f"| their worst tenth | | {line['empty']:.1f} | | {line['idle']:.0f} | {line['foes']:.1f} | {line['kills']:.0f} | "
                f"{line['fire']:.1f} | {line['hurt']:.0f} | |")
            for start, name, n in rows:
                say(f"| {start} {name} | {n['minutes']:.1f} | {n['empty']:.1f} | {n['voids']} | {n['idle']:.0f} | {n['foes']:.1f} | "
                    f"{n['kills']:.0f} | {n['fire']:.1f} | {n['hurt']:.0f} | {n['boss']:.0f}{'' if n['ended'] else ' (never ends)'} |")
            say('\n## Findings, the worst first\n')
            for _, start, name, said, empty in sorted(faults, key=lambda x: -x[0]):
                say(f'- **{start} {name}**: ' + '; '.join(said))
                far = [e for e in empty if e[0] >= EMPTY][:4]
                if far:
                    say('  - empty at ' + ', '.join(f'clock {c0}-{c1} ({sec:.0f} s)' for sec, _, c0, c1 in far))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=('run', 'report', 'gaps'))
    ap.add_argument('names', nargs='*')
    ap.add_argument('--difficulty', default='1', type=lambda s: [int(x) for x in s.split(',')])
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--tree', default='build/dev')
    ap.add_argument('--out', default=os.path.join(ROOT, 'export', 'critic', 'pacing'))
    a = ap.parse_args()
    everything = levels()
    if a.what == 'run':
        run(a, wanted(a.names, everything))
    elif a.what == 'report':
        report(a, everything)
    else:
        for start in a.names:
            for difficulty in a.difficulty:
                data = json.load(open(path(a.out, difficulty, start)))
                print(f"{start} {data['name']} difficulty {difficulty}")
                for sec, tick, c0, c1 in stretches(data):
                    if sec >= 3:
                        print(f'  {sec:5.1f} s from tick {tick}, clock {c0}-{c1}')


if __name__ == '__main__':
    main()
