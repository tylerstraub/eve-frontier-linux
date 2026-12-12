"""Source-only checks. No game files or GPU required."""
import hashlib
import importlib.util
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "fixes/001-dx12-world-entry"
spec = importlib.util.spec_from_file_location("builder", FIX / "build.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class CatalogTests(unittest.TestCase):
    def test_index_and_records(self):
        index = (ROOT / "README.md").read_text()
        ids = set()
        for fix in (ROOT / "fixes").iterdir():
            self.assertRegex(fix.name, r"^\d{3}-[a-z0-9-]+$")
            self.assertNotIn(fix.name[:3], ids)
            ids.add(fix.name[:3])
            self.assertIn(f"({fix.relative_to(ROOT)}/)", index)
            self.assertIn("rollback", (fix / "README.md").read_text().lower())
            self.assertRegex((fix / "RESULTS.md").read_text(), r"\d{4}-\d\d-\d\d")

    def test_source_only(self):
        files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
        for name in filter(None, files):
            path = ROOT / name
            self.assertFalse(path.is_symlink())
            self.assertTrue(path.suffix in {".md", ".py", ".cpp", ".yml", ".yaml"}
                            or name in {".gitignore", "LICENSE"}, name)
            self.assertNotIn("\x00", path.read_text())


class BuilderTests(unittest.TestCase):
    def test_wrong_build_or_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp)
            (game / "stillness").mkdir()
            ini = game / "stillness/start.ini"
            ini.write_text("build = 37972780\n")
            with self.assertRaisesRegex(ValueError, "Expected Stillness"):
                builder.game_shader(game)
            ini.write_text("build = 3797278\r\n")
            resource = game / "ResFiles" / builder.RESOURCE
            resource.parent.mkdir(parents=True)
            resource.write_bytes(bytes(80))
            with self.assertRaisesRegex(ValueError, "client shader"):
                builder.game_shader(game)

    def test_bad_translation_never_reaches_assembler(self):
        with patch.object(subprocess, "check_output") as command:
            with self.assertRaises(ValueError):
                builder.generate(b"unrecognized")
            command.assert_not_called()

    def test_invalid_output_creates_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            with self.assertRaises(ValueError):
                builder.install(b"wrong result", out)
            self.assertFalse(out.exists())

    def test_new_directory_only(self):
        payload = b"synthetic"
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                builder, "RESULT", hashlib.sha256(payload).hexdigest()):
            out = Path(tmp) / "out"
            options = builder.install(payload, out)
            self.assertEqual(options, f"VKD3D_CONFIG=no_descriptor_heap VKD3D_SHADER_CACHE_PATH=0 "
                             f"VKD3D_SHADER_OVERRIDE=Z:{out} %command%")
            with self.assertRaises(FileExistsError):
                builder.install(payload, out)
            self.assertEqual((out / builder.NAME).read_bytes(), payload)

    def test_unsafe_steam_paths(self):
        for path in ["relative", "/a b", "/a%command%", "/a$HOME", "/a;echo"]:
            with self.assertRaises(ValueError):
                builder.launch_options(Path(path))

    def test_cooperative_initialization(self):
        values = " ".join(f"%v{i}" for i in range(2525))
        text = ("%11847 = OpConstantComposite %table " + values +
                "\nLocalSize 64 1 1\n%main = OpFunction\nOpBranch %12569\n" + "OpImageWrite\n" * 7)
        result = builder.transform(text)
        writes = re.findall(r"OpStore %dst(\d+) %v(\d+)", result)
        self.assertCountEqual(writes, [(str(i), str(i)) for i in range(2525)])
        self.assertEqual(result.count("OpImageWrite"), 7)
        self.assertEqual(result.count("OpControlBarrier"), 1)
        self.assertLess(result.rindex("OpStore"), result.index("OpControlBarrier"))
        self.assertLess(result.index("OpControlBarrier"), result.index("OpBranch %12569"))
