#!/usr/bin/env python3
"""The GBC game and episode 7 set side by side in numbers: how long each level is, what stands on the screen, what is
shot and what hits (needs the ROM, numpy and PIL).

usage: python tools/gbc/versus.py gbc [<GBC level> ...]     flies the GBC levels in the emulator (no game needed)
       python tools/gbc/versus.py pc [<episode:section> ...] [--tree build/dev]    episode 7's, in the game, unseen
       python tools/gbc/versus.py report                    export/gbc/versus.md
       python tools/gbc/versus.py views [<episode:section> ...] [--tree build/dev]
                                                            export/gbc/versus/sheets: the same places of each level in
                                                            the GBC game, in episode 7's 2D view and in its 3D view

Each level is flown twice on Normal, in both games alike: `ghost`, the ship out of the way and never firing, so every
enemy lives its whole path (what the level itself brings), and `play`, the ship weaving as devtools.c's autopilot
does, by Fitts's law, firing all the way, its armour kept full and what is taken off it counted (what it does to a
player). Sampled every 5 PC ticks (0.18 s) as tools/pacing.py does. Both stop at the level's end, or BOSS seconds into
a boss's fight. Written to export/gbc/versus/<game>_<flight>_<level>.json.

What the numbers are measured in: seconds as played (the GBC's 59.73 frames a second, episode 7's ticks of 35.9 ms at
Normal); what is on the screen counts where its middle is inside the playfield; damage as a share of the armour a new
ship has (the GBC's 8, the PC's 10).
"""
import collections
import json
import math
import os

import statistics
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import gb as G  # noqa: E402
import extract as X  # noqa: E402
import enemies as EN  # noqa: E402
import pacing  # noqa: E402

ROOT = G.ROOT
OUT = os.path.join(ROOT, 'export', 'gbc', 'versus')
LEVELS = os.path.join(ROOT, 'data', 'gbc', 'episode7', 'levels')
FPS = 59.7275
EVERY = 11              # frames a sample (0.18 s: 5 PC ticks of episode 7)
BOSS = 60.0             # seconds of a boss's fight flown (a boss nobody shoots stays)
LONGEST = 24000         # frames
SHOTS, SHOT_SIZE = 0xc37f, 7
ARMOUR = dict(gbc=8, pc=10)
MOMENTS = (0.12, 0.32, 0.52, 0.72, 0.93)  # of the course before the boss (views)
SCREEN = (8, 16, 168, 144)  # a struct's middle inside it: on the playfield (the status bar's top line is 128 + 16)


def stages():
    """[(the PC section, GBC level, its name, its level file)] in the episode's order."""
    out = []
    for n, name in enumerate(sorted(os.listdir(LEVELS))):
        level = json.load(open(os.path.join(LEVELS, name), encoding='utf-8'))
        out.append((f'7:{2 + 2 * n}', level['gbc'], level['name'], level))
    return out


class Pilot:
    """devtools.c dev_autopilot_steer for the GBC's screen: a weave across it, each move planned by Fitts's law."""
    WIDTH, A, B = 10, 0.12, 0.16   # (a place's size: 16 PC pixels; seconds, seconds a bit)

    def __init__(self):
        self.start, self.move = None, None

    def buttons(self, f, x, y):
        t = f / FPS
        want = (84 + 66 * math.sin(t * 0.9), 112 + 14 * math.sin(t * 0.37))
        if self.move is None or f >= self.move[4] or math.dist(want, self.move[2]) > self.WIDTH:
            seconds = self.A + self.B * math.log2(math.dist(want, (x, y)) / self.WIDTH + 1)
            self.move = (f, (x, y), want, None, f + max(1, round(seconds * FPS)))
        f0, (x0, y0), (x1, y1), _, f1 = self.move
        p = min(1.0, (f - f0 + 1) / (f1 - f0))
        s = p ** 3 * (10 + p * (6 * p - 15))
        wx, wy, joy = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, G.A
        joy |= G.RIGHT if x < wx - 1 else G.LEFT if x > wx + 1 else 0
        joy |= G.DOWN if y < wy - 1 else G.UP if y > wy + 1 else 0
        return joy


def drawn_with_others(level):
    """The sprite tiles of the GBC types that episode 7 has no enemy of their own for (null in enemy_overrides.json: a
    piece of another's, a turret's foot, a robot's lower half, drawn with it), which the PC's count hasn't either."""
    rom = open(G.ROM, 'rb').read()
    d = json.load(open(os.path.join(ROOT, 'data', 'gbc', 'enemies', f'L{level:02d}.json')))
    over = json.load(open(os.path.join(HERE, 'enemy_overrides.json')))
    tile = {int(t): rom[X.rom_off(d['bank'], d['types_at'] + 10 * int(t) + 8)] for t in d['types']}
    null = {t for t in tile if over.get(f'L{level:02d}:{t:02x}', 0) is None}
    return {tile[t] for t in null} - {tile[t] for t in tile if t not in null}


def fly_gbc(level, play):
    """(samples [seconds, clock, foes, shots, boss], counts) of a GBC level."""
    rom = open(G.ROM, 'rb').read()
    g, bank, init, c = X.start_level(level)
    g.write(0xd92a, 1)
    pilot, samples, counts = Pilot(), [], collections.Counter()
    ptr = g.read(0xc457) | g.read(0xc458) << 8
    prev, loop, seen = 0, None, set()
    ends = False
    kinds = collections.Counter()
    pieces = drawn_with_others(level)
    for f in range(LONGEST):
        g.write(0xd8da, 8)
        g.write(0xd8d3, 0)      # (no shield: what hits comes off the armour)
        g.write(0xd8d1, 1)      # (the ship under the player's hand: in L04 it wasn't yet, and nothing could hit it)
        if play:
            joy = pilot.buttons(f, g.read(0xd8dd), g.read(0xd8de))
        else:
            joy = 0
            g.write(0xd8dd, 4)
            g.write(0xd8de, 128)
        g.run(1, joy)
        off = 8 - g.read(0xd8da)
        if 0 < off <= 8:
            counts['hits'] += 1
            counts['damage'] += off
        new = g.read(0xc457) | g.read(0xc458) << 8
        clock = g.read(0xc439) << 8 | g.read(0xc43a)
        p = ptr
        while p != new and p - ptr < 5 * 64 and new > ptr:
            r = rom[X.rom_off(bank, p):X.rom_off(bank, p) + 5]
            if r[0] in (3, 4, 0x21, 0x22, 0x23, 0x24) or r[0] >= 0x28:
                counts['spawns'] += 1
                kinds[f'{r[1]:02x}'] += 1
            p += 5
        ptr = new
        if loop is None and clock < prev:
            loop = f
        prev = clock
        k = g.read(0xc47b)
        shots = 0 if k == 0xff else k + 1
        now = set()
        for i in range(shots):
            s = [g.read(SHOTS + SHOT_SIZE * i + j) for j in range(4)]
            back = (i, (s[0] - s[2]) & 255, (s[1] - s[3]) & 255)
            if back not in seen and (i, s[0], s[1]) not in seen:
                counts['fired'] += 1
            now.add((i, s[0], s[1]))
        seen = now
        if f % EVERY == 0:
            on = [s for s in EN.enemy_structs(g) if SCREEN[0] <= ((s[0] + 8 - int(g.read(0xff43))) & 255) < SCREEN[2]
                  and SCREEN[1] <= s[1] + 8 < SCREEN[3] and s[14] != 255 and s[27] not in pieces]
            # (255 hit points: a wall, which the PC's count of foes leaves out too)
            samples.append([round(f / FPS, 2), clock, len(on), shots, int(loop is not None)])
        if g.read(0xc42d):
            ends = True
            break
        if loop is not None and f - loop > BOSS * FPS:
            break
    return dict(samples=samples, counts=dict(counts), kinds=dict(kinds), ends=ends, loop=None if loop is None else round(loop / FPS, 1))


def gbc(which):
    os.makedirs(OUT, exist_ok=True)
    for _, level, name, _ in stages():
        if which and str(level) not in which:
            continue
        for flight in ('ghost', 'play'):
            data = fly_gbc(level, flight == 'play')
            data['name'] = name
            json.dump(data, open(os.path.join(OUT, f'gbc_{flight}_L{level:02d}.json'), 'w'))
            n = numbers(data, 'gbc')
            print(f"L{level:02d} {name} {flight}: {n['seconds']:.0f} s, {n['foes']:.1f} foes, {n['shots']:.1f} shots, "
                  f"{n['damage']:.1f} ships a minute, loop at {data['loop']}", flush=True)


def pc(which, tree):
    os.makedirs(OUT, exist_ok=True)
    for start, level, name, data_ in stages():
        if which and start not in which:
            continue
        for flight in ('ghost', 'play'):
            # (JUNGLE II is its boss's fight from its start: the whole of it flown)
            whole = ((data_.get('gbc_boss') or {}).get('start') or 9999) < 500
            log = pacing.fly(start, 2, tree, 100, pilot='ghost' if flight == 'ghost' else '1',
                             fight=None if whole else round(BOSS / pacing.TICK[7]))
            seen = pacing.measure(log, 7)
            data = dict(name=name, samples=[[round(s[0] * seen['tick_s'], 2), s[1], s[2], s[5], s[6]] for s in seen['samples']],
                        counts=dict(spawns=seen['counts'].get('spawn', 0) + seen['counts'].get('boss spawn', 0),
                                    fired=seen['counts'].get('shot', 0), damage=seen['damage'].get('0', 0)),
                        ends=seen['ended'], loop=None)
            json.dump(data, open(os.path.join(OUT, f'pc_{flight}_L{level:02d}.json'), 'w'))
            for line in seen['crash']:
                print(f"{start} {name} {flight}: crashed: {line}", flush=True)
            if not data['ends'] and not any(x[4] for x in data['samples']):
                print(f"{start} {name} {flight}: cut off at clock {data['samples'][-1][1]}", flush=True)
            n = numbers(data, 'pc')
            print(f"{start} {name} {flight}: {n['seconds']:.0f} s, {n['foes']:.1f} foes, {n['shots']:.1f} shots, "
                  f"{n['damage']:.1f} ships a minute", flush=True)


def place_of(level):
    """The GBC position (scrolled pixels) of a PC clock of the level: script.py's 1.5 a pixel, stretched where the level's
    map is laid 1:1 (dictionary.py stretch)."""
    import retype
    spec = retype.E.spec_of(level['gbc'])
    run = retype.translated(spec, level['banks'], {})
    was = [e['t'] for e in run]
    now = [e['t'] for e in retype.on_its_map(run, level)]
    extra = max(b - a for a, b in zip(was, now))
    return lambda t: (t * 6 / 7 if t <= 7 * extra else t - extra) / 1.5 if level.get('aligned') else t / 1.5


def views(which, tree):
    """Each level at MOMENTS of its course, nobody shooting: the GBC's screen, the PC game's 2D and 3D view."""
    import two_views
    out = os.path.join(OUT, 'sheets')
    os.makedirs(out, exist_ok=True)
    for start, number, name, level in stages():
        if which and start not in which:
            continue
        flown = json.load(open(os.path.join(OUT, f'pc_ghost_L{number:02d}.json')))['samples']
        whole = [s for s in flown if not s[4]]
        whole = whole if len(whole) > 0.2 * len(flown) else flown
        chosen = [min(flown, key=lambda s: abs(s[1] - whole[-1][1] * share)) for share in MOMENTS]
        frames = [round(s[0] / pacing.TICK[7]) for s in chosen]
        two_views.fly(start, name, frames, tree, os.path.join(OUT, 'views'), pilot='ghost')
        place, screens = place_of(level), []
        g, bank, init, c = X.start_level(number)
        g.write(0xd92a, 1)
        wanted = [place(s[1]) for s in chosen]
        for f in range(LONGEST):
            g.write(0xd8da, 8)
            g.write(0xd8dd, 4)
            g.write(0xd8de, 128)
            g.run(1, 0)
            clock = g.read(0xc439) << 8 | g.read(0xc43a)
            while len(screens) < len(wanted) and clock >= wanted[len(screens)]:
                screens.append(Image.fromarray(np.asarray(g.frame()).copy()))
            if len(screens) == len(wanted) or g.read(0xc42d):
                break
        h, page = 330, Image.new('RGB', (367 + 574 + 528 + 16, 354 * len(chosen)), (90, 20, 90))
        draw = ImageDraw.Draw(page)
        for k, s in enumerate(chosen):
            y = 354 * k + 20
            draw.text((4, y - 15), f'{name} L{number:02d}: GBC at {wanted[k]:.0f}; episode 7 at clock {s[1]}, 2D and 3D', fill=(255, 230, 80))
            if k < len(screens):
                page.paste(screens[k].resize((367, h), Image.NEAREST), (0, y))
            board = os.path.join(OUT, 'views', 'boards', f"{two_views.tag_of(start)}_f{frames[k]}.jpg")
            if os.path.exists(board):
                im = Image.open(board)
                page.paste(im.crop((0, 24, 960, 576)).resize((574, h)), (375, y))
                page.paste(im.crop((960, 0, 1920, 600)).resize((528, h)), (957, y))
        path = os.path.join(out, f'{two_views.tag_of(start)}_{name.replace(" ", "_")}.jpg')
        page.save(path, quality=88)
        print(path, flush=True)


def numbers(data, game):
    """A flight's numbers, before its boss."""
    s = [x for x in data['samples'] if not x[4]]
    if len(s) < 0.2 * len(data['samples']):
        s = data['samples']
    seconds = s[-1][0] - s[0][0]
    empty, run = 0.0, None
    for x in data['samples']:  # (a boss's fight ends a stretch: it isn't counted as an empty one)
        run = None if x[2] or x[4] else x[0] if run is None else run
        empty = max(empty, x[0] - run if run is not None else 0)
    whole = data['samples'][-1][0]
    return dict(seconds=seconds, foes=statistics.mean(x[2] for x in s), most=max(x[2] for x in s),
                shots=statistics.mean(x[3] for x in s), idle=100 * sum(x[2] == 0 for x in s) / len(s), empty=empty,
                spawns=data['counts'].get('spawns', 0), fired=data['counts'].get('fired', 0) / whole * 60,
                damage=data['counts'].get('damage', 0) / ARMOUR[game] / whole * 60, boss=whole - s[-1][0])


def rank(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    for r, i in enumerate(order):
        out[i] = r
    return out


def alike(a, b):
    """Spearman's correlation: whether the levels come in the same order by it."""
    a, b = rank(a), rank(b)
    ma, mb = statistics.mean(a), statistics.mean(b)
    top = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return top / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def report():
    rows = []
    for start, level, name, data in stages():
        row = dict(start=start, level=level, name=name)
        for game in ('gbc', 'pc'):
            for flight in ('ghost', 'play'):
                path = os.path.join(OUT, f'{game}_{flight}_L{level:02d}.json')
                if os.path.exists(path):
                    row[game, flight] = numbers(json.load(open(path)), game)
        rows.append(row)
    lines = ['# The GBC game against episode 7', '', 'Normal; before the boss. Each pair is GBC → episode 7.', '',
             '| level | GBC | length s | foes at once | most at once | shots in the air | nothing there % | longest empty s | hits, ships a min |',
             '|---|---|---|---|---|---|---|---|---|']
    full = [r for r in rows if ('gbc', 'ghost') in r and ('pc', 'ghost') in r and ('gbc', 'play') in r and ('pc', 'play') in r]
    for r in full:
        a, b, pa, pb = r['gbc', 'ghost'], r['pc', 'ghost'], r['gbc', 'play'], r['pc', 'play']
        lines.append(f"| {r['start']} {r['name']} | L{r['level']:02d} | {a['seconds']:.0f} → {b['seconds']:.0f} | {a['foes']:.1f} → {b['foes']:.1f} | "
                     f"{a['most']} → {b['most']} | {a['shots']:.1f} → {b['shots']:.1f} | {a['idle']:.0f} → {b['idle']:.0f} | "
                     f"{a['empty']:.0f} → {b['empty']:.0f} | {pa['damage']:.1f} → {pb['damage']:.1f} |")
    lines += ['', '## Whether the levels come in the same order', '', 'Spearman, 1: the same order, 0: none.', '']
    for what, flight in (('seconds', 'ghost'), ('foes', 'ghost'), ('shots', 'ghost'), ('damage', 'play')):
        lines.append(f"- {what}: {alike([r['gbc', flight][what] for r in full], [r['pc', flight][what] for r in full]):.2f}, "
                     f"medians {statistics.median(r['gbc', flight][what] for r in full):.1f} → "
                     f"{statistics.median(r['pc', flight][what] for r in full):.1f}")
    path = os.path.join(ROOT, 'export', 'gbc', 'versus.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')
    print(path)


def main():
    args, tree = sys.argv[1:], 'build/dev'
    if '--tree' in args:
        i = args.index('--tree')
        tree = args[i + 1]
        del args[i:i + 2]
    if not args or args[0] not in ('gbc', 'pc', 'report', 'views'):
        sys.exit(__doc__)
    if args[0] == 'gbc':
        gbc(args[1:])
    elif args[0] == 'pc':
        pc(args[1:], tree)
    elif args[0] == 'views':
        views(args[1:], tree)
    else:
        report()


if __name__ == '__main__':
    main()
