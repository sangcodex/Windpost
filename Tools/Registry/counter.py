"""Write the editable sources. All geometry is authored in metres, facing negative Blender Y."""

from __future__ import annotations

import argparse
import sys
from functools import partial
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), *(str(HERE.parent / name) for name in ("Belfry", "Chambers"))]
import workshop

# The workshop sets the original Hearth and Characters module search paths.
atelier = workshop.atelier

from cabinet import harbour_register
from desk import clerk_desk, quill
from finish import wear
from freight import freight
from wharf import berth_sign, ledger_pier

sys.path[:0] = [
    str(HERE),
    *(str(HERE.parent / k) for k in ("Keepers", "Harborfolk", "Characters", "Hunters")),
]
import officer

ROOT = HERE.parents[1]
workshop.OUT = ROOT / "ArtSource/Registry"
workshop.REVIEW = ROOT / ".local/registry"
OBJECTS = {
    "HarbourRegister": harbour_register,
    "ClerkDesk": clerk_desk,
    "Quill": quill,
    "LedgerPier": ledger_pier,
    "LedgerPier_Far": partial(ledger_pier, True),
    "BerthSign": berth_sign,
    "BerthSign_Far": partial(berth_sign, True),
}
for berth in range(1, 7):
    OBJECTS[f"Freight{berth}"] = partial(freight, berth)
    OBJECTS[f"Freight{berth}_Far"] = partial(freight, berth, True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    names = [*OBJECTS, officer.NAME]
    if set(args.names) - set(names):
        parser.error(f"Choose names from {names}")
    workshop.OUT.mkdir(exist_ok=True, parents=True)
    for name, draw in OBJECTS.items():
        if args.names and name not in args.names:
            continue
        atelier.reset()
        atelier.pivot("Frame", (0, 0, 0))
        draw()
        if not name.startswith(("LedgerPier", "Quill")):
            wear()
        workshop._save(name)
    if not args.names or officer.NAME in args.names:
        officer.build(workshop.OUT)


if __name__ == "__main__":
    main()
