"""Two-thread temporary prop review, with a corner view of each site."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import *


def review(names):
    reset(523)
    for i,name in enumerate(names):
        with bpy.data.libraries.load(str(DEST/(name+".blend"))) as (src,dst):
            dst.objects=src.objects
        rotation=Matrix.Rotation(.267 if i%2==0 else -.287,3,"Z")
        pos=V(((i-(len(names)-1)*.5)*2.55,.0,.0))
        for obj in dst.objects:
            bpy.context.collection.objects.link(obj)
            if not obj.parent:
                obj.location=pos+rotation@obj.location
                obj.rotation_euler=rotation.to_euler()
    sys.path.insert(0,str(HERE.parent/"Architecture"))
    from studio import light
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=3
    scene.cycles.max_bounces=2
    scene.cycles.use_denoising=True
    scene.render.resolution_x=1112 if len(names)>=3 else 672
    scene.render.resolution_y=556
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.14
    scene.world=bpy.data.worlds.new("Exterior")
    sky=scene.world.node_tree.nodes.get("Background")
    sky.inputs[0].default_value=(.61,.74,1.,1.)
    sky.inputs[1].default_value=.593
    bpy.ops.mesh.primitive_plane_add(size=135,location=(0,0,-.003))
    base=bpy.context.active_object
    mat=bpy.data.materials.new("Stage")
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.37,.39,.415,1.)
    base.data.materials.append(mat)
    light('SUN',(-5,-9,7),(0,0,1),3.16,(1,.836,.674),.131)
    light('AREA',(3.,2.1,6.),(0,0,1.3),547.,(1.,.89,.74),4.6)
    lens=bpy.data.cameras.new("Lens")
    obj=bpy.data.objects.new("Lens",lens)
    bpy.context.collection.objects.link(obj)
    scene.camera=obj
    v=V((0,0,1.29 if names[0]=="Inn" else 1.77))
    obj.location=v+V((.0,-9.,3.))
    obj.rotation_euler=(v-obj.location).to_track_quat('-Z','Y').to_euler()
    lens.type="ORTHO"
    lens.ortho_scale=max(4.22,len(names)*2.62)
    scene.render.filepath=str(ROOT/".local"/"Wilds"/"Worksites"/(names[0]+".png"))
    bpy.ops.render.render(write_still=True)


review(sys.argv[sys.argv.index("--")+1:])
