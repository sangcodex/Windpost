"""Local-space blocking for the in-place expedition clips, in degrees."""
from __future__ import annotations

from math import cos, pi, radians, sin, tau

import bpy
from mathutils import Euler


def rotate(x=0,y=0,z=0):
    return Euler((radians(x),radians(-z),radians(y)), 'ZXY').to_quaternion()


def frame(name,t,heavy,mage):
    sway=sin(t*tau)
    breath=cos(t*tau)
    beat=sin(t*pi)
    action=t*2-1
    stride=0
    crouch=tilt=roll=0
    twist=-5 if heavy else -11
    lift=6
    guard=0
    lead=0
    flex=0
    if name in ('Walk','Run','Sprint'):
        stride=sway*{'Walk':22,'Run':36,'Sprint':47}[name]
        tilt={'Walk':4,'Run':11,'Sprint':20}[name]
        lift+=abs(stride)*.3
        twist=stride*.37
    elif name in ('Slash','Back','Point','Turn','Crush','Counter','Rush','Return','Plunge','Finish'):
        direction=-1 if name in ('Back','Return') else 1
        hit=sin(t*pi)
        twist=action*direction*(92 if name in ('Counter','Turn') else 49 if heavy else 58)
        tilt=hit*17+action*11
        crouch=hit*19
        lead=direction*24*hit
        roll=-direction*8*hit
        lift=(1-action)*25+28
        if name in ('Crush','Plunge','Finish') or (heavy and name=='Point'):
            lift=151-150*t
            tilt=action*30+11
            twist*=.27
            crouch+=19*t
        if name=='Back':
            lift=17+75*t
        guard=beat*38
    elif name in ('Draw','Guard','Cast'):
        tilt=(-13 if name=='Draw' else 14)*beat
        crouch=24*beat
        lift=(130 if name=='Draw' else 75)*beat
        guard=33*beat
        twist=43*beat
        flex=beat
    elif name in ('Step','Roll','Hurt','Kneel','Jump','Land','Pick','Sit','Down','Rise'):
        crouch=beat*(78 if name in ('Roll','Kneel','Sit') else 42)
        tilt=(-26 if name=='Hurt' else 47)*beat
        roll=17*beat if name in ('Hurt','Step') else 0
        lift=(20 if name=='Hurt' else 57)*beat
        if name in ('Down','Rise'):
            tilt=-87*(t if name=='Down' else 1-t)
    elif name=='Inspect':
        lift=61*beat
        tilt=7*beat
        flex=beat
        twist=22*beat
    elif name=='Idle':
        tilt=breath*1.4
        twist+=sway*2
    tuck=tilt
    if not heavy and name in ('Down','Rise'):
        # Release the chin as the shoulders settle. The temple locks follow Head
        # and would otherwise fold into the scarf and chain on the way down.
        tuck*=1-.65*(tilt/87)**2
    poses={'Hips':rotate(0,twist*.32,-roll*.36),'Spine':rotate(tilt*.48,twist*.27,roll*.5),
           'Chest':rotate(tilt*.52,twist*.41,roll*.5),'Neck':rotate(-tuck*.29,-twist*.23),
           'Head':rotate(-tuck*.38,-twist*.46,roll*.17),'Cape':rotate(5+abs(stride)*.42+crouch*.37,-twist*.24),
           'CapeTip':rotate(3+abs(stride)*.31,-twist*.27,roll*.5),'Hair':rotate(3+abs(stride)*.13,-twist*.17),
           'HairTip':rotate(3+sway*3,-twist*.23,roll*.5)}
    for s,key in ((1,'L'),(-1,'R')):
        step=stride*s+lead*s
        knee=crouch+max(0,-breath*s)*abs(stride)*1.6
        poses['UpperLeg'+key]=rotate(step-crouch*.68,-twist*.25,s*3)
        poses['LowerLeg'+key]=rotate(knee)
        poses['Foot'+key]=rotate(-step-knee*.66)
        poses['Skirt'+key]=rotate(max(step*.75,0)+crouch*.22,-twist*.16,s*2)
        poses['Shoulder'+key]=rotate(-lift*.081,s*guard*.15,s*lift*.062)
        poses['UpperArm'+key]=rotate(-step*.58-lift,s*guard*.47,s*(guard*.33+5))
        poses['LowerArm'+key]=rotate(-15-guard,-s*guard*.61,0)
        poses['Hand'+key]=rotate(13+guard*.68,s*10,-s*twist*.18)
        for i in range(4):
            spread=(.65 if mage else .12)+flex*.34
            poses['Finger'+key+str(i)]=rotate(0,s*(i-1.5)*8*spread,-s*spread*32)
            poses['Tip'+key+str(i)]=rotate(0,0,-s*spread*54)
    return poses


def animate(arm,hero):
    result=[]
    arm.animation_data_create()
    for name in ('Idle','Walk','Run','Sprint','Slash','Back','Point','Turn','Crush','Guard',
                 'Cast','Draw','Rush','Return','Counter','Plunge','Finish','Roll','Step','Hurt',
                 'Jump','Land','Kneel','Pick','Sit','Inspect','Down','Rise'):
        action=bpy.data.actions.new(hero+'_'+name)
        action.use_fake_user=True
        arm.animation_data.action=action
        length=72 if name in ('Idle','Inspect') else 24
        tracks={}
        for step in range(9):
            t=step/8
            for key,rot in frame(name,t,hero=='Kael',hero=='Lyssia').items():
                b=arm.pose.bones[key]
                basis=b.bone.matrix_local.to_quaternion()
                b.rotation_mode='QUATERNION'
                b.rotation_quaternion=basis.inverted() @ rot @ basis
                b.keyframe_insert('rotation_quaternion',frame=1+t*length,group=key)
                tracks.setdefault(key,[]).append((t*length/30,rot.x,rot.z,-rot.y,rot.w))
        result.append((name,tracks))
    arm.animation_data.action=None
    for bone in arm.pose.bones:
        bone.rotation_quaternion.identity()
    bpy.context.scene.render.fps=30
    bpy.context.scene.frame_set(1)
    return result


def hair_follow(arm):
    """Give the editor the same shoulder-relative hair pivot used after sampling in Unity."""
    from mathutils import Matrix
    data=arm.animation_data
    if data and data.action:
        raise ValueError('Fit hair guides in the rest pose')
    hair=arm.pose.bones['Hair']
    if hair.constraints.get('Nape'):
        return
    def guide(name,parent,rest):
        node=bpy.data.objects.new(name,None)
        node.empty_display_size=.02
        bpy.context.scene.collection.objects.link(node)
        node.parent=arm
        node.parent_type='BONE'
        node.parent_bone=parent
        bpy.context.view_layer.update()
        node.matrix_world=arm.matrix_world @ rest
        node.hide_render=True
        node.hide_set(True)
        return node
    bind=hair.bone.matrix_local.copy()
    anchor=guide('Nape pivot','Chest',bind)
    bind=Matrix.Rotation(radians(6),4,'X') @ bind
    bind.translation=hair.bone.head_local
    follow=guide('Mantle angle','Cape',bind)
    location=hair.constraints.new('COPY_LOCATION')
    location.name='Nape'
    location.target=anchor
    location.influence=.82
    rotation=hair.constraints.new('COPY_ROTATION')
    rotation.name='Mantle'
    rotation.target=follow
    bpy.context.view_layer.update()
