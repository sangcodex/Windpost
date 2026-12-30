"""Cycle the saved meshes under the same study lights used by the harbour kit."""
from __future__ import annotations

from math import cos, pi

import bpy

from fitting import U2B, B2U
from harbour import Yard
from jewels import ELEMENTS
from poses import pose, present


def _nodes(obj):
    return {o.name.split(".")[0][3:]:o for o in obj.children_recursive if o.name.startswith("WP_")}


def _scene(src,out):
    y = Yard(src,out)
    y.scene.camera.data.clip_start = .002
    y.scene.render.fps = 30
    y.scene.frame_end = 97
    y.scene.cycles.samples = 4
    y.sky.inputs[1].default_value = .64
    y.sun.data.energy = 3.76
    y.rim.data.energy = 910
    y.fill.data.energy = 451
    return y


def _operate(obj,name):
    pins = _nodes(obj)
    rests = {key:part.location.copy() for key,part in pins.items()}
    for f in range(1,98,2):
        u = .5-.5*cos((f-1)*pi/48)
        changes,offsets = pose(name,u)
        for key,basis in changes.items():
            part = pins[key]
            if key=="Bellows":
                part.scale = (1,1,basis[1][1])
                part.keyframe_insert(data_path="scale",frame=f)
            else:
                part.rotation_euler = (U2B@basis@B2U).to_euler("XYZ",part.rotation_euler)
                part.keyframe_insert(data_path="rotation_euler",frame=f)
        for key,offset in offsets.items():
            part = pins[key]
            part.location = rests[key]+U2B@offset
            part.keyframe_insert(data_path="location",frame=f)


def _attach(y,root,element):
    gem = y.place(element,0,0)
    gem.parent = _nodes(root)["Mount"]
    return gem


def _save(y,name):
    bpy.ops.wm.save_as_mainfile(filepath=str(y.output/f"{name}.blend"),compress=True,check_existing=False)


def jewels(src,out):
    y = _scene(src,out)
    y.ground(-.001)
    for i,name in enumerate(ELEMENTS):
        x = (i-2)*.121
        gem = y.place(name,x,0,.085)
        _operate(gem,name)
    y.shot("gems",(0,-.702,.159),(0,0,.083),40,1340,3.61)
    y.scene.frame_set(21)
    y.shot("reverse",(.084,.763,.229),(0,0,.081),42,1210,3.194)
    y.shot("carving",(.289,-.366,.198),(.172,0,.088),48,816,1.61)
    _save(y,"five-marks")


def shrine(src,out,element):
    y = _scene(src,out)
    y.ground(-.004,wet=True)
    name = element+"Anchor"
    root = y.place(name,0,0)
    gem = _attach(y,root,element)
    _operate(root,name)
    _operate(gem,element)
    y.shot(element,(1.286,-2.429,1.977),(0,.064,.56),47,780,1.075)
    y.scene.frame_set(35)
    y.shot(element+"-open",(-.758,-2.534,1.534),(0,.136,.573),44,790,1.115)
    y.scene.frame_set(49)
    _save(y,name+"-action")


def group(src,out):
    y = _scene(src,out)
    y.ground(-.002,wet=True)
    assembled = []
    for i,element in enumerate(ELEMENTS):
        x = (i-2)*1.658
        actor = ("Reef","Rivet","Kestrel","Solstice","Aegis")[i]
        root = y.place(element+"Anchor",x,0)
        _attach(y,root,element)
        visitor = y.place(actor,x,0,.088,pi,human=True)
        assembled.append((visitor,root))
    y.shot("attune",(1.61,-9.612,6.083),(0,0,.623),47,1390,2.768)
    y.shot("access",(-.235,9.35,6.617),(0,0,.657),47,1390,2.768)
    for visitor,root in assembled:
        root.rotation_euler.z = 1.106
        visitor.rotation_euler.z = pi+1.106
    y.shot("sightline",(0,-14,5.197),(0,0,.686),60,1480,3.02)


def workshop(src,out):
    y = _scene(src,out)
    y.ground(-.002)
    root = y.place("MarkVise",0,0)
    gem = _attach(y,root,"Ember")
    _operate(root,"MarkVise")
    for x,name in enumerate(("Tide","Gale","Glimmer","Grove")):
        y.place(name,(x-1.5)*.135,-.331,.019,0).rotation_euler.x = -pi/2
    y.shot("vise",(.991,-1.38,.933),(0,-.026,.26),53,980,1.292)
    y.scene.frame_set(49)
    y.shot("press",(-.399,-.991,.476),(0,-.031,.329),74,820,1.196)
    _save(y,"press-action")


def sword(src,out):
    y = _scene(src,out)
    y.ground(-.003)
    y.source = src.parent/"Tidearms"
    sword = y.place("Gauge",0,0,.209)
    y.source = src
    _nodes(sword)["Socket"].scale = (0,0,0)
    gem = y.place("Tide",0,-.085,.385)
    _operate(gem,"Tide")
    y.shot("sword",(.113,-.791,.436),(0,-.053,.367),61,873,1.412)


def palm(src,out):
    y = _scene(src,out)
    y.ground(-.003)
    hunter = y.place("Solstice",0,0,human=True)
    joints = _nodes(hunter)
    point,gesture = present({k:B2U@v.location for k,v in joints.items()})
    for key,rotation in gesture.items():
        joints[key].rotation_euler = (U2B@rotation@B2U).to_euler()
    gem = y.place("Glimmer",*(U2B@point))
    _operate(gem,"Glimmer")
    y.shot("palm",(.888,-1.493,1.375),(.196,-.388,1.027),76,853,1.192)
    y.shot("offer",(.989,-2.911,1.366),(.075,-.176,1.134),66,815,.911)


def render(src,out,items):
    for name in items or ("gems","vise",*ELEMENTS,"group","sword","palm"):
        if name=="gems":
            jewels(src,out)
        elif name=="vise":
            workshop(src,out)
        elif name=="group":
            group(src,out)
        elif name=="palm":
            palm(src,out)
        elif name=="sword":
            sword(src,out)
        else:
            shrine(src,out,name)
