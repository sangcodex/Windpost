"""Check visible geometry and animation markers in all four harbor sources."""
from pathlib import Path
import shutil
import subprocess
import unittest


class HarborTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("blender"), "Requires Blender")
    def test_craft_and_landing(self):
        proc = subprocess.run(
            ["blender", "-b", "-t", "2", "--factory-startup", "--disable-autoexec",
             "--python-exit-code", "1", "-P", "Tools/Harbor/check.py"],
            cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=150,
        )
        text = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, 0, text)
        self.assertIn('HARBOR OK 4 models', text, text)
        self.assertEqual(4, text.count('HARBOR CHECK'), text)


if __name__ == "__main__":
    unittest.main()
