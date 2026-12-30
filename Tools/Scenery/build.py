from pathlib import Path
import sys
import bpy

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'Architecture'))
sys.path.insert(0,str(HERE))
from geo import reset, info
import props

assets={'Bench':props.bench,'Lamp':props.lamp,'Fence':props.fence,'Postbox':props.mailbox,
        'Well':props.well,'BridgePost':props.bridge_post,'Pot':props.pot,'Posy':props.posy,'Garland':props.wreath}

targets=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for model,fn in assets.items():
    if targets and model not in targets:
        continue
    reset(4509+sum(ord(c) for c in model))
    fn()
    bpy.context.view_layer.update()
    count=info()
    if count<100:
        raise ValueError(model)
    path=ROOT/'ArtSource'/'Scenery'/(model+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,check_existing=False)
    print('CREATED',model,count,flush=True)
