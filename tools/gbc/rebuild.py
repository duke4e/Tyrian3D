"""Episode 7's levels made again from the GBC ROM without losing the work done on them since (the project review,
2026-12-03: making a level again wiped every fix and hand edit on it).

Each level has two files:
- data/gbc/episode7/base/NN_LXX.json, the generated level: tools/gbc/episode.py make_level from its spec (episode.py
  LEVELS, enemy_overrides.json, new_enemies.json), its layer 1 laid by its spec's remake (dictionary.py apply: the
  map 1:1 and its clock stretched to it) and its upper layers from their pieces (dictionary.py upper_apply);
- data/gbc/episode7/levels/NN_LXX.json, the level the game is built from: the base and everything done on it since,
  by the fix tools (whole.py, sockets.py, rocks.py, fill_upper.py, edges.py, drop.py, retype.py, reboss.py) and by hand.

What was done on a level is the difference of the two (`rebuild.py diff NN`). Making a level again writes its new base
and carries that difference over to it: a three-way merge (git merge-file) of the level, the old base and the new one,
a line each map row and event (tools/lib/jsonio.py), so only what both the generator and the work touched conflicts.

    python tools/gbc/rebuild.py base [--levels 23,3] [--jobs 3]   write the bases as the sources make them now
    python tools/gbc/rebuild.py again [--levels ...] [--jobs 3]  make the levels again, the work on them kept
    python tools/gbc/rebuild.py check [--levels ...] [--jobs 3]  the bases as the sources make them? (nothing written)
    python tools/gbc/rebuild.py diff <gbc level>                 what was done on a level since its base

Needs what episode.py needs (data/gbc/levels from tools/gbc/extract.py, the game data, numpy, PIL), and git. Each level
takes some minutes (the map's synthesis): --jobs runs that many at once.
"""
import argparse
import contextlib
import io
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lib'))
import jsonio  # noqa: E402

EP7 = os.path.join(ROOT, 'data', 'gbc', 'episode7')
BASE = os.path.join(EP7, 'base')
LEVELS = os.path.join(EP7, 'levels')


def slugs():
    """{gbc level: slug} in the episode's order."""
    import episode as E
    return {spec['gbc']: f"{i:02d}_L{spec['gbc']:02d}" for i, spec in enumerate(E.LEVELS, 1)}


def generate(n):
    """A level's base as the sources make it now, and what the generator said."""
    import dictionary as D
    import episode as E
    spec = E.spec_of(n)
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            level, _ = E.make_level(spec)
            # (its map 1:1 where its spec has a remake or the dictionary its blocks: the levels laid so, 'aligned')
            if spec.get('remake') or str(n) in D.picks():
                level = D.apply(n, level=level)
            if spec.get('upper_pieces'):
                level = D.upper_apply(n, level=level)
    except (Exception, SystemExit) as e:
        return n, None, said.getvalue() + f'\nfailed: {e!r}\n'
    return n, level, said.getvalue()


def made(ns, jobs):
    """Each level's base, as they are done."""
    if jobs <= 1:
        for n in ns:
            yield generate(n)
        return
    with ProcessPoolExecutor(jobs) as ex:
        yield from ex.map(generate, ns)


def merge(level_path, old_base_text, new_base_text):
    """The level with what changed from the old base to the new carried over (git merge-file); the conflicts."""
    with tempfile.TemporaryDirectory() as d:
        old, new = os.path.join(d, 'old.json'), os.path.join(d, 'new.json')
        with open(old, 'w', encoding='utf-8', newline='\n') as f:
            f.write(old_base_text)
        with open(new, 'w', encoding='utf-8', newline='\n') as f:
            f.write(new_base_text)
        r = subprocess.run(['git', 'merge-file', '-L', 'level', '-L', 'old base', '-L', 'new base', level_path, old,
                            new], capture_output=True, text=True)
        if r.returncode < 0 or r.returncode > 127:
            raise SystemExit(f'git merge-file: {r.stderr}')
        return r.returncode  # (git merge-file: the number of conflicts, the file written with their markers)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('what', choices=('base', 'again', 'check', 'diff'))
    ap.add_argument('level', nargs='?', type=int, help='diff: the GBC level number')
    ap.add_argument('--levels', help='GBC level numbers (default: all)')
    ap.add_argument('--jobs', type=int, default=1)
    a = ap.parse_args()
    names = slugs()
    if a.what == 'diff':
        if a.level not in names:
            raise SystemExit(f'no GBC level {a.level}: {sorted(names)}')
        s = names[a.level]
        return subprocess.run(['git', 'diff', '--no-index', '--', os.path.join(BASE, s + '.json'),
                               os.path.join(LEVELS, s + '.json')]).returncode
    ns = list(names) if not a.levels else [int(x) for x in a.levels.split(',')]
    os.makedirs(BASE, exist_ok=True)
    bad = 0
    for n, level, said in made(ns, a.jobs):
        s = names[n]
        if level is None:
            bad += 1
            print(f"L{n:02d}: not made: {said.strip().splitlines()[-1]}", flush=True)
            continue
        text = jsonio.level_text(level)
        base_path = os.path.join(BASE, s + '.json')
        old_text = open(base_path, encoding='utf-8').read() if os.path.exists(base_path) else None
        if a.what == 'check':
            same = old_text == text
            bad += not same
            print(f"L{n:02d} {level['name']}: {'as its base' if same else 'NOT as its base'}", flush=True)
            continue
        if a.what == 'again':
            if old_text is None:
                raise SystemExit(f'{base_path}: no base to carry the work over from (rebuild.py base first)')
            conflicts = merge(os.path.join(LEVELS, s + '.json'), old_text, text)
            if conflicts:
                bad += 1
                print(f"L{n:02d} {level['name']}: {conflicts} conflicts, marked in levels/{s}.json", flush=True)
            else:
                jsonio.load(os.path.join(LEVELS, s + '.json'))  # (still JSON)
                print(f"L{n:02d} {level['name']}: made again, the work kept", flush=True)
        jsonio.save_level(base_path, level)
        if a.what == 'base':
            print(f"L{n:02d} {level['name']}: base written", flush=True)
        with open(os.path.join(BASE, s + '.txt'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(said)  # (what the generator said: its choices and counts, kept beside the base)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
