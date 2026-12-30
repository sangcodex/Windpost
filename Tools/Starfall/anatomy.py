"""Cage fit, deformation skeleton and garment weights for the pier cast."""
from __future__ import annotations

from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

import portrait_neck

ROOT = Path(__file__).resolve().parents[2]
SKIN = {'Evelyn':'F4BD9D', 'Kael':'C88863', 'Lyssia':'F4C5AF'}


def ramp(a, b, x):
    t = min(1, max(0, (x-a)/(b-a)))
    return t*t*(3-2*t)


def surface(name, code, metal=0., rough=.52, glow=0.):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = [((n/255+.055)/1.055)**2.4 if n>10 else n/3294.6 for n in bytes.fromhex(code)] + [1.]
    mat.metallic, mat.roughness, mat['glow'] = metal, rough, glow
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    for name,value in [('Metallic',metal),('Roughness',rough),('Base Color',mat.diffuse_color),('Emission Strength',glow),('Emission Color',mat.diffuse_color)]:
        shader.inputs[name].default_value=value
    return mat


def skin(hero, premium):
    heavy = hero == 'Kael'
    sex = 'male' if heavy else 'female'
    path = ROOT / 'ArtSource' / 'Characters' / 'BaseMeshes' / (sex+'.blend')
    with bpy.data.libraries.load(str(path)) as (reader, writer):
        writer.meshes = [sex]
    mesh = writer.meshes[0]
    mesh.materials.append(surface('Sunkissed', SKIN[hero], rough=.61))
    for v in mesh.vertices:
        x,y,z = v.co
        s = 1 if x>0 else -1
        neck = ramp(1.371 if heavy else 1.33,1.43 if heavy else 1.394,z)
        arm = ramp(.135,.184,abs(x))*ramp(1.36,1.26,z)
        if heavy:
            v.co = (x*1.025, y+.016*neck, z*1.058)
        else:
            lift = 1.078*z + .009*ramp(.86,1.25,z) - .024*ramp(1.325,1.42,z)*ramp(.052,.146,abs(x)) + .055*ramp(1.395,1.428,z)
            # Recenter neck over clavicles, open the axilla, retain the original deltoid loops.
            x = x*(1.09-.105*arm) + s*.009*ramp(.12,.18,abs(x))*ramp(1.16,1.26,z)
            y = y*(1.15-.13*arm-.13*neck)+.008+.018*neck
            outer=ramp(.124,.167,abs(x))*ramp(1.46,1.27,lift)
            x += s*.031*outer
            y += .038*ramp(.0,-.12,y)*ramp(1.466,1.28,lift) - .024*outer
            if hero=='Lyssia':
                x *= 1-.034*ramp(.16,.07,abs(x))
                y *= .96
            v.co = (x,y,lift)
    cage = bpy.data.objects.new('Fit reference - '+hero, mesh)
    bpy.context.collection.objects.link(cage)
    cage.hide_set(True)
    cage.hide_render = True
    surface_mesh = mesh.copy()
    obj = bpy.data.objects.new('Clavicles and deltoids',surface_mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    bm.from_mesh(surface_mesh)
    chest,arm = (1.322,1.241) if premium or hero=='Lyssia' else (1.34,1.22)
    def masked(v):
        x,y,z = v.co
        if z>1.535 and y<-.069:
            return True
        if heavy:
            return z<1.406 or z>1.581 or abs(x)>.155
        return z>1.581 or z<arm or (z<chest and abs(x)<(.156 if z>1.274 and y>=-.046 else .185))
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if masked(v)],context='VERTS')
    portrait_neck.extend(bm,hero)
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=1,use_grid_fill=True,smooth=.8)
    bm.to_mesh(surface_mesh)
    bm.free()
    obj['region']='skin'
    attr=surface_mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
    for p in surface_mesh.polygons:
        p.use_smooth=True
    for v in surface_mesh.vertices:
        x,y,z=v.co
        shadow=.17*ramp(1.456,1.537,z)+.09*ramp(1.386,1.315,z)
        attr.data[v.index].color=(1-shadow*.64,1-shadow,1-shadow,1)
    return obj


def skeleton(hero):
    heavy=hero=='Kael'
    joints={}
    def joint(name,parent,head,tail=None):
        joints[name]=(parent,Vector(head),Vector(tail) if tail else Vector(head)+Vector((0,0,.043)))
    joint('Root','',(0,0,0))
    joint('Hips','Root',(0,0,.945),(0,0,1.10))
    joint('Spine','Hips',(0,0,1.10),(0,0,1.29))
    joint('Chest','Spine',(0,0,1.29),(0,0,1.466))
    joint('Neck','Chest',(0,0,1.466),(0,0,1.54))
    joint('Head','Neck',(0,0,1.54),(0,-.01,1.77))
    joint('Hair','Head',(0,.127,1.62),(0,.184,1.37))
    joint('HairTip','Hair',(0,.184,1.37),(0,.21,1.11))
    joint('Cape','Chest',(0,.115,1.428),(0,.181,1.06))
    joint('CapeTip','Cape',(0,.181,1.06),(0,.237,.71))
    joint('Back_Weapon','Chest',(0,.203,1.266))
    joint('Head_Accessory','Head',(0,0,1.767))
    joint('VFX_Chest','Chest',(0,-.16,1.31))
    for side,s in [('L',1),('R',-1)]:
        a=.035 if heavy else 0
        d=.018 if heavy else 0
        def pt(x,y,z):
            return (s*(x+a),y,z)
        def leg(x,y,z):
            return (s*(x+d),y,z)
        start=pt(.183,0,1.4)
        mid=pt(.282,.012,1.117)
        wrist=pt(.34,-.052,.863)
        hand=pt(.349,-.076,.787)
        joint('Shoulder'+side,'Chest',(s*.073,0,1.41),start)
        joint('UpperArm'+side,'Shoulder'+side,start,mid)
        joint('LowerArm'+side,'UpperArm'+side,mid,wrist)
        joint('Hand'+side,'LowerArm'+side,wrist,hand)
        joint('Weapon_'+side,'Hand'+side,hand,pt(.349,-.16,.787))
        joint('VFX_Hand_'+side,'Hand'+side,hand)
        joint('Hip_Weapon_'+side,'Hips',leg(.192,.028,.955))
        for i in range(4):
            y=-.076+(i-1.5)*.021
            middle=pt(.331,y,.762)
            joint(f'Finger{side}{i}','Hand'+side,pt(.372,y,.768),middle)
            joint(f'Tip{side}{i}',f'Finger{side}{i}',middle,pt(.323,y,.795))
        joint('Thumb'+side,'Hand'+side,pt(.36,-.113,.82),pt(.314,-.088,.799))
        joint('Skirt'+side,'Hips',leg(.131,.037,.997),leg(.19,.082,.62))
        joint('UpperLeg'+side,'Hips',leg(.092,0,.945),leg(.108,-.024,.525))
        joint('LowerLeg'+side,'UpperLeg'+side,leg(.108,-.024,.525),leg(.125,0,.101))
        joint('Foot'+side,'LowerLeg'+side,leg(.125,0,.101),leg(.125,-.13,.049))
        joint('Toes'+side,'Foot'+side,leg(.125,-.13,.049),leg(.125,-.21,.045))
        joint('VFX_Foot_'+side,'Foot'+side,leg(.125,-.035,.012))
    return joints


def rig(joints):
    data=bpy.data.armatures.new('Expedition')
    obj=bpy.data.objects.new('Starfall',data)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,start,end) in joints.items():
        bone=data.edit_bones.new(name)
        bone.head,bone.tail=start,end
        if parent:
            bone.parent=data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj


def weights(region,v):
    x,y,z=v
    side='L' if x>0 else 'R'
    if region[-1:] in ('L','R'):
        side=region[-1]
    def blend(a,b,mix):
        return {a:1-mix,b:mix}
    if region=='skin':
        if z>1.534:
            return blend('Neck','Head',ramp(1.534,1.59,z))
        shoulder=ramp(.133,.209,abs(x))*ramp(1.49,1.356,z)
        neck=ramp(1.437,1.51,z)
        return {'Chest':(1-shoulder)*(1-neck),'Neck':neck,'UpperArm'+side:shoulder*(1-neck)}
    if region.startswith('arm'):
        if z<.976:
            return blend('Hand'+side,'LowerArm'+side,ramp(.827,.892,z))
        return blend('LowerArm'+side,'UpperArm'+side,ramp(1.057,1.18,z))
    if region.startswith('hand'):
        return {'Hand'+side:1}
    if region.startswith('leg'):
        if z<.25:
            return blend('Foot'+side,'LowerLeg'+side,ramp(.081,.162,z))
        if z>.779:
            return blend('UpperLeg'+side,'Hips',ramp(.837,.992,z))
        return blend('LowerLeg'+side,'UpperLeg'+side,ramp(.458,.592,z))
    if region.startswith('skirt'):
        return blend('Skirt'+side,'Hips',ramp(.832,1.005,z))
    if region=='cape':
        if z>1.3:
            return blend('Cape','Chest',ramp(1.331,1.44,z))
        return blend('CapeTip','Cape',ramp(.89,1.192,z))
    if z<1.109:
        return blend('Hips','Spine',ramp(.96,1.16,z))
    return blend('Spine','Chest',ramp(1.126,1.313,z))


def bind(obj,armature,face=False):
    if not len(obj.vertex_groups):
        rigid=obj.get('bone','Head' if face else '')
        for v in obj.data.vertices:
            group={rigid:1} if rigid else weights(obj.get('region','torso'),v.co)
            for key,value in group.items():
                if value<.0001:
                    continue
                if key not in armature.data.bones:
                    raise ValueError((obj.name,key))
                vg=obj.vertex_groups.get(key) or obj.vertex_groups.new(name=key)
                vg.add([v.index],value,'REPLACE')
    mod=obj.modifiers.new('Expedition','ARMATURE')
    mod.object=armature
    obj.parent=armature
