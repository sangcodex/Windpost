"""Check the artist sources independently of Unity."""
from pathlib import Path
import shutil
import subprocess
import unittest


class BotanyTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("blender"), "Requires Blender")
    def test_native_meshes_and_lods(self):
        result = subprocess.run(
            ["blender", "-b", "-t", "2", "--factory-startup", "--disable-autoexec",
             "--python-exit-code", "1", "-P", "Tools/Botany/check.py"],
            cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=240,
        )
        log = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, log)
        self.assertNotIn("DEGENERATE", log, log)
        self.assertIn("BOTANY 60 models", log, log)


if __name__ == "__main__":
    unittest.main()
