"""Read artist sources without running model generators or relying on Unity."""
from pathlib import Path
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "ArtSource" / "Architecture"
CATEGORIES = set("Wood Bark Paint Plaster Brick Stone Roof Tile Metal Brass Ceramic Glass Glow Eye Fabric Leather Fur Hair Skin Matte Leaf Needle Petal Flower Grass Stem Fruit Moss".split())
NAMES = {
    'PostOffice': (8.4, 6.3, 8.3, ['Door','Smoke','Minute','Hour','Vane','Bell']),
    'Cottage': (5.6, 4.6, 6.4, ['Door','Smoke']),
    'Court': (7., 6., 6.3, ['Door','Smoke']),
    'Windmill': (5.2, 5.2, 9.35, ['Door','Smoke','Sails','Vane']),
    'Beacon': (9.5, 7.4, 14., ['Door','Lens','Vane','Smoke']),
    'Waterwheel': (4.1, 2.1, 3.78, ['Wheel']),
    'Conservatory': (2.67, 3.57, 3.13, ['AnnexDoor']),
    'Workshop': (3.04, 3.77, 3.3, ['AnnexDoor']),
    'Pergola': (4.53, 2.42, 2.98, []),
}


def inspect(name):
    base=name.removesuffix("_Far")
    width,depth,min_height,pivots=NAMES[base]
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/(name+'.blend')), load_ui=False, use_scripts=False)
    graph=bpy.context.evaluated_depsgraph_get()
    objects=bpy.context.scene.objects
    points=[]
    faces=0
    degenerate=0
    groups={}
    used=set()
    for obj in objects:
        assert obj.type in ('MESH','EMPTY'), (name,obj.name)
        if obj.type=='EMPTY':
            assert obj.name.startswith('WP_'), (name,obj.name)
            groups[obj.name[3:]]=np.array(obj.matrix_world.translation)
            continue
        mesh=obj.evaluated_get(graph).data
        xyz=np.empty(len(mesh.vertices)*3, np.float32)
        mesh.vertices.foreach_get('co',xyz)
        assert np.isfinite(xyz).all()
        xyz=xyz.reshape((-1,3))
        orient=np.array(obj.matrix_world)
        points.append(xyz@orient[:3,:3].T+orient[:3,3])
        normals=np.empty(len(mesh.corner_normals)*3,np.float32)
        mesh.corner_normals.foreach_get('vector',normals)
        assert np.isfinite(normals).all()
        mesh.calc_loop_triangles()
        count=len(mesh.loop_triangles)
        idx=np.empty(count*3,np.int32)
        mesh.loop_triangles.foreach_get('vertices',idx)
        p,q,r=xyz[idx].reshape((-1,3,3)).transpose(1,0,2)
        areas=np.linalg.norm(np.cross(q-p,r-p),axis=1)
        bad=int((areas<1.e-10).sum())
        if bad: print(f'TINY {name} {obj.name} {bad}')
        degenerate+=bad
        faces+=count
        assert len(mesh.materials)
        for mat in mesh.materials:
            kind=mat.name.split('_')[0]
            assert kind in CATEGORIES, (name,mat.name)
            used.add(kind)
            assert np.isfinite(mat.diffuse_color[:]).all()
            assert 0. < sum(mat.diffuse_color[:3]) < 3.001
    for key in pivots:
        assert key in groups, (name,key,groups.keys())
        if key in ('Minute','Hour','Sails','Wheel','Bell','Vane'):
            assert len(objects.get('WP_'+key).children)>0, (name,key,'empty moving part')
    bounds=np.vstack(points)
    low=bounds.min(axis=0)
    high=bounds.max(axis=0)
    size=high-low
    if base in ('PostOffice','Cottage','Court','Windmill'):
        x={'Court':-2,'Cottage':0,'PostOffice':.55,'Windmill':0}[base]
        assert abs(groups['Door'][0]-x)<.01
        assert abs(groups['Door'][1]+depth*.5)<.46
    if base=='Waterwheel':
        assert np.allclose(groups['Wheel'],[0,0,1.76],atol=.01)
        assert low[2]<-.8 and high[2]>3.74
    if base=='Beacon':
        assert np.allclose(groups['Lens'],[0,0,12.026],atol=.01)
    if base=='PostOffice':
        assert np.linalg.norm((groups['Hour']-groups['Minute'])[[0,2]])<.001
        assert {'Roof','Glass','Brass','Metal','Glow','Paint','Leaf','Fabric'}<=used
    assert size[0]>=width and size[1]>=depth and high[2]>=min_height, (name,low,high)
    assert len(used)>=6 and 20000<faces<265000, (name,len(used),faces)
    assert degenerate==0, (name,degenerate,faces)
    print(f'ARCH {name} {faces} triangles {len(objects)} objects {len(used)} surfaces',low.round(3),high.round(3))
    return faces,groups,low,high


if __name__ == '__main__':
    near=far=0
    count=0
    for name in NAMES:
        tri,anchors,lo,hi=inspect(name)
        near+=tri
        if name in ('PostOffice','Cottage','Court','Windmill','Beacon'):
            n,group,a,b=inspect(name+'_Far')
            assert set(group)==set(anchors)
            for key in group:
                assert np.allclose(group[key],anchors[key],atol=.0001), (name,key)
            assert 30000<=n<=65000 and n<.56*tri, (name,n,tri)
            assert np.allclose(a,lo,atol=.31) and np.allclose(b,hi,atol=.31), (name,a,b,lo,hi)
            far+=n
            count+=1
    print(f'ARCH VERIFIED {len(NAMES)} models, {count} distant versions, {near} + {far} triangles')
