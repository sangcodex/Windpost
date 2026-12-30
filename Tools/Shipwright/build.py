"""Produce hand-editable harbour modules in the Windpost architecture pipeline."""
from __future__ import annotations

import argparse
from functools import partial
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE),str(HERE.parent/"Architecture")]

from decks import oak_floor, oak_rail, oak_pillar, stairs, stone_floor
from geo import info, reset
from ridge import gable
from towers import covered_walk, tower_round, tower_square
from walls import wall

SOURCE = ROOT / "ArtSource" / "Shipwright"
REVIEWS = ROOT / ".local" / "shipwright"
MODELS = (
    ("OakPanel",wall), ("OakWindow",partial(wall,window=True)), ("OakDoor",partial(wall,door=True)),
    ("OakFloor",oak_floor), ("OakPillar",oak_pillar), ("OakStair",stairs), ("Gable",gable),
    ("StonePanel",partial(wall,stone=True)), ("StoneWindow",partial(wall,stone=True,window=True)),
    ("StoneDoor",partial(wall,stone=True,door=True)), ("StoneFloor",stone_floor),
    ("SquareTower",tower_square), ("RoundTower",tower_round), ("Battlement",covered_walk), ("OakRail",oak_rail),
)


def build():
    for i,(name,sculpt) in enumerate(MODELS):
        reset(71403+29*i)
        sculpt()
        bpy.context.view_layer.update()
        tris = info()
        meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        limits = list(zip(*(o.matrix_world@Vector(p) for o in meshes for p in o.bound_box)))
        print("SHIPWRIGHT",name,tris,[(round(min(d),4),round(max(d),4)) for d in limits],flush=True)
        for area in bpy.context.screen.areas:
            if area.type != "VIEW_3D":
                continue
            view = area.spaces.active.region_3d
            view.view_location = [(max(d)+min(d))*.5 for d in limits]
            view.view_distance = 7
            view.view_rotation = Vector((-.415,1,-.316)).to_track_quat("-Z","Y")
            area.spaces.active.shading.color_type = "MATERIAL"
            area.spaces.active.overlay.show_extras = False
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/f"{name}.blend"),
                                    compress=True,check_existing=False)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pictures",action="store_true",help="Inspect the saved modules in perspective")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.pictures:
        from harbour import photographs
        photographs(SOURCE,REVIEWS)
    else:
        build()
