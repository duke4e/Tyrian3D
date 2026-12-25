"""The Windows release for others: a build that knows none of this computer's folders (CMake's TYR3D_PORTABLE, in
build/release), packed as package_windows.py packs it but without what the player downloads (Tyrian 2000 and Camanis 2:
"Get Tyrian 2000.cmd", tools/release), with Microsoft's C runtime beside it, every library's license and a README; then
zipped, with its SHA-256.

    python tools/release_windows.py v1.0.0 [--no-build]

It makes build/release-package/Tyrian3D-<version>-windows.zip. Publishing it is up to you (gh release create).
"""
import argparse
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = os.path.join(ROOT, 'build', 'release')
OUT = os.path.join(ROOT, 'build', 'release-package')
VS = os.path.join(os.environ.get('ProgramFiles', r'C:\Program Files'), 'Microsoft Visual Studio', '2022', 'Community')
CRT = ('msvcp140.dll', 'vcruntime140.dll', 'vcruntime140_1.dll')
# (vcpkg's libraries whose DLLs go in: each needs its license)
LIBRARIES = ('sdl3', 'assimp', 'zlib', 'pugixml', 'jhasse-poly2tri', 'kubazip', 'minizip')
STORED = ('.png', '.ogg', '.mp3', '.sf2')  # (packed already: no use in packing them again)


def build():
    vcvars = os.path.join(VS, 'VC', 'Auxiliary', 'Build', 'vcvars64.bat')
    root = ROOT.replace('\\', '/')
    script = os.path.join(ROOT, 'build', 'release.bat')
    with open(script, 'w') as f:
        f.write(f'''@echo off
call "{vcvars}" >nul 2>&1
cd /d "{ROOT}"
cmake -G Ninja -S . -B build/release -DCMAKE_BUILD_TYPE=RelWithDebInfo -DTYR3D_PORTABLE=ON ^
 -DCMAKE_TOOLCHAIN_FILE="{VS}/VC/vcpkg/scripts/buildsystems/vcpkg.cmake" -DVCPKG_TARGET_TRIPLET=x64-windows ^
 -DVCPKG_INSTALLED_DIR="{root}/build/vcpkg_installed" -DVCPKG_MANIFEST_INSTALL=OFF ^
 -DSHADERCROSS="{root}/build/shadercross/shadercross.exe" || exit /b 1
cmake --build build/release -j 8 || exit /b 1
''')
    try:
        r = subprocess.run(['cmd', '/c', script], capture_output=True, text=True, errors='replace')
    finally:
        os.remove(script)
    if r.returncode:
        sys.exit('the build failed:\n' + '\n'.join((r.stdout + r.stderr).splitlines()[-30:]))


def package(version, folder):
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'package_windows.py'), '--tree', 'build/release', '--out',
                    os.path.relpath(folder, ROOT), '--no-data'], check=True)
    # What isn't in the repository isn't ours to give: the custom episodes a player adds, Camanis 2 among them.
    shutil.rmtree(os.path.join(folder, 'custom'))
    os.makedirs(os.path.join(folder, 'custom'))
    shutil.copytree(os.path.join(ROOT, 'data', 'tyrian2000', 'sfx'), os.path.join(folder, 'data', 'sfx'))

    redist = sorted(glob.glob(os.path.join(VS, 'VC', 'Redist', 'MSVC', '14.*', 'x64', 'Microsoft.VC143.CRT')))
    if not redist:
        sys.exit("Visual Studio's C runtime for others' computers is missing (VC/Redist/MSVC)")
    for name in CRT:
        shutil.copy2(os.path.join(redist[-1], name), folder)

    # (all of them: those without a DLL are built into assimp's)
    share = os.path.join(ROOT, 'build', 'vcpkg_installed', 'x64-windows', 'share')
    for text in glob.glob(os.path.join(share, '*', 'copyright')):
        name = os.path.basename(os.path.dirname(text))
        if not name.startswith('vcpkg-'):
            shutil.copy2(text, os.path.join(folder, 'licenses', f'{name}-LICENSE.txt'))
    missing = [n for n in LIBRARIES if not os.path.isfile(os.path.join(folder, 'licenses', f'{n}-LICENSE.txt'))]
    if missing:
        sys.exit(f'no license for {", ".join(missing)} in {share}')

    here = os.path.join(ROOT, 'tools', 'release')
    setup = os.path.join(folder, 'setup')
    os.makedirs(setup)
    shutil.copy2(os.path.join(here, 'get-tyrian-2000.ps1'), setup)
    shutil.copy2(os.path.join(ROOT, 'tools', 'tyrian2000.sha256'), setup)
    shutil.copy2(os.path.join(here, 'Get Tyrian 2000.cmd'), folder)
    with open(os.path.join(here, 'README.txt'), encoding='utf-8') as f:
        text = f.read().replace('@VERSION@', version.lstrip('v')).replace('@TAG@', version)
    with open(os.path.join(folder, 'README.txt'), 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(text)


USER = os.path.basename(os.path.expanduser('~')).encode()
PRIVATE = re.compile(rb'[A-Za-z]:[\\/]+Users[\\/]+' + re.escape(USER), re.I)


def without_paths(folder):
    """The DLLs' paths on this computer (where their .pdb and sources were) cut to the files' names, in place."""
    path = re.compile(PRIVATE.pattern + rb'[^\0\r\n"<>|]*', re.I)

    def name(m):
        return re.split(rb'[\\/]', m.group(0))[-1].ljust(len(m.group(0)), b'\0')
    for f in glob.glob(os.path.join(folder, '*.dll')):
        with open(f, 'rb') as g:
            data = g.read()
        clean = path.sub(name, data)
        if clean != data:
            with open(f, 'wb') as g:
                g.write(clean)


def check(folder):
    """Nothing of this computer or of the game's own data in it."""
    bad = [f for f in glob.glob(os.path.join(folder, 'data', '*')) if os.path.isfile(f)]
    for d, _, files in os.walk(folder):
        for name in files:
            path = os.path.join(d, name)
            if name.lower().endswith(('.sav', '.cfg.bak', '.pdb', '.blend', '.blend1', '.env')):
                bad.append(path)
            elif name.lower().endswith(('.exe', '.dll', '.txt', '.cfg', '.json', '.glb', '.md', '.cmd', '.ps1')):
                with open(path, 'rb') as f:
                    if PRIVATE.search(f.read()):
                        bad.append(path + " (names this computer's folders)")
    if bad:
        sys.exit('not for others:\n  ' + '\n  '.join(bad[:20]))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('version', help='the tag, as v1.0.0')
    ap.add_argument('--no-build', action='store_true', help='pack build/release as it is')
    a = ap.parse_args()
    if not a.no_build:
        build()
    name = f'Tyrian3D-{a.version.lstrip("v")}-windows'
    folder = os.path.join(OUT, name)
    package(a.version, folder)
    without_paths(folder)
    check(folder)

    target = os.path.join(OUT, name + '.zip')
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for d, dirs, files in os.walk(folder):
            dirs.sort()
            if not dirs and not files:
                z.write(d, os.path.relpath(d, OUT))
            for f in sorted(files):
                path = os.path.join(d, f)
                kind = zipfile.ZIP_STORED if f.lower().endswith(STORED) else zipfile.ZIP_DEFLATED
                z.write(path, os.path.relpath(path, OUT), kind)
    with open(target, 'rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    print(f'{target}: {os.path.getsize(target) / 1e6:.0f} MB\nSHA-256 {digest}')


if __name__ == '__main__':
    main()
