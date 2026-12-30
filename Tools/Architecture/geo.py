"""Small mesh workshop. All positions are metres in Blender's Z-up space."""
from contextlib import contextmanager
from math import cos, sin, tau, pi
from random import Random

import bpy
from mathutils import Matrix, Vector, Euler


rng = Random()
U = rng.uniform
pick = rng.choice
V = Vector
UP = V((0, 0, 1))
X = V((1, 0, 0))
Y = V((0, 1, 0))
FRONT = -Y
M = Matrix.Identity(4)
buf = None
parent = None
palette = {}
far = False
FINE_DETAILS = {
    'Raking inlay', 'Corbel pegs', 'Shutter pintles', 'Window inlay',
    'Blackened nails', 'Gallery tie bolts', 'Hollyhock spikes',
    'Exposed fieldstone',
}


def reset(seed):
    global M, buf, parent
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.unit_settings.system = 'METRIC'
    bpy.context.scene.unit_settings.scale_length = 1
    palette.clear()
    M = Matrix.Identity(4)
    parent = buf = None
    rng.seed(seed)


def linear(c):
    v = c / 255.
    return v / 12.92 if v <= .04045 else ((v+.055)/1.055)**2.4


def material(tag):
    if tag in palette:
        return palette[tag]
    kind, col = tag.split('_')
    mat = bpy.data.materials.new(tag)
    mat.diffuse_color = (*[linear(int(col[i:i+2], 16)) for i in (0, 2, 4)], 1)
    mat.roughness = {'Brass': .28, 'Metal': .46, 'Paint': .55, 'Glass': .24, 'Glow': .36,
                     'Ceramic': .39}.get(kind, .74)
    mat.metallic = .64 if kind == 'Brass' else .36 if kind == 'Metal' else .0
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Roughness'].default_value = mat.roughness
    shader.inputs['Metallic'].default_value = mat.metallic
    palette[tag] = mat
    return mat


def colors(kind, codes):
    return [kind+'_'+code for code in codes.split()]


def at(pos):
    return M @ V(pos)


@contextmanager
def place(pos=(0, 0, 0), rot=0., scale=1.):
    global M
    old = M
    r = Matrix.Rotation(rot, 4, 'Z') if isinstance(rot, (int, float)) else Euler(rot).to_matrix().to_4x4()
    sc = (scale,)*3 if isinstance(scale, (int, float)) else scale
    M = old @ Matrix.Translation(V(pos)) @ r @ Matrix.Diagonal((*sc, 1.))
    try:
        yield
    finally:
        M = old


def locator(name, pos):
    obj = bpy.data.objects.new('WP_'+name, None)
    obj.empty_display_size = .075
    bpy.context.collection.objects.link(obj)
    obj.location = at(pos)
    return obj


@contextmanager
def pivot(name, pos):
    global parent
    old = parent
    obj = locator(name, pos)
    parent = obj
    try:
        yield
    finally:
        parent = old


class Mesh:
    def __init__(self, name, bevel, segments):
        self.name = name
        self.bevel = bevel
        self.segments = segments
        self.vertices = []
        self.faces = []
        self.slot = {}
        self.colors = []
        self.smooth = []
        self.parent = parent

    def points(self, coords):
        index = len(self.vertices)
        self.vertices.extend(tuple(at(c)) for c in coords)
        return index

    def face(self, indices, c, smooth=False):
        self.faces.append(tuple(indices))
        self.colors.append(self.slot.setdefault(c, len(self.slot)))
        self.smooth.append(smooth)

    def flush(self):
        if not self.faces or (far and self.name in FINE_DETAILS):
            return
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces, shade_flat=False)
        for c in self.slot:
            mesh.materials.append(material(c))
        mesh.polygons.foreach_set('material_index', self.colors)
        mesh.polygons.foreach_set('use_smooth', self.smooth)
        assert not mesh.validate(verbose=True), self.name
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        if self.parent:
            obj.parent = self.parent
            obj.location = -self.parent.location
        if self.bevel and not far:
            mod = obj.modifiers.new('Worn corners', 'BEVEL')
            mod.width = self.bevel
            mod.segments = self.segments
            mod.limit_method = 'ANGLE'
            mod.angle_limit = .59
            mod.harden_normals = True
            mod.use_clamp_overlap = False
            mod.loop_slide = False
            normals = obj.modifiers.new('Weighted highlights', 'WEIGHTED_NORMAL')
            normals.keep_sharp = True
            normals.weight = 52


@contextmanager
def block(name, bevel=0., segments=1):
    global buf
    old = buf
    buf = Mesh(name, bevel, segments)
    try:
        yield
        buf.flush()
    finally:
        buf = old


def face(points, color, smooth=False):
    n = buf.points(points)
    buf.face(range(n, n+len(points)), color, smooth)


def prism(coords, delta, color):
    """Extrude any simple flat polygon, correcting its normal at the near cap."""
    points = list(map(V, coords))
    delta = V(delta)
    n = len(points)
    if sum(points[i].cross(points[(i+1)%n]).dot(delta) for i in range(n)) > 0.:
        points.reverse()
    base = buf.points(points + [p+delta for p in points])
    buf.face(range(base, base+n), color)
    buf.face(range(base+n*2-1, base+n-1, -1), color)
    if far and buf.name in ('Cedar sheathing','Sailcloth'):
        return
    for i in range(n):
        j = (i+1)%n
        buf.face((base+i, base+i+n, base+j+n, base+j), color)


def outline(poly, y, depth, color):
    prism([(x, y-depth*.5, z) for x, z in poly], (0, depth, 0), color)


def box(center, size, color, tilt=None):
    x, y, z = V(size)*.5
    p = V(center)
    a, b, c = X*x, Y*y, UP*z
    if tilt is not None:
        mat = Euler(tilt).to_matrix() if not isinstance(tilt, Matrix) else tilt
        a, b, c = mat @ a, mat @ b, mat @ c
    n = buf.points((p-a-b-c,p+a-b-c,p+a+b-c,p-a+b-c,p-a-b+c,p+a-b+c,p+a+b+c,p-a+b+c))
    for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        buf.face(tuple(n+i for i in f), color)


def frame(axis, tangent=None):
    axis = V(axis).normalized()
    if tangent is None:
        tangent = X if abs(axis.x) < .93 else Y
    v = axis.cross(tangent).normalized()
    return v.cross(axis).normalized(), v, axis


def beam(a, b, width, color, thickness=None, tangent=None):
    a, b = V(a), V(b)
    mat = Matrix(frame(b-a, tangent)).transposed()
    box((a+b)*.5, (width, thickness or width, (b-a).length), color, mat)


def sweep(rings, color, closed=False, caps=True, smooth=True, reverse=False):
    n, count = len(rings[0]), len(rings)
    start = buf.points(c for row in rings for c in row)
    if caps and not closed:
        seq = list(range(start, start+n))
        buf.face(seq if reverse else seq[::-1], color)
        seq = [j+(count-1)*n for j in seq]
        buf.face(seq[::-1] if reverse else seq, color)
    for i in range(count if closed else count-1):
        a = start+i*n
        b = start+((i+1)%count)*n
        for j in range(n):
            k = (j+1)%n
            ids = (a+j, a+k, b+k, b+j)
            buf.face(ids[::-1] if reverse else ids, color, smooth)


def turned(center, profile, color, sides=12, axis=UP, smooth=True, phase=0., caps=True):
    if far and sides>6:
        sides = max(5,round(sides*.62))
    p = V(center)
    a, b, d = frame(axis)
    radial = [a*cos(tau*i/sides+phase)+b*sin(tau*i/sides+phase) for i in range(sides)]
    sweep([[p+d*h+e*r for e in radial] for h, r in profile], color, smooth=smooth, caps=caps)


def pipe(points, radius, color, sides=7, closed=False, caps=True):
    if far:
        sides = min(4,sides)
        if not isinstance(radius,(list,tuple)):
            if radius<.011 and buf.name != 'Twine and stamp':
                return
            if len(points)>6 and not closed:
                points = points[:-1:2]+points[-1:]
    points = list(map(V, points))
    rings = []
    tangent = None
    n = len(points)
    for i, p in enumerate(points):
        d = points[(i+1)%n if closed else min(i+1,n-1)]-points[i-1 if closed else max(i-1,0)]
        a, b, _ = frame(d, tangent)
        tangent = a
        r = radius[i] if isinstance(radius, (list, tuple)) else radius
        rings.append([p+(a*cos(tau*j/sides)+b*sin(tau*j/sides))*r for j in range(sides)])
    sweep(rings, color, closed, caps)


def rod(a, b, r, color, sides=8, tip=None, caps=True):
    if far:
        if r<.017 and buf.name not in ('Filigree minute','Filigree hour'):
            return
        sides = min(sides,5)
    d = V(b)-V(a)
    turned(a, [(0.,r),(d.length, tip if tip is not None else r)], color, sides, d, caps=caps)


def ball(center, size, color, sides=8, bands=5, axis=UP):
    if far:
        sides,bands = 5,3
    r = size if not isinstance(size, tuple) else size[0]
    h = size if not isinstance(size, tuple) else size[1]
    profile = [(-h*cos(pi*(.055+.89*i/bands)),r*sin(pi*(.055+.89*i/bands))) for i in range(bands+1)]
    turned(center, profile, color, sides, axis)


def ring(center, radius, thickness, color, axis=FRONT, steps=24, sides=6):
    if far:
        if radius<.063:
            return
        steps,sides = max(8,steps//2),4
    p = V(center)
    a, b, d = frame(axis)
    rings = []
    for i in range(steps):
        v = i*tau/steps
        u = a*cos(v)+b*sin(v)
        rings.append([p+u*(radius+thickness*cos(j*tau/sides))-d*(thickness*sin(j*tau/sides))
                      for j in range(sides)])
    sweep(rings, color, closed=True)


def bezier(p0,p1,p2,p3,count):
    a,b,c,d = map(V,(p0,p1,p2,p3))
    return [a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*(t**3)
            for t in (i/count for i in range(count+1))]


def path_xz(points, width, depth, color):
    pts = list(map(V, points))
    verts = []
    for i, p in enumerate(pts):
        d = pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]
        normal = V((-d.z,0,d.x)).normalized()*(.5*width)
        along = Y*(depth*.5)
        verts.append([p-normal-along,p-normal+along,p+normal+along,p+normal-along])
    sweep(verts, color, smooth=False)


def info():
    deps = bpy.context.evaluated_depsgraph_get()
    triangles = 0
    counts = {}
    for obj in bpy.context.scene.objects:
        if obj.type != 'MESH':
            continue
        obj_eval = obj.evaluated_get(deps)
        tris = len(obj_eval.data.loop_triangles)
        name = obj.name.split('.')[0]
        counts[name] = counts.get(name,0)+tris
        triangles += tris
    print('OBJECTS', len(bpy.context.scene.objects), 'MATERIALS', len(palette), 'TRIANGLES', triangles)
    for name in sorted(counts, key=counts.get, reverse=True):
        print('  %6d  %s' % (counts[name], name))
    return triangles
