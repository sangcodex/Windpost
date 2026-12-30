"""Offline look development. All staging edits are discarded when closing Blender."""
from __future__ import annotations

import argparse
from math import cos, radians, sin, tau
from pathlib import Path
import subprocess
import sys

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "docs/qa/starfall/Studio"
ICONS = ROOT / "Assets/Resources/Starfall/Portraits"
FRAMES = ROOT / ".local/portrait/turn"
LOOKS = {
    "Evelyn": ("Evelyn",(.12,.59,.66), -19),
    "Kael": ("Kael",(.79,.33,.15), 15),
    "Rose": ("Evelyn",(.78,.12,.25), -10),
    "Meteor": ("Kael",(.99,.27,.096), 12),
    "Lyssia": ("Lyssia",(.42,.22,.71), 9)
}


EXPEDITION = tuple(LOOKS)
FIRST_TIDE = {
    "Drift": ("Evelyn",(.068,.53,.71),-15),
    "Strand": ("Kael",(.73,.37,.18),13),
}
LOOKS.update(FIRST_TIDE)
TIDE_FRAMES = 144
TIDE_SIZE = (640,800)


def _orient(x,y,z):
    return Euler(tuple(map(radians,(x,y,z))),'ZXY').to_quaternion()


def _pose(arm,hero,armed=True):
    arm.animation_data.action=bpy.data.actions[hero+'_Idle']
    bpy.context.scene.frame_set(13)
    matrices={b.name:b.matrix_basis.copy() for b in arm.pose.bones}
    arm.animation_data.action=None
    for b in arm.pose.bones:
        b.matrix_basis=matrices[b.name]
    mage=hero=='Lyssia'
    knight=hero=='Kael'
    def angle(bone,x=0,y=0,z=0):
        b=arm.pose.bones[bone]
        axis=b.bone.matrix_local.to_quaternion()
        b.rotation_mode='QUATERNION'
        b.rotation_quaternion=axis.inverted() @ _orient(x,y,z) @ axis
    angle('UpperArmR',-13 if knight else -10,12,-3)
    angle('LowerArmR',-41 if knight else -36 if mage else -23,6,4)
    angle('HandR',6,0,-4)
    angle('UpperArmL',-12 if mage else 5 if knight else -3,-13 if mage else -3,-12)
    angle('LowerArmL',-75 if mage else -15,-20 if mage else -8,-10)
    angle('HandL',0,0,45 if mage else 0)
    if mage:
        for i in range(4):
            angle(f'FingerL{i}',(i-1.25)*6,-44+5*i)
            angle(f'TipL{i}',0,-54+4*i)
    angle('Head',.5,1.65,2.2 if not knight else 5)
    if not knight:
        angle('UpperLegR',-9,3,-9)
        angle('LowerLegR',11)
        angle('UpperLegL',5,-6,12)
        angle('FootR',-2,0,-4)
        angle('FootL',-5,0,6)
    bpy.context.view_layer.update()
    for obj in bpy.context.scene.objects:
        if obj.type!='MESH' or not obj.data.shape_keys:
            continue
        keys=obj.data.shape_keys.key_blocks
        if 'Smile' in keys:
            keys['Smile'].value=.065 if knight else .18 if mage else .31
    if not armed:
        # Relax the two hands independently, leaving daylight under both arms.
        for s,side in ((1,'L'),(-1,'R')):
            angle('UpperArm'+side,2+s*3,s*(5 if knight else 6),-s*3)
            angle('LowerArm'+side,-10+s*2,-s*2,-s*10)
            angle('Hand'+side,1,s*2,0)
            for i in range(4):
                joint=f'Finger{side}{i}'
                angle(joint,(1.5-i)*2,-s*(71-i*2),0)
                angle(f'Tip{side}{i}',0,-s*(75-3*i),0)
                # Release the grip and let the knuckles clear the palm.
                knuckle=arm.pose.bones[joint]
                knuckle.location=knuckle.bone.matrix_local.to_quaternion().inverted() @ Vector((s*.009,0,.005))
            angle('Thumb'+side,-43,-31*s,-3*s)
            # The sole sits lower under the ball of Evelyn's foot than the heel.
            foot=arm.pose.bones['Foot'+side]
            rest=foot.bone.matrix_local.to_quaternion()
            world=_orient(0 if knight else -3.75,0,s*(9 if knight else 14))
            foot.rotation_quaternion=foot.rotation_quaternion @ foot.matrix.to_quaternion().inverted() @ world @ rest
        angle('Head',.5,-1.7 if knight else 2,6 if knight else -1)
        bpy.context.view_layer.update()
        return {}
    # A two-handed hilt is raised; daggers point away from the planted foot.
    # The hand's rest grip runs down Y, through the four bent finger joints.
    for side in 'LR':
        for i in range(4):
            arm.pose.bones[f'Finger{side}{i}'].location.zero()
        angle('Thumb'+side)
    bpy.context.view_layer.update()
    for s,direction in _axes(hero).items():
        b=arm.pose.bones['Hand'+s]
        frame=b.matrix.to_quaternion()
        guide=frame @ b.bone.matrix_local.to_quaternion().inverted() @ Vector((0,-1,0))
        target=Vector(direction).normalized()
        if target.dot(guide)<0:
            target.negate()
        rotation=guide.rotation_difference(target)
        b.rotation_quaternion=b.rotation_quaternion @ frame.inverted() @ rotation @ frame
    bpy.context.view_layer.update()
    return {s:arm.pose.bones['Weapon_'+s].head.copy() for s in 'LR'}


def _axes(hero):
    if hero=='Evelyn':
        return {'R':(-.265,.69,-.68),'L':(.34,.66,-.68)}
    return {'R':(-.086,-.23,.97) if hero=='Kael' else (-.052,-.14,.99)}


def _assemble(look):
    hero=LOOKS[look][0]
    source=ROOT/'ArtSource/Characters'/hero/(look+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    arm=bpy.data.objects['Starfall']
    grip=_pose(arm,hero)
    weapons=[obj for obj in scene.objects if obj.type=='MESH' and obj.hide_render
             and not obj.name.startswith('Fit reference')]
    if not any(o.name=='Horn grip' for o in weapons):
        raise ValueError("Missing weapon geometry in "+look)
    for ob in scene.objects:
        if ob.type!='MESH':
            continue
        for mat in ob.data.materials:
            if mat.node_tree and mat.use_nodes:
                continue
            mat.use_nodes=True
            shader=mat.node_tree.nodes.get('Principled BSDF')
            shader.inputs['Base Color'].default_value=mat.diffuse_color
            shader.inputs['Metallic'].default_value=mat.metallic
            shader.inputs['Roughness'].default_value=mat.roughness
            shader.inputs['Emission Strength'].default_value=mat.get('glow',0)
            shader.inputs['Emission Color'].default_value=mat.diffuse_color
    axes=_axes(hero)
    def orient(ob,axis,side):
        ob.hide_set(False)
        ob.hide_render=False
        ob['studio_weapon']=True
        z=Vector(axis).normalized()
        x=z.cross(Vector((0,1,0))).normalized()
        y=z.cross(x)
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=Matrix((x,y,z)).transposed().to_quaternion()
        ob.location=grip[side]+(z*.785 if ob.name.startswith('Orbit') else Vector())
    for ob in weapons:
        orient(ob,axes['R'],'R')
        if hero=='Evelyn':
            duplicate=ob.copy()
            scene.collection.objects.link(duplicate)
            orient(duplicate,axes['L'],'L')
    if look in FIRST_TIDE:
        _pose(arm,hero,False)
        for ob in scene.objects:
            if ob.get('studio_weapon'):
                ob.hide_render=True
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    floors=[]
    for sign in (-1,1):
        bounds = [(min((v.co.z for v in ob.evaluated_get(dg).data.vertices if sign*v.co.x>0),default=1),ob.name)
                 for ob in scene.objects if ob.type=='MESH' and ob.parent==arm and not ob.hide_render]
        floors.append(min(bounds)[0])
    scene['base']=max(floors)+(.009 if look in FIRST_TIDE else .007)
    return grip


def _light(name,point,target,power,size,tint):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    data.color=tint
    lamp=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(lamp)
    lamp.location=point
    lamp.rotation_euler=(Vector(target)-lamp.location).to_track_quat('-Z','Y').to_euler()


def _material(name,tint,metal=0.,rough=.64,glow=.0):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=(*tint,1.)
    bsdf.inputs['Metallic'].default_value=metal
    bsdf.inputs['Roughness'].default_value=rough
    bsdf.inputs['Emission Strength'].default_value=glow
    bsdf.inputs['Emission Color'].default_value=(*tint,1.)
    return mat


def _stage(look, quality):
    scene=bpy.context.scene
    accent=LOOKS[look][1]
    scene.world=bpy.data.worlds.new('Vault')
    scene.world.use_nodes=True
    sky=scene.world.node_tree.nodes.get('Background')
    sky.inputs[0].default_value=(.23,.26,.34,1)
    sky.inputs[1].default_value=.48
    scene.render.engine='CYCLES'
    scene.cycles.samples=quality
    scene.cycles.max_bounces=3
    scene.cycles.diffuse_bounces=1
    scene.cycles.glossy_bounces=2
    scene.cycles.use_denoising=True
    scene.render.use_persistent_data=True
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.98 if look in FIRST_TIDE else -.94
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.compression=29
    _light('Key',(-1.38,-2.2,2.63),(0,0,1.19),103,1.42,(1.,.86,.71))
    _light('Fill',(1.71,-1.86,1.52),(0,0,1.27),64,1.76,(.73,.86,1.))
    _light('Silhouette',(.97,1.63,2.3),(0,0,1.21),138,1.09,(.82,.86,1.))
    _light('Oil',(-.94,1.04,1.31),(0,0,.94),45,.88,accent)
    _light('Ribbon',(0.6,-.61,3.63),(0,0,1.6),47,1.7,(1.,.96,.85))
    _light('Lantern',(-.1,-.81,1.12),(0,0,1.63),4,.6,(1.,.76,.64))
    bpy.ops.object.camera_add()
    scene.camera=bpy.context.object
    scene.camera.data.clip_start=.01
    camera=scene.camera
    # A camera-facing gradient sits behind the model, out of the light field.
    bpy.ops.mesh.primitive_plane_add(size=2)
    card=bpy.context.object
    card.parent=camera
    card.location=(0,0,-10)
    card.scale=(2.7,2.7,2.7)
    for attr in ('visible_shadow','visible_diffuse','visible_glossy'):
        setattr(card,attr,False)
    mat=bpy.data.materials.new('Halo')
    mat.use_nodes=True
    graph=mat.node_tree
    out=graph.nodes.get('Material Output')
    em=graph.nodes.new('ShaderNodeEmission')
    coords=graph.nodes.new('ShaderNodeTexCoord')
    distance=graph.nodes.new('ShaderNodeVectorMath')
    distance.operation='DISTANCE'
    distance.inputs[1].default_value=(.49,.53,0)
    ramp=graph.nodes.new('ShaderNodeValToRGB')
    a,b=ramp.color_ramp.elements
    a.position=.03
    b.position=.38
    a.color=(*(.055+.30*x for x in accent),1)
    b.color=(.008,.011,.019,1)
    graph.links.new(coords.outputs['UV'],distance.inputs[0])
    graph.links.new(distance.outputs['Value'],ramp.inputs['Fac'])
    graph.links.new(ramp.outputs[0],em.inputs[0])
    graph.links.new(em.outputs[0],out.inputs['Surface'])
    card.data.materials.append(mat)
    slate=_material('Slate',(.031,.041,.054),.38,.49)
    brass=_material('Brass',(.73,.46,.18),.75,.31)
    glass=_material('Resin',accent,.27,.34,.68)
    for radius,height,z,material in ((.81,.106,-.096,slate),(.81,.007,-.051,brass),
                                    (.775,.029,-.031,slate),(.765,.002,-.016,brass),
                                    (.76,.008,-.012,slate)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=radius,depth=height,location=(0,0,z))
        bpy.context.object.location.z+=scene['base']
        bpy.context.object.data.materials.append(material)
    for r,w,mat in ((.742,.003,brass),(.60,.003,brass),(.59,.0018,glass),(.58,.001,brass)):
        bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=6,
            major_radius=r,minor_radius=w,location=(0,0,-.007))
        bpy.context.object.location.z+=scene['base']
        bpy.context.object.data.materials.append(mat)
    verts,faces=[],[]
    for i in range(72):
        a=tau*i/72
        v=Vector((sin(a),cos(a),0))
        u=Vector((cos(a),-sin(a),0))
        long=i%9==0
        d=.063 if long else .041 if i%3==0 else .021
        w=.022 if long else .007
        k=len(verts)
        center=.67*v+Vector((0,0,-.006))
        verts.extend((center-d*v,center+w*u,center+d*v,center-w*u))
        faces.append((k,k+1,k+2,k+3))
    m=bpy.data.meshes.new('Compass')
    m.from_pydata(verts,[],faces)
    m.materials.append(brass)
    compass=bpy.data.objects.new('Compass',m)
    compass.location.z=scene['base']
    scene.collection.objects.link(compass)


def _camera(angle, target, span, size, slope):
    scene=bpy.context.scene
    cam=scene.camera
    scene.render.resolution_x,scene.render.resolution_y=size
    cam.data.lens=88
    axis=Vector((sin(radians(angle)),-cos(radians(angle)),slope)).normalized()
    cam.location=Vector(target)+axis*(span*cam.data.lens/cam.data.sensor_width)
    cam.rotation_euler=(-axis).to_track_quat('-Z','Y').to_euler()
    return cam


def _shot(file,angle,target,span,size,slope=.03):
    scene=bpy.context.scene
    _camera(angle,target,span,size,slope)
    file.parent.mkdir(parents=True,exist_ok=True)
    scene.render.filepath=str(file)
    bpy.ops.render.render(write_still=True)


def _movie(total):
    """Present turnarounds beside close-ups of the same face and grip."""
    target=ROOT/'media/Starfall/Turntable.mp4'
    target.parent.mkdir(parents=True,exist_ok=True)
    movie=FRAMES/'combined.mp4'
    clips=[]
    for look in EXPEDITION:
        clip=FRAMES/(look+'.mp4')
        missing=[i for i in range(total) if not (FRAMES/look/f'{i:04d}.png').is_file()]
        if missing:
            raise ValueError(f"{look} missing {len(missing)} frames starting with {missing[0]}")
        source=ROOT/'ArtSource/Characters'/LOOKS[look][0]/(look+'.blend')
        modified=source.stat().st_mtime_ns
        frames=[FRAMES/look/f'{i:04d}.png' for i in range(total)]
        frames+= [OUTPUT/(look+suffix) for suffix in ('_portrait.png','_weapon.png')]
        stale=[path.name for path in frames if path.stat().st_mtime_ns<modified]
        if stale:
            raise ValueError(f"Re-render {look} after changing the source: {stale[0]}")
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','24',
             '-i',str(FRAMES/look/'%04d.png'),'-framerate','24','-i',str(OUTPUT/(look+'_portrait.png')),
             '-framerate','24','-i',str(OUTPUT/(look+'_weapon.png'))]
        panel='scale=-2:720:flags=lanczos,crop=576:720,setsar=1,loop=loop=-1:size=1:start=0,setpts=N/24/TB'
        graph=f'[1:v]{panel}[head];[2:v]{panel}[grip];[head][0:v][grip]hstack=inputs=3:shortest=1[out]'
        cmd+=['-filter_complex',graph,'-map','[out]','-an','-frames:v',str(total),
              '-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',str(clip)]
        subprocess.run(cmd,check=True)
        clips.append(clip)
    index=FRAMES/'turn.ffconcat'
    index.write_text('ffconcat version 1.0\n'+''.join(f'file {c.name}\n' for c in clips))
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','1',
                    '-i',str(index),'-c','copy','-movflags','+faststart',str(movie)],check=True)
    frames=subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
                                    '-show_entries','stream=nb_read_frames','-of','csv=p=0',str(movie)])
    if int(frames)!=total*len(EXPEDITION):
        raise ValueError(f"Incorrect turntable length {frames!r}")
    movie.replace(target)


def _tide_turn(look,total):
    """One pass over the animated camera, retaining the same posed source geometry."""
    target=FRAMES/look
    target.mkdir(parents=True,exist_ok=True)
    scene=bpy.context.scene
    scene.frame_start=0
    scene.frame_end=total-1
    scene.render.fps=24
    scene.render.filepath=str(target/'####.png')
    for i in range(total):
        camera=_camera(i*360/total,(0,0,.895),2.27,TIDE_SIZE,.065)
        camera.keyframe_insert(data_path='location',frame=i)
        camera.keyframe_insert(data_path='rotation_euler',frame=i)
    bpy.ops.render.render(animation=True)


def _first_tide(total):
    """Package a same-scale two-up without touching the original studio reel."""
    video=ROOT/'media/Starfall/FirstTide.mp4'
    video.parent.mkdir(parents=True,exist_ok=True)
    draft=FRAMES/'first-tide.mp4'
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y']
    for look,(hero,_,_) in FIRST_TIDE.items():
        source=ROOT/'ArtSource/Characters'/hero/(look+'.blend')
        stamp=source.stat().st_mtime_ns
        for i in range(total):
            path=FRAMES/look/f'{i:04d}.png'
            if not path.is_file() or path.stat().st_mtime_ns<stamp:
                raise ValueError(f"Missing or stale {look} frame {i}")
        cmd+=['-framerate','24','-i',str(FRAMES/look/'%04d.png')]
    cmd+=['-filter_complex','[0:v][1:v]hstack=inputs=2:shortest=1[out]','-map','[out]',
          '-frames:v',str(total),'-an','-c:v','libx264','-preset','fast','-crf','15',
          '-pix_fmt','yuv420p','-movflags','+faststart',str(draft)]
    subprocess.run(cmd,check=True)
    fields=subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
        '-show_entries','stream=width,height,r_frame_rate,nb_read_frames','-of','csv=p=0',str(draft)])
    expected=f'{TIDE_SIZE[0]*2},{TIDE_SIZE[1]},24/1,{total}'
    if fields.decode().strip()!=expected:
        raise ValueError(f"Failed First Tide check: {fields!r}")
    draft.replace(video)


def _audit(look):
    from math import isfinite
    hero=LOOKS[look][0]
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'ArtSource/Characters'/hero/(look+'.blend')),
                            load_ui=False,use_scripts=False)
    head=[obj for obj in bpy.context.scene.objects if obj.name.startswith('Portrait.')]
    totals={}
    tris=0
    for obj in head:
        mesh=obj.data
        if not mesh.uv_layers.active or not mesh.color_attributes.get('Tint'):
            raise ValueError(f"Missing color or UV: {obj.name}")
        for v in mesh.vertices:
            if abs(sum(g.weight for g in v.groups)-1.)>.0001:
                raise ValueError(f"Invalid weight: {obj.name}:{v.index}")
        tris+=len(mesh.loop_triangles)
        if not mesh.shape_keys:
            continue
        for key in mesh.shape_keys.key_blocks[1:]:
            if key.value!=0.:
                raise ValueError(f"Non-neutral expression: {obj.name}:{key.name}")
            for i,v in enumerate(key.data):
                base=mesh.vertices[i].co
                delta=(v.co-base).length
                if not isfinite(delta) or delta>.035:
                    raise ValueError(f"Invalid morph: {obj.name}:{key.name}:{i}")
                if delta<.00001:
                    continue
                if (key.name=='BlinkL' and base.x<0) or (key.name=='BlinkR' and base.x>0):
                    raise ValueError(f"Blink crossed the midline: {obj.name}:{i}")
                totals[key.name]=totals.get(key.name,0)+1
    if set(totals)!={'BlinkL','BlinkR','Smile','Frown','Focus','Anger','Surprise','Hurt','Open','Speech'}:
        raise ValueError(f"Unexpected expressions in {look}: {totals}")
    print(f"PORTRAIT {look} | {tris} triangles | {totals}")


def _drape(bones):
    def delta(name):
        b=bones[name]
        return b.matrix @ b.bone.matrix_local.inverted()
    hair=bones['Hair']
    pivot=hair.bone.head_local
    target=(delta('Head') @ pivot).lerp(delta('Chest') @ pivot,.82)
    swing=delta('Cape').to_quaternion() @ _orient(6,0,0)
    hair.matrix=(Matrix.Translation(target) @ swing.to_matrix().to_4x4()
                 @ Matrix.Translation(-pivot) @ hair.bone.matrix_local)
    bpy.context.view_layer.update()


def _shore_fit(scene,graph):
    """Check both wrist joints and the exposed edges of the necklace cross sections."""
    from mathutils.bvhtree import BVHTree
    body=BVHTree.FromObject(scene.objects['Coastal figure'],graph)
    def pair(name):
        objects=[o for o in scene.objects if o.type=='MESH' and o.name.startswith(name)]
        if len(objects)!=2:
            raise ValueError(f'Expected two {name} meshes')
        return objects
    for obj in pair('Metacarpals')+pair('Wrist knot'):
        if not body.overlap(BVHTree.FromObject(obj,graph)):
            raise ValueError(f'Detached {obj.name} at frame {scene.frame_current}')
    def height(q):
        p,n,_,_=body.find_nearest(q)
        return (q-p).dot(n)*1000
    exposed=[]
    for cord in pair('Sail cord'):
        vertices=cord.evaluated_get(graph).data.vertices
        if len(vertices)%7:
            raise ValueError('Expected seven vertices per cord section')
        for i in range(0,len(vertices),7):
            exposed.append(max(height(vertices[i+j].co) for j in range(7)))
    return min(exposed),len(exposed)


def _contacts(look,constrain,recovery=False,all_frames=False):
    """Compare source motion with a cape-relative hair constraint in memory."""
    from mathutils.bvhtree import BVHTree
    hero=LOOKS[look][0]
    source=ROOT/'ArtSource/Characters'/hero/(look+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    arm=bpy.data.objects['Starfall']
    locks=bpy.data.objects['Portrait.Locks']
    garments=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render and
              not o.name.startswith('Portrait.') and o.name not in ('Clavicles and deltoids','Coastal figure') and
              any(v.co.z>1.27 for v in o.data.vertices)]
    checked=0
    hit=0
    clearance=float('inf')
    sections=0
    mode='Draped' if constrain else 'Source'
    actions=('Down','Rise') if recovery else (
        'Idle','Run','Sprint','Roll','Guard','Slash','Back','Point','Turn','Finish','Cast','Hurt','Down')
    ticks=range(1,26) if recovery else (1,7,13,19,25)
    if all_frames:
        actions=[a.name.removeprefix(hero+'_') for a in bpy.data.actions if a.name.startswith(hero+'_')]
        if not actions:
            raise ValueError('No actions for '+hero)
    for action in actions:
        arm.animation_data.action=bpy.data.actions[hero+'_'+action]
        if all_frames:
            first,last=map(round,arm.animation_data.action.frame_range)
            ticks=range(first,last+1)
        for tick in ticks:
            bpy.context.scene.frame_set(tick)
            if constrain and hero!='Kael':
                _drape(arm.pose.bones)
            graph=bpy.context.evaluated_depsgraph_get()
            if look in FIRST_TIDE and not constrain and not all_frames:
                mm,count=_shore_fit(bpy.context.scene,graph)
                clearance=min(clearance,mm)
                sections+=count
            hair=BVHTree.FromObject(locks,graph)
            contacts=[obj.name for obj in garments if hair.overlap(BVHTree.FromObject(obj,graph))]
            checked+=1
            if contacts:
                hit+=1
                print(f'CONTACT {mode} {look} {action} {tick}: {", ".join(contacts)}')
    print(f'CHECKED {mode} {look} {hit}/{checked} frames with upper garment contacts')
    if all_frames and hit:
        raise ValueError(f'Upper garment contact on {look}')
    if sections:
        print(f'FIT {look}: {checked} wrist poses, {sections} necklace sections, minimum outer height {clearance:.2f} mm')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('look',choices=(*LOOKS,'all','first'))
    parser.add_argument('task',choices=('icon','proof','stills','turn','movie','audit','expressions','portrait','contacts'))
    parser.add_argument('--metal',action='store_true')
    tests=parser.add_mutually_exclusive_group()
    tests.add_argument('--recovery',action='store_true',help='Inspect every frame of Down and Rise in contacts')
    tests.add_argument('--all-frames',action='store_true',help='Test baked scenes on every action frame without adding temporary constraints')
    parser.add_argument('--samples',type=int,default=12)
    parser.add_argument('--frames',type=int)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    look=args.look
    tide=look in FIRST_TIDE or look=='first'
    if args.frames is None:
        args.frames=TIDE_FRAMES if tide else 96
    if tide and args.frames<TIDE_FRAMES:
        parser.error('First Tide needs at least 144 views')
    if args.frames<2 or args.samples<1:
        parser.error('Use at least two turntable views and one shading sample')
    batch=EXPEDITION if look=='all' else tuple(FIRST_TIDE) if look=='first' else (look,)
    if args.task=='movie':
        if look=='first':
            _first_tide(args.frames)
        elif look=='all':
            _movie(args.frames)
        else:
            parser.error('Use first or all to assemble a movie')
        return
    if args.task=='contacts':
        for item in batch:
            _contacts(item,False,args.recovery,args.all_frames)
            if not args.all_frames:
                _contacts(item,True,args.recovery)
        return
    if args.task=='audit':
        for item in batch:
            _audit(item)
        return
    if look in ('all','first'):
        parser.error('Use a single look for rendering')
    grip=_assemble(look)
    _stage(look,args.samples)
    if args.metal:
        device=bpy.context.preferences.addons['cycles'].preferences
        device.compute_device_type='METAL'
        device.refresh_devices()
        if not any(d.type=='METAL' and d.use for d in device.devices):
            raise ValueError('No active Metal device')
        bpy.context.scene.cycles.device='GPU'
    hero,_,angle=LOOKS[look]
    offset=-.13 if hero=='Kael' else -.15 if hero=='Lyssia' else 0
    height=1.27 if hero=='Kael' else 1.02 if hero=='Lyssia' else .895
    span=3.08 if hero=='Kael' else 2.63 if hero=='Lyssia' else 2.61
    if tide:
        offset,height,span=0,.895,2.27
    if args.task=='expressions':
        OUTPUT.mkdir(parents=True,exist_ok=True)
        expressions=((),('BlinkL',),('BlinkR',),('BlinkL','BlinkR'),('Smile',),('Frown',),
                     ('Focus',),('Anger',),('Surprise',),('Hurt',),('Open',),('Speech',))
        blendshapes=[k for ob in bpy.context.scene.objects if ob.type=='MESH'
                     and ob.data.shape_keys for k in ob.data.shape_keys.key_blocks[1:]]
        for i,active in enumerate(expressions):
            for k in blendshapes:
                k.value=1. if k.name in active else 0.
            _shot(FRAMES/('expression_'+look)/f'{i:02d}.png',-4,(0,-.046,1.652),.384,(352,352),.05)
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',
                        '-i',str(FRAMES/('expression_'+look)/'%02d.png'),
                        '-vf','tile=4x3:padding=2:color=0x152333','-frames:v','1',
                        str(OUTPUT/(look+'_expressions.png'))],check=True)
    if args.task=='icon':
        _shot(ICONS/(look+'.png'),angle,(0,-.046,1.631),.474,(512,512),.08)
    if args.task=='proof':
        target=ROOT/'.local/portrait'
        _shot(target/(look+'Icon.png'),angle,(0,-.046,1.631),.474,(512,512),.08)
        _shot(target/(look+'Model.png'),angle,(offset,0,height),span,(560,800),.1)
    if args.task in ('stills','portrait'):
        _shot(OUTPUT/(look+'_portrait.png'),angle,(0,-.046,1.556),.68,(1024,1024),.08)
    if args.task=='stills':
        for side,rot in (('front',angle),('profile',86),('back',169)):
            _shot(OUTPUT/(look+'_'+side+'.png'),rot,
                  ((offset*cos(radians(rot)) if side!='profile' else 0),(-.18 if side=='profile' and hero!='Evelyn' and not tide else 0),height),span,(1280,1600),.10)
        if tide:
            _pose(bpy.data.objects['Starfall'],hero,True)
            for ob in bpy.context.scene.objects:
                if ob.get('studio_weapon'):
                    ob.hide_render=False
        _shot(OUTPUT/(look+'_weapon.png'),-55 if hero=='Evelyn' else -13,grip['R']+Vector(_axes(hero)['R'])*.093,.70,(960,800),.19)
    if args.task=='turn':
        if tide:
            _tide_turn(look,args.frames)
            return
        for frame in range(args.frames):
            rot=360*frame/args.frames
            _shot(FRAMES/look/f'{frame:04d}.png',rot,(0,0,height),span,(576,720),.115)


if __name__=='__main__':
    main()
