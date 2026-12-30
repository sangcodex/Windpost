"""Photograph the saved models and inspect a Pose.Person walk, blink and wave."""
from __future__ import annotations

import argparse
import sys
from math import radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent/"Characters")]
import studio
from roster import ROSTER, TRAY_LIFT, TRAY_REACH, TRAY_SIZE

studio.CHECKS = ROOT/".local/harborfolk"
VIEWS = ("front", "back", "face", "side", "stride", "wave", "reach", "proposal", "tray", "far")


def joint(name: str) -> bpy.types.Object:
    return bpy.data.objects["WP_"+name]


def sole_heights(view: str) -> list[float]:
    heights = []
    for side in ("L", "R"):
        boot = joint("Foot"+side)
        heights.append(min((obj.matrix_world @ v.co).z for obj in boot.children
                           if obj.type == "MESH" for v in obj.data.vertices))
    print(f"{view} left={heights[0]:.5f} right={heights[1]:.5f}", flush=True)
    return heights


def turn(name: str, x: float, y: float = 0, z: float = 0) -> None:
    # Unity Z, X, Y Euler order in the Blender basis used by Tools/bake.py.
    matrix = (Matrix.Rotation(radians(-y), 3, "Z") @ Matrix.Rotation(radians(x), 3, "X")
              @ Matrix.Rotation(radians(z), 3, "Y"))
    joint(name).rotation_euler = matrix.to_euler()


def walk() -> None:
    # Pose.Person, speed 1.5 m/s at maximum forward reach on the left.
    joint("Body").location += Vector((.024, 0, .008))
    turn("Body", 0, -6, 2.6)
    turn("Spine", 2, 13, -3)
    turn("Head", 0, -4)
    turn("Scarf", 18, -7)
    turn("Bag", 0, 6, 4)
    for side, thigh, sign in [("L", -30, 1), ("R", 20, -1)]:
        turn("Leg"+side, thigh)
        turn("Coat"+side, thigh*.82)
        turn("Foot"+side, -.56*thigh)
        turn("Arm"+side, sign*21, 0, sign*5)
        turn("Elbow"+side, -5)
    joint("Blink").scale.z = .055
    bpy.context.view_layer.update()


def reset_pose() -> None:
    for obj in bpy.context.scene.objects:
        if obj.name.startswith("WP_"):
            obj.rotation_euler = (0, 0, 0)
    joint("Body").location = Vector((0, 0, .58))
    joint("Blink").scale.z = 1


def reach(proposal: bool) -> None:
    # Sample the lowered interaction on the right, following Person's pet parameter.
    reset_pose()
    joint("Body").location.z -= .15 if proposal else .234
    turn("Body", 0, 7)
    turn("Spine", 34.5, 7, 4)
    turn("Head", 11, 0, -6)
    for side, thigh, knee in [("L", -57, 78), ("R", -33, 85.35 if proposal else 87)]:
        turn("Leg"+side, thigh)
        turn("Knee"+side, knee)
        turn("Coat"+side, thigh*.82)
        turn("Foot"+side, (-1 if proposal else -.56)*(thigh+knee))
    turn("ArmL", -9, 0, 2)
    turn("ElbowL", -28)
    turn("ArmR", -86, 0, 7)
    turn("ElbowR", -20)
    bpy.context.view_layer.update()
    assert joint("HandR").matrix_world.translation.y < -.38


def salute(sentry: bool) -> None:
    reset_pose()
    turn("Spine", 2)
    turn("ArmL", -50, 0, 65)
    turn("ElbowL", -43, 15, 54+sin(1)*17)
    turn("ArmR", -18 if sentry else 0, 0, -5)
    turn("ElbowR", -74 if sentry else -5)
    bpy.context.view_layer.update()
    if sentry:
        # Temporary 52 mm test shaft through the same grip used by HuntGrip.Palm.
        hand = joint("HandR").matrix_world
        grip = hand @ Vector((-.014, -.02, -.075))
        axis = hand.to_3x3() @ Vector((0, -1, 0))
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=.026,
                                            depth=1.87, location=grip+axis*.34)
        shaft = bpy.context.object
        shaft.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
        shaft.data.materials.append(bpy.data.materials.new("Grip witness"))
        shaft.data.materials[0].diffuse_color = (.21, .094, .049, 1.)


def tray(name: str) -> None:
    """Use a temporary witness board over upturned palms. Never save the prop."""
    reset_pose()
    for side, sign in [("L", -1), ("R", 1)]:
        turn("Arm"+side, -20)
        turn("Elbow"+side, -70)
        turn("Hand"+side, 0, -90*sign)
    bpy.context.view_layer.update()
    right = joint("HandR").matrix_world.translation
    left = joint("HandL").matrix_world.translation
    assert abs(right.z-left.z) < .0001
    center = (right+left)*.5+Vector((0, -TRAY_REACH, TRAY_LIFT))
    print(f"{name} tray center (Unity) = {(-center.x, center.z, -center.y)}", flush=True)
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    board = bpy.context.object
    width, height, depth = TRAY_SIZE
    board.dimensions = (width, depth, height)
    board.data.materials.append(bpy.data.materials.new("Service board"))
    board.data.materials[0].diffuse_color = (.225, .097, .049, 1.)
    studio.photograph(name+"-tray", -.77, .806, 1.206, .045, 640, ratio=.93)
    studio.photograph(name+"-tray-side", 1.57, .851, .76, -.08, 540, ratio=1., focus=(0, -.218))
    bpy.data.objects.remove(board, do_unlink=True)


def show(name: str, views: list[str], far: bool = False) -> None:
    src = ROOT/"ArtSource/Harborfolk"/(name+("_Far" if far else "")+".blend")
    bpy.ops.wm.open_mainfile(filepath=str(src), load_ui=False, use_scripts=False)
    studio.studio()
    sole_heights(src.stem+" rest")
    if far:
        studio.photograph(name+"-far", -.39, .83, 1.88, .15, 510, ratio=.72)
        if "tray" in views and name in ("Runner", "Galley"):
            tray(src.stem)
        return
    for view, angle in [("front", -.39), ("back", 2.83), ("side", 1.51)]:
        if view in views:
            studio.photograph(name+"-"+view, angle, .83, 1.88, .15, 716, ratio=.72)
    if "face" in views:
        studio.photograph(name+"-face", .15, 1.253, .92, .045, 640, ratio=.9)
    if "stride" in views:
        start = joint("HandR").matrix_world.translation.copy()
        walk()
        sole_heights(name+" stride")
        assert (joint("HandR").matrix_world.translation-start).length > .09
        studio.photograph(name+"-stride", .98, .84, 1.84, .105, 661, ratio=.75)
    for view in ("reach", "proposal"):
        if view in views:
            reach(view == "proposal")
            heights = sole_heights(name+" "+view)
            if view == "proposal":
                assert max(map(abs, heights)) < .002
            studio.photograph(name+"-"+view, 1.13, .68, 1.58, .201, 610, ratio=.87, focus=(0, -.142))
    if "tray" in views and name in ("Runner", "Galley"):
        tray(name)
    if "wave" in views:
        salute(name == "Sentry")
        sole_heights(name+" wave")
        assert joint("HandL").matrix_world.translation.z > 1
        assert joint("HandL").matrix_world.translation.x < -.3
        studio.photograph(name+"-wave", -.47, .97, 2.15, .13, 716, ratio=.8)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--names", choices=ROSTER, nargs="+", default=ROSTER)
    parser.add_argument("--views", choices=VIEWS, nargs="+", default=VIEWS)
    options = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    for who in options.names:
        if set(options.views)-{"far"}:
            show(who, options.views)
        if "far" in options.views:
            show(who, options.views, True)
