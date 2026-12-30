"""Pack editable Blender surfaces into a shared Generic Unity skeleton."""
from __future__ import annotations

import gzip
import sys
from collections import defaultdict
from pathlib import Path
from struct import pack

import bpy

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))

import anatomy
import choreography
import portrait
import relics
import tailor

LOOKS={'Evelyn':('Evelyn',False),'Kael':('Kael',False),'Lyssia':('Lyssia',False),
       'Rose':('Evelyn',True),'Meteor':('Kael',True),
       'Drift':('Evelyn',False),'Strand':('Kael',False)}


def point(p):
    return p.x,p.z,-p.y


def name(s):
    b=s.encode()
    return pack('<H',len(b))+b


def byte(f):
    return round(max(0,min(1,f))*255)


def coastal_surface(body, ratio):
    """Simplify a runtime copy, retaining every loop along the raised fabric edges."""
    from mathutils.bvhtree import BVHTree
    obj=body.copy()
    obj.data=body.data.copy()
    bpy.context.collection.objects.link(obj)
    obj.modifiers.clear()
    source=obj.data
    seam={i for f in source.polygons if f.material_index>1 for i in f.vertices}
    mask=obj.vertex_groups.new(name='Interior')
    mask.add([v.index for v in source.vertices if v.index not in seam],1,'REPLACE')
    reduce=obj.modifiers.new('Coastal interior','DECIMATE')
    reduce.vertex_group=mask.name
    reduce.vertex_group_factor=1
    reduce.use_collapse_triangulate=True
    reduce.ratio=ratio
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(graph),preserve_all_data_layers=True,depsgraph=graph)
    obj.modifiers.clear()
    obj.data=mesh
    obj.vertex_groups.remove(obj.vertex_groups['Interior'])
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[list(f.vertices) for f in mesh.polygons])
    errors=sorted(tree.find_nearest(v.co)[3]*1000 for v in source.vertices)
    print('Coastal deviation in mm', 'p99',errors[int(len(errors)*.99)],'max',errors[-1])
    if errors[-1]>.6 or errors[int(len(errors)*.99)]>.24:
        raise ValueError('Coastal surface exceeds the fitting tolerance')
    bpy.data.meshes.remove(source)
    return obj


def geometry(objects,bones,far=False):
    vertices=bytearray()
    indices=[]
    shapes=defaultdict(list)
    count=0
    dg=bpy.context.evaluated_depsgraph_get()
    for ob in objects:
        mesh=ob.evaluated_get(dg).data if far else ob.data
        mesh.calc_loop_triangles()
        tint=mesh.color_attributes.get('Tint')
        uv=mesh.uv_layers.active
        groups=[bones.index(g.name) for g in ob.vertex_groups]
        keys=mesh.shape_keys.key_blocks[1:] if not far and mesh.shape_keys else ()
        seen={}
        for tri in mesh.loop_triangles:
            for j in reversed(tri.loops):
                idx=mesh.loops[j].vertex_index
                v=mesh.vertices[idx]
                normal=mesh.corner_normals[j].vector
                st=uv.data[j].uv[:] if uv else (v.co.x+v.co.y,v.co.z)
                key=idx,tuple(round(q,4) for q in normal),st,tri.material_index
                if key in seen:
                    indices.append(seen[key])
                    continue
                seen[key]=count
                indices.append(count)
                mat=mesh.materials[tri.material_index]
                col=mat.diffuse_color[:3]
                if tint:
                    colour=tint.data[idx if tint.domain=='POINT' else j].color
                    col=[a*b for a,b in zip(col,colour)]
                ids=sorted([(g.weight,groups[g.group]) for g in v.groups],reverse=True)[:4]
                if groups and not ids:
                    raise ValueError((ob.name,idx,'missing weight'))
                ids+= [(0.,0)]*(4-len(ids))
                total=sum(a for a,b in ids) or 1
                vertices.extend(pack('<3f3h6B2e4B4e',*point(v.co),*(round(q*32767) for q in point(normal)),
                    *(byte(q**(1/2.2)) for q in col),byte(mat.metallic),byte(mat.roughness),byte(mat.get('glow',0)/3),
                    *st,*(b for a,b in ids),*(a/total for a,b in ids)))
                for shape in keys:
                    d=shape.data[idx].co-v.co
                    if d.length_squared>1.e-14:
                        shapes[shape.name].append(pack('<i3f',count,*point(d)))
                count+=1
    print('Surface',objects[0].name,far,count,len(indices)//3,tuple(shapes))
    return (pack('<ii',count,len(indices))+vertices+pack('<%di'%len(indices),*indices)+pack('<i',len(shapes))+
            b''.join(name(k)+pack('<i',len(deltas))+b''.join(deltas) for k,deltas in shapes.items()))


def bake(look):
    hero,premium=LOOKS[look]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    joints=anatomy.skeleton(hero)
    beach=look in ('Drift','Strand')
    if beach:
        for side in ('L','R'):
            _,pivot,end=joints['Hand'+side]
            joints['ForearmRoll'+side]=('LowerArm'+side,pivot,end)
    arm=anatomy.rig(joints)
    def assemble(build,face):
        prev=set(bpy.context.scene.objects)
        build(hero,premium)
        added=sorted((ob for ob in bpy.context.scene.objects if ob not in prev and ob.type=='MESH'),key=lambda ob:ob.name)
        for ob in added:
            anatomy.bind(ob,arm,face)
        return added
    if beach:
        import shorebody
        import shorekit
        import shorewear
        skin=shorebody.make(hero,arm)
        def layers(hero,premium):
            shorewear.dress(hero,skin,arm)
            shorekit.finish(hero,skin)
        body=[skin]+assemble(layers,False)
        shorebody.detail(skin,hero)
    else:
        skin=anatomy.skin(hero,premium)
        anatomy.bind(skin,arm)
        body=[skin]+assemble(tailor.build,False)
    head=assemble(portrait.build,True)
    weapons=relics.build(hero,premium,beach)
    tracks=choreography.animate(arm,hero)
    if not beach and hero!='Kael':
        choreography.hair_follow(arm)
    for ob in weapons:
        ob.location+=arm.data.bones['Weapon_R'].head_local
        ob.rotation_euler.x=1.570796327
        ob.hide_set(True)
        ob.hide_render=True
    out=anatomy.ROOT/'ArtSource'/'Characters'/hero
    out.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(look+'.blend')),compress=True)
    export_kit(look,joints,body,head,weapons,tracks)


def export_kit(look,joints,body,head,weapons,tracks):
    bpy.context.view_layer.update()
    data=bytearray(b'STF1'+pack('<i',len(joints)))
    bones=list(joints)
    for key,(parent,pos,_) in joints.items():
        data+=name(key)+pack('<i3f',bones.index(parent) if parent else -1,*point(pos))
    data+=pack('<i',len(tracks))
    for clip,curves in tracks:
        data+=name(clip)+pack('<i',len(curves))
        for key,samples in curves.items():
            data+=pack('<ii',bones.index(key),len(samples))
            for row in samples:
                data+=pack('<5f',*row)
    near=list(body)
    if look in ('Drift','Strand'):
        skin=next(i for i,ob in enumerate(near) if ob.name=='Coastal figure')
        near[skin]=coastal_surface(near[skin],.44 if look=='Drift' else .60)
    group={'Mantle':near,'Portrait':head,'Relic':[ob for ob in weapons if not ob.name.startswith('Orbit')]}
    for ob in weapons:
        if ob.name.startswith('Orbit'):
            group[ob.name]=[ob]
    data+=pack('<i',len(group)+1)
    for key,batch in group.items():
        data+=name(key)+geometry(batch,bones)
    for ob in body+head:
        ob.modifiers.clear()
        if len(ob.data.polygons)>8:
            mod=ob.modifiers.new('Distant','DECIMATE')
            mod.ratio=.30 if len(ob.data.polygons)>100 else .52
    bpy.context.view_layer.update()
    data+=name('Distant')+geometry(body+head,bones,True)
    path=anatomy.ROOT/'Assets'/'Resources'/'Starfall'/(look+'.rune')
    path.with_suffix('.tmp').write_bytes(gzip.compress(data,compresslevel=4,mtime=0))
    path.with_suffix('.tmp').replace(path)


if __name__=='__main__':
    for target in sys.argv[sys.argv.index('--')+1:] or LOOKS:
        bake(target)
