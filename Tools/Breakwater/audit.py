"""Read the baked WPM3 files and exercise their movement in Unity coordinates."""
from __future__ import annotations

import gzip
import struct
import sys
from math import cos, dist, hypot, isfinite, radians, sin
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"Shipwright"))

from check import Surface, VERTEX, _name, require

ROOT = HERE.parents[1]
DATA = ROOT/"Assets"/"Resources"/"Models"
SOURCE = ROOT/"ArtSource"/"Breakwater"
ORIGIN = (0,0,0)
JOINTS = {
    "Drawbridge":{"Lift":(0,0,-2)},
    "ChainGate":{"Gate":ORIGIN, "GearL":(-1.731,4.395,.638), "GearR":(1.731,4.395,.638),
                 "PileL":(-1.839,0,0), "PileR":(1.839,0,0), "Winch":(0,4.4,.423),
                 "LineL":(-1.47,4.4,.268), "LineR":(1.47,4.4,.268)},
    "CausewayBeam":{},
    "TidePump":{"Wheel":(.142,1.033,.463)},
    "Beacon":{"Lantern":(0,4.502,0)},
    "PierHead":{"Winch":(1.426,0,1.397)},
}


def _points(mesh):
    return {p for tri in mesh.tris for p in tri}


def _bounds(mesh):
    return tuple((min(d),max(d)) for d in zip(*_points(mesh)))


def _size(mesh):
    return tuple(b-a for a,b in _bounds(mesh))


def _parse(path, *, project_asset=True):
    name = path.stem
    groups = {}
    finishes,shading = set(),set()
    with gzip.open(path,"rb") as packed:
        kind,n = struct.unpack("<4sI",packed.read(8))
        require(kind==b"WPM3" and 0<n<=12,name+" WPM3 header")
        for _ in range(n):
            key,parent = _name(packed),_name(packed)
            require(not parent and key not in groups,name+" joint tree")
            x,y,z,num,length = struct.unpack("<fffII",packed.read(20))
            pivot = (x,y,z)
            require(length%3==0 and (not project_asset or num<32_000 and length<=24_000),name+" mesh budget")
            require(not project_asset or num>0 and length>0,name+" empty joint")
            verts = []
            for v in VERTEX.iter_unpack(packed.read(VERTEX.size*num)):
                require(all(map(isfinite,v[:3]+v[10:12])),name+" non-finite attribute")
                require(32700<hypot(*v[3:6])<32831,name+" vertex normals")
                finishes.add(v[9])
                shading.add(v[12])
                verts.append(tuple(a+b for a,b in zip(v,pivot)))
            tris = []
            for ids in struct.iter_unpack("<III",packed.read(4*length)):
                require(max(ids)<num and len(set(ids))==3,name+" indices")
                tri = tuple(verts[i] for i in ids)
                require(not project_asset or len(set(tri))==3,name+" collapsed face")
                tris.append(tri)
            groups[key] = Surface(pivot,tris)
        require(not packed.read(1),name+" trailing bytes")
    if project_asset:
        require(finishes<={1,3,6,7,9,10,13} and len(shading)>10,name+" Enamel or AO")
    return groups


def _read(name):
    require((SOURCE/(name+".blend")).is_file(),name+" editable source")
    groups = _parse(DATA/"Breakwater"/(name+".wpm"))
    expected = {"":ORIGIN,**JOINTS[name]}
    require(groups.keys()==expected.keys(),name+" unexpected joint")
    for key,pivot in expected.items():
        require(dist(groups[key].pivot,pivot)<.00001,name+" pivot "+key)
    whole = Surface(ORIGIN,[tri for mesh in groups.values() for tri in mesh.tris])
    width,height,depth = _size(whole)
    require(len(whole.tris)<8_000,name+" triangle budget")
    span = 2 if name=="TidePump" else 4
    require(abs(width-span)<.0002,name+" X footprint")
    require(abs(depth-span)<.0002 if name!="ChainGate" else depth<1.4,name+" Z footprint")
    print(name,len(whole.tris),"tris",len(groups)-1,"joints",*(round(d,4) for d in (width,height,depth)))
    return groups,whole


def _walkable(mesh,half):
    mesh.empty((-half,half),(.009,2.1),(-2,2))
    for x in (-half,-.303,.137,.733,half):
        for z in (-1.986,-1.477,-.674,-.112,.171,.88,1.656,1.982):
            surface = max(mesh.projected(1,z,x),default=-1)
            require(-.002<surface<.008,f"bad walking surface ({x},{z}) at {surface}")


def crossings():
    parts,closed = _read("Drawbridge")
    _walkable(closed,1.37)
    a = radians(-78)
    def lift(p):
        x,y,z = p
        return (x,y*cos(a)-(z+2)*sin(a),y*sin(a)+(z+2)*cos(a)-2)
    moving = [[lift(p) for p in tri] for tri in parts["Lift"].tris]
    opened = Surface(ORIGIN,parts[""].tris+moving)
    opened.empty((-2.1,2.1),(-3,2.4),(-.93,2))
    require(3.89<_bounds(opened)[1][1]<3.98,"lifted bridge height")
    _,path = _read("CausewayBeam")
    _walkable(path,1.815)
    parts,pier = _read("PierHead")
    _walkable(pier,.914)
    x,_,z = parts["Winch"].pivot
    radius = max(hypot(u-x,w-z) for u,v,w in _points(parts["Winch"]))
    require(radius<.505 and x-radius>.914,"capstan swing")


def gate():
    groups,_ = _read("ChainGate")
    blade = groups["Gate"]
    _,(bottom,top),depth = _bounds(blade)
    require(dist((bottom,top),(-3,1.18))<.0001 and max(map(abs,depth))<.33,"gate lift range")
    for name,mesh in groups.items():
        if name in ("Gate","LineL","LineR"):
            continue
        mesh.empty((-1.676,1.676),(-3,4.022),(-1,1))
    groups[""].empty((-1.698,1.698),(-3,6.58),(-.189,.189))
    for x in (-1.656,-1.033,-.325,0,.663,1.312,1.672):
        for y in (-2.918,-2.33,-1.12,-.301,0,.703,1.139):
            require(any(blade.projected(2,x,y)),"gate board gap")
    for side in ("L","R"):
        require(dist(_bounds(groups["Pile"+side])[1],(-3,0))<.00001,"extendible pile")
        low,high = _bounds(groups["Line"+side])[1]
        for i in range(21):
            travel = 5.4*i/20
            lower_end = high+(low-high)*(1-travel/6.9)
            require(abs(lower_end-(-2.5+travel))<.00001,"disconnected fall")
    require(abs(bottom+5.4-2.4)<.0001,"full lift headroom")


def machinery():
    parts,tower = _read("Beacon")
    require(dist(_bounds(tower)[1],(0,6))<.00001,"tower height")
    lens = parts["Lantern"]
    require(max(hypot(x,z) for x,y,z in _points(lens))<.779,"lamp rotation")
    parts,pump = _read("TidePump")
    require(_bounds(pump)[1][0]==0,"pump feet")
    wheel = parts["Wheel"]
    x,y,_ = wheel.pivot
    radius = max(hypot(u-x,v-y) for u,v,w in _points(wheel))
    require(y-radius>.16 and x+radius<1,"wheel rotation")
    print(f"Pump moving radius {radius:.4f}, wheel bottom {y-radius:.4f}")


def skiff():
    groups = _parse(DATA/"Harbor"/"Skiff.wpm",project_asset=False)
    radius = max(abs(x) for x,y,z in _points(groups[""]))
    neutral,folded = radius,radius
    for name,angle in (("OarR",78),("OarL",-78)):
        part = groups[name]
        x,_,z = part.pivot
        a = radians(angle)
        for u,v,w in _points(part):
            neutral = max(neutral,abs(u))
            folded = max(folded,abs(x+(u-x)*cos(a)+(w-z)*sin(a)))
    require(folded*.84<1.42,"skiff clearance at the bridge centreline offset")
    print(f"Skiff 0.84 half-width hull {radius*.84:.3f}, neutral {neutral*.84:.3f}, furled {folded*.84:.3f}")


if __name__=="__main__":
    crossings()
    gate()
    machinery()
    skiff()
    print("BREAKWATER PASS")
