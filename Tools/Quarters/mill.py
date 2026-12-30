"""Check the mill in the actual lookout fixture, including the rotating sails.

Use Blender in background mode after a successful hunt-lookout proof.
"""

import math
from pathlib import Path
import sys

from mathutils import Matrix

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "Tools" / "Chambers"))
from verify_set import MODELS, _read


def lots(path):
    text = path.read_text(encoding="utf-8")
    if "RUNE_LOOKOUT_OK" not in text or "PROOF_END errors=0" not in text:
        raise ValueError("Run the hunt-lookout fixture first")
    for line in text.splitlines():
        if line.startswith("RUNE_LOT "):
            _, name, *data = line.split()
            yield name, tuple(map(float, data))


def origin(data):
    x, y, z, yaw, width, depth = data
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(
        math.radians(yaw), 4, "Y"
    ) @ Matrix.Diagonal((width, (width + depth) / 2, depth, 1.0))


def read_model(name, suffix):
    file = MODELS / f"{name}{suffix}.wpm"
    return _read(file if file.is_file() else MODELS / f"{name}.wpm")


def verify(records, suffix):
    surroundings = []
    mill = None
    for name, data in records:
        parts = read_model(name, suffix)
        if name == "Architecture/Windmill":
            mill = parts
            base = origin(data)
            continue
        for key, piece in parts.items():
            if len(piece.faces):
                surroundings.append((name, key, piece.tree(origin(data))))
    if not mill or len(surroundings) < 2:
        raise ValueError("Fixture is incomplete")

    for key, part in mill.items():
        if not len(part.faces):
            continue
        pivot = Matrix.Translation(part.pos)
        if key == "Sails":
            axis, angles = "Z", range(360)
        elif key == "Vane":
            axis, angles = "Y", range(-30, 31)
        else:
            axis, angles = "Y", [0]
        for angle in angles:
            turn = Matrix.Rotation(math.radians(angle), 4, axis)
            tree = part.tree(base @ pivot @ turn @ pivot.inverted())
            for label, joint, other in surroundings:
                pairs = tree.overlap(other)
                if pairs:
                    raise ValueError(
                        f"{suffix} {key} {angle} vs {label}/{joint} "
                        f"has {len(pairs)} overlapping triangles"
                    )
    print(f"MILL_CLEAR lod={suffix or 'near'} neighbours={len(surroundings)} sails=360 vane=61")


if __name__ == "__main__":
    records = list(lots(ROOT / ".local" / "hunt-lookout.log"))
    for lod in ("", "_Far"):
        verify(records, lod)
