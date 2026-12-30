"""Run inside a fresh Blender process to inspect the complete clothing collection."""
from __future__ import annotations

import sys
from math import isfinite
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import anatomy
import tailor

LOOKS = (("Evelyn", False), ("Evelyn", True), ("Kael", False), ("Kael", True), ("Lyssia", False))
WEIGHT_TOLERANCE = .002
MIN_AREA = 1e-12


def _check_object(ob: bpy.types.Object, rig: bpy.types.Object) -> int:
    mesh = ob.data
    if mesh.validate() or not mesh.uv_layers or not mesh.color_attributes.get("Tint"):
        raise ValueError(f"Invalid geometry or missing surface attributes on {ob.name}")
    if not mesh.materials or not mesh.polygons or any(t.area < MIN_AREA for t in mesh.loop_triangles):
        raise ValueError(f"Missing material or collapsed surface on {ob.name}")
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        if any(not e.is_contiguous for e in bm.edges):
            raise ValueError(f"Open or inconsistent surface on {ob.name}")
    finally:
        bm.free()
    anatomy.bind(ob, rig)
    for group in ob.vertex_groups:
        if group.name not in rig.data.bones:
            raise ValueError(f"Unknown bone {group.name} on {ob.name}")
    for vertex in mesh.vertices:
        weight = sum(g.weight for g in vertex.groups)
        if not isfinite(weight) or abs(weight - 1.) > WEIGHT_TOLERANCE or len(vertex.groups) > 4:
            raise ValueError(f"Invalid weights on {ob.name}, vertex {vertex.index}")
    return len(mesh.loop_triangles)


def _check_look(hero: str, premium: bool) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = anatomy.rig(anatomy.skeleton(hero))
    tailor.build(hero, premium)
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    triangles = sum(_check_object(obj, rig) for obj in objects)
    weighted = {g.name for obj in objects for g in obj.vertex_groups}
    required = {f"{link}{side}{i}" for link in ("Finger", "Tip") for side in "LR" for i in range(4)}
    required.update(f"{link}{side}" for link in ("Hand", "Thumb", "Foot") for side in "LR")
    if required - weighted:
        raise ValueError(f"{hero} missing influences: {required - weighted}")
    floor = min(v.co.z for obj in objects for v in obj.data.vertices)
    if abs(floor) > .001:
        raise ValueError(f"{hero} floor offset {floor}")
    print(f"{hero} premium={premium}: {len(objects)} patterns, {triangles} triangles, {len(weighted)} influences")


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Use a background process to avoid replacing the current Blender session.")
    for look in LOOKS:
        _check_look(*look)
