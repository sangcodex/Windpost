"""Review saved sources with genuine working positions. Do not write the preview scene."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from counter import workshop
from fit import _board, _setup
from gallery import _fire, _place
from workshop import expose_glow, lens


def _studio() -> None:
    _setup()
    s = bpy.context.scene
    s.render.threads_mode = "FIXED"
    s.render.threads = 3
    s.cycles.device = "CPU"
    s.cycles.samples = 7
    for obj in s.objects:
        if obj.type == "MESH":
            obj.location.z = -0.002


def _counter(size: int) -> None:
    _studio()
    drawer = _place("HarbourRegister", 0, 0, family="Registry")
    lens("Register", size, (0, 0, 1.12), 3.976, 0.038, 0.068, 1.424)
    lens("Moulding", size, (0, 0, 1.22), 4.432, -2.406, 0.377, 1.254)
    for j in (1, 4, 5):
        drawer["Drawer" + str(j)].location.y -= 0.32
    drawer["Secret"].location.y -= 0.32
    lens("Register-open", size, (0, -0.1, 1.15), 4.118, 0.502, 0.471, 1.278)
    lens("Hidden", size, (0, -0.445, 1.923), 1.427, -0.216, 0.773, 1.442)
    lens("Counterclose", size, (-0.764, -0.378, 0.583), 1.652, -0.154, 0.321, 1.268)


def _plaque(n: int, x: float, y: float, z: float = 0, angle: float = 0, far: bool = False) -> None:
    key = "BerthSign_Far" if far else "BerthSign"
    arm = _place(key, x, y, angle, z, family="Registry")
    for k in range(1, 7):
        for child in arm["Badge" + str(k)].children_recursive:
            child.hide_render = k != n


def _signs(size: int) -> None:
    _studio()
    for j in range(6):
        _plaque(j + 1, (j % 3 - 1) * 1.337, (1 - j // 3) * 1.64, (1 - j // 3) * 2.47)
    expose_glow()
    lens("Signs", size, (0, 0, 2.45), 5.297, 0.034, 0.035, 0.91)
    lens("Badge", size, (0, 0, 1.569), 1.572, 0.406, 0.172, 1.254)


def _pier(size: int) -> None:
    _studio()
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.location.z = -4.01
        if obj.type == "LIGHT":
            obj.location.z -= 1.31
            obj.data.energy *= 2.32
            obj.data.size *= 1.83
    _place("LedgerPier", 0, 3, family="Registry")
    lens("Low-tide", size, (0, 0, -1.908), 8.036, 1.038, 0.217, 1.388)
    lens("Planks", size, (0, 0, -0.15), 7.436, 0.361, 1.109, 0.883)
    lens("Cleat", size, (1.089, -2.414, -0.217), 2.048, 0.678, 0.495, 1.137)
    _board((0, 0, -0.968), (120, 120, 0.235), "Paint_Marine_358D92")
    _plaque(6, -1.057, 1.781)
    _place("Aegis", 0.436, -1, -18, family="Hunters")
    expose_glow()
    lens("Pier", size, (0, 0, 0.674), 7.54, 0.932, 0.537, 1.291)


def _clerk(size: int) -> None:
    from review import walk

    _studio()
    _place("TollTaker", 0, 0, family="Registry")
    lens("Teller", size, (0, 0, 0.806), 1.758, -0.205, 0.09, 0.735)
    lens("Spectacles", size, (0, 0, 1.267), 0.882, 0.108, 0.15, 1.253)
    lens("Wallet", size, (0, 0.008, 0.793), 1.742, 2.563, 0.055, 0.768)
    walk()
    lens("Shift", size, (0, 0, 0.795), 1.803, 1.115, 0.18, 0.795)
    _studio()
    _place("TollTaker_Far", 0, 0, family="Registry")
    lens("Distant", size, (0, 0, 0.803), 1.759, -0.205, 0.09, 0.735)


def _pass(yaw: float = 9, far: bool = False):
    from nib import CLERK, GRIP, blender, writing
    from review import turn

    _studio()
    clerk = _place("TollTaker_Far" if far else "TollTaker", 0, -CLERK.z, family="Registry")
    desk = _place("ClerkDesk", 0, 0, family="Registry")
    pen = _place("Quill", 0, 0, family="Registry")
    root = pen["Frame"].parent
    root.parent = clerk["HandR"]
    root.location = blender(GRIP)
    for key, value in writing(yaw).items():
        turn(key, *value)
    expose_glow()
    bpy.context.view_layer.update()
    return desk


def _ledger(size: int) -> None:
    _studio()
    desk = _place("ClerkDesk", 0, 0, family="Registry")
    expose_glow()
    lens("Desk", size, (0, 0, 0.598), 2.342, -0.408, 0.396, 1.376)
    desk["Stamp"].location.z -= 0.055
    lens("Stamp", size, (0.484, -0.179, 0.938), 0.548, 0.577, 0.366, 1.19)
    lens("Wicket", size, (0, 0.104, 0.728), 2.057, 2.981, 0.866, 1.48)
    _pass()
    lens("Signature", size, (0, 0.255, 0.789), 2.536, 0.474, 0.198, 1.344)
    lens("Signing", size, (0, 0.323, 0.903), 1.02, 2.732, 1.062, 1.236)
    lens("Nib", size, (0.138, 0.296, 0.959), 0.551, 1.205, 0.425, 1.161)
    _pass(15, True)
    lens("CounterLOD", size, (0, 0.22, 0.816), 2.719, -0.894, 0.37, 1.321)


def _goods(size: int) -> None:
    for i, h in enumerate((0.428, 0.478, 0.525, 0.402, 0.554, 0.337), 1):
        _studio()
        _place("Freight" + str(i), 0, 0, family="Registry")
        lens(
            f"Cargo{i}",
            size,
            (0, 0, h),
            1.678 if i not in (3, 5) else 1.808,
            0.481 if i % 2 else -0.423,
            0.451 if i != 6 else 0.623,
            1.213,
        )
    _studio()
    for i in range(6):
        _place(
            "Freight" + str(i + 1),
            (i % 3 - 1) * 1.468,
            1.771 - 3.552 * (i // 3),
            174 if i % 2 else 214,
            family="Registry",
        )
    lens("Imports", size, (0, 0, 0.377), 4.82, 0.017, 0.458, 1.379)
    _studio()
    for i in range(6):
        _place(
            "Freight" + str(i + 1) + "_Far",
            (i % 3 - 1) * 1.468,
            1.571 - 3.191 * (i // 3),
            23 if i % 2 else -9,
            family="Registry",
        )
    lens("Imports-far", size, (0, 0, 0.455), 4.71, -0.017, 0.448, 1.39)


def _assemblies(size: int) -> None:
    _studio()
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            obj.location.z = -4.03
        if obj.type == "LIGHT":
            obj.data.energy *= 2.5
            obj.data.size *= 2.4
    _board((0, 0, -0.665), (120, 120, 0.219), "Paint_Marine_266E78")
    _board((0, 3.92, -0.684), (15, 2.512, 1.368), "Stone_Coast_756C64")
    for i in range(3):
        _board((0, 3 + i * 0.671, -0.088), (14.22, 0.663, 0.175), "Stone_Coast_79777C")
    _place("LedgerPier", 0, 2.664, family="Registry")
    _place("LanternYawl", 2.4, -0.669, z=-0.555, family="Seafolk")
    _place("Aegis", -0.062, -0.411, -157, family="Hunters")
    _place("Chixi", 0.816, -0.938, 44, family="Harborfolk")
    _plaque(6, 0.977, 1.484, 0.005)
    _place("Freight6", -0.9, 1.429, 180, 0.005, family="Registry")
    expose_glow()
    lens("Berthing", size, (0.794, -0.396, 0.511), 7.254, 0.696, 0.582, 1.356)
    lens("Signing-on", size, (0, 1, 0.867), 4.434, -2.956, 0.217, 1.301)
    _pass()
    _board((0, 2.55, 1.64), (9, 0.362, 3.284), "Stone_Nook_616170")
    shelf = _place("HarbourRegister", -0.73, 1.899, family="Registry")
    shelf["Secret"].location.y -= 0.32
    shelf["Drawer5"].location.y -= 0.264
    _place("Kestrel", -1.249, -1.356, 167, family="Hunters")
    _place("Solstice", 1.267, -1.191, -153, family="Hunters")
    _fire(-0.679, -0.214, 1.04, 5)
    lens("Office", size, (0, 0.511, 1.07), 4.51, 0.148, 0.305, 1.372)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    runs = (_counter, _signs, _pier, _clerk, _ledger, _goods, _assemblies)
    keys = [f.__name__[1:] for f in runs]
    parser.add_argument("studies", nargs="*")
    parser.add_argument("--size", type=int, default=648)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    if not 220 <= args.size <= 2048 or set(args.studies) - set(keys):
        parser.error(f"Choose from {keys} and a size from 220 to 2048")
    workshop.REVIEW.mkdir(exist_ok=True, parents=True)
    for name, shoot in zip(keys, runs, strict=True):
        if not args.studies or name in args.studies:
            shoot(args.size)
