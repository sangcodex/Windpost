"""Verify core Unity asset, metadata, localization, audio, shader, and doc integrity."""
import os
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
GAME = Path(os.getenv("WP_PROJECT", ROOT))
ASSETS = GAME / "Assets"
RES = ASSETS / "Resources"


class ProjectHealthTests(unittest.TestCase):
    def test_meta_integrity(self):
        orphans = []
        missing = []
        for path in sorted(ASSETS.rglob("*")):
            if path.name == ".DS_Store":
                continue
            if path.suffix == ".meta":
                if not path.with_suffix("").exists():
                    orphans.append(str(path.relative_to(GAME)))
            else:
                if not Path(f"{path}.meta").exists():
                    missing.append(str(path.relative_to(GAME)))
        self.assertEqual([], orphans, f"Orphan .meta files: {orphans}")
        self.assertEqual([], missing, f"Missing .meta files: {missing}")

    def test_core_models_packed(self):
        for kit in ("Architecture", "Botany", "Characters", "Harbor", "Rooms", "Scenery"):
            source_names = {f.stem for f in (ROOT / "ArtSource" / kit).glob("*.blend")}
            packed_names = {f.stem for f in (RES / "Models" / kit).glob("*.wpm")}
            self.assertTrue(source_names, f"No .blend sources in {kit}")
            self.assertEqual(source_names, packed_names, f"Mismatch in {kit}")
            for name in packed_names:
                model = RES / "Models" / kit / f"{name}.wpm"
                self.assertGreater(model.stat().st_size, 512, str(model))

    def test_audio_and_materials_present(self):
        audio_cs = (ASSETS / "Windpost/Life/Audio.cs").read_text()
        expected_audio = set(re.findall(r'Source\("([^"]+)",true\)', audio_cs))
        sfx_match = re.search(r'new\[\]\{([^}]+)\}', audio_cs)
        self.assertIsNotNone(sfx_match)
        expected_audio.update(re.findall(r'"([^"]+)"', sfx_match.group(1)))
        actual_audio = {
            p.stem for p in (RES / "Audio").iterdir() if p.suffix in (".wav", ".mp3", ".ogg")
        }
        self.assertEqual(set(), expected_audio - actual_audio)

        finishes = set()
        for cs in ASSETS.rglob("*.cs"):
            finishes.update(re.findall(r'Art\.Finish\("([^"]+)"\)', cs.read_text()))
        materials = {p.stem for p in (RES / "Materials").glob("*.mat")}
        shaders = {p.stem for p in (RES / "Shaders").glob("*.shader")}
        self.assertEqual(set(), finishes - materials)
        self.assertEqual(set(), finishes - shaders)

    def test_kinds_have_icons_and_labels(self):
        state = (ASSETS / "Windpost/World/State.cs").read_text()
        kinds = [
            k.strip()
            for k in re.search(r"enum\s+Kind\s*\{([^}]+)\}", state).group(1).split(",")
        ]
        zh = {
            line.split("=", 1)[0]
            for line in (RES / "zh.txt").read_text().splitlines()
            if "=" in line
        }
        icons = {p.stem for p in (RES / "Icons").glob("*.png")}
        self.assertEqual([], [k for k in kinds if k not in zh])
        self.assertEqual([], [k for k in kinds if k not in icons])

    def test_bilingual_readmes_cross_linked(self):
        en = (ROOT / "README.md").read_text()
        zh = (ROOT / "README.zh.md").read_text()
        self.assertIn("README.zh.md", en)
        self.assertIn("README.md", zh)


if __name__ == "__main__":
    unittest.main()
