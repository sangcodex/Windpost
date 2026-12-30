"""Cycle the six saved originals with rigid pivots in a standalone Blender study."""
from __future__ import annotations

from math import exp, pi, radians, sin

import bpy
from mathutils import Matrix, Vector

from derrick import DROP, TRAVEL
from harbour import Yard
from masonry import COUNT
from motion import PULL, bow_angles, rubble


def _nodes(parent):
    return {o.name[3:].split(".")[0]:o for o in parent.children_recursive if o.name.startswith("WP_")}


def _key(obj,frame,*channels):
    for c in channels:
        obj.keyframe_insert(data_path=c,frame=frame)


def _save(yard,name):
    yard.scene.frame_end = 96
    bpy.ops.wm.save_as_mainfile(filepath=str(yard.output/f"{name}.blend"),compress=True,check_existing=False)


def _angle(x=0,y=0,z=0):
    # Unity local Z, X, Y become Blender Y, X, -Z respectively.
    return (Matrix.Rotation(-radians(y),3,"Z") @ Matrix.Rotation(radians(x),3,"X")
            @ Matrix.Rotation(radians(z),3,"Y")).to_euler()


def _human(yard,x,y,turn=0):
    return yard.place("Aegis",x,y,0,turn,human=True)


def _atelier(src,out):
    yard = Yard(src,out)
    yard.ground(-.001)
    yard.scene.render.fps = 30
    return yard


def _trial(src,out):
    y = _atelier(src,out)
    _human(y,-1.21,.13,.24)
    pins = _nodes(y.place("PracticePost",0,0))
    right = _nodes(y.place("EmberPan",1.354,.1))
    glow = y.light("POINT",(1.354,.1,1.328),68,(1,.322,.074),.473)
    for f in range(1,97):
        t = max(0,f-21)
        swing = sin(.429*t)*exp(-.126*t)
        pins["Body"].rotation_euler = _angle(-14.9*swing,8*swing,-8*swing)
        pins["Shield"].rotation_euler = _angle(-11*swing,-13*swing,6.5*swing)
        for key in ("Body","Shield"):
            _key(pins[key],f,"rotation_euler")
        lit = min(1,max(0,(f-15)/8))
        glow.data.energy = (81+8*sin(f))*lit
        _key(glow.data,f,"energy")
        flame = right["Flame"]
        flame.scale = (lit,lit,(1+.036*sin(f*.7))*lit)
        _key(flame,f,"scale")
    y.scene.frame_set(1)
    y.shot("bench",(.05,-5.27,2.748),(.012,0,.854),47,1190)
    y.scene.frame_set(25)
    y.shot("rebound",(3.761,-4.131,2.193),(.168,0,.903),46,1120)
    y.scene.frame_set(51)
    y.shot("bindings",(-.545,3.671,1.931),(.097,0,.939),34,960)
    _save(y,"bench-action")
    y.sun.data.energy = .29
    y.sky.inputs[1].default_value = .054
    y.fill.data.energy = 142
    y.rim.data.energy = 230
    y.shot("kindle",(2.656,-2.654,2.087),(1.354,.1,.792),48,760,1)


def _lift(src,out):
    y = _atelier(src,out)
    _human(y,-.981,.133,.576)
    pins = _nodes(y.place("NetDerrick",0,0))
    load = pins["Load"]
    rest = load.location.z
    for f in range(1,97):
        t = max(0,f-12)
        down = min(1,(t/17.)**2)
        up = min(1,max(0,(t-42)/36))
        height = 1-down+up
        load.location.z = rest-DROP*(1-height)
        _key(load,f,"location")
        pins["Rope"].rotation_euler.y = .38*sin(t*.385)*exp(-.092*t)*min(1,max(0,(30-t)/6))
        _key(pins["Rope"],f,"rotation_euler")
        pins["Tail"].rotation_euler.x = 1.482*(1-height)*min(1,max(0,(30-t)/7))
        pins["Recovery"].scale.z = 1+DROP/TRAVEL*min(1,max(0,(t-30)/12))*(1-height)
        _key(pins["Recovery"],f,"scale")
        _key(pins["Tail"],f,"rotation_euler")
        pins["Drum"].rotation_euler.y = DROP*up/.144
        pins["Sheave"].rotation_euler.y = -DROP*up/.178
        for key in ("Drum","Sheave"):
            _key(pins[key],f,"rotation_euler")
    y.scene.frame_set(1)
    y.shot("rigging",(4.015,-9.25,4.686),(0,0,2.217),51,990,1.23)
    y.scene.frame_set(21)
    y.shot("severed",(-2.712,-4.631,3.808),(0,0,2.763),47,810,1.096)
    y.scene.frame_set(37)
    y.shot("impact",(-3.81,-8.314,2.944),(0,0,2.11),46,900,1.15)
    y.scene.frame_set(67)
    y.shot("retrieval",(3.814,-8.831,4.08),(0,0,2.219),47,830,1.18)
    _save(y,"derrick-action")


def _wall(src,out):
    y = _atelier(src,out)
    _human(y,-.15,1.367,-.18)
    pins = _nodes(y.place("FractureWall",0,0))
    for i in range(COUNT):
        piece = pins[f"Chunk{i}"]
        rest = piece.location.copy()
        x,z,a,b,c = rubble(i)
        target = _angle(a,b,c)
        points = [child.location+v.co for child in piece.children if child.type=="MESH" for v in child.data.vertices]
        for f in range(1,97):
            phase = min(1,max(0,(f-12-(i//4)*3-i%2)/21))
            u = phase if f<55 else max(0,1-(f-55)/31)
            bounce = sin(pi*u)
            spin = _angle(u*a+bounce*(i%4-1.5)*9,u*b,bounce*(i%5-2)*8)
            low = min((spin.to_matrix()@p).z for p in points) if 0<u<1 else 0
            if u==1:
                low = min((target.to_matrix()@p).z for p in points)
            piece.rotation_euler = spin
            piece.location = (rest.x+(-x-rest.x)*u,rest.y+(-z-rest.y)*u,
                              max(-low,rest.z*(1-u*u)+.29*sin(pi*u)))
            _key(piece,f,"location","rotation_euler")
    y.scene.frame_set(1)
    y.shot("seal",(-1.534,-6.033,2.731),(0,0,1.351),50,1030,1.29)
    y.scene.frame_set(24)
    y.shot("burst",(2.373,-8.319,3.751),(0,0,1.093),53,1080,1.44)
    y.scene.frame_set(48)
    y.shot("gap",(-2.782,-7.526,5.164),(0,0,.511),45,1030)
    _save(y,"wall-action")


def _wind(src,out):
    y = _atelier(src,out)
    frame = y.place("StormArbalest",0,0)
    pins = _nodes(frame)
    projectile = y.place("CableBolt",0,0)
    detached = _nodes(projectile)
    human = _human(y,-1.5,.59,.25)
    for obj in human.children_recursive:
        if obj.type=="MESH":
            for f,visible in ((1,False),(49,True),(55,False)):
                obj.hide_render = not visible
                _key(obj,f,"hide_render")
    # A round cord in the preview is replaced by a live guide-to-tether line in play.
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.009,depth=1.)
    cord = bpy.context.object
    cord.name = "Preview towline"
    material = bpy.data.materials.new("Test flax")
    material.diffuse_color = (.487,.228,.085,1)
    cord.data.materials.append(material)
    for f in range(1,97):
        draw = min(1,max(0,(f-9)/34),max(0,(55-f)/4))
        aim = min(1,max(0,(f-14)/33))
        flight = max(0,(f-55)/30)
        arm,string = bow_angles(draw)
        pins["Yaw"].rotation_euler.z = radians(-18*aim)
        pins["Pitch"].rotation_euler.x = radians(-11*aim)
        pins["Latch"].location.y = -.235+PULL*draw
        pins["Winch"].rotation_euler.x = (PULL*draw-9.24*flight)/.097
        for key in ("Yaw","Pitch","Winch"):
            _key(pins[key],f,"rotation_euler")
        for side,s in (("L",-1),("R",1)):
            for key,angle in (("Limb",arm),("String",string)):
                obj = pins[key+side]
                obj.rotation_euler.z = radians(-s*angle)
                _key(obj,f,"rotation_euler")
        _key(pins["Latch"],f,"location")
        mounted = pins["Bolt"]
        mounted.scale = [0. if flight>0 else 1.]*3
        _key(mounted,f,"scale")
        bpy.context.view_layer.update()
        basis = pins["Latch"].matrix_world
        origin = basis.translation
        projectile.location = origin+basis.to_quaternion()@Vector((0,-9.24*flight,0))
        projectile.location.z -= 1.336*flight**2
        projectile.rotation_euler = (basis.to_3x3()@Matrix.Rotation(.288*flight,3,"X")).to_euler()
        projectile.scale = [1. if flight>0 else 0.]*3
        _key(projectile,f,"location","rotation_euler","scale")
        bpy.context.view_layer.update()
        guide = pins["Guide"].matrix_world.translation
        tether = (detached if flight>0 else pins)["Tether"].matrix_world.translation
        cord.location = (guide+tether)*.5
        cord.rotation_euler = (guide-tether).to_track_quat("Z","Y").to_euler()
        cord.scale.z = (guide-tether).length
        _key(cord,f,"location","rotation_euler","scale")
    y.scene.frame_set(1)
    y.shot("salvage",(3.671,-4.739,3.084),(-.018,-.112,.911),55,1110)
    y.scene.frame_set(46)
    y.shot("trigger",(2.462,3.668,3.873),(.084,.01,1.048),63,1190,1.306)
    y.scene.frame_set(49)
    y.shot("braced",(-2.714,-4.275,2.824),(-.507,.037,.809),54,1120)
    y.scene.frame_set(63)
    y.shot("paid-out",(5.122,-4.776,3.067),(-.508,-1.529,1.189),42,1200)
    _save(y,"towline-action")


def inspect(src,out,selection):
    tasks = {"bench":_trial,"derrick":_lift,"wall":_wall,"arbalest":_wind}
    for item in selection or tasks:
        tasks[item](src,out)
