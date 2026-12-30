"""Run serially with no other Unity editor attached to this project."""
import os
from pathlib import Path
import subprocess
import unittest


class WorldAuditTests(unittest.TestCase):
    def test_world_physics_navigation_and_interiors(self):
        project = Path(os.getenv("WP_PROJECT", Path(__file__).resolve().parents[1]))
        path = project / ".local/WorldAudit.log"
        stamp = path.stat().st_mtime_ns if path.exists() else None
        result = subprocess.run(
            ["Tools/unity.sh", "WorldAudit"], cwd=project,
            capture_output=True, text=True, timeout=900,
        )
        output = result.stdout + result.stderr
        if path.exists() and path.stat().st_mtime_ns != stamp:
            output += path.read_text(errors="replace")
        self.assertEqual(result.returncode, 0, output[-6000:])
        for token in ("WORLD_BUILD", "WORLD_PROBE river", "WORLD_WALK built",
                      "WORLD_WALK cut", "WORLD_WALK undo", "WORLD_PROBE redo",
                      "WORLD_TERRAIN", "WORLD_MAIL", "WORLD_STARTER", "WORLD_AUDIT OK"):
            self.assertIn(token, output, output[-5000:])
        for house in ("Cottage", "Court", "PostOffice", "Windmill"):
            self.assertIn(f"WORLD_ROOM {house}", output)


if __name__ == "__main__":
    unittest.main()
