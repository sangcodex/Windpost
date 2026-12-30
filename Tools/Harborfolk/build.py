"""Create the local art sources and their pose-compatible LODs. Run from Blender."""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"Characters"), str(HERE.parent/"Hunters")]

import atelier
import distant
import studio

import clothes
import residents
import workwear
from roster import ROSTER
from portraits import Apprentice, Ferrier, Guardian, Keeper

ROOT = HERE.parents[1]
OUTPUT = ROOT/"ArtSource/Harborfolk"
ARTISTS = (
    ("Chixi", Ferrier, clothes.ferrier),
    ("MengYan", Keeper, clothes.engineer),
    ("Xiaohe", Apprentice, clothes.apprentice),
    ("Sentry", Guardian, clothes.sentry),
    ("Galley", residents.Galley, workwear.galley),
    ("Smith", residents.Smith, workwear.smith),
    ("Runner", residents.Runner, workwear.runner),
    ("Ferrant", residents.Ferrant, workwear.ferrant),
    ("Scribe", residents.Scribe, workwear.scribe),
)


def build(names: list[str]) -> None:
    atelier.SOURCE = distant.ROOT = OUTPUT
    distant.PEOPLE = tuple(name for name, _, _ in ARTISTS)
    assert distant.PEOPLE == ROSTER
    if set(names)-set(ROSTER):
        raise ValueError("Select one or more Harborfolk characters")
    for name, sculpt, tailor in ARTISTS:
        if names and name not in names:
            continue
        atelier.reset()
        studio.person_rig()
        sculpt(name)
        clothes.foundation(name)
        tailor()
        if len(atelier.PIVOTS) != 20:
            raise ValueError(f"Unexpected rig in {name}")
        atelier.finish(name)
        distant.build(name)


if __name__ == "__main__":
    build(sys.argv[sys.argv.index("--")+1:])
