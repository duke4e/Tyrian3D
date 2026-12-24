"""A level's events edited with the counts that span them kept right: the one place the tools that add, drop or replace
events in a level (episode 7's tools/gbc fixes, the build's anchors) count them. Until 2026-12-03 seven tools each
had their own copy of it, and they had drifted apart (the project review).

Two events count the ones after them:
- 66, a difficulty skip: on lower difficulties the next d2 events are skipped;
- 201, an object (episode 7's): the next d1 spawns are one enemy's pieces, which die together.

An edit is said as what each old event becomes: `remap(events, {i: [new events]})`, [] dropping event i, [e, x]
adding x after it (or [x, e] before it). The new events take the old one's place in every count that covered it; a
count whose own event is kept counts what its old events became, an object left with no pieces goes, and so does a
skip left with nothing to skip. Counts left non-contiguous (something added between a skip and the events it covers
that is not theirs) are an error, not a guess.

    from events import remap, insert_at_ticks, drop_where, SPAWNS
"""

SKIP = 66        # difficulty skip: d2 events
OBJECT = 201     # episode 7's object: d1 spawns, one enemy
LOOK = 202
FIGHT = 203
ANCHOR = 211     # episode 7's ground anchor: d1 events
BODY = 212
FIRE = 213       # a level's fire (6 and 7): d1 each how manieth unarmed enemy, d2 clock apart, d3 percent of the pace, d6 the least ticks between shots (7), d4 what they do (7)
LAUNCH = 214     # what link d4's enemies launch (episode 7): enemy d1 every d3 ticks

# The events that make an enemy (d1 the enemy): JE_eventSystem's spawns (tools/content/tyrevents.py SPAWN_OFFSET,
# without the random spawns 49-52, which episode 7 doesn't use) and 12, the 4-piece enemy.
SPAWNS = frozenset({6, 7, 10, 12, 15, 17, 18, 23, 32, 56})


def _span(e):
    """How many events after e it counts (0: none)."""
    if e['type'] == SKIP:
        return e['d2']
    if e['type'] == OBJECT:
        return e['d1']
    return 0


def covers(events):
    """For each event, the indices of the skips and objects that count it (an object's pieces, a skip's run)."""
    out = [[] for _ in events]
    for i, e in enumerate(events):
        for j in range(i + 1, min(len(events), i + 1 + _span(e))):
            out[j].append(i)
    return out


def skipped(events):
    """The indices of the events some difficulty skip covers."""
    return {j for i, e in enumerate(events) if e['type'] == SKIP
            for j in range(i + 1, min(len(events), i + 1 + e['d2']))}


def remap(events, new_of, loose=()):
    """The events with each old event i replaced by new_of[i] (a list; [] drops it; events not named stay), every
    skip's and object's count made what its old events are now. loose: new events (by id) that only skips count, no
    object (an enemy of their own). The input is not changed."""
    cov = covers(events)
    loose = set(loose)
    out, origin = [], []          # origin: the old index each new event stands for
    for i, e in enumerate(events):
        for x in new_of.get(i, [e]):
            out.append(x)
            origin.append(i)
    gone = set()                  # (new positions of counting events dropped: no pieces, or nothing to skip)
    while True:
        count = {}
        for k, x in enumerate(out):
            if k in gone:
                continue
            for c in cov[origin[k]]:
                if id(x) in loose and events[c]['type'] == OBJECT:
                    continue
                count[c] = count.get(c, 0) + 1
        more = {k for k, x in enumerate(out) if k not in gone and x is events[origin[k]] and _span(x) > 0
                and count.get(origin[k], 0) == 0}
        if not more:
            break
        gone |= more
    result, at = [], {}
    for k, x in enumerate(out):
        if k in gone:
            continue
        i = origin[k]
        if x is events[i] and _span(x) > 0:
            n = count[i]
            x = dict(x, d2=n) if x['type'] == SKIP else dict(x, d1=n)
            at[i] = len(result)
        result.append(x)
    # (each count's events right after it, none between)
    kept_origin = [origin[k] for k in range(len(out)) if k not in gone]
    for i, pos in at.items():
        n = _span(result[pos])
        run = range(pos + 1, pos + 1 + n)
        if run.stop > len(result) or any(i not in cov[kept_origin[p]] or (id(result[p]) in loose and
                                                                           result[pos]['type'] == OBJECT) for p in run):
            raise ValueError(f"event {i} ({events[i]['type']} at t {events[i]['t']}): its {n} events not right "
                             f"after it")
    return result


def drop_where(events, gone):
    """The events without those at the indices `gone`."""
    return remap(events, {i: [] for i in gone})


def insert_at_ticks(events, new):
    """The events with the new ones each after the old ones of its tick (t, or the last before it): each an enemy of
    its own, in the difficulty skips that cover the old event it comes after."""
    new = sorted(new, key=lambda e: e['t'])
    new_of, k = {}, 0
    for i, e in enumerate(events):
        here = []
        while k < len(new) and new[k]['t'] < e['t']:
            here.append(new[k])
            k += 1
        if here and i == 0:
            new_of[0] = here + [e]
        elif here:
            new_of[i - 1] = new_of.get(i - 1, [events[i - 1]]) + here
    # (those after the last event in no skip, as the tools had them)
    return remap(events, new_of, loose=map(id, new)) + new[k:]
