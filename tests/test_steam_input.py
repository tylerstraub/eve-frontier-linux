"""Offline builder checks. Use small synthetic declarations, never SDK files."""
import hashlib
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

FIX = Path(__file__).resolve().parents[1] / "fixes/006-steam-input"
spec = importlib.util.spec_from_file_location("steam_input", FIX / "build.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def synthetic():
    methods = [
        "IFACEMETHOD(Poll)(int index) PURE;",
        "IFACEMETHOD_(void, Stop)() PURE;",
        "IFACEMETHOD_(bool, Seen)() PURE;",
    ]
    parts = []
    for name, count in builder.INTERFACES.items():
        body = methods + [f"IFACEMETHOD(Test{i})() PURE;" for i in range(count - 3)]
        parts.append(f'DECLARE_INTERFACE_IID_({name}, IUnknown, "fake") {{\n' +
                     "\n".join(body) + "\n};")
    return "\n".join(parts)


class SteamInputTests(unittest.TestCase):
    def test_defaults(self):
        result = builder.bases(synthetic())
        self.assertEqual(result.count(" override "), 49)
        self.assertIn("HRESULT Poll(int index) override { return E_NOTIMPL; }", result)
        self.assertIn("bool Seen() override { return {}; }", result)
        self.assertIn("void Stop() override {  }", result)

    def test_ambiguous_and_incomplete_interfaces(self):
        for bad in ("", synthetic() * 2, synthetic().replace("IFACEMETHOD(Poll)", "missing")):
            with self.assertRaises(ValueError):
                builder.bases(bad)

    def test_reject_wrong_sdk_and_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(subprocess, "run") as run:
            header = Path(tmp) / "GameInput.h"
            header.write_text(synthetic())
            out = Path(tmp) / "out"
            with self.assertRaises(ValueError):
                builder.build(header, out)
            self.assertFalse(out.exists())
            out.mkdir()
            marker = out / "GameInputRedist.dll"
            marker.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                builder.build(header, out)
            self.assertEqual(marker.read_bytes(), b"keep")
            run.assert_not_called()

    def test_build_isolated_and_failure_leaves_no_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            header = Path(tmp) / "GameInput.h"
            header.write_text(synthetic())
            out = Path(tmp) / "out"

            def compile_fixture(args, cwd, check):
                self.assertTrue(check)
                self.assertNotEqual(cwd, out)
                self.assertEqual((cwd / "GameInput.h").read_bytes(), header.read_bytes())
                self.assertEqual((cwd / "bridge.cpp").read_bytes(), (FIX / "bridge.cpp").read_bytes())
                self.assertIn("BaseIGameInputDevice", (cwd / "base.h").read_text())
                (cwd / args[args.index("-o") + 1]).write_bytes(b"fixture")

            digest = hashlib.sha256(header.read_bytes()).hexdigest()
            with patch.object(builder, "HEADER", digest):
                with patch.object(subprocess, "run", side_effect=FileNotFoundError):
                    with self.assertRaises(FileNotFoundError):
                        builder.build(header, out)
                self.assertFalse(out.exists())
                with patch.object(subprocess, "run", side_effect=compile_fixture):
                    target = builder.build(header, out)
            self.assertEqual(list(out.iterdir()), [out / "GameInputRedist.dll"])
            self.assertEqual(target.read_bytes(), b"fixture")
