"""Check the exported assemblies against a 0.84 skiff and the playable hunters."""
from __future__ import annotations

from math import pi, radians, sin
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

from harbour import Yard

DECK = .68


def _import(yard,collection,name,*args):
    old = yard.source
    yard.source = old.parent / collection
    try:
        return yard.place(name,*args)
    finally:
        yard.source = old


def _boat(yard,x,y,angle=0):
    parent = _import(yard,"Harbor","Skiff",x,y,.02,angle)
    parent.scale = (.84,.84,.84)
    for child in parent.children:
        joint = child.name.split(".")[0]
        if joint in ("WP_OarR","WP_OarL"):
            child.rotation_euler.z = radians(-78 if joint=="WP_OarR" else 78)
    return parent


def _lift(parent,fraction):
    children = {child.name.split(".")[0]:child for child in parent.children}
    if "WP_Lift" in children:
        children["WP_Lift"].rotation_euler.x = radians(-78*fraction)
    else:
        children["WP_Gate"].location.z = 5.4*fraction
        for side,sign in (("L",1),("R",-1)):
            children["WP_Line"+side].scale.z = 1-5.4*fraction/6.9
            children["WP_Gear"+side].rotation_euler.y = sign*5.4*fraction/.219
        children["WP_Winch"].rotation_euler.x = 5.4*fraction/.155


def _drive(parent,frames):
    for frame,fraction in frames:
        _lift(parent,fraction)
        for child in parent.children:
            if child.type!='EMPTY':
                continue
            for path in ("location","scale","rotation_euler"):
                child.keyframe_insert(data_path=path,frame=frame)


def _tree(objects):
    points,faces = [],[]
    for obj in objects:
        if obj.type!='MESH':
            continue
        start = len(points)
        obj.data.calc_loop_triangles()
        points.extend(obj.matrix_world @ v.co for v in obj.data.vertices)
        faces.extend(tuple(start+j for j in tri.vertices) for tri in obj.data.loop_triangles)
    return BVHTree.FromPolygons(points,faces,all_triangles=True)


def _joint(obj,name):
    return next(c for c in obj.children if c.name.split(".")[0]=="WP_"+name)


def _cycle(yard,bridge,gate,boat,pump,beacon,pier,walks):
    scene = yard.scene
    scene.frame_end = 265
    scene.render.fps = 24
    _drive(bridge,((1,0),(38,0),(87,1),(202,1),(250,0)))
    _drive(gate,((1,0),(45,1),(143,1),(195,0)))
    for frame in range(1,266,3):
        t = (frame-1)/24
        boat.location.z = .02+.035*sin(t*2)
        boat.rotation_euler.x = radians(1.1*sin(t*2.1))
        boat.rotation_euler.y = radians(2*sin(t*2.65))
        boat.keyframe_insert(data_path="location",index=2,frame=frame)
        boat.keyframe_insert(data_path="rotation_euler",frame=frame)
        for obj,key,axis,speed in ((pump,"Wheel",1,.89),(beacon,"Lantern",2,-.94),(pier,"Winch",2,.54)):
            part = _joint(obj,key)
            part.rotation_euler[axis] = speed*t
            part.keyframe_insert(data_path="rotation_euler",frame=frame)
    for frame,x,y in ((1,9.175,-.157),(46,8.536,-.164),(81,5.943,-.178),
                      (132,1.37,-.438),(206,-4.427,-.454),(265,-4.497,.638)):
        boat.location.x,boat.location.y = x,y
        for axis in (0,1):
            boat.keyframe_insert(data_path="location",index=axis,frame=frame)
    for frame,text in ((1,"High tide"),(81,"Skiff in the gate"),(132,"Open leaf"),(265,"Mooring")):
        scene.timeline_markers.new(text,frame=frame)
    scene.frame_set(1)
    fixed = _tree(gate.children)
    approaches = _tree([o for path in (*walks,bridge,pier) for o in path.children])
    for frame in range(1,266,6):
        scene.frame_set(frame)
        blade = _tree(_joint(gate,"Gate").children)
        moving = _tree(_joint(bridge,"Lift").children)
        vessel = _tree(boat.children_recursive)
        if blade.overlap(fixed):
            raise ValueError(f"Gate catches on head at frame {frame}")
        if any(vessel.overlap(tree) for tree in (fixed,blade,moving,approaches)):
            raise ValueError(f"Skiff strikes an obstacle at frame {frame}")
    print("BREAKWATER MOTION PASS 45 sampled poses",flush=True)
    scene.frame_set(132)
    scene.render.filepath = "//preview/"
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.color_type = "MATERIAL"
            area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=str(yard.output/"Tideworks.blend"),compress=True,check_existing=False)


def _posts(yard,x,y):
    for u in (-1.832,1.832):
        for v in (-1.831,1.831):
            _import(yard,"Shipwright","OakPillar",x+u,y+v,DECK-3.182)


def _cross(yard):
    yard.ground(0,True)
    bridge = yard.place("Drawbridge",0,0,DECK)
    for y in (-4,4):
        _posts(yard,0,y)
        yard.place("CausewayBeam",0,y,DECK)
    yard.place("Reef",-.531,-3.047,DECK,-.526,human=True)
    yard.place("Aegis",.35,2.92,DECK,.1,human=True)
    yard.shot("crossing",(-5.845,-8.208,5.409),(0,0,1.109),38)
    yard.shot("trunnion",(4.403,4.232,2.038),(1.594,1.687,1.034),43,841,1.31)
    yard.shot("walk",(1.019,-6.239,2.187),(-.384,1.88,1.433),32)
    _lift(bridge,.5)
    yard.shot("half",(6.147,-4.637,3.913),(0,.32,1.814),36)
    _lift(bridge,1)
    _boat(yard,.39,-.56,pi/2)
    yard.shot("raised",(-5.778,-8.841,4.246),(.119,.367,2.141),43)
    yard.shot("sailing",(7.161,-.873,1.391),(0,.71,1.786),35)


def _lock(yard):
    yard.ground(0,True)
    gate = yard.place("ChainGate",0,0)
    for x in (-4,4):
        _posts(yard,x,0)
        yard.place("PierHead",x,0,DECK)
    yard.place("Rivet",2.545,.348,DECK,-.955,human=True)
    yard.shot("lock",(-4.482,-10.455,4.332),(0,0,2.571),45,1170,1.312)
    yard.shot("crown",(2.376,-3.63,5.168),(.679,-.277,4.461),51,970,1.589)
    _lift(gate,.461)
    yard.shot("rising",(4.462,-9.825,2.924),(0,0,2.428),44,1078,1.289)
    _lift(gate,1)
    _boat(yard,0,-.311)
    yard.shot("open",(-4.391,-10.877,3.726),(0,0,3.015),42,1130,1.224)
    yard.shot("astern",(3.636,8.476,2.514),(0,.128,1.736),38)


def _pump(yard):
    yard.ground(-.04,True)
    _posts(yard,0,0)
    _import(yard,"Shipwright","StoneFloor",0,0,DECK)
    yard.place("TidePump",0,0,DECK)
    yard.place("Rivet",-1.32,-.305,DECK,1.79,human=True)
    yard.shot("wheel",(2.181,-4.935,2.776),(-.297,0,1.689),48,1010,1.258)
    yard.shot("plumbing",(-2.477,3.646,3.014),(-.025,0,1.703),47,947,1.204)


def _station(yard):
    yard.ground(0,True)
    _posts(yard,0,0)
    yard.place("Beacon",0,0,DECK)
    _posts(yard,0,-4)
    yard.place("PierHead",0,-4,DECK)
    _boat(yard,.211,-7.247,-pi/2)
    yard.place("Aegis",-.937,-2.98,DECK,-.599,human=True)
    yard.place("Kestrel",1.587,-1.069,DECK+.11,-1.979,human=True)
    yard.shot("station",(8.794,-16.05,6.641),(0,-2.196,2.885),41,1140,1.237)
    yard.shot("pier",(-4.705,-10.391,4.061),(0,-4.833,1.068),43)
    yard.shot("float",(3.709,-7.819,2.791),(1.21,-5.341,1.803),42,846,1.054)
    yard.shot("crank",(2.411,-4.146,2.14),(.296,-.985,1.774),43,801,1.076)
    yard.shot("lens",(3.663,-4.287,6.028),(.094,-.031,5.272),48,867,1.361)


def _channel(yard):
    yard.ground(0,True)
    walks = []
    for z in (-4,4):
        _posts(yard,0,z)
        walks.append(yard.place("CausewayBeam",0,z,DECK))
    for x in (-4,4):
        _posts(yard,x,4)
    beacon = yard.place("Beacon",4,4,DECK)
    pier = yard.place("PierHead",-4,4,DECK)
    _posts(yard,4,-4)
    _import(yard,"Shipwright","StoneFloor",4,-4,DECK)
    pump = yard.place("TidePump",4.691,-3.274,DECK)
    bridge = yard.place("Drawbridge",0,0,DECK)
    gate = yard.place("ChainGate",5.943,0,0,pi/2)
    _lift(bridge,1)
    _lift(gate,1)
    boat = _boat(yard,1.465,-.441,-pi/2)
    yard.place("Reef",-.653,-2.838,DECK,-.234,human=True)
    yard.place("Rivet",4.107,-4.605,DECK,.515,human=True)
    yard.place("Kestrel",-3.862,3.04,DECK,1.013,human=True)
    yard.shot("channel",(-12.643,-20.767,12.812),(.665,.067,2.207),45,1630,1.725)
    yard.sky.inputs[1].default_value = .092
    yard.sun.data.energy = .562
    yard.sun.data.color = (.376,.5,1)
    yard.fill.data.energy = 127
    yard.rim.data.energy = 448
    for pos in ((-2.336,5.232,1.759),(-5.71,5.489,1.894),(4.132,2.483,2.17),
                (4,3.377,5.213),(4.04,2.869,5.063),(5.921,-1.847,5.273),
                (6.085,1.788,5.311),(1.63,1.328,1.964),(-1.632,1.318,1.922),
                (.792,-2.746,1.418),(4.887,-3.899,2.228)):
        yard.light("POINT",pos,113,(1,.442,.114),.497)
    yard.shot("night",(-11.077,-17.821,7.719),(.707,.344,2.728),39,1532,1.643)
    _cycle(yard,bridge,gate,boat,pump,beacon,pier,walks)


def pictures(source: Path, output: Path):
    for stage in (_cross,_lock,_pump,_station,_channel):
        stage(Yard(source,output))
