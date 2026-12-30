"""Validate both Bellback files with the WPM3 layout read by ModelImporter."""
from __future__ import annotations

import gzip
import math
import struct
from pathlib import Path
from typing import BinaryIO

MODELS = Path(__file__).resolve().parents[2] / "Assets/Resources/Models/Leviathan"
VERTEX = struct.Struct("<fffhhhBBBBeeBB")
RIG = {
    "": "", "Body": "", "Head": "Body", "Jaw": "Head",
    "EyeL": "Head", "EyeR": "Head", "FinL": "Body", "FinR": "Body",
    "Tail": "Body", "Fluke": "Tail", "Bell": "Body", "Clapper": "Bell",
    "ChainL": "Body", "ChainR": "Body",
}
ANCHORS = {
    "Body": (0, 0, 0), "ChainL": (-1.52, .64, .68), "ChainR": (1.52, .64, .68),
    "EyeL": (-1.198,.807,3.226), "EyeR": (1.198,.807,3.226),
    "FinL": (-1.228,.334,1.336), "FinR": (1.228,.334,1.336),
    "Head": (0,.377,1.86), "Jaw": (0,.307,1.96),
    "Tail": (0,.157,-1.94), "Fluke": (0,.207,-3.79),
    "Bell": (0,3.739,.183), "Clapper": (0,3.32,.183),
}
MATERIALS = {0,1,3,9,10,11,13,14,15,16}


def _name(data: BinaryIO) -> str:
    length, = struct.unpack("<H",data.read(2))
    return data.read(length).decode("utf-8")


def _demand(ok: bool, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def _load(name: str):
    with gzip.open(MODELS / f"{name}.wpm", "rb") as data:
        magic, count = struct.unpack("<4sI",data.read(8))
        _demand(magic == b"WPM3" and count == len(RIG),f"{name} header")
        offsets, groups, jobs = {}, {}, set()
        triangles = 0
        ao = set()
        for _ in range(count):
            bone, parent = _name(data), _name(data)
            _demand(bone not in offsets and RIG.get(bone)==parent,f"unexpected joint {bone}/{parent}")
            x, y, z, num, length = struct.unpack("<fffII",data.read(20))
            offsets[bone] = (x,y,z)
            if not bone:
                _demand(num==length==0,"geometry at root")
                continue
            _demand(0<num<150_000 and 0<length<400_000 and length%3==0,bone+" empty mesh")
            points = []
            for v in VERTEX.iter_unpack(data.read(num*VERTEX.size)):
                _demand(all(map(math.isfinite,v[:3]+v[10:12])),bone+" nonfinite vertex")
                _demand(32700 < math.hypot(*v[3:6]) < 32831,bone+" normal")
                jobs.add(v[9])
                ao.add(v[12])
                points.append(v[:3])
            groups[bone] = points
            for tri in struct.iter_unpack("<III",data.read(length*4)):
                _demand(max(tri)<num and len(set(tri))==3,bone+" corrupt triangle")
                _demand(len({points[i] for i in tri})==3,bone+" coincident vertex")
            triangles += length//3
        _demand(not data.read(1),"trailing bytes")

    def absolute(bone):
        if not bone:
            return offsets[bone]
        return tuple(x+y for x,y in zip(absolute(RIG[bone]), offsets[bone]))

    for bone,expected in ANCHORS.items():
        _demand(math.dist(absolute(bone),expected)<.0001,bone+" pivot")
    _demand(jobs.issubset(MATERIALS) and {1,9,10,11,13,14,15}<=jobs,f"materials {jobs}")
    _demand(ao == {255} if name.endswith("_Far") else len(ao) > 64, "unbaked occlusion")
    bounds = []
    for axis in range(3):
        values = []
        for bone,points in groups.items():
            pivot = absolute(bone)[axis]
            values.extend(p[axis]+pivot for p in points)
        bounds.extend((min(values), max(values)))
    _demand(-2.5 < bounds[0] < -2.1 and 2.1 < bounds[1] < 2.5, "fin span")
    _demand(-1.2 < bounds[2] < -.7 and 4.4 < bounds[3] < 5., "waterline")
    _demand(-5.65 < bounds[4] < -5.15 and 3.9 < bounds[5] < 4.3, "body length")
    print(name, "anchors", len(groups), "vertices", sum(map(len, groups.values())),
          "faces", triangles, "bounds", tuple(round(k,3) for k in bounds), "materials", sorted(jobs))
    return offsets,bounds,triangles


def verify() -> None:
    close, a, near_faces = _load("Bellback")
    distant, b, far_faces = _load("Bellback_Far")
    _demand(close==distant, "mismatched rig")
    _demand(math.dist(a,b)<.075, "LOD bounds")
    _demand(far_faces<near_faces*.25 and near_faces<110_000, "LOD budget")
    print("BELLBACK_WPM_OK")


if __name__ == "__main__":
    verify()
