"""Inspect evaluated room geometry, interaction anchors and entrance clearance."""
from pathlib import Path

import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[2]/"ArtSource"/"Rooms"
SOCKETS={
    "Lamp":(0.,0.,2.72),"LampLeft":(-3.45,1.32,1.98),"LampRight":(3.45,1.32,1.98),
    "Fire":(0.,2.77,.486),"Flames":(0.,2.94,.252),
    "ClockHour":(2.604,-2.78,1.963),"ClockMinute":(2.604,-2.766,1.963),
    "Pendulum":(2.604,-2.81,1.521),
}


def check(name):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/(name+".blend")),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    assert scene.unit_settings.scale_length==1.
    sockets=SOCKETS if name=="Room" else {"Seat":(3.03,.24,.49)}
    graph=bpy.context.evaluated_depsgraph_get()
    for key,value in sockets.items():
        obj=scene.objects["WP_"+key]
        assert obj.type=="EMPTY" and np.allclose(value,obj.matrix_world.translation,atol=.001)
    count=0
    for obj in scene.objects:
        if obj.type=="EMPTY":
            continue
        assert obj.type=="MESH"
        source=obj.evaluated_get(graph)
        mesh=source.data
        assert len(mesh.materials)>0, (name,obj.name)
        count+=len(mesh.loop_triangles)
        coords=np.empty(len(mesh.vertices)*3,dtype=np.float32)
        mesh.vertices.foreach_get("co",coords)
        coords=coords.reshape((-1,3))
        m=np.asarray(source.matrix_world)
        world=coords@m[:3,:3].T+m[:3,3]
        assert np.isfinite(world).all(), (name,obj.name)
        if obj.parent and obj.parent.name in {"WP_ClockHour","WP_ClockMinute"}:
            relative=world-np.asarray(obj.parent.matrix_world.translation)
            reach=np.linalg.norm(relative,axis=1)
            assert .16<reach.max()<.252, (name,obj.name,reach.max())
            assert relative[:,2].min()<0 and relative[:,2].max()>.15
        x,y,z=world.T
        player=(np.abs(x)<1.54)&(y>=-2.96)&(y<=2.28)&(z>.108)&(z<2.21)
        assert not player.any(), (name,obj.name,world[player][:3])
        assert z.min()>-.245 and z.max()<4.4, (name,obj.name,z.min(),z.max())
        assert np.max(np.abs(x))<4.44 and np.max(np.abs(y))<3.91, (name,obj.name)
    assert count>60000
    print("ROOM VERIFIED",name,count,len(sockets),flush=True)


for model in ["Room","Study","Mailroom","Bakery"]:
    check(model)
