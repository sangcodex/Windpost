"""Compose scale checks from saved models. Never save the temporary scene."""
from __future__ import annotations

from math import radians
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from workshop import REVIEW, atelier, expose_glow, lens, studio
from gallery import _fire, _place


def _piece(name, x, y, z=0):
    return _place(name, x, y, z=z, family="Belfry")


def _setup():
    atelier.reset()
    studio.CHECKS = REVIEW
    studio.studio()
    bpy.context.scene.cycles.samples = 8
    bpy.context.scene.world.color = (.153, .221, .271)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.location.z = -.215
        if obj.type == "LIGHT":
            obj.data.size *= 1.441
            obj.data.energy *= 1.417


def _board(center, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    node = bpy.context.object
    node.dimensions = size
    node.data.materials.append(atelier.material(mat))
    atelier.sync_preview([node])


def _floor():
    for j in range(14):
        hue = ("Wood_Oak_74472D", "Wood_Salt_785037", "Wood_Tea_613E34")[j % 3]
        _board((0, .443 * (j - 6.5), -.095), (7.718, .434, .19), hue)


def _navigators():
    _setup()
    _floor()
    _board((0, 1.969, 1.819), (7.718, .428, 3.638), "Stone_Nook_51606A")
    for x in (-1.362, 1.362):
        _board((x, 1.714, 1.838), (.219, .331, 3.676), "Wood_Truss_5A3627")
        _place("TideGlass", x * 1.678, 1.452, family="Joinery")
    _piece("HouseCrest", 0, 1.63, 1.57)
    chart = _piece("Seamap", .011, -.474)
    chart["Seventh"].location.z += .195
    chart["Needle"].rotation_euler.z = radians(59)
    _place("Solstice", -.681, .794, 34, family="Hunters")
    _place("Aegis", 2.057, -.926, -54, family="Hunters")
    _place("SailChest", -2.262, -.393, -5)
    _piece("SeventhLight", -1.892, -1.35)
    _fire(-1.892, -1.37, .291, 9)
    expose_glow()
    bpy.context.view_layer.update()
    lens("MapRoom", 696, (0, 0, 1.546), 7.419, -.106, .393, 1.524)


def _cargo():
    _setup()
    _floor()
    gate = _piece("CellGate", 1.39, .351)
    gate["Gate"].location.z += 2.41
    gate["Upper"].location.z += 1.2
    _place("Reef", 1.42, .018, -17, family="Hunters")
    _place("Rivet", -.506, -1.057, -30, family="Hunters")
    _piece("RepairShaft", -1.994, .348)
    _place("SeaSupper", -1.617, .218, z=.166)
    _piece("SeventhLight", -2.393, .34, .166)
    _fire(-2.393, .296, .452, 9)
    expose_glow()
    bpy.context.view_layer.update()
    lens("GateRoom", 681, (0, 0, 1.632), 7.844, -.209, .256, 1.594)


def _tower():
    _setup()
    _floor()
    _board((-1.493, 1.046, 1.746), (3.543, .435, 3.492), "Stone_Tower_677C82")
    time = _piece("TideClock", -1.493, .714, .352)
    for key, angle in (("Hour", -42), ("Minute", 47), ("Tide", -27)):
        time[key].rotation_euler.y = radians(angle)
    for s in (-1, 1):
        _board((1.884 + s * 1.328, .147, 1.584), (.251, .529, 3.168), "Wood_Truss_5A3627")
    _board((1.884, .147, 3.258), (3.1, .623, .287), "Wood_Truss_5A3627")
    bell = _piece("CrownBell", 1.884, .147, 3.117)
    bell["Yoke"].rotation_euler.x = radians(-11)
    bell["Clapper"].rotation_euler.x = radians(15)
    _place("Kestrel", .574, -.891, 19, family="Hunters")
    expose_glow()
    bpy.context.view_layer.update()
    lens("BellRoom", 672, (0, 0, 1.671), 7.827, .099, .127, 1.735)


if __name__ == "__main__":
    _navigators()
    _cargo()
    _tower()
