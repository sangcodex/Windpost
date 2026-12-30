"""Assemble the new role rig and optional distant version. Never change the shared cast."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import trades
from faces import hairstyle
from workshop import *

ACTORS=("Smith","Miner","Angler","Child","Host","Folk","Herbalist")


def build(name,save=True):
    assert name in ACTORS
    reset()
    rng.seed(1457+ACTORS.index(name))
    person_rig()
    face=hairstyle(name)
    waistline(name)
    if name in ("Smith","Miner","Angler"):
        getattr(trades,name.lower())()
    else:
        import residents
        residents.clothes(name,face)
    quarter(name)
    finish(name,save)
    if save:
        import distant
        distant.ROOT=DEST
        distant.PEOPLE=ACTORS
        distant.build(name)


def run(args):
    names=ACTORS if "all" in args else [n for n in args if n in ACTORS]
    if not names:
        raise ValueError("Choose one or more role names")
    for name in names:
        build(name,"preview" not in args)
        if "render" in args:
            from studio import studio,photograph
            import studio as temporary
            temporary.CHECKS=atelier.CHECKS
            studio()
            photograph(name+"-front",-.364,.858,1.98,.14,655)


if __name__=="__main__":
    run(sys.argv[sys.argv.index("--")+1:])
