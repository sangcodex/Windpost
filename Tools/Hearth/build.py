"""Build independent Blender objects and two unfixed camera studies for each."""
from __future__ import annotations

import argparse
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "Characters"))

import atelier
import studio

from belfry import beacon_lamp, harbor_bell, watch_clock
from cabin import cabin_settle, lamp_chair, port_wardrobe, sail_chest, strait_table, tidemark_bed
from foundry import kiln_bench, lock_windlass, watch_armor
from galley import catch_board, pantry_hutch, pilot_stove, sea_supper
from records import chart_easel, receipt_desk, registry_shelf, tide_globe

SCULPTS = (
    beacon_lamp, watch_clock, harbor_bell,
    kiln_bench, watch_armor, lock_windlass,
    pilot_stove, pantry_hutch, catch_board, sea_supper,
    chart_easel, tide_globe, registry_shelf, receipt_desk,
    lamp_chair, strait_table, cabin_settle, tidemark_bed, port_wardrobe, sail_chest,
)
OUTPUT = HERE.parents[1] / "ArtSource" / "Hearth"
REVIEWS = HERE.parents[1] / ".local" / "hearth"
ANGLES = {"DoorL": (2, -79), "DoorR": (2, 79), "Lid": (0, -64), "World": (2, 130), "Yoke": (0, -24), "Clapper": (0, -17), "Bail": (0, -72), "Pendulum": (1, 6)}


def make_asset(name: str) -> tuple[float, float]:
    """Centre the real mesh, including protruding handles, not the rig empties."""
    parts = atelier.PARTS
    bounds = [(min(d), max(d)) for d in zip(*(v for p in parts for v in p.verts))]
    shift = Vector([(lo + hi) / 2 if a < 2 else lo for a, (lo, hi) in enumerate(bounds)])
    for part in parts:
        part.verts = [Vector(v) - shift for v in part.verts]
    for joint, (obj, origin) in atelier.PIVOTS.items():
        if joint == "Frame":
            continue
        if obj.parent == atelier.PIVOTS["Frame"][0]:
            obj.location -= shift
        atelier.PIVOTS[joint] = (obj, origin - shift)
    atelier.finish(name, False)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            if obj.data.validate(verbose=True):
                raise ValueError(f"{name} requires mesh repairs in {obj.name}")
    width, depth, height = [hi - lo for lo, hi in bounds]
    extent = max(width + .52 * depth, .56 * width + depth, height + .58 * depth)
    for area in bpy.context.screen.areas:
        if area.type != "VIEW_3D":
            continue
        view = area.spaces.active.region_3d
        view.view_rotation = Vector((-.47, 1, -.44)).to_track_quat("-Z", "Y")
        view.view_distance = extent * 1.32
    bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT / f"{name}.blend"), compress=True)
    return extent, height


def study(name: str, size: int, extent: float, height: float):
    studio.studio()
    studio.photograph(name, .447, height * .502, extent * 1.058, .42, size=size, ratio=1)
    moved = False
    for joint, (obj, _) in atelier.PIVOTS.items():
        if joint in ANGLES:
            axis, degrees = ANGLES[joint]
            obj.rotation_euler[axis] = degrees * pi / 180
            moved = True
        if joint == "Drawer":
            obj.location.y -= .255
            moved = True
    studio.photograph(name + "-turn", -.568 if moved else -2.59,
                      height * (.672 if moved else .506), extent * (1.52 if moved else 1.147),
                      .55, size=size, ratio=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--size", type=int, default=620)
    parser.add_argument("--pictures", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.size < 128:
        parser.error("A preview needs at least 128 pixels")
    names = {sculpt.__name__.title().replace("_", "") for sculpt in SCULPTS}
    missing = set(args.names).difference(names)
    if missing:
        parser.error(f"Unknown furniture {sorted(missing)}")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    studio.CHECKS = REVIEWS
    for sculpt in SCULPTS:
        name = sculpt.__name__.title().replace("_", "")
        if args.names and name not in args.names:
            continue
        atelier.reset()
        atelier.pivot("Frame", (0, 0, 0))
        sculpt()
        extent, height = make_asset(name)
        if args.pictures:
            study(name, args.size, extent, height)


if __name__ == "__main__":
    main()
