"""Reopen the saved Blender sources for visual review. Poses and fixtures stay in memory."""
from __future__ import annotations

import argparse
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d) for d in ("Harborfolk", "Hearth", "Characters")]
from gallery import _place
from duty import BLADE, BOARD, KNIFE, SERVICE, cooking
from review import joint, reset_pose, sole_heights, turn, walk
import studio

ROOT = HERE.parents[1]
studio.CHECKS = ROOT / ".local/keepers"
NAMES = ("Cook", "Runner", "BellTender")
ANGLES = (("front", -.36), ("back", 2.826), ("side", -1.387))


def _open(name: str) -> None:
    src = ROOT / "ArtSource/Keepers" / f"{name}.blend"
    bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
    studio.studio()
    if max(map(abs, sole_heights(name))) > .001:
        raise ValueError(f"Check soles on {name}")


def _inspect(name: str, views: list[str]) -> None:
    _open(name)
    for label, yaw in ANGLES:
        if label in views:
            studio.photograph(f"{name}-{label}", yaw, .835, 1.834, .096, 640, .666)
    if "face" in views:
        studio.photograph(f"{name}-face", -.278, 1.302, .856, .077, 618, 1.)
    if "stride" in views:
        walk()
        sole_heights(name + " stride")
        studio.photograph(f"{name}-stride", .87, .842, 1.864, .119, 600, .706)
        reset_pose()
    if "work" in views:
        _working(name)


def serve() -> Vector:
    for side, angle in (("L", 90), ("R", -90)):
        turn("Arm" + side, -20)
        turn("Elbow" + side, -70)
        turn("Hand" + side, 0, angle)
    bpy.context.view_layer.update()
    wrist = sum((joint("Hand" + s).matrix_world.translation for s in "LR"), Vector()) * .5
    p = wrist + Vector((-SERVICE[0], -SERVICE[2], SERVICE[1]))
    tray = _place("SupperTray", p.x, p.y, z=p.z, family="Chambers")
    bpy.context.view_layer.update()
    for side in "LR":
        x, y, z = tray["Dish" + side].matrix_world.translation
        _place("SeaSupper", x, y, z=z)
    return p


def _service(name: str) -> None:
    p = serve()
    studio.photograph(name + "-carry", -.663, .847, 1.916, .067, 618, .86)
    studio.photograph(name + "-cuffs", 1.036, .858, 1.28, -.102, 524, 1.24, (0, p.y))


def prep(x0: float, y0: float, right: bpy.types.Object) -> None:
    _place("StraitTable", x0, y0 - .871)
    plate = _place("CatchBoard", x0 - BOARD[0], y0 - BOARD[2], z=BOARD[1])
    knife = plate["Knife"]
    knife.parent = right
    knife.location = (-KNIFE[0], -KNIFE[2], KNIFE[1])
    x, y, z = BLADE
    knife.rotation_euler = (Matrix.Rotation(radians(-y), 3, "Z") @ Matrix.Rotation(radians(x), 3, "X")
                            @ Matrix.Rotation(radians(z), 3, "Y")).to_euler()


def _fillet(name: str) -> None:
    prep(0., 0., joint("HandR"))
    for lift in (0, 1):
        for bone, xyz in cooking(lift).items():
            turn(bone, *xyz)
        turn("Head", 12)
        bpy.context.view_layer.update()
        if lift:
            studio.photograph(name + "-raised", 1.126, .927, 1.653, .251, 552, 1.21, (0, -.222))
        else:
            studio.photograph(name + "-knife", -.546, .93, 1.202, .626, 562, 1.191, (0, -.421))


def _working(name: str) -> None:
    reset_pose()
    if name.startswith("Cook"):
        _fillet(name)
    if name.startswith("Runner"):
        _service(name)
    if name.startswith("BellTender"):
        turn("Head", 5, -26, 6)
        turn("Spine", -3, -5, 2)
        turn("ArmL", -12, 0, 8)
        turn("ElbowL", -41)
        turn("ArmR", -7, 0, -5)
        turn("ElbowR", -15)
        studio.photograph(name + "-listen", .27, 1.141, 1.25, .14, 650, .93)


if __name__ == "__main__":
    opts = argparse.ArgumentParser()
    opts.add_argument("--names", choices=NAMES, nargs="+", default=NAMES)
    views = ("front", "back", "side", "face", "stride", "work", "far")
    opts.add_argument("--views", choices=views, nargs="+", default=views)
    args = opts.parse_args(sys.argv[sys.argv.index("--") + 1:])
    for who in args.names:
        if set(args.views) - {"far"}:
            _inspect(who, args.views)
        if "far" in args.views:
            _open(who + "_Far")
            studio.photograph(who + "-far", -.36, .835, 1.834, .096, 432, .666)
            if "work" in args.views:
                _working(who + "_Far")
