"""Build each source in Blender, then evaluate bevels and validate the resulting geometry."""
from __future__ import annotations

import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"Architecture"), str(HERE.parent/"Harbor"), str(HERE.parent/"Seafolk")]
import geo
from cays import ARCH, CLAM, NAMES, SHIP, TOWER
from whistle import tower

DEST = HERE.parents[1]/"ArtSource/Cays"


def verify() -> int:
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    count = 0
    for ob in bpy.context.scene.objects:
        if ob.type == "EMPTY" and ob.name.startswith("WP_"):
            continue
        assert ob.type == "MESH", ob.name
        mesh = ob.evaluated_get(graph).data
        areas = np.empty(len(mesh.loop_triangles), dtype=np.float32)
        mesh.loop_triangles.foreach_get("area", areas)
        assert areas.size and np.isfinite(areas).all() and areas.min() > 1e-12, (ob.name, areas.min())
        count += areas.size
    return count


def make(name: str, far: bool) -> None:
    geo.reset(956+NAMES.index(name))
    geo.far = far
    if name == TOWER:
        tower()
    elif name == SHIP:
        from letter import wreck
        wreck()
    elif name == ARCH:
        from tide_eye import grotto
        grotto()
    elif name == CLAM:
        from shell import scallop
        scallop()
    count = verify()
    for area in bpy.context.screen.areas:
        if area.type != "VIEW_3D":
            continue
        space = area.spaces.active
        space.shading.color_type = "MATERIAL"
        space.overlay.show_extras = False
        space.region_3d.view_distance = 1.55 if name == CLAM else 11
        space.region_3d.view_location = (0, 0, .15 if name == CLAM else .75)
        space.region_3d.view_rotation = geo.V((-.44, 1, -.37)).to_track_quat("-Z", "Y")
    key = name+("_Far" if far else "")
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST/(key+".blend")), compress=True, check_existing=False)
    print(f"CAYS {key} {count} triangles", flush=True)


if __name__ == "__main__":
    requested = sys.argv[sys.argv.index("--")+1:] or NAMES
    if set(requested)-set(NAMES):
        raise ValueError(f"Invalid landmark selection {requested}")
    DEST.mkdir(exist_ok=True, parents=True)
    for key in requested:
        for distant in (False, True):
            make(key, distant)
