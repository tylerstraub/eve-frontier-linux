import hashlib
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "fixes/002-launcher-frame/prepare.py"
spec = importlib.util.spec_from_file_location("frame", SOURCE)
frame = importlib.util.module_from_spec(spec)
spec.loader.exec_module(frame)
game_spec = importlib.util.spec_from_file_location(
    "game", SOURCE.parents[1] / "004-gnome-game-frame/prepare.py"
)
game = importlib.util.module_from_spec(game_spec)
game_spec.loader.exec_module(game)


FIXTURE = r"""
#include <stdlib.h>
#include <string.h>
#include <uchar.h>
typedef int BOOL, HWND;
typedef unsigned DWORD;
typedef char16_t WCHAR;
typedef struct { int size, capacity; WCHAR *buf; } UNICODE_STRING;
#define TRUE 1
#define FALSE 0
#define WS_CAPTION 1
#define WS_THICKFRAME 2
#define WS_MAXIMIZEBOX 4
#define WS_MINIMIZEBOX 8
#define WS_MINIMIZE 16
#define WS_CHILD 32
struct image { WCHAR *Buffer; };
struct params { struct image ImagePathName; };
struct peb { struct params *ProcessParameters; };
struct teb { struct peb *Peb; };
static struct params params;
static struct peb peb = { &params };
static struct teb teb = { &peb };
#define NtCurrentTeb() (&teb)
static const WCHAR *wcsrchr(const WCHAR *p, WCHAR ch) {
    const WCHAR *last = NULL;
    while (*p) { if (*p == ch) last = p; p++; }
    return last;
}
static int wcscmp(const WCHAR *a, const WCHAR *b) {
    while (*a && *a == *b) { a++; b++; }
    return *a - *b;
}
static int NtUserGetClassName(HWND h, int real, UNICODE_STRING *name) {
    static const WCHAR klass[] = u"Chrome_WidgetWin_1";
    memcpy(name->buf, klass, sizeof(klass));
    if (h == 2) name->buf[0] = 'X';
    return h;
}
"""


class LauncherFrame(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root / "generated"
        self.pins = {}
        for path, data in ((frame.CORE, frame.VISIBLE + frame.PRESENT),
                           (frame.X11, frame.RESIZE + frame.SIZABLE + frame.DECOR)):
            target = self.root / path
            target.parent.mkdir(parents=True)
            target.write_text(data)
            self.pins[path] = hashlib.sha256(target.read_bytes()).hexdigest()

    def test_refuse_mismatched_inputs_before_writing(self):
        for path in self.pins:
            with self.subTest(path=path), patch.object(frame, "PINS", {**self.pins, path: "0" * 64}):
                with self.assertRaises(ValueError):
                    frame.prepare(self.root, self.out)
                self.assertFalse(self.out.exists())

    def test_anchor_count(self):
        for source in ("", frame.DECOR * 2):
            with self.assertRaises(ValueError):
                frame.change(frame.X11, frame.RESIZE + frame.SIZABLE + source)

    def test_separate_output_and_no_overwrite(self):
        with patch.object(frame, "PINS", self.pins):
            frame.prepare(self.root, self.out)
            with self.assertRaises(FileExistsError):
                frame.prepare(self.root, self.out)
        for path, digest in self.pins.items():
            self.assertEqual(hashlib.sha256((self.root / path).read_bytes()).hexdigest(), digest)
            self.assertEqual((self.out / path).read_text().count(frame.MATCH), 1)

    @unittest.skipUnless(shutil.which("cc"), "requires a C compiler")
    def test_runtime_scope(self):
        main = r"""
int main(void) {
    params.ImagePathName.Buffer = u"C:\\EVE Frontier.exe";
    unsetenv("EVE_FRONTIER_MANAGED_FRAME");
    if (frontier_launcher_frame(1, 15)) return 1;
    setenv("EVE_FRONTIER_MANAGED_FRAME", "0", 1);
    if (frontier_launcher_frame(1, 15)) return 2;
    setenv("EVE_FRONTIER_MANAGED_FRAME", "1", 1);
    if (!frontier_launcher_frame(1, 15)) return 3;
    if (frontier_launcher_frame(0, 15) || frontier_launcher_frame(2, 15)) return 4;
    for (int i = 0; i < 64; ++i)
        if (i != 15 && frontier_launcher_frame(1, i)) return 5;
    params.ImagePathName.Buffer = u"C:\\exefile.exe";
    return frontier_launcher_frame(1, 15) ? 6 : 0;
}
"""
        exe = self.root / "test"
        subprocess.run(["cc", "-x", "c", "-", "-o", exe],
                       input=FIXTURE + frame.MATCH + main, text=True, check=True)
        subprocess.run([exe], check=True)


class GameFrame(unittest.TestCase):
    def test_inputs_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "out"
            src = root / game.X11
            src.parent.mkdir(parents=True)
            source = game.STYLE + "\n{\n" + game.GUARD + "\n}\n"
            src.write_text(source)
            with self.assertRaises(ValueError):
                game.prepare(root, out)
            self.assertFalse(out.exists())
            for invalid in (source + game.GUARD, game.STYLE, game.GUARD):
                with self.assertRaises(ValueError):
                    game.change(invalid)
            with patch.object(game, "PINS", {hashlib.sha256(src.read_bytes()).hexdigest()}):
                game.prepare(root, out)
                with self.assertRaises(FileExistsError):
                    game.prepare(root, out)
            self.assertEqual(src.read_text(), source)
            self.assertIn("&& !frontier_game_frame( style )", (out / game.X11).read_text())

    @unittest.skipUnless(shutil.which("cc"), "requires a C compiler")
    def test_game_scope(self):
        main = r"""
int main(void) {
    params.ImagePathName.Buffer = u"C:\\bin64\\exefile.exe";
    unsetenv("EVE_FRONTIER_GNOME_FRAME");
    if (frontier_game_frame(15)) return 1;
    setenv("EVE_FRONTIER_GNOME_FRAME", "0", 1);
    if (frontier_game_frame(15)) return 2;
    setenv("EVE_FRONTIER_GNOME_FRAME", "1", 1);
    if (!frontier_game_frame(15)) return 3;
    if (frontier_game_frame(14) || frontier_game_frame(15 | WS_CHILD)) return 4;
    params.ImagePathName.Buffer = u"C:\\EVE Frontier.exe";
    if (frontier_game_frame(15)) return 5;
    params.ImagePathName.Buffer = u"C:\\otherexefile.exe";
    if (frontier_game_frame(15)) return 6;
    params.ImagePathName.Buffer = NULL;
    return frontier_game_frame(15) ? 7 : 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "test"
            subprocess.run(["cc", "-x", "c", "-", "-o", exe],
                           input=FIXTURE + game.MATCH + main, text=True, check=True)
            subprocess.run([exe], check=True)
