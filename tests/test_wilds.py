"""Validate the Blender-only sources without opening the Unity project."""
from pathlib import Path
import subprocess
import unittest


class WildsTests(unittest.TestCase):
    def test_creatures_rigs_and_interactions(self):
        result = subprocess.run(
            ["blender", "--background", "--factory-startup", "--threads", "2",
             "--python-exit-code", "1", "--python", "Tools/Wilds/verify.py"],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True, timeout=300,
        )
        log = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, log)
        self.assertEqual(log.count("WILD VERIFIED"), 15, log)
        for item in ("BOSS CrystalCrab", "BOSS TideTortoise", "WING span", "DECK samples 25"):
            self.assertIn(item, log)


if __name__ == "__main__":
    unittest.main()
