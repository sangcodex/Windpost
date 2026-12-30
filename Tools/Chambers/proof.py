"""Load the saved pieces for visual checks against the actual resident rigs and equipment."""
from __future__ import annotations

from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_set import REVIEW, atelier, expose_glow, studio
from fit import _floor
from gallery import _fire, _place


def _scene():
    atelier.reset()
    studio.CHECKS = REVIEW
    studio.studio()
    scene = bpy.context.scene
    scene.cycles.samples = 7
    scene.world.color = (.20, .28, .29)
    for obj in scene.objects:
        if obj.type == "MESH":
            obj.location.z = -.216
        if obj.type == "LIGHT":
            obj.data.energy *= 1.14
    _floor()


def _furniture(name, x, y, angle=0, z=0):
    return _place(name, x, y, angle, z, "Chambers")


def _photo(name, yaw, height, width, tilt, ratio=1.68, focus=(0, 0)):
    expose_glow()
    bpy.context.view_layer.update()
    studio.photograph(name, yaw, height, width, tilt, 648, ratio, focus)


def _mount(rack, side, name, offset):
    bpy.context.view_layer.update()
    x, y, z = rack[side].matrix_world.translation
    _place(name, x, y, -90 if name == "Egret" else 0, z + offset, "Tidearms")


def _watch():
    _scene()
    for i, (left, right) in enumerate(((("Gauge", .199), ("Egret", .64854)),
                                       (("Undertow", .189), ("Ephemeris", .577)),
                                       (("Keel", .393), ("Breaker", .435)))):
        rack = _furniture("MusterRack", 2.142 * (i - 1), .018)
        _mount(rack, "Left", *left)
        _mount(rack, "Right", *right)
    _photo("AllSix", -.099, 1.164, 7.14, .146, 2.075)


def _smith():
    _scene()
    rack = _furniture("MusterRack", -1.484, .528)
    _mount(rack, "Left", "Gauge", .199)
    _mount(rack, "Right", "Keel", .393)
    _furniture("Grindstone", 1.235, -.327)
    actor = _place("Smith", -.26, -.608, 19, family="Harborfolk")
    arm, elbow, hand = [actor[part + "R"] for part in ("Arm", "Elbow", "Hand")]
    arm.rotation_euler.x = radians(-43)
    elbow.rotation_euler.x = radians(-41)
    hand.rotation_euler.x = radians(62)
    bpy.context.view_layer.update()
    p = hand.matrix_world @ Vector((-.014, -.02, -.075))
    hammer = _furniture("RivetHammer", p.x, p.y, z=p.z)
    root = hammer["Frame"].parent
    root.rotation_euler = hand.matrix_world.to_euler()
    bpy.context.view_layer.update()
    print("SMITH grip", list(p), "face", list(hammer["Strike"].matrix_world.translation), flush=True)
    _photo("GrindingRoom", -.29, .977, 5.94, .341)
    _photo("HammerFit", 1.097, .988, 1.62, .236, 1.073, (p.x, p.y))


def _galley():
    _scene()
    _furniture("CooperStand", -1.356, .479)
    _place("PilotStove", 1.528, .518, -16)
    _fire(1.445, .093, .464, 16)
    actor = _place("Galley", .184, -.337, family="Harborfolk")
    for side, sign in (("L", -1), ("R", 1)):
        actor["Arm" + side].rotation_euler.x = radians(-20)
        actor["Elbow" + side].rotation_euler.x = radians(-70)
        actor["Hand" + side].rotation_euler.z = radians(90 * sign)
    bpy.context.view_layer.update()
    wrist = sum((actor["Hand" + s].matrix_world.translation for s in "LR"), Vector()) / 2
    center = wrist + Vector((0, -.161, .0325))
    tray = _furniture("SupperTray", center.x, center.y, z=center.z)
    bpy.context.view_layer.update()
    for s in "LR":
        dish = tray["Dish" + s].matrix_world.translation
        _place("SeaSupper", dish.x, dish.y, 0, dish.z)
    print("GALLEY grip", list(wrist), "tray", list(center), flush=True)
    _photo("Rations", .172, .893, 5.592, .317)
    _photo("TrayFit", -1.092, .865, 1.382, -.053, 1.147, (.184, center.y))


def _keepers():
    _scene()
    _furniture("KeeperDesk", -1.689, .176)["Secret"].location.y -= .336
    _place("MengYan", -.449, -.334, -37, family="Harborfolk")
    _place("Chixi", .423, -.179, 31, family="Harborfolk")
    cabinet = _furniture("FerryMirror", 1.673, .167)
    cabinet["Lid"].rotation_euler.x = radians(-103)
    cabinet["Mirror"].rotation_euler.x = radians(-8)
    _fire(2.293, -.043, .989, 7)
    _photo("NightWatch", -.049, .899, 5.947, .303, 1.892)


if __name__ == "__main__":
    _watch()
    _smith()
    _galley()
    _keepers()
