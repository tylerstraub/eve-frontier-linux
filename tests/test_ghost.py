"""No game, Steam files or live process inspection."""
import argparse
import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
api = runpy.run_path(str(ROOT / "frontier-ghost.py"))
run = api["run"]


class GhostTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.home = Path(folder.name).resolve()
        self.args = argparse.Namespace(compat=self.home / "game data", steam=self.home,
                                       proton=self.home / "runner", action="check", program=None)
        self.game = self.args.compat / "pfx/drive_c/CCP/EVE Frontier/stillness"
        self.proc = self.home / "proc/123"
        self.loader = self.args.proton / "files/lib/wine/i386-unix/wine64-preloader"
        for path in (self.loader, self.args.proton / "proton",
                     self.home / "steamapps/common/SteamLinuxRuntime_4/_v2-entry-point"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch(mode=0o700)
        self.proc.mkdir(parents=True)
        (self.proc / "exe").symlink_to(self.loader)
        (self.proc / "comm").write_text("exefile.exe\n")
        (self.proc / "stat").write_text("123 (game) S" + " 0" * 18 + " 987")
        (self.game / "bin64").mkdir(parents=True)
        (self.game / "start.ini").write_text("build = 3847335\r\n")
        pins = {}
        for name in api["PINS"]:
            path = self.game / "bin64" / name
            path.write_bytes(name.encode())
            pins[name] = hashlib.sha256(name.encode()).hexdigest()
        patches = [patch.dict(api["PINS"], pins), patch.dict(os.environ, {
            "DISPLAY": ":99", "PROTON_LOG": "1", "WINEPREFIX": "wrong", "EXTRA": "omit"})]
        for item in patches:
            item.start()
            self.addCleanup(item.stop)
        image = self.game / "bin64/exefile.exe"
        st = image.stat()
        dev = f"{os.major(st.st_dev):x}:{os.minor(st.st_dev):x}"
        (self.proc / "maps").write_text(f"1-2 r-xp 0 {dev} {st.st_ino} {image}\n")

    def test_check_does_not_start(self):
        with patch("os.execve") as launch, patch("subprocess.run") as pair:
            self.assertEqual(run(self.args, self.proc.parent), 0)
            launch.assert_not_called()
            pair.assert_not_called()

    def test_rejections(self):
        cases = [(self.game / "start.ini", "build = 38473350"),
                 (self.game / "bin64/ghostprotocol.exe", "different"),
                 (self.proc / "maps", "1-2 r-xp 0 00:00 99 example"),
                 (self.proc / "comm", "different")]
        for file, change in cases:
            original = file.read_bytes()
            file.write_text(change)
            with self.assertRaises(ValueError):
                run(self.args, self.proc.parent)
            file.write_bytes(original)
        other = self.proc.parent / "456"
        other.mkdir()
        (other / "comm").write_text("exefile.exe")
        with self.assertRaisesRegex(ValueError, "exactly one"):
            run(self.args, self.proc.parent)
        (other / "comm").unlink()
        (self.proc / "exe").unlink()
        (self.proc / "exe").symlink_to(self.args.proton / "proton")
        with self.assertRaisesRegex(ValueError, "Runner"):
            run(self.args, self.proc.parent)

    def test_required_program_and_pair(self):
        for bad in ("-bad", "a --pretty", "a/b", None):
            with self.assertRaises(ValueError):
                api["arguments"]("mcp", bad)
        self.args.action, self.args.program = "pair", "Demo"
        with patch("subprocess.run", return_value=subprocess.CompletedProcess([], 3)) as call:
            self.assertEqual(run(self.args, self.proc.parent), 3)
            self.assertEqual(call.call_args.args[0][-5:], ["pair", "--program", "Demo", "--scopes", "observe"])
            self.assertEqual(call.call_args.kwargs["stdout"], subprocess.DEVNULL)

    def test_restart_and_launch(self):
        self.args.action, self.args.program = "meta", "Example"
        with patch("os.chdir"), patch("os.execve") as launch:
            with patch.dict(run.__globals__, identity=unittest.mock.Mock(side_effect=[1, 2])):
                with self.assertRaisesRegex(ValueError, "restarted"):
                    run(self.args, self.proc.parent)
            launch.assert_not_called()
            run(self.args, self.proc.parent)
            _, cmd, env = launch.call_args.args
            self.assertEqual(cmd[1:3], ["--verb=runinprefix", "--"])
            self.assertEqual(cmd[4:6], ["runinprefix", self.game / "bin64/ghostprotocol.exe"])
            self.assertEqual(cmd[-4:], ["mcp", "--program", "Example", "--meta"])
            self.assertEqual(env["STEAM_COMPAT_DATA_PATH"], str(self.args.compat))
            self.assertFalse({"PROTON_LOG", "WINEPREFIX", "EXTRA"} & env.keys())
