#!/usr/bin/env python3
"""Episode 7's warnings: the game's messages and their voices ("Large mass detected ahead!", "Enemy approaching from
behind.") where the original episodes give them.

usage: python tools/gbc/messages.py [<episode:section> ...] [--dry] [--samples export/critic/pacing]

Not used since 2026-12-24: episode 7 is to be as the GBC game ("sto vjernija gbc igri"), which has none.

The GBC game has no such messages, so its levels came without any; the originals' levels have one or more (tools/
parameters.py, 2026-12-22: 'messages and voices', the median 1, episode 7's 0): 27 of their 41 levels with a boss say so
50 to 400 clocks before it. Here, as they do it (event 16):
- 2, a boss: BOSS clocks before its bar first shows in a flight (tools/pacing.py run, Normal), or, without one, before
  its song or the fight's loop;
- 8, danger: before the last surge (tools/content/fill.py --surge: placements marked "surge");
- 1, from behind: BEHIND clocks before the first run of enemies made at the bottom;
- 9, a bonus level: as it starts.
Three a level at most, as the originals have 0 to 3; no two within APART clocks (the boss's first, then the surge's). Run again after the level's enemies change: the level's
messages are all made anew. Then tools/content/gbc/build.py.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'content'), os.path.join(ROOT, 'tools', 'lib')]
import critic_code as CC  # noqa: E402
import events as EV  # noqa: E402
import jsonio  # noqa: E402
import pacing  # noqa: E402

LEVELS = os.path.join(ROOT, 'data', 'gbc', 'episode7', 'levels')
MESSAGE, BOSS_BAR, BOSS_SONG, HOLD = 16, 79, 204, 53
BOSS, BEHIND, SURGE, APART = 100, 40, 60, 260
EARLY = 300         # a boss's bar before that clock is not the end's
FROM_BEHIND = (17, 18, 23, 32, 56)
NAMES = {1: 'from behind', 2: 'boss', 8: 'danger', 9: 'bonus level'}


def boss_clock(events, samples):
    """The clock the boss comes at, None without one."""
    bars = [s[1] for s in samples if s[6]]
    if bars and bars[0] > EARLY:
        return bars[0]
    if bars:  # (JUNGLE II's worm shows its bar now and then from the start on: where it comes to stay)
        return next(c for c in bars if c > samples[-1][1] * 2 / 3)
    said = [e['t'] for e in events if (e['type'] == BOSS_SONG or e['type'] == BOSS_BAR) and e['d1'] > 0]
    return min(said) if said else None


def messages(name, events, level, samples):
    """[(clock, message)] of a level."""
    if 'BONUS' in name:
        return [(60, 9)]
    wanted, boss = [], boss_clock(events, samples)
    # (an original's boss brings its own warning)
    mine = {(e['t'], e['d1']) for e in level['events'] if e['type'] == MESSAGE}
    placed = {(e['t'], e['d1']) for e in events if e['type'] == MESSAGE} - mine
    if boss is not None and boss > BOSS and all(m != 2 and abs(t - boss) > APART for t, m in placed):
        wanted.append((boss - BOSS, 2))
    surges = [p['start'] - SURGE for p in level['placements'] if p.get('surge')]
    first = [min(t for t in surges if u - t < 200) for u in surges]  # (its first wave's clock, of each one's four)
    wanted += [(t, 8) for t in sorted({t for t in first if boss is None or t <= boss - BOSS - APART})[-1:]]
    behind, last, runs = sorted(e['t'] for e in events if e['type'] in FROM_BEHIND), -10000, []
    for t in behind:
        if t - last > 1200:
            runs.append(t)
        last = t
    wanted += [(max(30, t - BEHIND), 1) for t in runs[:1] if sum(t <= u < t + 400 for u in behind) >= 2]
    out = []
    for t, m in wanted:
        if t > 0 and (boss is None or t <= boss) and all(abs(t - u) >= APART for u, _ in out + sorted(placed)):
            out.append((t, m))
    return sorted(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*')
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--samples', default=os.path.join(ROOT, 'export', 'critic', 'pacing'))
    a = ap.parse_args()
    files = sorted(os.listdir(LEVELS))
    for section, name, built in CC.episode_levels(7):
        start = f'7:{section}'
        if a.names and start not in a.names:
            continue
        path = os.path.join(LEVELS, files[(section - 2) // 2])
        level = jsonio.load(path)
        if level['name'] != name:
            sys.exit(f'{start}: {name} is not {path}')
        flown = pacing.path(a.samples, 2, start)
        samples = json.load(open(flown))['samples'] if os.path.exists(flown) else []
        new = messages(name, built.events, level, samples)
        kept = EV.drop_where(level['events'], {i for i, e in enumerate(level['events']) if e['type'] == MESSAGE})
        level['events'] = EV.insert_at_ticks(kept, [dict(t=t, type=MESSAGE, d1=m, d2=0, d3=0, d5=0, d6=0, d4=0) for t, m in new])
        print(f'{start} {name}: ' + (', '.join(f'{NAMES[m]} at {t}' for t, m in new) or 'none'))
        if not a.dry:
            jsonio.save_level(path, level)


if __name__ == '__main__':
    main()
