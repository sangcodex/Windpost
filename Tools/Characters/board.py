"""Load the shipped meshes into one local light stage for silhouette review."""
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *

def add(name,loc,scale=1.,yaw=0.):
    with bpy.data.libraries.load(str(SOURCE/(name+".blend"))) as (src,dest):
        dest.objects=src.objects
    for obj in dest.objects:
        bpy.context.collection.objects.link(obj)
        if not obj.parent:
            obj.location=V(loc)+obj.location*scale
            obj.scale=(scale,)*3
            obj.rotation_euler.z=yaw

def review():
    reset()
    pets="pets" in sys.argv
    if pets:
        add("Cat",(-.69,0,0),1.2,-.88)
        add("CatSit",(.02,.0,0),1.2,.29)
        add("CatNap",(.69,-.22,0),1.26,-.38)
        add("Tern",(.58,.07,.52),.73,.68)
        add("Trout",(.26,-.655,.002),.66,-1.15)
    else:
        for i,name in enumerate(["Florist","Courier","Baker","Keeper"]):
            add(name,(-1.48+i*.988,0,0),1.,[.22,-.46,-.08,-.42][i])
    studio()
    bpy.context.scene.cycles.samples=3
    photograph("pets" if pets else "villagers",0,.361 if pets else .82,
               2.52 if pets else 4.26,.29 if pets else .09,530,2.1)
review()
