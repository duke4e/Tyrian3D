"""Spawns taken out of an episode 7 level: every spawn of the PC enemies named, the difficulty skips (event 66) counting
the events left.

SAVARA II's dark red front piece (GBC type 0x12, mapped to the beak of SAVARA's red jet, episode 1's 308) lies over the
grey jet it comes with (type 0x05, the red jet 742-744 that has its own nose): the user's playtest (2026-11-12), "neki
avioni imaju krivi nos". Its overrides are null (tools/gbc/enemy_overrides.json) so that retype.py leaves it out too.

    python tools/gbc/drop.py <level number> <episode>:<enemy>[,...] [--dry]
"""
import argparse
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import events as EV  # noqa: E402
import jsonio  # noqa: E402

LEVELS = os.path.join(HERE, '..', '..', 'data', 'gbc', 'episode7', 'levels')


def drop(events, enemies):
    """The events without those spawns (an event 201 naming one counts one fewer), and how many went."""
    gone = {i for i, e in enumerate(events) if e['type'] in EV.SPAWNS and (e.get('ep'), e['d1']) in enemies}
    return EV.drop_where(events, gone), len(gone)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('level', type=int)
    ap.add_argument('enemies')
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    enemies = {tuple(int(x) for x in s.split(':')) for s in a.enemies.split(',')}
    path = glob.glob(os.path.join(LEVELS, f'{a.level:02d}_*.json'))[0]
    level = jsonio.load(path)
    events, n = drop(level['events'], enemies)
    print(f"{level['name']}: {n} spawns out, events {len(level['events'])} -> {len(events)}")
    if n and not a.dry:
        level['events'] = events
        jsonio.save_level(path, level)


if __name__ == '__main__':
    main()
