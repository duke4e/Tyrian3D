"""LAVA II's rocks one platform each: the GBC puts a rock together from three or more small pieces on one link (types
0f-11 and 18-20, 16-31 pixels wide, a row 9 ticks after the one before), and each piece was made a whole stone platform
of ten PC enemies (tools/gbc/enemy_overrides.json) and 384 a bit of one: two to five platforms over each other for
every rock, the level's sky slots taken and the rocks full of holes (the QA of the level videos, 2026-12-18). Kept is
each rock's first platform, over the middle of them; the others and its bits go, with the events right before them that
are theirs (201, 203). The difficulty skips (66) count the events left.

    python tools/gbc/one_rock.py [--dry]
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
LEVEL = 'LAVA II'
PLATFORM = (3, 115)      # (episode, enemy): a platform's first piece, its top left
BIT = (4, 384)
SPEED = (4, 2)           # (d3, d6: the rocks' that can't be shot down; the other platforms are whole ones of their own)
APART = 12               # ticks: the pieces of one rock come at most this long after one another
FIGHT = 203


def pieces(events):
    """The rocks' pieces: (first event, with its 201 and 203; its spawn; the event after), in the level's order."""
    out, i = [], 0
    while i < len(events):
        e = events[i]
        last = i + e['d1'] if e['type'] == EV.OBJECT else i
        head = events[i + 1] if e['type'] == EV.OBJECT else e
        if head['type'] in EV.SPAWNS and (head.get('ep'), head['d1']) in (PLATFORM, BIT) and \
                head['d6'] == SPEED[1] and head['d3'] == SPEED[0]:
            first = i - 1 if i > 0 and events[i - 1]['type'] == FIGHT and events[i - 1]['t'] == e['t'] else i
            out.append((first, head, last + 1))
        i = last + 1
    return out


def one_rock(events):
    """The events with one platform for each rock, and how many rocks and platforms there were."""
    rocks, open_ = [], {}
    for p in pieces(events):
        rock = open_.get(p[1]['d4'])
        if rock and p[1]['t'] - rock[-1][1]['t'] <= APART:
            rock.append(p)
        else:
            open_[p[1]['d4']] = rock = [p]
            rocks.append(rock)
    gone, count, moved = set(), 0, {}
    for rock in rocks:
        whole = [p for p in rock if (p[1].get('ep'), p[1]['d1']) == PLATFORM]
        if not whole:
            continue
        count += len(whole)
        keep, xs = whole[0], [p[1]['d2'] for p in whole]
        for p in rock:
            if p is not keep:
                gone |= set(range(p[0], p[2]))
        for i in range(keep[0], keep[2]):
            if events[i]['type'] in EV.SPAWNS:
                moved[i] = (min(xs) + max(xs)) // 2 - keep[1]['d2']
    events = [dict(e, d2=e['d2'] + moved[i]) if i in moved else e for i, e in enumerate(events)]
    return EV.drop_where(events, gone), len([r for r in rocks if len(r) > 1]), count


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    for path in sorted(glob.glob(os.path.join(LEVELS, '*.json'))):
        level = jsonio.load(path)
        if level['name'] != LEVEL:
            continue
        events, rocks, platforms = one_rock(level['events'])
        print(f"{LEVEL}: {rocks} rocks of several pieces ({platforms} platforms), events {len(level['events'])} -> {len(events)}")
        if len(events) != len(level['events']) and not a.dry:
            level['events'] = events
            jsonio.save_level(path, level)


if __name__ == '__main__':
    main()
