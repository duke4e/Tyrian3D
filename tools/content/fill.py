#!/usr/bin/env python3
"""Fills the stretches of episode 6's and 7's levels that have nothing, or next to nothing, to shoot, with waves of the
original levels (the user, 2026-12-21, of episode 7: "na easy postoje dijelovi gdje uopce nema protivnika po 20-30
sekundi, nije izazovna").

usage: python tools/content/fill.py [6 | 7 | <episode:section> ...] [--clear | --vary] [--dry] [--difficulty 1]

Where a level is thin is measured, not guessed: tools/pacing.py's samples of the level flown on Easy (run it first; the
clocks with fewer than the level's TARGET foes about, over WINDOW seconds). Each such place gets an original wave
(compose.py's placements, marked "fill": built with the level, on links of their own) that:
- shows on the sheets the level loads already, and is of enemies episode 5's data has too (no guns to bring in)
  unless too few of those do (KINDS);
- comes in the sky, is shot down (no wall, no arch), and is no tougher than the level's own (its armour);
- fires, when the level hardly does; differs from the wave before it.

Run again after another measuring, it adds to what is there; --clear takes the fills out first; --vary puts others in the
place of waves that come too often (SAME_MOST). Then the episodes'
builds (cmake, or tools/content/episode6/build.py and tools/content/gbc/build.py), pacing.py run and report.
"""
import argparse
import collections
import glob
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(HERE, 'episode6'), HERE, os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), 'lib')]
import enemydata  # noqa: E402
import jsonio  # noqa: E402
import pacing  # noqa: E402
import tyrdata  # noqa: E402
import compose  # noqa: E402
import waves as W  # noqa: E402

FOLDER = {6: os.path.join(HERE, 'episode6', 'levels'), 7: os.path.join(ROOT, 'data', 'gbc', 'episode7', 'levels')}
TARGET = 3.5        # foes on the screen: the originals have 6.3 on Easy, their thinnest tenth 3.3
WINDOW = 5.0        # seconds the foes are averaged over
KINDS = 6           # kinds of enemy to choose from at least
STAY = 4.5          # seconds a wave's enemies are about, about
NEAR = 600          # clock before that in which only waves with a speed of their own come
BOSS_ROOM = 130     # clock before the boss left as it is (its warning, its coming in)
START = 40          # clock before which nothing is made (the level's name shows)
# (not theirs to fill: boss after boss, the rail level, the mini-game, a bonus level's last run)
SPARE = {'AST.BONUS': 1.6, 'FINALE': 2.5}  # (a bonus level: its pickups are what it is for; the run out at the end)
ODD = {'EYESPY'}  # levels whose enemies fit nowhere else (its eyes and ears, over SAVARA II's sea)
SAME_MOST = 4       # times one wave comes in a level's fills at most
SAME_APART = 800    # clock between two of them
LEAVE = {'THE HOARD', 'HOARD II', 'HOARD III', 'STARFALL', 'INVADERS'}


def files(episode):
    out = {}
    for path in glob.glob(os.path.join(FOLDER[episode], '*.json')):
        out[json.load(open(path, encoding='utf-8'))['name']] = path
    return out


def pool():
    """The originals' sky waves a level can take: (wave, its fire: how many of its enemies shoot, its armour each)."""
    probe, out = enemydata.Importer(), []
    for source in W.originals():
        if source.name.strip() in ODD:
            continue
        en = source.enemies
        for i, w in enumerate(source.waves()):
            ids = w['enemies']
            if not 3 <= w['count'] <= 10 or w['length'] > 700 or any(link > 39 for link in w['links']) or len(w['links']) > 6:
                continue
            if any(x not in en or not 0 < en[x]['armor'] <= 60 or en[x]['value'] >= 10000 for x in ids):
                continue
            # (nor one of the small enemies' adjustment, event 26: it would go between a skip and what it counts)
            if any(e.get('adjust') for e in w['events']):
                continue
            if any(e['type'] not in W.SKY_SPAWNS | W.TOP_SPAWNS for e in w['events'] if e['type'] in W.SPAWNS):
                continue
            same = all(source.episode == 5 or probe._same_enemy(source.episode, x) for x in set(ids))
            # (a wave the level's own moves carry in, ground parts of a ship: one that never moves stands still here)
            still = sum(1 for e in w['events'] if e['type'] in W.SPAWNS and e['type'] in W.TOP_SPAWNS and
                        not (en[e['d1']]['ymove'] or en[e['d1']]['xmove'] or en[e['d1']]['xaccel'] or en[e['d1']]['yaccel']) and
                        not e['d3'] and not e['d6'] and not e['d4'])
            if still:
                continue
            fire = sum(any(a and f for a, f in zip(en[x]['tur'], en[x]['freq'])) for x in ids)
            made = [e['t'] for e in w['events'] if e['type'] in W.SPAWNS]
            out.append(dict(same=same, episode=source.episode, name=source.name, index=i, banks=set(w['banks']), count=w['count'],
                            fire=fire, armor=statistics.mean(en[x]['armor'] for x in ids), links=len(w['links']), own=compose.moves_itself(en, w),
                            spread=max(made) - min(made), key=tuple(sorted({(en[x]['shapebank'], en[x]['egraphic'][0]) for x in ids}))))
    return out


def thin(data, target):
    """[(clock, foes missing)] every WINDOW seconds where the level has fewer than its target, before its boss."""
    s = data['samples']
    boss = next((x[1] for x in s if x[6] and x[0] > 0.6 * s[-1][0]), None)
    # (the last boss's: a mid-boss is passed over, its stretch left alone)
    ends = [x for x in s if x[6]]
    if ends:
        first = ends[-1]
        for x in reversed(s[:s.index(ends[-1])]):
            if x[6]:
                first = x
            elif first[0] - x[0] > 400:
                break
        boss = first[1]
    last = (boss - BOSS_ROOM) if boss is not None else s[-1][1] - 200
    step = max(1, int(WINDOW / data['tick_s'] / 5))
    out = []
    for k in range(0, len(s), step):
        part = s[k:k + step]
        if part[0][1] < START - 20 or part[-1][1] >= last or any(x[6] for x in part) or len(part) < step:
            continue
        foes = statistics.mean(x[2] for x in part)
        if foes < target - 0.7:
            out.append((max(part[0][1], START), target - foes))
    return out, last


def placement(w, clock):
    return dict(kind='wave', episode=w['episode'], name=w['name'], index=w['index'], start=int(clock), fill=True)


def base(level):
    """The level's events without fills (episode 7's boss is made by its own build: left out), to place fills among."""
    return compose.expand(dict(level, placements=[p for p in level['placements'] if not p.get('fill') and
                                                  (p['kind'] != 'boss' or 'gbc_boss' not in level)]))


def placeable(level, events, new, sources):
    """Whether links are free for the new fills among the level's events."""
    try:
        compose.with_fills(events, [p for p in level['placements'] if p.get('fill')] + new, sources, level)
        return True
    except compose.NoLink:
        return False


def wave_of(p):
    return p['episode'], p['name'], p['index']


def fresh(w, clock, fills):
    """Whether a wave may come (again) at the clock: not too often in a level, nor soon after itself."""
    at = [p['start'] for p in fills if wave_of(p) == wave_of(w)]
    return len(at) < SAME_MOST and all(abs(clock - t) >= SAME_APART for t in at)


def vary(level, waves, rnd):
    """The level's fills with those that come too often (fresh) others instead, at the same places, or left out where
    none finds links. Returns how many were changed and left out."""
    banks = set(level['banks']) | {21, 26}
    fits = [w for w in waves if w['banks'] <= banks and w['same']]
    if len({w['key'] for w in fits}) < KINDS and 'gbc_boss' in level:
        fits = [w for w in waves if w['banks'] <= banks]
    count = {wave_of(w): w['count'] for w in waves}
    events, sources = base(level), {}
    keep, again = [], []
    for p in sorted((p for p in level['placements'] if p.get('fill')), key=lambda p: p['start']):
        (keep if fresh(p, p['start'], keep) else again).append(p)
    last = max((p['start'] for p in keep + again), default=0)
    rest = [p for p in level['placements'] if not p.get('fill')]
    changed = 0
    for p in again:
        most = 14 + 26 * p['start'] / max(last, 1)
        used = collections.Counter(wave_of(q) for q in keep)
        able = [w for w in fits if fresh(w, p['start'], keep) and w['armor'] <= most and (w['own'] or p['start'] <= last - NEAR)]
        near = {q['name'] for q in keep if abs(q['start'] - p['start']) < 200}
        able.sort(key=lambda w: 4 * used[wave_of(w)] + abs(w['count'] - count.get(wave_of(p), 4)) + 0.8 * w['links'] - min(w['fire'], 3) / 2
                  + 2 * (w['name'] in near) + rnd.random() * 2)
        trial = dict(level, placements=rest + keep)
        w = next((x for x in able if placeable(trial, events, [placement(x, p['start'])], sources)), None)
        if w is not None:
            keep.append(placement(w, p['start']))
            changed += 1
    level['placements'] = rest + sorted(keep, key=lambda p: p['start'])
    return changed, len(again) - changed


def fill(level, data, waves, target, rnd):
    banks = set(level['banks']) | {21, 26}
    fits = [w for w in waves if w['banks'] <= banks and w['same']]
    if len({w['key'] for w in fits}) < KINDS and 'gbc_boss' in level:  # (episode 6 has no room for more guns)
        fits = [w for w in waves if w['banks'] <= banks]
    n = pacing.numbers(data)
    events, sources = base(level), {}
    old = [p for p in level['placements'] if p.get('fill')]
    used = collections.Counter(wave_of(p) for p in level['placements'] if p['kind'] == 'wave')
    keys, out = [], []
    places, last = thin(data, target)
    for at, (clock, missing) in enumerate(places):
        if any(abs(p['start'] - clock) < 60 for p in old):
            clock += 60
        # (tougher as the level goes on)
        near = clock > last - NEAR  # (the map may stand by the time it comes: only what moves itself)
        most = 14 + 26 * clock / max(data['samples'][-1][1], 1)
        able = [w for w in fits if w['own'] or not near]
        good = [w for w in able if w['armor'] <= most and w['key'] not in keys[-2:]] or [w for w in able if w['armor'] <= most] or able
        if not good:
            return None
        want = missing * WINDOW / STAY

        def score(w):
            return (abs(w['count'] - max(3, want)) + 4 * used[wave_of(w)] + w['spread'] / 60
                    + 0.4 * w['links'] - (4 if n['fire'] < 1.0 else 1.5) * min(w['fire'], 3) / 3 + rnd.random() * 2)
        w = next((x for x in sorted(good, key=score) + [x for x in able if x['links'] == 0]
                  if fresh(x, clock, old + out) and placeable(level, events, out + [placement(x, clock)], sources)), None)
        if w is None:
            print(f"   {level['name']}: no wave finds links at {clock}")
            continue
        used[wave_of(w)] += 1
        keys.append(w['key'])
        out.append(placement(w, clock))
    return out


def save(path, level, episode):
    if episode == 7:
        jsonio.save_level(path, level)
    else:
        jsonio.save(path, level, indent=None if open(path, encoding='utf-8').read(400).count('\n') < 2 else 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*', default=['6', '7'])
    ap.add_argument('--clear', action='store_true')
    ap.add_argument('--vary', action='store_true', help='no more waves: others for those that come too often')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--difficulty', type=int, default=1)
    ap.add_argument('--target', type=float, default=TARGET)
    ap.add_argument('--samples', default=os.path.join(ROOT, 'export', 'critic', 'pacing'))
    a = ap.parse_args()
    waves = pool()
    for start, name in pacing.wanted(a.names, [x for x in pacing.levels() if x[0][0] in '67' and x[0][1] == ':']):
        episode = int(start.split(':')[0])
        path = files(episode).get(name)
        if path is None or name in LEAVE:
            print(f'{start} {name}: left as it is')
            continue
        level = jsonio.load(path)
        if a.clear:
            level['placements'] = [p for p in level['placements'] if not p.get('fill')]
        if a.vary:
            changed, left = vary(level, waves, random.Random(name))
            print(f'{start} {name}: {changed} waves others now, {left} left out')
            if (changed or left) and not a.dry:
                save(path, level, episode)
            continue
        data = json.load(open(pacing.path(a.samples, a.difficulty, start)))
        new = fill(level, data, waves, SPARE.get(name, a.target), random.Random(f'{name}{len(level["placements"])}'))
        if new is None:
            print(f'{start} {name}: no wave shows on its sheets {level["banks"]}')
            continue
        level['placements'] = level['placements'] + new
        print(f'{start} {name}: {len(new)} waves more, {len(set(p["name"] + str(p["index"]) for p in new))} kinds, at '
              + ' '.join(str(p['start']) for p in new))
        if not a.dry:
            save(path, level, episode)


if __name__ == '__main__':
    main()
