"""Read back the real WPM3 data in Unity coordinates. Keep source assets read-only."""
from __future__ import annotations

import gzip
from io import BytesIO
import json
from math import cos, isfinite, radians, sin
from pathlib import Path
import struct

PROJECT = Path(__file__).resolve().parents[2]
SOURCES = PROJECT / "ArtSource/Joinery"
RUNTIME = PROJECT / "Assets/Resources/Models/Joinery"
REPORT = PROJECT / ".local/joinery/bounds.json"
VERTEX = struct.Struct("<3f3h4B2e2B")
TOLERANCE = .0001
ACTUATORS = {
    "GateArch": {"DoorL", "DoorR", "Clearance"},
    "CoastShutter": {"ShutterL", "ShutterR"},
    "TideGlass": set(),
    "HallCorona": {"Flames"},
    "GreatHearth": {"Flames"},
    "HouseColors": {"FlagL", "FlagR"},
    "TideDial": {"Needle"},
    "LockTrain": {"Gear", "Pinion", "Pulley"},
    "KeepSignal": {"Flame", "Shade"},
}
FIT = {
    "GateArch": (4, 3),
    "CoastShutter": (1.66, 1.86),
    "TideGlass": (1.74, 3.1),
    "HallCorona": (3.2, 0, 3.2),
    "GreatHearth": (3.4, 3, 1.1),
}


def _swing(kind, angle, pivots, bodies, half_width):
    """Sample both leaves about their actual baked Y pivots at one degree intervals."""
    for suffix, sign in (("L", 1), ("R", -1)):
        key = kind + suffix
        cx, _, cz = pivots[key]
        coords = [(x - cx, z - cz) for x, y, z in bodies[key]]
        near = 100
        far = 0
        depth = 0
        for i in range(angle + 1):
            c, s = cos(radians(i)), sign * sin(radians(i))
            positions = [sign * (cx + c * x + s * z) for x, z in coords]
            near = min(near, min(positions))
            far = max(far, max(positions))
            depth = max(depth, max(cz - s * x + c * z for x, z in coords))
        print(f"SWEEP {key} {angle}° half-gap={near:.5f}, "
              f"maxX={far:.4f}, maxZ={depth:.4f}, openX={min(positions):.4f}")
        if near < -TOLERANCE or min(positions) < half_width - TOLERANCE:
            raise ValueError(f"The sweep of {key} intrudes into the opening")


def _text(stream: BytesIO) -> str:
    length, = struct.unpack("<H", stream.read(2))
    return stream.read(length).decode()


def _check_asset(name: str) -> dict[str, object]:
    source, asset = SOURCES / f"{name}.blend", RUNTIME / f"{name}.wpm"
    if not source.stat().st_size or not asset.stat().st_size:
        raise ValueError(f"{name} is empty")
    stream = BytesIO(gzip.decompress(asset.read_bytes()))
    if stream.read(4) != b"WPM3":
        raise ValueError(f"{name} has the wrong version")
    groups, = struct.unpack("<I", stream.read(4))
    nodes = {}
    points = []
    bodies = {}
    triangles = 0
    materials = set()
    min_ao = 255
    mesh_count = 0
    for _ in range(groups):
        key, parent = _text(stream), _text(stream)
        x, y, z, count, indices = struct.unpack("<3f2I", stream.read(20))
        if key in nodes or (key and parent not in nodes) or indices % 3:
            raise ValueError(f"{name}/{key} has an invalid pivot or triangle table")
        base = nodes[parent] if key else (0, 0, 0)
        pos = tuple(a + b for a, b in zip(base, (x, y, z)))
        if not all(isfinite(n) for n in pos):
            raise ValueError(f"{name}/{key} has non-finite joint coordinates")
        nodes[key] = pos
        vertices = stream.read(VERTEX.size * count)
        if count:
            bodies[key] = []
        elif key not in {"", "Clearance"}:
            raise ValueError(f"{name}/{key} is missing its mesh")
        mesh_count += int(count > 0)
        for v in VERTEX.iter_unpack(vertices):
            if not all(isfinite(n) for n in v) or v[9] > 29:
                raise ValueError(f"{name}/{key} has an invalid vertex")
            if not .94 < sum((n / 32767) ** 2 for n in v[3:6]) < 1.06:
                raise ValueError(f"{name}/{key} has a bad normal")
            materials.add(v[9])
            min_ao = min(min_ao, v[12])
            points.append(tuple(a + b for a, b in zip(pos, v[:3])))
            bodies[key].append(points[-1])
        ids = struct.unpack(f"<{indices}I", stream.read(indices * 4))
        if max(ids, default=-1) >= count:
            raise ValueError(f"{name}/{key} uses an invalid vertex")
        triangles += indices // 3
    if stream.read() or not points or min_ao >= 255 or len(materials) < 2:
        raise ValueError(f"{name} has incomplete surface data")
    if set(nodes) != {"", "Frame"} | ACTUATORS[name]:
        raise ValueError(f"{name} lost an interaction pivot")
    low, high = [tuple(f(v) for v in zip(*points)) for f in (min, max)]
    contact = high[1] if name == "HallCorona" else low[1]
    if max(abs(contact), abs(high[0] + low[0]), abs(high[2] + low[2])) > TOLERANCE:
        raise ValueError(f"{name} does not sit at the origin")
    size = [round(b - a, 4) for a, b in zip(low, high)]
    if any(x <= .02 or x > 4.001 for x in size):
        raise ValueError(f"{name} has an unexpected scale")
    for actual, wanted in zip(size, FIT.get(name, ())):
        if wanted and abs(actual - wanted) > TOLERANCE:
            raise ValueError(f"{name} size {size} does not satisfy {FIT[name]}")
    if name == "GateArch":
        if any(abs(x) < 1.07 - TOLERANCE and y < 2.10 for x, y, z in bodies["Frame"]):
            raise ValueError("Stone relief encroaches on the unobstructed arch")
        _swing("Door", 102, nodes, bodies, 1.07)
    if name == "CoastShutter":
        _swing("Shutter", 155, nodes, bodies, .6245)
    if name == "TideGlass" and not {12, 13} <= materials:
        raise ValueError("Coloured glass or the luminous inserts are missing")
    location = {key: [round(i, 4) for i in pos] for key, pos in nodes.items() if key and key != "Frame"}
    print(f"JOINERY {name} {size} tri={triangles} meshes={mesh_count} {location}")
    return dict(size=size, pivots=location, triangles=triangles, renderers=mesh_count, bytes=asset.stat().st_size)


def main():
    for folder, extension in ((SOURCES, "blend"), (RUNTIME, "wpm")):
        if {p.stem for p in folder.glob(f"*.{extension}")} != set(ACTUATORS):
            raise ValueError(f"Missing or unexpected model in {folder.name}")
    report = {name: _check_asset(name) for name in ACTUATORS}
    REPORT.parent.mkdir(exist_ok=True, parents=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("JOINERY_OK", len(report), {k: sum(row[k] for row in report.values())
          for k in ("triangles", "renderers", "bytes")})


if __name__ == "__main__":
    main()
