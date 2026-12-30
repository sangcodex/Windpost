"""Rebuild the tideworks sources or load the saved objects for inspection."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE),str(HERE.parent/"Architecture"),str(HERE.parent/"Shipwright")]

from crossings import causeway, drawbridge
from geo import info, reset
from pier import pier
from signal_house import beacon
from sluice import chain_gate
from tide_pump import tide_pump

SOURCE = ROOT / "ArtSource" / "Breakwater"
OUTPUT = ROOT / ".local" / "breakwater"
MODULES = (("Drawbridge",drawbridge), ("ChainGate",chain_gate), ("CausewayBeam",causeway),
           ("TidePump",tide_pump), ("Beacon",beacon), ("PierHead",pier))


def build():
    for i,(name,sculpt) in enumerate(MODULES):
        reset(17421 + 47*i)
        sculpt()
        bpy.context.view_layer.update()
        meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
        limits = list(zip(*(o.matrix_world@Vector(p) for o in meshes for p in o.bound_box)))
        print("BREAKWATER",name,info(),[(round(min(d),4),round(max(d),4)) for d in limits],flush=True)
        for area in bpy.context.screen.areas:
            if area.type=="VIEW_3D":
                space = area.spaces.active
                view = space.region_3d
                view.view_location = [(max(d)+min(d))*.5 for d in limits]
                view.view_distance = 1.81 * max(max(d)-min(d) for d in limits)
                view.view_rotation = Vector((-.418,1,-.323)).to_track_quat("-Z","Y")
                space.shading.color_type = "MATERIAL"
                space.overlay.show_extras = False
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/f"{name}.blend"),compress=True,check_existing=False)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pictures",action="store_true",help="Review the imported assets in perspective")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.pictures:
        from inspection import pictures
        pictures(SOURCE,OUTPUT)
    else:
        build()
