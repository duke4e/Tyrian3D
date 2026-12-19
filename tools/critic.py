#!/usr/bin/env python3
"""The critic's boards: the pictures the game's look is judged by, and its findings put together (needs PIL).

usage: python tools/critic.py models [--first N] [--last N] [--jobs 2]
       python tools/critic.py ships
       python tools/critic.py levels [<episode> | <episode:section> ...] [--frames 500,1300,2100] [--jobs 2]
       python tools/critic.py report
       common: [--out export/critic] [--tree build/dev]

models: the model viewer's pages (TYR3D_VIEWER=enemies, 16 a page): each enemy look's model on the left, its sprite
on the right, in the game's view and light, its sprite rule's number of models.cfg under the pair; then the ships
and the sidekicks. <out>/models/page_<first rule>.png and index.json (rule: sheet, sprite, model, its .glb, page).
ships: the ships' and sidekicks' pages alone. --first and --last: only the pages that start at those rules and between them (--first 250 --last 250: the one
page from rule 250 on, after a model was changed), without the ships and sidekicks.

levels: a few moments of each level as the autopilot plays it (tools/shot.py): <out>/levels/e<episode>s<section>_
f<frame>.png, beside each a .txt of the models in the picture and where, and index.json (level: name, pictures).

report: <out>/findings/*.jsonl (a finding a line, written by the reviewers: see .claude/agents/visual-critic.md)
as <out>/report.md, the worst first.

The reviewer is the visual-critic agent (.claude/agents/visual-critic.md), or a person: the boards are made so
that what is compared stands side by side, model beside sprite, and a level's moments beside one another.
"""
import concurrent.futures
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shot  # noqa: E402

ROOT = shot.ROOT
PAGE = 16  # models a page: four rows of four pairs stand clear of one another


def model_files():
    """models.cfg's model name -> its file (relative to assets/models)."""
    files = {}
    for line in open(os.path.join(ROOT, 'assets', 'models', 'models.cfg'), encoding='utf-8', errors='ignore'):
        t = line.split('#', 1)[0].split()
        if len(t) >= 3 and t[0] == 'model':
            files[t[1]] = t[2]
    return files


def viewer_page(out, tree, what, first=0, name=None):
    """One page of the viewer as a PNG: (its entries, the rule the next page starts at or -1)."""
    folder = tempfile.mkdtemp(prefix='critic_')
    try:
        env = dict(TYR3D_VIEWER=what, TYR3D_WINDOW_SIZE='1600x1000', TYR3D_DUMP_DIR=folder.replace('\\', '/'),
                   TYR3D_DUMP_EVERY='20', TYR3D_EXIT_AFTER='21')
        if what == 'enemies':
            env.update(TYR3D_VIEWER_FIRST=str(first), TYR3D_VIEWER_COUNT=str(PAGE))
        log = shot.game_run(tree, env, folder, 180)
        entries = [dict(rule=int(m[0]), sheet=m[1], sprite=int(m[2]), model=m[3])
                   for m in re.findall(r'^viewer: \d+ rule (-?\d+) sheet (\S) sprite (\d+) model (\S+) at', log, re.M)]
        nxt = re.search(r'^viewer: next (-?\d+)', log, re.M)
        pics = sorted(glob.glob(os.path.join(folder, 'frame_*.bmp')))
        if not pics:
            return [], -1
        os.makedirs(out, exist_ok=True)
        png = shot.to_png(pics[0], os.path.join(out, name or f'page_{first:04d}.png'))
        if what == 'enemies':  # (its four rows of pairs: the view's empty margins left out)
            from PIL import Image
            Image.open(png).crop((140, 170, 1460, 960)).save(png)
        return entries, int(nxt[1]) if nxt else -1
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def models(out, tree, first, last, jobs):
    out = os.path.join(out, 'models')
    files = model_files()
    index_path = os.path.join(out, 'index.json')
    index = json.load(open(index_path)) if os.path.exists(index_path) else {}
    # The pages' first rules aren't known ahead (rules without a model of their own are passed over), so the pages
    # are made one after another from `jobs` starting points spread over the rules.
    rule_count = sum(1 for line in open(os.path.join(ROOT, 'assets', 'models', 'models.cfg'), encoding='utf-8', errors='ignore')
                     if line.split('#', 1)[0].split()[:1] == ['sprite'])
    whole = last is None
    last = rule_count if last is None else min(last + 1, rule_count)  # (--last: the last rule a page may start at)
    span = max(1, (last - first + jobs - 1) // jobs)

    def stretch(start, end):
        made = {}
        rule = start
        while 0 <= rule < end:
            entries, nxt = viewer_page(out, tree, 'enemies', rule)
            for _ in range(3):  # (no picture: the game couldn't show, a locked screen or a busy computer; wait, again)
                if entries:
                    break
                time.sleep(20)
                entries, nxt = viewer_page(out, tree, 'enemies', rule)
            page = f'page_{rule:04d}.png'
            for e in entries:
                made[str(e['rule'])] = dict(sheet=e['sheet'], sprite=e['sprite'], model=e['model'],
                                            file=files.get(e['model'], ''), page=page)
            print(f'{page}: rules {entries[0]["rule"]}-{entries[-1]["rule"]}' if entries else f'{page}: nothing', flush=True)
            if nxt <= rule:
                break
            rule = nxt
        return made

    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        for made in pool.map(lambda s: stretch(s, min(s + span, last)), range(first, last, span)):
            index.update(made)
    for what in ('ships', 'sidekicks') if whole else ():  # (not with a few pages taken again after a fix)
        viewer_page(out, tree, what, name=what + '.png')
        print(what + '.png', flush=True)
    json.dump(index, open(index_path, 'w'), indent=0, sort_keys=True)
    print(f'{len(index)} looks in {index_path}')


def level_list(which):
    """(start, name) of the levels asked for: episodes, episode:sections, or all."""
    text = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'levels.py')], capture_output=True, text=True, cwd=ROOT).stdout
    levels = [ln.split(' ', 1) for ln in text.splitlines() if ':' in ln.split(' ', 1)[0]]
    if not which:
        return levels
    return [(s, n) for s, n in levels if s in which or s.split(':')[0] in which]


def levels(out, tree, which, frames, jobs):
    out = os.path.join(out, 'levels')
    index_path = os.path.join(out, 'index.json')
    index = json.load(open(index_path)) if os.path.exists(index_path) else {}

    def one(level):
        start, name = level
        made = shot.shots(out, start, frames, tree, objects=True)
        print(f'{start} {name}: {len(made)} of {len(frames)} pictures', flush=True)
        return start, dict(name=name.strip(), pictures=[os.path.basename(p) for _, p in sorted(made.items())])

    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        for start, entry in pool.map(one, level_list(which)):
            index[start] = entry
    json.dump(index, open(index_path, 'w'), indent=0, sort_keys=True)


def report(out):
    findings = []
    for path in sorted(glob.glob(os.path.join(out, 'findings', '*.jsonl'))):
        for n, line in enumerate(open(path, encoding='utf-8'), 1):
            line = line.strip()
            if not line:
                continue
            try:
                f = json.loads(line)
            except ValueError:
                print(f'{path}:{n}: not JSON, left out')
                continue
            f['_from'] = os.path.basename(path)
            findings.append(f)
    findings.sort(key=lambda f: (-int(f.get('severity', 1)), str(f.get('kind')), str(f.get('target'))))
    with open(os.path.join(out, 'report.md'), 'w', encoding='utf-8') as md:
        md.write(f'# The critic\'s findings ({len(findings)})\n\n')
        md.write('| # | severity | kind | target | problem | what | against | fix | picture |\n|---|---|---|---|---|---|---|---|---|\n')
        for i, f in enumerate(findings, 1):
            cell = lambda k: str(f.get(k, '')).replace('|', '/').replace('\n', ' ')
            md.write(f"| {i} | {cell('severity')} | {cell('kind')} | {cell('target')} | {cell('problem')} | {cell('what')} | "
                     f"{cell('against')} | {cell('fix')} | {cell('picture')} |\n")
    by = {}
    for f in findings:
        by[int(f.get('severity', 1))] = by.get(int(f.get('severity', 1)), 0) + 1
    print(f'{len(findings)} findings ({", ".join(f"{n} of severity {s}" for s, n in sorted(by.items(), reverse=True))}) in '
          f'{os.path.join(out, "report.md")}')


def main():
    args = sys.argv[1:]
    opts = dict(out=os.path.join(ROOT, 'export', 'critic'), tree='build/dev', first='0', last=None, jobs='2',
                frames='500,1300,2100')
    plain = []
    i = 0
    while i < len(args):
        if args[i].startswith('--') and args[i][2:] in opts:
            opts[args[i][2:]] = args[i + 1]
            i += 1
        else:
            plain.append(args[i])
        i += 1
    # (An option it doesn't know is a mistake, not a level's name: "models --help" took every page again.)
    unknown = [a for a in plain if a.startswith('-')]
    if not plain or plain[0] not in ('models', 'ships', 'levels', 'report') or unknown:
        sys.exit(__doc__)
    if plain[0] == 'ships':  # the ships' and sidekicks' pages alone (after a ship was changed)
        for what in ('ships', 'sidekicks'):
            viewer_page(os.path.join(opts['out'], 'models'), opts['tree'], what, name=what + '.png')
            print(what + '.png', flush=True)
        return
    jobs = max(1, min(3, int(opts['jobs'])))  # (the computer stays usable: three games at once at most)
    if plain[0] == 'models':
        models(opts['out'], opts['tree'], int(opts['first']), int(opts['last']) if opts['last'] else None, jobs)
    elif plain[0] == 'levels':
        levels(opts['out'], opts['tree'], plain[1:], [int(f) for f in opts['frames'].split(',')], jobs)
    else:
        report(opts['out'])


if __name__ == '__main__':
    main()
