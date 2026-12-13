"""Synthetic Linux mappings and package fixtures. No Steam, game or Store files."""
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from guides import ef_helper as ef


class HelperTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.proc = self.root / "proc/42"
        self.proc.mkdir(parents=True)
        (self.proc / "comm").write_text("exefile.exe\n")
        self.runner = self.root / "Runner with spaces"
        self.compat = self.root / "compatdata/123"
        self.drive = self.compat / "pfx/drive_c"
        self.game = self.drive / "CCP/EVE Frontier/stillness"
        self.exe = self.game / "bin64/exefile.exe"
        self.dx = self.drive / "windows/system32/d3d12core.dll"
        self.loader = self.runner / "files/lib/wine/i386-unix/wine64-preloader"
        for path in (self.exe, self.dx, self.loader, self.runner / "proton",
                     self.root / "steamapps/common/SteamLinuxRuntime_4/_v2-entry-point"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch(mode=0o700)
        (self.proc / "exe").symlink_to(self.loader)
        (self.game / "start.ini").write_bytes(b"build = 3797278\r\n")
        self.maps = self.proc / "maps"
        self.maps.write_text(self.row(self.exe) + self.row(self.dx))

    @staticmethod
    def row(path):
        st = path.stat()
        return f"1-2 r--p 0 {os.major(st.st_dev):x}:{os.minor(st.st_dev):x} {st.st_ino} {path}\n"

    def test_reject_package_before_launch(self):
        fake = self.root / "fake.msix"
        fake.write_bytes(bytes(2066535))
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            ef.package(fake)
        link = self.root / "link"
        link.symlink_to(fake)
        with self.assertRaisesRegex(ValueError, "original"):
            ef.package(link)

    def test_single_client_and_duplicate_tray(self):
        self.assertEqual(ef.clients(self.proc.parent), self.proc)
        other = self.proc.parent / "43"
        other.mkdir()
        for name in ("exefile.exe", "ef-overlay-tray"):
            (other / "comm").write_text(name)
            with self.assertRaises(ValueError):
                ef.clients(self.proc.parent)

    def test_refuse_missing_renderer_wrong_inode_and_deleted_overlay(self):
        ef.check(self.proc, self.compat, self.runner)
        for rows in (self.row(self.exe), self.row(self.exe) + self.row(self.loader).replace(
                str(self.loader), str(self.dx)), self.maps.read_text() +
                "1-2 r--p 0 0:0 1 /cache/ef-overlay.dll (deleted)\n"):
            self.maps.write_text(rows)
            with self.assertRaises(ValueError):
                ef.check(self.proc, self.compat, self.runner)

    def test_refuse_changed_build_or_runner(self):
        (self.game / "start.ini").write_text("build = 37972780")
        with self.assertRaisesRegex(ValueError, "build"):
            ef.check(self.proc, self.compat, self.runner)
        (self.game / "start.ini").write_text("build = 3797278")
        (self.proc / "exe").unlink()
        (self.proc / "exe").symlink_to(self.dx)
        with self.assertRaisesRegex(ValueError, "runner"):
            ef.check(self.proc, self.compat, self.runner)

    def test_dry_run_and_scoped_launch(self):
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as z:
            for name in ef.FILES:
                z.writestr(name, b"fixture")
        def verify(argv, cwd, env, **kwargs):
            self.assertEqual(argv[1:3], ["--verb=runinprefix", "--"])
            self.assertEqual(argv[-2], "runinprefix")
            self.assertEqual(argv[-1].read_bytes(), b"fixture")
            self.assertEqual(env["STEAM_COMPAT_DATA_PATH"], str(self.compat))
            self.assertNotIn("EF_OVERLAY_ALLOW_LOCAL_ORIGINS", env)
            self.assertNotIn("WINEPREFIX", env)
        with patch.object(ef, "clients", return_value=self.proc), patch.object(
                ef.socket, "socket"), patch.object(Path, "home", return_value=self.root), patch.dict(
                os.environ, DISPLAY=":fixture", EF_OVERLAY_ALLOW_LOCAL_ORIGINS="1", WINEPREFIX="other"), patch.object(
                ef.subprocess, "run", side_effect=verify) as run:
            ef.launch(payload.getvalue(), self.root, self.compat, self.runner, False)
            run.assert_not_called()
            self.assertFalse((self.root / ".cache").exists())
            ef.launch(payload.getvalue(), self.root, self.compat, self.runner, True)
            run.assert_called_once()
            self.assertFalse(Path(run.call_args.kwargs["cwd"]).exists())
