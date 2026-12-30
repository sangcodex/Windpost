"""Verify source integrity and the authored travel clearances of the night mail set."""
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]


class NightMailTests(unittest.TestCase):
    def test_editable_sources(self):
        names = {"Mailcar", "Halt", "Switch", "Gate", "WingPin"}
        actual = {f.stem for f in (ROOT / "ArtSource/NightMail").glob("*.blend")}
        self.assertEqual(names, actual)

    @unittest.skipUnless(shutil.which("blender"), "Requires Blender")
    def test_game_geometry(self):
        run = subprocess.run(
            ["blender", "-b", "-t", "2", "--factory-startup", "--disable-autoexec",
             "--python-exit-code", "1", "-P", "Tools/NightMail/check.py"],
            cwd=ROOT, capture_output=True, text=True, timeout=150,
        )
        output = run.stdout + run.stderr
        self.assertEqual(0, run.returncode, output)
        self.assertEqual(5, output.count("NIGHT-MAIL CHECK"), output)
        self.assertIn("NIGHT-MAIL OK 5 models", output)


if __name__ == "__main__":
    unittest.main()
