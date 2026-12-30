"""Assemble saved modular meshes in a separate perspective test scene."""
from __future__ import annotations

from math import pi, radians
from pathlib import Path

import bpy
from mathutils import Vector

from geo import reset

TURN = pi*.5


class Yard:
    """Load one copy per file; linked geometry, independent hinges. Example: Yard(source, output)."""

    def __init__(self, source: Path, output: Path):
        reset(7313)
        self.source = source
        self.output = output
        self.scene = bpy.context.scene
        self.groups = {}
        scene = self.scene
        scene.render.engine = 'CYCLES'
        scene.cycles.samples = 5
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 3
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
        scene.view_settings.exposure = -.08
        scene.world = bpy.data.worlds.new("Tideplain")
        self.sky = scene.world.node_tree.nodes['Background']
        self.sky.inputs[0].default_value = (.62,.775,1.,1)
        self.sky.inputs[1].default_value = .67
        bpy.ops.object.camera_add(location=(0,-14,7))
        scene.camera = bpy.context.object
        scene.camera.data.type = 'PERSP'
        self.sun = self.light("SUN",(-6,-9,12),4.13,(1,.809,.59),.09)
        self.fill = self.light("AREA",(4,-9,8),620,(.67,.893,1),8)
        self.rim = self.light("AREA",(-7,7,8),1410,(1,.759,.421),5)

    def light(self,kind,pos,power,color,width):
        bpy.ops.object.light_add(type=kind,location=pos)
        lamp = bpy.context.object
        lamp.rotation_euler = (Vector((0,0,1))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        lamp.data.energy = power
        lamp.data.color = color
        if kind=="SUN":
            lamp.data.angle = width
        elif kind=="POINT":
            lamp.data.shadow_soft_size = width
        else:
            lamp.data.size = width
        return lamp

    def place(self, name, x, y, z=0, rot=0, opened=0, *, human=False):
        if name not in self.groups:
            folder = self.source.parent/"Hunters" if human else self.source
            with bpy.data.libraries.load(str(folder / f"{name}.blend"),link=False) as (data,dst):
                dst.objects = list(data.objects)
            self.groups[name] = dst.objects
            for obj in dst.objects:
                if obj.type!="MESH":
                    continue
                for mat in obj.data.materials:
                    if not mat.name.startswith("Glow_"):
                        continue
                    node = mat.node_tree.nodes["Principled BSDF"]
                    node.inputs["Emission Strength"].default_value = 3.4
                    node.inputs["Emission Color"].default_value = mat.diffuse_color
        source = self.groups[name]
        clones = {obj:obj.copy() for obj in source}
        parent = bpy.data.objects.new(name,None)
        parent.location = (x,y,z)
        parent.rotation_euler.z = rot
        bpy.context.collection.objects.link(parent)
        for orig, obj in clones.items():
            obj.parent = clones.get(orig.parent, parent)
            bpy.context.collection.objects.link(obj)
            if orig.name.split(".")[0]=="WP_Door":
                obj.rotation_euler.z = radians(opened)
        return parent

    def shot(self,name,eye,target,mm,pixels=1100,ratio=1.565):
        cam = self.scene.camera
        cam.location = eye
        cam.data.lens = mm
        cam.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        self.scene.render.resolution_x = pixels
        self.scene.render.resolution_y = round(pixels/ratio)
        self.scene.render.filepath = str(self.output / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    def ground(self,z,wet=False):
        bpy.ops.mesh.primitive_plane_add(size=1800,location=(0,0,z))
        mesh = bpy.context.object
        mat = bpy.data.materials.new("Estuary" if wet else "Dune")
        mesh.data.materials.append(mat)
        tree = mat.node_tree
        node = tree.nodes["Principled BSDF"]
        node.inputs["Base Color"].default_value = (.034,.192,.217,1) if wet else (.248,.27,.258,1)
        node.inputs["Roughness"].default_value = .293 if wet else .799
        if wet:
            bump = tree.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = .35
            bump.inputs["Distance"].default_value = .035
            noise = tree.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 2.09
            tex = tree.nodes.new("ShaderNodeTexCoord")
            tree.links.new(tex.outputs["Object"],noise.inputs["Vector"])
            tree.links.new(noise.outputs["Fac"],bump.inputs["Height"])
            tree.links.new(bump.outputs["Normal"],node.inputs["Normal"])


def _lodge(yard):
    place = yard.place
    yard.ground(-1.177,True)
    for x in (-4,0,4):
        for y in (-4,0,4):
            place("OakFloor" if y<0 or x!=0 else "StoneFloor",x,y)
    for x in (-5.85,-2,2,5.85):
        for y in (-5.85,-2,2,5.85):
            place("OakPillar",x,y,-3.16)
    for x in (-5.858,-2.144):
        for y in (-1.854,1.847):
            place("OakPillar",x,y)
    for y in (0,4):
        place("OakFloor",0,y,3)
        place("StoneWindow",2,y,0,TURN)
        place("StonePanel",-2,y,0,-TURN)
        place("OakDoor" if y==0 else "OakPanel",-2,y,3,-TURN)
        place("OakWindow",2,y,3,TURN)
        place("Gable",0,y,6)
    place("StoneDoor",0,-2,0,0,66)
    place("OakWindow",0,-2,3)
    place("StoneWindow",0,6,0,pi)
    place("OakPanel",0,6,3,pi)
    place("OakFloor",-4,0,3)
    place("OakFloor",-4,4,3)
    place("OakStair",-4,-4,0,pi)
    place("OakDoor",-4,2,3,0,95)
    place("OakWindow",-6,4,3,-TURN)
    place("OakPanel",-4,6,3,pi)
    place("Gable",-4,4,6)
    place("OakPanel",-4,2)
    place("StonePanel",-6,4,0,-TURN)
    place("OakPanel",-4,6,0,pi)
    place("OakDoor",4,2,0,0,0)
    place("OakWindow",6,4,0,TURN)
    place("OakPanel",4,6,0,pi)
    place("Gable",4,4,3)
    for x in (-4,4):
        for y in (0,-4):
            place("OakRail",x*1.482,y,0,TURN)
    place("OakRail",-5.931,0,3,-TURN)
    place("OakRail",4,-5.94)
    place("Reef",-3.749,-1.136,3,.64,human=True)
    place("Aegis",1.285,-3.116,.003,-.688,human=True)
    yard.light("POINT",(0,1.12,5.164),137,(1,.626,.26),.649)
    yard.light("POINT",(-3.985,3.18,4.663),91,(1,.626,.26),.649)
    yard.light("POINT",(0,.479,1.647),128,(1,.626,.26),.649)
    yard.shot("lodge",(-12.731,-21.828,11.094),(-.06,-.017,2.617),39,1500)
    yard.shot("stern",(15.881,19.203,12.947),(0,.531,2.804),41)
    yard.shot("threshold",(2.76,-7.183,2.025),(-.253,-1.984,1.427),37,924,1.414)
    yard.shot("landing",(-5.879,-4.068,4.623),(-3.089,1.042,4.243),36)
    yard.shot("stairs",(-9.11,-9.444,3.612),(-3.559,-3.88,1.904),37)
    yard.shot("inside",(.237,4.307,4.455),(.19,-2,4.542),32)
    yard.shot("roof",(-5.384,-5.412,13.845),(-.523,1.192,5.347),44)
    yard.sky.inputs[1].default_value = .121
    yard.sun.data.energy = .653
    yard.sun.data.color = (.396,.526,1)
    yard.fill.data.energy = 181
    yard.rim.data.energy = 513
    for xyz in ((0,-.422,1.736),(0,-.498,4.553),(-4,3.601,4.311),
                (4,3.161,1.928),(.816,-2.392,1.871),(-3.765,1.843,4.81)):
        yard.light("POINT",xyz,193,(1,.346,.054),.71)
    yard.shot("dusk",(15.680,-19.964,8.684),(0,.348,2.531),40,1330)


def _fort(yard):
    place = yard.place
    yard.ground(-.037)
    place("SquareTower",-6,0)
    place("RoundTower",6,0)
    for s in (-1,1):
        place("Battlement",2*s,0)
        place("OakStair",6*s,4)
        place("StoneFloor",6*s,-4)
    for x in (-2,2):
        place("StoneFloor",x,-4)
    for x in (-6,-2,2,6):
        yard.light("POINT",(x,.159,2.52),115,(1,.69,.34),.716)
    place("Kestrel",6.255,-2.331,.008,-.963,human=True)
    place("Rivet",-5.87,1.02,3,-.369,human=True)
    yard.shot("fort",(9.874,-21.373,9.578),(0,-.171,1.297),38,1510,1.895)
    yard.shot("access",(-9.937,19.649,9.848),(-.098,.521,1.233),37)
    yard.shot("towers",(8.412,-8.153,2.197),(5.565,-.614,1.738),43,860,1.208)
    yard.shot("gate",(-6.304,-6.095,1.788),(-6.01,-1.898,1.441),35,840,1.185)
    yard.shot("passage",(3.832,.183,1.711),(-1.754,0,1.62),31)


def _joinery(yard):
    yard.ground(-.159)
    for i, name in enumerate(("OakDoor","OakWindow","OakPanel")):
        x = 4*(i-1)
        yard.place("OakFloor",x,-2)
        yard.place(name,x,0)
        yard.place(name.replace("Oak","Stone"),x,0,3)
    yard.shot("catalogue",(-1.588,-19.231,5.863),(-.198,0,2.672),47,1450,1.653)
    yard.shot("reverse",(3.691,17.594,6.21),(.305,0,2.912),44,1230)
    yard.shot("doors",(-6.601,-6.12,3.255),(-4,-.171,3),30,890,.822)


def photographs(source: Path, output: Path):
    for assembly in (_lodge,_fort,_joinery):
        assembly(Yard(source,output))
