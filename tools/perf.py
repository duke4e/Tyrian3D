"""How fast a level runs, on this PC or on the Steam Machine: each frame shown and what it took (TYR3D_PERF_LOG), and what
the GPU's time goes to (the renderer's cost log).

    python tools/perf.py [--machine] <episode:section>[@<tick>] ... [--ticks N] [--cost] [--cfg FILE] [--tree build/dev]
                         [--out DIR] [VAR=value ...]
    python tools/perf.py [--machine] --sweep [<episode:section> ...] [--turbo N]

Plays each level from its start, or unseen until <tick> (TYR3D_SKIP_TO), for N ticks shown (default 700: 20 s) with the
autopilot and no damage, and prints a line for it: the frames a second, the share of them that came late (over 17.5 ms
after the one before), the middle and the 99th hundredth of the time between frames, what the CPU took of a frame
(presenting less the canvas, which waits for the window's next picture) and the slowest second. With --cost each frame is drawn alone and
timed (BTBH_GPU_COST_LOG): the GPU's time and its parts, the middle ones, the dearest first; the frames a second mean
nothing then.

--sweep: each level (all of them, if none is named) from start to end, one tick in --turbo shown, for the GPU's time over
it: its middle, the 95th hundredth, and where in the level (its clock) the dearest stretch is; the dearest level first.

On this PC the game runs in a 3840x2160 window with the settings of --cfg. --machine runs it on the Steam Machine
(tools/deploy_machine.py's host and key) as Steam does, full screen under Proton, from a folder and library entry of its
own ("Tyrian3D_perf", made of links to the deployed game's files, with a copy of its settings): the player's settings and
saves aren't touched. It runs only while nothing else plays there. --remove takes that folder and entry away again.
"""
import argparse
import json
import os
import re
import shlex
import statistics
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
GAME = 'Tyrian3D_perf'
STEAM_UI = 769  # (the app gamescope shows while no game runs)


def percentile(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(len(v) * p))] if v else 0


def read_perf(text, skip=20):
    lines = text.strip().splitlines()
    if not lines:
        return []
    names = lines[0].split()
    rows = [dict(zip(names, map(float, ln.split()))) for ln in lines[1:] if len(ln.split()) == len(names)]
    return rows[skip:]  # (the first ones make pipelines and textures)


def report(name, text, log, cost):
    rows = read_perf(text)
    if not rows:
        print(f'{name:12} no frames shown')
        return
    t = [r['interval'] for r in rows]
    cpu = [r['present'] - r['acquire'] for r in rows]
    seconds, worst, at = 0, None, 0
    n = 0
    for r in rows:
        seconds += r['interval'] / 1000
        n += 1
        if seconds >= 1:
            if worst is None or n / seconds < worst:
                worst, at = n / seconds, r['tick']
            seconds, n = 0, 0
    if not cost:
        print(f'{name:12} {1000 * len(t) / sum(t):5.1f} fps, late {100 * sum(x > 17.5 for x in t) / len(t):4.1f} %, '
              f'interval {statistics.median(t):5.2f} / {percentile(t, .99):5.2f} ms, cpu {statistics.median(cpu):5.2f} / '
              f'{percentile(cpu, .99):5.2f}, encode {statistics.median(r["encode"] for r in rows):5.2f}, '
              f'wait {statistics.median(r["acquire"] for r in rows):5.2f}, worst second {worst or 0:4.1f} fps at tick {at:.0f}, '
              f'draws {statistics.median(r["draws"] for r in rows):.0f}', flush=True)
        return
    parts, whole, tris = {}, [], []
    for ln in log.splitlines():
        if ln.startswith('BTBH_GPU_COST gpu_ms'):
            values = dict(re.findall(r'(\w+)=(-?[\d.]+)', ln))
            if values.get('split') == '0':
                whole.append(float(values['gpu_ms']))
            else:
                for k, v in values.items():
                    if k.endswith('_ms') and k != 'gpu_ms':
                        parts.setdefault(k[:-3], []).append(float(v))
            tris.append(int(values.get('main_other_tris', 0)) + int(values.get('shadow_other_tris', 0)))
        elif ln.startswith('BTBH_GPU_COST_PASSES'):
            for k, v in re.findall(r'(\w+)_ms=(-?[\d.]+)', ln):
                if k not in ('gpu', 'floor'):
                    parts.setdefault('.' + k, []).append(float(v))
    whole, tris = whole[5:], tris[5:]
    mid = sorted(((statistics.median(v), k) for k, v in parts.items()), reverse=True)
    print(f'{name:12} gpu {statistics.median(whole):6.2f} ms, 95 % under {percentile(whole, .95):6.2f}, most {max(whole):6.2f}; '
          f'triangles {statistics.median(tris) / 1000:.0f}k; ' + ', '.join(f'{k} {v:.2f}' for v, k in mid if v >= 0.05), flush=True)


def sweep_line(name, perf, log):
    """(the 95th hundredth of the GPU's time, the line for the level)"""
    rows = read_perf(perf, 0)
    costs = [dict(re.findall(r'(\w+)=(-?[\d.]+)', ln)) for ln in log.splitlines() if ln.startswith('BTBH_GPU_COST ')]
    # (the frames without draws are the screens before the level; the log and the frames shown end together)
    costs = [c for c in costs if int(c.get('main_other_draws', 0)) > 0]
    n = min(len(rows), len(costs))
    both = [(float(c['gpu_ms']), r) for r, c in zip(rows[len(rows) - n:], costs[len(costs) - n:]) if c['split'] == '0'][10:]
    if len(both) < 12:
        return 0, f'{name:12} {len(both)} frames'
    ms = [m for m, _ in both]
    runs = [(statistics.median(ms[i:i + 9]), both[i + 4][1]) for i in range(len(ms) - 8)]
    top, row = max(runs, key=lambda x: x[0])
    return percentile(ms, .95), (f'{name:12} gpu {statistics.median(ms):6.2f} ms, 95 % under {percentile(ms, .95):6.2f}, dearest stretch '
                                 f'{top:6.2f} at clock {row["clock"]:.0f} ({row["draws"]:.0f} draws)')


def level_env(level, ticks, cost, extra):
    start, _, tick = level.partition('@')
    first = int(tick or 0)
    env = dict(TYR3D_START=start, TYR3D_AUTOPILOT='1', TYR3D_GODMODE='1', TYR3D_SEED='1', TYR3D_NO_MOUSE='1',
               TYR3D_PERF_LOG='perf.txt', TYR3D_LOG_FILE='log.txt', TYR3D_EXIT_AFTER=str(first + ticks))
    if first:
        env['TYR3D_SKIP_TO'] = str(first)
    if cost:
        env.update(BTBH_GPU_COST_LOG='1', BTBH_GPU_COST_PASSES='1')
    env.update(extra)
    return env


def run_here(level, a, extra):
    folder = os.path.join(a.out, 'here')
    os.makedirs(folder, exist_ok=True)
    for f in ('perf.txt', 'log.txt'):
        if os.path.exists(os.path.join(folder, f)):
            os.remove(os.path.join(folder, f))
    if a.cfg:
        with open(a.cfg, 'rb') as src, open(os.path.join(folder, 'opentyrian.cfg'), 'wb') as dst:
            dst.write(src.read())
    env = dict(os.environ, SDL_AUDIO_DRIVER='dummy', TYR3D_WINDOWED='1', TYR3D_WINDOW_SIZE='3840x2160')
    env.update(level_env(level, a.ticks, a.cost, extra))
    subprocess.run([os.path.join(ROOT, a.tree, 'tyrian3d.exe' if os.name == 'nt' else 'tyrian3d'), '-x'], cwd=folder, env=env,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    return [open(os.path.join(folder, f), errors='ignore').read() for f in ('perf.txt', 'log.txt')]


class Machine:
    def __init__(self, tree):
        import deploy_machine as D
        config = D.load_config()
        self.D = D
        self.tools = D.Tools(D.find_client(None))
        self.device = D.Device(self.tools, config['host'], config['login'], False)
        self.dir = f'/home/{config["login"]}/devkit-game/{GAME}'
        self.tree = tree

    def ssh(self, command, check=True):
        return self.device.ssh(command, check=check).stdout

    def app(self):
        out = self.ssh('xprop -root -display :0 GAMESCOPE_FOCUSED_APP', check=False)
        m = re.search(r'= (\d+)', out)
        return int(m.group(1)) if m else 0

    def prepare(self):
        busy = self.ssh("pgrep -af '[.]exe' | grep -v pgrep | head -5", check=False).strip()
        if self.app() not in (0, STEAM_UI) or busy:
            raise self.D.Stop(f'Something is running on the Steam Machine (app {self.app()}): {busy[:200]}')
        self.ssh(f'cd ~/devkit-game && if [ ! -d {GAME} ]; then cp -al Tyrian3D {GAME}; fi && cd {GAME} && '
                 'rm -rf *.cfg *.sav name.txt tyrian3d-sides && cp ../Tyrian3D/opentyrian.cfg ../Tyrian3D/tyrian.cfg .')
        exe = os.path.join(ROOT, self.tree, 'tyrian3d.exe')
        stage = os.path.join(ROOT, 'build', 'machine', 'perf')
        os.makedirs(stage, exist_ok=True)
        with open(exe, 'rb') as src, open(os.path.join(stage, 'tyrian3d.exe'), 'wb') as dst:
            dst.write(src.read())
        from pathlib import Path
        self.device.rsync(Path(stage), self.dir, delete=False)
        shaders = os.path.join(ROOT, self.tree, 'shaders')
        if os.path.isdir(shaders):
            self.device.rsync(Path(shaders), self.dir + '/shaders', delete=False)
        self.shortcut()

    def shortcut(self):
        parms = {'gameid': GAME, 'directory': self.dir, 'argv': ['tyrian3d.exe', '-x'], 'env': {}, 'force_appid': '', 'lepton_args': '',
                 'settings': {'steam_play': '1', 'steam_play_debug': '0', 'compat_tool': 'proton-experimental'}}
        r = self.device.utils('steam-client-create-shortcut', f'--parms {shlex.quote(json.dumps(parms))}')
        if r.get('error'):
            raise self.D.Stop(f'The library entry failed: {r["error"]}')

    def run(self, level, a, extra):
        env = level_env(level, a.ticks, a.cost, extra)
        text = ''.join(f'{k}={v}\n' for k, v in env.items())
        self.ssh(f'cd {self.dir} && rm -f perf.txt log.txt && printf %s {shlex.quote(text)} > tyrian3d_dev.env')
        self.ssh(f'python3 ~/devkit-utils/steam-devkit-rpc run-game gameid={GAME}')
        self.ssh(f'for i in $(seq 1 {90 + a.ticks // 10}); do sleep 1; if grep -q "devtools: exiting" {self.dir}/log.txt 2>/dev/null; '
                 f"then break; fi; if [ $i -gt 25 ] && ! pgrep -f 'tyrian3d[.]exe' >/dev/null; then break; fi; done; sleep 2; "
                 f"for i in 1 2 3 4 5 6; do pgrep -f 'tyrian3d[.]exe' >/dev/null || break; sleep 1; done", check=False)
        return [self.ssh(f'cat {self.dir}/{f}', check=False) for f in ('perf.txt', 'log.txt')]

    def remove(self):
        print(self.ssh(f'python3 ~/devkit-utils/steamos-delete --delete-title {GAME} 2>&1; rm -f ~/devkit-game/{GAME}-*.json; ls ~/devkit-game', check=False))


def main():
    ap = argparse.ArgumentParser(description='How fast a level runs, here or on the Steam Machine.')
    ap.add_argument('what', nargs='*', help='<episode:section>[@<tick>] and VAR=value')
    ap.add_argument('--machine', action='store_true')
    ap.add_argument('--ticks', type=int, default=700)
    ap.add_argument('--cost', action='store_true')
    ap.add_argument('--cfg')
    ap.add_argument('--tree', default='build/dev')
    ap.add_argument('--out', default=os.path.join(ROOT, 'build', 'perf'))
    ap.add_argument('--keep', action='store_true', help='the exe on the device as it is')
    ap.add_argument('--remove', action='store_true')
    ap.add_argument('--sweep', action='store_true')
    ap.add_argument('--turbo', type=int, default=45)
    a = ap.parse_intermixed_args()
    machine = Machine(a.tree) if a.machine or a.remove else None
    if a.remove:
        machine.remove()
        return 0
    extra = dict(w.split('=', 1) for w in a.what if '=' in w)
    if machine and not a.keep:
        machine.prepare()
    os.makedirs(a.out, exist_ok=True)
    levels = [w for w in a.what if '=' not in w]
    if a.sweep:
        if not levels:
            out = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'levels.py')], capture_output=True, text=True).stdout
            levels = [ln.split()[0] for ln in out.splitlines() if ln.strip()]
        extra = dict(dict(TYR3D_TURBO=str(a.turbo), BTBH_GPU_COST_LOG='1', TYR3D_LEVEL_TICKS='9000'), **extra)
        a.ticks = 9000 // a.turbo
        found = []
        for level in levels:
            try:
                found.append(sweep_line(level, *(machine.run(level, a, extra) if machine else run_here(level, a, extra))))
            except subprocess.TimeoutExpired:
                found.append((0, f'{level}: did not end'))
            print(found[-1][1], flush=True)
        print('\nthe dearest first:')
        for _, line in sorted(found, reverse=True):
            print(line)
        return 0
    for level in levels:
        perf, log = machine.run(level, a, extra) if machine else run_here(level, a, extra)
        tag = re.sub(r'\W+', '_', level) + ('_cost' if a.cost else '') + ('_machine' if machine else '')
        for kind, text in (('perf', perf), ('log', log)):
            with open(os.path.join(a.out, f'{tag}.{kind}.txt'), 'w', encoding='utf-8') as f:
                f.write(text)
        if perf.strip():
            report(level, perf, log, a.cost)
        else:
            print(f'{level}: the game wrote nothing: {log[-300:]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
