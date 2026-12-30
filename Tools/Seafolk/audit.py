"""Read final Unity-space geometry and attachment hierarchy without opening Unity."""
from __future__ import annotations

import gzip
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT/"Assets/Resources/Models/Seafolk"
VERT = np.dtype([("point", "<f4", (3,)), ("normal", "<i2", (3,)), ("color", "u1", (4,)),
                 ("grain", "<f2", (2,)), ("bake", "u1", (2,))])
RIGS = {
    "LanternYawl": {"OarL", "OarR", "GripL", "GripR", "Seat", "Passenger", "Painter", "BowLight", "SternLight"},
    "SevenTrader": {"Pennant", "Tiller", "BowLight", "Dealer", "Painter"},
    "FishBooth": {"LeftLight", "RightLight", "Counter", "Seller"},
    "CreelPot": {"Hitch"}, "MooringPost": {"Hitch"}, "BellFloat": {"Line"}, "TideNet": {"Line"},
    "ReedRod": {"Tip", "Reel"}, "TradeCrate": set(),
}
MOVEABLE = {"OarL", "OarR", "SternLight", "BowLight", "RightLight", "LeftLight", "Tiller", "Pennant", "Reel"}


def audit(path: Path) -> int:
    data = gzip.decompress(path.read_bytes())
    assert data[:4] == b"WPM3" and VERT.itemsize == 28
    index = 8
    def text() -> str:
        nonlocal index
        size, = unpack_from("<H", data, index)
        index += 2+size
        return data[index-size:index].decode()
    count, = unpack_from("<I", data, 4)
    parents, offsets, geometry = {}, {}, {}
    total = 0
    for _ in range(count):
        key, parent = text(), text()
        assert key not in parents
        parents[key] = parent
        x, y, z, n, m = unpack_from("<3fII", data, index)
        offsets[key] = np.array([x, y, z])
        assert np.isfinite(offsets[key]).all() and (n > 0) == (key in MOVEABLE or not key)
        index += 20
        v = np.frombuffer(data, VERT, n, index)
        index += n*VERT.itemsize
        ids = np.frombuffer(data, "<u4", m, index).reshape(-1, 3)
        index += 4*m
        if not n:
            assert not m
            continue
        assert n > 2 and ids.max() < n and m%3 == 0
        assert np.isfinite(v["point"]).all() and np.isfinite(v["grain"]).all()
        assert np.allclose(np.linalg.norm(v["normal"].astype(float)/32767, axis=1), 1, atol=.0001)
        assert v["color"][:, 3].max() <= 29
        if key.endswith("Light"):
            assert set(v["color"][:, 3]) == {13}, key
        a, b, c = v["point"][ids].transpose(1, 0, 2)
        assert np.linalg.norm(np.cross(b-a, c-a), axis=1).min() > 1e-12
        geometry[key] = v["point"]
        total += m//3
    assert len(data) == index and set(parents) == RIGS[path.stem] | {""}
    world = {}
    for key, parent in parents.items():
        assert parent == ("Oar"+key[-1] if key.startswith("Grip") else "")
        world[key] = offsets[key]+offsets[parent]
    pts = np.vstack([points+world[key] for key, points in geometry.items()])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    size = hi-lo
    print(f"{path.stem}: {total} triangles, size {size.round(4)}, bounds {lo.round(4)} to {hi.round(4)}")
    print(f"  SHA-256 {sha256(path.read_bytes()).hexdigest()}")
    for key, point in world.items():
        if key:
            print(f"  {key} {point.round(4)} in {parents[key] or 'root'}, offset {offsets[key].round(4)}")
    if path.stem == "LanternYawl":
        assert 3.67 < size[2] < 3.88 and size[0] <= 1.52 and lo[1] < 0 < hi[1]
        assert world["OarL"][0] < 0 < world["OarR"][0]
        assert world["Passenger"][2]-world["Seat"][2] > 1
        assert np.allclose(world["GripL"]-world["OarL"], [0, 0, .483], atol=.001)
    elif path.stem == "SevenTrader":
        assert 5.8 < size[2] < 6.25 and lo[1] < 0 < hi[1]
    elif path.stem not in {"BellFloat", "ReedRod"}:
        assert abs(lo[1]) < .001 and np.max(np.abs((lo+hi)[[0, 2]]*.5)) < .001
        if path.stem == "FishBooth":
            assert world["LeftLight"][0] < 0 < world["RightLight"][0]
            assert world["Counter"][2] > 0 > world["Seller"][2]
    return total


if __name__ == "__main__":
    outputs = sorted(MODELS.glob("*.wpm"))
    assert {p.stem for p in outputs} == set(RIGS)
    assert {p.stem for p in (ROOT/"ArtSource/Seafolk").glob("*.blend")} == set(RIGS)
    print("SEAFOLK_OK", len(outputs), sum(audit(p) for p in outputs))
