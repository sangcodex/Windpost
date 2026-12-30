"""Compose local scale checks without saving the room or modifying the figures."""
from __future__ import annotations

from math import cos, pi, radians, sin
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_spire import expose_glow, lens, workshop
from fit import _board, _floor, _setup
from gallery import _fire, _place

OAK = "Wood_WestHall_674932"
CHALK = "Stone_Tower_AAAAA0"
BLUE = "Paint_DeepWater_265163"


def _scene():
    workshop.REVIEW.mkdir(exist_ok=True, parents=True)
    _setup()
    scene = bpy.context.scene
    scene.cycles.samples = 5
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 3
    scene.world.color = (.166, .221, .252)
    _floor()


def _walk(hunter, t):
    a = pi * (1 + (t - .5) / 14)
    r = 1.11
    rig = _place(hunter, -r * sin(a), -r * cos(a), -a * 180 / pi - 90, 7.7 * t / 42, "Hunters")
    rig["Scarf"].rotation_euler.x = radians(18)
    rig["Head"].rotation_euler.x = radians(-6)
    rig["ArmL"].rotation_euler.x = radians(-14)
    rig["ArmR"].rotation_euler.x = radians(11)


def _landing():
    _scene()
    _board((.141, 1.98, 4.366), (6.811, .268, 9.314), "Stone_Course_596472")
    wall = [bpy.context.object]
    for x in (-2.72, 2.103):
        _board((x, 1.881, 4.524), (.137, .172, 9.122), OAK)
        wall.append(bpy.context.object)
    _board((-1.811, -1.113, 7.568), (3.621, 1.277, .264), OAK)
    _board((-1.811, -1.113, 7.703), (3.621, .717, .006), BLUE)
    for j in range(4):
        _board((-.651 - .853 * j, -.53, 8.176), (.087, .084, .955), OAK)
    _board((-1.811, -.53, 8.66), (3.619, .105, .074), BLUE)
    _place("BellStair", 0, 0, family="Spire")
    _place("Rivet", -.943, 1.133, 58, family="Hunters")
    _walk("Solstice", 5)
    _walk("Aegis", 41)
    _fire(.016, 1.004, 1.619, 14)
    _fire(.224, -.902, 8.54, 24)
    for ob in bpy.context.scene.objects:
        if ob.type == "LIGHT" and ob.data.type == "AREA":
            ob.location.z += 5
            ob.data.size *= 1.699
            ob.data.energy *= 1.267
    expose_glow()
    lens("Above", 569, (-.33, -.743, 8.051), 4.474, -.821, .327, 1.338)
    for ob in wall:
        ob.location.y *= -1
    for ob in bpy.context.scene.objects:
        if ob.type == "LIGHT" and ob.data.type == "AREA":
            ob.location.z -= 5
    lens("Hall", 569, (0, .621, 1.249), 4.716, -2.735, .289, 1.418)


def _lookout():
    _scene()
    for j in range(7):
        _board(((j - 3) * 1.021, 1.734, .596), (1.015, .338, 1.192), CHALK)
        _board(((j - 3) * 1.021, 1.734, 1.217), (1.008, .395, .104), BLUE)
    drive = _place("PealDrive", 1.632, .643, family="Spire")
    drive["Pinion"].rotation_euler.y = radians(98)
    drive["Drum"].rotation_euler.y = radians(-49)
    _place("BellTender", .521, -.238, 23, family="Keepers")
    scope = _place("WatchGlass", -1.438, .1, family="Spire")
    scope["Yaw"].rotation_euler.z = radians(-34)
    scope["Pitch"].rotation_euler.x = radians(-14)
    viewer = _place("Reef", -.901, .897, -34, family="Hunters")
    viewer["Head"].rotation_euler.x = radians(-5)
    for hand in ("R", "L"):
        viewer["Arm" + hand].rotation_euler.x = radians(-83)
        viewer["Elbow" + hand].rotation_euler.x = radians(-38)
        viewer["Hand" + hand].rotation_euler.x = radians(31)
    _fire(1.337, .159, 1.697, 7)
    expose_glow()
    lens("BetweenPeals", 586, (.047, .051, 1.084), 5.674, .176, .204, 1.792)


if __name__ == "__main__":
    _landing()
    _lookout()
