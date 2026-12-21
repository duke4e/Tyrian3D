#!/usr/bin/env python3
"""The critic of what the new content is made of: its levels' events and its items' data read as the game reads them and
set against the original episodes' (nothing is flown but the weapons' bench).

usage: python tools/critic_code.py levels [6 7 camanis2 ...]     the levels' code: faults, and what differs from the originals
       python tools/critic_code.py items                         the new guns and sidekicks against the original ones
       python tools/critic_code.py bench [--jobs 4] [--tree build/dev]   what each gun really deals, in the game
       common: [--out export/critic/code]

levels: faults (an enemy whose sprite sheet the level hasn't loaded, one with no sprite, a jump to nowhere, a move for a
link no enemy has, a skip past the last event, a level with no end, events out of order, enemies made where they are
never seen), then the level's make-up beside the originals': how thick its enemies come, how many kinds, how many fire,
how many events move them, the longest stretch of its clock with none made on Easy.

items: a gun's damage a second at each of its 11 powers (its shots, their damage, the chain each sets off, its repeat),
against the original guns' range at that power; a power that is weaker than the one before; what it draws from the
generator; its price.

bench: the same guns over the same enemies (BENCH) with the best generator: the damage that lands a second.
"""
import argparse
import collections
import concurrent.futures
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'content')]
import tyrdata  # noqa: E402
import tyrevents as TE  # noqa: E402
import levels as LV  # noqa: E402

ROOT = os.path.dirname(HERE)
CONTENT = os.path.join(ROOT, 'assets', 'content')
TICKS = 1 / 0.02875
SPAWNS = (6, 7, 10, 12, 15, 17, 18, 23, 32, 56)
RANDOM = (49, 50, 51, 52)
MOVES = {19: 'moves', 20: 'moves', 27: 'moves', 55: 'moves', 31: 'fire', 25: 'armor', 33: 'drops', 24: 'animate'}
BENCH = ('1:31', 1500)
FRONT_ORIGINAL = [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 17, 18, 19, 23, 25, 27, 28, 30, 31, 32, 33, 34, 35, 39, 40, 41, 42, 43]
REAR_ORIGINAL = [10, 13, 15, 16, 20, 21, 22, 24, 26, 29]


# ---- the levels -----------------------------------------------------------------------------------------------------

def episode_dir(ep):
    if ep in (6, 7):
        return os.path.join(CONTENT, f'episode{ep}'), ep
    if isinstance(ep, str):
        folder = os.path.join(ROOT, 'data', 'custom', ep)
        n = next(n for n in range(1, 10) if os.path.exists(os.path.join(folder, f'tyrian{n}.lvl')))
        return folder, n
    return tyrdata.DATA, ep


def episode_levels(ep):
    """[(section, name, its Level)] with the level file entry its script loads (the easiest difficulty's)."""
    folder, n = episode_dir(ep)
    data, count, pos = tyrdata.lvl_positions(os.path.join(folder, f'tyrian{n}.lvl'))
    section, seen, out = 0, set(), []
    timed = False
    for s in LV.read_strings(os.path.join(folder, f'levels{n}.dat')):
        if s.startswith('*'):
            section += 1
            timed = 'timed battle' in s.lower()
        elif s.startswith(']L') and section not in seen and not timed:
            seen.add(section)
            out.append((section, s[13:22].strip(), TE.Level(data, pos[(int(s[25:27]) - 1) * 2])))
    return out


def on_easy(events):
    """The events as Easy runs them: those of the skips (66) above it left out."""
    out, skip = [], 0
    for e in events:
        if skip:
            skip -= 1
            continue
        if e['type'] == 66 and e['d1'] >= 1:
            skip = e['d2']
            continue
        out.append(e)
    return out


def spawned(e):
    """The enemies an event makes."""
    return [e['d1'] + k for k in range(4)] if e['type'] == 12 else [e['d1']]


def study(ep, level, enemies, weapons=None):
    """(faults, make-up) of a level."""
    ev, faults = level.events, []
    if any(b['t'] < a['t'] for a, b in zip(ev, ev[1:])):
        faults.append('events out of order')
    last = ev[-1]['t'] if ev else 0
    types = collections.Counter(e['type'] for e in ev)
    if not types[11] and not types[36]:
        faults.append('no event ends it (11, 36)')
    # the sheets as they are loaded, the links as they are made
    sheets, links, no_sheet, blank = set(), {0}, collections.Counter(), collections.Counter()
    all_links = {e['d4'] for e in ev if e['type'] in SPAWNS + RANDOM} | {e['d2'] for e in ev if e['type'] == 39} | {0, 99, 254, 255}
    dead, far = [], []
    for k, e in enumerate(ev):
        t = e['type']
        if t == 5:
            sheets = {e[f] for f in ('d1', 'd2', 'd3', 'd4') if e[f] > 0}
        elif t == 210:
            sheets |= {e[f] for f in ('d1', 'd2', 'd3', 'd4') if e[f] > 0}
        elif t in SPAWNS:
            for n in spawned(e):
                d = enemies.get(n)
                if d is None or (d['egraphic'][0] == 0 and d['armor'] == 0 and d['value'] == 0):
                    blank[n] += 1
                    continue
                if d['shapebank'] not in sheets and d['shapebank'] not in (0, 21, 26):
                    no_sheet[(n, TE.bank_name(d['shapebank']))] += 1
            if e['d2'] not in (-99, -200) and not -60 <= e['d2'] <= 330:
                far.append((e['t'], e['d1'], e['d2']))
        elif t in (19, 20, 27, 31, 33, 55) and e['d3'] in (0,) and e['d4'] not in all_links:
            dead.append((e['t'], t, e['d4']))
        elif t in (54, 38, 70) and e['d1'] != -1 and (e['d1'] & 0xffff) > last:
            faults.append(f"event {t} at {e['t']} jumps to {e['d1'] & 0xffff}, past the last event ({last})")
        elif t == 66 and k + e['d2'] >= len(ev):
            faults.append(f"skip at {e['t']} counts {e['d2']} events, past the last")
    deadly = collections.Counter()
    for i, e in enumerate(ev):
        if e['type'] not in SPAWNS or weapons is None:
            continue
        own = next((f for f in ev[max(0, i - 8):i][::-1] if f['type'] == 203 and f['t'] == e['t']), None)
        for n in spawned(e):
            d = enemies.get(n)
            for t, f in zip(d['tur'], d['freq']) if d else ():
                # (an enemy's shot takes its attack as it is: a chain's or a passing one's, 100 up, kills at a hit)
                if 0 < t < 251 and f > 0 and own is None and any(a >= 100 for a in weapons[t]['attack'][:max(1, min(8, weapons[t]['max']))]):
                    deadly[(n, t)] += 1
    if deadly:
        faults.append('shots that kill at a hit: ' + ', '.join(f'enemy {n} (weapon {t}) x{c}' for (n, t), c in deadly.most_common(4)))
    if no_sheet:
        faults.append('sheet not loaded: ' + ', '.join(f'enemy {n} ({b}) x{c}' for (n, b), c in no_sheet.most_common(6)))
    if blank:
        faults.append('enemies with no record: ' + ', '.join(f'{n} x{c}' for n, c in blank.most_common(6)))
    if dead:
        faults.append(f'{len(dead)} events for links no enemy has: ' + ', '.join(f'{t} at {at} link {l}' for at, t, l in dead[:5]))
    if far:
        faults.append(f'{len(far)} enemies made far off the sides: ' + ', '.join(f'{n} at x {x} ({t})' for t, n, x in far[:5]))
    # the make-up, as Easy has it
    easy = on_easy(ev)
    boss = min([e['t'] for e in ev if e['type'] == 79 and e['d1'] > 0] or [last])
    before = [e for e in easy if e['t'] <= boss]
    made = [e for e in before if e['type'] in SPAWNS]
    foes, fires, armors, kinds = 0, 0, [], set()
    for i, e in enumerate(before):
        if e['type'] not in SPAWNS:
            continue
        own = next((f for f in before[max(0, i - 8):i][::-1] if f['type'] == 203 and f['t'] == e['t']), None)
        for n in spawned(e):
            d = enemies.get(n)
            if d is None or d['armor'] == 0:
                continue
            foes += 1
            kinds.add(tuple(d['egraphic'][:1]) + (d['shapebank'],))
            armors.append(own['d1'] if own and own['d1'] > 0 else d['armor'])
            fires += (own['d3'] > 0) if own and own['d3'] >= 0 else any(a and f for a, f in zip(d['tur'], d['freq']))
    at = sorted({e['t'] for e in made} | {0, boss})
    gap = max(((b - a, a) for a, b in zip(at, at[1:])), default=(0, 0))
    per = max(boss, 1) / 1000
    dropped = sum(1 for e in ev if e['type'] in SPAWNS and e['t'] <= boss) - len(made)
    moves = sum(1 for e in before if e['type'] in (19, 20, 27, 55))
    make = dict(clock=boss, foes=foes / per, kinds=len(kinds), fires=100 * fires / max(foes, 1),
                armor=statistics.median(armors) if armors else 0, moves=moves / per, easy=100 * dropped / max(len(made) + dropped, 1),
                gap=gap[0], gap_at=gap[1], drops=(types[33] + types[45]) / per)
    return faults, make


MAKE = [('clock', 'clock to boss', 0), ('foes', 'enemies/1000', 1), ('kinds', 'kinds', 0), ('fires', 'fire %', 0),
        ('armor', 'armour', 0), ('moves', 'moves/1000', 1), ('drops', 'drops/1000', 1), ('easy', 'left out on Easy %', 0),
        ('gap', 'longest gap', 0)]


def quantile(values, q):
    v = sorted(values)
    at = q * (len(v) - 1)
    return v[int(at)] + (v[min(int(at) + 1, len(v) - 1)] - v[int(at)]) * (at - int(at))


def levels(a, say):
    items = {ep: tyrdata.load_items(ep) for ep in (1, 4, 5)}
    base = []
    base_faults = collections.Counter()
    for ep in (1, 2, 3, 4, 5):
        for _, name, level in episode_levels(ep):
            data = items[1 if ep < 4 else ep]
            faults, make = study(ep, level, data['enemies'], data['weapons'])
            for f in faults:
                base_faults[re.split(r'[:0-9]', f)[0].strip()] += 1
            if make['foes'] > 0 and 'BONUS' not in name:
                base.append(make)
    mid = {k: statistics.median(m[k] for m in base) for k, _, _ in MAKE}
    low = {k: quantile([m[k] for m in base], 0.1) for k, _, _ in MAKE}
    high = {k: quantile([m[k] for m in base], 0.9) for k, _, _ in MAKE}
    say("# The new levels' code against the originals'\n")
    say(f'The same faults in the originals themselves (their data has some): {dict(base_faults)}\n')
    say('| level | ' + ' | '.join(t for _, t, _ in MAKE) + ' |')
    say('|---' * (len(MAKE) + 1) + '|')
    for what, row in (("originals' median", mid), ('lowest tenth', low), ('highest tenth', high)):
        say(f'| {what} | ' + ' | '.join(f'{row[k]:.{n}f}' for k, _, n in MAKE) + ' |')
    found = []
    for ep in a.names or [6, 7, 'camanis2']:
        folder, n = episode_dir(ep)
        data = tyrdata.load_items(n, folder) if n >= 4 else tyrdata.load_items(n)
        enemies = data['enemies']
        for section, name, level in episode_levels(ep):
            faults, m = study(ep, level, enemies, data['weapons'])
            say(f'| {ep}:{section} {name} | ' + ' | '.join(
                ('**%s**' if m[k] < low[k] or m[k] > high[k] else '%s') % f'{m[k]:.{d}f}' for k, _, d in MAKE) + ' |')
            if m['gap'] > high['gap']:
                faults.append(f"nothing made for {m['gap']} clocks from {m['gap_at']} on Easy")
            if m['foes'] < low['foes']:
                faults.append(f"thin: {m['foes']:.0f} enemies a 1000 clocks, the originals {mid['foes']:.0f}")
            if m['kinds'] < low['kinds']:
                faults.append(f"few kinds of enemy: {m['kinds']}, the originals {mid['kinds']:.0f}")
            if m['fires'] < low['fires']:
                faults.append(f"few fire: {m['fires']:.0f}%, the originals {mid['fires']:.0f}%")
            if faults:
                found.append((f'{ep}:{section} {name}', faults))
    say('\n## Findings\n')
    for name, faults in found:
        say(f'- **{name}**: ' + '; '.join(faults))


# ---- the items ------------------------------------------------------------------------------------------------------

def new_items():
    """items.cfg over the original data (src/content.c): (weapons, ports, options)."""
    d = tyrdata.load_items(1)
    weapons, ports, options = dict(d['weapons']), list(d['ports']), list(d['options'])
    fresh = dict(port=[], sidekick=[])
    for line in open(os.path.join(CONTENT, 'items.cfg'), encoding='utf-8'):
        line = line.split('#', 1)[0].strip()
        t = re.findall(r'(\w+)=("[^"]*"|\S+)', line)
        head = line.split()[:2]
        if len(head) < 2:
            continue
        kind, n, kv = head[0], int(head[1]), {k: v.strip('"') for k, v in t}
        nums = {k: [int(x) for x in v.split(',')] for k, v in kv.items() if re.fullmatch(r'-?\d+(,-?\d+)*', v)}
        if kind == 'weapon':
            w = dict(weapons[int(kv['copy'])]) if 'copy' in kv else dict(weapons[0])
            for k, v in nums.items():
                key = 'del_' if k == 'del' else k
                w[key] = (v + [0] * 8)[:8] if key in ('attack', 'del_', 'sx', 'sy', 'bx', 'by', 'sg') else v[0]
            weapons[n] = w
        elif kind == 'port':
            ports[n] = dict(name=kv['name'], op=[nums['op1'], nums['op2']], cost=nums['cost'][0], poweruse=nums['poweruse'][0])
            fresh['port'].append(n)
        elif kind == 'sidekick':
            o = dict(options[int(kv['copy'])])
            o.update(name=kv['name'], wpnum=nums['wpnum'][0], wport=nums['wport'][0], cost=nums['cost'][0])
            options[n] = o
            fresh['sidekick'].append(n)
    return weapons, ports, options, fresh


def shot_damage(weapons, attack, depth=0):
    """What one shot can deal: its own, or its chain's (attack 100-249: weapon attack - 100, a volley where it hits)."""
    if attack >= 250:
        return 3 * (attack - 250)  # (goes on through: about three hits as it passes one enemy)
    if attack == 99:
        return 0
    if attack < 100:
        return attack
    if depth > 3:
        return 0
    w = weapons[attack - 100]
    n = max(1, w['max'])
    volley = sum(shot_damage(weapons, w['attack'][k % n], depth + 1) for k in range(min(w['multi'], 8)))
    # (a burst's shots fly every way from the enemy hit: about half find it or another)
    return volley if w['multi'] <= 1 else volley / 2


def dps(weapons, wid):
    w = weapons[wid]
    n = max(1, min(8, w['max']))
    mean = statistics.mean(shot_damage(weapons, w['attack'][k]) for k in range(n))
    return mean * w['multi'] / (w['shotrepeat'] + 1) * TICKS


def items(a, say):
    weapons, ports, options, fresh = new_items()
    say("# The new guns' and sidekicks' data against the originals'\n")
    rows = {}
    for kind, old in (('front', FRONT_ORIGINAL), ('rear', REAR_ORIGINAL)):
        new = [n for n in fresh['port'] if (n in (52, 53)) == (kind == 'rear')]
        table = {n: [dps(weapons, w) for w in ports[n]['op'][0]] for n in old + new}
        rows.update(table)
        say(f'\n## {kind} guns: damage a second by power\n')
        say('| gun | ' + ' | '.join(str(k) for k in range(1, 12)) + ' | power/s at 1, 11 | cost |')
        say('|---' * 14 + '|')
        for what, q in (('originals, lowest fifth', 0.2), ('median', 0.5), ('highest fifth', 0.8)):
            say(f'| {what} | ' + ' | '.join(f'{quantile([table[n][k] for n in old], q):.0f}' for k in range(11)) + ' | | |')
        for n in new:
            p = ports[n]
            draw = [p['poweruse'] / (weapons[p['op'][0][k]]['shotrepeat'] + 1) * TICKS for k in (0, 10)]
            say(f"| **{n} {p['name'].strip()}** | " + ' | '.join(f'{v:.0f}' for v in table[n]) + f" | {draw[0]:.0f}, {draw[1]:.0f} | {p['cost']} |")
        say('\nFindings:')
        for n in new:
            name, t, said = ports[n]['name'].strip(), table[n], []
            for k in range(1, 11):
                if t[k] < t[k - 1] * 0.97:
                    said.append(f'power {k + 1} is weaker than {k} ({t[k]:.0f} against {t[k - 1]:.0f})')
            same = [k + 1 for k in range(1, 11) if abs(t[k] - t[k - 1]) < 0.03 * max(t[k], 1) and
                    weapons[ports[n]['op'][0][k]] == weapons[ports[n]['op'][0][k - 1]]]
            if same:
                said.append(f'powers {same} are the one before again, for the price of an upgrade')
            for k, what in ((0, 'at power 1'), (10, 'at power 11')):
                lo, hi = (quantile([table[m][k] for m in old], q) for q in (0.2, 0.8))
                if t[k] < lo * 0.8 or t[k] > hi * 1.25:
                    said.append(f"{'weak' if t[k] < lo else 'strong'} {what}: {t[k]:.0f}, the originals {lo:.0f}-{hi:.0f}")
            say(f"- {n} {name}: " + ('; '.join(said) or 'in line'))
        drops = [f"{ports[n]['name'].strip()}" for n in old if any(table[n][k] < table[n][k - 1] * 0.97 for k in range(1, 11))]
        say(f'- (originals with a power weaker than the one before: {", ".join(drops) or "none"})')
    say('\n## sidekicks\n')
    old = [i for i in range(1, 33) if options[i]['wport'] and options[i]['cost'] > 0 and options[i]['ammo'] == 0]
    rate = {i: dps(weapons, options[i]['wpnum']) for i in old + fresh['sidekick']}
    say('| sidekick | damage/s | cost | cost per damage/s |')
    say('|---|---|---|---|')
    for i in old + fresh['sidekick']:
        name = options[i]['name'].strip()
        say(f"| {'**%s**' % name if i in fresh['sidekick'] else name} | {rate[i]:.0f} | {options[i]['cost']} | "
            f"{options[i]['cost'] / max(rate[i], 0.1):.0f} |")


def bench(a, say):
    import tempfile
    import shutil
    import shot
    weapons, ports, options, fresh = new_items()
    rear = REAR_ORIGINAL + [52, 53]
    guns = [n for n in FRONT_ORIGINAL + REAR_ORIGINAL + fresh['port'] if n in fresh['port'] or not a.new]
    jobs = [(n, p) for n in guns for p in (1, 6, 11)]

    def one(job):
        n, power = job
        folder = tempfile.mkdtemp(prefix='bench_')
        try:
            log = shot.game_run(a.tree, dict(TYR3D_START=BENCH[0], TYR3D_AUTOPILOT='1', TYR3D_GODMODE='1', TYR3D_LOG_BALANCE='1',
                                TYR3D_2D='1', TYR3D_DIFFICULTY='4', TYR3D_TURBO='40', TYR3D_WEAPONS=f'0,{n},{power}' if n in rear else f'{n},0,{power}', TYR3D_GENERATOR='6',
                                TYR3D_SPECIAL='0', TYR3D_WINDOW_SIZE='320x200', TYR3D_EXIT_AFTER=str(BENCH[1])), folder, 40)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        return job, sum(int(v) for v in re.findall(r'balance: dealt (\d+)', log)) / (BENCH[1] / TICKS)
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as pool:
        got = dict(pool.map(one, jobs))
    say(f'# What each gun alone deals a second over {BENCH[0]}, power 1, 6 and 11\n')
    for what, chosen in (('front', [n for n in guns if n not in rear]), ('rear', [n for n in guns if n in rear])):
        say(f'\n| {what} gun | 1 | 6 | 11 |\n|---|---|---|---|')
        for n in sorted(chosen, key=lambda n: got[(n, 11)]):
            name = ports[n]['name'].strip()
            say(f"| {'**%s**' % name if n in fresh['port'] else name} ({n}) | " + ' | '.join(f'{got[(n, p)]:.1f}' for p in (1, 6, 11)) + ' |')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=('levels', 'items', 'bench'))
    ap.add_argument('names', nargs='*', type=lambda s: int(s) if s.isdigit() else s)
    ap.add_argument('--new', action='store_true', help='bench: the new guns only')
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--tree', default='build/dev')
    ap.add_argument('--out', default=os.path.join(ROOT, 'export', 'critic', 'code'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, a.what + '.md'), 'w', encoding='utf-8') as f:
        def say(text):
            print(text)
            f.write(text + '\n')
        dict(levels=levels, items=items, bench=bench)[a.what](a, say)


if __name__ == '__main__':
    main()
