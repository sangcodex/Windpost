"""Intersect sampled player transforms with the baked stone, rail, nosings and lamps."""

from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import sys

from mathutils import Matrix, Vector
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Chambers"))
from verify_set import MODELS, _Piece, _read

CAPTURES = HERE.parents[1] / ".local/hunt-spindles/winding.tsv"


@lru_cache(maxsize=None)
def _asset(key):
    if key.startswith("case"):
        raw = (CAPTURES.parent / (key + ".vertices")).read_bytes()
        n, m = np.frombuffer(raw, "<u4", count=2)
        xyz = np.frombuffer(raw, "<f4", count=3 * int(n), offset=8).reshape(-1, 3)
        tris = np.frombuffer(raw, "<u4", count=int(m), offset=8 + 12 * int(n)).reshape(-1, 3)
        return {"prop": _Piece(Vector((0, 0, 0)), "", xyz, tris)}
    return _read(MODELS / (key + ".wpm"))


def _contact(tree, pose, name, key):
    asset = _asset(name)
    for label, part in asset.items():
        if key != "*" and label != key or not len(part.faces):
            continue
        frame = pose if key == "*" else pose @ Matrix.Translation(-part.pos)
        hits = tree.overlap(part.tree(frame))
        if hits:
            return len(hits)
    return 0


def main():
    geometry = _asset("Spire/BellStair")["Frame"]
    stair = geometry.tree()
    contacts = defaultdict(list)
    total = defaultdict(int)
    for row in CAPTURES.read_text().splitlines():
        sample, index, name, key, *matrix = row.split("\t")
        entries = [float(value) for value in matrix]
        matrix = Matrix([entries[:4], entries[4:8], entries[8:], [0, 0, 0, 1]])
        label = f"{sample}/{name}/{key}"
        total[label] += 1
        count = _contact(stair, matrix, name, key)
        if count:
            contacts[label].append((int(index), count))
    for label in sorted(total):
        samples = contacts[label]
        if samples:
            print(f"RUB {label} {len(samples)}/{total[label]} peak={max(n for _, n in samples)} first={samples[:4]}")
    print(f"FLIGHT matrices={sum(total.values())} contacts={sum(map(len, contacts.values()))} labels={len(total)}")
    if not total or any(contacts.values()):
        raise RuntimeError("Character clearance")


if __name__ == "__main__":
    main()
