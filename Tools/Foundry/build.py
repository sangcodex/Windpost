"""Build and inspect the five coastal seals, their stations and the engraving vise."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE),*(str(HERE.parent/p) for p in ("Tidemarks","Shipwright","Breakwater","Architecture"))]

from geo import info, reset
from jewels import ELEMENTS, jewel
from stations import STATIONS
from vise import vise

SOURCE = ROOT/"ArtSource"/"Foundry"
OUTPUT = ROOT/".local"/"foundry"
ITEMS = {key: (lambda k=key:jewel(ELEMENTS[k])) for key in ELEMENTS}
ITEMS.update({key+"Anchor":builder for key,builder in STATIONS.items()})
ITEMS["MarkVise"] = vise


def model(name):
    reset(59313+23*list(ITEMS).index(name))
    parents = ITEMS[name]()
    pins = {obj.name[3:]:obj for obj in bpy.context.scene.objects if obj.name.startswith("WP_")}
    world = {key:obj.location.copy() for key,obj in pins.items()}
    for pin,base in parents.items():
        pins[pin].parent = pins[base]
        pins[pin].location = world[pin]-world[base]
    bpy.context.view_layer.update()
    for key,obj in pins.items():
        assert (world[key]-obj.matrix_world.translation).length<1e-6,key
    meshes = [ob for ob in bpy.context.scene.objects if ob.type=="MESH"]
    limits = list(zip(*(ob.matrix_world@Vector(corner) for ob in meshes for corner in ob.bound_box)))
    print("FOUNDRY",name,info(),[(round(min(d),5),round(max(d),5)) for d in limits],flush=True)
    for area in bpy.context.screen.areas:
        if area.type!="VIEW_3D":
            continue
        space = area.spaces.active
        view = space.region_3d
        view.view_location = [(max(d)+min(d))*.5 for d in limits]
        view.view_distance = 1.78*max(max(d)-min(d) for d in limits)
        view.view_rotation = Vector((-.308,1,-.222)).to_track_quat("-Z","Y")
        space.shading.color_type = "MATERIAL"
        space.clip_start = .001
        space.overlay.show_extras = False
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/f"{name}.blend"),compress=True,check_existing=False)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pictures",action="store_true",help="Render and animate saved geometry")
    parser.add_argument("--test",action="store_true",help="Check display contacts and station motion")
    parser.add_argument("models",nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.test:
        from inspection import run
        run(ROOT)
    elif args.pictures:
        from studies import render
        render(SOURCE,OUTPUT,args.models)
    else:
        for item in args.models or ITEMS:
            model(item)
