#!/usr/bin/env python3
"""Pictures of given moments of a level, for looking at what a change did (needs PIL).

usage: python tools/shot.py <out dir> <episode:section> <frame>[,<frame>...] [--2d] [--fps 60]
           [--size 1280x800] [--tree build/dev] [--tag name] [--objects] [VAR=value ...]

One run of the game: the level runs unseen but for the ticks shortly before each frame (TYR3D_SHOTS), and each is
kept as <out dir>/<tag>_f<frame>.png (tag: e<episode>s<section>, with _2d). The frames are dump frames, the ticks
the level has shown; --fps 60 takes them as frames of a 60 fps video (the QA videos of episode 7; the PC episodes'
are 35 fps, a frame a tick). The autopilot plays with no damage and seed 1, as tools/check.py's runs, so a frame is
the same picture every time. --objects also writes <tag>_f<frame>.txt: the models in the picture and where
(TYR3D_LOG_OBJECTS). VAR=value: more switches for the game (TYR3D_AUTOPILOT=park, TYR3D_DIFFICULTY=3 ...).
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


def exe(tree):
    return os.path.join(ROOT, tree, 'tyrian3d.exe' if os.name == 'nt' else 'tyrian3d')


def game_run(tree, env, folder, timeout=300):
    """Runs the game in `folder` (its settings and saves stay there) with `env` over the checks' switches; its log.
    A run that has said it is leaving and still stands a few seconds later is stopped: beside another run of the
    game the process sometimes doesn't end (2026-12-19: two runs waited out their whole time with their pictures
    long written)."""
    os.makedirs(folder, exist_ok=True)
    full = dict(os.environ, SDL_AUDIO_DRIVER='dummy', TYR3D_WINDOWED='1', TYR3D_SEED='1')
    full.update(env)
    log = os.path.join(folder, 'log.txt')
    with open(log, 'w') as f:
        # (-x: no Christmas, whose question would stop a run at its first screen in December)
        p = subprocess.Popen([exe(tree), '-x'], cwd=folder, env=full, stdout=f, stderr=subprocess.STDOUT)
        end = time.time() + timeout
        leaving = None
        while p.poll() is None and time.time() < end:
            time.sleep(0.5)
            if leaving is None and 'devtools: exiting after' in open(log, errors='ignore').read()[-400:]:
                leaving = time.time()
            if leaving is not None and time.time() - leaving > 4:
                break
        if p.poll() is None:
            p.kill()
            p.wait()
    return open(log, errors='ignore').read()


def to_png(bmp, png, width=None):
    from PIL import Image
    im = Image.open(bmp).convert('RGB')
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(png)
    return png


def shots(out, start, frames, tree='build/dev', size='1280x800', two_d=False, extra=None, tag=None, objects=False,
          work=None, timeout=420):
    """The frames of a level as PNGs, in one run: {frame: path}; a frame the run never showed (the level ended before
    it) is not there."""
    tag = tag or 'e' + start.replace(':', 's') + ('_2d' if two_d else '')
    frames = sorted(set(frames))
    folder = tempfile.mkdtemp(prefix='shot_', dir=work)
    made = {}
    try:
        env = dict(TYR3D_START=start, TYR3D_AUTOPILOT='1', TYR3D_GODMODE='1', TYR3D_WINDOW_SIZE=size,
                   TYR3D_DUMP_DIR=folder.replace('\\', '/'), TYR3D_SHOTS=','.join(map(str, frames)))
        if two_d:
            env['TYR3D_2D'] = '1'
        if objects:
            env['TYR3D_LOG_OBJECTS'] = '1'
        env.update(extra or {})
        log = game_run(tree, env, folder, timeout)
        os.makedirs(out, exist_ok=True)
        for frame in frames:
            bmp = os.path.join(folder, f'frame_{frame:06d}.bmp')
            if not os.path.exists(bmp):
                continue
            made[frame] = to_png(bmp, os.path.join(out, f'{tag}_f{frame}.png'))
            if objects:
                lines = [ln for ln in log.splitlines() if ln.startswith(f'object: frame {frame} ')]
                with open(os.path.join(out, f'{tag}_f{frame}.txt'), 'w') as f:
                    f.write('\n'.join(lines) + '\n')
        return made
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def main():
    args = sys.argv[1:]
    opts = dict(size='1280x800', tree='build/dev', fps='35', tag=None)
    flags = {'--2d': False, '--objects': False}
    extra = {}
    plain = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in flags:
            flags[a] = True
        elif a.startswith('--') and a[2:] in opts:
            i += 1
            opts[a[2:]] = args[i]
        elif '=' in a and a.split('=', 1)[0].isupper():
            k, v = a.split('=', 1)
            extra[k] = v
        else:
            plain.append(a)
        i += 1
    if len(plain) != 3:
        sys.exit(__doc__)
    out, start, frames = plain
    frames = [round(int(f) * 35 / int(opts['fps'])) for f in frames.split(',')]
    made = shots(out, start, frames, opts['tree'], opts['size'], flags['--2d'], extra, opts['tag'], flags['--objects'])
    for f in frames:
        print(made.get(f) or f'{start} frame {f}: no picture (the level ended before it?)')


if __name__ == '__main__':
    main()
