"""Blender source generation for both faces of the harbour walls."""
from __future__ import annotations

import argparse
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent / "Characters"), str(HERE.parent / "Hearth")]

import atelier
import studio
from ceremony import great_hearth, hall_corona, house_colors
from mechanism import keep_signal, lock_train, tide_dial
from openings import coast_shutter, gate_arch, tide_glass

SCULPTS = (gate_arch, coast_shutter, tide_glass, hall_corona, great_hearth, house_colors,
           tide_dial, lock_train, keep_signal)
OUTPUT = HERE.parents[1] / "ArtSource" / "Joinery"
REVIEWS = HERE.parents[1] / ".local" / "joinery"
ANGLES = {
    "DoorL": (2, -102), "DoorR": (2, 102),
    "ShutterL": (2, -155), "ShutterR": (2, 155),
    "FlagL": (0, -8), "FlagR": (0, -5), "Needle": (1, 78),
    "Gear": (1, 25), "Pinion": (1, -50), "Pulley": (1, -50),
}


def save(name: str) -> tuple[float, float]:
    limits = [(min(d), max(d)) for d in zip(*(v for p in atelier.PARTS for v in p.verts))]
    shift = Vector([(lo + hi) * .5 if i < 2 else hi if name == "HallCorona" else lo
                    for i, (lo, hi) in enumerate(limits)])
    for part in atelier.PARTS:
        part.verts = [Vector(v) - shift for v in part.verts]
    for key, (obj, origin) in atelier.PIVOTS.items():
        if key == "Frame":
            continue
        if obj.parent == atelier.PIVOTS["Frame"][0]:
            obj.location -= shift
        atelier.PIVOTS[key] = (obj, origin - shift)
    atelier.finish(name, False)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and obj.data.validate(verbose=True):
            raise ValueError(f"Inspect {obj.name} in {name} for invalid geometry")
    w, d, h = [hi - lo for lo, hi in limits]
    focus = h * (-.5 if name == "HallCorona" else .5)
    extent = max(w + .41 * d, .41 * w + d, h + .31 * d) * 1.058
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active.region_3d
            view.view_distance = extent * 1.3
            view.view_location = (0, 0, focus)
            view.view_rotation = Vector((-.436, 1, -.24)).to_track_quat("-Z", "Y")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / f"{name}.blend"), compress=True)
    return extent, focus


def expose_glow():
    for mat in bpy.data.materials:
        if mat.name.startswith("Glow_"):
            bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Emission Color"].default_value = mat.diffuse_color
            bsdf.inputs["Emission Strength"].default_value = 2.4


def study(name: str, size: int, extent: float, focus: float):
    studio.studio()
    hanging = name == "HallCorona"
    if hanging:
        for obj in bpy.context.scene.objects:
            if not obj.parent and obj.type == 'MESH':
                obj.location.z = -5
            if obj.type == "LIGHT":
                obj.location.z -= 1.45
    expose_glow()
    studio.photograph(name, .32, focus, extent, -.423 if hanging else .238, size=size, ratio=1)
    studio.photograph(name + "-back", -2.794, focus, extent, .473 if hanging else .094, size=size, ratio=1)
    moved = False
    for key, (obj, _) in atelier.PIVOTS.items():
        if key in ANGLES:
            axis, value = ANGLES[key]
            obj.rotation_euler[axis] = radians(value)
            moved = True
        if key == "Shade":
            obj.location.z += .165
            moved = True
    if moved:
        scale = 1.81 if name == "CoastShutter" else 1.12
        studio.photograph(name + "-working", -.493, focus, extent * scale, .397, size=size, ratio=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--size", type=int, default=690)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    names = {sculpt.__name__.title().replace("_", "") for sculpt in SCULPTS}
    if set(args.names).difference(names):
        parser.error(f"Available fittings {sorted(names)}")
    if not 128 <= args.size <= 4096:
        parser.error("Use 128 to 4096 pixels for previews")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    studio.CHECKS = REVIEWS
    for sculpt in SCULPTS:
        name = sculpt.__name__.title().replace("_", "")
        if args.names and name not in args.names:
            continue
        atelier.reset()
        atelier.pivot("Frame", (0, 0, 0))
        sculpt()
        extent, focus = save(name)
        if args.pictures:
            study(name, args.size, extent, focus)


if __name__ == "__main__":
    main()
