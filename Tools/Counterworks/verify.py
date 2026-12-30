"""Check saved WPM3 meshes and gameplay poses in Unity coordinates, with no editor."""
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
DATA = ROOT/"Assets"/"Resources"/"Models"/"Counterworks"
SOURCE = ROOT/"ArtSource"/"Counterworks"
sys.path.insert(0,str(HERE.parent/"Shipwright"))

from check import Surface, VERTEX, _name, require
from motion import HEIGHT, LENGTH, NOCK, PULL, RAKE, REACH, SPAN, bow_angles, rubble

ZERO = (0.,0.,0.)
EXPECTED = {
    "PracticePost":{"Body":"","Shield":"Body","Hit":"Shield"},
    "NetDerrick":{"Sheave":"","Drum":"","Rope":"","Tail":"Load","Load":"","Cut":"Rope","Hitch":"Tail","Recovery":"Rope","Impact":"Load"},
    "FractureWall":{**{f"Chunk{k}":"" for k in range(12)},"Breach":""},
    "EmberPan":{"Flame":"","Ignite":""},
    "StormArbalest":{"Yaw":"","Pitch":"Yaw","Guide":"Pitch","Muzzle":"Pitch","Winch":"Pitch",
                     "Latch":"Pitch","Bolt":"Latch","Tether":"Bolt","Tip":"Bolt",
                     "LimbL":"Pitch","LimbR":"Pitch","StringL":"Latch","StringR":"Latch",
                     "NotchL":"LimbL","NotchR":"LimbR"},
    "CableBolt":{"Tip":"","Tether":""},
}
LOCATORS = {"Hit","Cut","Hitch","Impact","Breach","Ignite","Guide","Muzzle","Tip","Tether","NotchL","NotchR"}


def _rounded(v):
    return tuple(round(x,4) for x in v)


def _bounds(points):
    return tuple((min(d),max(d)) for d in zip(*points))


def _rotate(pt,angles):
    x,y,z = pt
    a,b,c = map(radians,angles)
    x,y = x*cos(c)-y*sin(c),x*sin(c)+y*cos(c)
    y,z = y*cos(a)-z*sin(a),y*sin(a)+z*cos(a)
    return x*cos(b)+z*sin(b),y,z*cos(b)-x*sin(b)


def _add(a,b):
    return tuple(x+y for x,y in zip(a,b))


@dataclass
class Pack:
    name: str
    skin: dict[str,Surface]

    def position(self,key,point=ZERO,angles=None,delta=None):
        while key:
            if angles and key in angles:
                point = _rotate(point,angles[key])
            point = _add(point,self.skin[key].pivot)
            if delta and key in delta:
                point = _add(point,delta[key])
            key = EXPECTED[self.name][key]
        return point

    def points(self,key,angles=None,delta=None):
        p = {v for tri in self.skin[key].tris for v in tri}
        return [self.position(key,v,angles,delta) for v in p]

    def at(self,key,expected):
        require(dist(self.position(key),expected)<.00001,self.name+" marker "+key)


def read(name):
    expected = {"":"",**EXPECTED[name]}
    require((SOURCE/(name+".blend")).is_file(),name+" missing editable source")
    path = DATA/(name+".wpm")
    skin = {}
    luminous = set()
    with gzip.open(path,"rb") as stream:
        tag,count = struct.unpack("<4sI",stream.read(8))
        require(tag==b"WPM3" and count==len(expected),name+" group count")
        for k in range(count):
            key,parent = _name(stream),_name(stream)
            x,y,z,n,indices = struct.unpack("<fffII",stream.read(20))
            require(expected.get(key)==parent and key not in skin,name+" invalid parent "+key)
            require(indices%3==0 and n<65536,name+" index count "+key)
            marker = key in LOCATORS or (key=="" and name=="FractureWall")
            require(marker==(n==0 and indices==0),name+" missing mesh "+key)
            points = []
            for v in VERTEX.iter_unpack(stream.read(n*VERTEX.size)):
                require(all(map(isfinite,v[:3]+v[10:12])),name+" invalid number")
                require(32724<hypot(*v[3:6])<32807,name+" bad normal "+key)
                require(0<v[9]<30,name+" unregistered material")
                if v[9]==13:
                    luminous.add(key)
                points.append(v[:3])
            tris = []
            for tri in struct.iter_unpack("<III",stream.read(4*indices)):
                require(max(tri)<n,name+" out of range")
                a,b,c = (points[i] for i in tri)
                require(len({a,b,c})==3,name+" collapsed triangle "+key)
                tris.append((a,b,c))
            skin[key] = Surface((x,y,z),tris)
        require(not stream.read(1),name+" trailing data")
    pack = Pack(name,skin)
    tris = sum(len(m.tris) for m in skin.values())
    require(tris<=10000,name+" triangle budget")
    bounds = _bounds(p for key in skin for p in pack.points(key))
    size = _rounded(b-a for a,b in bounds)
    if name!="CableBolt":
        require(abs(bounds[1][0])<.00001,name+" not seated")
    if name=="EmberPan":
        require(luminous=={"Flame"},"emission outside the flame layer")
    print(name, "tris", tris, "meshes",sum(bool(m.tris) for m in skin.values()),
          "bounds",list(map(_rounded,bounds)),"dimensions",size,"bytes",path.stat().st_size)
    for key,mesh in skin.items():
        if key:
            print(" ",key,"under",expected[key] or "root","local",_rounded(mesh.pivot),
                  "abs",_rounded(pack.position(key)),len(mesh.tris))
    return pack


def _post(pack):
    pack.at("Hit",(0,.953,.405))
    pack.at("Body",(0,.408,0))
    pack.at("Shield",(0,.953,.26))
    for t in range(21):
        u = (t-10)/10
        pose = {"Body":(-15*u,8*u,-8*u),"Shield":(-11*u,-13*u,6.5*u)}
        lowest = min(v[1] for v in pack.points("Shield",pose))
        require(lowest>.4,"shield through the pedestal")
        require(min(v[1] for v in pack.points("Body",pose))>.31,"body through braces")
    print("Recoil limits OK, 21 poses")


def _chain(pack):
    pack.at("Cut",(0,3.41,0))
    pack.at("Impact",(0,1.92,0))
    pack.skin[""].empty((-1.44,1.44),(0,1.91),(-.34,.34))
    a,b = pack.points("Rope"),pack.points("Tail")
    require(abs(min(p[1] for p in a)-3.41)<1e-5 and abs(max(p[1] for p in b)-3.41)<1e-5,"cut misaligned")
    for i in range(17):
        t = (i/16)**2
        delta = {"Load":(0,-1.92*t,0)}
        pose = {"Tail":(85*t,0,0)}
        load = pack.points("Load",pose,delta)
        base = min(p[1] for p in load)
        pin = pack.position("Impact",angles=pose,delta=delta)
        require(abs(base-pin[1])<.00001 and base>-.00001,"bad landing")
        tail = pack.points("Tail",pose,delta)
        require(max(p[1] for p in tail)<3.41001,"upper and lower line overlap")
        require(max(abs(p[0]) for p in load)<.55 and max(abs(p[2]) for p in load)<.55,
                "load outside collision allowance")
        tip = pack.position("Recovery",(0,-.206-1.92*t,0))
        hitch = pack.position("Hitch",delta=delta)
        require(dist(tip,hitch)<.00001,"recovery line misses hitch")
    print("Rope, headroom, impact and recovery OK, 17 poses")


def _wall(pack):
    pack.at("Breach",(0,1.346,.201))
    closed,fallen = [],[]
    for i in range(12):
        key = f"Chunk{i}"
        pivot = pack.position(key)
        mesh = pack.skin[key]
        closed.extend(tuple(_add(v,pivot) for v in tri) for tri in mesh.tris)
        x,z,a,b,c = rubble(i)
        angle = (a,b,c)
        ground = -min(_rotate(v,angle)[1] for tri in mesh.tris for v in tri)
        require(.16<ground<.28,"implausible rubble depth")
        print("  settle",key,_rounded((x,ground,z)),angle)
        fallen.extend(tuple(_add(_rotate(v,angle),(x,ground,z)) for v in tri) for tri in mesh.tris)
    bounds = _bounds(v for tri in closed for v in tri)
    require(_rounded(bounds[0])==(-1.8,1.8) and _rounded(bounds[1])==(0,2.8),"wall dimensions")
    Surface(ZERO,fallen).empty((-.56,.56),(0,2.35),(-.79,.79))
    section = Surface(ZERO,closed)
    for x in (-1.573,-.762,-.265,.365,.84,1.44):
        for h in (.272,.627,1.033,1.605,2.148,2.553):
            require(any(section.projected(2,x,h)),"open wall "+str((x,h)))
    print("12 settled bodies, 36 closed-wall rays and 1.12 m clear passage OK")


def _bow(pack,flight):
    pack.at("Guide",(0,1.059,.862))
    pack.at("Muzzle",(0,HEIGHT,.862))
    pack.at("Latch",(0,HEIGHT,NOCK))
    pack.at("Tip",(0,HEIGHT,NOCK+REACH))
    for key in ("Tip","Tether"):
        require(dist(pack.skin[key].pivot,flight.skin[key].pivot)<.00001,"airborne anchor mismatch")
    def verts(m):
        return {tuple(round(x,4) for x in p) for tri in m.tris for p in tri}
    require(verts(pack.skin["Bolt"])==verts(flight.skin[""]),"airborne bolt differs")
    maximum = 0.
    for k in range(41):
        t = k/40
        arm,line = bow_angles(t)
        angles = {"Yaw":(0,60*t-30,0),"Pitch":(10-28*t,0,0)}
        delta = {"Latch":(0,0,-PULL*t)}
        for side,s in (("L",-1),("R",1)):
            angles["Limb"+side] = (0,s*arm,0)
            angles["String"+side] = (0,s*line,0)
            nock = pack.position("Latch",angles=angles,delta=delta)
            end = pack.position("String"+side,(s*SPAN,0,RAKE),angles,delta)
            slot = pack.position("Notch"+side,angles=angles,delta=delta)
            maximum = max(maximum,dist(end,slot),abs(dist(slot,nock)-LENGTH))
            require(min(dist(v,end) for v in pack.points("String"+side,angles,delta))<.013,
                    "string stops short")
        if k%10==0:
            print(f"  draw {t:.2f} Latch z {NOCK-PULL*t:.5f} LimbR y {arm:.5f} StringR y {line:.5f}")
    require(maximum<.00001,"line stretched")
    print(f"41 draw and tracking poses OK, maximum chord error {maximum:.8f} m, bolt transfer OK")


def main():
    models = {name:read(name) for name in EXPECTED}
    _post(models["PracticePost"])
    _chain(models["NetDerrick"])
    _wall(models["FractureWall"])
    models["EmberPan"].at("Ignite",(0,.928,.324))
    _bow(models["StormArbalest"],models["CableBolt"])
    print("COUNTERWORKS PASS")


if __name__=="__main__":
    main()
