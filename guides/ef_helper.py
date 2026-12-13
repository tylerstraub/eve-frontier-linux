"""Start the verified EF Helper tray in an existing native Steam Proton prefix."""
import argparse
import hashlib
import io
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import zipfile

SHA256 = "1289839b5984a16615a5b4fb3193f0efebbef3441e149111aea583ef48f817d4"
FILES = ("ef-overlay-tray.exe", "ef-overlay-injector.exe", "ef-overlay.dll")


def package(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != 2066535:
        raise ValueError("Select the original EF Helper 1.2.4.0 MSIX file.")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("MSIX hash mismatch. Stop and revalidate the release.")
    return data


def clients(root=Path("/proc")):
    games = []
    for proc in root.glob("[0-9]*"):
        try:
            if proc.stat().st_uid != os.getuid():
                continue
            name = (proc / "comm").read_text(errors="replace").strip()
        except (FileNotFoundError, ProcessLookupError):
            continue
        if name == "ef-overlay-tray":
            raise ValueError("EF Helper is already running.")
        if name == "exefile.exe":
            games.append(proc)
    if len(games) != 1:
        raise ValueError("Open exactly one Frontier client before running this check.")
    return games[0]


def check(proc, compat, runner):
    drive = compat / "pfx/drive_c"
    game = drive / "CCP/EVE Frontier/stillness"
    if "build = 3797278" not in (game / "start.ini").read_text().splitlines():
        raise ValueError("Revalidate this game build before using the helper.")
    if not (proc / "exe").samefile(runner / "files/lib/wine/i386-unix/wine64-preloader"):
        raise ValueError("Proton runner mismatch.")
    expected = {game / "bin64/exefile.exe", drive / "windows/system32/d3d12core.dll"}
    for line in (proc / "maps").read_text(errors="replace").splitlines():
        fields = line.split(None, 5)
        if len(fields) != 6:
            continue
        name = fields[5].removesuffix(" (deleted)")
        if name.lower().endswith("/ef-overlay.dll"):
            raise ValueError("Overlay already mapped. Restart the game before another load.")
        path = Path(fields[5])
        if path in expected:
            st = path.stat()
            device = os.makedev(*(int(part, 16) for part in fields[3].split(":")))
            if (device, int(fields[4])) == (st.st_dev, st.st_ino):
                expected.remove(path)
    if expected:
        raise ValueError("Could not match the running game and DX12 files to this prefix.")


def launch(data, steam, compat, runner, start):
    runtime = steam / "steamapps/common/SteamLinuxRuntime_4/_v2-entry-point"
    proton = runner / "proton"
    for tool in (runtime, proton):
        if not tool.is_file() or not os.access(tool, os.X_OK):
            raise ValueError(f"Missing executable {tool.name}. Check the runtime and runner.")
    if not os.environ.get("DISPLAY"):
        raise ValueError("Use a terminal on the game's graphical desktop.")
    proc = clients()
    check(proc, compat, runner)
    for port in (38765, 38766):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", port))
    print("Matched one DX12 client, prefix and runner. Helper ports are free.", flush=True)
    if not start:
        return
    cache = Path.home() / ".cache"
    cache.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ef-helper-", dir=cache) as folder:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if not set(FILES).issubset(archive.namelist()):
                raise ValueError("Incomplete EF Helper package.")
            archive.extractall(folder)
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("EF_OVERLAY_", "PROTON_LOG", "WINEPREFIX"))}
        env.update(STEAM_COMPAT_DATA_PATH=str(compat), STEAM_COMPAT_CLIENT_INSTALL_PATH=str(steam),
                   STEAM_COMPAT_INSTALL_PATH=folder, STEAM_COMPAT_LIBRARY_PATHS=str(steam / "steamapps"),
                   SteamAppId="0", SteamGameId="0")
        if clients() != proc:
            raise ValueError("The game changed during setup.")
        check(proc, compat, runner)
        print("Keep this terminal open. Use the Helper tray menu to start the overlay.", flush=True)
        subprocess.run([runtime, "--verb=runinprefix", "--", proton, "runinprefix",
                        Path(folder) / FILES[0]], cwd=folder, env=env,
                       stdout=subprocess.DEVNULL, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--msix", required=True, type=Path)
    parser.add_argument("--steam", type=Path, default=Path.home() / ".steam/steam")
    parser.add_argument("--compat", type=Path, help="Steam compatdata directory containing pfx")
    parser.add_argument("--proton", type=Path, help="Runner directory containing proton")
    parser.add_argument("--start", action="store_true", help="Start the tray after all checks pass")
    args = parser.parse_args()
    try:
        data = package(args.msix)
        print("Verified EF Helper 1.2.4.0 MSIX.")
        if args.start or args.compat or args.proton:
            if not args.compat or not args.proton:
                parser.error("Specify both --compat and --proton.")
            launch(data, args.steam.resolve(), args.compat.resolve(), args.proton.resolve(), args.start)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Stopped: {exc}\n")


if __name__ == "__main__":
    main()
