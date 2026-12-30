"""Deterministic, local model previews. No studio objects are saved to the assets."""
import sys
from pathlib import Path
import math
import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from atelier import *


def studio():
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=4
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=4
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=2
    sc.cycles.transparent_max_bounces=2
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.film_transparent=False
    sc.world=bpy.data.worlds.new('Gallery')
    sc.world.color=(.43,.53,.63)
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.22
    bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-.004))
    floor=bpy.context.object
    bg=bpy.data.materials.new("Velvet")
    bg.diffuse_color=(.34,.46,.49,1.)
    bg.roughness=1.
    floor.data.materials.append(bg)
    for loc,energy,size,color in [
            ((-2.1,-2.7,4.3),260,2.2,(1.,.79,.62)),((3.,-1.8,2),130,2.8,(.64,.82,1.)),
            ((1.8,2.3,3.2),365,2.,(1.,.83,.6))]:
        bpy.ops.object.light_add(type='AREA', location=loc)
        light=bpy.context.object
        light.rotation_euler=(V((0,0,.78))-V(loc)).to_track_quat('-Z','Y').to_euler()
        light.data.energy=energy
        light.data.size=size
        light.data.color=color
    bpy.ops.object.camera_add(location=(0,-5,1))
    sc.camera=bpy.context.object
    sc.camera.data.type='ORTHO'
    CHECKS.mkdir(exist_ok=True,parents=True)


def photograph(name,angle=0,height=.85,width=1.92,tilt=.12,size=740,ratio=.82,focus=(0,0)):
    sc=bpy.context.scene
    dir=V((sin(angle)*cos(tilt),-cos(angle)*cos(tilt),sin(tilt)))
    center=V((*focus,height))
    sc.camera.location=center+dir*4
    sc.camera.rotation_euler=(-dir).to_track_quat('-Z','Y').to_euler()
    sc.camera.data.ortho_scale=width
    sc.render.resolution_x=round(size*ratio)
    sc.render.resolution_y=size
    sc.render.filepath=str(CHECKS/f"{name}.png")
    bpy.ops.render.render(write_still=True)


def person_rig():
    pivot("Body",(0,0,.58))
    pivot("Spine",(0,0,.717),"Body")
    pivot("Head",(0,-.009,1.049),"Spine")
    pivot("Blink",(0,-.19,1.222),"Head")
    pivot("Scarf",(.124,.113,1.021),"Spine")
    pivot("Bag",(.064,.183,.899),"Spine")
    for side,s in [("L",-1),("R",1)]:
        pivot("Arm"+side,(s*.181,.006,.931),"Spine")
        pivot("Elbow"+side,(s*.236,-.001,.755),"Arm"+side)
        pivot("Hand"+side,(s*.234,-.076,.587),"Elbow"+side)
        pivot("Coat"+side,(s*.103,0,.608),"Body")
        pivot("Leg"+side,(s*.103,0,.58),"Body")
        pivot("Knee"+side,(s*.109,-.012,.321),"Leg"+side)
        pivot("Foot"+side,(s*.118,.008,.101),"Knee"+side)


def person(name):
    person_rig()
    from portrait import Portrait
    Portrait(name)
    from tailoring import outfit
    outfit(name)
    if name == 'Courier':
        from satchel import satchel
        satchel()
    else:
        from trades import craft
        craft(name)
    from headwear import hat
    hat(name)


def build(name,save=True):
    reset()
    if name=="Cat":
        from tabby import cat
        cat()
    elif name in ("CatSit","CatNap"):
        from tabby import rest
        rest(name=="CatNap")
    elif name in ("Tern","Trout"):
        from wildlife import animal
        animal(name)
    else:
        person(name)
    finish(name,save)


def turn(name,args):
    studio()
    if name in ("CatSit","CatNap"):
        nap = name=="CatNap"
        for view,ang in [("front",-.48),("back",2.83),("side",1.37)]:
            if view in args:
                photograph(f"{name}_{view}",ang,.129 if nap else .303,.74 if nap else .789,.49 if nap else .17,550,1.)
        return
    if name in ("Tern","Trout","Cat"):
        d=.92 if name=="Cat" else (1.05 if name=="Tern" else .53)
        for view,ang in [("front",-.73),("back",2.15),("side",1.57)]:
            if view in args:
                photograph(f"{name}_{view}",ang,.29 if name=="Cat" else .122,d*1.23,
                           .18,620,1.42,(0,.027))
        if "face" in args:
            photograph(f"{name}_face",.21,.396,.362,.038,750,1.,(0,-.237))
        return
    for view,ang in [("front",-.42),("back",2.65),("side",1.48)]:
        if view in args:
            photograph(f"{name}_{view}",ang)
    if "face" in args:
        photograph(f"{name}_face",.17,1.236,.795,.08,710,1.)
    if "bag" in args:
        photograph(f"{name}_bag",3.43,.79,.84,.25,740,1.)
    if "pose" in args:
        for bone,rotation in {"Spine":(.17,-.04,-.09),"Head":(-.24,-.05,.23),
                              "LegL":(-.49,0,0),"LegR":(.4,0,0),"KneeR":(.55,0,0),
                              "CoatL":(-.403,0,0),"CoatR":(.328,0,0),
                              "FootL":(-.11,0,0),"ArmR":(-.65,.14,0),"ArmL":(.39,-.09,0),
                              "ElbowR":(-.36,0,0),"Scarf":(-.24,.1,.15)}.items():
            PIVOTS[bone][0].rotation_euler=rotation
        photograph(f"{name}_pose",-.94)


if __name__=='__main__':
    opts=sys.argv[sys.argv.index('--')+1:]
    names=opts[0].split(",")
    for name in names:
        build(name,save='preview' not in opts)
        if len(opts)>1:
            turn(name,opts[1:])
