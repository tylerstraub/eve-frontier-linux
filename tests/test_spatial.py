"""Run the spatial builder against tiny local stand-ins."""
import hashlib
import importlib.util
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

source = Path(__file__).resolve().parents[1] / "fixes/007-spatial-audio/build.py"
spec = importlib.util.spec_from_file_location("spatial", source)
spatial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spatial)


class SpatialTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = self.root / "005"
        self.game = self.root / "game"
        self.out = self.root / "007"
        self.archive = self.root / "local.tar.xz"
        self.game.mkdir()
        (self.game / "start.ini").write_text("build = 3797278\r\n")
        for name in spatial.BASE:
            p = self.base / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"original")
        self.enterContext(patch.object(spatial, "BASE", {
            k: hashlib.sha256(b"original").hexdigest() for k in spatial.BASE
        }))
        src = self.root / "source"
        for name in spatial.PARTS:
            for root in (src, self.base):
                p = root / name
                if not p.suffix:
                    p /= "wine"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(root.name)
        (src / "LICENSE").write_text("sample")
        (self.base / "user_settings.py").write_text("old")
        (self.base / "compatibilitytool.vdf").symlink_to(self.game / "start.ini")
        with tarfile.open(self.archive, "w:xz") as bundle:
            bundle.add(src, arcname="fixture")
        self.enterContext(patch.object(spatial, "ARCHIVE", hashlib.sha256(self.archive.read_bytes()).hexdigest()))

    def build(self, out=None):
        spatial.build(self.base, self.game, self.archive, out or self.out)

    def test_runner(self):
        self.build()
        self.assertEqual((self.out / "proton").read_bytes(), b"original")
        for name in spatial.PARTS:
            part = Path(name)
            if not part.suffix:
                part /= "wine"
            self.assertEqual((self.out / part).read_text(), "source")
            self.assertEqual((self.base / part).read_text(), "005")
        self.assertIn("Frontier 007 Spatial Audio", (self.out / "compatibilitytool.vdf").read_text())
        self.assertEqual((self.game / "start.ini").read_text(), "build = 3797278\n")
        self.assertEqual((self.base / "user_settings.py").read_text(), "old")
        self.assertIn('"WINE_SPATIAL_SOUND": "1"', (self.out / "user_settings.py").read_text())
        self.assertIn('"WINE_AUDIO_DRIVER": "pulse"', (self.out / "user_settings.py").read_text())

    def test_refuse_wrong_inputs(self):
        for file in [self.archive, self.game / "start.ini", *(self.base / n for n in spatial.BASE)]:
            with self.subTest(file=file):
                original = file.read_bytes()
                file.write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    self.build()
                self.assertFalse(self.out.exists())
                file.write_bytes(original)

    def test_output_boundaries(self):
        self.out.symlink_to(self.root / "missing")
        for out in (self.out, self.base, self.base / "nested", self.game / "nested"):
            with self.assertRaises(ValueError):
                self.build(out)
        self.assertTrue(self.out.is_symlink())

    def test_refuse_redirected_parent(self):
        target = self.base / "files/share"
        target.rename(self.root / "other")
        target.symlink_to(self.root / "other")
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.out.exists())

    def test_cleanup_after_copy_failure(self):
        with patch.object(spatial.shutil, "copytree", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                self.build()
        self.assertFalse(self.out.exists())
        self.assertEqual((self.base / "user_settings.py").read_text(), "old")
