"""Open saved art, test the local joint axes in the Unity basis and photograph it."""
from __future__ import annotations

import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent/"Characters")]
from animals import FISH, GULL, NAMES, Turn, fish_pose, gull_pose, seal_pose
import studio

studio.CHECKS = ROOT/".local/shoal"


def pose(turns: dict[str, Turn]) -> None:
    for ob in bpy.context.scene.objects:
        if ob.name.startswith("WP_"):
            ob.rotation_euler = (0, 0, 0)
    for key, (x, y, z) in turns.items():
        # Inverse mapping of the Unity Z-X-Y order through the baker's reflection.
        matrix = (Matrix.Rotation(radians(-y), 3, "Z") @ Matrix.Rotation(radians(x), 3, "X")
                  @ Matrix.Rotation(radians(z), 3, "Y"))
        bpy.data.objects["WP_"+key].rotation_euler = matrix.to_euler()
    bpy.context.view_layer.update()


def bounds(label: str) -> None:
    coords = [o.matrix_world @ v.co for o in bpy.context.scene.objects
              if o.type == "MESH" and o.parent for v in o.data.vertices]
    span = [(round(min(v[k] for v in coords), 4), round(max(v[k] for v in coords), 4)) for k in range(3)]
    print(label, "Blender bounds", span, flush=True)


def fish(name: str, size: float, far: bool) -> None:
    bpy.data.objects["Plane"].location.z = -size*.673
    if not far:
        studio.photograph(name+"-flank", 1.56, .019*size, 1.16*size, .014, 494, 1.728)
        pose(fish_pose(True))
        bpy.context.view_layer.update()
        hook = bpy.data.objects["WP_Hook"].matrix_world.translation
        assert hook.z > .47*size
        bpy.ops.mesh.primitive_cylinder_add(vertices=7, radius=.0021*size, depth=.38*size,
                                           location=hook+Vector((0, 0, .19*size)))
        line = bpy.context.object
        line.data.materials.append(bpy.data.materials.new("Hook witness"))
        line.data.materials[0].diffuse_color = (.24, .093, .047, 1)
        studio.photograph(name+"-hook", .839, 0, 1.21*size, .097, 642, .737)
        bpy.data.objects.remove(line, do_unlink=True)
    pose(fish_pose(False))
    bounds(name+" turn")
    studio.photograph(name+"-turn", .966, 0, 1.11*size, .602, 359 if far else 574, 1.33)


def bird(name: str, far: bool) -> None:
    pose(gull_pose(True))
    bounds(name+" rest")
    studio.photograph(name+"-perch", .79, .189, .861, .22, 352 if far else 627, 1.117, (0, .069))
    if not far:
        studio.photograph(name+"-fold", 2.18, .208, .901, .785, 578, 1.26, (0, .077))
    pose(gull_pose(False))
    bounds(name+" glide")
    bpy.data.objects["Plane"].location.z = -.48
    studio.photograph(name+"-glide", -.232, .21, 1.387, .67, 403 if far else 589, 1.51)
    if not far:
        studio.photograph(name+"-flight", .664, .213, 1.182, .035, 568, 1.57)
        studio.photograph(name+"-dorsal", .061, .208, 1.313, 1.354, 563, 1.48)


def mammal(name: str, far: bool) -> None:
    if not far:
        studio.photograph(name+"-front", -.52, .249, 1.15, .172, 671, 1.081)
        studio.photograph(name+"-back", 2.25, .224, 1.254, .417, 577, 1.26)
    pose(seal_pose(True))
    bounds(name+" look")
    studio.photograph(name+"-look", .594, .327, 1.113, .245, 411 if far else 675, 1.)
    if not far:
        studio.photograph(name+"-eyes", .66, .445, .66, .289, 651, 1., (.045, -.29))
    pose(seal_pose(False))
    bpy.data.objects["WP_Blink"].scale.z = .076
    bpy.context.view_layer.update()
    bounds(name+" nap")
    studio.photograph(name+"-nap", 1.228, .193, 1.203, .13, 395 if far else 527, 1.375)


def render(name: str, far: bool) -> None:
    key = name+("_Far" if far else "")
    path = ROOT/"ArtSource/Shoal"/(key+".blend")
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    studio.studio()
    for mat in bpy.data.materials:
        if mat.name.startswith("Glow_") and mat.node_tree:
            shader = next(node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
            shader.inputs["Emission Color"].default_value = mat.diffuse_color
            shader.inputs["Emission Strength"].default_value = .66
    if name in FISH:
        fish(key, FISH[name], far)
    elif name == GULL:
        bird(key, far)
    else:
        mammal(key, far)


if __name__ == "__main__":
    selected = sys.argv[sys.argv.index("--")+1:] or NAMES
    if set(selected)-set(NAMES):
        raise ValueError("Only saved Shoal models can be reviewed")
    for animal in selected:
        for low in (False, True):
            render(animal, low)
