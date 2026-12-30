"""Build packed, pivot-aware Unity models from evaluated Blender meshes."""
import argparse
import collections
import gzip
import hashlib
import io
import math
import os
from pathlib import Path
import struct
import sys
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ArtSource"
OUTPUT = Path(os.environ.get("WP_MODEL_OUTPUT", ROOT / "Assets/Resources/Models"))
JOBS = {
    "matte": 0, "wood": 1, "bark": 2, "paint": 3, "plaster": 4,
    "brick": 5, "stone": 6, "roof": 7, "tile": 8, "metal": 9,
    "brass": 10, "ceramic": 11, "glass": 12, "glow": 13, "eye": 14,
    "fabric": 15, "leather": 16, "fur": 17, "hair": 18, "skin": 19,
    "leaf": 20, "needle": 21, "petal": 22, "flower": 23, "grass": 24,
    "stem": 25, "fruit": 26, "moss": 27, "water": 28, "snow": 29,
}
VERT = np.dtype([("pos", "<f4", (3,)), ("normal", "<i2", (3,)),
                 ("color", "u1", (4,)), ("grain", "<f2", (2,)),
                 ("ao", "u1"), ("variation", "u1")])
AXES = np.array(((-1,0,0), (0,0,1), (0,-1,0)), dtype=np.float32)


def read(data, key, width, dtype=np.float32):
    result = np.empty(len(data) * width, dtype=dtype)
    data.foreach_get(key, result)
    return result.reshape((-1, width))


def srgb(linear):
    x = np.clip(linear, 0, 1)
    return np.round(255 * np.where(x < .0031308, x * 12.92, 1.055 * (x ** (1/2.4)) - .055))


def joint_for(obj):
    parent = obj.parent
    while parent:
        if parent.type == "EMPTY" and parent.name.startswith("WP_"):
            return parent.name[3:]
        parent = parent.parent
    return ""


def geometry(obj, graph, pivot, unknown):
    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    if not mesh or not mesh.polygons:
        evaluated.to_mesh_clear()
        return
    mesh.calc_loop_triangles()
    world = np.array(evaluated.matrix_world, dtype=np.float32)
    basis = AXES @ world[:3,:3]
    origin = AXES @ world[:3,3]
    verts = read(mesh.vertices,"co",3)
    points = verts @ basis.T + origin
    indices = read(mesh.loops,"vertex_index",1,np.int32).ravel()
    triangles = read(mesh.loop_triangles,"loops",3,np.int32)
    if np.linalg.det(basis)<0:
        triangles = triangles[:,(0,2,1)]
    tri = triangles.ravel()
    face_ids = read(mesh.loop_triangles,"material_index",1,np.int32).ravel()
    normals = read(mesh.corner_normals,"vector",3) @ np.linalg.pinv(basis)
    normals /= np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1.e-8)
    palette = []
    for mat in mesh.materials:
        if not mat:
            palette.append((.5,.5,.5,0))
            continue
        code = mat.name.split("_")[0].split(".")[0].lower()
        if code not in JOBS:
            unknown.add(code)
        palette.append((*mat.diffuse_color[:3],JOBS.get(code,0)))
    palette = np.array(palette or [(.5,.5,.5,0)],dtype=np.float32)
    paint = np.repeat(palette[face_ids.clip(0,len(palette)-1)],3,axis=0)
    attr = mesh.color_attributes.get("Tint")
    if attr:
        tint = read(attr.data,"color",4)
        paint[:,:3] *= tint[(indices[tri] if attr.domain=="POINT" else tri),:3]
    packed = np.empty(len(tri), dtype=VERT)
    packed["pos"] = points[indices[tri]] - pivot
    packed["normal"] = np.rint(np.clip(normals[tri],-1,1)*32767)
    packed["color"][:,:3] = srgb(paint[:,:3])
    packed["color"][:,3] = paint[:,3]
    # Pick the longest local dimension as the grain direction, including rotated beams.
    local = verts * np.linalg.norm(basis,axis=0)
    along,across,last = np.argsort(np.ptp(local,axis=0))[::-1]
    packed["grain"][:,0] = local[indices[tri],along]
    packed["grain"][:,1] = local[indices[tri],across] + .83*local[indices[tri],last]
    packed["ao"] = 255
    packed["variation"] = hashlib.blake2s(obj.name.encode(),digest_size=1).digest()[0]
    if not np.isfinite(packed["pos"]).all():
        raise ValueError(obj.name+" has invalid vertices")
    evaluated.to_mesh_clear()
    return packed


def compact(parts):
    flat = np.concatenate(parts)
    _, first, inverse = np.unique(flat.view(f'V{VERT.itemsize}'),return_index=True,return_inverse=True)
    order = np.argsort(first)
    indices = np.empty(len(first),dtype=np.uint32)
    indices[order] = np.arange(len(first))
    return flat[first[order]], indices[inverse.ravel()].reshape(-1,3)


def occlusion(groups, pivots, rays):
    # Sample the true surface in rest pose. Keep leaves translucent.
    if not rays:
        return
    verts = []
    faces = []
    offset = 0
    for name,(packed,indices) in groups.items():
        xyz = packed["pos"] + pivots[name]
        verts.append(xyz)
        masks = packed["color"][indices[:,0],3]
        faces.append(indices[(masks<20)|(masks>27)]+offset)
        offset += len(packed)
    if not verts or not sum(map(len,faces)):
        return
    all_v = np.concatenate(verts)
    bvh = BVHTree.FromPolygons(all_v.tolist(),np.concatenate(faces).tolist(),all_triangles=True)
    radius = max(.065,min(.95,np.max(np.ptp(all_v,axis=0))*.135))
    dirs = []
    for j in range(2*rays):
        z = (j+.5)/rays-1
        r = math.sqrt(1-z*z)
        dirs.append(Vector((r*math.cos(j*2.39996),r*math.sin(j*2.39996),z)))
    for name,(packed,_) in groups.items():
        v = packed["pos"] + pivots[name]
        normals = packed["normal"].astype(np.float32)/32767.
        shade = np.empty(len(v),dtype=np.uint8)
        cache = {}
        for i,(p,n) in enumerate(zip(v.tolist(),normals.tolist())):
            if 20<=packed["color"][i,3]<=27:
                shade[i] = 255
                continue
            origin = Vector(p)
            normal = Vector(n)
            key = (int(p[0]*310),int(p[1]*310),int(p[2]*310),int(n[0]*7),int(n[1]*7),int(n[2]*7))
            if key in cache:
                shade[i] = cache[key]
                continue
            origin += normal*.0023
            occ = total = 0.
            for direction in dirs:
                weight = normal.dot(direction)
                if weight < .06:
                    continue
                total += weight
                d = bvh.ray_cast(origin,direction,radius)[3]
                if d is not None:
                    occ += weight*(1.-d/radius)**1.5
            cache[key] = shade[i] = round(255*(1.-.82*occ/max(total,.01)))
        packed["ao"] = shade


def text_bin(data, value):
    binary = value.encode("utf-8")
    data.write(struct.pack("<H",len(binary)))
    data.write(binary)


def bake(path, rays):
    stamp = time.monotonic()
    print("Loading", path, flush=True)
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    graph = bpy.context.evaluated_depsgraph_get()
    pivots = {"":np.zeros(3,dtype=np.float32)}
    parents = {"":""}
    unknown = set()
    objects = list(bpy.context.scene.objects)
    for obj in objects:
        if obj.type=="EMPTY" and obj.name.startswith("WP_"):
            name = obj.name[3:]
            pivots[name] = AXES @ np.array(obj.matrix_world.translation,dtype=np.float32)
            parents[name] = joint_for(obj)
    parts = collections.defaultdict(list)
    for obj in objects:
        if obj.hide_render or obj.type not in {"MESH","CURVE","SURFACE","FONT"}:
            continue
        joint = joint_for(obj)
        data = geometry(obj,graph,pivots[joint],unknown)
        if data is not None:
            parts[joint].append(data)
    if not parts:
        raise ValueError(path.name+" contains no visible mesh")
    groups = {key:compact(group) for key,group in parts.items()}
    del parts
    occlusion(groups,pivots,rays)
    data = io.BytesIO()
    data.write(b"WPM3")
    data.write(struct.pack("<I",len(pivots)))
    ntri = 0
    nvert = 0
    bounds = []
    for joint,pos in pivots.items():
        text_bin(data,joint)
        text_bin(data,parents[joint])
        data.write(struct.pack("<3f",*(pos-pivots[parents[joint]])))
        if joint not in groups:
            data.write(struct.pack("<II",0,0))
            continue
        packed, faces = groups[joint]
        data.write(struct.pack("<II",len(packed),faces.size))
        data.write(packed.tobytes())
        data.write(faces.astype("<u4").tobytes())
        bounds.append(packed["pos"] + pos)
        ntri += len(faces)
        nvert += len(packed)
    target = (OUTPUT / path.relative_to(SOURCE)).with_suffix(".wpm")
    target.parent.mkdir(exist_ok=True,parents=True)
    blob = gzip.compress(data.getvalue(),compresslevel=4,mtime=0)
    if not target.exists() or target.read_bytes()!=blob:
        temp = target.with_suffix(".wpm~")
        temp.write_bytes(blob)
        temp.replace(target)
    size = np.ptp(np.concatenate(bounds),axis=0)
    print(f"BAKED {path.stem} groups={len(groups)} verts={nvert} triangles={ntri} size={size.round(3)} kib={len(blob)//1024} time={time.monotonic()-stamp:.2f}s unknown={sorted(unknown)}",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("targets",nargs="*")
    parser.add_argument("--rays",type=int,default=10)
    parser.add_argument("--force",action="store_true")
    options = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    matches = sorted(SOURCE.rglob("*.blend"))
    for file in matches:
        # Nested character collections are exported with skinning by Tools/Starfall.
        if file.parent.parent == SOURCE / "Characters" and file.parent.name in {"Evelyn", "Kael", "Lyssia", "BaseMeshes"}:
            continue
        if options.targets and file.stem not in options.targets and file.parent.name not in options.targets:
            continue
        binary = (OUTPUT/file.relative_to(SOURCE)).with_suffix(".wpm")
        if not options.force and binary.exists() and binary.stat().st_mtime>file.stat().st_mtime:
            continue
        bake(file,0 if file.stem.endswith("_Far") else options.rays)
