"""Inspect the exported Wayfarer files in a temporary studio."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from workshop import *
import studio


def run(args):
    names=[s for s in args if (DEST/(s+".blend")).exists()]
    reset()
    for i,name in enumerate(names):
        with bpy.data.libraries.load(str(DEST/(name+".blend"))) as (src,dst):
            dst.objects=src.objects
        for obj in dst.objects:
            bpy.context.collection.objects.link(obj)
            if not obj.parent:
                obj.location.x+=(i-.5*(len(names)-1))*.886
                obj.rotation_euler.z=(.19 if i%2==0 else -.21)+(pi if "back" in args else 0.)
    studio.CHECKS=atelier.CHECKS
    studio.studio()
    bpy.context.scene.cycles.samples=3
    tag=names[0]+("-back" if "back" in args else "-front")
    width=max(2.2,.928*len(names))
    studio.photograph(tag,.0,.891,width,.07,570,width/1.97)


if __name__=="__main__":
    run(sys.argv[sys.argv.index("--")+1:])
