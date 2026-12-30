"""Create editable Nightward assets. Review pictures are taken after saving the rest pose."""
from __future__ import annotations

import argparse
from math import radians
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), *(str(HERE.parent / name) for name in ("Belfry", "Chambers"))]
import workshop
from workshop import atelier, expose_glow, lens, studio
from finish import wear
from guard import gate_desk
from quarters import desk_lantern, prison_cot
from repair import winch_bench
from terrace import rain_barrel, watch_horn
from threshold import latch_door

OBJECTS = (latch_door, prison_cot, desk_lantern, watch_horn, rain_barrel, gate_desk, winch_bench)
ROOT = HERE.parents[1]
workshop.OUT = ROOT / "ArtSource/Nightward"
workshop.REVIEW = ROOT / ".local/nightward"


def _joint(key):
    return atelier.PIVOTS[key][0]


def _show(name, size, focus, extent):
    studio.CHECKS = workshop.REVIEW
    studio.studio()
    scene = bpy.context.scene
    scene.cycles.samples = 6
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.location.z += focus.z - .717
            if extent < .75:
                ob.data.energy *= .73
    expose_glow()
    pitch = .272
    ratio = 1.136 if extent > 2 and focus.z < 1.04 else 1
    lens(name, size, focus, 1.105 * extent, .35, pitch, ratio)
    lens(name + "-back", size, focus, 1.095 * extent, -2.71, .209, ratio)
    if name == "WinchBench":
        _joint("Wheel").rotation_euler.y = radians(108)
        lens("Drive", size, (-.087, -.12, 1.146), 1.986, -.413, .366, 1.374)
    if name == "GateDesk":
        _joint("Hourglass").rotation_euler.x = radians(61)
        lens("Roster", size, (-.141, -.058, 1.066), 2.599, -.303, .657, 1.42)
    if name == "WatchHorn":
        _joint("Rope").scale.z = 1 + .18 / .445
        _joint("Pull").location.z -= .18
        lens("Pull", size, (0, -.105, .92), 2.346, -1.395, .17, 1.047)
    if name == "RainBarrel":
        _joint("Water").location.z += .284
        lens("Brim", size, (0, -.549, .539), 1.73, .395, .737, 1.103)
    if name == "PrisonCot":
        _joint("Sling").rotation_euler.x = radians(-6)
        lens("Calendar", size, (0, -.289, .821), 1.814, -.369, .344, 1.324)
    if name == "DeskLantern":
        _joint("Bail").rotation_euler.x = radians(31)
        for ob in _joint("Flame").children:
            ob.hide_render = True
        lens("Unlit", size, (0, -.035, .186), .521, -.659, .37)
    if name == "LatchDoor":
        for i in range(2, 7):
            for obj in _joint(f"Lamp{i}").children:
                obj.hide_render = True
        _joint("Knocker").rotation_euler.x = radians(-32)
        lens("TwoCalls", size, (0, -.371, 1.338), 2.736, .174, .149, 1.433)
        _joint("Knocker").rotation_euler.x = 0
        _joint("Latch").rotation_euler.y = radians(-85)
        _joint("Door").rotation_euler.z = radians(-90)
        lens("Released", size, (0, -.793, 1.333), 4.118, .634, .28, 1.087)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--size", type=int, default=666)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    keys = [f.__name__.title().replace("_", "") for f in OBJECTS]
    if set(args.names) - set(keys) or not 192 <= args.size <= 4096:
        parser.error(f"Choose one or more of {keys} and size 192 to 4096")
    workshop.OUT.mkdir(exist_ok=True, parents=True)
    for name, draw in zip(keys, OBJECTS, strict=True):
        if args.names and name not in args.names:
            continue
        atelier.reset()
        atelier.pivot("Frame", (0, 0, 0))
        draw()
        wear()
        focus, extent = workshop._save(name)
        if args.pictures:
            _show(name, args.size, focus, extent)


if __name__ == "__main__":
    main()
