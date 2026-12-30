"""Create the editable harbor sources. No writes outside the Ports family."""

from __future__ import annotations

import argparse
import sys
from functools import partial
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "Belfry"), str(HERE.parent / "Registry")]
import workshop

atelier = workshop.atelier
ROOT = HERE.parents[1]
OUT = workshop.OUT = ROOT / "ArtSource/Ports"
REVIEW = workshop.REVIEW = ROOT / ".local/ports"

from carpentry import shade
from gate import entry
from paving import flagstones
from roof import roof
from stalls import stall
from walls import shell


def harbor_hall(far: bool) -> None:
    flagstones(far)
    front = shell(far)
    entry(front, far)
    roof(far)


OBJECTS = {"HarbourHall": harbor_hall, **{f"Stall{i}": partial(stall, i) for i in range(1, 7)}}


def generate(name: str, draw, far: bool) -> None:
    atelier.reset()
    atelier.pivot("Frame", (0, 0, 0))
    draw(far)
    shade(atelier.PARTS)
    workshop._save(name + ("_Far" if far else ""))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    names = args.names or list(OBJECTS)
    if set(names) - set(OBJECTS):
        parser.error(f"Choose objects from {list(OBJECTS)}")
    OUT.mkdir(exist_ok=True, parents=True)
    for name in names:
        for far in (False, True):
            generate(name, OBJECTS[name], far)


if __name__ == "__main__":
    main()
