"""Open the authored landmarks and inspect scale, tidal clearance and moving fittings."""
from __future__ import annotations

import argparse
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from cays import ARCH, CAUSEWAY, CLAM, NAMES, SHIP, TIDE, TOP, TOWER

OUTPUT = ROOT/".local/cays"
POSITIONS = {TOWER: (.474, -1.207, TOP), SHIP: (.191, .121, TOP), ARCH: (.07, .158, CAUSEWAY)}
VIEWS = ("ebb", "flood", "map", "visit", "detail", "night", "side", "dry")


def visitor(name: str) -> None:
    with bpy.data.libraries.load(str(ROOT/"ArtSource/Hunters/Reef.blend"), link=False) as (src, new):
        new.objects = src.objects
    for obj in new.objects:
        bpy.context.scene.collection.objects.link(obj)
        if obj.name.startswith("WP_Body"):
            obj.location += Vector(POSITIONS[name])
            obj.rotation_euler.z = radians(154 if name != ARCH else 0)


def shot(name: str, far: bool, view: str, size: int, samples: int) -> None:
    key = name+("_Far" if far else "")
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/f"ArtSource/Cays/{key}.blend"), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.render.resolution_x = size
    scene.render.resolution_y = round(size*.879)
    scene.render.resolution_percentage = 100
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Cloud light")
    night = view == "night"
    ambient = scene.world.node_tree.nodes["Background"]
    ambient.inputs[0].default_value = (.225, .436, .819, 1) if night else (.675, .812, 1, 1)
    ambient.inputs[1].default_value = .23 if night else .794
    data = bpy.data.lights.new("Sun", "SUN")
    data.energy, data.angle = (.671 if night else 4.86), .19
    data.color = (.537, .667, 1) if night else (1, .876, .738)
    sun = bpy.data.objects.new("Sun", data)
    sun.rotation_euler = Vector((-4.8, 5.3, -6.3)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    for mat in bpy.data.materials:
        if mat.name.startswith("Glow_") and mat.node_tree:
            node = mat.node_tree.nodes["Principled BSDF"]
            node.inputs["Emission Color"].default_value = mat.diffuse_color
            node.inputs["Emission Strength"].default_value = 2.38 if night else .684
    if view == "visit" and name != CLAM:
        visitor(name)
    if name == TOWER and view in ("visit", "flood", "map"):
        scene.objects["WP_Cowl"].rotation_euler.z = radians(-59)
        scene.objects["WP_Vane"].rotation_euler.z = radians(-76)
    if name in (ARCH, CLAM) and view in ("ebb", "night", "detail", "visit"):
        scene.objects["WP_Lid"].rotation_euler.x = radians(-58)
    bpy.context.view_layer.update()
    camera = bpy.data.cameras.new("Review")
    cam = bpy.data.objects.new("Review", camera)
    scene.collection.objects.link(cam)
    scene.camera = cam
    camera.type = "ORTHO"
    target = (0, 0, 1.654 if name != ARCH else 1.13)
    direction = (.661, -1, .48)
    span = 9.96
    tide = -TIDE if view != "flood" else TIDE
    if view == "map":
        span, target, direction = 10.38, (0, 0, .344), (.036, -.059, 1.)
    if view == "dry":
        target, direction, span, tide = (0, 0, .731), (.763, .591, .274), 11.88, -3.31
    if view == "flood":
        direction = (-.307, -1, .119)
    if view == "side":
        direction = (.843, .626, .35)
    if view == "visit":
        span = 5.46
        target = (0, -.422, 1.479) if name != ARCH else (0, -.062, 1.141)
        direction = (-.431, -1, .469) if name != ARCH else (.226, -1, .133)
    if view == "night":
        direction = (.251, -.998, .307) if name != ARCH else (.459, 1, .477)
        target = (0, 0, 1.666) if name != ARCH else (0, .614, 1.241)
        span = 9.78 if name == TOWER else 8.66
    if view == "detail":
        if name == ARCH:
            target, direction, span = (0, 2.946, .661), (.296, -1, .566), 1.766
        if name == SHIP:
            target, direction, span = (0, 1.643, 1.207), (-.117, -1, .197), 2.953
        if name == TOWER:
            target, direction, span = (0, -.36, 1.242), (.355, -1, .363), 2.759
    if name == CLAM:
        target, direction, span, tide = (0, -.018, .292), (.537, -1., .648), 1.44, -.008
    camera.ortho_scale = span
    axis = Vector(direction).normalized()
    zoom = 1.55 if name == ARCH else 3.53
    cam.location = Vector(target)+axis*(zoom if view == "detail" else 60)
    cam.rotation_euler = (-axis).to_track_quat("-Z", "Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, tide))
    mat = bpy.data.materials.new("Review water")
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (.028, .224, .247, 1) if view != "dry" else (.27, .32, .34, 1)
    shader.inputs["Roughness"].default_value = .226 if view != "dry" else .76
    bpy.context.object.data.materials.append(mat)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(OUTPUT/f"{key}-{view}.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--views", nargs="+", choices=VIEWS)
    parser.add_argument("--width", type=int, default=864)
    parser.add_argument("--samples", type=int, default=5)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    OUTPUT.mkdir(exist_ok=True, parents=True)
    for landmark in args.names or NAMES:
        if landmark not in NAMES:
            raise ValueError(landmark)
        for low in (False, True):
            views = ("ebb", "flood") if low else VIEWS
            if landmark == CLAM:
                views = ("detail", "side")
            for angle in args.views or views:
                shot(landmark, low, angle, round(.62*args.width) if low else args.width, args.samples)
