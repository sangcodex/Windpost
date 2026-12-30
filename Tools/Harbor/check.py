"""Read each native harbor model and verify the post-modifier game geometry."""
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'ArtSource/Harbor'
RIGS = {
    "Dock": {"WP_Lens"},
    "Ferry": {"WP_Flag", "WP_Lens"},
    "Skiff": {"WP_Seat", "WP_Lens", "WP_OarL", "WP_OarR"},
    "PaperBoat": set(),
}
TAGS = {'Matte','Wood','Bark','Paint','Plaster','Brick','Stone','Roof','Tile','Metal','Brass','Ceramic',
        'Glass','Glow','Eye','Fabric','Leather','Fur','Hair','Skin','Leaf','Needle','Petal','Flower',
        'Grass','Stem','Fruit','Moss','Water','Snow'}


def verify(name, markers):
    bpy.ops.wm.open_mainfile(filepath=str(ART / (name + '.blend')), load_ui=False)
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    tri_count = 0
    all_points = []
    found = set()
    for obj in bpy.context.scene.objects:
        if obj.type == 'EMPTY':
            found.add(obj.name)
            continue
        assert obj.type == 'MESH', obj.name
        active = obj.evaluated_get(graph)
        mesh = active.to_mesh()
        assert len(mesh.vertices)>0 and len(mesh.materials)>0, obj.name
        count = len(mesh.loop_triangles)
        areas = np.empty(count,dtype=np.float32)
        mesh.loop_triangles.foreach_get('area',areas)
        assert np.all(np.isfinite(areas)) and np.min(areas)>1e-12, (name,obj.name,np.min(areas))
        tags = {m.name.split('_')[0] for m in mesh.materials}
        assert tags <= TAGS, (name, obj.name, tags)
        basis = np.array(obj.matrix_world)
        local = np.empty(len(mesh.vertices)*3,dtype=np.float32)
        mesh.vertices.foreach_get("co", local)
        pts = local.reshape(-1,3) @ basis[:3,:3].T + basis[:3,3]
        assert np.all(np.isfinite(pts)), (name,obj.name)
        all_points.append(pts)
        tri_count += count
        if name=='Dock' and obj.name.startswith('Salt-washed'):
            assert np.allclose(np.max(pts,axis=0),np.array([1.425,3.1,0]),atol=.012)
            assert np.allclose(np.min(pts,axis=0)[:2],np.array([-1.425,-3.1]),atol=.012)
        if name=='Dock':
            inside = np.abs(pts[:,0])<.899
            above = pts[:,2]>.048
            assert not np.any(inside & above), (name,obj.name)
        if name=='Skiff' and obj.name.startswith('Teak'):
            assert abs(np.max(pts[:,2])-.38)<.001, obj.name
        active.to_mesh_clear()
    assert found==markers,(name,found)
    all_points=np.vstack(all_points)
    lo=all_points.min(axis=0)
    hi=all_points.max(axis=0)
    dims=hi-lo
    if name=='Skiff':
        assert 3.5 < dims[1] < 3.95
        assert np.allclose(bpy.data.objects['WP_Seat'].location,(0,.70,.38))
        assert bpy.data.objects['WP_OarL'].location.x>0 and bpy.data.objects['WP_OarR'].location.x<0
        assert all(len(bpy.data.objects['WP_Oar'+side].children)==2 for side in ('L','R'))
    elif name=='Dock':
        assert abs(lo[2]+3.3)<.001
        assert bpy.data.objects['WP_Lens'].location.z>1.8
    elif name=='PaperBoat':
        assert .54<dims[1]<.56 and .17<hi[2]<.235
    elif name=='Ferry':
        assert 5.3<dims[1]<5.93 and hi[2]>5.0 and 1.85 < dims[0] < 2.4
        assert len(bpy.data.objects['WP_Flag'].children)==2
    assert lo[2]<0<hi[2]
    print(f"HARBOR CHECK {name}: {tri_count} triangles, span {np.round(dims,3)}, min={np.round(lo,3)}, max={np.round(hi,3)}", flush=True)
    return tri_count


print('HARBOR OK',len(RIGS),'models',sum(verify(name, markers) for name, markers in RIGS.items()),'triangles')
