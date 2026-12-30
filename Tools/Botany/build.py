"""Run via blender -b -t 2 -P Tools/Botany/build.py -- Cherry CherryB."""
import json
import sys
from pathlib import Path
import time

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from fir import fir, silhouette
from nest import nest
from orchard import cherry
from riparian import birch, willow
from outcrop import rock
from wetland import lotus, rush
from wildflowers import bush, daisies, grass, hydrangea, lupine, meadow

ROOT = HERE.parents[1]
ART = ROOT / 'ArtSource/Botany'
LOCAL = ROOT / '.local/Botany'
LOCAL.mkdir(parents=True, exist_ok=True)
MODELS = {"Cherry": (cherry, 0), "CherryB": (cherry, 1),
          "Birch": (birch, 0), "BirchB": (birch, 1), "Willow": (willow, 0),
          "Fir": (fir, 0), "FirB": (fir, 1),
          "Meadow": (meadow, 0), "Daisies": (daisies, 0), "Grass": (grass, 0),
          "Lupine": (lupine, 0), "Hydrangea": (hydrangea, 0), "Bush": (bush, 0),
          "Rush": (rush, 0), "Lotus": (lotus, 0),
          "RockA": (rock, 0), "RockB": (rock, 1), "RockC": (rock, 2), "MossStone": (rock, 3)}


EXTRAS = {"Nest": (nest, 0), "Fir_Distant": (silhouette, 0), "FirB_Distant": (silhouette, 1)}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = "METRIC"


def build(name):
    stamp = time.perf_counter()
    reset()
    kind = name.removesuffix('_Far').removesuffix('_Mid')
    factory, variation = EXTRAS[kind] if kind in EXTRAS else MODELS[kind]
    tree = factory(variation, 2 if name.endswith('_Far') else int(name.endswith('_Mid')))
    parts = tree.finish()
    stats = {}
    for obj in parts:
        verts = obj.data.vertices
        stats[obj.name] = {
            'vertices': len(verts),
            'triangles': len(obj.data.loop_triangles),
            'materials': len(obj.data.materials),
        }
    points = [v.co for obj in parts for v in obj.data.vertices]
    bounds = [(round(min(p[i] for p in points), 3), round(max(p[i] for p in points), 3)) for i in range(3)]
    assert bounds[2][0] <= .01
    count = sum(item['triangles'] for item in stats.values())
    (LOCAL / f'{name}.json').write_text(json.dumps({'total': count, 'bounds': bounds, 'parts': stats}, indent=2))
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(ART / (name + '.blend')), compress=True)
    print(f"PLANT {name} {count} triangles, bounds {bounds} {time.perf_counter()-stamp:.2f}s", flush=True)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for item in (args or [*MODELS, *EXTRAS]):
        build(item)
        if item in MODELS:
            build(item + '_Mid')
            build(item + '_Far')
