"""Measure packed WPM3 geometry, closed gloves, belt mounts and occupied rests."""
from __future__ import annotations

import gzip
import itertools
import struct
from dataclasses import dataclass
from math import hypot, isfinite
from pathlib import Path

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from check import VERTEX, _name, require
from fitting import BELT, HOLDS, IDENTITY, LEAN, STYLES, ZERO, rack_mount, rotation, sleeve
from layout import SEALS, SLOTS


def xyz(v):
    return tuple(round(x,5) for x in v)


@dataclass
class Section:
    parent: str
    location: Vector
    vertices: list[Vector]
    faces: list[tuple[int,int,int]]
    glow: bool
    finishes: list[int]


@dataclass
class Mesh:
    points: list[Vector]
    triangles: list[tuple[int,int,int]]

    def tree(self):
        return BVHTree.FromPolygons(self.points,self.triangles,all_triangles=True)

    def shifted(self,p):
        return Mesh([v+p for v in self.points],self.triangles)

    def bounds(self):
        return [(round(min(c),5),round(max(c),5)) for c in zip(*self.points)]


class Rig:
    """Read actual packed local pivots, independent of Blender's bind pose."""

    def __init__(self,root,key):
        path = root/"Assets"/"Resources"/"Models"/(key+".wpm")
        self.offsets = {}
        self.parts = {}
        self.key = key
        primary = key.startswith("Tidemarks/")
        with gzip.open(path,"rb") as data:
            tag,nodes = struct.unpack("<4sI",data.read(8))
            require(tag==b"WPM3",key+" header")
            for i in range(nodes):
                name,parent = _name(data),_name(data)
                x,y,z,nv,ni = struct.unpack("<fffII",data.read(20))
                require(name not in self.parts and ni%3==0,key+" group "+name)
                self.offsets[name] = Vector((x,y,z))
                points,finishes = [],[]
                glow = False
                for v in VERTEX.iter_unpack(data.read(nv*VERTEX.size)):
                    if primary:
                        require(32720<hypot(*v[3:6])<32813,key+" bad normal")
                        require(all(map(isfinite,v[:3]+v[10:12])),key+" nonfinite vertex")
                        require(0<v[9]<30,key+" unregistered finish")
                    glow |= v[9]==13
                    points.append(Vector(v[:3]))
                    finishes.append(v[9])
                triangles = list(struct.iter_unpack("<III",data.read(ni*4)))
                if primary:
                    for tri in triangles:
                        require(max(tri)<nv and len(set(tri))==3,key+" invalid index")
                        a,b,c = (points[j] for j in tri)
                        require((a-b).cross(c-b).length>1e-11,key+" degenerate face "+name)
                self.parts[name] = Section(parent,self.offsets[name],points,triangles,glow,finishes)
            require(not data.read(1),key+" trailing data")
        if primary:
            require((root/"ArtSource"/(key+".blend")).is_file(),key+" missing source")
            body = self.surface()
            print(key,"bounds",body.bounds(),"faces",len(body.triangles),"bytes",path.stat().st_size)
            require(len(body.triangles)<9300,key+" triangle budget")
            for k,m in self.parts.items():
                if k:
                    print(" ",k,"under",m.parent or "root",xyz(m.location),len(m.faces),"lit" if m.glow else "")

    def frame(self,key,pose):
        if not key:
            return ZERO,IDENTITY
        part = self.parts[key]
        p,r = self.frame(part.parent,pose)
        return p+r@part.location,r@pose.get(key,IDENTITY)

    def surface(self,select=None,pose=None,where=ZERO,basis=IDENTITY):
        points,faces = [],[]
        for key,part in self.parts.items():
            if not part.faces or (select is not None and key not in select):
                continue
            p,r = self.frame(key,pose or {})
            p,r = where+basis@p,basis@r
            idx = len(points)
            points.extend(p+r@v for v in part.vertices)
            faces.extend((a+idx,b+idx,c+idx) for a,b,c in part.faces)
        return Mesh(points,faces)


def _collisions(name,mesh,other,failures):
    hits = mesh.tree().overlap(other.tree())
    if hits:
        first,second = hits[0]
        failures.add(name+" ("+str(len(hits))+") "+
                     str(xyz(mesh.points[mesh.triangles[first][0]]))+" "+
                     str(xyz(other.points[other.triangles[second][0]])))


def _wheel(wheel):
    lamps = {"Lamp"+str(i) for i in range(7)}
    require(lamps=={k for k,m in wheel.parts.items() if m.glow},"uncontrolled light on wheel")
    require(all(wheel.parts[k].parent=="Rotor" for k in lamps),"lamps not following rotor")
    require(wheel.parts["Rotor"].parent=="Hilt","rotor not centred on hilt")
    moving = wheel.surface(lamps|{"Rotor"})
    r = [hypot(p.x,p.y) for p in moving.points]
    require(.31<=max(r)<=.345 and min(r)>.15,"wheel diameter or hub clearance")
    hilt = wheel.surface({"Hilt"})
    # Only leather may enter the hand volume. Measure to full triangles, not just corners.
    finish = wheel.parts["Hilt"].finishes
    ornaments = [tri for tri in hilt.triangles if finish[tri[0]]!=16]
    gap = Mesh(hilt.points,ornaments).tree().find_nearest(ZERO)[3]
    require(gap>.105,"ornament crosses the grip clearance")
    fixed = hilt.tree()
    for j in range(24):
        current = wheel.surface(lamps|{"Rotor"},pose={"Rotor":rotation(z=j*360/168)})
        hits = current.tree().overlap(fixed)
        if hits:
            contact = current.points[current.triangles[hits[0][0]][0]]
            raise ValueError(f"Rotor contacts hilt at {j} {len(hits)} {xyz(contact)}")
    reach = wheel.frame("Tip",{})[0]
    require(abs(hypot(reach.x,reach.y)-max(r))<1e-5,"contact marker radius")
    print("Wheel diameter",round(2*max(r),5),"ornaments clear",round(gap,6),
          "moving inner radius",round(min(r),5))


def _stand(rack,items,problems):
    require({k for k,m in rack.parts.items() if m.glow}=={"Light"},"uncontrolled display light")
    stand = rack.surface()
    rests = stand.tree()
    placed = {}
    for slot,(model,_,_) in SLOTS.items():
        p,r = rack_mount(slot)
        require((p-rack.offsets[slot]).length<1e-5,"bad stand socket "+slot)
        placed[slot] = items[model].surface(where=p,basis=r)
        _collisions("rack "+slot,placed[slot],stand,problems)
        # The shield rim crosses the rest at edge midpoints. A vertex distance
        # alone overestimates the gap. Drop each item to the first contact.
        for half_mm in range(1,17):
            down = half_mm*.0005
            settled = placed[slot].shifted(Vector((0,-down,0)))
            if rests.overlap(settled.tree()):
                print("Seat after displacement",slot,round(down,5))
                break
        else:
            problems.add("No support within 8 mm for "+slot)
    for a,b in itertools.combinations(placed,2):
        _collisions(a+" x "+b,placed[a],placed[b],problems)
    wheel = items["Tidemarks/ReturnWheel"]
    for i in range(1,8):
        sample = wheel.surface(pose={"Rotor":rotation(z=360*i/56)},where=rack.offsets["Wheel"])
        _collisions("turning wheel",sample,stand,problems)
    print("Loaded rack",Mesh([v for s in (stand,*placed.values()) for v in s.points],[]).bounds())


def _fit(actor,wheel,items,failures):
    closest = 1.
    lowest = 1.
    glove = {k for k in actor.parts if k.startswith(("HandR","ThumbR","DigitR","TipR"))}
    for i,target in enumerate(HOLDS):
        p,pose = sleeve(actor.offsets,target)
        center,turn = actor.frame("HandR",pose)
        require((center+turn@Vector((.014,-.075,.02))-p).length<1e-5,"wrist mismatch")
        actor_mesh = actor.surface(pose=pose)
        body = actor_mesh.tree()
        hand = actor.surface(glove,pose=pose)
        hilt = wheel.surface({"Hilt"},where=p)
        _collisions(actor.key+" glove on grip",hand,hilt,failures)
        for key in ("DigitR0","DigitR1","DigitR2","DigitR3","ThumbR"):
            digit = actor.surface({key},pose=pose)
            grip = hilt.tree()
            near = min(grip.find_nearest(v)[3] for v in digit.points)
            closest = min(closest,near)
            if near>.006:
                failures.add(f"{actor.key} loose {key} {near:.6f}")
        for j in range(5):
            moving = wheel.surface(pose={"Rotor":rotation(z=j*360/35)},where=p)
            hits = moving.tree().overlap(body)
            if hits:
                point = moving.points[moving.triangles[hits[0][0]][0]]
                failures.add(f"{actor.key} hold {i} intersects {len(hits)} at {xyz(point)}")
                break
            if j==0:
                metal = [v for v in moving.points if (v-p).length>.105]
                nearest = min(body.find_nearest(v)[3] for v in metal)
                lowest = min(lowest,nearest)
    print("Grip",actor.key,"finger clearance",round(closest,5),"other parts",round(lowest,5))
    target = HOLDS[0]
    p,pose = sleeve(actor.offsets,(-target[0],target[1],target[2]),right=False)
    _collisions(actor.key+" left hold",wheel.surface(where=p),actor.surface(pose=pose),failures)
    mount = actor.frame("Spine",{})[0]+BELT
    at_rest = actor.surface().tree()
    for model in SEALS:
        seal = items["Tidemarks/"+model]
        for pitch in (LEAN-7,LEAN,LEAN+7):
            piece = seal.surface(where=mount,basis=rotation(x=pitch))
            hits = piece.tree().overlap(at_rest)
            if hits:
                point = piece.points[piece.triangles[hits[0][0]][0]]
                failures.add(f"{actor.key} {model} {pitch} intersects {len(hits)} at {xyz(point)}")


def run(root: Path):
    failures = set()
    items = {model:Rig(root,model) for model,_,_ in SLOTS.values()}
    rack = Rig(root,"Tidemarks/ArmoryStand")
    wheel = items["Tidemarks/ReturnWheel"]
    _wheel(wheel)
    _stand(rack,items,failures)
    for style in STYLES:
        for detail in ("","_Far"):
            _fit(Rig(root,"Hunters/"+style+detail),wheel,items,failures)
    for issue in sorted(failures):
        print("ISSUE",issue)
    require(not failures,"Tidemarks contact issues: "+str(len(failures)))
    print("TIDEMARKS PASS")
