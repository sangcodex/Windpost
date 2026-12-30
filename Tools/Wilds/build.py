"""Generate and inspect editable Wilds assets with the existing character workshop."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from forms import *
from importlib import import_module

SUBJECTS={
    "CrystalCrab":"carapace",
    "SilkSpider":"carapace",
    "Boar":"canopy",
    "FrostWolf":"canopy",
    "GaleWing":"riders",
    "Pony":"riders",
    "TideTortoise":"pilgrim",
    "Hen":"meadow",
    "Sheep":"meadow",
    "Cow":"meadow",
    "Fox":"canopy",
    "Owl":"meadow",
    "Hound":"canopy",
    "Slime":"automata",
    "HelperBot":"automata",
}


def build(subject,save):
    assert subject in SUBJECTS
    reset()
    rng.seed(3277+list(SUBJECTS).index(subject)*109)
    import_module(SUBJECTS[subject]).generate(subject)
    assert list(PIVOTS)[0]=="Body"
    finish(subject,False)
    scene=bpy.context.scene
    objects=[o for o in scene.objects if o.type=="MESH"]
    points=[o.matrix_world@V(p) for o in objects for p in o.bound_box]
    center=V([(max(p[i] for p in points)+min(p[i] for p in points))*.5 for i in range(3)])
    size=V([max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)])
    for space in (area.spaces.active for area in bpy.context.screen.areas if area.type=='VIEW_3D'):
        space.region_3d.view_distance=max(size)*1.68
        space.region_3d.view_location=center
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=str(MODEL_DIR/f"{subject}.blend"),compress=True,check_existing=False)
    for key,(obj,p) in PIVOTS.items():
        print("ANCHOR",subject,key,tuple(round(v,3) for v in (-p.x,p.z,-p.y)))
    return center,size


def run(args):
    names=[name for name in args if name in SUBJECTS]
    if "all" in args:
        names=list(SUBJECTS)
    if not names:
        raise ValueError("Provide at least one supported character name or all")
    for name in names:
        center,size=build(name,"preview" not in args)
        if "render" in args:
            from showroom import shot
            shot(name,center,size,args)


if __name__=="__main__":
    run(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
