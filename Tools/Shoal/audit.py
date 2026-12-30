"""Decode each published mesh and replay the art poses in the Unity basis."""

from __future__ import annotations

import sys
from dataclasses import dataclass
from gzip import decompress
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from struct import unpack

import numpy as np

sys.dont_write_bytecode = True
from animals import FISH, GULL, NAMES, Turn, fish_pose, gull_pose, seal_pose

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT/"Assets/Resources/Models/Shoal"
SOURCE = ROOT/"ArtSource/Shoal"
VERTEX = np.dtype([("point", "<f4", (3,)), ("normal", "<i2", (3,)), ("color", "u1", (4,)),
                   ("grain", "<f2", (2,)), ("bake", "u1", (2,))])


def tree(name: str) -> dict[str, str]:
    parents = {"": "", "Body": ""}
    if name in FISH:
        parents.update(Hook="Body", Tail="Body")
    elif name == GULL:
        parents.update(Head="Body", WingL="Body", WingR="Body", TipL="WingL", TipR="WingR",
                       FootL="Body", FootR="Body")
    else:
        parents.update(Spine="Body", Head="Spine", Blink="Head", ForeL="Body", ForeR="Body",
                       HindL="Body", HindR="Body", Tail="Body")
    return parents


def euler(turn: Turn) -> np.ndarray:
    """Quaternion.Euler composes local rotations in Z-X-Y order."""
    x, y, z = np.cos(np.radians(turn))
    a, b, c = np.sin(np.radians(turn))
    return (np.array([[y, 0, b], [0, 1, 0], [-b, 0, y]]) @ np.array([[1, 0, 0], [0, x, -a], [0, a, x]])
            @ np.array([[z, -c, 0], [c, z, 0], [0, 0, 1]]))


@dataclass
class Pose:
    joints: dict[str, np.ndarray]
    mesh: dict[str, np.ndarray]

    @property
    def bounds(self) -> np.ndarray:
        points = np.vstack(list(self.mesh.values()))
        return np.array([points.min(axis=0), points.max(axis=0)])

    @property
    def size(self) -> np.ndarray:
        return np.ptp(self.bounds, axis=0)


@dataclass
class Model:
    parents: dict[str, str]
    offsets: dict[str, np.ndarray]
    vertices: dict[str, np.ndarray]
    triangles: int

    def pose(self, turns: dict[str, Turn], blink: float = 1.) -> Pose:
        joints, matrix, points = {}, {}, {}
        assert turns.keys() <= self.parents.keys()
        for name, parent in self.parents.items():
            rotation = matrix.get(parent, np.eye(3))
            joints[name] = rotation @ self.offsets[name] + joints.get(parent, 0)
            matrix[name] = rotation @ euler(turns.get(name, (0, 0, 0)))
            if name == "Blink":
                matrix[name] = matrix[name] @ np.diag([1, blink, 1])
            if name in self.vertices:
                points[name] = np.einsum("ij,kj->ki", matrix[name], self.vertices[name]["point"])+joints[name]
                assert np.isfinite(points[name]).all()
        return Pose(joints, points)


def read_text(stream: BytesIO) -> str:
    length, = unpack("<H", stream.read(2))
    return stream.read(length).decode()


def load(name: str, far: bool) -> Model:
    stem = name+("_Far" if far else "")
    blob = (MODELS/f"{stem}.wpm").read_bytes()
    stream = BytesIO(decompress(blob))
    assert stream.read(4) == b"WPM3" and VERTEX.itemsize == 28
    count, = unpack("<I", stream.read(4))
    assert count == len(tree(name))
    model = Model({}, {}, {}, 0)
    for _ in range(count):
        key, parent = read_text(stream), read_text(stream)
        assert key not in model.parents and (not key or parent in model.parents)
        model.parents[key] = parent
        x, y, z, n, m = unpack("<3fII", stream.read(20))
        model.offsets[key] = np.array([x, y, z])
        assert np.isfinite(model.offsets[key]).all()
        if key in ("", "Hook"):
            assert n == m == 0
            continue
        assert n > 2 and m >= 3 and m%3 == 0
        vertices = np.frombuffer(stream.read(n*VERTEX.itemsize), VERTEX, n)
        faces = np.frombuffer(stream.read(m*4), "<u4", m).reshape(-1, 3)
        assert faces.max() < n and len(np.unique(faces)) == n
        assert np.isfinite(vertices["point"]).all() and np.isfinite(vertices["grain"]).all()
        assert vertices["color"][:, 3].max() <= 29
        lengths = np.linalg.norm(vertices["normal"].astype(float)/32767, axis=1)
        assert np.allclose(lengths, 1, atol=.0001), (stem, key, lengths.min())
        a, b, c = vertices["point"][faces].transpose(1, 0, 2)
        areas = np.linalg.norm(np.cross(b-a, c-a), axis=1)
        assert areas.min() > 1e-12, (stem, key, areas.min())
        model.vertices[key] = vertices
        model.triangles += m//3
    assert stream.read() == b"" and tree(name) == model.parents
    rest = model.pose({})
    print(f"{stem} tris={model.triangles} size={rest.size.round(4)} sha256={sha256(blob).hexdigest()}")
    return model


def fish(name: str, model: Model) -> None:
    rest = model.pose({})
    size = FISH[name]
    assert abs(rest.size[2]-size) < .012 and np.allclose(rest.joints["Body"], 0)
    hook = rest.joints["Hook"]
    assert 0 < rest.bounds[1, 2]-hook[2] < .006
    assert np.linalg.norm(rest.mesh["Body"]-hook, axis=1).min() < .007
    turn = model.pose(fish_pose())
    assert np.linalg.norm(turn.mesh["Tail"]-rest.mesh["Tail"], axis=1).max() > .067*size
    for bend in [-31, 31]:
        fan = model.pose({"Tail": (0, bend, 0)}).mesh["Tail"]
        assert np.linalg.norm(fan-rest.joints["Tail"], axis=1).min() < .02*size
        assert fan[:, 2].max()-rest.mesh["Body"][:, 2].min() > .04*size
    held = model.pose(fish_pose(True))
    assert held.joints["Hook"][1] > .47*size and held.bounds[1, 1]-held.joints["Hook"][1] < .008
    if name == "SeventhLight":
        lights = rest.mesh["Body"][model.vertices["Body"]["color"][:, 3] == 13]
        for sign in (-1, 1):
            lamps = lights[(lights[:, 0]*sign > .01) & (np.abs(lights[:, 1]) < .05)]
            assert np.sum(np.diff(np.sort(lamps[:, 2])) > .018) == 6
    print(f'  Hook={hook.round(5)} Tail={rest.joints["Tail"].round(5)}')


def gull(model: Model) -> None:
    perch = model.pose(gull_pose(True))
    flight = model.pose(gull_pose(False))
    assert .26 < perch.size[0] < .38 and flight.size[0] > 1.1
    for side in ("L", "R"):
        assert abs(perch.mesh["Foot"+side][:, 1].min()) < .004
        assert perch.mesh["Wing"+side][:, 1].min() > .04
        assert flight.mesh["Foot"+side][:, 1].min() > .08
    # Start tucking feet once clear of the deck. Mid-turn the toes swing below the rest plane.
    folded, open_wings = gull_pose(True), gull_pose(False)
    for t in np.linspace(0, 1, 21):
        angles = {k: np.array(v)*(1-t)+np.array(open_wings[k])*t for k, v in folded.items()}
        motion = model.pose(angles)
        assert motion.bounds[0, 1] > -.05 and motion.size[0] < 1.2
    print(f"  perch={perch.size.round(4)} glide={flight.size.round(4)}")


def seal(model: Model) -> None:
    look = model.pose(seal_pose(True))
    nap = model.pose(seal_pose(False), .076)
    assert look.joints["Blink"][1]-nap.joints["Blink"][1] > .14
    for pose in (look, nap):
        assert abs(pose.bounds[0, 1]) < .004
        for side in ("L", "R"):
            assert abs(pose.mesh["Fore"+side][:, 1].min()) < .005
    turns = seal_pose(False)
    up = (euler(turns["Spine"]) @ euler(turns["Head"]))[:, 1]
    assert np.ptp(np.einsum("ij,j->i", nap.mesh["Blink"], up)) < .007
    print(f"  look={look.size.round(4)} nap={nap.size.round(4)}")


def check() -> None:
    keys = {k+suffix for k in NAMES for suffix in ("", "_Far")}
    assert {p.stem for p in SOURCE.glob("*.blend")} == keys
    assert {p.stem for p in MODELS.glob("*.wpm")} == keys
    for name in NAMES:
        close, far = (load(name, level) for level in (False, True))
        assert close.triangles < (20000 if name in FISH else 30000)
        assert far.triangles < (1000 if name in FISH else 2500)
        for key, offset in close.offsets.items():
            assert np.allclose(far.offsets[key], offset, atol=1e-6)
        assert np.allclose(close.pose({}).bounds, far.pose({}).bounds, atol=.024)
        for model in (close, far):
            if name in FISH:
                fish(name, model)
            elif name == GULL:
                gull(model)
            else:
                seal(model)
    print(f"SHOAL_OK {len(keys)} models, 2 animated poses per model")


if __name__ == "__main__":
    check()
