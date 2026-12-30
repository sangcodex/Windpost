"""Studio views for model review only. The cameras, lights and water never enter a blend."""
from __future__ import annotations

import argparse
import sys
from math import radians, sqrt
from pathlib import Path

import bpy
from mathutils import Euler, Vector

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT/"ArtSource/Seafolk"
OUTPUT = ROOT/".local/seafolk"
VIEWS = {"fore": (1, -.69, .53), "aft": (-1, .78, .74), "deck": (.22, -.25, 1.55),
         "beam": (.99, -.04, .11), "row": (.63, -.8, .8), "crew": (1, -.619, .643),
         "crewSide": (1, -.1, .26)}
BOATS = {"LanternYawl", "SevenTrader"}


def _aim(joint: bpy.types.Object, child: bpy.types.Object, target: Vector) -> None:
    basis = joint.matrix_world.copy()
    turn = (child.matrix_world.translation-basis.translation).rotation_difference(target-basis.translation)
    moved = turn.to_matrix().to_4x4() @ basis
    moved.translation = basis.translation
    joint.matrix_world = moved
    bpy.context.view_layer.update()


def _sit(actor: str, seat: str) -> None:
    """Temporarily append the existing hero rig at full scale for passenger clearance checks."""
    scene = bpy.context.scene
    with bpy.data.libraries.load(str(ROOT/f"ArtSource/Hunters/{actor}.blend"), link=False) as (old, new):
        new.objects = old.objects
    bones = {}
    for obj in new.objects:
        scene.collection.objects.link(obj)
        if obj.type == "EMPTY":
            bones[obj.name.split(".")[0].removeprefix("WP_")] = obj
    pilot = seat == "Seat"
    bones["Body"].location = scene.objects["WP_"+seat].location + Vector((0, -.055 if pilot else 0, .09))
    bones["Spine"].rotation_euler.x = radians(18 if pilot else -5)
    bones["Head"].rotation_euler.x = radians(-12 if pilot else 4)
    bones["Scarf"].rotation_euler.x = radians(5 if pilot else 9)
    if not pilot:
        bones["Scarf"].scale = Vector((1, .68, .85))
    bones["Scarf"].rotation_euler.z = radians(-23 if pilot else -44)
    for side, sign in [("L", -1), ("R", 1)]:
        for part, angle in [("Knee", 79), ("Leg", -84), ("Coat", -69), ("Foot", 3),
                            ("Arm", -9), ("Elbow", -18)]:
            bones[part+side].rotation_euler.x = radians(angle)
        bpy.context.view_layer.update()
        if not pilot:
            continue
        grip = scene.objects["WP_Grip"+("L" if sign > 0 else "R")]
        q = grip.matrix_world.translation
        arm, elbow, hand = [bones[name+side] for name in ("Arm", "Elbow", "Hand")]
        pivot = arm.matrix_world.translation
        a, b = elbow.location.length, hand.location.length
        target = q+Vector((0, .011, .073))
        axis = (target-pivot).normalized()
        length = min((target-pivot).length, a+b-.002)
        along = (a*a-b*b+length*length)/(2*length)
        pole = Vector((sign, .43, -.83))
        bend = (pole-axis*pole.dot(axis)).normalized()
        _aim(arm, elbow, pivot+axis*along+bend*sqrt(max(0, a*a-along*along)))
        _aim(elbow, hand, target)
        wrist = hand.matrix_world
        direction = (q-wrist.translation).normalized()
        rotation = Vector((0, 0, -1)).rotation_difference(direction).to_matrix().to_4x4()
        rotation.translation = wrist.translation
        hand.matrix_world = rotation
        bpy.context.view_layer.update()
        gap = (wrist.translation-target).length
        if gap > .01:
            raise ValueError(f"{side} grip is out of reach by {gap} metres")
        print("PILOT_WRIST", side, round(gap, 5))


def render(path: Path, view: str, width: int, samples: int) -> None:
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.render.resolution_x = width
    scene.render.resolution_y = round(width*.81)
    scene.render.resolution_percentage = 100
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Cloud light")
    ambient = scene.world.node_tree.nodes["Background"]
    ambient.inputs[0].default_value = (.675, .812, 1, 1)
    ambient.inputs[1].default_value = .79
    light = bpy.data.lights.new("Sun", "SUN")
    light.energy, light.angle, light.color = 5.6, .18, (1, .856, .67)
    sun = bpy.data.objects.new("Sun", light)
    sun.rotation_euler = Vector((-5, 3.9, -6)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    if view in {"row", "crew", "crewSide"}:
        for name, angle in [("WP_OarL", -90), ("WP_OarR", 90)]:
            obj = scene.objects[name]
            obj.rotation_euler = Euler((radians(-26), 0, radians(angle)), "XYZ")
    if view in {"crew", "crewSide"}:
        _sit("Reef", "Seat")
        _sit("Aegis", "Passenger")
    if view in {"fore", "deck"} and "WP_SternLight" in scene.objects:
        for obj in scene.objects["WP_SternLight"].children:
            obj.hide_render = True
    bpy.context.view_layer.update()
    data = bpy.data.cameras.new("Review")
    cam = bpy.data.objects.new("Review", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    data.type = "ORTHO"
    axis = Vector(VIEWS[view]).normalized()
    rotation = (-axis).to_track_quat("-Z", "Y")
    inv = rotation.inverted()
    pts = [inv @ (obj.matrix_world @ v.co) for obj in scene.objects if obj.type == "MESH"
           for v in obj.data.vertices]
    low = Vector(min(p[k] for p in pts) for k in range(3))
    high = Vector(max(p[k] for p in pts) for k in range(3))
    data.ortho_scale = 1.115*max(high.x-low.x, (high.y-low.y)/.81)
    cam.location = rotation @ ((low+high)/2)+axis*15
    cam.rotation_euler = rotation.to_euler()
    water = path.stem in BOATS or path.stem == "BellFloat"
    level = -.001 if not water or view != "beam" else -.65
    if path.stem == "ReedRod":
        level = -.43
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, level))
    surface = bpy.data.materials.new("Studio")
    shader = surface.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (.053, .281, .323, 1) if water else (.31, .418, .42, 1)
    shader.inputs["Roughness"].default_value = .21 if water else .69
    bpy.context.object.data.materials.append(surface)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(OUTPUT/f"{path.stem}-{view}.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--views", nargs="+", choices=VIEWS)
    parser.add_argument("--width", type=int, default=900)
    parser.add_argument("--samples", type=int, default=6)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name in args.names or sorted(p.stem for p in ART.glob("*.blend")):
        views = ["fore", "aft"]
        if name in BOATS:
            views.extend(["beam", "deck"])
        if name == "LanternYawl":
            views.append("row")
        for view in args.views or views:
            render(ART/(name+".blend"), view, args.width, args.samples)
