"""A combined counter-height study under warm light, kept out of all model files."""
from __future__ import annotations

from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sitting import _open, _place, cooking, prep, serve, studio, turn
sys.path.insert(0, str(HERE.parent / "Belfry"))
from fit import _board, _floor, expose_glow
from gallery import _fire


def _night() -> None:
    _open("Runner")
    scene = bpy.context.scene
    scene.cycles.samples = 9
    scene.world.color = (.092, .138, .237)
    for obj in scene.objects:
        if obj.type == "MESH" and not obj.parent:
            obj.location.z = -.22
        if obj.type == "LIGHT":
            obj.data.energy *= .846
    _floor()
    _board((0, 1.978, 1.62), (8, .147, 3.46), "Paint_Green_234451")
    _board((0, 1.87, 1.267), (8, .126, .117), "Wood_Bean_4B3121")
    _board((0, 1.884, 2.241), (8, .076, .083), "Wood_Bean_4B3121")
    serve()
    turn("Head", 0, -21, -4)
    cook = _place("Cook", -1.818, .627, family="Keepers")
    prep(-1.818, .627, cook["HandR"])
    for bone, (x, y, z) in cooking(.21).items():
        cook[bone].rotation_euler = (Matrix.Rotation(radians(-y), 3, "Z") @ Matrix.Rotation(radians(x), 3, "X")
                                     @ Matrix.Rotation(radians(z), 3, "Y")).to_euler()
    cook["Head"].rotation_euler.x = radians(11)
    ears = _place("BellTender", 1.016, -.219, -28, family="Keepers")
    ears["Head"].rotation_euler.x = radians(6)
    ears["Head"].rotation_euler.y = radians(-7)
    ears["ElbowL"].rotation_euler.x = radians(-34)
    ears["ArmL"].rotation_euler.x = radians(-12)
    ears["ElbowR"].rotation_euler.x = radians(-19)
    _place("WatchClock", 1.698, .766, -13)
    _place("PantryHutch", -.217, 1.354)
    _place("PilotStove", -1.952, 1.312)
    _place("SeaSupper", -1.287, -.121, z=.839)
    _place("BeaconLamp", -2.417, -.171, z=.839)
    _fire(-2.429, -.297, 1.247, 12)
    _fire(-1.314, 1.366, 1.738, 33)
    _fire(.283, .623, 1.724, 8)
    expose_glow()
    _fire(.658, -.735, 1.143, 4)
    studio.photograph("NightService", -.063, 1.132, 5.685, .249, 804, 1.854, (-.463, .122))


if __name__ == "__main__":
    _night()
