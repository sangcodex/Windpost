"""Author the castle night shift with the shared resident rig, then reduce the distant meshes."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / name) for name in ("Harborfolk", "Characters", "Hunters")]

import bpy
import atelier
import clothes
import distant
import studio

import livery
from faces import Cook, Runner, BellTender
from sleeves import replace_cuffs

SOURCE = HERE.parents[1] / "ArtSource/Keepers"
PEOPLE = (Cook, Runner, BellTender)


def _build(name: str, sculpt, costume) -> None:
    atelier.reset()
    studio.person_rig()
    sculpt(name)
    clothes.foundation(name)
    costume()
    if len(atelier.PIVOTS) != 20:
        raise ValueError(f"Unexpected joints in {name}")
    atelier.finish(name)
    distant.build(name)
    far = SOURCE / f"{name}_Far.blend"
    bpy.ops.wm.open_mainfile(filepath=str(far), load_ui=False, use_scripts=False)
    bpy.context.preferences.filepaths.save_version = 0
    replace_cuffs(name)
    bpy.ops.wm.save_as_mainfile(filepath=str(far), compress=True, check_existing=False)


if __name__ == "__main__":
    atelier.SOURCE = distant.ROOT = SOURCE
    names = distant.PEOPLE = tuple(who.__name__ for who in PEOPLE)
    parser = argparse.ArgumentParser()
    parser.add_argument("--names", choices=names, nargs="+", default=names)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    for who, clothing in zip(PEOPLE, (livery.cook, livery.runner, livery.bell_tender), strict=True):
        if who.__name__ in args.names:
            _build(who.__name__, who, clothing)
