"""Model-space review of the saved assets. No review scene is published."""

from __future__ import annotations

import argparse
import sys
from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix
from mathutils import Vector as V

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
# Loading harbor adds the existing Blender workshop to the import path.
import harbor

REVIEW = harbor.REVIEW

from fit import _setup
from fitments import OCCUPATIONS
from gallery import _fire, _place
from workshop import expose_glow, lens


def stage(scale: float = 1, room: bool = False) -> None:
    _setup()
    s = bpy.context.scene
    s.render.threads_mode = "FIXED"
    s.render.threads = 3
    s.cycles.device = "CPU"
    s.cycles.samples = 7
    for obj in s.objects:
        if obj.type == "MESH":
            obj.location.z = -0.035 if room else -0.002
        if obj.type == "LIGHT":
            obj.location *= scale
            obj.data.energy *= scale * scale * 0.851
            obj.data.size *= scale * 0.807


def place(name: str, *args, **kw):
    return _place(name, *args, **kw, family="Ports")


def look(name: str, size: int, pos, focus, mm: float, ratio: float) -> None:
    sc = bpy.context.scene
    sc.camera.location = pos
    sc.camera.rotation_euler = (V(focus) - V(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.camera.data.type = "PERSP"
    sc.camera.data.lens = mm
    sc.camera.data.clip_start = 0.027
    sc.render.resolution_x = round(size * ratio)
    sc.render.resolution_y = size
    sc.render.filepath = str(REVIEW / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    sc.camera.data.type = "ORTHO"


def _toggle(root, hidden: bool) -> None:
    for c in root.children_recursive:
        if c.type == "MESH":
            c.hide_render = hidden
    root.hide_render = hidden


def _populated() -> None:
    from nib import CLERK, GRIP, blender, writing

    clerk = _place("TollTaker", -0.993, 1.214 - CLERK.z, family="Registry")
    _place("ClerkDesk", -0.993, 1.214, family="Registry")
    pen = _place("Quill", 0, 0, family="Registry")
    root = pen["Frame"].parent
    root.parent = clerk["HandR"]
    root.location = blender(GRIP)
    for key, (x, y, z) in writing().items():
        r = (
            Matrix.Rotation(radians(-y), 3, "Z")
            @ Matrix.Rotation(radians(x), 3, "X")
            @ Matrix.Rotation(radians(z), 3, "Y")
        )
        clerk[key].rotation_euler = r.to_euler()
    shelf = _place("HarbourRegister", 0, 3.659, family="Registry")
    shelf["Drawer3"].location.y -= 0.32
    _place("Sentry", 2.502, -2.918, -52, family="Harborfolk")
    _place("RegistryShelf", -4.145, 2.761, 90)
    _place("CabinSettle", 4.198, 1.876, -90)
    _place("SailChest", 4.091, -0.115, -90)
    _place("Kestrel", 0.738, 0.497, -155, family="Hunters")
    _place("Solstice", -1.304, 0.161, 167, family="Hunters")
    _fire(-1.675, 1.099, 1.039, 7)


def _through(arm, angle: float) -> None:
    arm["DoorL"].rotation_euler.z = radians(-angle)
    arm["DoorR"].rotation_euler.z = radians(angle)


def _hall(size: int) -> None:
    stage(3.779, True)
    arm = place("HarbourHall", 0, 0)
    expose_glow()
    lens("HarbourHall", size, (0, 0, 3.026), 16.911, 0.719, 0.421, 1.424)
    lens("Weather", size, (0, 0.14, 3.114), 17.015, -2.263, 0.31, 1.45)
    lens("Entry", size, (0, -4.545, 2.09), 5.882, -0.134, 0.083, 1.247)
    lens("Tern", size, (0, -2.418, 6.855), 2.539, 0.751, 0.141, 1.432)
    lens("Sill", size, (-3.36, -4.637, 1.807), 4.118, 0.27, 0.14, 1.145)
    _through(arm, 98)
    _populated()
    _fire(0, 1.06, 3.705, 389)
    _fire(0, -1.917, 3.724, 243)
    _fire(2.744, 0.426, 2.508, 189)
    bpy.context.object.data.color = (0.43, 0.759, 1)
    bpy.context.object.data.shadow_soft_size = 1.148
    _fire(-1.339, -2.923, 2.834, 124)
    bpy.context.object.data.color = (0.711, 0.898, 1)
    bpy.context.object.data.shadow_soft_size = 1.769
    expose_glow()
    look("Landfall", size, (1.849, -10.556, 2.409), (-0.103, -3.308, 1.958), 23, 1.594)
    look("Office", size, (0.245, -3.822, 1.451), (-0.116, 2.263, 1.868), 19, 1.584)
    look("Returning", size, (-1.823, 3.006, 1.872), (0.5, -1.949, 1.939), 19, 1.58)
    _toggle(arm["Roof"], True)
    _toggle(arm["Front"], True)
    lens("Gallery", size, (0, 0.061, 1.893), 15.553, 0.217, 0.71, 1.304)
    lens("Plan", size, (0, 0, 0.615), 12.115, 0, 1.57, 1.074)
    stage(3.779, True)
    far = place("HarbourHall_Far", 0, 0)
    _through(far, 64)
    expose_glow()
    lens("HarbourHall-far", size, (0, 0, 3.026), 16.911, 0.719, 0.421, 1.424)


def _animate(arm, index: int, t: float) -> None:
    d = arm["Device"]
    if index == 1:
        d.rotation_euler.x = radians(-72 * t)
    elif index == 2:
        d.rotation_euler.z = radians(-193 * t)
    elif index == 3:
        d.location.z += 0.128 * t
    elif index == 4:
        d.rotation_euler.y = radians(207 * t)
    elif index == 5:
        d.rotation_euler.y = radians(-14 * t)
        arm["Clapper"].rotation_euler.y = radians(18 * t)
    else:
        d.rotation_euler.y = radians(-10 * t)
        for n in ("PanL", "PanR"):
            arm[n].rotation_euler.y = radians(10 * t)


def booth(index: int, x: float, y: float, angle=0, t=0.967, far=False):
    suffix = "_Far" if far else ""
    arm = place(f"Stall{index}" + suffix, x, y, angle)
    _animate(arm, index, t)
    booth = arm["Frame"].parent

    def attach(item, key):
        item.parent = booth
        item.location = arm[key].location

    cargo = _place(f"Freight{index}" + suffix, 0, 0, family="Registry")
    attach(cargo["Frame"].parent, "Cargo")
    kind, model = OCCUPATIONS[index - 1]
    person = _place(model + suffix, 0, 0, family=kind)
    attach(person["Body"].parent, "Call")
    person["Head"].rotation_euler.x = radians(12)
    person["Head"].rotation_euler.z = radians(-15 if index in (1, 3) else 11)
    return arm


def _stalls(size: int) -> None:
    for i in range(1, 7):
        stage(1.438)
        booth(i, 0, 0)
        expose_glow()
        _fire(-0.121, -1.019, 2.211, 24)
        bpy.context.object.data.color = (1, 0.601, 0.382)
        bpy.context.object.data.shadow_soft_size = 0.529
        lens(f"Stall{i}", size, (0, 0, 1.525), 5.753, -0.2 if i % 2 else 0.287, 0.248, 1.276)
        lens(f"Workshop{i}", size, (0.523, -0.432, 1.187), 2.391, 0.292, 0.21, 1.619)
        if i in (1, 3, 4, 6):
            lens(f"Reverse{i}", size, (0, 0, 1.528), 5.921, 2.564, 0.285, 1.227)


def _streets(size: int) -> None:
    for k in range(2):
        stage(3.321)
        for j in range(3):
            booth(k * 3 + j + 1, (j - 1) * 4.556, 0, 0, 0.659, far=True)
        expose_glow()
        lens(f"Stalls{k + 1}-far", size, (0, 0, 1.515), 14.805, -0.176, 0.41, 2.585)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    runs = (_hall, _stalls, _streets)
    keys = [f.__name__[1:] for f in runs]
    parser.add_argument("studies", nargs="*")
    parser.add_argument("--size", type=int, default=576)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if not 216 <= args.size <= 1536 or set(args.studies) - set(keys):
        parser.error(f"Choose from {keys} and a size from 216 to 1536")
    REVIEW.mkdir(exist_ok=True, parents=True)
    for name, run in zip(keys, runs, strict=True):
        if not args.studies or name in args.studies:
            run(args.size)
