"""Read finished WPM3 meshes in Unity coordinates. Inspect routes with Blender's BVH."""
from __future__ import annotations

import sys
from dataclasses import dataclass
from gzip import decompress
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import unpack

import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from cays import ARCH, BED, CAUSEWAY, CLAM, CROWN, DECK, HINGE, LANDING, NAMES, REED, SHIP, STEP, SWELL
from cays import TIDE, TOP, TOWER, TREAD

VERTEX = np.dtype([("point", "<f4", (3,)), ("normal", "<i2", (3,)), ("color", "u1", (4,)),
                   ("grain", "<f2", (2,)), ("bake", "u1", (2,))])
ART = ROOT/"ArtSource/Cays"
MODELS = ROOT/"Assets/Resources/Models/Cays"
UP = Vector((0, 1, 0))


@dataclass
class Landmark:
    name: str
    pivots: dict[str, np.ndarray]
    blocks: dict[str, np.ndarray]
    ids: np.ndarray
    count: int

    def points(self, **turns: tuple[float, str]) -> np.ndarray:
        points = []
        for key, vertices in self.blocks.items():
            p = vertices["point"]
            if key in turns:
                angle, axis = turns[key]
                matrix = np.array(Matrix.Rotation(np.deg2rad(angle), 3, axis))
                p = np.einsum("ij,kj->ki", matrix, p)
            points.append(p+self.pivots[key])
        return np.vstack(points)


def read_text(stream: BytesIO) -> str:
    length, = unpack("<H", stream.read(2))
    return stream.read(length).decode()


def load(key: str) -> Landmark:
    blob = (MODELS/(key+".wpm")).read_bytes()
    stream = BytesIO(decompress(blob))
    assert stream.read(4) == b"WPM3" and VERTEX.itemsize == 28
    count, = unpack("<I", stream.read(4))
    pivots, blocks, ids = {}, {}, []
    offset = 0
    for _ in range(count):
        node, parent = read_text(stream), read_text(stream)
        assert node not in pivots and parent == ""
        x, y, z, n, m = unpack("<3fII", stream.read(20))
        pivots[node] = np.array([x, y, z])
        assert np.isfinite(pivots[node]).all()
        if not n:
            assert not m
            continue
        assert n > 2 and m >= 3 and m%3 == 0
        vertices = np.frombuffer(stream.read(n*VERTEX.itemsize), VERTEX, n)
        faces = np.frombuffer(stream.read(m*4), "<u4", m).reshape(-1, 3)
        assert faces.max() < n and len(np.unique(faces)) == n
        assert np.isfinite(vertices["point"]).all() and np.isfinite(vertices["grain"]).all()
        assert vertices["color"][:, 3].max() <= 29
        normals = np.linalg.norm(vertices["normal"].astype(float)/32767, axis=1)
        assert np.allclose(normals, 1, atol=.0001), (key, node, normals.min())
        a, b, c = vertices["point"][faces].transpose(1, 0, 2)
        areas = np.linalg.norm(np.cross(b-a, c-a), axis=1)
        assert areas.min() > 1e-12, (key, node, areas.min())
        blocks[node] = vertices
        ids.append(faces+offset)
        offset += n
    assert stream.read() == b""
    model = Landmark(key, pivots, blocks, np.vstack(ids), sum(map(len, ids)))
    limits = model.points()
    print(f"{key} tris={model.count} bounds={limits.min(axis=0).round(4)}..{limits.max(axis=0).round(4)} "
          f"size={np.ptp(limits, axis=0).round(4)} sha256={sha256(blob).hexdigest()}", flush=True)
    for name, point in pivots.items():
        if name:
            print(" ", name, point.round(5))
    return model


def support(points: np.ndarray, faces: np.ndarray, bed: float) -> int:
    """Screen disconnected pieces by connecting touching triangles and flood-filling from the seabed."""
    tree = BVHTree.FromPolygons(points.tolist(), faces.tolist(), all_triangles=True, epsilon=.0015)
    adjacency = tree.overlap(tree)
    parents = list(range(len(faces)))

    def root(i: int) -> int:
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    def link(a: int, b: int) -> None:
        u, v = root(a), root(b)
        if u != v:
            parents[max(u, v)] = min(u, v)

    seen = {}
    _, mapping = np.unique(points.round(5), axis=0, return_inverse=True)
    for i, tri in enumerate(mapping.reshape(-1)[faces].tolist()):
        for index in tri:
            link(i, seen.setdefault(index, i))
    for a, b in adjacency:
        link(a, b)
    groups = np.array([root(i) for i in range(len(faces))])
    free = []
    for group in np.unique(groups):
        samples = points[faces[groups == group]].reshape(-1, 3)
        if samples[:, 1].min() > bed+.004:
            free.append((len(samples)//3, samples.min(axis=0), samples.max(axis=0)))
    if free:
        print(f"  {len(free)} clusters without bed intersections")
        for n, low, high in sorted(free, key=lambda p: p[0], reverse=True)[:35]:
            print(f"    {n} pieces at {((low+high)/2).round(4)} size={(high-low).round(4)}")
    return len(free)


def probe(shape: BVHTree, path: list[tuple[float, float]]) -> None:
    clearance, drift = 7., 0.
    width = .57
    for x in np.linspace(-width, width, 11):
        for z, h in path:
            sample = Vector((x, h+.041, z))
            point, _, _, gap = shape.ray_cast(sample, -UP, .081)
            if point is None:
                raise ValueError(f"No deck at {sample}")
            drift = max(drift, abs(point.y-h))
            above, _, _, distance = shape.ray_cast(sample, UP, 7.)
            if above is not None:
                clearance = min(clearance, distance+.041)
                assert clearance >= 1.722, (sample, above)
    print(f"  {11*len(path)} deck probes at x ±{width}, worst drop {drift:.4f}, clearance >= {clearance:.3f}")
    assert drift < .019


def inspect(name: str, model: Landmark) -> None:
    points = model.points()
    if name == CLAM:
        assert abs(points[:, 1].min()) < .012 and np.ptp(points[:, 0]) > 1.
        assert set(model.blocks) == {"", "Lid", "Pearl"}
        assert set(model.blocks["Pearl"]["color"][:, 3]) == {13}
        print(f'  open height={model.points(Lid=(-58, "X"))[:, 1].max():.3f}')
        assert not support(points, model.ids, 0)
        assert not support(model.points(Lid=(-58, "X")), model.ids, 0)
        return
    shape = BVHTree.FromPolygons(points.tolist(), model.ids.tolist(), all_triangles=True)
    assert abs(points[:, 1].min()-BED) < .002
    assert 5 < np.ptp(points[:, 0]) < 8.2 and 6 < np.ptp(points[:, 2]) < 8.2
    start = 5 if name == ARCH else 1
    stairs = [(LANDING+TREAD*(i-.5), TOP-i*STEP) for i in range(start, 9)]
    assert STEP < .29 and abs(TOP-STEP*8+TIDE+.76) < .29
    assert TOP-TIDE-SWELL > .17 and CAUSEWAY+TIDE-SWELL > .11
    assert DECK+TIDE-SWELL > .53 and CAUSEWAY < TIDE-.49-SWELL
    if name == TOWER:
        assert set(model.blocks) == {"", "Cowl", "Vane", "Echo"}
        assert np.allclose(model.pivots["Cowl"], (0, CROWN, -REED))
        assert .03 < model.pivots["Echo"][2] < 1.
        assert set(model.blocks["Echo"]["color"][:, 3]) == {13}
        stairs.extend((z, TOP) for z in np.linspace(1.013, 1.572, 11))
    elif name == SHIP:
        assert set(model.blocks) == {"", "Mail"} and "Missing" in model.pivots
        bottom = model.blocks["Mail"]["point"][:, 1].min()+model.pivots["Mail"][1]
        assert abs(bottom-TOP) < .01
        stairs.extend((z, TOP) for z in np.linspace(-.836, 1.583, 42))
    elif name == ARCH:
        assert set(model.blocks) == {"", "Lid", "Pearl"}
        assert np.allclose(model.pivots["Lid"], (0, DECK+.159, -HINGE))
        assert set(model.blocks["Pearl"]["color"][:, 3]) == {13}
        opened = model.points(Lid=(-58, "X"))
        assert opened[:, 1].min() >= BED-.001
        stairs.extend((z, CAUSEWAY) for z in np.linspace(-1.223, 2.743, 73))
        stairs.append((-1.498, -.03))
        stairs.extend((z, DECK) for z in np.linspace(-2.328, -1.761, 13))
    probe(shape, stairs)
    assert not support(points, model.ids, BED)
    if name == TOWER:
        assert not support(model.points(Cowl=(59, "Y"), Vane=(76, "Y")), model.ids, BED)
    elif name == ARCH:
        assert not support(model.points(Lid=(-58, "X")), model.ids, BED)


def check(selection: list[str]) -> None:
    keys = {name+suffix for name in NAMES for suffix in ("", "_Far")}
    assert {p.stem for p in ART.glob("*.blend")} == keys
    assert {p.stem for p in MODELS.glob("*.wpm")} == keys
    for name in selection or NAMES:
        near, far = load(name), load(name+"_Far")
        assert near.count < 110000 and far.count < 15000
        assert np.allclose(np.ptp(near.points(), axis=0), np.ptp(far.points(), axis=0), atol=.33)
        assert near.pivots.keys() == far.pivots.keys()
        for key, p in near.pivots.items():
            assert np.allclose(far.pivots[key], p)
        for model in [near, far]:
            inspect(name, model)
    print("CAYS_OK", len(selection or NAMES)*2, "landmark models")


if __name__ == "__main__":
    check(sys.argv[sys.argv.index("--")+1:])
