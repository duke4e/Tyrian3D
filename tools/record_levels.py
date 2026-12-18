"""Every level as a video, two ways side by side in one picture (the user, 2026-12-18: "svaki level ... u 2d i 3d stanju, tako
da ih mogu side by side usporediti", the GBC levels "3d iz naše igre, a 2d iz emulatora").

    python tools/record_levels.py [--out D:/TyrianVideos] [--jobs 3] [--only 1:5,7:2,gbc:3] [--list]

* Episodes 1-6 (and the custom ones): the game's 2D view on the left, its 3D view on the right (build/dev, TYR3D_2D), the ship
  weaving and firing under the autopilot in god mode, until the level is over (a boss that lives on: TYR3D_RECORD_BOSS_TICKS).
* Episode 7 (the GBC levels, tools/gbc/review_shots.py flies them): the GBC original in the tools' emulator on the left, the
  game's 3D view on the right; both with the ship kept out of the way and never firing, so every enemy lives.

The game writes its own video (TYR3D_RECORD, devtools.c: raw frames to ffmpeg, NVENC), 960 x 600 at 35 frames a second, faster than
real time (TYR3D_TURBO). The two timelines are the same level, not the same frame for frame (TYR3D_2D changes the autopilot's run).
Finished videos are skipped on the next run; the intermediate files are deleted. Games run at below normal priority.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
EXE = os.path.join(ROOT, 'build', 'dev', 'tyrian3d.exe' if os.name == 'nt' else 'tyrian3d')
BELOW_NORMAL = 0x4000 if os.name == 'nt' else 0
FONT = 'C\\:/Windows/Fonts/arialbd.ttf'
MAX_PC = 45000        # frames: no level is longer (35 a second)
BOSS_TICKS_PC = 2800  # ticks after a boss bar shows (ep 1-6: a boss the weak ship cannot kill)
BOSS_TICKS_GBC = 1800  # (episode 7: a boss nobody shoots)
MAX_GBC = 24000       # emulator frames (60 a second)
BOSS_GBC = 1200       # ... after the boss's loop first goes back
TURBO = '4'
FILTER_FONT = f"fontfile='{FONT}':fontcolor=white:fontsize=26:box=1:boxcolor=black@0.55:boxborderw=6:x=12:y=12"

log_lock = threading.Lock()


def say(*a):
    with log_lock:
        print(time.strftime('%H:%M:%S'), *a, flush=True)


def safe(name):
    return ''.join(c if c.isalnum() else '_' for c in name.strip()).strip('_') or 'level'


def pc_jobs():
    out = subprocess.run([sys.executable, os.path.join(HERE, 'levels.py')], capture_output=True, text=True, cwd=ROOT,
                         check=True).stdout
    jobs = []
    for line in out.splitlines():
        start, _, name = line.partition(' ')
        ep = start.split(':')[0]
        if ep == '7':
            continue
        jobs.append(dict(kind='pc', start=start, name=name, key=start,
                         file=f"{'ep' + ep if ep.isdigit() else ep}/{start.replace(':', '_')}_{safe(name)}.mp4"))
    return jobs


def gbc_jobs():
    src = os.path.join(ROOT, 'data', 'gbc', 'episode7')
    ep = json.load(open(os.path.join(src, 'episode.json'), encoding='utf-8'))
    jobs = []
    for i, st in enumerate(ep['stages']):
        level = json.load(open(os.path.join(src, 'levels', st['slug'] + '.json'), encoding='utf-8'))
        jobs.append(dict(kind='gbc', stage=i, gbc=level['gbc'], name=level['name'], key=f'gbc:{i}',
                         start=f'7:{2 * i + 1}', file=f"ep7_gbc/{i + 1:02d}_{safe(level['name'])}.mp4"))
    return jobs


def run_game(job, way, work, ghost):
    """The game records `way` ('2d'/'3d') of the level into work/<way>.mkv; True if a video came."""
    run = os.path.join(work, 'run_' + way)
    os.makedirs(run, exist_ok=True)
    video = os.path.join(work, way + '.mkv')
    env = dict(os.environ, SDL_AUDIO_DRIVER='dummy', TYR3D_WINDOWED='1', TYR3D_WINDOW_SIZE='960x600',
               TYR3D_START=job['start'], TYR3D_AUTOPILOT='ghost' if ghost else 'aim', TYR3D_GODMODE='1',
               TYR3D_TURBO=TURBO, TYR3D_RECORD=video.replace('\\', '/'), TYR3D_EXIT_AFTER=str(MAX_PC),
               TYR3D_RECORD_BOSS_TICKS=str(BOSS_TICKS_GBC if ghost else BOSS_TICKS_PC), TYR3D_LOG_BOSS='1')
    if not ghost:
        env['TYR3D_WEAPONS'] = '51,53,11'
    if way == '2d':
        env['TYR3D_2D'] = '1'
    with open(os.path.join(work, way + '.txt'), 'w') as fo:
        p = subprocess.Popen([EXE, '-x'], cwd=run, env=env, stdout=fo, stderr=subprocess.STDOUT,
                             creationflags=BELOW_NORMAL)
        p.wait()
    shutil.rmtree(run, ignore_errors=True)
    return os.path.exists(video) and os.path.getsize(video) > 100000


def record_gbc(job, work):
    """The emulator's picture of the level into work/gbc.mkv (160 x 144, 60 a second)."""
    sys.path.insert(0, os.path.join(HERE, 'gbc'))
    import extract as X
    from PIL import Image
    video = os.path.join(work, 'gbc.mkv')
    ff = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '160x144',
                           '-r', '60', '-i', '-', '-c:v', 'libx264', '-crf', '8', '-preset', 'veryfast', '-pix_fmt',
                           'yuv420p', video], stdin=subprocess.PIPE, creationflags=BELOW_NORMAL)
    g, bank, init, c = X.start_level(job['gbc'])
    g.write(0xd92a, 1)  # (Normal)
    prev, loop_at = 0, None
    for f in range(MAX_GBC):
        g.write(0xd8da, 8)
        g.write(0xd8dd, 4)
        g.write(0xd8de, 128)  # (the ship in the bottom left corner, as boss_rom.py keeps it)
        g.run(1, 0)
        ff.stdin.write(Image.fromarray(g.frame()).convert('RGB').tobytes())
        clock = g.read(0xc439) << 8 | g.read(0xc43a)
        if loop_at is None and clock < prev:
            loop_at = f
        prev = clock
        if g.read(0xc42d) or (loop_at is not None and f - loop_at >= BOSS_GBC):
            break
    ff.stdin.close()
    ff.wait()
    return f


def compose(left, right, out, labels, shortest, gbc_left):
    tmp = out + '.part.mp4'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if gbc_left:
        graph = (f"[0:v]fps=60,scale=800:720:flags=neighbor,drawtext=text='{labels[0]}':{FILTER_FONT}[a];"
                 f"[1:v]fps=60,scale=1152:720:flags=bicubic,drawtext=text='{labels[1]}':{FILTER_FONT}[b];"
                 f"[a][b]hstack=inputs=2:shortest={shortest},fps=60[v]")
        rate = '60'
    else:
        graph = (f"[0:v]drawtext=text='{labels[0]}':{FILTER_FONT}[a];[1:v]drawtext=text='{labels[1]}':{FILTER_FONT}[b];"
                 f"[a][b]hstack=inputs=2:shortest={shortest}[v]")
        rate = '35'
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', left, '-i', right, '-filter_complex', graph, '-map', '[v]', '-r', rate,
           '-c:v', 'h264_nvenc', '-preset', 'p5', '-cq', '25', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp]
    subprocess.run(cmd, check=True, creationflags=BELOW_NORMAL)
    os.replace(tmp, out)


def do_job(job, out):
    final = os.path.join(out, job['file'])
    if os.path.exists(final):
        return 'skipped'
    work = os.path.join(out, '_work', safe(job['key']))
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work, exist_ok=True)
    t0 = time.time()
    try:
        if job['kind'] == 'pc':
            ok3 = run_game(job, '3d', work, False)
            ok2 = run_game(job, '2d', work, False)
            if not (ok2 and ok3):
                return f"FAILED (2d {ok2}, 3d {ok3}), see {work}"
            compose(os.path.join(work, '2d.mkv'), os.path.join(work, '3d.mkv'), final, ('2D', '3D'), 0, False)
        else:
            if not run_game(job, '3d', work, True):
                return f'FAILED (3d), see {work}'
            frames = record_gbc(job, work)
            compose(os.path.join(work, 'gbc.mkv'), os.path.join(work, '3d.mkv'), final, ('GBC', '3D'), 1, True)
    except Exception as e:  # keep the other levels going
        return f'FAILED ({e!r}), see {work}'
    shutil.rmtree(work, ignore_errors=True)
    return f'done in {time.time() - t0:.0f} s, {os.path.getsize(final) / 1e6:.0f} MB'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='D:/TyrianVideos')
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--only', help='comma-separated keys: <episode>:<section> or gbc:<stage index>')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    jobs = gbc_jobs() + pc_jobs()
    if a.only:
        want = set(a.only.split(','))
        jobs = [j for j in jobs if j['key'] in want]
    if a.list:
        for j in jobs:
            print(j['key'], j['name'], '->', j['file'])
        return
    os.makedirs(a.out, exist_ok=True)
    results = {}

    def go(j):
        say('start', j['key'], j['name'])
        r = do_job(j, a.out)
        say(j['key'], j['name'], r)
        results[j['key']] = r

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(go, jobs))
    failed = {k: v for k, v in results.items() if v.startswith('FAILED')}
    say(f'{len(results) - len(failed)} of {len(results)} levels ok', failed or '')


if __name__ == '__main__':
    main()
