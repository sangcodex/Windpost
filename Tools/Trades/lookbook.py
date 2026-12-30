"""Reopen authored actors, market props and their matched implements without saving scenes."""

from __future__ import annotations

import argparse
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix as M
from mathutils import Vector as V

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), *(str(HERE.parent / k) for k in ("Hearth", "Characters"))]
import studio
from gallery import _place
from posture import GRIP, device, greeting, site, worker

OUT = HERE.parents[1] / ".local/trades"


def room(scale: float = 1) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    studio.CHECKS = OUT
    studio.studio()
    sc = bpy.context.scene
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 3
    sc.cycles.device = "CPU"
    sc.cycles.samples = 7
    for obj in sc.objects:
        if obj.type == "LIGHT":
            obj.location *= scale
            obj.data.size *= scale
            obj.data.energy *= scale * scale


def resident(i: int, x=0.0, y=0.0, angle=0.0, far=False):
    return _place(f"Owner{i}" + ("_Far" if far else ""), x, y, angle, family="Trades")


def portraits(i: int, size: int) -> None:
    room()
    for j, yaw in enumerate((-13, 113, 204)):
        resident(i, (j - 1) * 0.879, angle=yaw)
    studio.photograph(f"Owner{i}", 0, 0.832, 2.763, 0.118, size, 1.51)
    studio.photograph(f"Face{i}", 0, 1.318, 0.808, 0.066, size, 0.984, (-0.879, 0))


def together(size: int, far=False) -> None:
    room(2.38)
    for i in range(1, 7):
        resident(i, (i - 3.5) * 0.804, 0, (i - 3.5) * 7, far)
    studio.photograph("CrewFar" if far else "Crew", 0, 0.819, 4.878, 0.102, size, 2.649)


def aim(rig, pose) -> None:
    for name, (x, y, z) in pose.items():
        basis = (
            M.Rotation(radians(-y), 3, "Z")
            @ M.Rotation(radians(x), 3, "X")
            @ M.Rotation(radians(z), 3, "Y")
        )
        rig[name].rotation_euler = basis.to_euler()


def blender_point(point) -> V:
    x, y, z = point
    return V((-x, -z, y))


def booth(i: int, q: float):
    stall = _place(f"Stall{i}", 0, 0, family="Ports")
    cargo = _place(f"Freight{i}", 0, 0, family="Registry")
    cargo["Frame"].parent.location = stall["Cargo"].location
    lift, turn = device(i, q)
    aim(stall, turn)
    stall["Device"].location.z += lift
    return stall


def call(i: int, size: int) -> None:
    room(1.76)
    stall = booth(i, 0.84)
    point = stall["Call"].location
    actor = resident(i, point.x, point.y)
    aim(actor, greeting(0.84))
    # Look from the customer side. A perspective camera accounts for the offset of the Call mark.
    scene = bpy.context.scene
    camera = scene.camera
    camera.data.type = "PERSP"
    camera.data.lens = 40
    camera.location = (0.31, -5.7, 2.43)
    camera.rotation_euler = (V((0, 0, 1.463)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.resolution_x = round(size * 1.161)
    scene.render.resolution_y = size
    scene.render.filepath = str(OUT / f"Welcome{i}.png")
    bpy.ops.render.render(write_still=True)


def working(i: int, size: int) -> None:
    room(1.43)
    q = (1, -1, 0, -1, 0, -1)[i - 1]
    booth(i, q)
    pt = blender_point(site(i))
    actor = resident(i, pt.x, pt.y)
    aim(actor, worker(i, q))
    tool = _place(f"Tool{i}", 0, 0, family="Trades")
    grip = tool["Frame"].parent
    grip.parent = actor["HandR"]
    grip.location = blender_point(GRIP)
    bpy.context.view_layer.update()
    c = grip.matrix_world.translation
    front = (1.416, 1.401, 1.647, 1.864, 1.514, 1.461)[i - 1]
    studio.photograph(f"Work{i}", front, 1.109, 1.83, 0.164, size, 1.246, (pt.x + 0.14, pt.y - 0.341))
    studio.photograph(f"Grip{i}", 1.927, c.z + 0.056, 0.762, 0.223, size, 1.437, (c.x, c.y - 0.042))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", nargs="+", type=int, choices=range(1, 7), default=range(1, 7))
    parser.add_argument("--size", type=int, default=534)
    parser.add_argument("views", nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if not 240 <= args.size <= 1200:
        parser.error("Choose an image height from 240 to 1200")
    studies = {"faces": portraits, "work": working, "call": call}
    if set(args.views) - set(studies) - {"group"}:
        parser.error("Unknown view")
    if not args.views or "group" in args.views:
        together(args.size)
        together(args.size, True)
    for key, capture in studies.items():
        if not args.views or key in args.views:
            for i in args.ids:
                capture(i, args.size)


if __name__ == "__main__":
    main()
