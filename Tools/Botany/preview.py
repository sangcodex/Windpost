"""Render a reproducible contact-light test of the actual editable models."""
from pathlib import Path
import argparse
import sys
import math

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ART = ROOT / 'ArtSource/Botany'
LOCAL = ROOT / '.local/Botany'
LOCAL.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(HERE))
from flora_mesh import material

parser = argparse.ArgumentParser()
parser.add_argument("models", nargs="+")
parser.add_argument("--view", default="front", choices=["front","back","top","detail","ground","street","forest"])
parser.add_argument("--size", type=int, default=930)
parser.add_argument("--samples", type=int, default=6)
parser.add_argument("--name", default="")
parser.add_argument("--focus", nargs=4, type=float, default=None)
options = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = options.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 1
scene.cycles.glossy_bounces = 1
scene.cycles.transparent_max_bounces = 2
scene.cycles.use_adaptive_sampling = True
scene.render.resolution_percentage = 100
scene.render.resolution_x = options.size
scene.render.resolution_y = int(options.size * (.62 if len(options.models)>1 else .87))
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.render.image_settings.file_format = 'PNG'
scene.world = bpy.data.worlds.new('Northern light')
scene.world.color = (.55, .71, .87)

def light(name, direction, color, strength, angle):
    data = bpy.data.lights.new(name, 'SUN')
    data.energy = strength
    data.angle = angle
    data.color = color
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.rotation_euler = (-Vector(direction)).to_track_quat('-Z','Y').to_euler()

light('Sun', (4.4, -2.7, 6), (1.,.835,.65), 5.25, .11)
light('Sky rim', (-1.5, 2.25, 1.4), (.85,.91,1), 1.3, .29)

points = []
groups = []
for name in options.models:
    with bpy.data.libraries.load(str(ART / (name + '.blend'))) as (src, dst):
        dst.objects = src.objects
    group = dst.objects
    for obj in group:
        scene.collection.objects.link(obj)
    extent = max(abs(p[0]) for obj in group for p in obj.bound_box)
    groups.append((group, extent))
adj = 0.76 if options.view=='forest' else 1.07
x0 = -sum(extent * adj for group, extent in groups)
for i, (group, extent) in enumerate(groups):
    x0 += extent * adj
    pos = Vector((x0, (math.cos(2.4 * i) * 1.4 if options.view=='forest' else 0), 0))
    for obj in group:
        obj.location += pos
        points.extend([v.co + pos for v in obj.data.vertices])
    x0 += extent * adj
for m in bpy.data.materials:
    color = tuple(m.diffuse_color)
    if m.node_tree is None:
        m.use_nodes = True
    if "Principled BSDF" in m.node_tree.nodes:
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = color
    if m.name.startswith(('Leaf_', 'Petal_', 'Flower_', 'Needle_', 'Stem_', 'Moss_', 'Grass_')):
        color = tuple(m.diffuse_color)
        nodes = m.node_tree.nodes
        nodes.clear()
        out = nodes.new('ShaderNodeOutputMaterial')
        base = nodes.new('ShaderNodeBsdfDiffuse')
        base.inputs['Color'].default_value = color
        translucent = nodes.new('ShaderNodeBsdfTranslucent')
        translucent.inputs['Color'].default_value = color
        mix = nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value = .24
        m.node_tree.links.new(base.outputs[0], mix.inputs[1])
        m.node_tree.links.new(translucent.outputs[0], mix.inputs[2])
        m.node_tree.links.new(mix.outputs[0], out.inputs[0])

bpy.ops.mesh.primitive_plane_add(size=120.0)
plane = bpy.context.object
ground = material('Grass_96aa79')
if ground.node_tree is None:
    ground.use_nodes = True
ground.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = tuple(ground.diffuse_color)
plane.data.materials.append(ground)
plane.location.z = -.002
camera = bpy.data.cameras.new('Inspector')
obj = bpy.data.objects.new('Inspector', camera)
scene.collection.objects.link(obj)
scene.camera = obj
camera.type = 'ORTHO'
axis = Vector({'front':(.47,-1,.19),'back':(-.57,1,.22),'top':(.62,-1,1.04),
               'detail':(.2,-1,.24),'ground':(.26,-1,.41),'street':(.05,-1,.10),'forest':(.19,-1,.38)}[options.view]).normalized()
quat = (-axis).to_track_quat('-Z','Y')
obj.rotation_euler = quat.to_euler()
rot = quat.inverted()
local = [rot @ p for p in points]
mins = Vector(min(p[i] for p in local) for i in range(3))
maxs = Vector(max(p[i] for p in local) for i in range(3))
size = maxs - mins
focus = quat @ ((maxs + mins) * .5)
scale = max(size.x, size.y * scene.render.resolution_x / scene.render.resolution_y) * 1.12
if options.view=='detail':
    focus.z += size.y * .164
    scale *= .42
if options.view=='ground':
    focus.z *= .39
    scale *= .48
if options.focus:
    focus = Vector(options.focus[:3])
    scale = options.focus[-1]
camera.ortho_scale = scale
obj.location = focus + axis * 32.
label = options.name or '-'.join(options.models) + '-' + options.view
scene.render.filepath = str(LOCAL / (label + '.png'))
bpy.ops.render.render(write_still=True)
