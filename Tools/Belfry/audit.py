"""Read the actual Unity-space WPM3 assemblies, then test their working volumes."""
from __future__ import annotations

from dataclasses import dataclass
import gzip
from io import BytesIO
import json
from math import cos, hypot, isfinite, radians, sin
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "OldBerth"))
from check import _overlap
from verify import VERTEX, _text

ROOT = HERE.parents[1]
ART = ROOT / "ArtSource/Belfry"
ASSETS = ROOT / "Assets/Resources/Models/Belfry"
REPORT = ROOT / ".local/belfry/bounds.json"
PARTS = {
    "Seamap": {"Seventh", "Needle"},
    "CellGate": {"Gate", "Upper"},
    "CrownBell": {"Yoke", "Clapper"},
    "TideClock": {"Minute", "Hour", "Tide"},
    "RepairShaft": {"Platform", "Weight", "Drum", "Pinion", "Brake", "Ropes", "ReturnRope"},
    "HouseCrest": {"Hook"},
    "SeventhLight": {"Flame"},
}


def _bounds(points):
    return [(min(axis), max(axis)) for axis in zip(*points)]


def _check(ok, message):
    if not ok:
        raise ValueError(message)


def _equal(actual, expected, note):
    _check(abs(actual - expected) < .0001, f"{note} expected {expected}, got {actual}")


@dataclass
class Part:
    origin: tuple
    points: list
    faces: tuple

    @property
    def box(self):
        return _bounds(self.points)

    def keep_free(self, limits, label):
        for k in range(0, len(self.faces), 3):
            tri = [self.points[i] for i in self.faces[k:k + 3]]
            if _overlap(tri, limits):
                raise ValueError(f"{label} intrudes on {limits} at {tri}")


def _read(name):
    path = ASSETS / f"{name}.wpm"
    _check((ART / f"{name}.blend").stat().st_size and path.stat().st_size, f"Missing {name}")
    stream = BytesIO(gzip.decompress(path.read_bytes()))
    _check(stream.read(4) == b"WPM3", f"{name} format")
    count, = struct.unpack("<I", stream.read(4))
    pieces = {}
    materials = set()
    min_ao = 255
    for _ in range(count):
        key, parent = _text(stream), _text(stream)
        owner = "" if key in ("Frame", "") else "Yoke" if key == "Clapper" else "Frame"
        _check(parent == owner and key not in pieces, f"{name}/{key} unexpected parent {parent}")
        x, y, z, n, k = struct.unpack("<3fII", stream.read(20))
        base = pieces[parent].origin if key else (0, 0, 0)
        origin = tuple(a + b for a, b in zip(base, (x, y, z)))
        _check(all(isfinite(a) for a in origin), f"{key} invalid joint")
        points = []
        for v in VERTEX.iter_unpack(stream.read(n * VERTEX.size)):
            _check(all(isfinite(a) for a in v), f"{key} nonfinite vertex")
            _check(.94 < sum((a / 32767) ** 2 for a in v[3:6]) < 1.06, f"{key} invalid normal")
            _check(1 <= v[9] <= 29, f"{key} unknown material")
            materials.add(v[9])
            min_ao = min(min_ao, v[12])
            points.append(tuple(a + b for a, b in zip(origin, v[:3])))
        indices = struct.unpack(f"<{k}I", stream.read(k * 4))
        _check(max(indices, default=-1) < n and k % 3 == 0, f"{key} invalid indices")
        _check(bool(n) == bool(k) == (key not in ("", "Hook")), f"{key} invalid surfaces")
        pieces[key] = Part(origin, points, indices)
    _check(not stream.read() and set(pieces) == PARTS[name] | {"", "Frame"}, f"{name} bad parts")
    _check(min_ao < 255 and len(materials) > 1, f"{name} no surface detail")
    return pieces


def _portcullis(parts):
    # The lower grille runs in front of the upper one, each in its own slot.
    frame = parts["Frame"]
    frame.keep_free(((-1.02, 1.02), (.001, 2.24), (-.45, .45)), "Gate threshold")
    lower, upper = (parts[k].box for k in ("Gate", "Upper"))
    _check(upper[2][1] < lower[2][0], "Grilles overlap in depth")
    for name, box, travel in (("Gate", lower, 2.41), ("Upper", upper, 1.2)):
        bottom, top = box[1]
        _check(bottom + travel > 2.41 and top + travel < 3.744, f"{name} travel")
        # Medallions exceed the side trim but stay inside the central slot.
        frame.keep_free(((-1.168, 1.168), (bottom, top + travel), (-.171, .171)), name)
        frame.keep_free(((-.4, .4), (bottom, top + travel), box[2]), name)
    print("PORTCULLIS clear=2.04x2.24  raised top=3.703")


def _hoist(parts):
    frame = parts["Frame"]
    deck = parts["Platform"]
    width, vertical, depth = deck.box
    _equal(width[1] - width[0], 1.98, "Deck width")
    _equal(depth[1] - depth[0], 1.86, "Deck depth")
    _equal(deck.origin[1], .152, "Deck pivot")
    _check(vertical[0] >= 0, "Deck fouls lower slab")
    # Continuous sweeps of the boarding lane, tray, counterweight and both falls.
    frame.keep_free(((-.75, .75), (-3.826, 2.15), (-.535, 1.04)), "Boarding lane")
    deck.keep_free(((-.75, .75), (.174, 2.15), (-.535, 1.04)), "Deck rail")
    frame.keep_free((width, (vertical[0] - 4, vertical[1]), depth), "Platform travel")
    for name, dy in (("Weight", 4), ("Ropes", -4), ("ReturnRope", 0)):
        x, (lo, hi), z = parts[name].box
        frame.keep_free((x, (lo + min(0, dy), hi + max(0, dy)), z), name)
    for name, length in (("Ropes", 2.316), ("ReturnRope", 5.4)):
        part = parts[name]
        _equal(part.box[1][1], part.origin[1], name + " fixed end")
        _equal(part.origin[1] - part.box[1][0], length, name + " rest length")
    print("SHAFT clear=1.5x1.976  stroke=4.0")


def _swing(parts):
    # Rotate the tongue relative to the yoke before applying the swing to both.
    bell = parts["Yoke"]
    tongue = parts["Clapper"]
    py = bell.origin[1]
    ty = tongue.origin[1]
    bell_points = {(y - py, z) for _, y, z in bell.points}
    tongue_points = {(y - ty, z) for _, y, z in tongue.points}
    bottom, front = 0, 0
    for pitch in range(-13, 14):
        c, s = cos(radians(pitch)), sin(radians(pitch))
        points = list(bell_points)
        for angle in range(-17, 18):
            a, b = cos(radians(angle)), sin(radians(angle))
            points.extend((ty - py + a * y - b * z, a * z + b * y) for y, z in tongue_points)
        bottom = min(bottom, min(py + c * y - s * z for y, z in points))
        front = max(front, max(abs(c * z + s * y) for y, z in points))
    _check(bottom > -2.32 and front < 1.31, "Insufficient swing clearance")
    print(f"BELL swing bottom={bottom:.5f} half-depth={front:.5f}")


def _clock(parts):
    for name, reach in (("Hour", .762), ("Minute", 1.037), ("Tide", .268)):
        node = parts[name]
        x, y, _ = node.origin
        _equal(x, 0, name + " axis")
        _equal(y, .855 if name == "Tide" else 1.37, name + " axis")
        _check(max(hypot(a - x, b - y) for a, b, z in node.points) < reach, name + " length")
    _check(parts["Tide"].box[2][1] < parts["Hour"].box[2][0] and
           parts["Hour"].box[2][1] < parts["Minute"].box[2][0], "Hands share a plane")
    print("CLOCK three nonintersecting sweep planes")


def _chart(parts):
    top = sum(abs(y - .85) < .0001 for x, y, z in parts["Frame"].points)
    _check(top > 30, "Missing chart surface")
    lo, hi = parts["Seventh"].box[1]
    _check(lo > .6555 and hi < .8515 and hi + .195 > 1.036, "Hidden pin travel")
    x, _, z = parts["Needle"].origin
    reach = max(hypot(a - x, c - z) for a, b, c in parts["Needle"].points)
    _check(reach < .24, "Compass rim")
    print(f"CHART closed top={hi:.5f} open top={hi + .195:.5f} needle radius={reach:.4f}")


CASES = {
    "Seamap": (_chart, 2.72, None, 1.58),
    "CellGate": (_portcullis, 3.6, 3, None),
    "TideClock": (_clock, 2.74, 2.74, None),
    "CrownBell": (_swing, 1.9, 2.314, 1.9),
    "RepairShaft": (_hoist, None, None, 1.86),
    "HouseCrest": (None, 1.1, None, None),
    "SeventhLight": (None, None, None, None),
}


def _inspect(name):
    parts = _read(name)
    limits = _bounds([p for part in parts.values() for p in part.points])
    test, *specs = CASES[name]
    size = [round(hi - lo, 4) for lo, hi in limits]
    for actual, target in zip(size, specs):
        if target is not None:
            _equal(actual, target, name + " size")
    if name != "RepairShaft":
        _equal(limits[1][1 if name == "CrownBell" else 0], 0, name + " mounting plane")
    if test:
        test(parts)
    tris = sum(len(p.faces) // 3 for p in parts.values())
    meshes = sum(bool(p.points) for p in parts.values())
    nodes = {k: dict(pivot=[round(v, 4) for v in p.origin],
                     box=[[round(v, 5) for v in pair] for pair in p.box])
             for k, p in parts.items() if k}
    print(f"BELFRY {name} size={size} triangles={tris} meshes={meshes}")
    return dict(size=size, triangles=tris, meshes=meshes, nodes=nodes,
                bytes=(ASSETS / f"{name}.wpm").stat().st_size)


def main():
    for folder, suffix in ((ART, "blend"), (ASSETS, "wpm")):
        _check({p.stem for p in folder.glob(f"*.{suffix}")} == set(PARTS), f"Check {folder}")
    report = {name: _inspect(name) for name in PARTS}
    REPORT.parent.mkdir(exist_ok=True, parents=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    totals = {key: sum(m[key] for m in report.values()) for key in ("triangles", "meshes", "bytes")}
    print("BELFRY_OK", len(report), totals)


if __name__ == "__main__":
    main()
