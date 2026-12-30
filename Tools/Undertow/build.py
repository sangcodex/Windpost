"""Make the Undertow rigs, or photograph the saved originals in articulation."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(HERE),*(str(HERE.parent / key) for key in ("Characters","Hunters","Leviathan","Architecture","Shipwright"))]

import atelier

SOURCE = ROOT/"ArtSource"/"Undertow"
REVIEWS = ROOT/".local"/"undertow"


def make(parts):
    for module in parts:
        for far in (False,True):
            atelier.reset()
            atelier.SOURCE = SOURCE
            module.sculpt(far)
            name = module.NAME+("_Far" if far else "")
            atelier.finish(name)


if __name__=="__main__":
    import lockwarden
    import chainclaw
    import wickveil

    parser = argparse.ArgumentParser()
    parser.add_argument("--pictures",action="store_true",help="Render saved source files without overwriting them")
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if args.pictures:
        from studies import pictures
        pictures(SOURCE,REVIEWS)
    else:
        make((lockwarden,chainclaw,wickveil))
