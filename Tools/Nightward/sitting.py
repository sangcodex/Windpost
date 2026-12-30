"""Temporary scale studies with the project's existing guards. No scene is saved."""
from __future__ import annotations

from math import radians
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from store import expose_glow, lens, workshop
from fit import _board, _floor, _setup
from gallery import _fire, _place

STONE = "Stone_Inn_536879"
TRUSS = "Wood_Gate_653823"


def _place_item(name, x, y, z=0, angle=0):
    return _place(name, x, y, angle, z, family="Nightward")


def _night():
    workshop.REVIEW.mkdir(exist_ok=True, parents=True)
    _setup()
    scene = bpy.context.scene
    scene.world.color = (.093, .132, .209)
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.data.energy *= .677
    _floor()


def _walls():
    for s in (-1, 1):
        for i in range(7):
            _board((s * 2.559, 1.554, .214 + i * .434), (2.61, .46, .431), STONE)
        _board((s * 1.486, 1.284, 1.444), (.164, .162, 2.911), TRUSS)
        _board((s * 2.56, 1.288, .105), (2.607, .14, .21), TRUSS)
    _board((0, 1.512, 2.892), (7.716, .592, .281), TRUSS)
    _board((0, 3.965, 1.651), (7.716, .286, 3.302), "Stone_Hall_334E5C")


def _guard():
    _night()
    _walls()
    _place_item("GateDesk", 2.674, .719)["Hourglass"].rotation_euler.x = radians(24)
    _place_item("WinchBench", -2.542, .607)["Wheel"].rotation_euler.y = radians(-41)
    _place_item("DeskLantern", -3.296, .46, .804)
    _fire(-3.261, .358, .962, 7)
    _fire(1.944, .168, 1.484, 8)
    _fire(-.13, 2.048, 1.721, 14)
    door = _place_item("LatchDoor", 0, 1.553)
    for j in range(2, 7):
        for ob in door[f"Lamp{j}"].children:
            ob.hide_render = True
    door["Knocker"].rotation_euler.x = radians(-46)
    _place("Sentry", 1.321, -.415, -53, family="Harborfolk")
    _place("Rivet", -.983, -.477, 117, family="Hunters")
    expose_glow()
    lens("TwoBells", 782, (0, .511, 1.393), 8.458, -.153, .302, 1.835)


def _rain():
    _night()
    _board((0, 1.657, 1.758), (7.866, .496, 3.516), STONE)
    for x in (-2.72, -.671, 1.603, 2.498):
        _board((x, 1.229, 1.718), (.176, .389, 3.436), TRUSS)
    _board((0, 1.21, 2.526), (7.81, .529, .211), TRUSS)
    _place("CoastShutter", -1.685, 1.082, z=.487, family="Joinery")
    _place_item("RainBarrel", .239, 1.398)["Water"].location.z += .222
    _place_item("WatchHorn", -1.831, -.225, angle=19)
    _place("BellTender", -.632, -.358, -31, family="Keepers")
    _place("SeventhLight", 1.472, .257, family="Belfry")
    _fire(1.412, .108, .336, 9)
    expose_glow()
    lens("Call", 748, (-.598, .44, 1.286), 5.256, .227, .27, 1.495)


def _cell():
    _night()
    _board((0, 1.625, 1.569), (7.717, .477, 3.138), STONE)
    for i in range(6):
        for j in range(10):
            _board((.79 * (j - 4.5 + .467 * (i % 2)), 1.434, .235 + .468 * i),
                   (.784, .137, .461), STONE)
    for x in (-2.331, 1.344, 3.153):
        _board((x, 1.259, 1.571), (.233, .27, 3.142), TRUSS)
    _place_item("PrisonCot", -.493, 1.357)["Sling"].rotation_euler.x = radians(-4)
    _place_item("DeskLantern", -.818, -.144)
    _fire(-.81, -.109, .183, 9)
    _place("Reef", 1.571, -.229, -47, family="Hunters")
    expose_glow()
    lens("Silence", 737, (.036, .449, 1.039), 4.476, -.234, .359, 1.639)


def _carry():
    _night()
    _board((0, 1.535, 1.328), (7, .25, 2.656), STONE)
    _place_item("PrisonCot", -1.216, 1.395)
    hunter = _place("Rivet", 0, 0, family="Hunters")
    for key, angle in (("ArmR", -28), ("ElbowR", -6), ("HandR", 34)):
        hunter[key].rotation_euler.x = radians(angle)
    lamp = _place_item("DeskLantern", .22, -.2589, .2285, -90)
    for ob in lamp["Scrap"].children:
        ob.hide_render = True
    _fire(.22, -.337, .385, 4)
    expose_glow()
    lens("Carry", 688, (.132, -.117, .806), 1.941, .768, .119)


if __name__ == "__main__":
    _carry()
    if "--carry" not in sys.argv:
        _guard()
        _rain()
        _cell()
