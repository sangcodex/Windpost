"""Generate independent editable night railway meshes in a single Blender process."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "Architecture")]

import bpy
import geo
from mailcar import mailcar
from halt import halt
from signals import gate, switch, wing_pin

OUTPUT = HERE.parents[1] / "ArtSource/NightMail"
MODELS = {"Mailcar":mailcar, "Gate":gate, "Switch":switch, "WingPin":wing_pin, "Halt":halt}


def build(selection):
    if set(selection).difference(MODELS):
        raise ValueError("Expected one or more of " + ", ".join(MODELS))
    OUTPUT.mkdir(exist_ok=True)
    for i, (name,factory) in enumerate(MODELS.items()):
        if selection and name not in selection:
            continue
        geo.reset(4174 + i*311)
        factory()
        bpy.context.view_layer.update()
        triangles = geo.info()
        assert triangles > 200
        bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT/(name+".blend")),compress=True,check_existing=False)
        print(f"NIGHT-MAIL {name} {triangles} triangles",flush=True)


if __name__ == "__main__":
    build(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
