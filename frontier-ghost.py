#!/usr/bin/env python3
"""Run the bundled Ghost companion alongside one existing native Steam client."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

PINS = {
    "exefile.exe": "d31dee34c114d2d79e606ea9f53f58304ca48ad6f8bc477b32fd1c4440fdb525",
    "ghostprotocol.exe": "3cd56fcd7acbbc8322820601c8928337ba6a45cbbe36afa9b58476f3d2471bc6",
}
INFO = {"help": ["--help"], "list": ["list"]}
for verb in ("list", "pair", "catalog", "mcp"):
    INFO[verb + "-help"] = [verb, "--help"]
NAMED = ("pair", "catalog", "mcp", "meta")


def arguments(action, program):
    if action in NAMED:
        if not program or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,47}", program):
            raise ValueError("Use --program with a short name such as LocalObserver.")
        if action == "pair":
            return ["pair", "--program", program, "--scopes", "observe"]
        if action == "meta":
            return ["mcp", "--program", program, "--meta"]
        return [action, "--program", program]
    if program is not None or action not in (*INFO, "check"):
        raise ValueError("Unexpected action or program name.")
    return INFO.get(action, [])


def find_game(root):
    games = []
    for proc in root.glob("[0-9]*"):
        try:
            if proc.stat().st_uid != os.getuid():
                continue
            if (proc / "comm").read_text(errors="replace").strip() == "exefile.exe":
                games.append(proc)
        except (FileNotFoundError, ProcessLookupError):
            continue
    if len(games) != 1:
        raise ValueError("Open exactly one Frontier game before checking the companion.")
    return games[0]


def identity(root, runner, image):
    proc = find_game(root)
    loader = runner / "files/lib/wine/i386-unix/wine64-preloader"
    if not (proc / "exe").samefile(loader):
        raise ValueError("Runner mismatch. Choose the game's Proton directory.")
    st = image.stat()
    for line in (proc / "maps").read_text(errors="replace").splitlines():
        cols = line.split(None, 5)
        if len(cols) != 6 or cols[5] != str(image):
            continue
        dev = os.makedev(*(int(x, 16) for x in cols[3].split(":")))
        if (dev, int(cols[4])) == (st.st_dev, st.st_ino):
            ticks = (proc / "stat").read_text().rsplit(")", 1)[1].split()[19]
            return proc.name, int(ticks)
    raise ValueError("The selected prefix does not match the running game image.")


def run(args, root=Path("/proc")):
    flags = arguments(args.action, args.program)
    compat, runner, steam = (p.resolve(strict=True) for p in (args.compat, args.proton, args.steam))
    runtime = steam / "steamapps/common/SteamLinuxRuntime_4/_v2-entry-point"
    proton = runner / "proton"
    for path in (runtime, proton):
        if not path.is_file() or not os.access(path, os.X_OK):
            raise ValueError("Check Steam Linux Runtime 4 and the executable Proton script.")
    game = compat / "pfx/drive_c/CCP/EVE Frontier/stillness"
    if game.resolve(strict=True) != game:
        raise ValueError("This check requires the standard prefix layout.")
    if "build = 3847335" not in (game / "start.ini").read_text().splitlines():
        raise ValueError("Expected Stillness 3847335. Revalidate after updates.")
    image = game / "bin64/exefile.exe"
    companion = image.with_name("ghostprotocol.exe")
    original = identity(root, runner, image)
    for name, digest in PINS.items():
        file = image.with_name(name)
        if file.resolve(strict=True) != file or not file.is_file():
            raise ValueError("Expected regular files in bin64.")
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unrecognized {name}. Check the game update before continuing.")
    if not flags:
        print("Matched one game, its prefix, loader and 3847335 executables. No launch.")
        return 0
    if not os.environ.get("DISPLAY"):
        raise ValueError("Start the tool from the game's graphical desktop session.")
    keep = ("HOME", "PATH", "USER", "LOGNAME", "LANG", "DISPLAY", "WAYLAND_DISPLAY",
            "XAUTHORITY", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS", "XDG_DATA_DIRS")
    env = {k: os.environ[k] for k in keep if k in os.environ}
    env.update(STEAM_COMPAT_DATA_PATH=str(compat), STEAM_COMPAT_CLIENT_INSTALL_PATH=str(steam),
               STEAM_COMPAT_INSTALL_PATH=str(game), STEAM_COMPAT_LIBRARY_PATHS=str(steam / "steamapps"),
               SteamAppId="0", SteamGameId="0", WINEDEBUG="-all")
    if identity(root, runner, image) != original:
        raise ValueError("The game restarted. Check again.")
    cmd = [runtime, "--verb=runinprefix", "--", proton, "runinprefix", companion, *flags]
    if args.action == "pair":
        # Never relay pairing material into a terminal, log or MCP client.
        result = subprocess.run(cmd, cwd=game, env=env, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("Pair command exit status", result.returncode, file=sys.stderr)
        return result.returncode
    # Keep stdio and signal delivery intact for the native MCP host.
    os.chdir(game)
    os.execve(runtime, cmd, env)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("action", choices=("check", *INFO, *NAMED), nargs="?", default="check")
    parser.add_argument("--compat", type=Path, required=True, help="Directory containing pfx")
    parser.add_argument("--proton", type=Path, required=True, help="Directory containing proton")
    parser.add_argument("--steam", type=Path, default=Path.home() / ".steam/steam")
    parser.add_argument("--program", help="Required for pair, catalog, mcp and meta")
    try:
        return run(parser.parse_args())
    except ValueError as exc:
        parser.exit(1, f"Stopped: {exc}\n")
    except OSError:
        parser.exit(1, "Check file access, Steam paths and whether the game is still running.\n")


if __name__ == "__main__":
    sys.exit(main())
