"""Pose tests on reloaded, independently editable near and distant assets."""
from __future__ import annotations

from math import pi, radians
from pathlib import Path

import bpy
from mathutils import Matrix

from harbour import Yard
from poses import WARDEN_GUARD, WARDEN_READY, WARDEN_SLAM, WARDEN_STAGGER


def stage(source,output):
    studio = Yard(source,output)
    studio.ground(-.005)
    studio.fill.data.energy = 402
    studio.sun.data.energy = 2.807
    studio.rim.data.energy = 938
    studio.sky.inputs[1].default_value = .769
    return studio


def bones(root):
    return {obj.name.split(".")[0][3:]:obj for obj in root.children_recursive if obj.name.startswith("WP_")}


def pose(root,angles,*,hide=()):
    joints = bones(root)
    for name,node in joints.items():
        x,y,z = map(radians,angles.get(name,(0,0,0)))
        rotation = Matrix.Rotation(-y,3,'Z') @ Matrix.Rotation(x,3,'X') @ Matrix.Rotation(z,3,'Y')
        node.rotation_euler = rotation.to_euler()
        for obj in node.children:
            if obj.type=='MESH':
                obj.hide_render = name in hide
    bpy.context.view_layer.update()


def warden(studio):
    hero = studio.place("Lockwarden",0,0)
    target = (0,-.09,.922)
    studio.shot("warden",(-1.855,-4.626,2.228),target,57,1030,1.203)
    studio.shot("register",(1.612,3.663,2.483),(0,.117,1.023),55,923,1.182)
    pose(hero,WARDEN_GUARD)
    studio.shot("guard",(.165,-3.845,1.473),target,54,872,1.092)
    pose(hero,WARDEN_READY)
    studio.shot("windup",(-3.991,-4.134,2.532),(0,-.065,1.28),48,956,1.226)
    pose(hero,WARDEN_SLAM)
    studio.shot("impact",(-3.664,-2.493,1.601),(-.03,-.314,.856),49,994,1.284)
    pose(hero,WARDEN_STAGGER,hide=("Shield",))
    studio.shot("stagger",(.788,-3.819,1.935),(0,-.051,1.012),47,916,1.176)


def crab(studio):
    from poses import CLAW_STRIKE, CLAW_SWIM, CLAW_WARN
    root = studio.place("Chainclaw",0,0)
    target = (0,-.041,.289)
    studio.shot("claw",(-.834,-1.793,1.195),target,51,1004,1.218)
    studio.shot("mast",(.797,1.592,1.378),(0,0,.334),51,861,1.245)
    pose(root,CLAW_WARN)
    studio.shot("threat",(-.244,-1.917,.909),(0,0,.341),46,959,1.29)
    pose(root,CLAW_STRIKE)
    studio.shot("snap",(.321,-1.656,.518),(0,-.019,.291),44,860,1.216)
    root.location.z = .142
    pose(root,CLAW_SWIM,hide=("Carapace",))
    studio.shot("moult",(.654,-1.486,1.956),(0,-.03,.293),55,922,1.321)


def jelly(studio):
    from poses import VEIL_OPEN, VEIL_PULSE
    root = studio.place("Wickveil",0,0,.122)
    hood = bones(root)["Bell"]
    studio.shot("lantern",(.432,-2.411,1.009),(0,0,.616),49,966,1.133)
    studio.shot("ribs",(-.681,-1.41,2.112),(0,0,.836),57,837,1.082)
    pose(root,VEIL_OPEN)
    hood.scale = (1.077,1.077,.763)
    studio.shot("flare",(-.764,-1.688,.487),(0,0,.628),41,913,1.201)
    studio.sun.data.energy = .498
    studio.sun.data.color = (.246,.398,1.)
    studio.fill.data.energy = 70
    studio.rim.data.energy = 96
    studio.sky.inputs[1].default_value = .029
    studio.light("POINT",(0,0,.418),3.1,(.061,.82,1.),.157)
    studio.light("POINT",(.023,-.311,.537),1.301,(1.,.302,.117),.072)
    studio.shot("spark",(.371,-1.933,.615),(0,0,.612),42,895,1.197)
    pose(root,VEIL_PULSE)
    hood.scale = (.847,.847,1.126)
    studio.shot("pulse",(-.736,-2.375,.991),(0,0,.578),54,936,1.085)


def _key_pose(actor,frame,angles,*,hide=()):
    pose(actor,angles,hide=hide)
    for joint in bones(actor).values():
        joint.keyframe_insert(data_path="rotation_euler",frame=frame)
        for obj in joint.children:
            if obj.type=='MESH':
                obj.hide_viewport = obj.hide_render
                for prop in ("hide_viewport","hide_render"):
                    obj.keyframe_insert(data_path=prop,frame=frame)


def _movement(studio,warden,crab,jelly):
    from math import sin
    from poses import CLAW_STRIKE, CLAW_SWIM, CLAW_WARN, VEIL_OPEN, VEIL_PULSE

    scene = studio.scene
    scene.frame_end = 145
    scene.render.fps = 24
    for frame,angles in ((1,{}),(18,WARDEN_GUARD),(23,WARDEN_GUARD),(39,WARDEN_READY),(44,WARDEN_READY),
                         (51,WARDEN_SLAM),(54,WARDEN_SLAM),(72,{}),(84,WARDEN_GUARD),
                         (90,WARDEN_STAGGER),(103,WARDEN_STAGGER),(136,{}),(145,{})):
        _key_pose(warden,frame,angles,hide=("Shield",) if frame>=90 else ())
    for frame,angles in ((1,{}),(23,CLAW_WARN),(36,CLAW_WARN),(43,CLAW_STRIKE),(48,CLAW_STRIKE),
                         (63,{}),(76,CLAW_WARN),(86,{}),(93,CLAW_SWIM),(132,CLAW_SWIM),(145,{})):
        _key_pose(crab,frame,angles,hide=("Carapace",) if frame>=93 else ())
    for frame,z in ((1,0),(86,0),(105,.083),(124,.123),(145,0)):
        crab.location.z = z
        crab.keyframe_insert(data_path="location",index=2,frame=frame)
    for frame in range(1,146,6):
        phase = sin(pi*(frame-1)/24)
        jelly.location.z = .523+.095*phase
        jelly.keyframe_insert(data_path="location",index=2,frame=frame)
        bell = bones(jelly)["Bell"]
        bell.scale = (.962+.115*phase,.962+.115*phase,.944-.181*phase)
        bell.keyframe_insert(data_path="scale",frame=frame)
        t = .5+.5*phase
        interpolated = {key:tuple(a+t*(b-a) for a,b in zip(angles,VEIL_OPEN[key]))
                        for key,angles in VEIL_PULSE.items()}
        _key_pose(jelly,frame,interpolated)
    for t,label in ((1,"At rest"),(18,"Block"),(39,"Anticipation"),(51,"Slam"),(93,"Break")):
        scene.timeline_markers.new(label,frame=t)
    scene.frame_set(1)
    scene.render.filepath = "//preview/"
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.color_type = "MATERIAL"
            area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=str(studio.output/"OldWatch.blend"),compress=True,check_existing=False)
    scene.frame_set(39)
    studio.shot("salvo",(-2.274,-7.983,3.287),(-.201,-.107,1.14),49,1364,1.614)
    scene.frame_set(93)
    studio.shot("exposed",(1.847,-7.852,3.062),(-.085,-.107,1.056),51,1364,1.614)


def ensemble(studio,far):
    suffix = "_Far" if far else ""
    guard = studio.place("Lockwarden"+suffix,-.437,.169,0,.171)
    lobster = studio.place("Chainclaw"+suffix,.779,-.561,0,-.376)
    jellyfish = studio.place("Wickveil"+suffix,1.437,.221,.542,-.211)
    studio.place("Reef"+suffix,-1.761,-.451,0,.228,human=True)
    studio.shot("distant" if far else "patrol",(-1.529,-8.567,3.401),(-.097,0,1.113),56,1446,1.62)
    if not far:
        _movement(studio,guard,lobster,jellyfish)


def pictures(source: Path,output: Path):
    for shoot in (warden,crab,jelly):
        shoot(stage(source,output))
    for lower in (True,False):
        ensemble(stage(source,output),lower)
