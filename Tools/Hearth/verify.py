"""Read back the real WPM3 data in Unity coordinates. Keep source assets read-only."""
from __future__ import annotations

import gzip
from io import BytesIO
import json
from math import isfinite
from pathlib import Path
import struct

PROJECT = Path(__file__).resolve().parents[2]
SOURCES = PROJECT / "ArtSource/Hearth"
RUNTIME = PROJECT / "Assets/Resources/Models/Hearth"
REPORT = PROJECT / ".local/hearth/bounds.json"
VERTEX = struct.Struct("<3f3h4B2e2B")
TOLERANCE = .0001
ACTUATORS = {
    "LampChair": {"Seat"},
    "CabinSettle": {"SeatL", "SeatR"},
    "StraitTable": {"Top"},
    "TidemarkBed": {"Rest"},
    "PortWardrobe": {"DoorL", "DoorR", "Drawer"},
    "SailChest": {"Lid"},
    "ChartEasel": {"HiddenPier"},
    "TideGlobe": {"World"},
    "RegistryShelf": {"DrawerL", "DrawerR", "Ledger"},
    "ReceiptDesk": {"Roller", "Slip", "Drawer"},
    "SeaSupper": {"Serving"},
    "CatchBoard": {"Knife"},
    "PilotStove": {"Flames", "Ladle"},
    "PantryHutch": {"BinL", "BinR"},
    "WatchArmor": {"Helm"},
    "KilnBench": {"Hammer", "Drawer"},
    "LockWindlass": {"Drum", "Pawl"},
    "HarborBell": {"Yoke", "Clapper"},
    "WatchClock": {"Hour", "Minute", "Pendulum"},
    "BeaconLamp": {"Bail", "Flame"},
}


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
        mesh_count += int(count > 0)
        for v in VERTEX.iter_unpack(vertices):
            if not all(isfinite(n) for n in v) or v[9] > 29:
                raise ValueError(f"{name}/{key} has an invalid vertex")
            if not .94 < sum((n / 32767) ** 2 for n in v[3:6]) < 1.06:
                raise ValueError(f"{name}/{key} has a bad normal")
            materials.add(v[9])
            min_ao = min(min_ao, v[12])
            points.append(tuple(a + b for a, b in zip(pos, v[:3])))
        ids = struct.unpack(f"<{indices}I", stream.read(indices * 4))
        if max(ids, default=-1) >= count:
            raise ValueError(f"{name}/{key} uses an invalid vertex")
        triangles += indices // 3
    if stream.read() or not points or min_ao >= 255 or len(materials) < 2:
        raise ValueError(f"{name} has incomplete surface data")
    if set(nodes) != {"", "Frame"} | ACTUATORS[name]:
        raise ValueError(f"{name} lost an interaction pivot")
    low, high = [tuple(f(v) for v in zip(*points)) for f in (min, max)]
    if max(abs(low[1]), abs(high[0] + low[0]), abs(high[2] + low[2])) > TOLERANCE:
        raise ValueError(f"{name} does not sit at the origin")
    size = [round(b - a, 4) for a, b in zip(low, high)]
    if any(x <= .02 or x >= 3 for x in size):
        raise ValueError(f"{name} has an unexpected scale")
    location = {key: [round(i, 4) for i in pos] for key, pos in nodes.items() if key and key != "Frame"}
    print(f"HEARTH {name} {size} tri={triangles} meshes={mesh_count} {location}")
    return dict(size=size, pivots=location, triangles=triangles, renderers=mesh_count, bytes=asset.stat().st_size)


def main():
    for folder, extension in ((SOURCES, "blend"), (RUNTIME, "wpm")):
        if {p.stem for p in folder.glob(f"*.{extension}")} != set(ACTUATORS):
            raise ValueError(f"Missing or unexpected model in {folder.name}")
    report = {name: _check_asset(name) for name in ACTUATORS}
    REPORT.parent.mkdir(exist_ok=True, parents=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("HEARTH_OK", len(report), {k: sum(row[k] for row in report.values())
          for k in ("triangles", "renderers", "bytes")})


if __name__ == "__main__":
    main()
