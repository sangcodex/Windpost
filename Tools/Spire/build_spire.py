"""Editable assets for a west gallery. Preview cameras are added only after saving."""
from __future__ import annotations

import argparse
from math import radians
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), *(str(HERE.parent / d) for d in ("Belfry", "Nightward", "Chambers"))]
import workshop
from workshop import atelier, expose_glow, lens, studio
from finish import wear
from stair import bell_stair
from glass import watch_glass
from peals import peal_drive

OBJECTS = (bell_stair, watch_glass, peal_drive)
ROOT = HERE.parents[1]
workshop.OUT = ROOT / "ArtSource/Spire"
workshop.REVIEW = ROOT / ".local/spire"


def _joint(key):
    return atelier.PIVOTS[key][0]


def _show(name, size, focus, extent):
    studio.CHECKS = workshop.REVIEW
    studio.studio()
    scene = bpy.context.scene
    scene.cycles.samples = 5
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 3
    for ob in scene.objects:
        if ob.type == "LIGHT":
            ob.location.z += focus.z - .634
            if name == "BellStair":
                ob.data.energy *= 1.714
                ob.data.size *= 1.77
    expose_glow()
    if name == "BellStair":
        lens(name, round(size * 1.6), focus, 10.271, -.718, .246, .553)
        lens("Entry", size, (.375, .241, 1.344), 4.277, -2.241, .384, 1.158)
        lens("Crown", size, (.0, -.145, 7.153), 4.561, -.463, .741, 1.041)
        lens("Rise", size, (.198, -.974, 4.37), 3.664, .449, .124, 1.317)
    else:
        lens(name, size, focus, 1.185 * extent, .691, .249, 1.048)
        lens(name + "-back", size, focus, 1.15 * extent, -2.546, .289, 1.048)
        if name == "PealDrive":
            _joint("Pinion").rotation_euler.y = radians(102)
            _joint("Drum").rotation_euler.y = radians(-51)
            lens("Rope", size, (0, -.186, 1.132), 1.74, -.573, .337, 1.301)
        if name == "WatchGlass":
            _joint("Yaw").rotation_euler.z = radians(-55)
            _joint("Pitch").rotation_euler.x = radians(-18)
            lens("Light", size, (-.133, -.184, 1.341), 1.971, -.191, .36, 1.301)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--size", type=int, default=683)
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
