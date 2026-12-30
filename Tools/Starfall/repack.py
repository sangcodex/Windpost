"""Export a hand-edited .blend without regenerating the character."""
from __future__ import annotations

from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from anatomy import ROOT
from weave import LOOKS, export_kit

CLIPS=('Idle','Walk','Run','Sprint','Slash','Back','Point','Turn','Crush','Guard',
       'Cast','Draw','Rush','Return','Counter','Plunge','Finish','Roll','Step','Hurt',
       'Jump','Land','Kneel','Pick','Sit','Inspect','Down','Rise')


def tracks(arm,hero):
    animation=arm.animation_data_create()
    for clip in CLIPS:
        action=bpy.data.actions[hero+'_'+clip]
        animation.action=action
        first,last=map(round,action.frame_range)
        curves={}
        for frame in range(first,last+1):
            bpy.context.scene.frame_set(frame)
            for bone in arm.pose.bones:
                q=bone.bone.matrix_local.to_quaternion()
                rotation=q @ bone.rotation_quaternion @ q.inverted()
                if bone.name.startswith(('VFX_','Hip_','Back_','Head_','Weapon_')) or bone.name=='Root':
                    continue
                curves.setdefault(bone.name,[]).append(((frame-first)/bpy.context.scene.render.fps,
                    rotation.x,rotation.z,-rotation.y,rotation.w))
        yield clip,curves
    animation.action=None
    for bone in arm.pose.bones:
        bone.matrix_basis.identity()
    bpy.context.scene.frame_set(1)


def repack(look):
    hero,_=LOOKS[look]
    path=ROOT/'ArtSource/Characters'/hero/(look+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    arm=bpy.data.objects['Starfall']
    joints={b.name:(b.parent.name if b.parent else '',b.head_local,b.tail_local) for b in arm.data.bones}
    objects=sorted((ob for ob in bpy.context.scene.objects if ob.type=='MESH' and not ob.name.startswith('Fit reference')),key=lambda ob:ob.name)
    head=[o for o in objects if o.name.startswith('Portrait.')]
    weapons=[o for o in objects if o.parent!=arm and o not in head]
    body=[o for o in objects if o.parent==arm and o not in head]
    if not head or not body or not weapons:
        raise ValueError('Expected portrait, fitted clothing and relic in '+look)
    for ob in head+body:
        if not ob.matrix_local.is_identity:
            raise ValueError('Apply mesh transforms before packing '+ob.name)
        if ob.data.shape_keys:
            for key in ob.data.shape_keys.key_blocks[1:]:
                key.value=0
    export_kit(look,joints,body,head,weapons,list(tracks(arm,hero)))


if __name__=='__main__':
    for style in sys.argv[sys.argv.index('--')+1:] or LOOKS:
        repack(style)
