"""Offline checks for player-facing instructions and synthetic shortcuts."""
import configparser
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class GuideTests(unittest.TestCase):
    def test_relative_links(self):
        pages = subprocess.check_output(
            ["git", "ls-files", "-z", "--", "*.md"], cwd=ROOT
        ).decode().split("\0")
        for filename in filter(None, pages):
            page = ROOT / filename
            for link in re.findall(r"\]\(([^)]+)\)", page.read_text()):
                if link.startswith(("http://", "https://")):
                    continue
                name, _, anchor = link.partition("#")
                target = (page.parent / name).resolve() if name else page
                if target.is_dir():
                    target /= "README.md"
                with self.subTest(page=page.name, link=link):
                    self.assertTrue(target.is_relative_to(ROOT) and target.is_file())
                    if anchor:
                        headings = re.findall(r"^#+ (.+)$", target.read_text(), re.M)
                        slugs = [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                                 for h in headings]
                        self.assertIn(anchor, slugs)

    def test_fix_scope_before_commands(self):
        index = (ROOT / "README.md").read_text()
        for fix in (ROOT / "fixes").iterdir():
            with self.subTest(fix=fix.name):
                intro = (fix / "README.md").read_text().split("```", 1)[0]
                self.assertIn("## Does this fit your setup?", intro)
                self.assertIn("(../../guides/environment.md)", intro)
                self.assertIn("(RESULTS.md)", intro)
                self.assertIn(f"(fixes/{fix.name}/RESULTS.md)", index)

    def test_dx11_line(self):
        for page in ("README.md", "fixes/003-dx11-fallback/README.md"):
            lines = re.findall(r"```text\n(.*?)\n```", (ROOT / page).read_text(), re.S)
            self.assertEqual(lines, ["TRINITYPLATFORM=dx11 %command%"])

    def test_desktop_entry(self):
        guide = (ROOT / "guides/desktop.md").read_text()
        template, = re.findall(r"```ini\n(.*?)\n```", guide, re.S)
        entry = template.replace("WINDOW_CLASS", "steam_app_123").replace("GAME_ID", "456")
        config = configparser.ConfigParser(interpolation=None)
        config.optionxform = str
        config.read_string(entry)
        main = config["Desktop Entry"]
        self.assertEqual(main["StartupWMClass"], "steam_app_123")
        self.assertEqual(main["Icon"], "eve-frontier-local")
        self.assertIn(main["Icon"] + ".png", guide)
        self.assertEqual(main["Actions"], "Launch;")
        for section in ("Desktop Entry", "Desktop Action Launch"):
            self.assertEqual(config[section]["Exec"], "steam steam://rungameid/456")
        if shutil.which("desktop-file-validate"):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "steam_app_123.desktop"
                path.write_text(entry + "\n")
                subprocess.run(["desktop-file-validate", path], check=True)
