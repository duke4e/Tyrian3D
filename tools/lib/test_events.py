"""Tests of events.py and jsonio.py: the edits come out as the tools' own copies (before 2026-12-03) made them, on
made-up levels. python -m unittest discover -s tools/lib"""
import json
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import events as EV  # noqa: E402
import jsonio  # noqa: E402


def made_up(rng, units=40):
    """Events in units at rising ticks: a spawn, an object and its pieces, sometimes a difficulty skip over the next
    whole units."""
    out, t = [], 0
    pending = []
    for _ in range(units):
        t += rng.choice((0, 0, 1, 5))
        if rng.random() < 0.3:
            n = rng.randint(1, 3)
            pending.append((t, n))
        u = []
        if rng.random() < 0.4:
            k = rng.randint(1, 4)
            u.append(dict(t=t, type=EV.OBJECT, d1=k, d2=0, d3=0, d4=0, d5=0, d6=0))
            u += [dict(t=t, type=rng.choice((6, 15, 7)), d1=rng.randint(1, 9), d2=0, d3=0, d4=0, d5=0, d6=0)
                  for _ in range(k)]
        else:
            u.append(dict(t=t, type=rng.choice((6, 15, 7, 12, 19)), d1=rng.randint(1, 9), d2=0, d3=0, d4=0, d5=0,
                          d6=0))
        out.append(u)
    # skips over whole units
    events = []
    i = 0
    while i < len(out):
        if rng.random() < 0.2:
            n = rng.randint(1, 3)
            run = [e for u in out[i:i + n] for e in u]
            events.append(dict(t=run[0]['t'], type=EV.SKIP, d1=0, d2=len(run), d3=0, d4=0, d5=0, d6=0))
            events += run
            i += n
        else:
            events += out[i]
            i += 1
    return events


# --- The tools' own copies, as they were ----------------------------------------------------------

def old_drop(events, gone):  # tools/gbc/drop.py
    out, where = [], []
    for i, e in enumerate(events):
        where.append(len(out))
        if i in gone:
            continue
        if e['type'] == 201:
            e = dict(e, d1=e['d1'] - len(gone & set(range(i + 1, i + 1 + e['d1']))))
            if e['d1'] <= 0:
                continue
        out.append(e)
    where.append(len(out))
    for i, e in enumerate(events):
        if e['type'] == 66 and i not in gone:
            j = where[i]
            out[j] = dict(out[j], d2=where[min(len(events), i + 1 + e['d2'])] - where[i + 1])
    return [e for e in out if not (e['type'] == 66 and e['d2'] == 0)]


def old_insert(events, new):  # tools/gbc/sockets.py
    out, where = [], []
    new = sorted(new, key=lambda e: e['t'])
    k = 0
    for i, e in enumerate(events):
        while k < len(new) and new[k]['t'] < e['t']:
            out.append(new[k])
            k += 1
        where.append(len(out))
        out.append(e)
    out += new[k:]
    where.append(len(out) - (len(new) - k))
    for i, e in enumerate(events):
        if e['type'] == 66:
            j = where[i]
            out[j] = dict(out[j], d2=where[min(len(events), i + 1 + e['d2'])] - where[i + 1])
    return out


def old_replace(ev, new_of):  # tools/gbc/whole.py
    out, where = [], []
    for i, e in enumerate(ev):
        where.append(len(out))
        out.extend(new_of.get(i, [e]))
    where.append(len(out))
    for i, e in enumerate(ev):
        if e['type'] == 66 and i not in new_of:
            j = where[i]
            out[j] = dict(out[j], d2=where[min(len(ev), i + 1 + e['d2'])] - where[i + 1])
    return out


class Events(unittest.TestCase):
    def test_drop(self):
        for seed in range(300):
            rng = random.Random(seed)
            ev = made_up(rng)
            spawns = [i for i, e in enumerate(ev) if e['type'] in EV.SPAWNS]
            gone = set(rng.sample(spawns, k=min(len(spawns), rng.randint(0, 8))))
            self.assertEqual(EV.drop_where(ev, gone), old_drop(ev, gone), seed)

    def test_insert(self):
        for seed in range(300):
            rng = random.Random(seed)
            ev = made_up(rng)
            # (only where the old way was right: not right after a skip, where it left the new ones out of it)
            starts = {i + 1 for i, e in enumerate(ev) if e['type'] == EV.SKIP}
            ticks = sorted({e['t'] for e in ev})
            new = []
            for t in rng.sample(ticks, k=min(3, len(ticks))):
                nxt = next((i for i, e in enumerate(ev) if e['t'] > t), None)
                if nxt in starts:
                    continue
                new.append(dict(t=t, type=7, d1=99, d2=0, d3=0, d4=0, d5=0, d6=0))
            self.assertEqual(EV.insert_at_ticks(ev, new), old_insert(ev, new), seed)

    def test_replace(self):
        for seed in range(300):
            rng = random.Random(seed)
            ev = made_up(rng)
            plain = [i for i, e in enumerate(ev) if e['type'] in EV.SPAWNS
                     and not any(ev[c]['type'] == EV.OBJECT for c in EV.covers(ev)[i])]
            new_of = {}
            for i in rng.sample(plain, k=min(len(plain), 4)):
                e = ev[i]
                new_of[i] = [dict(e, type=EV.OBJECT, d1=2), dict(e), dict(e, d2=24)]
            self.assertEqual(EV.remap(ev, new_of), old_replace(ev, new_of), seed)

    def test_object_left_empty_goes(self):
        ev = [dict(t=0, type=EV.SKIP, d1=0, d2=3, d3=0, d4=0, d5=0, d6=0),
              dict(t=0, type=EV.OBJECT, d1=2, d2=0, d3=0, d4=0, d5=0, d6=0),
              dict(t=0, type=6, d1=1, d2=0, d3=0, d4=0, d5=0, d6=0),
              dict(t=0, type=6, d1=2, d2=0, d3=0, d4=0, d5=0, d6=0),
              dict(t=5, type=6, d1=3, d2=0, d3=0, d4=0, d5=0, d6=0)]
        self.assertEqual(EV.drop_where(ev, {2, 3}), [ev[4]])

    def test_not_contiguous(self):
        ev = [dict(t=0, type=EV.SKIP, d1=0, d2=1, d3=0, d4=0, d5=0, d6=0),
              dict(t=0, type=6, d1=1, d2=0, d3=0, d4=0, d5=0, d6=0)]
        x = dict(t=0, type=7, d1=1, d2=0, d3=0, d4=0, d5=0, d6=0)
        with self.assertRaises(ValueError):
            EV.remap(ev, {0: [ev[0], x]})


class Json(unittest.TestCase):
    def test_level_round_trip(self):
        level = dict(name='TÉST', maps=[[[1, 2], [3, 4]], [], [[5]]], events=[dict(t=0, type=6, d1=1)], banks=[1, 2],
                     placements=[], boss=dict(a=1))
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, 'l.json')
            jsonio.save_level(path, level)
            self.assertEqual(jsonio.load(path), level)
            with open(path, 'rb') as f:
                raw = f.read()
            self.assertNotIn(b'\r', raw)
            self.assertEqual(json.loads(raw.decode('utf-8')), level)


if __name__ == '__main__':
    unittest.main()
