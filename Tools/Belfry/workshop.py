"""Create single-purpose Blender sources, then review their working poses offline."""
from __future__ import annotations

import argparse
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), *(str(HERE.parent / d) for d in ("Joinery", "Characters", "Hearth"))]

import atelier
import studio
from build import expose_glow
from chart import seamap
from dial import tide_clock
from regalia import crown_bell, house_crest, seventh_light
from lifting import cell_gate, repair_shaft

SCULPTS = (seamap, cell_gate, crown_bell, tide_clock, repair_shaft, house_crest, seventh_light)
ROOT = HERE.parents[1]
OUT = ROOT / "ArtSource/Belfry"
REVIEW = ROOT / ".local/belfry"


def _save(name):
    atelier.finish(name, False)
    bounds = [tuple(fn(axis) for axis in zip(*(v for p in atelier.PARTS for v in p.verts)))
              for fn in (min, max)]
    lo, hi = map(Vector, bounds)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and obj.data.validate(verbose=True):
            raise ValueError(f"{obj.name} in {name} contains invalid geometry")
    width, depth, height = hi - lo
    focus = (lo + hi) / 2
    extent = max(width + .337 * depth, .275 * width + depth, height + .246 * depth)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active.region_3d
            view.view_distance = extent * 1.497
            view.view_location = focus
            view.view_rotation = Vector((-.542, 1, -.382)).to_track_quat("-Z", "Y")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"{name}.blend"), compress=True)
    return focus, extent


def lens(name, size, focus, width, yaw, pitch, ratio=1):
    scene = bpy.context.scene
    ray = Vector((sin(yaw) * cos(pitch), -cos(yaw) * cos(pitch), sin(pitch)))
    scene.camera.location = Vector(focus) + ray * 13
    scene.camera.rotation_euler = (-ray).to_track_quat("-Z", "Y").to_euler()
    scene.camera.data.ortho_scale = width
    scene.render.resolution_x = round(size * ratio)
    scene.render.resolution_y = size
    scene.render.filepath = str(REVIEW / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def show_lift(distance):
    def node(key):
        return atelier.PIVOTS[key][0]
    node("Platform").location.z -= distance
    node("Weight").location.z += distance
    node("Drum").rotation_euler.x = distance / .221
    node("Pinion").rotation_euler.x = -2 * distance / .221
    node("Ropes").scale.z = 1 + distance / 2.316
    node("ReturnRope").scale.z = 1 - distance / 5.4
    node("Brake").rotation_euler.x = radians(18)


def _review(name, size, focus, extent):
    studio.CHECKS = REVIEW
    studio.studio()
    scene = bpy.context.scene
    scene.cycles.samples = 6
    for obj in scene.objects:
        if obj.type == "MESH" and obj.parent is None and name in ("CrownBell", "RepairShaft"):
            obj.location.z = -5
            obj.hide_render = name == "CrownBell"
        if obj.type == "LIGHT":
            obj.location.z += focus.z - .729
            if name == "RepairShaft":
                obj.data.size *= 1.517
    if name == "CrownBell":
        bpy.ops.object.light_add(type='AREA', location=(-.5, -1.5, -4.4))
        fill = bpy.context.object
        fill.data.energy = 109
        fill.data.size = 2.2
        fill.data.color = (.94, .758, .63)
        fill.rotation_euler = (focus - fill.location).to_track_quat("-Z", "Y").to_euler()
    expose_glow()
    tilt = -.27 if name == "CrownBell" else .531 if name == "Seamap" else .219
    ratio = .619 if name == "RepairShaft" else 1
    lens(name, size, focus, 1.078 * extent, .288, tilt, ratio)
    lens(name + "-rear", size, focus, 1.093 * extent, -2.705, .324, ratio)
    pivot = lambda key: atelier.PIVOTS[key][0]
    if name == "RepairShaft":
        lens(name + "-drum", size, (0, -.119, 2.671), 3.766, -1.129, .385, 1.354)
        lens(name + "-deck", size, (0, .03, .278), 3.487, .53, .582, 1.338)
        show_lift(4)
        lens(name + "-below", size, (0, 0, -3.041), 3.949, -.461, .354, 1.163)
        lens(name + "-working", size, focus, 1.076 * extent, -.493, .079, .591)
    elif name == "CellGate":
        pivot("Gate").location.z += 2.41
        pivot("Upper").location.z += 1.20
        lens(name + "-open", size, (0, 0, 1.832), 4.452, -.534, .136)
    elif name == "CrownBell":
        pivot("Yoke").rotation_euler.x = radians(-13)
        pivot("Clapper").rotation_euler.x = radians(17)
        lens(name + "-ring", size, focus, extent * 1.11, -1.12, -.749)
    elif name == "TideClock":
        for key, angle in (("Hour", -51), ("Minute", 68), ("Tide", 99)):
            pivot(key).rotation_euler.y = radians(angle)
        lens(name + "-read", size, focus, extent, -.018, .026)
    elif name == "Seamap":
        pivot("Needle").rotation_euler.z = radians(-66)
        pivot("Seventh").location.z += .195
        lens(name + "-secret", size, (0, 0, .901), 3.159, .061, 1.323, 1.388)
    elif name == "SeventhLight":
        pivot("Flame").hide_render = True
        for obj in pivot("Flame").children:
            obj.hide_render = True
        lens(name + "-dark", size, focus, 1.117 * extent, -.643, .413)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--size", type=int, default=708)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    names = {f.__name__.title().replace("_", "") for f in SCULPTS}
    if set(args.names) - names or not 192 <= args.size <= 4096:
        parser.error(f"Choose from {sorted(names)} and a render size from 192 to 4096 pixels")
    OUT.mkdir(exist_ok=True, parents=True)
    for sculpt in SCULPTS:
        name = sculpt.__name__.title().replace("_", "")
        if args.names and name not in args.names:
            continue
        atelier.reset()
        atelier.pivot("Frame", (0, 0, 0))
        sculpt()
        focus, extent = _save(name)
        if args.pictures:
            _review(name, args.size, focus, extent)


if __name__ == "__main__":
    main()
