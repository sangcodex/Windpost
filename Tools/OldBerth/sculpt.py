"""Original no-font, metre-scale dressing for the submerged harbour."""
from __future__ import annotations

import argparse
from math import radians
from pathlib import Path
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), *(str(HERE.parent / d) for d in ("Joinery", "Characters", "Hearth"))]

import atelier
import build as studio_tools
import studio
from ruins import berth_tally, notched_jamb, quay_ruin, wreck_anchor
from service import meal_cart, ration_cradle, seventh_register
from shops import paper_workshop, sail_loft, salt_cellar

SHOPS = (sail_loft, paper_workshop, salt_cellar)
SCULPTS = (*SHOPS, notched_jamb, ration_cradle, seventh_register, quay_ruin, berth_tally,
           wreck_anchor, meal_cart)
ROOT = HERE.parents[1]
STUDIES = ROOT / ".local/oldberth"
OUTPUT = ROOT / "ArtSource/OldBerth"


def review(name, size, focus, extent, shop):
    studio.studio()
    studio_tools.expose_glow()
    bpy.context.scene.cycles.samples = 5
    wide = extent * (.953 if shop else 1.119)
    studio.photograph(name, .239, focus, wide, .21, size=size, ratio=1.103)
    studio.photograph(name + "-rear", -2.649, focus, extent, .35, size=size, ratio=1)
    if shop:
        studio.photograph(name + "-over", -.52, 1.017, extent, 1.006, size=size, ratio=1)
        bpy.context.scene.camera.data.clip_start = 2.588
        studio.photograph(name + "-inside", .061, 1.579, 3.724, .337, size=size, ratio=1.216,
                          focus=(0, .855))
    elif name == "SeventhRegister":
        studio.photograph(name + "-page", -.17, focus, extent * .902, 1.374, size=size, ratio=1.287)
    elif name in ("MealCart", "RationCradle"):
        if name == "MealCart":
            for key in ("WheelL", "WheelR"):
                atelier.PIVOTS[key][0].rotation_euler.x = radians(29)
        else:
            atelier.PIVOTS["Basket"][0].rotation_euler.y = radians(-9)
        studio.photograph(name + "-working", -.941, focus, extent, .521, size=size, ratio=1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--size", type=int, default=636)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    names = {f.__name__.title().replace("_", "") for f in SCULPTS}
    if set(args.names) - names or not 192 <= args.size <= 4096:
        parser.error(f"Select models from {sorted(names)} and a preview size between 192 and 4096")
    OUTPUT.mkdir(parents=True, exist_ok=True)
    studio_tools.OUTPUT = OUTPUT
    studio.CHECKS = STUDIES
    for sculpt in SCULPTS:
        name = sculpt.__name__.title().replace("_", "")
        if args.names and name not in args.names:
            continue
        atelier.reset()
        atelier.pivot("Frame", (0, 0, 0))
        sculpt()
        extent, focus = studio_tools.save(name)
        if args.pictures:
            review(name, args.size, focus, extent, sculpt in SHOPS)


if __name__ == "__main__":
    main()
