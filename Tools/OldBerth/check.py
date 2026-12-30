"""Read the shipped WPM3 bytes, not the generator's pre-transform geometry."""
from __future__ import annotations

import gzip
from io import BytesIO
import json
from math import hypot, isfinite
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "Joinery"))
from verify import VERTEX, _text

PROJECT = HERE.parents[1]
SOURCES = PROJECT / "ArtSource/OldBerth"
RUNTIME = PROJECT / "Assets/Resources/Models/OldBerth"
REPORT = PROJECT / ".local/oldberth/bounds.json"
SHOPS = {"SailLoft", "PaperWorkshop", "SaltCellar"}
SHOP_MARKERS = {"Threshold", "Bench", "Plaque"}
MARKERS = {
    "SailLoft": SHOP_MARKERS | {"Mending"},
    "PaperWorkshop": SHOP_MARKERS,
    "SaltCellar": SHOP_MARKERS | {"Weighing"},
    "NotchedJamb": {"LastMark", "TallMark"},
    "RationCradle": set(),
    "SeventhRegister": set(),
    "QuayRuin": set(),
    "BerthTally": {"Seventh"},
    "WreckAnchor": {"Ring"},
    "MealCart": set(),
}
MOVING = {
    "MealCart": {"WheelL", "WheelR", "Seventh"},
    "SeventhRegister": {"Slip"},
    "RationCradle": {"Basket"},
    "PaperWorkshop": {"Mobile"},
}


def _overlap(triangle, limits):
    """Clip each triangle against all six half spaces of a walking prism."""
    for axis, (lo, hi) in enumerate(limits):
        if max(v[axis] for v in triangle) < lo or min(v[axis] for v in triangle) > hi:
            return False
    polygon = triangle
    for axis, interval in enumerate(limits):
        for sign, limit in zip((1, -1), interval):
            out = []
            a = polygon[-1]
            for b in polygon:
                u, v = sign * (a[axis] - limit), sign * (b[axis] - limit)
                if (u < 0) != (v < 0):
                    t = u / (u - v)
                    out.append(tuple(x + t * (y - x) for x, y in zip(a, b)))
                if v >= 0:
                    out.append(b)
                a = b
            if not out:
                return False
            polygon = out
    return True


def _check_door(name, coords, indices):
    floor = .08 if name in SHOPS else 0
    start = -.59 if name in SHOPS else -.32
    box = ((-.75, .75), (floor + .0001, floor + 2.16), (start, 1.501))
    for k in range(0, len(indices), 3):
        tri = [coords[i] for i in indices[k:k+3]]
        if _overlap(tri, box):
            raise ValueError(f"{name} blocks the 1.50 by 2.16 m walk through {tri}")


def _asset(name):
    source = SOURCES / f"{name}.blend"
    path = RUNTIME / f"{name}.wpm"
    if not source.stat().st_size or not path.stat().st_size:
        raise ValueError(f"{name} has a missing source or runtime model")
    data = BytesIO(gzip.decompress(path.read_bytes()))
    if data.read(4) != b"WPM3":
        raise ValueError(f"{name} is not a WPM3")
    count, = struct.unpack("<I", data.read(4))
    nodes = {}
    materials = set()
    meshes = set()
    pts = []
    tris, occlusion = 0, 255
    for _ in range(count):
        key, parent = _text(data), _text(data)
        x, y, z, n, k = struct.unpack("<3fII", data.read(20))
        if key in nodes or (key and parent not in nodes) or k % 3:
            raise ValueError(f"{name}/{key} has an invalid hierarchy or triangle count")
        base = nodes[parent] if key else (0, 0, 0)
        pos = tuple(a + b for a, b in zip((x, y, z), base))
        if not all(isfinite(v) for v in pos):
            raise ValueError(f"{name}/{key} has a nonfinite pivot")
        nodes[key] = pos
        points = []
        for v in VERTEX.iter_unpack(data.read(n * VERTEX.size)):
            if not all(isfinite(i) for i in v) or not 1 <= v[9] <= 29:
                raise ValueError(f"{name}/{key} has an invalid vertex or unknown finish {v}")
            if not .94 < sum((a / 32767) ** 2 for a in v[3:6]) < 1.06:
                raise ValueError(f"{name}/{key} has a bad normal")
            occlusion = min(v[12], occlusion)
            materials.add(v[9])
            points.append(tuple(a + b for a, b in zip(v[:3], pos)))
        indices = struct.unpack(f"<{k}I", data.read(4 * k))
        if max(indices, default=-1) >= n or bool(n) != bool(k):
            raise ValueError(f"{name}/{key} has invalid faces")
        if not points:
            continue
        if name in SHOPS or name == "NotchedJamb":
            _check_door(name, points, indices)
        if key in ("WheelL", "WheelR"):
            radius = max(hypot(p[1] - pos[1], p[2] - pos[2]) for p in points)
            if abs(radius - pos[1]) > .0001 or abs(radius - .394) > .0001:
                raise ValueError("Wheel does not rotate on the ground plane")
        tris += k // 3
        meshes.add(key)
        pts.extend(points)
    if data.read() or not pts or len(materials) < 2 or occlusion == 255:
        raise ValueError(f"{name} is missing surface data")
    if meshes != {"Frame"} | MOVING.get(name, set()) or set(nodes) != meshes | MARKERS[name] | {""}:
        raise ValueError(f"{name} has unexpected parts {meshes} or markers {nodes}")
    low, high = [tuple(f(axis) for axis in zip(*pts)) for f in (min, max)]
    if max(abs(low[1]), abs(high[0] + low[0]), abs(high[2] + low[2])) > .0001:
        raise ValueError(f"{name} needs bottom centering")
    if name in SHOPS:
        if abs(nodes["Threshold"][1] - .08) > .0001 or nodes["Threshold"][2] < 1.1:
            raise ValueError(f"{name} has a misplaced door threshold")
        if abs(nodes["Bench"][1] - .811) > .0001 or nodes["Bench"][2] > -.9:
            raise ValueError(f"{name} has a misplaced work surface")
        if abs(nodes["Plaque"][1] - 1.412) > .0001:
            raise ValueError(f"{name} has a misplaced plaque")
    size = [round(y - x, 4) for x, y in zip(low, high)]
    if name in SHOPS and size != [4, 3, 3]:
        raise ValueError(f"{name} does not fit the building module")
    pivots = {k: [round(v, 4) for v in xyz] for k, xyz in nodes.items() if k and k != "Frame"}
    print(f"BERTH {name} size={size} triangles={tris} meshes={len(meshes)} {pivots}")
    return dict(size=size, pivots=pivots, triangles=tris, meshes=len(meshes), bytes=path.stat().st_size)


def main():
    for folder, suffix in ((SOURCES, "blend"), (RUNTIME, "wpm")):
        if {p.stem for p in folder.glob(f"*.{suffix}")} != set(MARKERS):
            raise ValueError(f"Unexpected files or missing assets in {folder}")
    report = {name: _asset(name) for name in MARKERS}
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("OLD_BERTH_OK", len(report), {k: sum(row[k] for row in report.values())
          for k in ("triangles", "meshes", "bytes")})


if __name__ == "__main__":
    main()
