"""Profile cutting, edge binding and relief tools. All pattern measures are millimetres."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from math import cos, sin, tau

import bmesh
import bpy
from mathutils import Vector as V

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
Point = V | tuple[float, float, float]
Dye = bpy.types.Material
Row = list[V]


def dye(name: str, hex_rgb: str, rough: float, metal: float = 0, glow: float = 0) -> Dye:
    key = "Atelier_" + name
    existing = bpy.data.materials.get(key)
    if existing:
        return existing
    mat = bpy.data.materials.new(key)
    mat.diffuse_color = [*((int(hex_rgb[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)), 1]
    mat.roughness = rough
    mat.metallic = metal
    mat["glow"] = glow
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    tint = tree.nodes.new("ShaderNodeVertexColor")
    tint.layer_name = "Tint"
    tint.location = (-700, 270)
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 1.
    mix.inputs[1].default_value = mat.diffuse_color
    mix.location = (-390, 270)
    tree.links.new(tint.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
    if glow:
        bsdf.inputs["Emission Strength"].default_value = glow
        tree.links.new(mix.outputs[0], bsdf.inputs["Emission Color"])
    return mat


def _weight_skirt(obj: bpy.types.Object, side: str) -> None:
    # Front folds catch on the leading thigh, back folds follow the free train bone.
    hip, thigh, train = (obj.vertex_groups.new(name=joint) for joint in
                         ("Hips", "UpperLeg"+side, "Skirt"+side))
    def ease(value: float) -> float:
        t = min(1., max(0., value))
        return t*t*(3.-2.*t)
    for vertex in obj.data.vertices:
        y,z = vertex.co.y,vertex.co.z
        locked = ease((z-.848)/.145)
        front = ease((.046-y)/.138)
        for group,weight in ((hip,locked),(thigh,(1.-locked)*front),(train,(1.-locked)*(1.-front))):
            if weight>.00001:
                group.add([vertex.index],weight,"REPLACE")


def _warp(verts: list[V], faces: list[tuple[int, ...]], uvs: list, name: str,
          mat: Dye, part: str) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([v * .001 for v in verts], [], faces)
    mesh.materials.append(mat)
    mesh.update()
    mapping = mesh.uv_layers.new(name="Pattern")
    mapping.data.foreach_set("uv", [a for f in uvs for pair in f for a in pair])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    for face in bm.faces:
        face.smooth = len(face.verts) <= 4
    for edge in bm.edges:
        edge.smooth = edge.calc_face_angle(0) < 1.13
    bm.to_mesh(mesh)
    bm.free()
    top, bottom = max(v.z for v in verts), min(v.z for v in verts)
    attr = mesh.color_attributes.new(name="Tint", type="FLOAT_COLOR", domain="POINT")
    pigment = []
    for v in verts:
        t = (v.z-bottom)/max(1., top-bottom)
        nap = .035*sin(v.z*.18+v.x*.13)*cos(v.y*.047)
        hue = (.74+.25*t+nap) if mat.metallic < .4 else (.63+.34*t+1.8*nap)
        pigment.extend((hue, hue, min(1., hue+.075*(1-t)), 1.))
    attr.data.foreach_set("color", pigment)
    obj = bpy.data.objects.new(name, mesh)
    obj["bone" if part[0].isupper() else "region"] = part
    bpy.context.collection.objects.link(obj)
    if part.startswith("skirt"):
        _weight_skirt(obj,part[-1])
    elif part == "lanyardR":
        hip, thigh = (obj.vertex_groups.new(name=bone) for bone in ("Hips","UpperLegR"))
        for vertex in obj.data.vertices:
            mix = .65*min(1.,max(0.,(-vertex.co.y-.10)/.083))
            hip.add([vertex.index],1.-mix,"REPLACE")
            if mix > 0.:
                thigh.add([vertex.index],mix,"REPLACE")
    elif part == "pendantR":
        # The compass casing must stay round as the thigh lifts.
        indices = list(range(len(verts)))
        for bone,weight in (("Hips",.35),("UpperLegR",.65)):
            obj.vertex_groups.new(name=bone).add(indices,weight,"REPLACE")
    return obj


def surface(name: str, mat: Dye, part: str, rows: list[Row], *, torus: bool = False,
            hem: float = 0) -> list[Row]:
    """Join section loops. A nonzero hem denotes an open pattern with a lined reverse."""
    n, m = len(rows[0]), len(rows)
    if any(len(row) != n for row in rows):
        raise ValueError(f"Inconsistent pattern for {name}")
    verts = [v for row in rows for v in row]
    faces, uvs = [], []
    if hem:
        for k, row in enumerate(rows):
            for i, v in enumerate(row):
                across = row[min(i+1, n-1)] - row[max(i-1, 0)]
                down = rows[min(k+1, m-1)][i] - rows[max(k-1, 0)][i]
                verts.append(v + across.cross(down).normalized() * hem)
    for k in range(m if torus else m-1):
        for i in range(n-1 if hem else n):
            j, h = (i+1) % n, (k+1) % m
            u, v, a, b = i/(n-bool(hem)), k/(m-1), (i+1)/(n-bool(hem)), (k+1)/(m-1)
            faces.append((k*n+i, k*n+j, h*n+j, h*n+i))
            uvs.append(((u, v), (a, v), (a, b), (u, b)))
    if hem:
        faces.extend([tuple(p+n*m for p in f) for f in faces])
        uvs *= 2
        boundary = [*range(n), *range(2*n-1, m*n, n), *range(m*n-2, (m-1)*n-1, -1),
                    *range((m-2)*n, 0, -n)]
        for i, j in zip(boundary, boundary[1:]+[0]):
            faces.append((i, j, j+n*m, i+n*m))
            uvs.append(((0, 0), (1, 0), (1, .02), (0, .02)))
    elif not torus:
        for k in (0, m-1):
            faces.append(tuple(k*n+i for i in range(n)))
            uvs.append([(.5+.5*sin(i*tau/n), .5+.5*cos(i*tau/n)) for i in range(n)])
    _warp(verts, faces, uvs, name, mat, part)
    return rows


def cut(name: str, mat: Dye, part: str, profile: Sequence[Sequence[float]], count: int,
        shape: Callable[[V, float, int], V] | None = None, power: float = 1) -> list[Row]:
    """Loft (height, half width, half depth, optional x and y) sections."""
    rows = []
    for i, section in enumerate(profile):
        z, w, d, x, y = (*section, 0, 0)[:5]
        row = []
        for j in range(count):
            a = j*tau/count
            u, v = sin(a), -cos(a)
            p = V((x+w*u*max(abs(u), 1e-6)**(power-1), y+d*v*max(abs(v), 1e-6)**(power-1), z))
            row.append(shape(p, a, i) if shape else p)
        rows.append(row)
    return surface(name, mat, part, rows)


def bind(name: str, mat: Dye, part: str, points: Sequence[Point],
         radius: float | list[float] | list[tuple[float, float]], count: int = 5, *,
         axis: V | None = None, loop: bool = False) -> list[Row]:
    """Sweep piping or tapered relief, transporting a local frame along the seam."""
    path = [V(p) for p in points]
    widths = radius if isinstance(radius, list) else [radius]*len(path)
    rows, ref = [], axis
    for i, (p, r) in enumerate(zip(path, widths, strict=True)):
        before = path[i-1] if i or loop else p
        after = path[(i+1)%len(path)] if i+1 < len(path) or loop else p
        along = (after-before).normalized()
        direction = axis if axis is not None else ref
        if direction is None or abs(direction.dot(along)) > .9999:
            direction = along.orthogonal()
        up = along.cross(direction).normalized()
        ref = up.cross(along).normalized()
        w, d = r if isinstance(r, tuple) else (r, r)
        rows.append([p + ref*(w*cos(j*tau/count)) + up*(d*sin(j*tau/count)) for j in range(count)])
    return surface(name, mat, part, rows, torus=loop)


def rim(name: str, mat: Dye, part: str, path: Row, radius: float, count: int = 5) -> None:
    bind(name, mat, part, path, radius, count, loop=True)


def disk(name: str, mat: Dye, part: str, center: Point, normal: V, radius: float,
         depth: float, count: int = 12, facet: bool = False) -> None:
    p, normal = V(center), normal.normalized()
    a = normal.orthogonal().normalized()
    b = normal.cross(a)
    profile = [(-.65,.78),(-.3,1),(.45,.82),(1,.38)] if facet else [(-.5,.96),(.25,1),(.5,.84)]
    rows = [[p + normal*(depth*t) + (a*cos(j*tau/count) + b*sin(j*tau/count))*(r*radius)
             for j in range(count)] for t, r in profile]
    surface(name, mat, part, rows)
