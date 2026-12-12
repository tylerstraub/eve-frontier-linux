"""Offline synthetic inputs only."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

source = Path(__file__).resolve().parents[1] / "fixes/005-dlss/build.py"
spec = importlib.util.spec_from_file_location("dlss", source)
dlss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dlss)


class DlssTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base, self.game, self.modules, self.out = (
            Path(tmp.name) / name for name in ("base", "game", "modules", "out")
        )
        self.base.mkdir()
        self.modules.mkdir()
        (self.game / "bin64").mkdir(parents=True)
        (self.game / "start.ini").write_bytes(b"build = 3797278\r\n")

        def fixture(path, data):
            path.write_bytes(data)
            return hashlib.sha256(data).hexdigest()

        overrides = patch.multiple(
            dlss, PROTON=fixture(self.base / "proton", dlss.OLD.encode()),
            MANIFEST=fixture(self.base / "toolmanifest.vdf", b"manifest"),
            GAME={n: fixture(self.game / "bin64" / n, b"game") for n in dlss.GAME},
            NVIDIA={n: fixture(self.modules / n, n.encode()) for n in dlss.NVIDIA})
        overrides.start()
        self.addCleanup(overrides.stop)

    def build(self):
        dlss.build(self.base, self.game, self.modules, self.out)

    def test_separate_runner(self):
        self.build()
        self.assertEqual((self.base / "proton").read_text(), dlss.OLD)
        self.assertEqual((self.out / "proton").read_text(), dlss.NEW)
        for name in dlss.NVIDIA:
            self.assertEqual((self.out / "frontier-ngx" / name).read_text(), name)
            self.assertEqual((self.game / "bin64" / name).read_bytes(), b"game")
        with self.assertRaises(ValueError):
            self.build()

    def test_refuse_drift(self):
        for path in [self.game / "start.ini", self.base / "proton", self.base / "toolmanifest.vdf",
                     *self.modules.iterdir(), *(self.game / "bin64").iterdir()]:
            original = path.read_bytes()
            path.write_bytes(b"build = 37972780")
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.build()
            self.assertFalse(self.out.exists())
            path.write_bytes(original)

    def test_nested_output(self):
        self.out = self.base / "child"
        with self.assertRaises(ValueError):
            self.build()
        self.assertFalse(self.out.exists())
