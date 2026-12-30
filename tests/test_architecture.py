from pathlib import Path
import shutil
import subprocess
import unittest


class ArchitectureTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("blender"), "Requires Blender")
    def test_meshes_joinery_and_pivots(self):
        run = subprocess.run(
            ["blender", "--background", "--factory-startup", "--disable-autoexec",
             "--threads", "2", "--python-exit-code", "1", "--python", "Tools/Architecture/verify.py"],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True, timeout=240,
        )
        output = run.stdout + run.stderr
        self.assertEqual(run.returncode, 0, output)
        self.assertIn("ARCH VERIFIED 9 models, 5 distant versions", output)


if __name__ == "__main__":
    unittest.main()
