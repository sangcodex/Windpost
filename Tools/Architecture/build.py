"""Build editable Blender files and optionally render a temporary light stage."""
import sys
from pathlib import Path

import bpy

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder))
import geo
from houses import post_office, cottage, court
from windmill import windmill
from wheel import wheel
from beacon import beacon
from annex import conservatory, workshop, pergola


BUILDINGS = {
    'PostOffice':post_office, 'Cottage':cottage, 'Court':court, 'Windmill':windmill,
    'Waterwheel':wheel, 'Beacon':beacon, 'Conservatory':conservatory,
    'Workshop':workshop, 'Pergola':pergola,
}
DISTANT = {'PostOffice', 'Cottage', 'Court', 'Windmill', 'Beacon'}


def run():
    assets = folder.parents[1] / 'ArtSource' / 'Architecture'
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    geo.far = 'far' in args
    requested = set(args) & set(BUILDINGS)
    if 'draft' in args:
        assets = folder.parents[1] / '.local' / 'Architecture'
        assets.mkdir(exist_ok=True,parents=True)
    for i,(name,fn) in enumerate(BUILDINGS.items()):
        if requested and name not in requested:
            continue
        if geo.far and name not in DISTANT:
            continue
        geo.reset(61477+13*i)
        fn()
        triangles = geo.info()
        assert triangles > 1000
        bpy.context.view_layer.update()
        label = name + ('_Far' if geo.far else '')
        bpy.ops.wm.save_as_mainfile(filepath=str(assets/(label+'.blend')),compress=True,check_existing=False)
        if 'render' in args:
            from studio import inspect
            inspect(label,'near' in args)


if __name__ == '__main__':
    run()
