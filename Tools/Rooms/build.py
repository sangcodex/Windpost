"""Regenerate the hearth room and each furniture layer without stage geometry."""
from pathlib import Path
import sys

import bpy

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'Architecture')]
from geo import reset, info
import hall
import hearth

ROOT=HERE.parents[1]
DEST=ROOT/'ArtSource'/'Rooms'


def common():
    hall.floor()
    hall.floor_cloth()
    hall.walls()
    hall.roof()
    hall.chandelier()
    hearth.chimney()
    hearth.flames()
    hearth.entry()
    hearth.tall_clock()
    hearth.mudroom()


def build(name):
    reset({"Room":763,"Study":184,"Mailroom":327,"Bakery":698}[name])
    if name=="Room":
        common()
    else:
        import furnishings
        furnishings.make(name)
    bpy.context.view_layer.update()
    count=info()
    anchors=[o for o in bpy.context.scene.objects if o.type=="EMPTY"]
    for o in anchors:
        print("SOCKET",o.name,tuple(round(x,3) for x in o.matrix_world.translation))
    assert count>5000
    print("ROOM SUMMARY",name,count,flush=True)
    DEST.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST/(name+".blend")),check_existing=False,compress=True)


if __name__=="__main__":
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name in ["Room","Study","Mailroom","Bakery"]:
        if name in args or 'all' in args or not args:
            build(name)
