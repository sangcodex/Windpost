"""Generate editable harbor meshes. Run through Blender in background mode."""
import sys
from pathlib import Path
import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"Architecture")]
from geo import reset, info
from pier import dock
from folds import paper_boat
from craft import skiff
from packet import ferry

OUTPUT = HERE.parents[1] / "ArtSource/Harbor"
MODELS = {"Dock":dock, "PaperBoat":paper_boat, "Skiff":skiff, "Ferry":ferry}


def build(selection):
    for i, (name, factory) in enumerate(MODELS.items()):
        if selection and name not in selection:
            continue
        reset(4167 + i*65)
        factory()
        bpy.context.view_layer.update()
        n = info()
        assert n>200
        bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT/(name+".blend")),compress=True,check_existing=False)
        print(f"HARBOR {name} {n} triangles", flush=True)


if __name__=='__main__':
    build(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
