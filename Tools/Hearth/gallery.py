"""Compose read-only studies from the saved source assets alongside a Rune Hunter."""
from __future__ import annotations

import argparse
from math import radians
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "Characters"))

import atelier
import studio

ROOT = HERE.parents[1]
PROJECT = ROOT / "ArtSource"


def _place(name, x, y, angle=0, z=0, family="Hearth"):
    src = PROJECT / family / f"{name}.blend"
    with bpy.data.libraries.load(str(src), link=False) as (source, destination):
        destination.objects = source.objects
    objects = destination.objects
    root = bpy.data.objects.new("Study " + name, None)
    scene = bpy.context.scene
    scene.collection.objects.link(root)
    for obj in objects:
        if obj.type not in ("MESH", "EMPTY"):
            raise ValueError(f"Studio geometry in {src.name}")
        scene.collection.objects.link(obj)
        if obj.parent is None:
            obj.parent = root
    root.location = (x, y, z)
    root.rotation_euler.z = radians(angle)
    return {obj.name.split(".")[0].removeprefix("WP_"): obj for obj in objects}


def _fire(x, y, z, power):
    bpy.ops.object.light_add(type="POINT", location=(x, y, z))
    bulb = bpy.context.object.data
    bulb.color = (1, .37, .105)
    bulb.energy = power
    bulb.shadow_soft_size = .12


def _quarters():
    _place("TidemarkBed", -.866, .022)
    _place("CabinSettle", 1.798, 1.025, -24)
    _place("WatchClock", .282, 1.151)
    _place("PortWardrobe", -2.383, .874, 16)
    _place("SailChest", -2.093, -1.58, 18)["Lid"].rotation_euler.x = radians(-41)
    _place("BeaconLamp", .92, -.834)
    _fire(.916, -.946, .287, 8)
    _place("Kestrel", 1.776, -.651, -26, family="Hunters")


def _galley():
    _place("PilotStove", -1.819, 1.028, 19)
    _place("PantryHutch", -.001, 1.101)
    _place("StraitTable", .322, -.651)
    _place("LampChair", 1.965, -.304, -52)
    _place("LampChair", -.977, -1.416, 51)
    _place("CatchBoard", .152, -.749, z=.839)
    for i in range(2):
        _place("SeaSupper", .725 + i * .059, -.407 - i * .406, z=.839)
    _place("BeaconLamp", -.253, -.368, z=.839)
    _fire(-.253, -.39, 1.061, 7)
    _fire(-1.567, .322, .303, 13)
    _place("Reef", -2.295, -.477, 24, family="Hunters")


def _library():
    _place("RegistryShelf", -1.671, .88, 16)
    _place("ChartEasel", .44, .97, -7)
    _place("TideGlobe", 2.103, .185)
    _place("ReceiptDesk", -.112, -.695)
    _place("LampChair", -1.452, -.786, 50)
    _place("BeaconLamp", -2.047, -.485)
    _fire(-2.028, -.593, .31, 9)
    _place("Solstice", 1.147, -.792, -21, family="Hunters")


def _workshop():
    _place("HarborBell", -.11, 1.173)
    _place("WatchArmor", 1.678, .718, -22)
    _place("LockWindlass", 1.219, -.856, -19)
    _place("KilnBench", -2.103, .242, 19)
    _place("BeaconLamp", -.843, -.82)
    _fire(-.833, -.917, .321, 8)
    _place("Rivet", -.212, -.54, -19, family="Hunters")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--height", type=int, default=900)
    parser.add_argument("--view", choices=("quarters", "galley", "library", "workshop"))
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not 256 <= args.height <= 4096:
        parser.error("Choose a height from 256 to 4096 pixels")
    studio.CHECKS = ROOT / ".local/hearth"
    for layout in (_quarters, _galley, _library, _workshop):
        if args.view and layout.__name__ != "_" + args.view:
            continue
        atelier.reset()
        studio.studio()
        scene = bpy.context.scene
        scene.cycles.samples = 6
        scene.world.color = (.15, .218, .277)
        for light in bpy.data.lights:
            light.energy *= 1.21
        layout()
        bpy.context.view_layer.update()
        studio.photograph("Room" + layout.__name__, .267, .913, 6.785, .405,
                          args.height, 1.57, focus=(-.173, -.012))


if __name__ == "__main__":
    main()
