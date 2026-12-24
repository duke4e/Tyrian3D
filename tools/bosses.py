#!/usr/bin/env python3
"""Every boss fight of episode 6's HOARD levels (30, each boss of episodes 1-5) by itself: whether it can be won, and how
it looks beside its own level's.

usage: python tools/bosses.py fly [<fight> ...] [--fire aim|nofire] [--ticks 9000] [--jobs 3] [--weapons 1,15,4]
       python tools/bosses.py look [<fight> ...] [--at 300,700] [--tilt 35]   (needs PIL)
       common: [--tree build/dev] [--out export/critic/bosses]
fight: its number (0 TYRIAN ... 29 BRAINIAC, generate.HOARD_BOSSES) or its level's name.

fly: the level goes on from the fight's checkpoint (TYR3D_JUMP), unseen, the ship under the boss (TYR3D_AUTOPILOT=aim) or
never firing (nofire: what the fight comes to when nobody hurts it). Told: how long it took, and of the time its bar was
up, how much of it a shot from below could hurt the boss ("open:", tyrian2.c boss_open_probe), and the longest stretch it
could not (SHUT: over SHUT_LONG seconds of it, or never open again).

look: a board a fight: the boss in its own level (left) and the HOARD's fight, the game's 2D picture of each beside its 3D
one, at the same moments of the encounter (the ship fires up to a little before it; --at: clocks after its start), so a piece the HOARD's take
or the 3D view lacks shows.
"""
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'content', 'episode6'), os.path.join(ROOT, 'tools', 'content')]
import pacing  # noqa: E402
import shot    # noqa: E402

TICK = 0.02875   # seconds of a tick at Normal speed
SHUT_LONG = 25   # seconds of a fight without an opening that are too many
LOOKED = 16000   # ticks of a level at most for its pictures (a clock its jumps pass over never comes)
SECTIONS = (('the_hoard', '6:30'), ('hoard_ii', '6:32'), ('hoard_iii', '6:34'))


def fights():
    out = []
    for name, start in SECTIONS:
        level = json.load(open(os.path.join(ROOT, 'tools', 'content', 'episode6', 'levels', name + '.json')))
        places = level['placements']
        ends = [p['start'] - 10 for p in places[1:]] + [level['events'][-1]['t']]
        for k, p in enumerate(places):
            out.append(dict(number=len(out), level=name, start=start, name=p['name'], episode=p['episode'], clock=p['start'],
                            jump=0 if k == 0 else p['start'] - 10, end=ends[k], place=p))
    return out


def chosen(args):
    every = fights()
    return [f for f in every if not args.what or str(f['number']) in args.what or f['name'] in args.what]


def fly(f, args, fire, more=()):
    folder = tempfile.mkdtemp(prefix='bosses_')
    log = os.path.join(folder, 'log.txt')
    env = dict(os.environ, SDL_AUDIO_DRIVER='dummy', TYR3D_WINDOWED='1', TYR3D_SEED='1', TYR3D_START=f['start'], TYR3D_AUTOPILOT=fire,
               TYR3D_GODMODE='1', TYR3D_LOG_BALANCE='1', TYR3D_LOG_CRASH='1', TYR3D_PROBE_HITS='1', TYR3D_LOG_JUMPS='1',
               TYR3D_JUMP=str(f['jump']), TYR3D_TILT='35', TYR3D_TURBO='60', TYR3D_WEAPONS=args.weapons, TYR3D_WINDOW_SIZE='640x360',
               TYR3D_EXIT_AFTER='1000000')
    env.update(more)
    try:
        with open(log, 'w') as out:
            p = subprocess.Popen([shot.exe(args.tree), '-x'], cwd=folder, env=env, stdout=out, stderr=subprocess.STDOUT)
            end = time.time() + max(400, args.ticks / 40)
            while p.poll() is None and time.time() < end:
                time.sleep(0.4)
                said = open(log, errors='ignore').read()[-6000:]
                paces = re.findall(r'^pace: tick (\d+) clock (\d+)', said, re.M)
                if 'level over: ' in said or (paces and (int(paces[-1][0]) > args.ticks or int(paces[-1][1]) >= f['end'])):
                    break
            if p.poll() is None:
                p.kill()
            p.wait()
        return open(log, errors='ignore').read()
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def told(f, log):
    """What a run says of its fight."""
    paces = [(int(t), int(c)) for t, c in re.findall(r'^pace: tick (\d+) clock (\d+)', log, re.M)]
    inside = [(t, c) for t, c in paces if f['clock'] - 10 <= c < f['end']]
    opens = [tuple(map(int, m)) for m in re.findall(r'^open: .*? clock (\d+) link (\d+) open (\d+) of (\d+) weak (\d+)', log, re.M)]
    opens = [o for o in opens if f['clock'] <= o[0] <= f['end']]
    ticks = {}
    for _, link, n, of, weak in opens:
        t = ticks.setdefault(link, dict(open=0, ticks=0, shut=0, longest=0))
        t['open'] += n
        t['ticks'] += of
        t['shut'] = 0 if n else t['shut'] + of
        t['longest'] = max(t['longest'], t['shut'])
    return dict(number=f['number'], name=f['name'], level=f['level'], ticks=inside[-1][0] - inside[0][0] if inside else 0,
                clock=inside[-1][1] - f['clock'] if inside else 0, over=bool(paces) and (paces[-1][1] >= f['end'] or 'level over: ' in log),
                bars=ticks, crash=[line for line in log.splitlines() if line.startswith('crash: ')])


def line_of(t):
    bars = '; '.join(f"link {link}: open {100 * b['open'] // max(b['ticks'], 1)}% of {b['ticks'] * TICK:.0f} s, shut {b['longest'] * TICK:.0f} s"
                     + (' SHUT' if b['longest'] * TICK > SHUT_LONG else '') for link, b in t['bars'].items())
    return (f"{t['number']:2} {t['name'][:12]:12} {'over in' if t['over'] else 'NOT OVER after'} {t['ticks'] * TICK:.0f} s (clock {t['clock']}): "
            f"{bars}{'  CRASH' if t['crash'] else ''}")


def fault(t):
    """Whether a fight is not as it should be: not won, never had its boss, nothing of it to hurt for too long, a crash."""
    return not t['over'] or not t['bars'] or bool(t['crash']) or any(b['longest'] * TICK > SHUT_LONG for b in t['bars'].values())


def fly_all(args):
    os.makedirs(args.out, exist_ok=True)
    faults = 0
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        for f, log in pool.map(lambda f: (f, fly(f, args, args.fire)), chosen(args)):
            t = told(f, log)
            json.dump(t, open(os.path.join(args.out, f"{args.fire}_{f['number']:02}.json"), 'w'))
            if args.logs:
                open(os.path.join(args.out, f"{args.fire}_{f['number']:02}.log"), 'w').write(log)
            print(line_of(t) + ('' if t['bars'] else ' no boss came'), flush=True)
            faults += fault(t)
    return 1 if faults else 0


# The bosses' own levels' sections (each name's own first, but where another level has the same name).
OWN = {3: '1:29', 24: '5:13'}


def own_level(f):
    import compose
    import waves
    source = waves.Source(f['episode'], f['name'])
    start = OWN.get(f['number']) or next(s for s, name in pacing.levels() if s.split(':')[0] == str(f['episode']) and name == f['name'])
    enc = compose.encounter(source)
    made = sorted({e['t'] - enc['start'] for e in source.events if enc['start'] <= e['t'] <= enc['end'] and e['d4'] in enc['links'] and
                   e['type'] in waves.SPAWNS | waves.CUSTOM_SPAWNS})
    # (its first parts a little way down the screen, the fight under way, its last stage)
    moments = sorted({made[0] + 90, made[0] + 200, made[0] + 420, made[-1] + 100})
    return start, enc['start'], moments


def pictures(start, clocks, args, more):
    """[(clock, the 2D picture, the 3D one)] of a level at these clocks."""
    from PIL import Image
    folder = tempfile.mkdtemp(prefix='bosses_')
    try:
        env = dict(TYR3D_START=start, TYR3D_AUTOPILOT='aim', TYR3D_HOLD_FIRE=str(clocks[0] - 300), TYR3D_WEAPONS=args.weapons,
                   TYR3D_GODMODE='1', TYR3D_WINDOW_SIZE='1280x720',
                   TYR3D_SHAKE='0', TYR3D_TURBO='32', TYR3D_TILT=args.tilt, TYR3D_DUMP_DIR=folder.replace('\\', '/'), TYR3D_DUMP_2D='1',
                   TYR3D_EXIT_AFTER=str(LOOKED), TYR3D_SHOT_CLOCKS=','.join(map(str, clocks)), **more)
        log = shot.game_run(args.tree, env, folder, 300)
        out = []
        for tick, clock in re.findall(r'^shot: tick (\d+) for clock (\d+)', log, re.M):
            flat, solid = (os.path.join(folder, f'frame_{int(tick):06d}{end}.bmp') for end in ('_2d', ''))
            if os.path.exists(flat) and os.path.exists(solid):
                out.append((int(clock), Image.open(flat).convert('RGB').copy(), Image.open(solid).convert('RGB').copy()))
        return out
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def look(args):
    """A board a fight: a row a moment, its own level's 2D and 3D picture, then the HOARD's."""
    from PIL import Image, ImageDraw
    os.makedirs(args.out, exist_ok=True)

    def one(f):
        own, began, moments = own_level(f)
        if args.at:
            moments = sorted(int(c) for c in args.at.split(','))
        sides = (pictures(own, [began + m for m in moments], args, {}),
                 pictures(f['start'], [f['clock'] + m for m in moments], args, dict(TYR3D_JUMP=str(f['jump']))))
        w, h = 480, 270
        board = Image.new('RGB', (4 * w + 6, len(moments) * (h + 4)), (90, 20, 90))
        draw = ImageDraw.Draw(board)
        for side, (made, base) in enumerate(zip(sides, (began, f['clock']))):
            for clock, flat, solid in made:
                row = moments.index(clock - base) * (h + 4)
                board.paste(flat.resize((w, h), Image.NEAREST), (side * (2 * w + 6), row))
                board.paste(solid.resize((w, h), Image.LANCZOS), (side * (2 * w + 6) + w, row))
                draw.text((side * (2 * w + 6) + 4, row + 2), f"{own if side == 0 else f['level']} {f['name']} +{clock - base}", fill=(255, 230, 80))
        path = os.path.join(args.out, f"look_{f['number']:02}_{f['name'].replace(' ', '_')}.jpg")
        board.save(path, quality=88)
        return path

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        for path in pool.map(one, chosen(args)):
            print(path, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('do', choices=('fly', 'look'))
    ap.add_argument('what', nargs='*')
    ap.add_argument('--fire', default='aim')
    ap.add_argument('--ticks', type=int, default=9000)
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--weapons', default=pacing.WEAPONS)
    ap.add_argument('--tree', default='build/dev')
    ap.add_argument('--out', default=os.path.join(ROOT, 'export', 'critic', 'bosses'))
    ap.add_argument('--at', default='', help='look: clocks after the encounter\'s start (default: by when the boss is made)')
    ap.add_argument('--tilt', default='35')
    ap.add_argument('--logs', action='store_true')
    args = ap.parse_args()
    return look(args) if args.do == 'look' else fly_all(args)


if __name__ == '__main__':
    sys.exit(main())
