"""Create test-only Godot slots in a private workspace and verify the JSON converter."""
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "Tools/Legacy/convert.py"
GODOT = shutil.which("godot") or shutil.which("godot4")

FIXTURE = """extends SceneTree
func _initialize():
    var lot = {"kind":"house","x":-4.0,"z":2.5,"variant":2,"rot":PI/2,
               "w":7.0,"d":6.0,"born":1,"id":1,"paint":1}
    var tree = {"kind":"tree","x":1.0,"z":4.5,"variant":1,"rot":0.,
                "w":.72,"d":.72,"born":-3,"id":2,"paint":5}
    var path = {"id":3,"width":2.0,"points":[Vector2(-5,3),Vector2(0,3),Vector2(4,2)]}
    var river = {"id":4,"width":3.0,"points":[Vector2(0,-24),Vector2(0,24)]}
    var pond = {"id":5,"width":5.5,"points":[Vector2(8,-3)]}
    var brush = {"id":6,"width":3.4,"amount":-.95,"points":[Vector2(-2,-1)]}
    var map = {"items":[lot,tree],"roads":[path],"rivers":[river,pond],"edits":[brush]}
    var route = PackedVector2Array([Vector2(-1,4),Vector2(1,5)])
    var cat = [-1., 4., PI/4., route, 1, 5.2]
    var letter = {"id":1,"day":1,"season":0,"hour":7.5,"meters":12,"crossed":true,
                  "kind":2,"read":false,"trees":1}
    var data = {"day":2,"hour":21.125,"seed":85,"shape":0,"season":1,"next_id":7,
                "map":map,"neighbors":{"affinity":4,"actors":[cat]},"letters":[letter],
                "view":{"pivot":Vector3(2,1,3),"yaw":.25,"pitch":.52,"radius":44.},
                "spawn":Vector2(2.75,6)}
    var rec = {"version":1,"stamp":"2026-12-01 15:10:12","content":data}
    for name in ["valid.bin.bak","wrong.bin","duplicate.bin"]:
        if name=="wrong.bin":
            rec.version=7
        if name=="duplicate.bin":
            rec.version=1
            tree.id=1
        var out = FileAccess.open("res://"+name,FileAccess.WRITE)
        out.store_var(rec)
        out.close()
    quit()
"""


class MappingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec = importlib.util.spec_from_file_location("windpost_import", SCRIPT)
        cls.legacy = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.legacy)

    def test_schema_and_explicit_orientation(self):
        source = (ROOT / "Assets/Windpost/World/State.cs").read_text()
        for name, expected in [("Kind", self.legacy.KINDS), ("Ink", ["Path","Stream","Pond","Raise","Lower"])]:
            raw = re.search(r"enum\s+"+name+r"\s*\{([^}]+)\}",source).group(1)
            self.assertEqual([v.strip() for v in raw.split(",")],expected)
        self.assertEqual(self.legacy.position([2,-3]), {"x":-2.32,"y":-3.48})
        self.assertIn("float[] legacyRock", source)

    def test_visitor_and_cat_memories(self):
        state = {"actors": [[1., 2., .3]] * 5, "perch": 29, "dock": 12, "passage": .8, "shore_time": .32}
        for stage, mode in enumerate(("inbound","land","explore","return","board","outbound"), 1):
            records = self.legacy.residents(dict(state, voyage=mode))
            self.assertEqual(records[0]["seat"],29)
            guest = records[-1]
            self.assertEqual((guest["key"],guest["stage"],guest["seat"]),("Visitor",stage,12))
            eased = guest["distance"] ** 2 * (3 - 2 * guest["distance"])
            self.assertAlmostEqual(eased, [.2,.32,0,0,.68,.8][stage-1])

    def test_variants_and_dock_alignment(self):
        lot = dict(x=4., z=17., w=2.4, d=5., rot=math.pi*.5, born=1, id=1, paint=0)
        for variant, expected in enumerate(["Cherry","Fir","Willow"]):
            obj = self.legacy.lot(dict(lot, kind="tree", variant=variant))
            self.assertEqual(self.legacy.KINDS[obj["kind"]],expected)
        dock = self.legacy.lot(dict(lot,kind="dock",variant=0))
        self.assertAlmostEqual(dock["at"]["x"] + dock["size"]["y"]*.5, -(4.-2.5)*1.16)


@unittest.skipUnless(GODOT, "Godot 4 CLI is required for reading v1 saves")
class LegacyFixtureTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "project.godot").write_text('config_version=5\n[application]\nconfig/name="LegacyProof"\n')
        (self.root / "make.gd").write_text(FIXTURE)
        run = subprocess.run(
            [GODOT, "--headless", "--log-file", str(self.root / "test.log"), "--quit-after", "2", "--script", "make.gd"],
            cwd=self.root, capture_output=True, timeout=60, env={**os.environ, "HOME":temp.name},
        )
        self.assertEqual(run.returncode,0,run.stderr)
        self.src = self.root / "valid.bin.bak"

    def convert(self, src, out):
        return subprocess.run([sys.executable, str(SCRIPT), str(src), str(out), "--godot", GODOT],
                              cwd=self.root, capture_output=True, text=True, timeout=100)

    def test_import_and_no_overwrite(self):
        output = self.root / "Imported-1.json"
        before = self.src.read_bytes()
        run = self.convert(self.src, output)
        self.assertEqual(run.returncode,0,run.stderr)
        raw = output.read_bytes()
        town = json.loads(raw)
        self.assertEqual((town["version"],town["seed"],town["day"],town["season"],town["serial"]),(2,85,2,1,7))
        self.assertEqual((town["affinity"],town["actors"][0]["key"]),(4,"Orange"))
        self.assertEqual(town["actors"][0]["route"][-1],{"x":-1.16,"y":5.8})
        self.assertEqual(town["focus"],{"x":-2.32,"y":3.48})
        self.assertEqual(town["spawn"],{"x":-3.19,"y":6.96})
        self.assertEqual(town["map"]["lots"][0]["yaw"],-90.)
        self.assertTrue(town["map"]["lots"][1]["natural"])
        self.assertEqual(sorted(s["ink"] for s in town["map"]["strokes"]),[0,1,2,4])
        self.assertTrue(town["mail"][0]["crossed"])
        self.assertEqual(town["mail"][0]["house"],1)
        self.assertEqual(town["mail"][0]["distance"],12)
        grid=town["legacyRock"]
        self.assertEqual(len(grid),225**2)
        self.assertAlmostEqual(grid[112*225+112],1.1963,places=3)
        self.assertLess(grid[0],-.2)
        self.assertGreater(grid[69*225+140],3.25)
        self.assertNotEqual(self.convert(self.src, output).returncode,0)
        self.assertEqual(output.read_bytes(),raw)
        self.assertEqual(self.src.read_bytes(),before)

    def test_invalid_data_and_reserved_slots_leave_no_output(self):
        bad = self.root / "short.bin"
        bad.write_bytes(self.src.read_bytes()[:79])
        for source in [bad,self.root / "wrong.bin", self.root / "duplicate.bin"]:
            output = self.root / "Imported-3.json"
            self.assertNotEqual(self.convert(source,output).returncode,0)
            self.assertFalse(output.exists())
        slot=self.root / "slot-2.json"
        self.assertNotEqual(self.convert(self.src,slot).returncode,0)
        self.assertFalse(slot.exists())


if __name__ == "__main__":
    unittest.main()
