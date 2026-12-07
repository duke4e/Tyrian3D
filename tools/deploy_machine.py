"""Sends the player's build of Tyrian3D (build/game, packed by tools/package_windows.py) to a SteamOS device on this
network (Steam Machine, Steam Deck) and puts it in its Steam library, run under Proton.

It is Be The Bullet Hell v2's deploy (v2/tools/deploy_machine.py, 2026-11-21) for this game: the devkit protocol Valve's
SteamOS Devkit Client speaks (Steam > Library > Tools, app 943760), with that client's rsync, ssh, devkit-utils and SSH
key (%LOCALAPPDATA%/steamos-devkit/steamos-devkit/devkit_rsa), so the client, v2 and this pair once for all:
- HTTP on port 32000: GET /properties.json gives the SSH login; POST /register with the public key asks the device to
  trust it, and someone approves it there (Settings > Developer > Pair new host).
- ~/devkit-utils/steamos-prepare-upload --gameid <id> answers the directory (~/devkit-game/<id>); rsync fills it;
  steam-client-create-shortcut makes the library entry ("Devkit Game: <id>"); steam-devkit-rpc run-game starts it.

    python tools/deploy_machine.py [host] [--no-package] [--run] [--proton NAME] [--proton-log] [--env NAME=VALUE ...]
        [--gameid ID] [--dry-run]
    python tools/deploy_machine.py --fetch PATH      (only reads a file from the device, from the login's home)

The host is remembered in build/machine/machine.json (the first time taken from v2's, ~/btbh-wt/machine/machine.json,
when there is one). rsync sends only what changed. The game keeps its settings and saves in its own folder on the device
(Windows' user directory is the folder it runs in: tyrian.cfg, opentyrian.cfg, tyrian.sav, tyrian3d_*.cfg, name.txt,
tyrian3d-sides/): a deploy never deletes them.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

GAME_ID = "Tyrian3D"  # devkit game ids: letters, digits, _ and . only (a hyphen fails)
EXE = "tyrian3d.exe"
PORT = 32000
MAGIC = "900b919520e4cf601998a71eec318fec"  # the phrase /register expects after the key
CLIENT_APP = 943760
CLIENT_INSTALL = f"steam://install/{CLIENT_APP}"

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "build" / "package" / "windows"
WORK = ROOT / "build" / "machine"
CONFIG = WORK / "machine.json"
V2_CONFIG = Path.home() / "btbh-wt" / "machine" / "machine.json"
KEY = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "steamos-devkit" / "steamos-devkit" / "devkit_rsa"
# What the game writes in its folder on the device (kept by every deploy).
KEEP = ("/*.cfg", "/*.sav", "/name.txt", "/tyrian3d-sides/")


class Stop(Exception):
    """A step that cannot go on; the message says what to do."""


def say(text: str) -> None:
    print(text, flush=True)


# --- The devkit client's install ---------------------------------------------------------------------

def steam_libraries() -> list[Path]:
    roots: list[Path] = []
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            roots.append(Path(winreg.QueryValueEx(k, "SteamPath")[0]))
    except OSError:
        pass
    roots += [Path(r"C:\Program Files (x86)\Steam"), Path(r"C:\Program Files\Steam")]
    libraries: list[Path] = []
    for root in roots:
        vdf = root / "steamapps" / "libraryfolders.vdf"
        if vdf.is_file():
            for m in re.finditer(r'"path"\s+"([^"]+)"', vdf.read_text(encoding="utf-8", errors="replace")):
                libraries.append(Path(m.group(1).replace("\\\\", "\\")))
        libraries.append(root)
    seen, unique = set(), []
    for lib in libraries:
        key = str(lib).lower()
        if key not in seen and (lib / "steamapps").is_dir():
            seen.add(key)
            unique.append(lib)
    return unique


def find_client(override: str | None) -> Path:
    if override:
        p = Path(override)
        if not p.is_dir():
            raise Stop(f"--client {p}: no such folder")
        return p
    for lib in steam_libraries():
        manifest = lib / "steamapps" / f"appmanifest_{CLIENT_APP}.acf"
        if manifest.is_file():
            m = re.search(r'"installdir"\s+"([^"]+)"', manifest.read_text(encoding="utf-8", errors="replace"))
            if m and (lib / "steamapps" / "common" / m.group(1)).is_dir():
                return lib / "steamapps" / "common" / m.group(1)
        guess = lib / "steamapps" / "common" / "SteamOSDevkitClient"
        if guess.is_dir():
            return guess
    raise Stop(
        "The SteamOS Devkit Client is not installed. Install it once from Steam (Library > Tools > "
        f"SteamOS Devkit Client, or open {CLIENT_INSTALL} in a browser), then run this again."
    )


def find_file(root: Path, name: str, inside: str | None = None) -> Path | None:
    preferred = [root / "windows-client" / "cygroot" / "bin" / name] if inside is None else []
    for p in preferred:
        if p.is_file():
            return p
    for dirpath, _dirs, files in os.walk(root):
        if name in files and (inside is None or Path(dirpath).name == inside):
            return Path(dirpath) / name
    return None


class Tools:
    def __init__(self, client: Path):
        self.client = client
        rsync = find_file(client, "rsync.exe")
        if rsync is None:
            raise Stop(f"No rsync.exe in the devkit client ({client}); update or reinstall the client.")
        self.bin = rsync.parent
        self.rsync = rsync
        self.ssh = self.bin / "ssh.exe"
        self.cygpath = self.bin / "cygpath.exe"
        self.keygen = self.bin / "ssh-keygen.exe"
        for p in (self.ssh, self.cygpath):
            if not p.is_file():
                raise Stop(f"{p.name} is missing beside {rsync}; update or reinstall the client.")
        shortcut = find_file(client, "steam-client-create-shortcut", inside="devkit-utils")
        if shortcut is None:
            raise Stop(f"No devkit-utils folder in the devkit client ({client}); update or reinstall the client.")
        self.utils = shortcut.parent
        self.env = dict(os.environ)
        self.env["PATH"] = str(self.bin) + os.pathsep + self.env.get("PATH", "")

    def cyg(self, path: Path) -> str:
        """A Windows path as the client's cygwin rsync and ssh read it."""
        out = subprocess.run([str(self.cygpath), "-u", str(path)], capture_output=True, text=True, env=self.env)
        if out.returncode != 0 or not out.stdout.strip():
            raise Stop(f"cygpath failed for {path}: {out.stderr.strip()}")
        return out.stdout.strip()


# --- The key and pairing -----------------------------------------------------------------------------

def ensure_key(tools: Tools, dry: bool) -> None:
    if KEY.is_file() and KEY.with_suffix(".pub").is_file():
        return
    say(f"Making the devkit SSH key (shared with the devkit client): {KEY}")
    if dry:
        return
    KEY.parent.mkdir(parents=True, exist_ok=True)
    # (The client makes its key with paramiko; its cygroot has no ssh-keygen, Git for Windows has one.)
    git = shutil.which("git")
    candidates = [tools.keygen, shutil.which("ssh-keygen"),
                  Path(git).resolve().parent.parent / "usr" / "bin" / "ssh-keygen.exe" if git else None,
                  Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "OpenSSH" / "ssh-keygen.exe"]
    keygen = next((Path(c) for c in candidates if c and Path(c).is_file()), None)
    if keygen is None:
        raise Stop("No ssh-keygen found. Open the SteamOS Devkit Client once (it makes the key), then run this again.")
    target = tools.cyg(KEY) if keygen == tools.keygen else str(KEY)
    # As the client's: RSA 2048 in PEM (the device's devkit service takes RSA keys only; paramiko reads PEM).
    run([str(keygen), "-q", "-t", "rsa", "-b", "2048", "-m", "PEM", "-N", "", "-C", "devkit-client", "-f", target], tools)
    # OpenSSH refuses a private key others can read: only this user, read-only (as the client does).
    user = os.environ.get("USERNAME", "")
    for args in (["/reset"], ["/inheritance:r"], ["/grant:r", f"{user}:(R)"]):
        subprocess.run(["icacls", str(KEY), *args], capture_output=True)


def http(host: str, path: str, body: bytes | None = None, timeout: float = 5.0) -> tuple[int, str]:
    req = urllib.request.Request(f"http://{host}:{PORT}{path}", data=body, method="POST" if body else "GET")
    if body:
        req.add_header("Content-Type", "text/plain")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def device_login(host: str) -> str:
    try:
        code, text = http(host, "/properties.json")
        if code == 200:
            login = json.loads(text).get("login")
            if login:
                return str(login)
        code, text = http(host, "/login-name")
        if code == 200 and text.strip():
            return text.strip()
    except (OSError, ValueError) as e:
        raise Stop(
            f"No devkit service at {host}:{PORT} ({e}). On the device: Settings > System > Enable Developer Mode, "
            "and check the address (Settings > Internet shows it)."
        )
    raise Stop(f"{host}:{PORT} answered but gave no login name.")


def pair(host: str) -> None:
    key_type, key_b64 = KEY.with_suffix(".pub").read_text().split()[:2]
    body = f"{key_type} {key_b64} devkit-client:tyrian3d-deploy@{socket.gethostname()} {MAGIC}\n".encode()
    # Outside pairing mode the service answers 403 at once; in it, the request waits for the approval on screen.
    deadline = time.monotonic() + 300
    asked = False
    while True:
        try:
            code, text = http(host, "/register", body, timeout=120)
        except OSError as e:
            raise Stop(f"Pairing failed: {e}")
        if code == 200:
            say("Paired.")
            time.sleep(2)  # (the service writes the key and starts sshd)
            return
        if code == 403 and "pair" in text.lower() and time.monotonic() < deadline:
            if not asked:
                say("On the device open Settings > Developer > Pair new host, then approve this PC there (waiting 5 min) ...")
                asked = True
            time.sleep(3)
            continue
        raise Stop(f"The device did not pair ({code}: {text.strip()}).")


# --- Running things ----------------------------------------------------------------------------------

def run(cmd: list[str], tools: Tools, capture: bool = False, check: bool = True) -> subprocess.CompletedProcess:
    out = subprocess.run(cmd, env=tools.env, capture_output=capture, text=True, encoding="utf-8", errors="replace")
    if check and out.returncode != 0:
        detail = (out.stderr or out.stdout or "").strip() if capture else ""
        raise Stop(f"{Path(cmd[0]).name} exited with {out.returncode}" + (f": {detail}" if detail else ""))
    return out


class Device:
    def __init__(self, tools: Tools, host: str, login: str, dry: bool):
        self.tools, self.host, self.login, self.dry = tools, host, login, dry
        self.key = tools.cyg(KEY) if not dry or KEY.is_file() else str(KEY)
        self.opts = ["-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR",
                     "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-i", self.key]

    def ssh(self, command: str, capture: bool = True, check: bool = True) -> subprocess.CompletedProcess:
        cmd = [str(self.tools.ssh), *self.opts, f"{self.login}@{self.host}", command]
        if self.dry:
            say(f"  [dry] ssh {command}")
            return subprocess.CompletedProcess(cmd, 0, "{}", "")
        return run(cmd, self.tools, capture=capture, check=check)

    def reachable(self) -> bool:
        if self.dry:
            return True
        return self.ssh("true", check=False).returncode == 0

    def rsync(self, local: Path, remote: str, delete: bool, filters: tuple[str, ...] = (), checksum: bool = True) -> None:
        shell = " ".join(shlex.quote(x) for x in ["ssh", *self.opts])
        cmd = [str(self.tools.rsync), "-a", "-z", "--chmod=Du=rwx,Dgo=rx,Fu=rwx,Fog=rx", "-h", "--stats", *filters,
               "-e", shell, self.tools.cyg(local) + "/", f"{self.login}@{self.host}:{remote}/"]
        if checksum:
            cmd[3:3] = ["--checksum"]
        if delete:
            cmd[1:1] = ["--delete", "--delete-delay"]
        if self.dry:
            say(f"  [dry] rsync {local} -> {remote}")
            return
        out = run(cmd, self.tools, capture=True)
        for line in out.stdout.splitlines():
            if line.startswith(("Number of regular files transferred", "Total transferred file size", "sent ")):
                say("  " + line.strip())

    def utils(self, script: str, args: str) -> dict:
        out = self.ssh(f"python3 ~/devkit-utils/{script} {args}")
        lines = [l for l in out.stdout.splitlines() if l.strip().startswith("{")]
        try:
            return json.loads(lines[-1]) if lines else {}
        except ValueError:
            raise Stop(f"{script} answered: {out.stdout.strip()}")


# --- The steps ---------------------------------------------------------------------------------------

def load_config() -> dict:
    for path in (CONFIG, V2_CONFIG):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return {}


def main() -> int:
    ap = argparse.ArgumentParser(description="Send the player's build to a SteamOS device on this network.")
    ap.add_argument("host", nargs="?", help="the device's IP or name, remembered after the first run")
    ap.add_argument("--gameid", default=GAME_ID, help="the device's game id and library entry (letters, digits, _ and .)")
    ap.add_argument("--client", help="the SteamOS Devkit Client's folder (found in the Steam libraries otherwise)")
    ap.add_argument("--proton", default="proton-experimental", help="compat tool (proton-experimental, proton-stable)")
    ap.add_argument("--proton-log", action="store_true", help="PROTON_LOG=1: Proton writes ~/steam-<id>.log on the device")
    ap.add_argument("--env", action="append", default=[], metavar="NAME=VALUE",
                    help="a variable for the library entry's environment; repeatable")
    ap.add_argument("--no-package", action="store_true", help="send build/package/windows as it is (no new package)")
    ap.add_argument("--run", action="store_true", help="start the game on the device afterwards")
    ap.add_argument("--fetch", metavar="PATH", help="only read PATH (from the device login's home) and print it")
    ap.add_argument("--dry-run", action="store_true", help="print the steps, send nothing")
    a = ap.parse_args()
    dry = a.dry_run
    game_id = a.gameid
    if not game_id or not all(c.isalnum() or c in "_." for c in game_id):
        raise Stop(f"--gameid {game_id!r}: use letters, digits, _ and . only (a hyphen fails on the device).")

    config = load_config()
    host = a.host or config.get("host")
    if not host:
        raise Stop("Give the device's address once: python tools/deploy_machine.py 192.168.1.50 (on the device: "
                   "Settings > Internet, the connected network's details).")

    tools = Tools(find_client(a.client))
    say(f"Devkit client: {tools.client}")
    login = device_login(host) if not dry else config.get("login", "deck")
    say(f"Device: {login}@{host}")
    ensure_key(tools, dry)
    device = Device(tools, host, login, dry)
    if not device.reachable():
        if a.fetch:
            raise Stop(f"SSH to {login}@{host} fails; a fetch does not pair, so pair with a deploy first.")
        pair(host)
        if not device.reachable():
            raise Stop(f"Paired, but SSH to {login}@{host} still fails; restart the device's Steam and try again.")
    if not dry:
        WORK.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps({"host": host, "login": login}, indent=2) + "\n", encoding="utf-8")

    if a.fetch:
        out = device.ssh(f"cat {shlex.quote(a.fetch)}", check=False)
        if out.returncode != 0:
            raise Stop(f"{a.fetch} on the device: {(out.stderr or out.stdout).strip() or 'not there'}")
        local = WORK / Path(a.fetch).name
        if not dry:
            local.write_text(out.stdout, encoding="utf-8")
        print(out.stdout, end="")
        say(f"Saved {local}")
        return 0

    if not a.no_package:
        say("Packing build/game ...")
        cmd = [sys.executable, str(ROOT / "tools" / "package_windows.py")]
        if dry:
            say("  [dry] " + " ".join(cmd))
        else:
            out = subprocess.run(cmd, capture_output=True, text=True)
            if out.returncode != 0:
                raise Stop("package_windows.py failed: " + (out.stderr or out.stdout).strip()[-1500:])
            say("  " + out.stdout.strip().splitlines()[-1])
    if not (STAGE / EXE).is_file() and not dry:
        raise Stop(f"No package in {STAGE}; run without --no-package.")

    say("Sending ...")
    device.rsync(tools.utils, "devkit-utils", delete=False)
    prep = device.utils("steamos-prepare-upload", f"--gameid {game_id}")
    directory = prep.get("directory") or f"/home/{login}/devkit-game/{game_id}"
    # A running copy holds its files open under Wine: stop it first ([.] keeps pkill from matching its own shell).
    device.ssh(f"pkill -f '{EXE[:-4]}[.]exe'; true", check=False)
    device.rsync(STAGE, directory, delete=True, filters=tuple(f"--exclude={k}" for k in KEEP))

    env = {"PROTON_LOG": "1"} if a.proton_log else {}
    for item in a.env:
        name, sep, value = item.partition("=")
        if not sep or not name:
            raise Stop(f"--env {item!r}: give NAME=VALUE.")
        env[name] = value
    parms = {
        "gameid": game_id,
        "directory": directory,
        "argv": [EXE],
        "env": env,
        "settings": {"steam_play": "1", "steam_play_debug": "0", "compat_tool": a.proton},
        "force_appid": "",
        "lepton_args": "",
    }
    result = device.utils("steam-client-create-shortcut", f"--parms {shlex.quote(json.dumps(parms))}")
    if result.get("error"):
        raise Stop(f"The library entry failed: {result['error']} (is Steam running on the device?)")
    say(f'In the device\'s library as "Devkit Game: {game_id}" ({a.proton}).')

    if a.run:
        device.ssh(f"python3 ~/devkit-utils/steam-devkit-rpc run-game gameid={game_id}")
        say("Started on the device.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        print(f"\ndeploy stopped: {e}", file=sys.stderr)
        sys.exit(1)
