from pathlib import Path
import subprocess
import unittest


class CharacterTests(unittest.TestCase):
    def test_mesh_and_pivot_contract(self):
        root = Path(__file__).resolve().parents[1]
        run = subprocess.run(
            ["blender", "--background", "--factory-startup", "--threads", "2",
             "--python-exit-code", "1", "--python", "Tools/Characters/verify.py"],
            cwd=root, capture_output=True, text=True, timeout=180,
        )
        log = run.stdout + run.stderr
        self.assertEqual(run.returncode, 0, log)
        self.assertEqual(log.count("CHARACTER VERIFIED"), 18, log)
        self.assertEqual(log.count("LOD VERIFIED"), 9, log)
        self.assertIn("All character assets verified", log)


if __name__ == "__main__":
    unittest.main()
