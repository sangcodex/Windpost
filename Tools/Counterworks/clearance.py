"""Sample hard contacts against baked triangles, independent of the source scene."""
from __future__ import annotations

import itertools
import sys
from pathlib import Path

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))

from motion import PULL, bow_angles, rubble
from verify import ZERO, _rotate, read


def _tree(pack,key,angles=None,offsets=None):
    origin = Vector(pack.position(key,ZERO,angles,offsets))
    basis = Matrix([Vector(pack.position(key,v,angles,offsets))-origin for v in Matrix.Identity(3)]).transposed()
    pts,faces = [],[]
    for tri in pack.skin[key].tris:
        first = len(pts)
        pts.extend(basis@Vector(v)+origin for v in tri)
        faces.append((first,first+1,first+2))
    return BVHTree.FromPolygons(pts,faces,all_triangles=True)


def _launch():
    pack = read("StormArbalest")
    fixtures = {key:_tree(pack,key) for key in ("","Yaw","Pitch","Winch")}
    issues = []
    steps = 144
    for k in range(-steps,steps+1):
        draw = max(0,k/steps)
        forward = max(0,-k*.92/steps)
        arm,line = bow_angles(draw)
        angles = {"LimbL":(0,-arm,0),"LimbR":(0,arm,0),"StringL":(0,-line,0),"StringR":(0,line,0)}
        delta = {"Latch":(0,0,-PULL*draw),"Bolt":(0,0,forward)}
        projectile = _tree(pack,"Bolt",angles,delta)
        bodies = {**fixtures,**{key:_tree(pack,key,angles,delta) for key in ("LimbL","LimbR")}}
        for key,bvh in bodies.items():
            pairs = projectile.overlap(bvh)
            if pairs:
                issues.append((k,"bolt",key,pairs[:2]))
        for side in ("L","R"):
            line_body = _tree(pack,"String"+side,angles,delta)
            for key,bvh in fixtures.items():
                pairs = line_body.overlap(bvh)
                if pairs:
                    issues.append((k,"string",key,pairs[:2]))
    if issues:
        raise ValueError(issues[:12])
    print("Checked launch rail, arms, winch and bowstrings over",2*steps+1,"poses")


def _settle():
    pack = read("FractureWall")
    lumps = {}
    for i in range(12):
        key = f"Chunk{i}"
        x,z,a,b,c = rubble(i)
        pose = (a,b,c)
        h = -min(_rotate(v,pose)[1] for tri in pack.skin[key].tris for v in tri)
        delta = Vector((x,h,z))-Vector(pack.position(key))
        lumps[key] = _tree(pack,key,{key:pose},{key:delta})
    for left,right in itertools.combinations(lumps,2):
        if lumps[left].overlap(lumps[right]):
            raise ValueError(("Contact",left,right))
    print("Checked all 66 settled stone pairs")


if __name__=="__main__":
    _launch()
    _settle()
