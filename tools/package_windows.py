"""The Windows build as one folder that runs anywhere (another PC, a Steam Machine or Steam Deck under Proton): the
player's build (build/game) with the 3D view's resources beside its exe, where it looks for them when the paths this
PC built it with are not there (paths3d.c: TYR3D_*_DIR, then the exe's folder + the resource's name; file.c: the game's
data in <exe folder>/data).

    python tools/package_windows.py [--tree build/game] [--out build/package/windows] [--no-data] [--no-hd] [--no-voices]

The folder is made again each time from what the tree and the repository hold now, so it is never stale; tools/
deploy_machine.py sends it (rsync sends only what changed). The game's data (Tyrian 2000, data/tyrian2000) goes in
with it: the folder is for this owner's own devices, not for others (--no-data leaves it out, and the game then asks
for the folder at its first start).
"""
import argparse
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (from, to inside the package): the exe's neighbours paths3d.c and file.c look for
RESOURCES = [
    ('assets/models', 'models'),
    ('assets/sides', 'sides'),
    ('assets/terrain', 'terrain'),
    ('assets/fonts', 'fonts'),
    ('assets/content', 'content'),
    ('data/custom', 'custom'),
]
HD = ('data/hd', 'upscale')                    # the HD tiles, sheets, pictures (TYR3D_UPSCALE_DIR)
DATA = ('data/tyrian2000', 'data')             # the game's own data (TYRIAN_DIR; file.c's <exe folder>/data)
SOUNDFONT = 'data/soundfonts/GeneralUser-GS.sf2'  # the MIDI music's SoundFont (as package_macos.sh: this one only)


def copy_tree(src, dst, skip=()):
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', *skip))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--tree', default='build/game', help='the build tree whose exe goes in (default build/game)')
    ap.add_argument('--out', default='build/package/windows')
    ap.add_argument('--no-data', action='store_true', help="leave the game's data (Tyrian 2000) out")
    ap.add_argument('--no-hd', action='store_true', help='leave the HD resources out (data/hd, 125 MB)')
    ap.add_argument('--no-voices', action='store_true', help='leave the voices out (data/voices)')
    a = ap.parse_args()
    tree, out = os.path.join(ROOT, a.tree), os.path.join(ROOT, a.out)
    exe = os.path.join(tree, 'tyrian3d.exe')
    if not os.path.isfile(exe):
        sys.exit(f'{exe}: no build (tools/build_tree.bat {a.tree})')
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)

    # The program and the libraries beside it; its shaders (SPIR-V) and lookup tables.
    for name in os.listdir(tree):
        if name.lower().endswith(('.exe', '.dll')):
            shutil.copy2(os.path.join(tree, name), out)
    os.makedirs(os.path.join(out, 'shaders'))
    for name in os.listdir(os.path.join(tree, 'shaders')):
        if name.endswith(('.spv', '.raw')):
            shutil.copy2(os.path.join(tree, 'shaders', name), os.path.join(out, 'shaders'))

    for src, dst in RESOURCES + ([] if a.no_hd else [HD]) + ([] if a.no_data else [DATA]):
        copy_tree(os.path.join(ROOT, src), os.path.join(out, dst))
    os.makedirs(os.path.join(out, 'soundfonts'))
    shutil.copy2(os.path.join(ROOT, SOUNDFONT), os.path.join(out, 'soundfonts'))
    # The voices: the WAVs and their list, not the scripts and the render cache beside them (as package_macos.sh).
    voices = os.path.join(ROOT, 'data', 'voices')
    if not a.no_voices and os.path.isfile(os.path.join(voices, 'manifest.txt')):
        os.makedirs(os.path.join(out, 'voices'))
        shutil.copy2(os.path.join(voices, 'manifest.txt'), os.path.join(out, 'voices'))
        for name in os.listdir(voices):
            if (name.startswith('e') and name[1:2].isdigit() or name == 'story') and os.path.isdir(os.path.join(voices, name)):
                copy_tree(os.path.join(voices, name), os.path.join(out, 'voices', name))

    # Licenses (LICENSES.md lists what they cover).
    licenses = os.path.join(out, 'licenses')
    os.makedirs(licenses)
    for src, name in [('COPYING', 'COPYING'), ('LICENSES.md', 'LICENSES.md'),
                      ('external/btbh-renderer/LICENSE', 'btbh-renderer-LICENSE.txt'),
                      ('external/tinysoundfont/LICENSE', 'TinySoundFont-LICENSE.txt'),
                      ('assets/models/kenney-space-kit/License.txt', 'Kenney-Space-Kit-License.txt'),
                      ('assets/fonts/Oxanium-OFL.txt', 'Oxanium-OFL.txt'),
                      ('data/soundfonts/GeneralUser-GS-LICENSE.txt', 'GeneralUser-GS-LICENSE.txt')]:
        if os.path.isfile(os.path.join(ROOT, src)):
            shutil.copy2(os.path.join(ROOT, src), os.path.join(licenses, name))

    size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(out) for f in fs)
    count = sum(len(fs) for _, _, fs in os.walk(out))
    print(f'{out}: {count} files, {size / 1e6:.0f} MB')


if __name__ == '__main__':
    main()
