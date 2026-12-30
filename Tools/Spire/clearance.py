"""Inspect the actual WPM3 triangles, moving parts and usable stair profile."""
from __future__ import annotations

import json
from math import atan, cos, degrees, pi, radians, sin, tau
from pathlib import Path
import sys

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / folder) for folder in ("Nightward", "Chambers")]
from audit import _surface, _sizes
from verify_set import MODELS, _check, _read, _spin

ROOT = HERE.parents[1]
OUT = ROOT / ".local/spire/bounds.json"
PARTS = {
    "BellStair": (set(), {"First", "Last"}),
    "WatchGlass": ({"Yaw", "Pitch"}, {"Eye", "Objective", "HandleR", "HandleL"}),
    "PealDrive": ({"Pinion", "Drum"}, {"Grip", "Lead", "Tail"}),
}
OWNERS = {"Frame": "", "Pitch": "Yaw", "Grip": "Pinion", "Eye": "Pitch", "Objective": "Pitch",
          "HandleL": "Pitch", "HandleR": "Pitch"}
UP = Vector((0, 1, 0))
HUNTERS = ("Aegis", "Reef", "Solstice", "Kestrel", "Rivet")


def _asset(name, parts):
    path = MODELS / f"Spire/{name}.wpm"
    src = ROOT / f"ArtSource/Spire/{name}.blend"
    _check(src.stat().st_size > 0 and path.stat().st_size > 0, name)
    meshes, markers = PARTS[name]
    solids = {k for k, p in parts.items() if len(p.xyz)}
    _check(solids == meshes | {"Frame"} and solids | markers | {""} == set(parts), f"Nodes of {name}")
    _check(all(v.owner == OWNERS.get(k, "Frame") for k, v in parts.items() if k), f"Owners of {name}")
    points = np.vstack([p.xyz for p in parts.values()])
    lo, hi = points.min(axis=0), points.max(axis=0)
    _check(abs(lo[1]) < .0001, f"Below or off ground {name}")
    pivots = {k: _sizes(v.pos) for k, v in parts.items() if k and k != "Frame"}
    size = _sizes(hi - lo)
    tris = sum(len(x.faces) for x in parts.values())
    print(f"SPIRE {name} size={size} faces={tris} pivots={pivots}", flush=True)
    return dict(size=size, minimum=_sizes(lo), maximum=_sizes(hi), pivots=pivots,
                surfaces=_surface(path, parts), triangles=tris, bytes=path.stat().st_size)


def _telescope(p):
    pitch, yaw = p["Pitch"], p["Yaw"]
    fixed, cradle = p["Frame"].tree(), yaw.tree()
    lowest, highest, radius = 10., 0., 0.
    base = p["Frame"].xyz
    cut = .615
    # Clip the slanted legs above the lowest possible tube height. A face using a
    # vertex at floor level must not extend the footprint of the upper bearing.
    stand = base[p["Frame"].faces]
    edges = []
    for j in range(3):
        a, b = stand[:, j], stand[:, (j + 1) % 3]
        hit = (a[:, 1] < cut) != (b[:, 1] < cut)
        start, end = a[hit], b[hit]
        fraction = (cut - start[:, 1]) / (end[:, 1] - start[:, 1])
        edges.append(start + (end - start) * fraction[:, None])
    crown = np.vstack([base[base[:, 1] >= cut], *edges])
    reach = np.linalg.norm(crown[:, [0, 2]], axis=1).max()
    for i in range(-36, 37):
        turn = _spin(pitch.pos, "X", radians(i))
        tube = pitch.tree(turn)
        _check(not tube.overlap(cradle), f"Tube meets yoke at {i}")
        points = pitch.xyz @ np.array(turn.to_3x3()).T + np.array(turn.translation)
        radius = max(radius, np.linalg.norm(points[:, [0, 2]], axis=1).max())
        low = points[pitch.faces]
        low = low[low[:, :, 1].min(1) < .817]
        if len(low):
            # Even the nearest point of each triangle's projected box clears the fixed base.
            box = low[:, :, [0, 2]]
            delta = np.maximum(np.maximum(box.min(1), -box.max(1)), 0.)
            closest = np.linalg.norm(delta, axis=1).min()
            _check(closest > reach and low[:, :, 1].min() > cut, f"Yaw envelope {i}")
        lowest = min(lowest, points[:, 1].min())
        highest = max(highest, points[:, 1].max())
        _check(not tube.overlap(fixed), f"Tripod clips scope at {i}")
    for i in range(360):
        swing = _spin(yaw.pos, "Y", radians(i))
        _check(not yaw.tree(swing).overlap(fixed), f"Yoke meets stand at {i}")
    # Capsule of revolution clears the stationary legs below Y .817.
    print(f"SCOPE Tilt=-36..36 travel Y={lowest:.5f}..{highest:.5f} radius={radius:.5f}", flush=True)


def _drive(p):
    frame, pinion, drum = p["Frame"].tree(), p["Pinion"], p["Drum"]
    for i in range(720):
        ring = drum.tree(_spin(drum.pos, "Z", radians(-i * .5)))
        crank = pinion.tree(_spin(pinion.pos, "Z", radians(i)))
        _check(not ring.overlap(frame), f"Spool obstruction at {i}")
        _check(not crank.overlap(frame), f"Crank obstruction at {i}")
        _check(not ring.overlap(crank), f"Drive interference at {i}")
    print("PEALS input=720 output=-360", flush=True)


def _cylinder(center, low, high, radius):
    # Circumscribe each section with 20 sides to include the brim between samples.
    n = 20
    corners = [Vector((cos(tau * j / n), 0, sin(tau * j / n))) * radius / cos(pi / n) for j in range(n)]
    vertices = [center + UP * y + c for y in (low, high) for c in corners]
    faces = [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]
    faces.extend([tuple(range(n)), tuple(range(n, 2 * n))])
    return BVHTree.FromPolygons(vertices, faces)


def _gear():
    radius, height, bottom = 0., 0., 10.
    for name in HUNTERS:
        for suffix in ("", "_Far"):
            p = _read(MODELS / f"Hunters/{name}{suffix}.wpm")
            head = p["Head"].xyz
            height = max(height, head[:, 1].max())
            radius = max(radius, np.linalg.norm(head[:, [0, 2]], axis=1).max())
            bottom = min(bottom, head[:, 1].min())
    print(f"HATS max.r={radius:.5f} Y={bottom:.5f}..{height:.5f}", flush=True)
    return bottom - .113, height + .205, radius + .022


def _point(t, r):
    a = pi * (1 + t / 14)
    return Vector((r * sin(a), 7.7 * t / 42, r * cos(a)))


def _routes():
    # Include both sides of the recommended centre line.
    for radius in (1.024, 1.102, 1.14):
        yield f"spiral/{radius}", [_point(t / 6, radius) for t in range(253)]
    for t in (0, 42):
        yield f"walk/{t}", [_point(t, 1.18) + Vector((.025 * j, 0, 0)) for j in range(97)]
    # Reproduce HuntDaywatch's original west window line. Points are relative to the staircase.
    route = [Vector((1, 0, -11.27)).lerp(Vector((1, 0, .51)), t / 262) for t in range(263)]
    stop = Vector((1.371, 0, 2.37))
    route += [route[-1].lerp(stop, t / 42) for t in range(1, 43)]
    route += [stop.lerp(Vector((1, 0, -11.27)), t / 304) for t in range(1, 305)]
    yield "Daywatch", route


def _stonework():
    # Proposed square rock lining around the ceiling cutout. The open east wall
    # has its upper walk at +Z. Below the opening the west gallery remains open.
    vertices, faces = [], []
    def wall(a, b):
        n = len(vertices)
        vertices.extend([(i, j, k) for i in (a[0], b[0]) for j in (a[1], b[1]) for k in (a[2], b[2])])
        for face in ((0, 1, 3, 2), (4, 5, 7, 6), (0, 4, 5, 1), (2, 6, 7, 3), (0, 2, 6, 4), (1, 3, 7, 5)):
            faces.append(tuple(i + n for i in face))
    wall((-2.08, 0, -1.84), (-1.84, 9.94, 1.84))
    wall((-2.08, 4.504, -2.08), (2.08, 9.94, -1.84))
    wall((-2.08, 4.504, 1.84), (2.08, 9.94, 2.08))
    wall((1.84, 4.504, -1.84), (2.08, 9.94, .45))
    wall((1.84, 4.504, .45), (2.08, 7.65, 1.84))
    wall((0, 7.444, .53), (3.2, 7.7, 1.76))
    wall((-2.08, 9.94, -2.08), (2.08, 10.16, 2.08))
    return BVHTree.FromPolygons(vertices, faces)


def _walk(tree, hats):
    offsets = [Vector((0, 0, 0))] + [Vector((cos(i * pi / 6), 0, sin(i * pi / 6))) * hats[-1]
                                    for i in range(12)]
    shaft = _stonework()
    for route, points in _routes():
        space = 20.
        for p in points:
            head = _cylinder(p, *hats)
            _check(not tree.overlap(head), f"{route} headroom at {p}")
            _check(not shaft.overlap(head), f"{route} rock wall at {p}")
            _check(not shaft.overlap(_cylinder(p, .248, 1.525, .248)), f"{route} shaft at {p}")
            _check(not tree.overlap(_cylinder(p, .367, 1.525, .248)), f"{route} body at {p}")
            for offset in offsets:
                _, _, _, length = tree.ray_cast(p + offset + UP * 1.938, UP, 11.0)
                if length is not None:
                    space = min(space, length + 1.938)
        print(f"STEPS {route} samples={len(points)} clear={space:.5f} (20 is open sky)", flush=True)


def _pose(glass):
    pitch = _spin(glass["Pitch"].pos, "X", radians(-14))
    tube = glass["Pitch"].tree(pitch)
    root = Matrix.Translation((0, 0, -.961))
    worst = 0.
    for name in HUNTERS:
        model = _read(MODELS / f"Hunters/{name}.wpm")
        head = model["Head"]
        _check(not tube.overlap(head.tree(root @ _spin(head.pos, "X", radians(-5)))), f"{name} visor")
        for key, sign in (("R", 1), ("L", -1)):
            arm, elbow, hand = (model[part + key] for part in ("Arm", "Elbow", "Hand"))
            a = root @ _spin(arm.pos, "X", radians(-83))
            b = a @ _spin(elbow.pos, "X", radians(-38))
            wrist = b @ _spin(hand.pos, "X", radians(31))
            palm = wrist @ (hand.pos + Vector((sign * .014, -.075, .02)))
            handle = pitch @ glass["Handle" + key].pos
            worst = max(worst, (palm - handle).length)
            _check(not tube.overlap(arm.tree(a)) and not tube.overlap(elbow.tree(b)), f"{name} {key} arm")
            _check(tube.overlap(hand.tree(wrist)), f"{name} {key} hand missed grip")
    _check(worst < .001, "Sighting handle alignment")
    print(f"POSE max hand error={worst:.7f}", flush=True)


def _scarf(tree):
    scarf = _read(MODELS / "Hunters/Aegis.wpm")["Scarf"]
    for d in (1, -1):
        for angle in (0, 16):
            contacts = 0
            for j in range(127):
                yaw = pi * (1 + j / 42 + d * .5)
                stance = Matrix.Translation(_point(j / 3, 1.102)) @ Matrix.Rotation(yaw, 4, "Y")
                cloth = scarf.tree(stance @ _spin(scarf.pos, "X", radians(angle)))
                contacts += bool(tree.overlap(cloth))
            if angle:
                _check(contacts == 0, "Scarf intersects rail in forward stride")
            print(f"CLOTH direction={d} pitch={angle} contacts={contacts}/127", flush=True)


def _stair(p):
    frame = p["Frame"]
    tree = frame.tree()
    radius = np.linalg.norm(frame.xyz[:, [0, 2]], axis=1).max()
    _check(radius < 1.79, "Rail outside shaft")
    peak = 0.
    for j in range(42):
        y = (j + 1) * 7.7 / 42
        for r in (.822, 1.025, 1.117, 1.274, 1.44):
            q = _point(j + .5, r) + UP * .162
            hit, normal, k, _ = tree.ray_cast(q, -UP, .18)
            _check(hit is not None and normal.y > .999, f"Missing tread {j} r={r}")
            peak = max(peak, abs(hit.y - y))
    _check(peak < .00001, f"Surveyed stair height error {peak}")
    for key, t in (("First", 0), ("Last", 42)):
        _check((p[key].pos - _point(t, 1.18)).length < .00001, f"Landing marker {key}")
    steep = degrees(atan(7.7 / 42 / (.735 * sin(pi / 14))))
    _check(steep < 49, f"Ramp exceeds current controller slope limit {steep}")
    print(f"TREAD samples=210 max.error={peak:.8f} radius={radius:.6f} slope={steep:.3f}", flush=True)
    _walk(tree, _gear())
    _scarf(tree)


def main():
    for path, ext in ((MODELS / "Spire", "wpm"), (ROOT / "ArtSource/Spire", "blend")):
        _check({p.stem for p in path.glob(f"*.{ext}")} == set(PARTS), f"Products {path}")
    meshes = {k: _read(MODELS / f"Spire/{k}.wpm") for k in PARTS}
    report = {k: _asset(k, p) for k, p in meshes.items()}
    _stair(meshes["BellStair"])
    _telescope(meshes["WatchGlass"])
    _pose(meshes["WatchGlass"])
    _drive(meshes["PealDrive"])
    OUT.parent.mkdir(exist_ok=True, parents=True)
    OUT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("SPIRE_OK", {k: sum(row[k] for row in report.values()) for k in ("triangles", "bytes")})


if __name__ == "__main__":
    main()
