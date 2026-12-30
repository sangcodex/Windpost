"""Inspect imported coordinates, level joins and openings directly in Unity WPM3 data."""
from __future__ import annotations

import gzip
import math
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "Assets" / "Resources" / "Models" / "Shipwright"
SOURCE = ROOT / "ArtSource" / "Shipwright"
VERTEX = struct.Struct("<fffhhhBBBBeeBB")
WALLS = tuple(a+b for a in ("Stone","Oak") for b in ("Panel","Window","Door"))
FORTS = ("SquareTower","RoundTower","Battlement")
FLOORS = ("OakFloor","StoneFloor")
CATALOG = WALLS + FORTS + FLOORS + ("Gable","OakPillar","OakStair","OakRail")
Vec = tuple[float, float, float]
Tri = tuple[Vec,Vec,Vec]


def require(ok: bool, why: str):
    if not ok:
        raise ValueError(why)


def _name(data: BinaryIO) -> str:
    length, = struct.unpack("<H",data.read(2))
    return data.read(length).decode("utf-8")


@dataclass
class Surface:
    """Unity-space triangle set. Example: read_model("OakDoor")["Door"].pivot."""

    pivot: Vec
    tris: list[Tri]

    def projected(self,axis,u,v):
        # Orthographic segment test in a wound 2D triangle. Double-sided,
        # as in the Enamel material. This checks openings in the packed mesh.
        a,b = (axis+1)%3,(axis+2)%3
        for p,q,r in self.tris:
            x0,y0 = p[a],p[b]
            x1,y1,x2,y2 = q[a]-x0,q[b]-y0,r[a]-x0,r[b]-y0
            det = x1*y2-x2*y1
            if abs(det)<1.e-10:
                continue
            s = ((u-x0)*y2-(v-y0)*x2)/det
            if s<-.00001 or s>1.00001:
                continue
            t = ((v-y0)*x1-(u-x0)*y1)/det
            if t>=-.00001 and s+t<=1.00001:
                yield p[axis]+s*(q[axis]-p[axis])+t*(r[axis]-p[axis])

    def empty(self, x_range, y_range, z_range):
        for tri in self.tris:
            if all(max(d)>a+.00001 and min(d)<b-.00001
                   for d,(a,b) in zip(zip(*tri),(x_range,y_range,z_range))):
                raise ValueError(f"clearance interrupted {tri}")


def read_model(name: str) -> dict[str, Surface]:
    surfaces = {}
    materials, occlusion = set(),set()
    count_tris = 0
    with gzip.open(MODELS / f"{name}.wpm","rb") as src:
        kind,count = struct.unpack("<4sI",src.read(8))
        door = name.endswith("Door")
        require(kind==b"WPM3" and count==(2 if door else 1),f"{name} header")
        for _ in range(count):
            joint,parent = _name(src),_name(src)
            require(not parent and joint in ("","Door") and joint not in surfaces,name+" hierarchy")
            x,y,z,nv,length = struct.unpack("<fffII",src.read(20))
            pivot = (x,y,z)
            require(0<nv<32_000 and 0<length<=18_000 and length%3==0,name+" budget")
            vertices = []
            for item in VERTEX.iter_unpack(src.read(nv*VERTEX.size)):
                require(all(map(math.isfinite,item[:3]+item[10:12])),name+" nonfinite vertex")
                require(32700<math.hypot(*item[3:6])<32831,name+" normal")
                occlusion.add(item[12])
                materials.add(item[9])
                vertices.append(tuple(q+c for q,c in zip(item[:3],pivot)))
            tris = []
            for ids in struct.iter_unpack("<III",src.read(length*4)):
                require(max(ids)<nv and len(set(ids))==3,name+" indices")
                tri = tuple(vertices[k] for k in ids)
                require(len(set(tri))==3,name+" collapsed face")
                tris.append(tri)
            count_tris += len(tris)
            surfaces[joint] = Surface(pivot,tris)
        require(not src.read(1),name+" trailing data")
    require(materials<={1,3,6,7,9,10,13} and len(occlusion)>8,name+f" material or AO {materials}")
    require(count_tris<=6000,name+" triangle budget")
    coords = [p for mesh in surfaces.values() for tri in mesh.tris for p in tri]
    lo,hi = (tuple(map(f,zip(*coords))) for f in (min,max))
    require(math.dist(surfaces[""].pivot,(0,0,0))<1.e-6,name+" origin")
    size = tuple(b-a for a,b in zip(lo,hi))
    print(name,count_tris,"tris",*(round(f,4) for f in size))
    if name in WALLS:
        require(abs(size[0]-4)<.001 and abs(size[1]-3)<.001 and abs(lo[1])<.001
                and size[2]<.34,name+" wall extents")
    else:
        limits = {
            "Gable":((4,1.729,4),0), "OakPillar":((.25,3,.25),0),
            "OakRail":((4,1,.16),0), "OakStair":((1.92,4.058,4),0),
            **{k:((4,.16,4),-.16) for k in FLOORS},
            **{k:((4,4.0885,4),-.16) for k in FORTS},
        }
        expected,lower = limits[name]
        require(math.dist(size,expected)<.005 and abs(lo[1]-lower)<.0001,name+" extents")
    return surfaces


def _wall(name, surfaces):
    main = surfaces[""]
    door = "Door" in surfaces
    if door:
        main.empty((-.825,.825),(0,2.26),(-.2,.2))
        leaf = surfaces["Door"]
        pivot = leaf.pivot
        require(math.dist(pivot,(-.825,0,.055))<.0001,name+" hinge")
        for x in (-.75,-.21,.47,.78):
            for y in (.082,1.471,2.13):
                require(any(leaf.projected(2,x,y)),name+" door leaf")
        a = math.radians(-95)
        reach = 0
        for tri in leaf.tris:
            for x,y,z in tri:
                q = (x-pivot[0])*math.cos(a)+(z-pivot[2])*math.sin(a)+pivot[0]
                reach = max(reach,-(x-pivot[0])*math.sin(a)+(z-pivot[2])*math.cos(a)+pivot[2])
                require(q<=-.82499,name+f" leaf in doorway at {q}")
        require(1.63<reach<1.74,name+" opening arc")
    if name.endswith("Window"):
        for s in (-1,1):
            require(not list(main.projected(2,.39*s,1.349)),name+" view blocked")
    # Include a line just above finished flooring. First-pass toe holes showed up
    # under the jamb of the oak window, not from a normal walk-through angle.
    for x in (-1.991,-1.857,-1.286,-.924,-.849,-.239,.154,.811,.87,.982,1.426,1.73):
        for y in (.013,.093,.467,.736,1.038,1.619,2.111,2.286,2.526,2.814,2.98):
            if abs(x)<.825 and ((door and y<2.26) or (name.endswith("Window") and .85<y<2.26)):
                continue
            require(list(main.projected(2,x,y)),f"{name} light leak at {x}/{y}")


def verify() -> None:
    require({f.stem for f in MODELS.glob("*.wpm")}==set(CATALOG),"unexpected baked set")
    require({f.stem for f in SOURCE.glob("*.blend")}==set(CATALOG),"unexpected source set")
    for name in CATALOG:
        surfaces = read_model(name)
        main = surfaces[""]
        if name in WALLS:
            _wall(name,surfaces)
        if name in FLOORS:
            for x,z in ((.031,-1.231),(-1.327,-.97),(.69,1.871)):
                require(abs(max(main.projected(1,z,x)))<=.006,name+" unfinished deck")
        if name in FORTS:
            for x,z in ((0,0),(.71,.234),(-1.234,-.137)):
                h = sorted({round(v,5) for v in main.projected(1,z,x)})
                require(abs(h[-1]-3)<.001 and abs(h[-2])<.001,name+" usable floor")
            if name!="Battlement":
                main.empty((-.825,.825),(.001,2.26),(1.48,2.07))
                main.empty((-1.02,1.02),(3.001,4.1),(-2.01,-1.7))
            else:
                main.empty((-2,2),(.001,2.8),(-1.61,1.61))
        if name=="OakStair":
            for j in range(16):
                target = 3*(j+1)/16
                for x in (-.701,.021,.7):
                    top = max(main.projected(1,-1.875+j*.25,x))
                    require(abs(top-target)<.0006,f"stair {j} height {top}")
        if name=="Gable":
            for z in (-1.88,.047,1.821):
                require(max(main.projected(1,z,.015))>1.68,"ridge direction")
    print("SHIPWRIGHT_WPM_OK",len(CATALOG),"modules, 16 treads, 2 hinged openings")


if __name__=="__main__":
    verify()
