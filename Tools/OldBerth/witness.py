"""Assemble saved assets and existing hunters for local scale and waterline studies."""
from __future__ import annotations

import argparse
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sculpt import STUDIES, atelier, studio, studio_tools
from gallery import _place
from weather import FLOOD


def _prop(name, x, y, angle=0, z=0):
    return _place(name, x, y, angle, z, family="OldBerth")


def _block(x, y, z, width, depth, height, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    obj = bpy.context.object
    obj.dimensions = (width, depth, height)
    obj.data.materials.append(atelier.material(color))
    atelier.sync_preview([obj])
    return obj


def _studio():
    atelier.reset()
    studio.studio()
    bpy.context.scene.cycles.samples = 7
    bpy.context.scene.world.color = (.107, .214, .289)
    for light in bpy.data.lights:
        light.energy *= 1.68
        light.size *= 1.36
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.location.z = -.259
    _block(0, 0, -.171, 14.28, 7.82, .169, "Stone_Bed_343E49")
    for i in range(11):
        for j in range(8):
            x = 1.278 * (i - 5)
            y = .955 * (j - 3.5)
            hue = ("Stone_Silt_546473", "Stone_Harbor_607486", "Stone_Quay_506173")[(i * j + 2*j) % 3]
            _block(x, y, -.047, 1.261, .941, .094, hue)


def _photo(key, angle, height, width, tilt, size, ratio):
    scene = bpy.context.scene
    ray = atelier.V((sin(angle) * cos(tilt), -cos(angle) * cos(tilt), sin(tilt)))
    scene.camera.location = atelier.Z * height + ray * 16
    scene.camera.rotation_euler = (-ray).to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.ortho_scale = width
    scene.render.resolution_x = round(size * ratio)
    scene.render.resolution_y = size
    scene.render.filepath = str(STUDIES / f"{key}.png")
    bpy.ops.render.render(write_still=True)


def _street(size):
    _studio()
    for side in (-1, 1):
        x = 5.079 * side
        bpy.ops.object.light_add(type="AREA", location=(x, -2.931, 4.131))
        light = bpy.context.object
        light.data.size = 3.74
        light.data.color = (.579, .803, 1)
        light.data.energy = 487
        light.rotation_euler = atelier.V((0, 2.618, -2.846)).to_track_quat("-Z", "Y").to_euler()
    _prop("SailLoft", -4.266, 1.501)
    _prop("PaperWorkshop", 0, 1.501)["Mobile"].rotation_euler.x = radians(-4)
    _prop("SaltCellar", 4.266, 1.501)
    _prop("QuayRuin", -4.326, -2.992)
    _prop("QuayRuin", 3.822, -3.119, 180)
    _prop("RationCradle", -6.079, -1.338)
    _prop("MealCart", -2.904, -1.394, -33)
    _prop("WreckAnchor", 5.937, -.719, -41)
    _prop("BerthTally", 1.754, -1.229, 11)
    watch = _place("Aegis", -.109, .886, -12, .08, family="Hunters")
    smith = _place("Rivet", -1.434, -1.193, 35, family="Hunters")
    studio_tools.expose_glow()
    bpy.context.view_layer.update()
    _photo("LowWater", .097, 1.055, 15.112, .313, size, 2.008)
    # This flat sight line is discarded with the preview. It never enters the source model.
    for actor in (watch, smith):
        for obj in actor.values():
            obj.hide_render = True
    body = _block(0, 0, FLOOD * .5, 14.23, 7.743, FLOOD, "Glass_HighWater_266477")
    glass = body.data.materials[0]
    shader = next(node for node in glass.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    shader.inputs["Transmission Weight"].default_value = .775
    shader.inputs["IOR"].default_value = 1.337
    shader.inputs["Roughness"].default_value = .129
    bpy.context.scene.cycles.transmission_bounces = 4
    _photo("HighWater", .097, 1.055, 15.112, .313, size, 2.008)


def _clues(size):
    _studio()
    _prop("NotchedJamb", -.299, .573)
    _prop("BerthTally", -2.479, .211, 19)
    _place("StraitTable", -.412, -.672)
    _prop("SeventhRegister", -.556, -.782, -12, .846)
    _place("Reef", .883, -1.493, -29, family="Hunters")
    _prop("RationCradle", 2.212, .125, -26)["Basket"].rotation_euler.y = radians(-6)
    studio_tools.expose_glow()
    bpy.context.view_layer.update()
    _photo("LastDelivery", .069, 1.087, 7.328, .39, size, 1.76)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--height", type=int, default=762)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not 256 <= args.height <= 4096:
        parser.error("Choose a render height between 256 and 4096")
    studio.CHECKS = STUDIES
    _street(args.height)
    _clues(args.height)


if __name__ == "__main__":
    main()
