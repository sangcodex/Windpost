"""Author the two resolutions of each inlet animal, with identical joint positions."""
from __future__ import annotations

import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"Characters")]
import atelier
from animals import FISH, GULL, NAMES
from fish import Catch

atelier.SOURCE = HERE.parents[1]/"ArtSource/Shoal"


def sculpt(name: str, far: bool) -> None:
    atelier.reset()
    if name in FISH:
        Catch(name, far)
    elif name == GULL:
        from seabird import gull
        gull(far)
    else:
        from pinniped import seal
        seal(far)
    key = name+("_Far" if far else "")
    atelier.finish(key, save=False)
    for ob in bpy.context.scene.objects:
        if ob.type == "EMPTY":
            ob.empty_display_size = .013
            continue
        mesh = ob.data
        bad = [f.index for f in mesh.loop_triangles if f.area <= 5e-13]
        if bad:
            raise ArithmeticError(f"{key} {ob.name} has degenerate triangles {bad[:5]}")
    for area in bpy.context.screen.areas:
        if area.type != "VIEW_3D":
            continue
        region = area.spaces.active.region_3d
        if name in FISH:
            region.view_location = (0, 0, 0)
            region.view_distance = FISH[name]*1.229
        elif name == GULL:
            region.view_distance = 1.56
    path = atelier.SOURCE/(key+".blend")
    bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True, check_existing=False)


if __name__ == "__main__":
    selected = sys.argv[sys.argv.index("--")+1:] or NAMES
    if set(selected)-set(NAMES):
        raise ValueError(f"Invalid asset selection: {selected}")
    atelier.SOURCE.mkdir(exist_ok=True, parents=True)
    for animal in selected:
        for low in (False, True):
            sculpt(animal, low)
