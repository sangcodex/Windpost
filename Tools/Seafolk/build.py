"""Build editable source models with meter-scale origins. Run from Blender only."""
from __future__ import annotations

import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"Architecture"), str(HERE.parent/"Harbor")]
import geo
from hardware import bollard, cargo
from yawl import yawl
from trader import trader
from fishmarket import booth
from tackle import bobber, net, reel_rod, trap

DEST = HERE.parents[1]/"ArtSource/Seafolk"
JOBS = (("LanternYawl", yawl), ("TradeCrate", cargo), ("MooringPost", bollard), ("SevenTrader", trader),
        ("CreelPot", trap), ("TideNet", net), ("BellFloat", bobber), ("ReedRod", reel_rod), ("FishBooth", booth))


def _verify() -> int:
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    total = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "EMPTY" and obj.name.startswith("WP_"):
            continue
        assert obj.type == "MESH", obj.name
        mesh = obj.evaluated_get(graph).data
        count = len(mesh.loop_triangles)
        areas = np.empty(count, dtype=np.float32)
        mesh.loop_triangles.foreach_get("area", areas)
        assert count and np.all(np.isfinite(areas)) and areas.min() > 1e-12, (obj.name, areas.min())
        total += count
    return total


def build(selection: list[str]) -> None:
    unknown = set(selection) - {name for name, _ in JOBS}
    if unknown:
        raise ValueError(f"Unknown model {unknown}")
    DEST.mkdir(parents=True, exist_ok=True)
    for seed, (name, model) in enumerate(JOBS, start=7110):
        if selection and name not in selection:
            continue
        geo.reset(seed)
        model()
        count = _verify()
        bpy.ops.wm.save_as_mainfile(filepath=str(DEST/(name+".blend")), compress=True, check_existing=False)
        print(f"SEAFOLK {name} {count} triangles", flush=True)


if __name__ == "__main__":
    build(sys.argv[sys.argv.index("--")+1:])
