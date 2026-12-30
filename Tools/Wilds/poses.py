"""Pose checks shared by the studio and geometry regression."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forms import *


def turn(name,rx=0.,ry=0.,rz=0.,scale=(1.,1.,1.)):
    obj=bpy.data.objects["WP_"+name]
    obj.rotation_mode="YXZ"
    obj.rotation_euler=mathutils.Euler((radians(rx),radians(rz),radians(-ry)),'YXZ')
    obj.scale=(scale[0],scale[2],scale[1])


def fold():
    for side,s in [("L",-1),("R",1)]:
        turn("Wing"+side,0,58*s,3*s,(.642,.861,.443))
        turn("WingTip"+side,0,34*s,-32*s,(.743,1.,1.))


def stage(name,pose):
    bpy.ops.wm.open_mainfile(filepath=str(MODEL_DIR/(name+".blend")),load_ui=False,use_scripts=False)
    if pose=="fold":
        fold()
    elif pose=="charge":
        for side,s in [("L",-1),("R",1)]:
            turn("Arm"+side,-39,0,s*4)
            turn("Pincer"+side,-12)
        anchor=bpy.data.objects["WP_Armor"]
        for obj in anchor.children_recursive+[anchor]:
            obj.hide_render=True
    bpy.context.view_layer.update()


def inspect():
    name,pose=sys.argv[sys.argv.index("--")+1:][:2]
    stage(name,pose)
    from showroom import shot
    points=[]
    for o in bpy.context.scene.objects:
        if o.type=="MESH" and not o.hide_render:
            v=[o.matrix_world@pt.co for pt in o.data.vertices]
            points.extend(v)
            if o.name.startswith("Aerie"):
                print("FOLD",o.name,[(round(min(p[i] for p in v),3),round(max(p[i] for p in v),3)) for i in range(3)])
    center=V([(max(p[i] for p in points)+min(p[i] for p in points))*.5 for i in range(3)])
    size=V([max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)])
    shot(name+"-"+pose,center,size,sys.argv)


if __name__=="__main__":
    inspect()
