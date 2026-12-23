#!/usr/bin/env python3
"""The GBC enemy types' PC enemies judged again (episode 7): every type's own sprites, all its frames as the emulator
shows them, beside the PC enemy the level has for it and the best others.

usage: python tools/gbc/recheck.py looks [<GBC level> ...]     the types' frames from the emulator (about 5 s a level)
       python tools/gbc/recheck.py boards [<GBC level> ...]    export/gbc/recheck/Lnn_<page>.png and Lnn_ranks.json
       python tools/gbc/recheck.py misses [open | users]      export/gbc/recheck/misses_<which>_<page>.png
       python tools/gbc/recheck.py apply [open | users]       ... into enemy_overrides.json (then retype.py)

enemies.py took a type's look from the sprites nearest its place, which can be a neighbour's, and its boards showed one
frame. Here a type's look is what its own two sprite slots draw (context.py own), all its frames by how often they
were seen, and a PC enemy is compared in all its frames: each GBC frame against its best PC frame at the size the GBC
artists drew it (1 GBC pixel = 1.5 PC pixels), moved to where the two lie best on each other: how much of the
silhouettes covers, how alike the shading and the hue are inside. The mean over the type's frames, by how often each is
seen, is the score (1: the same picture; under about 0.45 nothing alike).

A board's row: the type (level:type, how often the level spawns it, its hit points), its GBC frames, then the PC enemy
the level has (its first frames) with its score and place among all, then the five best others. GBC sprites are drawn 6
times, PC ones 4 times, so what should be as big is as big.

misses: the types judged wrong, or with a nearer PC enemy, by whoever looked at the boards (recheck_verdicts.jsonl beside
this, 2026-12-23: 157 of 376, most of them given what stands next to them on the GBC screen, which the first review's
pictures boxed too): the GBC type's frames, what the level has and what it should have. Those the user had picked by hand
("users_pick"), and those that belong with one ("with"), are apart (users): they change only on the user's word.
"""
import collections
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gb as G  # noqa: E402
import context as CX  # noqa: E402
import enemies as EN  # noqa: E402
import episode as E  # noqa: E402
sys.path.insert(0, os.path.join(G.ROOT, 'tools', 'content', 'gbc'))
import sheet as SHEET  # noqa: E402

OUT = os.path.join(G.ROOT, 'export', 'gbc', 'recheck')
SHEETS = os.path.join(G.ROOT, 'export', 'extract', 'sheets')
TW, TH, COLS = 12, 14, 19
FRAMES, OTHERS, ROWS = 5, 5, 9
VERDICTS = os.path.join(HERE, 'recheck_verdicts.jsonl')
KEEP = 400              # PC frames looked at closely for a GBC frame
SMALL = 32              # the comparison's square, GBC pixels, for what fits it (bigger ones shrunk to it)


# ---- the pictures ------------------------------------------------------------------------------------------------

def looks(levels):
    os.makedirs(os.path.join(OUT, 'looks'), exist_ok=True)
    for n in levels:
        found = {}
        CX.level(n, keep=found)
        table = {}
        for t, frames in found.items():
            table[f'{t:02x}'] = []
            for k, (im, seen) in enumerate(frames[:12]):
                name = f'L{n:02d}_{t:02x}_{k}.png'
                Image.fromarray(im, 'RGBA').save(os.path.join(OUT, 'looks', name))
                table[f'{t:02x}'].append([name, seen])
        json.dump(table, open(os.path.join(OUT, 'looks', f'L{n:02d}.json'), 'w'), indent=1)
        print(f'L{n:02d}: {len(table)} types', flush=True)


def trimmed(im):
    ys, xs = np.nonzero(im[..., 3] > 0)
    return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1] if len(ys) else None


def sheet_sprite(letter, sprite, big):
    names = [n for n in (f'enemy_{letter}.png', f'{letter}.png', 'coins.png' if letter == 'Q' else '') if n]
    path = next(os.path.join(SHEETS, n) for n in names if os.path.exists(os.path.join(SHEETS, n)))
    src = Image.open(path).convert('RGBA')
    col, row = (sprite - 1) % COLS, (sprite - 1) // COLS
    w, h = (2 * TW, 2 * TH) if big else (TW, TH)
    return np.array(src.crop((col * TW, row * TH, col * TW + w, row * TH + h)))


def pc_enemies():
    """{(episode, enemy, parts): its frames as RGBA pictures}, and each one's first (sheet, sprite)."""
    idx = json.load(open(os.path.join(EN.ATLAS, 'atlases.json')))
    cw, ch = idx['cell']
    frames, first, sheets = collections.defaultdict(dict), {}, {}
    for c in idx['cells']:
        if not (c['sheet'].startswith('enemy') or c['sheet'] == 'coins') or c.get('episode', 9) > 5 or 'enemy' not in c:
            continue
        if c['atlas'] not in sheets:
            sheets[c['atlas']] = np.array(Image.open(os.path.join(EN.ATLAS, c['atlas'])).convert('RGBA'))
        a = sheets[c['atlas']][c['row'] * ch + 4:(c['row'] + 1) * ch - 4, c['column'] * cw + 4:(c['column'] + 1) * cw - 4]
        frames[c['episode'], c['enemy'], 1][c.get('frame', 0)] = a
        if c.get('frame', 0) == 0:
            first[c['episode'], c['enemy'], 1] = (c['sheet'].replace('enemy_', ''), c['sprite'])
    out = {k: [v[i] for i in sorted(v)] for k, v in frames.items()}
    for ep, n, sheet, sprite, a, parts in EN.atlas():
        if parts != 1:
            out[ep, n, EN.parts_key(parts)] = [a]
            first[ep, n, EN.parts_key(parts)] = (sheet, sprite)
    return out, first


def own_enemy(n, parts):
    """The picture of one of episode 7's own enemies (new_enemies.json)."""
    names = list(E.NEW_ENEMIES)

    def one(k):
        e = E.NEW_ENEMIES[names[k - 1]]
        big, letter = e.get('big', len(e['parts']) == 4 or 'recolor' in e), e.get('sheet', 'W')
        if 'recolor' in e:  # (a PC sheet's sprite in other colours: tools/content/gbc/sheet.py)
            pal = SHEET.palette()
            lines = SHEET.recolored(e, pal)
            return np.array([[(*pal[i][:3], 255) if i is not None else (0, 0, 0, 0) for i in line] for line in lines], np.uint8)
        tiles = [(p.get('column', 0), p.get('row', 0), sheet_sprite(letter, p['sprite'], big)) for p in e['parts'][:4]]
        if len(e['parts']) < 4:
            return tiles[0][2]
        im = Image.new('RGBA', (48, 56))
        for col, row, a in tiles:
            a = Image.fromarray(a)
            im.alpha_composite(a, (24 * col, 28 * row))
        return np.array(im)
    if isinstance(parts, tuple):
        im = Image.new('RGBA', (max(x for _, x, _ in parts) + 24, max(y for _, _, y in parts) + 28))
        for k, x, y in parts:
            im.alpha_composite(Image.fromarray(one(k)), (x, y))
        return np.array(im)
    return one(n)


def composed(parts, ep, pc):
    """A composite of one episode's enemies (their first frames)."""
    im = Image.new('RGBA', (max(x for _, x, _ in parts) + 24, max(y for _, _, y in parts) + 28))
    for n, x, y in parts:
        if (ep, n, 1) in pc:
            im.alpha_composite(Image.fromarray(pc[ep, n, 1][0]), (x, y))
    return np.array(im)


# ---- how alike ---------------------------------------------------------------------------------------------------

def small(im, scale):
    """A picture at the GBC's size as (cover, lightness, a, b) of its middle in a SMALL square, and its size."""
    im = trimmed(im)
    if im is None:
        return None
    h, w = max(1, round(im.shape[0] * scale)), max(1, round(im.shape[1] * scale))
    fit = min(1.0, SMALL / max(h, w))
    h_, w_ = max(1, round(h * fit)), max(1, round(w * fit))
    a = im.astype(np.float32)
    a[..., :3] *= a[..., 3:] / 255
    chans = [np.asarray(Image.fromarray(a[..., k]).resize((w_, h_), Image.BOX)) for k in range(4)]
    cover = chans[3] / 255
    rgb = np.stack(chans[:3], -1) / np.maximum(cover[..., None], 0.05)
    lab = E.lab(np.clip(rgb, 0, 255).reshape(-1, 3).astype(np.float64)).reshape(h_, w_, 3)
    out = np.zeros((4, SMALL, SMALL), np.float32)
    y, x = (SMALL - h_) // 2, (SMALL - w_) // 2
    out[0, y:y + h_, x:x + w_] = cover
    for k in range(3):
        out[k + 1, y:y + h_, x:x + w_] = lab[..., k]
    return out, (h, w)


def score(a, bank, sizes, size, covers=None):
    """How alike a GBC frame (small) is to each PC frame of the bank, at the best of 9 places. With covers (the bank's
    silhouettes in rows) only the KEEP frames whose silhouettes come nearest are looked at closely; the others get -1."""
    if covers is not None:
        mine = (a[0] > 0.5).astype(np.float32).ravel()
        n = covers @ mine
        off = np.abs(np.log(sizes / np.array(size, np.float32))).sum(1)
        rough = n / np.maximum(covers.sum(1) + mine.sum() - n, 1) - 0.25 * np.maximum(off - 0.25, 0)
        near = np.argpartition(-rough, KEEP)[:KEEP]
        out = np.full(len(bank), -1.0, np.float32)
        out[near] = score(a, bank[near], sizes[near], size)
        return out
    best = np.full(len(bank), -1.0, np.float32)
    cover = (a[0] > 0.5).astype(np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            b = np.roll(bank, (dy, dx), (2, 3)) if dx or dy else bank
            other = (b[:, 0] > 0.5).astype(np.float32)
            both = other * cover
            n = both.sum((1, 2))
            union = np.maximum(other + cover, 0).clip(0, 1).sum((1, 2))
            iou = n / np.maximum(union, 1)
            m = np.maximum(n, 1)[:, None, None]
            la, lb = a[1] * both, b[:, 1] * both
            la, lb = (la - (la.sum((1, 2), keepdims=True) / m)) * both, (lb - (lb.sum((1, 2), keepdims=True) / m)) * both
            shade = (la * lb).sum((1, 2)) / np.sqrt((la ** 2).sum((1, 2)) * (lb ** 2).sum((1, 2)) + 1)
            hue = np.sqrt(((a[2] * both).sum((1, 2)) / m[:, 0, 0] - (b[:, 2] * both).sum((1, 2)) / m[:, 0, 0]) ** 2 +
                          ((a[3] * both).sum((1, 2)) / m[:, 0, 0] - (b[:, 3] * both).sum((1, 2)) / m[:, 0, 0]) ** 2)
            best = np.maximum(best, 0.5 * iou + 0.3 * np.maximum(shade, 0) + 0.2 * np.exp(-hue / 25))
    off = np.abs(np.log(sizes / np.array(size, np.float32))).sum(1)
    return best - 0.25 * np.maximum(off - 0.25, 0)


# ---- the boards --------------------------------------------------------------------------------------------------

def label(key):
    ep, n, parts = key
    return f'{ep}:{n}' + ('' if parts == 1 else ' x4' if parts == 4 else f' of {len(parts)}')


def boards(levels):
    pc, first = pc_enemies()
    keys, bank, sizes = [], [], []
    for key, frames in pc.items():
        for im in frames[:8]:
            s = small(im, 1 / 1.5)
            if s is not None:
                keys.append(key)
                bank.append(s[0])
                sizes.append(s[1])
    bank, sizes = np.stack(bank), np.array(sizes, np.float32)
    covers = (bank[:, 0] > 0.5).reshape(len(bank), -1).astype(np.float32)
    number = {k: i for i, k in enumerate(dict.fromkeys(keys))}
    which = np.array([number[k] for k in keys])
    names = list(number)
    for n in levels:
        ranks = {}
        d = json.load(open(os.path.join(EN.OUT, f'L{n:02d}.json')))
        chosen = json.load(open(os.path.join(EN.OUT, f'L{n:02d}_chosen.json')))['types']
        seen = json.load(open(os.path.join(OUT, 'looks', f'L{n:02d}.json')))
        use = collections.Counter(r['rec'][1] for r in d['executed'] if r['rec'][0] in EN.SPAWNS or r['rec'][0] >= 0x28)
        rows = []
        for t, frames in sorted(seen.items(), key=lambda kv: -use[int(kv[0], 16)]):
            ims = [(np.array(Image.open(os.path.join(OUT, 'looks', name)).convert('RGBA')), k) for name, k in frames]
            ims = [(im, k) for im, k in ims if trimmed(im) is not None]  # (a frame of nothing: the enemy blinks)
            total, points = 0, np.zeros(len(names), np.float32)
            for im, k in ims[:8]:
                s = small(im, 1)
                each = np.full(len(names), -1.0, np.float32)
                np.maximum.at(each, which, score(s[0], bank, sizes, s[1], covers))
                points += each * k
                total += k
            points /= max(total, 1)
            now = chosen.get(t)
            key = (now[0], now[1], EN.parts_key(now[2])) if now else None
            mine, place = None, None
            if key is not None:
                picture = pc.get(key)
                if picture is None:
                    picture = [own_enemy(key[1], key[2]) if key[0] == 'gbc' else composed(key[2], key[0], pc)]
                mine_points, weight = 0.0, 0
                small_ = [small(p, 1 / 1.5) for p in picture[:8]]
                small_ = [s for s in small_ if s is not None]
                for im, k in ims[:8]:
                    s = small(im, 1)
                    mine_points += k * float(score(s[0], np.stack([x[0] for x in small_]),
                                                   np.array([x[1] for x in small_], np.float32), s[1]).max())
                    weight += k
                mine = mine_points / max(weight, 1)
                place = int((points > mine + 0.005).sum()) + 1
            order = [int(i) for i in np.argsort(-points)]
            others, had = [], {first.get(key)} if key else set()
            for i in order:
                look = first[names[i]]
                if look in had or names[i] == key:
                    continue
                had.add(look)
                others.append(names[i])
                if len(others) == OTHERS:
                    break
            hp = d['types'].get(str(int(t, 16)), {}).get('hp', '')
            ranks[f'L{n:02d}:{t}'] = dict(spawns=use[int(t, 16)], now=label(key) if key else None, score=mine and round(mine, 3),
                                          place=place, others=[[label(o), f'{first[o][0]} {first[o][1]}',
                                                                round(float(points[number[o]]), 3)] for o in others])
            rows.append((t, use[int(t, 16)], hp, [im for im, _ in ims[:FRAMES]], key,
                         picture if key else [], mine, place, [(o, pc[o], float(points[number[o]])) for o in others]))
        for page in range(0, len(rows), ROWS):
            draw_page(n, page // ROWS + 1, rows[page:page + ROWS], first)
        json.dump(ranks, open(os.path.join(OUT, f'L{n:02d}_ranks.json'), 'w'), indent=1)
        print(f'L{n:02d}: {len(rows)} types', flush=True)


def paste(board, im, x, y, scale, w, h):
    im = trimmed(im)
    if im is None:
        return 0
    k = min(scale, w / im.shape[1], h / im.shape[0])
    t = Image.fromarray(im).resize((max(1, round(im.shape[1] * k)), max(1, round(im.shape[0] * k))), Image.NEAREST)
    board.paste(t, (x, y + (h - t.height) // 2), t)
    return t.width


def draw_page(n, page, rows, first):
    H, W = 132, 1900
    board = Image.new('RGB', (W, 20 + H * len(rows)), (44, 48, 56))
    d = ImageDraw.Draw(board)
    d.text((6, 4), f"L{n:02d} {E.spec_of(n)['name']} page {page}:   GBC frames (x6)   |   the PC enemy it is now (x4)   |   the best others by score",
           fill=(255, 230, 80))
    for r, (t, uses, hp, frames, key, picture, mine, place, others) in enumerate(rows):
        y = 20 + r * H
        d.line([0, y, W, y], fill=(90, 96, 110))
        d.text((6, y + 3), f'L{n:02d}:{t}  x{uses}', fill=(255, 255, 255))
        x = 6
        for im in frames:
            x += paste(board, im, x, y + 18, 6, 100, H - 22) + 8
            if x > 420:
                break
        d.line([520, y, 520, y + H], fill=(90, 96, 110))
        if key is None:
            d.text((530, y + 50), 'left out', fill=(255, 120, 120))
        else:
            d.text((528, y + 3), f"NOW {label(key)} {' '.join(map(str, first.get(key, ('own', ''))))}  score {mine:.2f}  place {place}",
                   fill=(130, 240, 130) if place <= 5 else (255, 170, 90))
            x = 528
            for im in picture[:3]:
                x += paste(board, im, x, y + 18, 4, 150, H - 22) + 8
                if x > 760:
                    break
        d.line([860, y, 860, y + H], fill=(90, 96, 110))
        for k, (o, ims, s) in enumerate(others):
            x = 868 + k * 206
            d.text((x, y + 3), f"{label(o)} {' '.join(map(str, first[o]))} {s:.2f}", fill=(200, 205, 215))
            for im in ims[:2]:
                x += paste(board, im, x, y + 18, 4, 96, H - 22) + 4
    board.save(os.path.join(OUT, f'L{n:02d}_{page}.png'))


def verdicts():
    """The types judged wrong, or with a nearer PC enemy, the most seen first."""
    out = [json.loads(line) for line in open(VERDICTS, encoding='utf-8') if line.strip()]
    return sorted(out, key=lambda v: -v['uses'])


def of_which(which):
    return [v for v in verdicts() if (v['users_pick'] or 'with' in v) == (which == 'users')]


def apply(which):
    path = os.path.join(HERE, 'enemy_overrides.json')
    given = json.load(open(path, encoding='utf-8'))
    changed = []
    for v in of_which(which):
        value = override_of(v)
        if value is False:
            print(f"{v['key']}: needs an enemy of episode 7's own ({v['sprite']})")
        elif 'held' in v:
            print(f"{v['key']}: left ({v['held']})")
        elif given.get(v['key'], 0) != value:
            given[v['key']] = value
            changed.append(v['key'])
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('{\n' + ',\n'.join(f' "{k}": {json.dumps(given[k])}' for k in sorted(given)) + '\n}\n')
    levels = sorted({int(k[1:3]) for k in changed})
    print(f"{which}: {len(changed)} types; now: python tools/gbc/retype.py --levels {','.join(map(str, levels))}")


def override_of(v):
    """A verdict's pick as enemy_overrides.json has it: None (left out), or its value; False when it needs a new enemy."""
    if 'value' in v:
        return v['value']
    pick, parts = v.get('pick'), v.get('parts')
    if pick is None:
        return None
    if pick == 'new':
        return False
    if isinstance(pick, str):
        ep, n = pick.split(':')
        if ep == 'gbc':
            return ['gbc', parts if isinstance(parts, list) else n]
        pick = [int(ep), int(n)]
    if isinstance(parts, list):
        return [pick[0], parts]
    return pick + ([parts] if isinstance(parts, int) and parts != 1 else [])


def picture_of(value, pc):
    """An override's frames, and its name."""
    if value is None:
        return [], 'left out'
    if value[0] == 'gbc':
        c = E.own_type(value) if not isinstance(value[1], int) else dict(enemy=value[1], parts=1)
        return [own_enemy(c['enemy'], EN.parts_key(c['parts']))], 'gbc ' + str(value[1])[:30]
    if isinstance(value[1], list):
        return [composed(EN.parts_key(value[1]), value[0], pc)], f'{value[0]}:{value[1][0][0]} of {len(value[1])}'
    key = (value[0], value[1], EN.parts_key(value[2] if len(value) > 2 else 1))
    if isinstance(key[2], int):
        return pc.get(key) or pc.get(key[:2] + (1,), []), label(key)
    return pc.get(key) or [composed(key[2], key[0], pc)], label(key)


def misses(which):
    pc, _ = pc_enemies()
    given = json.load(open(os.path.join(HERE, 'enemy_overrides.json'), encoding='utf-8'))
    rows = of_which(which)
    H, W, COL, PER = 150, 1900, 2, 14
    for page in range(0, len(rows), PER):
        part = rows[page:page + PER]
        board = Image.new('RGB', (W, H * ((len(part) + 1) // COL)), (44, 48, 56))
        d = ImageDraw.Draw(board)
        for k, v in enumerate(part):
            x0, y = (W // COL) * (k % COL), H * (k // COL)
            n, t = int(v['key'][1:3]), v['key'][4:]
            d.rectangle([x0, y, x0 + W // COL - 1, y + H - 1], outline=(90, 96, 110))
            d.text((x0 + 6, y + 3), f"{v['key']} {E.spec_of(n)['name']} x{v['uses']} {v['confidence']}: {v['is'][:80]}", fill=(255, 255, 255))
            x = x0 + 6
            for name, _ in json.load(open(os.path.join(OUT, 'looks', f'L{n:02d}.json'))).get(t, [])[:4]:
                x += paste(board, np.array(Image.open(os.path.join(OUT, 'looks', name)).convert('RGBA')), x, y + 18, 5, 120, H - 22) + 6
                if x > x0 + 260:
                    break
            if v['key'] in given:
                now = given[v['key']]
            else:
                c = json.load(open(os.path.join(EN.OUT, f'L{n:02d}_chosen.json')))['types'].get(t)
                now = c and ([c[0], c[2]] if isinstance(c[2], list) else [c[0], c[1], c[2]])
            for title, value, x, colour in (('NOW', now, x0 + 320, (255, 150, 110)), ('PICK', override_of(v), x0 + 630, (130, 240, 130))):
                if value is False:
                    letter, sprite = v['sprite'].replace(',', ' ').split()[:2]
                    ims, name = [sheet_sprite(letter, int(sprite), True)], 'new ' + v['sprite']
                else:
                    ims, name = picture_of(value, pc)
                d.text((x, y + 18), f'{title} {name}', fill=colour)
                for im in ims[:3]:
                    x += paste(board, im, x, y + 32, 3.3, 200, H - 36) + 6
        board.save(os.path.join(OUT, f'misses_{which}_{page // PER + 1}.png'))
    print(f'{which}: {len(rows)} types on {(len(rows) + PER - 1) // PER} pages')


def main():
    if sys.argv[1:2] in (['misses'], ['apply']):
        for which in sys.argv[2:] or ('open',):
            misses(which) if sys.argv[1] == 'misses' else apply(which)
        return
    if len(sys.argv) < 2 or sys.argv[1] not in ('looks', 'boards'):
        sys.exit(__doc__)
    levels = [int(a) for a in sys.argv[2:]] or list(range(1, 25))
    looks(levels) if sys.argv[1] == 'looks' else boards(levels)


if __name__ == '__main__':
    main()
