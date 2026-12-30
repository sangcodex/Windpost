"""Re-open the action study and check selected hazards on the animated triangles."""
from __future__ import annotations

from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

ASSEMBLY = Path(__file__).resolve().parents[2]/".local"/"undertow"/"OldWatch.blend"


def tree(joint):
    points,faces = [],[]
    for obj in joint.children:
        if obj.type!="MESH" or obj.hide_render:
            continue
        start = len(points)
        obj.data.calc_loop_triangles()
        points.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        faces.extend([start+i for i in tri.vertices] for tri in obj.data.loop_triangles)
    return BVHTree.FromPolygons(points,faces,all_triangles=True) if points else None


def verify():
    bpy.ops.wm.open_mainfile(filepath=str(ASSEMBLY),load_ui=False,use_scripts=False)
    scene = bpy.context.scene
    expected = {
        "Lockwarden":("Anchor",("Body","Core","Shield","Head","LegR","ShinR")),
        "Chainclaw":("ClawL",("ClawR","Carapace","PincerR")),
        "Wickveil":("TendrilF",("Core","TendrilB","TendrilR","TendrilL")),
    }
    rigs = {}
    for name in expected:
        actor = scene.objects[name]
        rigs[name] = {j.name.split(".")[0][3:]:j for j in actor.children_recursive if j.name.startswith("WP_")}
    frames = sorted(set(range(1,146,6))|{18,23,39,44,48,51,54,72,84,90,93})
    checked = 0
    for frame in frames:
        scene.frame_set(frame)
        for name,(source,others) in expected.items():
            joints = rigs[name]
            left = tree(joints[source])
            for key in others:
                right = tree(joints[key])
                if right is None:
                    continue
                if left.overlap(right):
                    raise ValueError(f"{name} frame {frame} contact between {source} and {key}")
                checked += 1
        for name,armor,release in (("Lockwarden","Shield",90),("Chainclaw","Carapace",93)):
            hidden = all(o.hide_render for o in rigs[name][armor].children if o.type=="MESH")
            if hidden != (frame>=release):
                raise ValueError(f"{name} missing release key at {frame}")
        if frame in (39,51):
            root = scene.objects["Lockwarden"]
            tip = root.matrix_world.inverted()@rigs["Lockwarden"]["HookTip"].matrix_world.translation
            if abs(tip.z-(2.376 if frame==39 else .1566))>.0002:
                raise ValueError(f"hook trajectory mismatch {tip}")
    print("UNDERTOW RELOAD PASS",len(frames),"sampled frames",checked,"mesh pairs")


if __name__=="__main__":
    verify()
