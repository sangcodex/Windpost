"""Small bulk builders for meter-scale, double-sided botanical meshes."""
from math import cos, sin, tau
from random import Random

import bpy
from mathutils import Vector

UP = Vector((0, 0, 1))
X = Vector((1, 0, 0))
Y = Vector((0, 1, 0))
ORIGIN = Vector((0, 0, 0))
GOLDEN = 2.399963229728653


def radial(angle):
    return Vector((cos(angle), sin(angle), 0))


def jitter(rng, radius=1.0):
    return Vector((rng.uniform(-radius, radius), rng.uniform(-radius, radius), rng.uniform(-radius, radius)))


def unit(v):
    return v.normalized() if v.length_squared > 1e-16 else UP.copy()


def frame(axis):
    z = unit(axis)
    x = unit(z.cross(Y if abs(z.y) < .94 else X))
    return x, z.cross(x)


def curve(points, steps=3):
    """Centrally supported cubic through path samples including terminal anchors."""
    if steps == 1:
        return points
    result = []
    last = len(points) - 1
    for i in range(last):
        a, b, c, d = points[max(0, i - 1)], points[i], points[i + 1], points[min(last, i + 2)]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            result.append(b + .5 * ((c - a) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3))
    return result + [points[-1]]


def interp(path, t):
    n = len(path) - 1
    f = max(0.0, min(t, 1.0)) * n
    i = min(n - 1, int(f))
    return path[i] * (1 + i - f) + path[i + 1] * (f - i)


def linear(hexcode):
    def convert(i):
        x = int(hexcode[i:i + 2], 16) / 255.0
        return x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
    return (convert(0), convert(2), convert(4), 1.0)


def material(tag):
    key, color = tag.split('_')
    if tag in bpy.data.materials:
        return bpy.data.materials[tag]
    mat = bpy.data.materials.new(tag)
    mat.diffuse_color = linear(color)
    mat.roughness = .9 if key in ('Wood', 'Bark', 'Stone') else .68
    shader_colors(mat)
    return mat


def shader_colors(mat):
    """The editable Blender view and the engine data use the same linear base color."""
    group = mat.name.split('_', 1)[0]
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    bsdf = nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = mat.diffuse_color
    bsdf.inputs["Roughness"].default_value = mat.roughness
    if group == "Stone" and not bsdf.inputs["Base Color"].is_linked:
        pigment = nodes.new("ShaderNodeVertexColor")
        pigment.layer_name = "Tint"
        pigment.location = (-690, 290)
        mixer = nodes.new("ShaderNodeMixRGB")
        mixer.blend_type = 'MULTIPLY'
        mixer.location = (-440, 300)
        mixer.inputs[0].default_value = 1
        mixer.inputs[1].default_value = mat.diffuse_color
        links.new(pigment.outputs["Color"], mixer.inputs[2])
        links.new(mixer.outputs[0], bsdf.inputs["Base Color"])
    if group in {"Leaf", "Needle", "Grass", "Petal", "Flower", "Stem", "Moss"} and not nodes.get("Leaf scatter"):
        translucent = nodes.new("ShaderNodeBsdfTranslucent")
        translucent.inputs["Color"].default_value = mat.diffuse_color
        translucent.location = (-220, -290)
        mixer = nodes.new("ShaderNodeMixShader")
        mixer.name = "Leaf scatter"
        mixer.location = (150, 300)
        mixer.inputs[0].default_value = .218
        out = nodes.get("Material Output")
        out.location = (420, 300)
        links.new(bsdf.outputs[0], mixer.inputs[1])
        links.new(translucent.outputs[0], mixer.inputs[2])
        links.new(mixer.outputs[0], out.inputs["Surface"])


def shades(prefix, colors):
    return [prefix + '_' + item for item in colors.split()]


class Batch:
    """One Blender object with a small set of material slots and smooth mesh islands."""

    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.slots = {}
        self.mats = []
        self.smooth = []

    def add(self, points, faces, color, smooth=True):
        base = len(self.verts)
        self.verts.extend(points)
        index = self.slots.setdefault(color, len(self.slots))
        for face in faces:
            self.faces.append(tuple(k + base for k in face))
            self.mats.append(index)
            self.smooth.append(smooth)

    def tri(self, a, b, c, color):
        self.add((a, b, c), ((0, 1, 2),), color)

    def quad(self, a, b, c, d, color):
        self.add((a, b, c, d), ((0, 1, 2, 3),), color)

    def tube(self, path, radii, color, sides=6, relief=0.0, twist=0.0, grain=None, flat=False):
        n = len(path)
        if type(radii) in (float, int):
            radii = [radii] * n
        if len(radii) != n:
            radii = [interp(radii, i / (n - 1)) for i in range(n)]
        angles = [tau * i / sides for i in range(sides)]
        verts = []
        x, _ = frame(path[1] - path[0])
        for i, (p, radius) in enumerate(zip(path, radii)):
            z = unit(path[min(n - 1, i + 1)] - path[max(0, i - 1)])
            x = unit(x - z * x.dot(z))
            y = z.cross(x)
            t = i / (n - 1)
            for a in angles:
                phase = a + twist * t
                swell = 1.0 + relief * (.59 * sin(5 * a) + .34 * cos(7 * a + 2 * t) + .21 * sin(a * 3 - 8 * t))
                verts.append(p + radius * swell * (x * cos(phase) + y * sin(phase)))
        faces = []
        for i in range(n - 1):
            for j in range(sides):
                v0 = i * sides + j
                v1 = i * sides + (j + 1) % sides
                faces.append((v0, v1, v1 + sides, v0 + sides))
        self.add(verts, faces, color, not flat)
        if grain:
            for j, tag in enumerate(grain):
                if not tag:
                    continue
                index = self.slots.setdefault(tag, len(self.slots))
                for i in range(n - 1):
                    self.mats[-len(faces) + i * sides + j] = index
        self.add(verts[:sides][::-1], [tuple(range(sides))], color, False)
        self.add(verts[-sides:], [tuple(range(sides))], color, False)

    def bud(self, p, size, color, axis=UP, sides=6, rings=3):
        """Closed tapered seed or flower heart with correct ellipsoid normals."""
        x, y = frame(axis)
        axis = unit(axis)
        a, b, h = size
        verts = [p - h * axis]
        for j in range(1, rings):
            phi = tau * j / (rings * 2)
            for i in range(sides):
                u = tau * i / sides + j * .21
                verts.append(p + sin(phi) * (a * cos(u) * x + b * sin(u) * y) - h * cos(phi) * axis)
        verts.append(p + axis * h)
        faces = []
        for i in range(sides):
            k = (i + 1) % sides
            faces.append((0, 1 + k, 1 + i))
            for j in range(rings - 2):
                base = 1 + j * sides
                faces.append((base + i, base + k, base + k + sides, base + i + sides))
            base = len(verts) - sides - 1
            faces.append((base + i, base + k, len(verts) - 1))
        self.add(verts, faces, color)

    def leaf(self, root, tip, side, color, bow=.0, fold=.0, fine=1):
        """Arc and fold are meters along the plane normal. Side is the half width."""
        d = tip - root
        normal = unit(d.cross(side))
        if normal.z < 0:
            side = -side
            normal = -normal
        mid = root + d * .46 + normal * bow
        if fine == 0:
            self.add([root, mid - side, tip, mid + side], [(0, 1, 2, 3)], color)
            return
        if fine == 1:
            self.add([root, mid - side, mid + normal * fold, mid + side, tip],
                     [(0, 1, 2), (0, 2, 3), (1, 4, 2), (2, 4, 3)], color)
            return
        verts = [root]
        for t, w in [(.23, .79), (.52, 1.0), (.79, .61)]:
            center = root + d * t + normal * sin(t * tau * .5) * bow
            verts.extend([center - side * w, center + normal * fold * w, center + side * w])
        verts.append(tip)
        faces = [(0, 1, 2), (0, 2, 3), (7, 10, 8), (8, 10, 9)]
        for i in (1, 4):
            faces.extend([(i, i + 3, i + 4, i + 1), (i + 1, i + 4, i + 5, i + 2)])
        self.add(verts, faces, color)

    def blade(self, points, width, color):
        verts = []
        n = len(points) - 1
        for j in range(n):
            side = width * (1 - (j / n) ** 2)
            verts.extend([points[j] - side, points[j] + side])
        verts.append(points[-1])
        faces = [(i, i + 2, i + 3, i + 1) for i in range(0, 2 * (n - 1), 2)]
        faces.append((2 * n - 2, 2 * n, 2 * n - 1))
        self.add(verts, faces, color)

    def object(self):
        if not self.faces:
            return
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for name in self.slots:
            mesh.materials.append(material(name))
        mesh.polygons.foreach_set("material_index", self.mats)
        mesh.polygons.foreach_set("use_smooth", self.smooth)
        mesh.update()
        if mesh.validate(verbose=False):
            raise RuntimeError("Invalid mesh " + self.name)
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj


class Plant:
    def __init__(self, seed, lod=0):
        self.lod = lod
        self.far = lod == 2
        self.mid = lod == 1
        self.seed = seed
        self.rng = Random(seed)
        self.stream = Random(seed + 83)
        self.wood = Batch("Heartwood")
        self.green = Batch("Foliage")
        self.flowers = Batch("Inflorescences")
        self.detail = Batch("Accents")

    def finish(self):
        return [obj for part in (self.wood, self.green, self.flowers, self.detail) if (obj := part.object())]
