"""Reapply ambient occlusion per moving piece; the closed shell should not darken the pearl."""

import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Registry"))
from packed import MODELS, independent_ao

if __name__ == "__main__":
    for name in ("HarbourHall", *(f"Stall{j}" for j in range(1, 7))):
        target = MODELS.parent / "Ports"
        target.mkdir(exist_ok=True, parents=True)
        for suffix in ("", "_Far"):
            file = HERE.parents[1] / ".local/ports/boatyard/Ports" / f"{name}{suffix}.wpm"
            if not suffix:
                independent_ao(file)
            body = file.read_bytes()
            final = target / file.name
            if not final.exists() or body != final.read_bytes():
                file.replace(final)
