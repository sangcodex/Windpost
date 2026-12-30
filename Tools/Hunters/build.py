"""Cut five sets of expedition clothes onto the original Windpost portrait rig."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "Characters"))

import atelier
import distant
import portrait
import studio
import tailoring

import dress
import headdress
import kit

FACES = {
    "Aegis": "F5BC8C D67759 361C27 693834 9A5843 30596B",
    "Kestrel": "D79164 B85641 351F24 592921 914427 648037",
    "Solstice": "FFCFB3 D8786D 46243D 813453 C75756 684283",
    "Reef": "C88558 A34133 6D938F A3C5C4 E0ECD8 147A83",
    "Rivet": "EEAE75 C45836 582521 AF4022 E77C27 664324",
}
WOOL = {
    "Aegis": "173758 305885 0F2336 BD342B 78212C F26942 293349",
    "Kestrel": "205341 508143 163731 F1AB39 B64725 FFDC78 532D2A",
    "Solstice": "41265A 654079 251B43 3D8CA4 1B496F 74D9D2 2B2346",
    "Reef": "146877 24A798 14444E EC664E 9E3432 F9B761 204769",
    "Rivet": "96401C DB822B 632825 32607A 24394D 60A9A0 392730",
}


def build(name, pictures):
    atelier.reset()
    studio.person_rig()
    portrait.FACE["Courier"] = tuple(FACES[name].split())
    tailoring.ROLES["Courier"] = tuple(WOOL[name].split())
    face = portrait.Portrait("Courier")
    tailoring.outfit("Courier")
    discard = ("Glove - ", "Underlap - ") if name == "Aegis" else ("Glove - ",)
    atelier.PARTS[:] = [p for p in atelier.PARTS if not p.name.startswith(discard)]
    dress.gloves()
    dress.uniform(name)
    headdress.SHAPES[name](face)
    kit.PACKS[name]()
    atelier.finish(name, True)
    if pictures:
        studio.studio()
        studio.photograph(name, -.47, .91, 2.14, .105, size=1000)
        studio.photograph(name + "-turn", 2.76, .9, 2.14, .18, size=760)
    distant.build(name)


if __name__ == "__main__":
    atelier.SOURCE = distant.ROOT = atelier.PROJECT / "ArtSource" / "Hunters"
    studio.CHECKS = atelier.PROJECT / ".local" / "Hunters"
    distant.PEOPLE = tuple(FACES)
    parser = argparse.ArgumentParser()
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("roles", nargs="*")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    for role in args.roles or FACES:
        build(role, args.pictures)
