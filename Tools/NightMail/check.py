"""Check the evaluated game meshes without invoking the renderer or baking models."""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"Tools"))
from bake import AXES, JOBS, joint_for, read

ART = ROOT/"ArtSource/NightMail"

# Unity local coordinates in metres. Each tuple is a rest pose world offset.
PIVOTS = {
    "Mailcar": {
        "Stand":(0,.54,0),
        "FrontAxle":(0,.278,.775),
        "BackAxle":(0,.278,-.775),
        "Lever":(0,1.17,.56),
        "GripL":(-.245,1.45,.41),
        "GripR":(.245,1.45,.41),
        "Lens":(0,.798,1.312),
        "Smoke":(-.532,1.404,.869),
    },
    "Halt":{"Seconds":(0,2.855,1.215),"Lens":(1.177,2.013,.81)},
    "Gate":{"Bell":(0,3.211,0),"Lens":(0,3.633,0)},
    "Switch":{"Lever":(.166,.372,0),"Target":(-.191,.973,0),"Lens":(-.191,1.371,0)},
    "WingPin":{},
}
LIMITS = {
    "Mailcar":(39000,90000), "Halt":(38000,95000), "Gate":(6500,24000),
    "Switch":(5500,18000), "WingPin":(1200,6500),
}


def clear(geometry, low, high):
    """A conservative broad phase rejects even a triangle crossing an empty corridor."""
    overlap = np.all((geometry.min(axis=1) < high) & (geometry.max(axis=1) > low),axis=1)
    assert not overlap.any(), (low,high,geometry[overlap][:1])


def no_duplicates(triangles):
    # Coincident surfaces shimmer at grazing angles, even when vertices are split.
    points = np.round(triangles,6)
    order = np.lexsort((points[:,:,2],points[:,:,1],points[:,:,0]),axis=1)
    ordered = points[np.arange(len(points))[:,None],order].reshape(-1,9)
    unique = np.unique(ordered,axis=0)
    assert len(unique)==len(points), (len(points)-len(unique),"coincident triangles")


def load(name):
    bpy.ops.wm.open_mainfile(filepath=str(ART/(name+".blend")),load_ui=False,use_scripts=False)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    found = set()
    parts = {}
    for obj in bpy.context.scene.objects:
        joint = joint_for(obj)
        assert joint in PIVOTS[name] or not joint, obj.name
        if obj.type=="EMPTY":
            assert obj.name.startswith("WP_"),obj.name
            key = obj.name[3:]
            actual = AXES @ np.array(obj.matrix_world.translation)
            assert np.allclose(actual,PIVOTS[name][key],atol=1e-5), (key,actual)
            assert joint==("Lever" if key in ("GripL","GripR") else ""), (key,joint)
            found.add(key)
            continue
        assert obj.type=="MESH" and not obj.hide_render, obj.name
        active = obj.evaluated_get(graph)
        mesh = active.to_mesh()
        assert mesh.materials and mesh.loop_triangles, obj.name
        assert all(mat.name.split('_')[0].lower() in JOBS for mat in mesh.materials), obj.name
        vertices = read(mesh.vertices,"co",3)
        ids = read(mesh.loop_triangles,"vertices",3,np.int32)
        area = read(mesh.loop_triangles,"area",1)
        assert np.isfinite(area).all() and area.min()>1e-12, (name,obj.name,area.min())
        matrix = np.array(active.matrix_world)
        world = vertices @ matrix[:3,:3].T + matrix[:3,3]
        assert np.isfinite(world).all(), obj.name
        parts.setdefault(joint,[]).append((world @ AXES.T)[ids])
        active.to_mesh_clear()
    assert found==set(PIVOTS[name]), (name,found)
    return {key:np.concatenate(seq) for key,seq in parts.items()}


def mailcar(parts, triangles, low, high):
    assert set(parts)=={"","FrontAxle","BackAxle","Lever"}
    assert high[0]-low[0] <= 2.05 and 2.62 < high[2]-low[2] < 2.69
    clear(triangles,(-.31,.549,-.306),(.31,2.23,.306))
    assert np.isclose(low[1],-.023,atol=.001)
    for key in ("FrontAxle","BackAxle"):
        pts = parts[key].reshape(-1,3)
        center = PIVOTS["Mailcar"][key]
        for sign in (-1,1):
            tread = pts[(pts[:,0]*sign>.552)&(pts[:,0]*sign<.659)]
            contact = tread[np.abs(tread[:,1])<1e-5,0]*sign
            assert len(contact)>=2, key
            assert np.allclose([contact.min(),contact.max()],(.555,.654),atol=1e-5), key
            assert np.isclose(tread[:,1].min(),0,atol=1e-5), key
            radial = np.hypot(tread[:,1]-center[1],tread[:,2]-center[2])
            assert np.isclose(radial.max(),.278,atol=1e-5), key
    # Verify the two empty sockets track the moving handle rather than the car.
    lever = bpy.data.objects["WP_Lever"]
    for angle in (-.24,.24):
        lever.rotation_euler.x = angle
        bpy.context.view_layer.update()
        grips = [AXES @ np.array(bpy.data.objects["WP_Grip"+s].matrix_world.translation) for s in "LR"]
        assert np.isclose(np.linalg.norm(grips[0]-grips[1]),.49)
        assert grips[0][0]<0<grips[1][0] and abs(grips[0][2]-.41)>.04
        assert .331<grips[0][2]<.495
    lever.rotation_euler.x = 0


def halt(parts, triangles, low, high):
    assert set(parts)=={"","Seconds"}
    assert np.allclose(low,(-2.2,-3.1,-1.25),atol=.001)
    assert np.allclose(high[[0,2]],(2.2,1.25),atol=.001)
    clear(triangles,(-.838,.013,-.08),(.838,1.943,1.25))
    deck = triangles.reshape(-1,3)
    feet = deck[deck[:,1]<-3.099]
    for x in (-1.9,0,1.9):
        for z in (-.94,.94):
            mask = np.hypot(feet[:,0]-x,feet[:,2]-z)<.127
            assert mask.any()
            assert np.allclose(np.ptp(feet[mask],axis=0),(.22,0,.22),atol=.001)
    hand = parts["Seconds"].reshape(-1,3)-PIVOTS["Halt"]["Seconds"]
    tip = hand[np.argmax(np.linalg.norm(hand[:,:2],axis=1))]
    assert np.isclose(np.degrees(np.arctan2(tip[0],tip[1])),24,atol=.12),tip


def gate(parts, triangles, low, high):
    assert set(parts)=={"","Bell"}
    assert high[0]<=1.57 and low[0]>=-1.57
    clear(triangles,(-1.38,-1,-2),(1.38,2.78,2))
    # Check the bell's complete swept circle about the X axle.
    bell = parts["Bell"].reshape(-1,3)-PIVOTS["Gate"]["Bell"]
    assert 3.211-np.linalg.norm(bell[:,1:],axis=1).max()>=2.78


def switch(parts, triangles, low, high):
    assert set(parts)=={"","Lever","Target"}
    assert high[0]-low[0]<.85 and high[1]<1.8
    target = parts["Target"].reshape(-1,3)
    assert target[:,0].min()<-.399 and target[:,0].max()<.01
    lever = parts["Lever"].reshape(-1,3)
    assert lever[:,1].max()>1.18
    assert lever[:,0].min()>target[:,0].max()


def pin(parts, triangles, low, high):
    assert set(parts)=={""}
    assert np.allclose(low,(-.104,-.056,0),atol=.0005)
    assert np.allclose(high,(.104,.056,.036),atol=.0005)


def check():
    counts = []
    for name, test in (("Mailcar",mailcar),("Halt",halt),("Gate",gate),("Switch",switch),("WingPin",pin)):
        parts = load(name)
        triangles = np.concatenate(list(parts.values()))
        low,high = triangles.min(axis=(0,1)),triangles.max(axis=(0,1))
        lower,upper = LIMITS[name]
        assert lower<len(triangles)<upper,(name,len(triangles))
        no_duplicates(triangles)
        test(parts,triangles,low,high)
        counts.append(len(triangles))
        print(f"NIGHT-MAIL CHECK {name} triangles={len(triangles)} size={(high-low).round(4)}",flush=True)
    print(f"NIGHT-MAIL OK {len(counts)} models {sum(counts)} triangles",flush=True)


if __name__=="__main__":
    check()
