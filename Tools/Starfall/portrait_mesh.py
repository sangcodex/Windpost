"""Editable sculpt sections in millimetres, converted to Blender metres at commit."""
from __future__ import annotations

from functools import lru_cache
from math import cos, sin, tau

import bpy
from mathutils import Vector as Vec

CHIN = 1.536
KEYS = ("BlinkL", "BlinkR", "Smile", "Frown", "Focus", "Anger", "Surprise", "Hurt", "Open", "Speech")
Z = Vec((0, 0, 1))
FRONT = Vec((0, -1, 0))


def clamp(a):
    return max(0, min(1, a))


def smooth(a):
    t = clamp(a)
    return t*t*(3-2*t)


@lru_cache(None)
def color(s: str):
    return tuple(((v/255 + .055)/1.055)**2.4 if v > 10 else v/(255*12.92) for v in bytes.fromhex(s))


def mix(a, b, t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def point(p):
    x,y,z = p
    return (x*.001, y*.001, z*.001 + CHIN)


def shader(name, hexcode="FFFFFF", rough=.66, metal=0, glow=0):
    tag = "Atelier."+name+"."+hexcode
    mat = bpy.data.materials.get(tag)
    if mat:
        return mat
    mat = bpy.data.materials.new(tag)
    mat.use_nodes = True
    mat.diffuse_color = (*color(hexcode),1)
    mat.roughness = rough
    mat.metallic = metal
    mat["glow"] = glow
    tree = mat.node_tree
    bsdf = tree.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    tint = tree.nodes.new("ShaderNodeVertexColor")
    tint.layer_name = "Tint"
    tint.location = (-650,320)
    tint_mix = tree.nodes.new("ShaderNodeMixRGB")
    tint_mix.blend_type = "MULTIPLY"
    tint_mix.inputs[0].default_value = 1.
    tint_mix.inputs[1].default_value = mat.diffuse_color
    tint_mix.location = (-370,320)
    tree.links.new(tint.outputs[0],tint_mix.inputs[2])
    tree.links.new(tint_mix.outputs[0],bsdf.inputs["Base Color"])
    if glow:
        bsdf.inputs["Emission Strength"].default_value = glow
        tree.links.new(tint_mix.outputs[0],bsdf.inputs["Emission Color"])
    return mat


def spline(points, steps=2):
    path = [Vec(p) for p in points]
    out = []
    for i,(p,q) in enumerate(zip(path,path[1:])):
        a = (q-path[max(i-1,0)])*.5
        b = (path[min(i+2,len(path)-1)]-p)*.5
        for j in range(steps):
            t = j/steps
            out.append(p*(1-smooth(t))+q*smooth(t)+a*t*(1-t)**2-b*t*t*(1-t))
    return out+[path[-1]]


class Surface:
    def __init__(self, name, mat):
        self.name = "Portrait."+name
        self.mat = mat
        self.verts, self.tris, self.tint = [], [], []
        self.keys = {}
        self.uv = []

    def put(self, v, col=(1.,1.,1.), poses=None):
        i = len(self.verts)
        self.verts.append(Vec(v))
        self.tint.append(col)
        self.uv.append((0.,0.))
        if poses:
            for k, p in poses.items():
                self.keys.setdefault(k, {})[i] = p
        return i

    def patch(self, rows, closed=False, cap=False, flip=False):
        n = len(rows[0])
        for j,row in enumerate(rows):
            for i,v in enumerate(row):
                self.uv[v] = (i/(n if closed else n-1), j/(len(rows)-1))
            if not j:
                continue
            a = rows[j-1]
            for i in range(n if closed else n-1):
                b = (i+1)%n
                f = (a[i],a[b],row[b],row[i])
                self.tris.append(f[::-1] if flip else f)
        if cap:
            self.tris.extend([rows[0] if flip else rows[0][::-1],rows[-1][::-1] if flip else rows[-1]])

    def sweep(self, line, widths, col, *, n=6, steps=1, aspect=1., pole=Z, deform=None, paint=None):
        path = spline(line, steps)
        rows = []
        u = pole
        for j,p in enumerate(path):
            t = j/(len(path)-1)
            k = min(j//steps, len(line)-2)
            r = widths if isinstance(widths,(int,float)) else widths[k]+(widths[k+1]-widths[k])*(j/steps-k)
            direction = (path[min(len(path)-1,j+1)]-path[max(j-1,0)]).normalized()
            v = direction.cross(u)
            if v.length < .001:
                v = direction.orthogonal()
            v.normalize()
            u = v.cross(direction)
            row = []
            for i in range(n):
                a = tau*i/n
                x = p+r*(cos(a)*u+aspect*sin(a)*v)
                row.append(self.put(x,paint(t,a) if paint else col,deform(x,t) if deform else None))
            rows.append(row)
        self.patch(rows, True, True)

    def bead(self, ctr, dims, col, n=10, rings=5, deform=None):
        rows = []
        for j in range(rings+1):
            b = (j/rings-.5)*3.08
            row = []
            for i in range(n):
                a = tau*i/n
                p = Vec((ctr[0]+dims[0]*sin(a)*cos(b),ctr[1]-dims[1]*cos(a)*cos(b),ctr[2]+dims[2]*sin(b)))
                row.append(self.put(p,col,deform(p,0) if deform else None))
            rows.append(row)
        self.patch(rows,True,True)

    def finish(self, hair=False):
        if not self.verts:
            return
        m = bpy.data.meshes.new(self.name)
        m.from_pydata([point(p) for p in self.verts],[],self.tris)
        m.update()
        obj = bpy.data.objects.new(self.name,m)
        bpy.context.collection.objects.link(obj)
        m.materials.append(self.mat)
        m.polygons.foreach_set("use_smooth",[True]*len(m.polygons))
        tint = m.color_attributes.new("Tint","FLOAT_COLOR","POINT")
        tint.data.foreach_set("color",[v for c in self.tint for v in (*c,1.)])
        uv = m.uv_layers.new(name="UVMap")
        uv.data.foreach_set("uv",[v for loop in m.loops for v in self.uv[loop.vertex_index]])
        if self.keys:
            obj.shape_key_add(name="Basis",from_mix=False)
            for name in KEYS:
                if name not in self.keys:
                    continue
                key = obj.shape_key_add(name=name,from_mix=False)
                key.value = 0.0
                for i,p in self.keys[name].items():
                    key.data[i].co = point(p)
        if hair:
            groups = [obj.vertex_groups.new(name=n) for n in ("Head","Hair","HairTip")]
            for i,(_,y,z) in enumerate(self.verts):
                a = smooth((148-z)/122)*smooth((y-68)/67)
                b = smooth((-z-63)/185)
                for g,w in zip(groups,(1-a,a*(1-b),a*b)):
                    if w>.00001:
                        g.add([i],w,"REPLACE")
        return obj
