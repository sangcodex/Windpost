"""Headless mesh checks. Open the saved native meshes, without executing embedded scripts."""
import sys
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build import ART, MODELS, EXTRAS

TAGS = {"Wood", "Matte", "Leaf", "Needle", "Petal", "Flower", "Stem", "Moss", "Bark", "Grass", "Stone", "Fruit"}


def read(collection, attr, n):
    data = np.empty(len(collection) * n, dtype=np.float32)
    collection.foreach_get(attr, data)
    return data.reshape(-1,n)


def check(name):
    path = ART / (name + '.blend')
    assert path.is_file(), path
    with bpy.data.libraries.load(str(path)) as (source,dest):
        dest.objects = source.objects
    bits = []
    tags = set()
    count = 0
    assert dest.objects, name
    for obj in dest.objects:
        label = name + "/" + obj.name
        assert obj.type == "MESH" and obj.parent is None, label
        assert np.allclose(np.array(obj.matrix_world), np.eye(4)), label
        mesh = obj.data
        assert not mesh.validate(verbose=False), label
        assert mesh.vertices and mesh.loop_triangles and mesh.materials, label
        mat_names = {m.name.split("_")[0] for m in mesh.materials}
        assert mat_names <= TAGS, (label, mat_names)
        assert all(0 <= v <= 1. for m in mesh.materials for v in m.diffuse_color), label
        for mat in mesh.materials:
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            assert np.allclose(mat.diffuse_color, bsdf.inputs["Base Color"].default_value), (name,mat.name)
        if name=="Nest" and obj.name=="Three eggs":
            shells = {"Matte_c5e6de", "Matte_b6dedc", "Matte_afdad7"}
            assert shells <= {m.name for m in mesh.materials}, label
        tags |= mat_names
        verts = read(mesh.vertices, 'co', 3)
        normals = read(mesh.vertices, 'normal', 3)
        assert np.all(np.isfinite(verts)), label
        assert np.all(np.isfinite(normals)), label
        bits.append(verts)
        tint = mesh.color_attributes.get("Tint")
        if tint:
            colors = read(tint.data, 'color', 4)
            assert len(colors)==len(verts) and np.all(np.isfinite(colors)), label
        areas = read(mesh.loop_triangles, 'area', 1)
        assert np.all(np.isfinite(areas)), label
        if np.min(areas) <= 1e-12:
            print('DEGENERATE', label, np.sum(areas <= 1e-12), np.min(areas))
        count += len(mesh.loop_triangles)
    coords = np.vstack(bits)
    bounds = np.stack((np.min(coords, axis=0),np.max(coords,axis=0)))
    assert bounds[0][2] <= .01 and bounds[1][2] > .085, (name, bounds)
    assert bounds[0][0] < 0 < bounds[1][0] and bounds[0][1] < 0 < bounds[1][1], (name,bounds)
    assert len(tags) >= 1, name
    assert 3 <= count < 130000, (name,count)
    bpy.data.batch_remove(ids=dest.objects)
    bpy.data.orphans_purge(do_recursive=True)
    return count, bounds, tags


def run():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    total = 0
    target = len(MODELS) * 3 + len(EXTRAS)
    for name in MODELS:
        specs = [check(name + suffix) for suffix in ('','_Mid','_Far')]
        tris = [item[0] for item in specs]
        bounds = specs[0][1]
        extent = np.max(bounds[1] - bounds[0])
        assert tris[0] > tris[1] > tris[2], (name,tris)
        for item in specs[1:]:
            deviation = np.max(np.abs(bounds - item[1])) / extent
            assert deviation < .19, (name, deviation, bounds, item[1])
        if name.startswith("Cherry"):
            assert all("Petal" in item[2] for item in specs)
        if name.startswith("Fir"):
            assert all("Needle" in item[2] for item in specs)
        if name.startswith(("Birch","Willow")):
            assert all("Leaf" in item[2] and "Bark" in item[2] for item in specs)
        if name.startswith(("Rock","MossStone")):
            assert all("Stone" in item[2] for item in specs)
        print(f"CHECK {name} triangles={tris} span={np.round(bounds[1]-bounds[0],2)}", flush=True)
        total += sum(tris)
    for name in EXTRAS:
        count, bounds, tags = check(name)
        if name=="Nest":
            assert .395 < bounds[1][0] - bounds[0][0] < .45 and "Matte" in tags
        else:
            assert 530 < count < 940 and "Needle" in tags and bounds[1][2] > 6.
        print(f"CHECK {name} triangles={count} span={np.round(bounds[1]-bounds[0],2)}")
        total += count
    print(f"BOTANY {target} models, {total} triangles")


run()
