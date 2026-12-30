"""Build the six adult stall keepers and their working tools as a targeted WPM family."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE),
    *(str(HERE.parent / k) for k in ("Keepers", "Harborfolk", "Characters", "Hunters")),
]

import atelier
import bpy
import clothes
import distant
import studio
from bluequay import Fisher, Founder, Loomkeeper
from dyes import PEOPLE, TOOLS
from redquay import Baker, Botanist, Diver
from sleeves import replace_cuffs
from workcoats import distant_bands, finish

ROOT = HERE.parents[1]
ART = ROOT / "ArtSource/Trades"
TEAM = (Diver, Baker, Botanist, Loomkeeper, Founder, Fisher)


def sculpt(i: int, name: str) -> None:
    atelier.reset()
    studio.person_rig()
    TEAM[i - 1](name)
    clothes.foundation(name)
    finish(name, i)
    if len(atelier.PIVOTS) != 20:
        raise ValueError(name + " resident pivot mismatch")
    atelier.finish(name)
    distant.build(name)
    far = ART / f"{name}_Far.blend"
    bpy.ops.wm.open_mainfile(filepath=str(far), load_ui=False, use_scripts=False)
    bpy.context.preferences.filepaths.save_version = 0
    replace_cuffs(name)
    distant_bands(name, i)
    bpy.ops.wm.save_as_mainfile(filepath=str(far), compress=True, check_existing=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    want = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :]).names
    if set(want) - set(PEOPLE + TOOLS):
        parser.error(f"Choose from {PEOPLE + TOOLS}")
    atelier.SOURCE = distant.ROOT = ART
    distant.PEOPLE = PEOPLE
    for i, name in enumerate(PEOPLE, 1):
        if not want or name in want:
            sculpt(i, name)
    for i, name in enumerate(TOOLS, 1):
        if not want or name in want:
            from handtools import make

            atelier.reset()
            make(i)
            atelier.finish(name)


if __name__ == "__main__":
    main()
