"""The project's checks, run here on this computer before a push (the project review, 2026-12-03; the user: no outside
service, "lokalno"): the tools' Python, their tests, the game's build, short runs of the game and its pictures against
the last good ones.

    python tools/check.py            quick: Python, tests, build, the smoke runs (a minute or two)
    python tools/check.py --full     and more runs, and episode 7's bases made again from the ROM (tools/gbc/rebuild.py
                                     check: a quarter of an hour)
    python tools/check.py --accept   the runs' pictures taken as the good ones from now on (after a change meant to
                                     change them, looked at first)
    python tools/check.py --menus    and the screens between the levels, one at a time (key-driven: on a quiet computer)
    python tools/check.py --install-hook   run the quick checks before every git push (.git/hooks/pre-push)

The game is built in build/dev (tools/build_tree.bat on Windows; on others the tree must be configured) and run from
build/check/run (the game writes its settings where it runs). Each run's picture of frame SHOT is compared with the last
accepted one in build/check/good: a run that differs more than a little (MAX_CHANGED of its pixels by more than
PIXEL_STEP) fails, its picture and the difference left in build/check/new. Nothing goes to the repository.
"""
import argparse
import compileall
import glob
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = os.path.join(ROOT, 'build', 'dev')  # (--tree: another)
CHECK = os.path.join(ROOT, 'build', 'check')
FRAMES = 600         # each run's length (frames)
SHOT = 450           # the frame compared
PIXEL_STEP = 24      # a pixel counts as changed past this (0-255, any channel)
MAX_CHANGED = 0.002  # a run fails past this share of its pixels changed

# name: environment (each with TYR3D_START a level of an episode, the autopilot and no damage, as tools/sweep.sh)
QUICK = {
    'tyrian_3d': dict(TYR3D_START='1:3'),
    'tyrian_2d': dict(TYR3D_START='1:3', TYR3D_2D='1'),
    'ep7_tyrian_3d': dict(TYR3D_START='7:2'),
}
FULL = {
    'ep6_digsite_3d': dict(TYR3D_START='6:2'),
    'ep7_asteroid_2d': dict(TYR3D_START='7:4', TYR3D_2D='1'),
    'savara_3d': dict(TYR3D_START='1:10'),
    'twin_3d': dict(TYR3D_START='1:3', TYR3D_MODE='twin'),
    'jukebox': dict(TYR3D_JUKEBOX='1'),
}
# The levels --full flies with tools/reach.py: straight on, from the side, with a boss the maps could cover.
REACH = ('1:3', '6:13', '6:21')
# The fights --full flies with tools/bosses.py: a tall boss with one piece to hurt (IXMUCANE's core), one whose level clears
# the screen before it (TORM).
FIGHTS = ('7', '10')
# Runs whose pictures change from run to run by themselves (the jukebox's orrery turns with the clock: about 11% of
# its pixels between two runs of one build): this share of their pixels may change, so only a broken screen fails.
LOOSE = {'jukebox': 0.3}
# The screens between the levels (--menus), driven by keys (TYR3D_TEST_KEYS; TYR3D_DUMP_KEYS: a dump after each key
# taken), each stopped after so many seconds with at least so many dumps. Their keys are timed by the clock, so a
# computer busy with other work can lose them: not in --full, run them on a quiet one.
TO_SETTINGS = ('60:Space,9000:Down,2500:Down,2500:Down,2500:Down,2500:Return,7000:Tab,3000:Tab,3000:Tab,3000:Tab,3000:Tab,'
               '3000:Tab,3000:Down')  # (Extras, the seventh tab)
MENUS = {
    'menu_extras': dict(_menu=120, _dumps=13, TYR3D_DUMP_KEYS='1', TYR3D_TEST_KEYS=TO_SETTINGS),
    'menu_extras_dev': dict(_menu=120, _dumps=13, TYR3D_DUMP_KEYS='1', TYR3D_TEST_KEYS=TO_SETTINGS, TYR3D_DEV='1'),
    'menu_gallery': dict(_menu=60, _dumps=2, TYR3D_DUMP_KEYS='1', TYR3D_TEST_KEYS='60:Space,9000:Down', TYR3D_UI_GALLERY='1'),
    'menu_rogue': dict(_menu=60, _dumps=1, TYR3D_DUMP_EVERY='10', TYR3D_ROGUE='menu'),
}

failed = []


def step(name, ok, detail=''):
    print(f"{'ok  ' if ok else 'FAIL'} {name}{': ' + detail if detail else ''}", flush=True)
    if not ok:
        failed.append(name)


def python_tools():
    """Every tool compiles (a syntax error anywhere fails)."""
    quiet = compileall.compile_dir(os.path.join(ROOT, 'tools'), quiet=2, force=False,
                                   rx=__import__('re').compile(r'[\\/](external|upscale|__pycache__)[\\/]'))
    step('python tools compile', bool(quiet))
    r = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', os.path.join(ROOT, 'tools', 'lib')],
                       capture_output=True, text=True)
    step('tools/lib tests', r.returncode == 0, r.stderr.strip().splitlines()[-1] if r.stderr.strip() else '')
    if r.returncode:
        print(r.stderr)


def models():
    """Every model the game's rules name is there, and none has more materials than the game's loader keeps (15:
    render_gpu_internal.h palette_index[16]; the parts past that were not drawn, with no error)."""
    import json
    import struct
    folder = os.path.join(ROOT, 'assets', 'models')
    over, missing = [], []
    for base, _, files in os.walk(folder):
        for name in files:
            if not name.endswith('.glb'):
                continue
            with open(os.path.join(base, name), 'rb') as f:
                f.seek(12)
                size, kind = struct.unpack('<II', f.read(8))
                count = len(json.loads(f.read(size)).get('materials', [])) if kind == 0x4E4F534A else 0
            if count > 15:
                over.append(f'{name} ({count})')
    with open(os.path.join(folder, 'models.cfg'), encoding='utf-8', errors='replace') as f:
        for line in f:
            part = line.split('#')[0].split()
            if len(part) >= 3 and part[0] == 'model' and part[2] != 'none' and not os.path.exists(os.path.join(folder, part[2])):
                missing.append(part[2])
    step('models: 15 materials at most', not over, ', '.join(over[:8]))
    step('models: every file of models.cfg is there', not missing, ', '.join(missing[:8]))


def exe():
    return os.path.join(TREE, 'tyrian3d.exe' if os.name == 'nt' else 'tyrian3d')


def build():
    if os.name == 'nt':
        cmd = ['cmd', '/c', os.path.join(ROOT, 'tools', 'build_tree.bat'), os.path.relpath(TREE, ROOT).replace(os.sep, '/')]
    else:
        cmd = ['cmake', '--build', TREE, '-j', str(os.cpu_count() or 4)]
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    errors = [ln for ln in (r.stdout + r.stderr).splitlines() if ' error' in ln.lower() or 'FAILED' in ln]
    step(f'build {os.path.relpath(TREE, ROOT)}', r.returncode == 0, f'{time.time() - t:.0f} s' if r.returncode == 0 else '\n  '.join(errors[:15]))
    return r.returncode == 0


def run(name, extra):
    """One run of the game: (ended as it should, its log's last lines, the picture of frame SHOT or None)."""
    folder = os.path.join(CHECK, 'run', name)
    shutil.rmtree(folder, ignore_errors=True)
    shots = os.path.join(folder, 'shots')
    os.makedirs(shots)
    env = dict(os.environ, SDL_AUDIO_DRIVER='dummy', TYR3D_WINDOWED='1', TYR3D_WINDOW_SIZE='640x400',
               TYR3D_AUTOPILOT='1', TYR3D_GODMODE='1', TYR3D_SEED='1', TYR3D_EXIT_AFTER=str(FRAMES),
               TYR3D_DUMP_DIR=shots.replace('\\', '/'), TYR3D_DUMP_FROM=str(SHOT), TYR3D_DUMP_EVERY=str(SHOT))  # (a dump at each multiple of EVERY from FROM on: SHOT alone)
    menu = extra.get('_menu')  # (a menu run: MENUS)
    if menu:
        for k in ('TYR3D_AUTOPILOT', 'TYR3D_GODMODE', 'TYR3D_EXIT_AFTER', 'TYR3D_DUMP_FROM', 'TYR3D_DUMP_EVERY'):
            env.pop(k, None)
    env.update({k: v for k, v in extra.items() if not k.startswith('_')})
    log = os.path.join(folder, 'log.txt')
    with open(log, 'w') as f:
        try:
            # (-x: no Christmas, whose question would stop each run at its first screen in December)
            r = subprocess.run([exe(), '-x'], cwd=folder, env=env, stdout=f, stderr=subprocess.STDOUT, timeout=menu or 300)
            code = r.returncode
        except subprocess.TimeoutExpired:
            code = 'stopped' if menu else 'timeout'
    text = open(log, errors='ignore').read()
    pics = sorted(glob.glob(os.path.join(shots, 'frame_*.bmp')))
    if menu:
        # (its screens wait for keys and draw nothing meanwhile, so it never reaches an end of its own: stopped after
        # its time, its last dump is its picture)
        ok = len(pics) >= extra['_dumps']
        return ok, f'{len(pics)} dumps' + ('' if ok else f" of {extra['_dumps']} (a computer too busy?)"), pics[-1] if pics else None
    ok = code == 0 and 'exiting after' in text
    return ok, f'exit {code}' + ('' if ok else ': ' + ' | '.join(text.strip().splitlines()[-3:])), pics[0] if pics else None


def compare(name, pic, accept, dry=False):
    """The picture against the last good one (none yet: it becomes the good one); dry: nothing written."""
    from PIL import Image, ImageChops
    good = os.path.join(CHECK, 'good', name + '.png')
    new = Image.open(pic).convert('RGB')
    if dry and not os.path.exists(good):
        return True, ''
    if accept or not os.path.exists(good):
        os.makedirs(os.path.dirname(good), exist_ok=True)
        new.save(good)
        return True, 'taken as the good picture'
    old = Image.open(good).convert('RGB')
    if old.size != new.size:
        return False, f'size {new.size} (good {old.size})'
    diff = ImageChops.difference(old, new)
    hist = diff.convert('L').point(lambda v: 255 if v > PIXEL_STEP else 0).histogram()
    share = hist[255] / (new.size[0] * new.size[1])
    if share <= LOOSE.get(name, MAX_CHANGED):
        return True, f'{share:.2%} changed'
    if dry:
        return False, ''
    os.makedirs(os.path.join(CHECK, 'new'), exist_ok=True)
    new.save(os.path.join(CHECK, 'new', name + '.png'))
    diff.point(lambda v: min(255, v * 4)).save(os.path.join(CHECK, 'new', name + '_diff.png'))
    return False, f'{share:.2%} of its pixels changed (build/check/new/{name}.png, _diff.png)'


def runs(which, accept, jobs):
    with ThreadPoolExecutor(jobs) as ex:
        results = list(ex.map(lambda kv: (kv[0],) + run(*kv), which.items()))
    for name, ok, detail, pic in results:
        # (A run among others may go its own way: the game keeps to real time, and SAVARA's autopilot flew another
        # course under the load of four at once, 2026-12-04. One that differs, or is about to be taken as the good one,
        # is run again alone.)
        if ok and pic and (accept or not compare(name, pic, False, dry=True)[0]):
            ok, detail, pic = run(name, which[name])
            detail += ' (run again alone)'
        step(f'run {name}', ok, detail)
        if ok and pic:
            same, said = compare(name, pic, accept)
            step(f'picture {name}', same, said)
        elif ok:
            step(f'picture {name}', False, 'no frame dumped')


def episode7():
    # (Once, 2026-12-04, it ended with an error and no level named, right after a full check's runs; alone it passed:
    # a level that differs fails at once, an error is tried again with fewer processes, and its last lines are shown.)
    for jobs in (8, 4):
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'gbc', 'rebuild.py'), 'check', '--jobs', str(jobs)],
                           cwd=ROOT, capture_output=True, text=True)
        lines = [ln for ln in r.stdout.splitlines() if 'NOT' in ln or 'not made' in ln]
        if r.returncode == 0 or lines:
            break
        lines = (r.stderr.strip() or r.stdout.strip()).splitlines()[-4:]
    step('episode 7 bases as the sources make them', r.returncode == 0, '; '.join(lines[:6]))


def reach():
    # (every enemy hit from the moment it shows, no boss hidden by a map or without a checkpoint; and the weapons'
    # shots to the window's end: tools/reach.py, a few levels of its hundred)
    out = os.path.join(CHECK, 'reach')
    for name, args in (('enemies hit as they show', ['enemies', *REACH]), ('weapons reach the window\'s end', ['weapons'])):
        shutil.rmtree(out, ignore_errors=True)
        r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'reach.py'), *args, '--tree', os.path.relpath(TREE, ROOT), '--out', out],
                           cwd=ROOT, capture_output=True, text=True)
        said = [ln.strip() for ln in (r.stdout + r.stderr).splitlines()]
        step(name, r.returncode == 0, said[-1] if r.returncode == 0 and said else '\n  '.join(said[-8:]))
    shutil.rmtree(out, ignore_errors=True)
    r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'bosses.py'), 'fly', *FIGHTS, '--ticks', '14000', '--jobs', '2',
                        '--tree', os.path.relpath(TREE, ROOT), '--out', out], cwd=ROOT, capture_output=True, text=True)
    step('bosses of the HOARDs can be beaten', r.returncode == 0, '\n  '.join((r.stdout + r.stderr).splitlines()[-4:]))
    shutil.rmtree(out, ignore_errors=True)


def install_hook():
    hook = os.path.join(ROOT, '.git', 'hooks', 'pre-push')
    with open(hook, 'w', newline='\n') as f:
        f.write('#!/bin/sh\n# tools/check.py --install-hook: the quick checks before a push (git push --no-verify skips '
                'them)\nexec python tools/check.py\n')
    os.chmod(hook, 0o755)
    print(f'{hook}: the quick checks run before every push')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--full', action='store_true')
    ap.add_argument('--accept', action='store_true')
    ap.add_argument('--menus', action='store_true', help='also the screens between the levels (MENUS)')
    ap.add_argument('--install-hook', action='store_true')
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--tree', help='the build tree to build and run (default build/dev)')
    a = ap.parse_args()
    global TREE
    if a.tree:
        TREE = os.path.join(ROOT, a.tree)
    if a.install_hook:
        return install_hook()
    t = time.time()
    python_tools()
    models()
    if build():
        runs(dict(QUICK, **(FULL if a.full else {})), a.accept, a.jobs)
        if a.menus:
            runs(MENUS, a.accept, 1)  # (one at a time: their keys keep to the clock)
        if a.full:
            reach()
    if a.full:
        episode7()
    print(f"\n{'all checks passed' if not failed else f'{len(failed)} failed: ' + ', '.join(failed)} "
          f"({time.time() - t:.0f} s)")
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
