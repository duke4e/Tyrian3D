#!/usr/bin/env python3
"""What the original episodes' levels are made of and how they play, in as many numbers as can be had, and what of a new
episode falls outside them.

usage: python tools/parameters.py [<episode> | <episode:section> ...] [--difficulty 2] [--all] [--pacing export/critic/pacing]
       (without names episode 7; --all: every number of every level, not only what falls outside)

Written to export/critic/parameters_d<difficulty>.md (and .json: every number of every level). Two kinds of numbers:

- from the level's data (tyrian*.lvl, levels*.dat, the enemies' records), as the game runs it at that difficulty, up to
  the boss: how thick and in what waves its enemies come, how many kinds, how tough, how fast, how they fly, fire and pay,
  what the map shows;
- from an unseen flight by the autopilot (tools/pacing.py run, which has to be run first): what stands on the screen, how
  it moves, what flies at the player, what is shot down and earned, how the pressure rises and falls.

Each number is set against the levels of episodes 1-5 (pacing.py NOT_MEASURE left out: bonus levels, secrets without
enemies): their median and the range eight in ten lie in. For the new episode: where its median lies among them (0: as
the lowest of them, 100: as the highest; 20-80 is one of them), and the levels outside their range, the most outside
first. An episode's own numbers (how many levels, shops, songs) come last.
"""
import argparse
import collections
import json
import math
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'content')]
import tyrdata  # noqa: E402
import tyrevents as TE  # noqa: E402
import levels as LV  # noqa: E402
import critic_code as CC  # noqa: E402
import pacing as PC  # noqa: E402

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'export', 'critic')
WAVE = 30               # clocks between spawns that belong to one wave
# number: (group, what it is, decimals)
WHAT = {
    'clock': ('course', 'clocks to the boss', 0),
    'spawns': ('course', 'enemies made / 1000 clocks', 1),
    'waves': ('course', 'waves / 1000 clocks', 1),
    'per_wave': ('course', 'enemies a wave', 1),
    'rest': ('course', 'clocks between waves (median)', 0),
    'long_rest': ('course', 'longest wait for a wave', 0),
    'even': ('course', "how uneven the course is (tenths' spread / mean)", 2),
    'kinds': ('cast', 'kinds of enemy', 0),
    'new_kinds': ('cast', 'new kinds in the last two thirds', 0),
    'top_kind': ('cast', 'share of the commonest kind %', 0),
    'variety': ('cast', 'variety (kinds that count, exp entropy)', 1),
    'sky': ('cast', 'in the air %', 0),
    'ground': ('cast', 'on the ground %', 0),
    'top': ('cast', 'on the top layer %', 0),
    'from_behind': ('cast', 'from behind %', 1),
    'from_side': ('cast', 'from the sides %', 0),
    'large': ('cast', 'big sprites %', 0),
    'grouped': ('cast', 'linked with others %', 0),
    'armor': ('fight', 'hit points (median)', 0),
    'armor_90': ('fight', 'hit points (toughest tenth)', 0),
    'hp_rate': ('fight', 'hit points made / 1000 clocks', 0),
    'walls': ('fight', 'that cannot be shot %', 0),
    'fires': ('fight', 'that fire %', 0),
    'period': ('fight', 'ticks between shots (median)', 0),
    'shot_damage': ('fight', "a shot's damage (mean)", 1),
    'shot_kinds': ('fight', 'kinds of shot', 0),
    'aimed': ('fight', 'aimed shots %', 0),
    'rams': ('fight', 'that hurt by touch %', 0),
    'launch': ('fight', 'that launch others %', 1),
    'homing': ('flight', 'that home in %', 0),
    'weave': ('flight', 'that weave %', 0),
    'speed_own': ('flight', 'own speed, px a tick (median of the movers)', 1),
    'orders': ('flight', 'events that turn or drive them / 1000 clocks', 1),
    'value': ('pay', 'worth of an enemy (median of those that pay)', 0),
    'pay_rate': ('pay', 'worth / 1000 clocks', 0),
    'drops': ('pay', 'items dropped / 1000 clocks', 1),
    'cubes': ('pay', 'data cubes', 0),
    'speeds': ('map', 'changes of the scroll', 0),
    'texts': ('map', 'messages and voices', 0),
    'songs': ('map', 'songs', 0),
    'tiles': ('map', "different tiles of the ground", 0),
    'layer2': ('map', 'second layer covers %', 0),
    'layer3': ('map', 'third layer covers %', 0),
    'events': ('map', 'kinds of event used', 0),
    # flown
    'minutes': ('flown', 'minutes to the boss', 1),
    'foes': ('flown', 'foes on the screen', 1),
    'most': ('flown', 'most at once', 0),
    'sc_kinds': ('flown', 'kinds on the screen', 1),
    'sc_walls': ('flown', 'unshootable ones on the screen', 1),
    'cells': ('flown', 'twenty-fourths of the screen with a foe', 1),
    'idle': ('flown', 'nothing to shoot %', 0),
    'empty': ('flown', 'longest empty stretch s', 1),
    'sc_armor': ('flown', 'hit points of a foe on the screen', 0),
    'sc_speed': ('flown', 'how fast a foe crosses the screen, px a tick', 2),
    'behind': ('flown', 'foes behind the ship %', 0),
    'near': ('flown', 'foes near the ship', 2),
    'shots': ('flown', 'enemy shots in the air', 1),
    'shots_90': ('flown', 'enemy shots in the air, the worst tenth', 0),
    'shots_near': ('flown', 'enemy shots near the ship', 2),
    'shot_speed': ('flown', "enemy shots' speed, px a tick", 1),
    'fired': ('flown', 'enemy shots fired a minute', 0),
    'kills': ('flown', 'shot down a minute', 0),
    'killed': ('flown', 'of those that came, shot down %', 0),
    'dealt': ('flown', 'damage dealt a minute', 0),
    'hurt': ('flown', 'damage taken a minute', 0),
    'hits': ('flown', 'hit by shots a minute', 1),
    'bumps': ('flown', 'rammed a minute', 1),
    'cash': ('flown', 'earned a minute', 0),
    'items': ('flown', 'items picked up a minute', 1),
    'rise': ('flown', 'pressure of the last third against the first', 2),
    'swing': ('flown', 'how much the pressure swings (spread / mean of 5 s)', 2),
    'scroll': ('flown', 'scroll, px a second', 0),
    'boss': ('flown', "the boss's fight s", 0),
    'boss_hurt': ('flown', "damage taken a minute from the boss", 0),
}
GROUPS = dict(course='The course', cast='Who comes', fight='How they fight', flight='How they fly', pay='What they pay',
              map='The map and its events', flown='Flown')


def at_difficulty(events, difficulty):
    """The events as a difficulty runs them (66: skipped up to d1)."""
    out, skip = [], 0
    for e in events:
        if skip:
            skip -= 1
        elif e['type'] == 66 and e['d1'] >= difficulty:
            skip = e['d2']
        else:
            out.append(e)
    return out


def share(part, whole):
    return 100 * part / whole if whole else 0.0


def coverage(level, layer):
    """The share of the part of the map that is seen that a layer covers (71 and up none, tyrformat)."""
    w, rows, m, table = TE.MAP_W[layer], TE.MAP_ROWS[layer], level.maps[layer - 1], level.map_sh[layer - 1]
    empty = 71 if layer == 2 else 70
    used = [m[i] for i in range(w * rows)]
    seen = [r for r in range(rows) if any(used[r * w + c] != used[-1] for c in range(w))] or [0]
    cells = [used[r * w + c] for r in range(min(seen), rows) for c in range(w)]
    return share(sum(v < empty and table[v] != 0 for v in cells), len(cells))


def from_data(ep, level, items, blank, difficulty):
    """The numbers of a level's data."""
    enemies, weapons = items['enemies'], items['weapons']
    events = at_difficulty(level.events, difficulty)
    last = events[-1]['t'] if events else 0
    boss = min([e['t'] for e in events if e['type'] == 79 and e['d1'] > 0] or [last])
    before = [e for e in events if e['t'] <= boss]
    per = max(boss, 1) / 1000
    foes, times, kinds, first = [], [], collections.Counter(), {}
    for i, e in enumerate(before):
        if e['type'] not in CC.SPAWNS:
            continue
        own = next((f for f in before[max(0, i - 8):i][::-1] if f['type'] == 203 and f['t'] == e['t']), None)
        layer = {0: 25, 1: 25, 2: 0, 3: 50, 4: 75}.get(e['d6'], 25) if e['type'] == 12 else TE.SPAWN_OFFSET[e['type']]
        whole = []
        for n in CC.spawned(e):
            d = enemies.get(n)
            if d is None or d['armor'] == 0 or d['value'] < 0:
                continue
            armor = own['d1'] if own and own['d1'] > 0 and d['armor'] != 255 else d['armor']
            guns = [(t, f) for t, f in zip(d['tur'], d['freq']) if 0 < t < 251 and f > 0]
            if own and own['d3'] >= 0:
                guns = [(guns[0][0] if guns else next((t for t in d['tur'] if 0 < t < 251), 0), own['d3'])] if own['d3'] else []
            whole.append(dict(d=d, n=n, armor=armor, guns=[g for g in guns if g[0]], layer=layer, e=e))
        if whole:
            times.append(e['t'])
            foes += whole
            for f in whole[:1]:
                k = (f['d']['shapebank'], f['d']['egraphic'][0])
                kinds[k] += 1
                first.setdefault(k, e['t'])
    if len(foes) < 5:
        return None
    waves, start = [], 0
    for i in range(1, len(times) + 1):
        if i == len(times) or times[i] - times[i - 1] > WAVE:
            waves.append((times[start], times[i - 1], i - start))
            start = i
    rests = [b[0] - a[1] for a, b in zip(waves, waves[1:])]
    tenths = collections.Counter(min(9, int(10 * t / max(boss, 1))) for t in times)
    tenths = [tenths[k] for k in range(10)]
    total = sum(kinds.values())
    entropy = -sum(v / total * math.log(v / total) for v in kinds.values())
    shot, walls = [f for f in foes if f['armor'] < 255], [f for f in foes if f['armor'] >= 255]
    guns = [(weapons[t], p, f) for f in foes for t, p in f['guns'] if t in weapons or t < len(weapons)]
    damage = [CC.shot_damage(weapons, w['attack'][0]) for w, _, _ in guns]
    own_speed = [math.hypot(f['d']['xmove'], f['d']['ymove'] + f['e']['d3'] + (f['e']['d6'] if f['e']['type'] != 12 else 0)) for f in foes]
    links = collections.Counter(f['e']['d4'] for f in foes if f['e']['d4'])
    worth = [f['d']['value'] for f in foes if 1 < f['d']['value'] < 10000]
    kinds_of = collections.Counter(e['type'] for e in events)
    drops = [e for e in before if e['type'] == 33]
    armors = sorted(f['armor'] for f in shot) or [0]
    return dict(
        clock=boss, spawns=len(foes) / per, waves=len(waves) / per, per_wave=statistics.mean(w[2] for w in waves),
        rest=statistics.median(rests) if rests else 0, long_rest=max(rests or [0]),
        even=statistics.pstdev(tenths) / max(statistics.mean(tenths), 0.1),
        kinds=len(kinds), new_kinds=sum(t > boss / 3 for t in first.values()), top_kind=share(max(kinds.values()), total),
        variety=math.exp(entropy), sky=share(sum(f['layer'] == 0 for f in foes), len(foes)),
        ground=share(sum(f['layer'] in (25, 75) for f in foes), len(foes)), top=share(sum(f['layer'] == 50 for f in foes), len(foes)),
        from_behind=share(sum(f['e']['type'] in (17, 18, 23, 32, 56) for f in foes), len(foes)),
        from_side=share(sum(f['e']['d2'] not in (-99, -200) and (f['e']['d2'] < -8 or f['e']['d2'] > 270) for f in foes), len(foes)),
        large=share(sum(f['d']['esize'] == 1 for f in foes), len(foes)),
        grouped=share(sum(links[f['e']['d4']] > 1 for f in foes if f['e']['d4']), len(foes)),
        armor=statistics.median(armors), armor_90=CC.quantile(armors, 0.9), hp_rate=sum(armors) / per, walls=share(len(walls), len(foes)),
        fires=share(sum(bool(f['guns']) for f in foes), len(foes)), period=statistics.median([p for _, p, _ in guns] or [0]),
        shot_damage=statistics.mean(damage or [0]), shot_kinds=len({t for f in foes for t, _ in f['guns']}),
        aimed=share(sum(w['aim'] > 0 for w, _, _ in guns), len(guns)), rams=share(sum(f['d']['explosiontype'] % 2 == 0 for f in foes), len(foes)),
        launch=share(sum(f['d']['elaunchfreq'] > 0 for f in foes), len(foes)),
        homing=share(sum(f['d']['xaccel'] > 0 or f['d']['yaccel'] > 0 for f in foes), len(foes)),
        weave=share(sum(f['d']['xcaccel'] != 0 or f['d']['ycaccel'] != 0 for f in foes), len(foes)),
        speed_own=statistics.median([s for s in own_speed if s > 0] or [0]),
        orders=sum(e['type'] in (19, 20, 27, 55) for e in before) / per,
        value=statistics.median(worth or [0]), pay_rate=sum(worth) / per, drops=len(drops) / per,
        cubes=sum(f['d']['value'] == 1 for f in foes) + sum(enemies.get(e['d1'], {}).get('value') == 1 for e in drops),
        speeds=kinds_of[2] + kinds_of[3] + kinds_of[30], texts=kinds_of[16], songs=len({e['d1'] for e in events if e['type'] == 35}) + 1,
        tiles=len({level.map_sh[0][v] for v in level.maps[0] if v < 72} - {0}), layer2=coverage(level, 2), layer3=coverage(level, 3),
        events=len([k for k in kinds_of if k < 200]))


EXTRA = 'kinds sky ground top armor moved movers behind near cells shotspeed shotsnear scroll'.split()


def from_flight(data):
    """The numbers of a flight (pacing.py run's file)."""
    n = PC.numbers(data)
    if n is None:
        return None
    s = [x for x in data['samples'] if not x[6] and len(x) == len(data['samples'][0])]  # (a flight cut short ends in half a line)
    fight = [x for x in data['samples'] if x[6]]
    tick, c, sums = data['tick_s'], data['counts'], data.get('sums', {})
    minutes = n['minutes']
    out = dict(minutes=minutes, foes=n['foes'], most=max(x[2] for x in s), sc_walls=statistics.mean(x[3] for x in s), idle=n['idle'],
               empty=n['empty'], shots=n['fire'], shots_90=CC.quantile([x[5] for x in s], 0.9), fired=c.get('shot', 0) / minutes,
               kills=n['kills'], killed=share(c.get('kill', 0), c.get('spawn', 0)), hurt=n['hurt'], hits=c.get('hit', 0) / minutes,
               bumps=c.get('bump', 0) / minutes, items=c.get('pickup', 0) / minutes, dealt=sums.get('dealt', 0) / minutes,
               cash=sums.get('cash', 0) / minutes, boss=n['boss'],
               boss_hurt=data['damage'].get('1', 0) / (len(fight) * 5 * tick / 60) if len(fight) > 20 else None)
    if len(s[0]) > 7:
        col = {k: [x[7 + i] for x in s] for i, k in enumerate(EXTRA)}
        foes, shots = sum(x[2] for x in s), sum(x[5] for x in s)
        out.update(sc_kinds=statistics.mean(col['kinds']), cells=statistics.mean(col['cells']), sc_armor=sum(col['armor']) / max(foes, 1),
                   sc_speed=sum(col['moved']) / 10 / 5 / max(sum(col['movers']), 1), behind=share(sum(col['behind']), foes),
                   near=statistics.mean(col['near']), shots_near=statistics.mean(col['shotsnear']),
                   shot_speed=sum(col['shotspeed']) / 10 / max(shots, 1), scroll=statistics.mean(col['scroll']) / tick)
    # the pressure: foes and what they fire, a second at a time and by thirds
    force = [x[2] + 1.5 * x[5] for x in s]
    k = max(1, round(5 / (5 * tick)))
    windows = [statistics.mean(force[i:i + k]) for i in range(0, len(force) - k + 1, k)] or [0]
    third = max(1, len(force) // 3)
    out.update(rise=statistics.mean(force[-third:]) / max(statistics.mean(force[:third]), 0.1),
               swing=statistics.pstdev(windows) / max(statistics.mean(windows), 0.1))
    return out


def episode_script(ep):
    """An episode's own numbers, from its script."""
    folder, n = CC.episode_dir(ep)
    text = LV.read_strings(os.path.join(folder, f'levels{n}.dat'))
    lines = [s for s in text if s.startswith(']')]
    shops = sum(s.startswith(']I[') for s in lines)
    levels = {s[13:22].strip() for s in lines if s.startswith(']L')}
    songs = {s[22:24] for s in lines if s.startswith(']L')}
    return dict(levels=len(levels), shops=shops, songs=len(songs), cubes=sum(s.startswith(']?[') for s in lines),
                forks=sum(len(re.findall(r'\d+', s)) > 5 for s in lines if s.startswith(']G[')))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--difficulty', type=int, default=2)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--pacing', default=os.path.join(OUT, 'pacing'))
    a = ap.parse_args()
    names = a.names or ['7']
    episodes = sorted({1, 2, 3, 4, 5} | {int(x.split(':')[0]) for x in names})
    table, missing = {}, []
    for ep in episodes:
        folder, n = CC.episode_dir(ep)
        items = tyrdata.load_items(n, folder) if ep > 5 else tyrdata.load_items(1 if ep < 4 else ep)
        for section, name, level in CC.episode_levels(ep):
            start = f'{ep}:{section}'
            row = from_data(ep, level, items, None, a.difficulty)
            if row is None:
                continue
            path = PC.path(a.pacing, a.difficulty, start)
            if os.path.exists(path):
                row.update(from_flight(json.load(open(path))) or {})
            else:
                missing.append(start)
            table[start] = (name, row)
    base = {s: r for s, (name, r) in table.items() if int(s.split(':')[0]) <= 5 and name not in PC.NOT_MEASURE and 'BONUS' not in name}
    new = {s: r for s, (_, r) in table.items() if s in names or s.split(':')[0] in names}

    def values(rows, k):
        return [r[k] for r in rows.values() if r.get(k) is not None]
    lines = [f'# The new levels in the originals\' numbers, difficulty {a.difficulty}', '',
             f'{len(base)} levels of episodes 1-5, {len(new)} new ones. "place": where the new ones\' median lies among the originals '
             '(0 as the lowest, 100 as the highest); "outside": how many of the new ones lie outside the range of eight in ten of the originals.', '']
    if missing:
        lines += [f'Not flown yet (tools/pacing.py run): {", ".join(missing)}', '']
    ranges, odd = {}, []
    for group, title in GROUPS.items():
        lines += [f'## {title}', '', '| number | originals: median | 8 in 10 | new: median | place | outside (low / high) | |', '|---|---|---|---|---|---|---|']
        for k, (g, what, digits) in WHAT.items():
            b, v = values(base, k), values(new, k)
            if g != group or not b or not v:
                continue
            lo, mid, hi, mine = CC.quantile(b, 0.1), statistics.median(b), CC.quantile(b, 0.9), statistics.median(v)
            ranges[k] = (lo, mid, hi)
            place = 100 * (sum(x < mine for x in b) + 0.5 * sum(x == mine for x in b)) / len(b)
            low, high = sum(x < lo for x in v), sum(x > hi for x in v)
            mark = '**out**' if place < 10 or place > 90 else 'off' if place < 20 or place > 80 else ''
            if mark:
                odd.append((abs(place - 50), what, mid, mine, place, digits))
            lines.append(f'| {what} | {mid:.{digits}f} | {lo:.{digits}f} - {hi:.{digits}f} | {mine:.{digits}f} | {place:.0f} | {low} / {high} | {mark} |')
        lines.append('')
    lines += ['## Where the episode as a whole is not one of them', '']
    lines += [f'- {what}: {mine:.{d}f}, the originals {mid:.{d}f} (place {place:.0f})' for _, what, mid, mine, place, d in sorted(odd, reverse=True)]
    lines += ['', '## Level by level', '', 'What lies outside eight in ten of the originals, the furthest first (how many times their half range past their median).', '']
    for start, row in new.items():
        said = []
        for k, (lo, mid, hi) in ranges.items():
            v = row.get(k)
            if v is None or (not a.all and lo <= v <= hi):
                continue
            half = max((hi - mid) if v > mid else (mid - lo), 0.05 * abs(mid), 1e-6)
            said.append((abs(v - mid) / half, f'{WHAT[k][1]} {v:.{WHAT[k][2]}f} ({mid:.{WHAT[k][2]}f})'))
        said.sort(reverse=True)
        lines.append(f'- **{start} {table[start][0]}**: ' + '; '.join(t for _, t in said[:None if a.all else 14]))
    lines += ['', '## The episodes', '', '| episode | levels | shops | songs | data cube lists | forks |', '|---|---|---|---|---|---|']
    for ep in episodes:
        s = episode_script(ep)
        lines.append(f"| {ep} | {s['levels']} | {s['shops']} | {s['songs']} | {s['cubes']} | {s['forks']} |")
    path = os.path.join(OUT, f'parameters_d{a.difficulty}')
    os.makedirs(OUT, exist_ok=True)
    with open(path + '.md', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    json.dump({s: dict(name=name, **r) for s, (name, r) in table.items()}, open(path + '.json', 'w'), indent=1)
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
