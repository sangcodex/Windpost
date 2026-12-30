"""Compare the shipped Unity-space meshes and all Pose.Person pivots with Courier."""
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
from roster import ROSTER, TRAY_LIFT, TRAY_REACH, TRAY_SIZE

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT/"Assets/Resources/Models"
VERT = np.dtype([("point", "<f4", (3,)), ("normal", "<i2", (3,)), ("color", "u1", (4,)),
                 ("grain", "<f2", (2,)), ("bake", "u1", (2,))])


@dataclass
class Model:
    parents: dict[str, str]
    poses: dict[str, np.ndarray]
    geometry: set[str]
    triangles: int
    bounds: np.ndarray


def read_text(stream: BytesIO) -> str:
    count, = unpack("<H", stream.read(2))
    return stream.read(count).decode()


def verify_costume(name: str, key: str, vertices: np.ndarray, pose: np.ndarray) -> None:
    """Check that job-specific details are still on the right moving part after baking."""
    kinds = set(vertices["color"][:, 3])
    if key == "Spine" and name.startswith("Chixi"):
        lights = vertices["point"][vertices["color"][:, 3] == 13]+pose
        assert len(lights) and lights[:, 0].max() < 0 and lights[:, 2].min() > .13
    if key == "Bag" and name.startswith("Ferrant"):
        lantern = vertices["point"][vertices["color"][:, 3] == 13]+pose
        assert len(lantern) and lantern[:, 2].max() < -.3
    if name.startswith("Smith") and key in ("ArmL", "ElbowL"):
        assert {9, 10} <= kinds
    if name.startswith("Scribe") and key in ("CoatL", "CoatR"):
        assert (vertices["point"][:, 1]+pose[1]).min() < .29
    if name.startswith(("Galley", "Runner")):
        # Horizontal arms at -20/-70, wrists rolled outward as in review.tray.
        width, thickness, depth = TRAY_SIZE
        rim = TRAY_REACH-depth/2
        bottom = TRAY_LIFT-thickness/2
        if key in ("HandL", "HandR"):
            assert kinds == {19}
            x, y, z = vertices["point"].T
            height = x if key == "HandR" else -x
            under_board = (.234+z < width/2) & (-y > rim)
            assert abs(height[under_board].max()-bottom) < .005
        if key in ("ElbowL", "ElbowR"):
            _, y, z = vertices["point"].T
            assert not np.any((-y-.168 > rim) & (z-.075 > bottom))
    if name.startswith("Galley") and key == "Bag":
        assert {1, 9} <= kinds


def inspect(path: Path, reference: bool = False) -> Model:
    blob = path.read_bytes()
    stream = BytesIO(decompress(blob))
    assert stream.read(4) == b"WPM3" and VERT.itemsize == 28
    groups, = unpack("<I", stream.read(4))
    assert groups == 21
    parents, world, surface = {}, {}, {}
    total = 0
    for _ in range(groups):
        key, parent = read_text(stream), read_text(stream)
        assert key not in parents and (not parent or parent in parents)
        parents[key] = parent
        x, y, z, n, m = unpack("<3fII", stream.read(20))
        world[key] = np.array([x, y, z])+world.get(parent, 0)
        assert np.isfinite(world[key]).all()
        if not n:
            assert not m and key in ("", "Body")
            continue
        assert n > 2 and m >= 3 and m%3 == 0
        vertices = np.frombuffer(stream.read(n*VERT.itemsize), VERT, n)
        faces = np.frombuffer(stream.read(m*4), "<u4", m).reshape(-1, 3)
        assert faces.max() < n
        assert np.isfinite(vertices["point"]).all() and np.isfinite(vertices["grain"]).all()
        if not reference:
            assert vertices["color"][:, 3].max() <= 29
            normals = np.linalg.norm(vertices["normal"].astype(float)/32767, axis=1)
            assert np.allclose(normals, 1, atol=.0001), (path.stem, key, normals.min())
            a, b, c = vertices["point"][faces].transpose(1, 0, 2)
            area = np.linalg.norm(np.cross(b-a, c-a), axis=1)
            assert area.min() > 1e-12, (path.stem, key, area.min(), np.sum(area <= 1e-12))
            verify_costume(path.stem, key, vertices, world[key])
        surface[key] = vertices["point"]+world[key]
        total += m//3
    assert stream.read() == b"" and len(surface) == 19
    points = np.vstack(list(surface.values()))
    bounds = np.array([points.min(axis=0), points.max(axis=0)])
    assert abs(bounds[0, 1]) < .005 and 1.5 < bounds[1, 1] < 1.72
    print(f"{path.stem} tris={total} size={(bounds[1]-bounds[0]).round(4)} sha256={sha256(blob).hexdigest()}")
    return Model(parents, world, set(surface), total, bounds)


def check() -> None:
    courier = inspect(MODELS/"Characters/Courier.wpm", reference=True)
    keys = {k+suffix for k in ROSTER for suffix in ("", "_Far")}
    assert {p.stem for p in (ROOT/"ArtSource/Harborfolk").glob("*.blend")} == keys
    assert {p.stem for p in (MODELS/"Harborfolk").glob("*.wpm")} == keys
    for name in ROSTER:
        close, far = (inspect(MODELS/"Harborfolk"/f"{name}{suffix}.wpm") for suffix in ("", "_Far"))
        assert courier.parents == close.parents == far.parents
        assert courier.geometry == close.geometry == far.geometry
        for key, pos in courier.poses.items():
            for model in (close, far):
                assert np.allclose(model.poses[key], pos, atol=1e-6), (name, key)
        assert 45000 < close.triangles < 110000 and far.triangles <= 16000
        assert np.allclose(close.bounds, far.bounds, atol=.015)
    for name in ("HandL", "HandR", "Bag", "Blink"):
        print(f"  {name}: {courier.poses[name].round(4)}")
    print(f"HARBORFOLK_OK {len(keys)} models, {len(courier.poses)-1} pivots, {len(courier.geometry)} meshes each")


if __name__ == "__main__":
    check()
