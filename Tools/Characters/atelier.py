"""Small loft and sweep tools for the Windpost character studio. Units are meters."""
from __future__ import annotations
from pathlib import Path
from math import sin, cos, pi, tau, sqrt, exp, atan2, copysign
from functools import lru_cache
import mathutils
import bpy

V = mathutils.Vector
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
PROJECT = Path(__file__).resolve().parents[2]
SOURCE = PROJECT / "ArtSource" / "Characters"
CHECKS = PROJECT / ".local" / "Characters"
PARTS = []
PIVOTS = {}


def clamp(v, lo=0.0, hi=1.0):
    return max(lo, min(hi, v))


def spower(n, e):
    return copysign(abs(n) ** e, n)


@lru_cache(None)
def rgb(h):
    def linear(i):
        c = int(h[i:i+2], 16) / 255
        return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return tuple(linear(i) for i in (0, 2, 4))


@lru_cache(None)
def material(key):
    name, h = key.rsplit('_', 1)
    kind = name.split('_')[0]
    mat = bpy.data.materials.new(name=key)
    mat.diffuse_color = (*rgb(h), 1.)
    mat.metallic = {"Brass":.7,"Metal":.53}.get(kind, 0.)
    mat.roughness = {"Eye":.19,"Brass":.32,"Metal":.36,"Hair":.51,"Leather":.49}.get(kind,.74)
    return mat


def sync_preview(objects):
    """Give the Blender preview the same linear material * vertex tint as the exporter."""
    meshes=[ob.data for ob in objects]
    tinted={mat for mesh in meshes if "Tint" in mesh.color_attributes for mat in mesh.materials}
    for mat in {mat for mesh in meshes for mat in mesh.materials}:
        tree=mat.node_tree
        shader=next(node for node in tree.nodes if node.type=="BSDF_PRINCIPLED")
        base=shader.inputs["Base Color"]
        base.default_value=mat.diffuse_color
        shader.inputs["Roughness"].default_value=mat.roughness
        shader.inputs["Metallic"].default_value=mat.metallic
        if mat not in tinted:
            continue
        nodes=tree.nodes
        attr=nodes.get("Windpost tint") or nodes.new("ShaderNodeVertexColor")
        attr.name="Windpost tint"
        attr.layer_name="Tint"
        attr.location=shader.location+mathutils.Vector((-490.,-90.))
        mix=nodes.get("Windpost pigment") or nodes.new("ShaderNodeMixRGB")
        mix.name="Windpost pigment"
        mix.location=shader.location+mathutils.Vector((-238.,45.))
        mix.blend_type="MULTIPLY"
        mix.inputs[0].default_value=1.
        mix.inputs[1].default_value=mat.diffuse_color
        tree.links.new(attr.outputs["Color"],mix.inputs[2])
        tree.links.new(mix.outputs[0],base)
    for mesh in meshes:
        if "Tint" not in mesh.color_attributes and any(mat in tinted for mat in mesh.materials):
            # Shared materials need a neutral multiplier even on the unpainted parts.
            layer=mesh.color_attributes.new(name="Tint",type="FLOAT_COLOR",domain="POINT")
            layer.data.foreach_set("color",[1.]*(4*len(mesh.vertices)))


def pivot(name, xyz, parent=None):
    obj = bpy.data.objects.new("WP_" + name, None)
    bpy.context.scene.collection.objects.link(obj)
    if parent:
        obj.parent = PIVOTS[parent][0]
    pos = V(xyz)
    obj.location = pos - PIVOTS[parent][1] if parent else pos
    obj.empty_display_type = 'ARROWS'
    obj.empty_display_size = .034
    PIVOTS[name] = (obj, pos)
    return obj


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1.
    PARTS.clear()
    PIVOTS.clear()
    material.cache_clear()


def smooth(seq, steps):
    if steps <= 1:
        return list(seq)
    values = []
    for i in range(len(seq)-1):
        a,b,c,d = seq[max(0,i-1)], seq[i], seq[i+1], seq[min(len(seq)-1,i+2)]
        for j in range(steps):
            t = j / steps
            values.append(b + ((c-a) + ((2*a-5*b+4*c-d) + (3*(b-c)-a+d)*t)*t)*(.5*t))
    return values + [seq[-1]]


def interpolate(seq, steps=3):
    return list(zip(*(smooth(v, steps) for v in zip(*seq))))


def scalar_radius(r):
    return (r, r) if isinstance(r, (int, float)) else r


def ellipse(center, radii, samples=28, u=X, v=Y, power=1.):
    c = V(center)
    a = radii[0] * u
    b = radii[1] * v
    return [c+a*spower(cos(tau*i/samples),power)+b*spower(sin(tau*i/samples),power)
            for i in range(samples)]


def frame(tangent, guide):
    tg = tangent.normalized()
    side = V(guide) - tg*V(guide).dot(tg)
    if side.length < .001:
        side = tg.orthogonal()
    a = side.normalized()
    return a, tg.cross(a).normalized()


class Part:
    def __init__(self, name, bone, transform=None):
        self.name = name
        self.bone = bone
        self.transform = transform
        self.verts = []
        self.faces = []
        self.colors = []
        self.assign = []
        self.slots = {}
        self.smooth = []
        PARTS.append(self)

    def vertex(self, pos, tint=None):
        q = self.transform(V(pos)) if self.transform else V(pos)
        self.verts.append(tuple(q))
        self.colors.append(tuple(tint) if tint is not None else (1.,1.,1.))
        return len(self.verts)-1

    def face(self, ids, mat, soft=True):
        self.faces.append(ids)
        self.assign.append(self.slots.setdefault(mat, len(self.slots)))
        self.smooth.append(soft)

    def skin(self, rows, mat, closed=True, cap=True, soft=True, tint=None):
        ids = []
        for j, ring in enumerate(rows):
            ids.append([self.vertex(p, tint(p, i, j) if tint else None)
                        for i,p in enumerate(ring)])
        n = len(ids[0])
        for j,(row,nextrow) in enumerate(zip(ids,ids[1:])):
            for i in range(n if closed else n-1):
                k = (i+1)%n
                colour = mat(i,j) if callable(mat) else mat
                self.face((row[i],row[k],nextrow[k],nextrow[i]), colour, soft)
        if cap and closed:
            for j in (0, -1):
                ring = ids[j]
                c = sum((V(self.verts[i]) for i in ring), V())/n
                self.verts.append(tuple(c))
                self.colors.append(self.colors[ring[0]])
                ci = len(self.verts)-1
                for i in range(n):
                    a,b = ring[i-1], ring[i]
                    color = mat(i,0 if j==0 else len(ids)-2) if callable(mat) else mat
                    self.face((a,ci,b) if j==0 else (a,b,ci),color,soft)
        return rows

    def loft(self, sections, mat, n=20, steps=1, power=1., warp=None, **kw):
        # Horizontal sections: height, X radius, Y radius, optional X and Y center.
        seq = [(*s, *([0.]*(5-len(s)))) for s in sections]
        rows = []
        for z,rx,ry,x,y in interpolate(seq,steps):
            row = ellipse((x,y,z),(max(.00015,rx),max(.00015,ry)),n,power=power)
            if warp:
                row = [warp(p,tau*i/n) for i,p in enumerate(row)]
            rows.append(row)
        return self.skin(rows,mat,**kw)

    def oval(self, center, radii, mat, n=12, bands=7, tilt=None, power=1., warp=None, tint=None):
        c = V(center)
        rx,ry,rz = radii
        rows = []
        rot = mathutils.Euler(tilt).to_matrix() if tilt else None
        for j in range(bands+1):
            b = (j/bands-.5)*(pi-.06)
            u = spower(cos(b),power)
            loop = ellipse((0.,0.,rz*spower(sin(b),power)),(rx*u,ry*u),n,power=power)
            row = [(rot@p if rot else p)+c for p in loop]
            if warp:
                row = [warp(p) for p in row]
            rows.append(row)
        return self.skin(rows,mat,tint=tint)

    def sweep(self, pts, radii, mat, n=8, steps=3, guide=X, loop=False, power=1., **kw):
        points = [V(p) for p in pts]
        if isinstance(radii,(int,float)):
            sizes = [(radii,radii)]*len(points)
        else:
            sizes = [scalar_radius(r) for r in radii]
        if loop:
            steps = 1
        if len(points) != len(sizes):
            raise ValueError((self.name,len(points),len(sizes)))
        points = smooth(points,steps)
        sizes = interpolate(sizes,steps)
        rows = []
        ref = V(guide)
        for i,(p,(r,s)) in enumerate(zip(points,sizes)):
            a = points[i-1] if loop or i else p
            b = points[(i+1)%len(points)] if loop or i<len(points)-1 else p
            ex, ey = frame(b-a,ref)
            ref = ex
            rows.append(ellipse(p,(max(r,.0001),max(s,.0001)),n,ex,ey,power))
        if loop:
            return self.skin(rows+[rows[0]],mat,cap=False,**kw)
        return self.skin(rows,mat,**kw)

    def rim(self, row, r, mat, n=5, **kw):
        return self.sweep(row,r,mat,n=n,loop=True,**kw)

    def disk(self, p, normal, r, depth, mat, n=14):
        c, d = V(p), V(normal).normalized()
        x,y = frame(d, X)
        rings = [ellipse(c+d*depth*z,(r*k,r*k),n,x,y) for z,k in
                 [(-.5,.88),(-.38,1),(.27,1),(.5,.88)]]
        return self.skin(rings,mat)

    def stitch(self, path, mat, length=.014, radius=.0012, ratio=.56):
        points = [V(p) for p in path]
        d = 0.
        for a,b in zip(points,points[1:]):
            v = b-a
            limit = v.length
            u = v.normalized()
            while d<limit:
                edge = min(limit,d+length*ratio)
                if edge-d>radius:
                    self.sweep([a+u*d, a+u*edge], radius, mat, 4, 1)
                d += length
            d -= limit

    def bake(self):
        if not self.faces:
            return
        anchor, origin = PIVOTS[self.bone]
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata([V(p)-origin for p in self.verts],[],self.faces)
        for key in self.slots:
            mesh.materials.append(material(key))
        mesh.polygons.foreach_set("material_index",self.assign)
        mesh.polygons.foreach_set("use_smooth",self.smooth)
        if any(c!=(1.,1.,1.) for c in self.colors):
            attr = mesh.color_attributes.new(name="Tint",type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set("color",[v for c in self.colors for v in (*c,1.)])
        mesh.update()
        obj = bpy.data.objects.new(self.name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.parent = anchor
        return obj


def finish(name,save=True):
    for part in PARTS:
        part.bake()
    bpy.context.view_layer.update()
    objects = [o for o in bpy.context.scene.objects if o.type=='MESH']
    sync_preview(objects)
    coords = [o.matrix_world@V(corner) for o in objects for corner in o.bound_box]
    bounds = tuple((round(min(q[i] for q in coords),4),
                    round(max(q[i] for q in coords),4)) for i in range(3))
    tris = sum(len(o.data.loop_triangles) for o in objects)
    print(f"CHARACTER {name} objects={len(objects)} pivots={len(PIVOTS)} tris={tris} extents={bounds}",flush=True)
    for space in (area.spaces.active for area in bpy.context.screen.areas if area.type=='VIEW_3D'):
        space.shading.color_type = 'MATERIAL'
        space.shading.light = 'STUDIO'
        space.overlay.show_extras = False
        space.overlay.show_floor = False
        space.region_3d.view_distance = bounds[2][1]*1.8
        space.region_3d.view_location = (0,0,bounds[2][1]*.5)
        space.region_3d.view_rotation = V((-.4,1,-.2)).to_track_quat('-Z','Y')
        space.region_3d.view_perspective = 'ORTHO'
    if save:
        SOURCE.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / f"{name}.blend"),compress=True)
