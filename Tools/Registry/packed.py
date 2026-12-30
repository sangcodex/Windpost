"""Reopen the authored WPM3 payloads. Keep their quantized vertices in place."""

from __future__ import annotations

import gzip
import io
import sys
from dataclasses import dataclass
from pathlib import Path
from struct import unpack

import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "Joinery")]
import bake
from verify import _text

MODELS = HERE.parents[1] / "Assets/Resources/Models/Registry"


@dataclass
class Section:
    owner: str
    pos: np.ndarray
    vertices: np.ndarray
    faces: np.ndarray

    @property
    def xyz(self):
        return self.vertices["pos"] + self.pos

    @property
    def group(self):
        return self.vertices, self.faces

    def tree(self, pose: Matrix | None = None) -> BVHTree:
        return BVHTree.FromPolygons(self.points(pose).tolist(), self.faces.tolist(), all_triangles=True)

    def points(self, pose: Matrix | None = None):
        if pose is None:
            return self.xyz
        return self.xyz @ np.array(pose.to_3x3()).T + np.asarray(pose.translation)


def read(path: Path) -> tuple[bytearray, dict[str, Section]]:
    binary = bytearray(gzip.decompress(path.read_bytes()))
    buf = io.BytesIO(binary)
    magic, count = unpack("<4sI", buf.read(8))
    if magic != b"WPM3":
        raise ValueError(f"Unsupported format at {path}")
    joints = {}
    for _ in range(count):
        key, owner = _text(buf), _text(buf)
        x, y, z, n, m = unpack("<3fII", buf.read(20))
        origin = np.array([x, y, z], dtype=np.float32)
        if key:
            origin += joints[owner].pos
        vertices = np.frombuffer(binary, bake.VERT, count=n, offset=buf.tell())
        buf.seek(vertices.nbytes, 1)
        faces = np.frombuffer(binary, "<u4", count=m, offset=buf.tell()).reshape((-1, 3))
        buf.seek(faces.nbytes, 1)
        if key in joints or bool(n) != bool(m):
            raise ValueError(f"Unexpected node {path}/{key}")
        joints[key] = Section(owner, origin, vertices, faces)
    if buf.tell() != len(binary):
        raise ValueError(f"Trailing bytes at {path}")
    return binary, joints


def independent_ao(path: Path) -> None:
    """Avoid false shadows from hidden badges and closed drawers."""
    binary, joints = read(path)
    pivots = {k: v.pos for k, v in joints.items()}
    if path.stem == "BerthSign":
        board = joints["Frame"]
        bake.occlusion({"Frame": board.group}, pivots, 10)
        for i in range(1, 7):
            key = f"Badge{i}"
            frame = (board.vertices.copy(), board.faces)
            bake.occlusion({"Frame": frame, key: joints[key].group}, pivots, 10)
    else:
        for name, part in joints.items():
            if len(part.vertices):
                bake.occlusion({name: part.group}, pivots, 10)
    blob = gzip.compress(binary, compresslevel=4, mtime=0)
    if blob != path.read_bytes():
        temp = path.with_suffix(".wpm~")
        temp.write_bytes(blob)
        temp.replace(path)
    print("Independent group shadows checked for", path.name)


if __name__ == "__main__":
    independent_ao(MODELS / "BerthSign.wpm")
    independent_ao(MODELS / "HarbourRegister.wpm")
