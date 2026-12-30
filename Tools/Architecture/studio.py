"""Isolated visual checks of evaluated geometry in a temporary Cycles studio."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def light(kind, position, look, power, color, width):
    src = bpy.data.lights.new(kind, kind)
    obj = bpy.data.objects.new(kind, src)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    obj.rotation_euler = (Vector(look)-obj.location).to_track_quat('-Z','Y').to_euler()
    src.color = color
    src.energy = power
    if kind == 'SUN':
        src.angle = width
    else:
        src.shape = 'DISK'
        src.size = width


def inspect(name,close=False):
    folder = Path(__file__).resolve().parents[2] / '.local/Architecture'
    folder.mkdir(exist_ok=True,parents=True)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    lean = 'lean' in sys.argv
    scene.cycles.samples = 4 if lean else 5
    scene.cycles.max_bounces = 2
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 1
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 1072
    scene.render.resolution_percentage = 60 if lean else 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -.1
    scene.world = bpy.data.worlds.new('Blue vault')
    world = scene.world.node_tree.nodes.get('Background')
    world.inputs[0].default_value = (.58,.74,1.,1)
    world.inputs[1].default_value = .77
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0,0,.0))
    stage = bpy.context.active_object
    stage.data.materials.append(bpy.data.materials.new('Pumice'))
    stage.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.30,.36,.32,1)
    light('SUN',(-7,-13,12),(0,0,0),4.45,(1,.831,.63),.068)
    light('AREA',(-5,6,11),(0,0,3.2),1350,(1,.91,.8),7.)
    light('AREA',(5,-5,7),(0,0,3.2),490,(1,.96,.9),4.3)
    lens = bpy.data.cameras.new('Studio')
    cam = bpy.data.objects.new('Studio', lens)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    if 'WP_Minute' in bpy.data.objects:
        bpy.data.objects['WP_Minute'].rotation_euler.y = math.radians(58)
        bpy.data.objects['WP_Hour'].rotation_euler.y = math.radians(-52)
    shots = {
      'PostOffice': [((-10.2,-18.3,6.47),(.0,.0,3.56),44),
                     ((-1.55,-8.28,1.82),(.1,-3.22,1.89),38),
                     ((14,16,14),(.0,.0,3.42),45)],
      'Cottage': [((-8.3,-12.8,5.8),(.0,0,2.68),46),((1.87,-6.48,1.93),(-.1,-2.32,1.815),36),
                   ((10,12,9),(.0,0,2.46),52)],
      'Court': [((10,-16.3,7.6),(0,0,3.06),46),((1.03,-7.97,1.67),(-1.33,-2.48,2.03),36),
                ((-12,14,11),(.0,0,3.),51)],
      'Waterwheel': [((-3.773,-7.18,4.5),(0,0,1.941),48),((1.89,-4.27,1.601),(-.239,0,1.747),51),
                    ((2.177,6.73,4.211),(0,0,1.843),49)],
      'Waterwheel': [((-3.773,-7.18,4.5),(0,0,1.941),48),((1.89,-4.27,1.601),(-.239,0,1.747),51),
                    ((2.177,6.73,4.211),(0,0,1.843),49)],
      'Beacon': [((12,-24.3,11.3),(.2,0,6.668),45),((-4.21,-8.39,12.516),(.0,.0,11.978),57),
                 ((-11.169,26.71,18.728),(0,0,6.417),46)],
      'Conservatory': [((4.779,-6.13,3.243),(0,0,1.524),52),((2.31,-5.647,1.64),(.0,-1.752,1.196),48),
                       ((4.171,6.759,4.17),(0,0,1.588),51)],
      'Workshop': [((5.816,-7.134,3.937),(.114,0,1.416),54),((5.074,-.479,1.864),(1.58,.04,1.173),49),
                   ((4.373,7.85,5.244),(0,0,1.566),52)],
      'Pergola': [((4.183,-7.528,3.878),(0,0,1.531),48),((-.667,-4.162,1.631),(-.17,.037,1.194),44),
                  ((-4.741,7.483,5.948),(0,0,1.497),51)],
      'Windmill': [((9.1,-19.7,7.1),(0,0,4.7),45),((-2.4,-7.26,1.881),(.2,-2.277,1.938),35),
                   ((-13,18,12),(.0,0,4.55),49)]
    }
    for index,(eye,p,l) in enumerate(shots[name.removesuffix("_Far")][:3 if close else 1]):
        cam.location = eye
        cam.rotation_euler = (Vector(p)-cam.location).to_track_quat('-Z','Y').to_euler()
        lens.lens = l
        scene.render.filepath = str(folder / (name+['-front','-detail','-back'][index]+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    inspect(Path(bpy.data.filepath).stem, 'near' in sys.argv)
