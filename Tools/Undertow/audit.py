"""Verify the WPM3 rigs, exposure rays and combat poses in Unity local space."""
from __future__ import annotations

import gzip
import struct
import sys
from dataclasses import dataclass
from math import cos, dist, hypot, isfinite, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"Shipwright"))

from check import Surface, VERTEX, _name, require
from poses import (CLAW_STRIKE, CLAW_WARN, VEIL_OPEN, VEIL_PULSE, WARDEN_GUARD, WARDEN_READY,
                   WARDEN_SLAM, WARDEN_STAGGER)

ORIGIN = (0.,0.,0.)
DATA = ROOT/"Assets"/"Resources"/"Models"/"Undertow"
SOURCE = ROOT/"ArtSource"/"Undertow"
RIGS = {
    "Lockwarden":{
        "Body":"", "Head":"Body", "ArmL":"Body", "ArmR":"Body", "ForeL":"ArmL", "ForeR":"ArmR",
        "Shield":"ForeL", "Anchor":"ForeR", "HookTip":"Anchor", "Core":"Body",
        "LegL":"", "LegR":"", "ShinL":"LegL", "ShinR":"LegR",
    },
    "Chainclaw":{
        "Body":"", "Carapace":"Body", "Core":"Body", "LegL":"Body", "LegR":"Body",
        "FinL":"Body", "FinR":"Body", "Tail":"Body", "ClawL":"Body", "ClawR":"Body",
        "PincerL":"ClawL", "PincerR":"ClawR", "TipL":"ClawL", "TipR":"ClawR",
    },
    "Wickveil":{
        "Body":"", "Bell":"Body", "Core":"Body", "TendrilL":"Body", "TendrilR":"Body",
        "TendrilF":"Body", "TendrilB":"Body", "Sting":"TendrilF",
    },
}
PINS = {"HookTip","TipL","TipR","Sting"}
SIZE = {"Lockwarden":(1.418,1.838,1.43),"Chainclaw":(.88,.702,.923),"Wickveil":(.798,.916,.788)}
Vec = tuple[float,float,float]


def _rotate(point,angle):
    # Unity applies Z then X then Y for Transform.localEulerAngles.
    a,b,c = map(radians,angle)
    x,y,z = point
    x,y = x*cos(c)-y*sin(c),x*sin(c)+y*cos(c)
    y,z = y*cos(a)-z*sin(a),y*sin(a)+z*cos(a)
    return (x*cos(b)+z*sin(b), y, z*cos(b)-x*sin(b))


def _rounded(v):
    return tuple(round(x,4) for x in v)


@dataclass
class Rig:
    """Root-relative forward kinematics for one packed model."""

    parent: dict[str,str]
    surfaces: dict[str,Surface]

    def world(self, joint, pose, point=ORIGIN):
        while joint:
            if joint in pose:
                point = _rotate(point,pose[joint])
            point = tuple(a+b for a,b in zip(point,self.surfaces[joint].pivot))
            joint = self.parent[joint]
        return point

    def surface(self,name):
        mesh = self.surfaces[name]
        c = self.world(name,{})
        return Surface(c,[[tuple(a+b for a,b in zip(c,p)) for p in tri] for tri in mesh.tris])

    def vertices(self,joint,pose):
        vertices = {v for tri in self.surfaces[joint].tris for v in tri}
        return [self.world(joint,pose,v) for v in vertices]

    def bounds(self):
        points = [v for key in self.surfaces for v in self.vertices(key,{})]
        return tuple((min(d),max(d)) for d in zip(*points))


def _read(model,far):
    name = model+("_Far" if far else "")
    expected = {"":"",**RIGS[model]}
    require((SOURCE/(name+".blend")).is_file(),name+" missing original")
    surfaces,materials,ao = {},set(),set()
    tris,vertices = 0,0
    with gzip.open(DATA/(name+".wpm"),"rb") as src:
        kind,count = struct.unpack("<4sI",src.read(8))
        require(kind==b"WPM3" and count==len(expected),name+" WPM header")
        for _ in range(count):
            joint,parent = _name(src),_name(src)
            require(joint not in surfaces and expected.get(joint)==parent,name+" hierarchy at "+joint)
            x,y,z,nv,length = struct.unpack("<fffII",src.read(20))
            require(length%3==0 and nv<65_536,name+" index length")
            require((nv==0 and length==0)==(not joint or joint in PINS),name+" missing geometry")
            points = []
            glow = False
            for v in VERTEX.iter_unpack(src.read(nv*VERTEX.size)):
                require(all(map(isfinite,v[:3]+v[10:12])),name+" nonfinite vertex")
                require(32700<hypot(*v[3:6])<32831,name+" normal")
                materials.add(v[9])
                ao.add(v[12])
                glow |= v[9]==13
                points.append(v[:3])
            if joint=="Core":
                require(glow,name+" core must be luminous")
            faces = []
            for ids in struct.iter_unpack("<III",src.read(length*4)):
                require(max(ids)<nv and len(set(ids))==3,name+" indices")
                tri = tuple(points[j] for j in ids)
                require(len(set(tri))==3,name+" collapsed triangle in "+joint)
                faces.append(tri)
            vertices += nv
            tris += len(faces)
            surfaces[joint] = Surface((x,y,z),faces)
        require(not src.read(1),name+" trailing data")
    require(materials<={0,1,3,9,10,11,13,14,15,16} and 13 in materials,name+" material "+str(materials))
    require(ao=={255} if far else len(ao)>48,name+" occlusion")
    rig = Rig(expected,surfaces)
    bounds = rig.bounds()
    size = tuple(b-a for a,b in bounds)
    require(dist(size,SIZE[model])<.038 and abs(bounds[1][0])<.007,name+" scale")
    require(tris<(7_200 if far else 28_000),name+" triangle budget")
    for marker in PINS & surfaces.keys():
        point = rig.world(marker,{})
        nearest = min(dist(point,p) for p in rig.vertices(expected[marker],{}))
        require(nearest<.024,name+" disconnected "+marker)
    print(name,vertices,"vertices",tris,"triangles",_rounded(size))
    return rig,tris


def _exposure(rig,armor,axis):
    pos = rig.world("Core",{})
    s,t = pos[(axis+1)%3],pos[(axis+2)%3]
    hits = {}
    for key in rig.surfaces:
        mesh = rig.surface(key)
        hits[key] = max(mesh.projected(axis,s,t),default=-10.)
    exposed = max((k for k in hits if k!=armor),key=hits.get)
    require(exposed=="Core","core hidden by "+exposed)
    if armor:
        require(hits[armor]>hits["Core"],"unshielded "+armor)
    print("Core",_rounded(pos),"reveals after",armor or "no armor")


def _report(rig,pose,joint):
    p = rig.world(joint,pose)
    print(joint,_rounded(p))
    return p


def _warden(rig):
    _exposure(rig,"Shield",2)
    _report(rig,WARDEN_GUARD,"Shield")
    high = _report(rig,WARDEN_READY,"HookTip")
    hit = _report(rig,WARDEN_SLAM,"HookTip")
    bottom = min(y for x,y,z in rig.vertices("Anchor",WARDEN_SLAM))
    print("Anchor lower edge at impact",round(bottom,5))
    require(-.002<bottom<.009,"anchor did not reach the ground")
    for pose in (WARDEN_GUARD,WARDEN_READY,WARDEN_SLAM,WARDEN_STAGGER):
        for boot in ("ShinL","ShinR"):
            clearance = min(p[1] for p in rig.vertices(boot,pose))
            require(-.006<clearance<.03,"foot below ground or floating")
    arc = []
    for i in range(11):
        keys = WARDEN_READY.keys() | WARDEN_SLAM.keys()
        pose = {k:tuple(a+(b-a)*i/10 for a,b in zip(WARDEN_READY.get(k,ORIGIN),
                                                    WARDEN_SLAM.get(k,ORIGIN))) for k in keys}
        arc.append(rig.world("HookTip",pose))
    require(all(a[1]>b[1] and dist(a,b)<.35 for a,b in zip(arc,arc[1:])),
            "discontinuous hook sweep")
    require(1.29<arc[6][2]<1.36 and .95<arc[6][1]<1.2,"hook at chest height")
    _report(rig,WARDEN_STAGGER,"Core")
    require(high[1]>1.97 and hit[2]>.79,"anchor travel")


def _claw(rig):
    _exposure(rig,"Carapace",1)
    raised = _report(rig,CLAW_WARN,"TipR")
    left = _report(rig,CLAW_STRIKE,"TipL")
    right = _report(rig,CLAW_STRIKE,"TipR")
    require(raised[1]-right[1]>.166 and left[0]<0<right[0],"pincer travel")
    require(abs(left[0]+right[0])<.001 and .48<left[2]<.52,"asymmetric snap")


def _veil(rig):
    _exposure(rig,None,2)
    tip = _report(rig,VEIL_OPEN,"Sting")
    other = _report(rig,VEIL_PULSE,"Sting")
    require(tip[2]>other[2]+.1,"discharge stroke")
    require(other[1]>-.015 and tip[1]>.2,"stinger clearance")


def main():
    for model,test in (("Lockwarden",_warden),("Chainclaw",_claw),("Wickveil",_veil)):
        first,near_faces = _read(model,False)
        second,far_faces = _read(model,True)
        require(far_faces<.31*near_faces,"ineffective far mesh "+model)
        for joint in first.surfaces:
            require(first.surfaces[joint].pivot==second.surfaces[joint].pivot,model+" LOD rig")
        for rig in (first,second):
            test(rig)
    print("UNDERTOW WPM PASS")


if __name__=="__main__":
    main()
