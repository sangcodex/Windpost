"""Source inputs, runtime tables, scenes and independently playable study gates."""
from collections import Counter
import os
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
GAME=Path(os.getenv("WP_PROJECT", ROOT))
RES=GAME/"Assets/Resources"
HAS_STUDIES=(GAME/"Assets/Windpost/Adventure/Studies/FieldStudies.cs").is_file()
HAS_QUESTS=any((RES/"Quest").glob("*.txt"))

@unittest.skipUnless(HAS_STUDIES, "Requires optional Echo Atlas FieldStudies.cs")
class Studies(unittest.TestCase):
    def play(self, name, actions):
        return subprocess.run([sys.executable,ROOT/"Tools/studies.py",name,actions],
            text=True,capture_output=True,check=True).stdout

    def test_blueprints(self):
        for name, line in [("trail","wwwaaddssdd"),("rainbeam","dadaa"),("orchard","7841236"),
                           ("kite","ddwwwwddaaaawwdw"),("sluice","1454145")]:
            with self.subTest(name=name):
                self.assertTrue(self.play(name,line).endswith("SOLVED\n"))

    def test_tension(self):
        self.assertIn("Tension: 7",self.play("kite","ddwwwwddaaaad"))
        self.assertIn("FAILED",self.play("kite","ddwwwwddaaaad"))

    def test_water_preserved(self):
        report=self.play("sluice","1454145")
        fills=re.findall(r"Water: (\d+), (\d+), (\d+)",report)
        self.assertEqual(7,len(fills))
        for row in fills:self.assertEqual(8,sum(map(int,row)))

    def test_weights(self):
        self.assertTrue(self.play("rainbeam","aa").endswith("FAILED\n"))

class Tables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables=[RES/'zh.txt',*sorted((RES/'Quest').glob('*.txt'))]
        cls.lines=[line for path in cls.tables for line in path.read_text().splitlines() if '=' in line]
        cls.data=dict(line.split('=',1) for line in cls.lines)

    def test_no_shadowed_keys(self):
        count=Counter(x.split('=',1)[0] for x in self.lines)
        self.assertEqual([],[(k,v) for k,v in count.items() if v>1])

    @unittest.skipUnless(HAS_QUESTS, "Requires optional Echo Atlas quest tables")
    def test_story_navigation(self):
        keys={k[4:] for k in self.data if k.startswith('pin.')}
        self.assertGreaterEqual(len(keys),22)
        for name in keys:self.assertIn('goal.'+name,self.data)
        for key in self.data:
            if key.startswith('post.') and key.endswith('.body'):
                self.assertIn(key[:-5],self.data)
                self.assertIn(key[:-5]+'.sign',self.data)

    def test_no_missing_effects(self):
        for key in self.data:
            if key.startswith('noise.') and key.endswith('.hint'):
                name=key.split('.')[1]
                self.assertTrue((RES/'Audio'/f'{name}.wav').is_file(),name)

    @unittest.skipUnless(HAS_QUESTS, "Requires optional Echo Atlas quest tables")
    def test_calendar_names(self):
        for name in ['Rain','Storm','Mist','Clear','Snow']:
            self.assertIn('time.'+name,self.data)
            self.assertIn('sky.'+name,self.data)

    def test_chinese_only_in_resources(self):
        for path in [*(GAME/'Assets/Windpost').rglob('*.cs'),*(GAME/'Assets/Editor').rglob('*.cs'),
                     *(GAME/'Assets/Tests').rglob('*.cs')]:
            self.assertIsNone(re.search('[\u3400-\u9fff]',path.read_text()),str(path))

    def test_character_sets(self):
        from fontTools.ttLib import TTFont
        glyphs=set(''.join(self.data.values()))
        for name in ["sans","ink"]:
            font=TTFont(RES/'Fonts'/(name+'.ttf'))
            chars=font.getBestCmap()
            missing=[ch for ch in glyphs if '\u3400'<=ch<='\u9fff' and ord(ch) not in chars]
            self.assertEqual([],missing,name)

    def test_scene_intact(self):
        self.assertIn('path: Assets/Scenes/Lake.unity',(GAME/'ProjectSettings/EditorBuildSettings.asset').read_text())
        self.assertEqual(1,(GAME/'Assets/Scenes/Lake.unity').read_text().count(
            (GAME/'Assets/Windpost/BayGame.cs.meta').read_text().split('guid: ')[1].splitlines()[0]))

    @unittest.skipUnless(HAS_QUESTS, "Requires optional Echo Atlas packed model kits")
    def test_packed_sources(self):
        for kit in ['Wayfarers','Worksites','Wilds','TrailKit','Deepwork']:
            names={f.stem for f in (ROOT/'ArtSource'/kit).glob('*.blend')}
            self.assertTrue(names)
            self.assertEqual(names,{f.stem for f in (RES/'Models'/kit).glob('*.wpm')})
            for name in names:
                path=RES/'Models'/kit/(name+'.wpm')
                self.assertGreater(path.stat().st_size,2048)

if __name__=="__main__":
    unittest.main()
