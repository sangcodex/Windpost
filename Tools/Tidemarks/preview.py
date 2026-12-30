"""Staged perspective checks of the saved originals, including a two-person pass."""
from __future__ import annotations

from math import pi, sin, tau

import bpy
from mathutils import Vector

from fitting import B2U, BELT, HOLDS, LEAN, U2B, rack_mount, rotation, sleeve
from harbour import Yard
from layout import SEALS, SLOTS


def _stage(src,out):
    y = Yard(src,out)
    y.scene.camera.data.clip_start = .005
    y.scene.render.fps = 30
    y.scene.frame_end = 96
    y.ground(-.001)
    y.sun.data.energy = 3.12
    y.sky.inputs[1].default_value = .62
    y.rim.data.energy = 1197
    y.fill.data.energy = 502
    return y


def _nodes(root):
    return {obj.name.split(".")[0][3:]:obj for obj in root.children_recursive if obj.name.startswith("WP_")}


def _import(yard,key):
    group,name = key.split("/")
    source = yard.source
    try:
        yard.source = source.parent/group
        return yard.place(name,0,0)
    finally:
        yard.source = source


def _key(obj,frame,*properties):
    for key in properties:
        obj.keyframe_insert(data_path=key,frame=frame)


def _save(y,name):
    bpy.ops.wm.save_as_mainfile(filepath=str(y.output/f"{name}.blend"),compress=True,check_existing=False)


def _case(src,out):
    y = _stage(src,out)
    rack = y.place("ArmoryStand",0,0)
    hooks = _nodes(rack)
    for slot,(model,_,_) in SLOTS.items():
        item = _import(y,model)
        item.parent = hooks[slot]
        item.rotation_euler = (U2B@rack_mount(slot)[1]@B2U).to_euler()
        if slot=="Wheel":
            dial = _nodes(item)
    for f in range(1,97):
        hooks["Light"].scale = ((1. if f>9 else 0.),)*3
        _key(hooks["Light"],f,"scale")
        dial["Rotor"].rotation_euler.y = f*.032
        _key(dial["Rotor"],f,"rotation_euler")
        for i in range(7):
            lens = dial["Lamp"+str(i)]
            lens.scale = (min(1,max(0,(f-10-i*4)/5)),)*3
            _key(lens,f,"scale")
    y.scene.frame_set(1)
    y.shot("case-dark",(-1.66,-4.181,1.97),(0,0,.821),50,970)
    y.scene.frame_set(46)
    y.shot("collection",(.873,-4.888,1.659),(0,0,.811),61,1280)
    y.shot("latches",(-1.073,-2.218,1.568),(.032,0,.807),66,930)
    _save(y,"armory-lights")


def _bench(src,out):
    y = _stage(src,out)
    wheel = y.place("ReturnWheel",0,.09,.733)
    for i,key in enumerate(SEALS):
        y.place(key,.174*(i-1),.074,.293)
    y.shot("lamina",(.39,-1.711,.756),(0,.1,.637),62,810,.926)
    y.shot("stamps",(.038,-.68,.277),(0,.071,.237),50,948,2.28)
    y.shot("reverse",(-.661,1.487,1.183),(0,.106,.614),53,820,1.08)
    pins = _nodes(wheel)
    for i in range(1,7):
        pins["Lamp"+str(i)].scale = (0.,)*3
    y.shot("first-mark",(-.341,-.812,1.059),(-.105,.065,.896),61,880)


def _hunter(y,style,x,seal,yaw):
    hero = y.place(style,x,0,0,yaw,human=True)
    joints = _nodes(hero)
    pin = y.place(seal,0,0)
    pin.parent = joints["Spine"]
    pin.location = U2B@BELT
    pin.rotation_euler = (U2B@rotation(x=LEAN)@B2U).to_euler()
    return hero,joints


def _reach(joints,goal,relax=0.,f=None):
    local = {key:B2U@o.location for key,o in joints.items()}
    palm,pose = sleeve(local,goal)
    for i in range(4):
        pose["DigitR"+str(i)] = rotation((1.5-i)*relax*6,0,-relax*(26-2*i))
        pose["TipR"+str(i)] = rotation(z=-relax*(78-5*i))
    pose["ThumbR"] = rotation(17*relax,0,21*relax)
    for key,r in pose.items():
        joint = joints[key]
        joint.rotation_euler = (U2B@r@B2U).to_euler()
        if f is not None:
            _key(joint,f,"rotation_euler")
    return U2B@palm


def _grip(src,out):
    y = _stage(src,out)
    hero,joints = _hunter(y,"Reef",0,"MarkSeal",0)
    wheel = y.place("ReturnWheel",0,0)
    wheel.location = _reach(joints,HOLDS[0])
    y.shot("equipped",(1.162,-3.176,1.492),(.092,-.011,.838),62,830,.927)
    y.shot("grip",(.678,-1.714,1.2),(.319,-.335,.866),64,920,1.126)
    y.shot("glove",(1.296,.476,1.127),(.315,-.359,.85),70,810,1.086)
    y.shot("bail",(-.548,-.824,.774),(-.088,-.156,.666),72,756,1.109)
    wheel.location = _reach(joints,HOLDS[2])
    y.shot("guard",(-1.57,-3.303,1.487),(0,0,.843),68,820,.923)


def _relay(src,out):
    y = _stage(src,out)
    first,arms = _hunter(y,"Rivet",-1.364,"ChimeSeal",.202)
    second,partner = _hunter(y,"Kestrel",1.016,"HomeSeal",-.721)
    y.scene.frame_start = 1
    wheel = y.place("ReturnWheel",0,0)
    pins = _nodes(wheel)
    bpy.context.view_layer.update()
    for f in range(1,97):
        returning = f>48
        tick = (f-1)%48
        t = min(1,max(0,(tick-7)/32))
        u = 1-t if returning else t
        # On departure the fingers uncurl before the wrist moves away.
        a = min(1,max(0,(u-.04)*5.4))
        b = min(1,max(0,(.96-u)*5.4))
        left = min(1,max(0,(tick-3)/4))
        right = min(1,max(0,(43-tick)/4))
        if returning:
            left,right = right,left
        goal = Vector(HOLDS[0])
        start = first.matrix_world@_reach(arms,goal.lerp(Vector(HOLDS[2]),a),left,f)
        end = second.matrix_world@_reach(partner,goal.lerp(Vector(HOLDS[2]),b),right,f)
        rise = sin(pi*t)
        for joints,side in ((arms,-1),(partner,1)):
            head = joints["Head"]
            head.rotation_euler = (U2B@rotation(12-rise*3,side*(6+9*rise))@B2U).to_euler()
            _key(head,f,"rotation_euler")
        wheel.location = start.lerp(end,u*u*(3.-2.*u))
        wheel.location += Vector((0,-.785*rise,(.332 if returning else .205)*rise))
        wheel.rotation_euler = (rise*(-.74 if returning else .574),0,
                                first.rotation_euler.z*(1-u)+second.rotation_euler.z*u)
        _key(wheel,f,"location","rotation_euler")
        pins["Rotor"].rotation_euler.y = tau*(4*t+int(returning)*4)
        _key(pins["Rotor"],f,"rotation_euler")
        for i in range(7):
            node = pins["Lamp"+str(i)]
            node.scale = (min(1.,max(0.,7*u-i)) if i else 1.,)*3
            _key(node,f,"scale")
    for f,name in ((3,"cast-ready"),(24,"handover"),(44,"caught"),(72,"return")):
        y.scene.frame_set(f)
        y.shot(name,(.365,-5.637,1.989),(-.043,-.267,.824),50,1130,1.697)
    _save(y,"passing-wheel")


def render(src,out,tasks):
    groups = {"case":_case,"bench":_bench,"grip":_grip,"relay":_relay}
    for key in tasks or groups:
        groups[key](src,out)
