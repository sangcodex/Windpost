"""Read the authored files into proportion studies. Nothing is saved into the game."""
from __future__ import annotations

import argparse
from math import radians
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import REVIEWS, atelier, expose_glow, studio
from gallery import _fire, _place


def _fit(name, x, y, z=0):
    return _place(name, x, y, z=z, family="Joinery")


def _wall(x, y, z, dx, dy, dz, mat="Stone_Slate_615B64"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    obj = bpy.context.object
    obj.dimensions = (dx, dy, dz)
    obj.data.materials.append(atelier.material(mat))


def gate():
    leaves = _fit("GateArch", 0, .813)
    leaves["DoorL"].rotation_euler.z = radians(-102)
    leaves["DoorR"].rotation_euler.z = radians(102)
    _fit("TideGlass", -3.056, .813)
    blind = _fit("CoastShutter", 3.176, .813, .89)
    blind["ShutterL"].rotation_euler.z = radians(-155)
    blind["ShutterR"].rotation_euler.z = radians(134)
    for x, dx in ((-4.012, .172), (-2.093, .186), (2.173, .346), (4.13, .248)):
        _wall(x, .813, 1.55, dx, .32, 3.1)
    _wall(3.176, .813, .445, 1.66, .32, .89)
    _wall(3.176, .813, 2.925, 1.66, .32, .35)
    _wall(.117, .813, 3.128, 8.4, .408, .247)
    _place("Aegis", -.221, .259, 24, family="Hunters")
    _place("Kestrel", 1.971, -1.096, -34, family="Hunters")
    return .175, 1.49, 9.33, .203, 1.978


def hall():
    _wall(0, 1.851, 2.483, 8.68, .322, 4.966)
    _fit("GreatHearth", -1.94, 1.13)
    _fit("HouseColors", 1.747, 1.276, 1.259)
    _fit("HallCorona", 1.426, -.075, 4.821)
    _wall(1.426, -.075, 5.202, .034, .034, .803, "Metal_Iron_493B39")
    _place("StraitTable", 1.626, -.124)
    _place("LampChair", 3.163, -.131, -51)
    _place("LampChair", .286, -.91, 39)
    for i in range(3):
        _place("SeaSupper", .875 + i * .646, -.231, z=.839)
    _place("Reef", -.85, -.397, 35, family="Hunters")
    _fire(-1.94, .23, .947, 82)
    _fire(1.426, -.075, 3.051, 61)
    return .199, 2.313, 9.123, .21, 1.58


def lock():
    _wall(0, 1.143, 1.401, 6.86, .32, 2.802)
    gears = _fit("LockTrain", -1.746, .651, .78)
    gears["Gear"].rotation_euler.y = radians(31)
    gears["Pinion"].rotation_euler.y = radians(-62)
    gears["Pulley"].rotation_euler.y = radians(-62)
    dial = _fit("TideDial", .021, .698, 1.024)
    dial["Needle"].rotation_euler.y = radians(85)
    _fit("KeepSignal", -.11, -.245)
    _place("Rivet", 1.547, .041, -27, family="Hunters")
    _place("LockWindlass", -1.701, -.704, 11)
    _fire(-.11, -.245, .35, 11)
    return .302, 1.336, 6.119, .228, 1.552


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--height", type=int, default=760)
    parser.add_argument("--view", choices=("gate", "hall", "lock"))
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not 256 <= args.height <= 4096:
        parser.error("Choose a height from 256 to 4096 pixels")
    studio.CHECKS = REVIEWS
    for layout in (gate, hall, lock):
        if args.view and layout.__name__ != args.view:
            continue
        atelier.reset()
        studio.studio()
        bpy.context.scene.cycles.samples = 6
        bpy.context.scene.world.color = (.149, .202, .253)
        for light in bpy.data.lights:
            light.energy *= 1.203
        angle, h, width, tilt, ratio = layout()
        expose_glow()
        bpy.context.view_layer.update()
        studio.photograph("Stage-" + layout.__name__, angle, h, width, tilt, args.height, ratio)


if __name__ == "__main__":
    main()
