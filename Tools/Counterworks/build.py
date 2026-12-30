"""Build local, editable harbour defence props or render their motion study."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE),*(str(HERE.parent/p) for p in ("Architecture","Shipwright","Breakwater"))]

from arbalest import arbalest, bolt
from brazier import ember_pan
from derrick import derrick
from geo import info, reset
from masonry import fracture
from practice import post

SOURCE = ROOT/"ArtSource"/"Counterworks"
OUTPUT = ROOT/".local"/"counterworks"
ITEMS = {"PracticePost":post, "NetDerrick":derrick, "FractureWall":fracture, "EmberPan":ember_pan,
         "StormArbalest":arbalest, "CableBolt":bolt}


def assemble(parents):
    # Parts were drawn in a shared shop frame. Preserve that frame at bind time.
    pins = {ob.name[3:]:ob for ob in bpy.context.scene.objects if ob.name.startswith("WP_")}
    offsets = {key:obj.location.copy() for key,obj in pins.items()}
    for key,parent in parents.items():
        pins[key].parent = pins[parent]
        pins[key].location = offsets[key]-offsets[parent]
    bpy.context.view_layer.update()
    for key,pin in pins.items():
        assert (pin.matrix_world.translation-offsets[key]).length<.00001, key


def model(name):
    reset(72814 + 17*list(ITEMS).index(name))
    assemble(ITEMS[name]())
    meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
    limits = list(zip(*(o.matrix_world@Vector(p) for o in meshes for p in o.bound_box)))
    print("COUNTERWORKS",name,info(),[(round(min(d),4),round(max(d),4)) for d in limits],flush=True)
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            space = area.spaces.active
            view = space.region_3d
            view.view_location = [(max(d)+min(d))*.5 for d in limits]
            view.view_distance = 1.84*max(max(d)-min(d) for d in limits)
            view.view_rotation = Vector((-.51,1,-.424)).to_track_quat("-Z","Y")
            space.shading.color_type = "MATERIAL"
            space.overlay.show_extras = False
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/f"{name}.blend"),compress=True,check_existing=False)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pictures",action="store_true",help="Use finished Blender originals for the inspection")
    parser.add_argument("models",nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.pictures:
        from preview import inspect
        inspect(SOURCE,OUTPUT,args.models)
    else:
        for item in args.models or ITEMS:
            model(item)
