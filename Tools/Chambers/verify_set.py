"""Exercise baked assemblies in Unity coordinates using Blender's local triangle BVH."""
from __future__ import annotations

from dataclasses import dataclass
import gzip
from io import BytesIO
import json
from math import acos, atan2, hypot, radians
from pathlib import Path
from struct import unpack
import sys

from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "Joinery")]
from bake import VERT
from verify import _text

ROOT = HERE.parents[1]
MODELS = ROOT / "Assets/Resources/Models"
SOURCES = ROOT / "ArtSource/Chambers"
REPORT = ROOT / ".local/chambers/bounds.json"
PARTS = {
    "Grindstone": ({"Wheel", "Pedal", "Link"}, {"Pin", "Toe", "Quench", "Edge"}),
    "MusterRack": ({"Shield"}, {"Left", "Right", "Roster"}),
    "CooperStand": ({"Keg", "Tap"}, {"Spout"}),
    "KeeperDesk": ({"Secret", "Key"}, {"HighWater", "Log"}),
    "FerryMirror": ({"Mirror", "Flame", "Lid"}, {"Wick"}),
    "RivetHammer": (set(), {"Strike"}),
    "SupperTray": (set(), {"DishL", "DishR", "EarL", "EarR", "PalmL", "PalmR"}),
}
ARMS = ("Gauge", "Egret", "Ephemeris", "Undertow", "Keel", "Breaker")


def _check(ok, message):
    if not ok:
        raise ValueError(message)


@dataclass
class _Piece:
    pos: Vector
    owner: str
    xyz: np.ndarray
    faces: np.ndarray

    def tree(self, matrix=None, mask=None):
        coords = self.xyz
        if matrix is not None:
            coords = coords @ np.array(matrix.to_3x3()).T + np.array(matrix.translation)
        faces = self.faces if mask is None else self.faces[mask]
        return BVHTree.FromPolygons(coords.tolist(), faces.tolist(), all_triangles=True)


def _read(path):
    data = BytesIO(gzip.decompress(path.read_bytes()))
    version, n = unpack("<4sI", data.read(8))
    _check(version == b"WPM3", f"Format of {path}")
    strict = path.parent.name == "Chambers"
    parts = {}
    occluded = False
    for _ in range(n):
        key, owner = _text(data), _text(data)
        x, y, z, count, size = unpack("<3fII", data.read(20))
        _check(key not in parts and (not key or owner in parts), f"{path}/{key} hierarchy")
        origin = Vector((x, y, z))
        if key:
            origin += parts[owner].pos
        vertices = np.frombuffer(data.read(count * VERT.itemsize), VERT)
        xyz = vertices["pos"] + np.array(origin)
        faces = np.frombuffer(data.read(size * 4), "<u4").reshape(-1, 3)
        _check(bool(count) == bool(size) and np.isfinite(origin).all(), f"{path}/{key} joint")
        if count:
            _check(faces.max() < count and np.isfinite(xyz).all(), f"{path}/{key} mesh")
            if strict:
                codes = vertices["color"][:, 3]
                _check(codes.min() > 0 and codes.max() < 30, f"{path}/{key} unknown surface")
                normals = np.linalg.norm(vertices["normal"].astype(float) / 32767, axis=1)
                _check(np.allclose(normals, 1, atol=.0001), f"{path}/{key} normal")
                _check(np.isfinite(vertices["grain"]).all(), f"{path}/{key} grain")
                a, b, c = xyz[faces].transpose(1, 0, 2)
                area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
                _check(area.min() > 1e-12, f"{path}/{key} degenerate face")
                occluded |= bool(vertices["ao"].min() < 255)
        parts[key] = _Piece(origin, owner, xyz, faces)
    _check(not data.read() and (not strict or occluded), f"{path} trailing data or no occlusion")
    return parts


def _spin(pivot, axis, angle):
    return Matrix.Translation(pivot) @ Matrix.Rotation(angle, 4, axis) @ Matrix.Translation(-pivot)


def _stone(parts):
    wheel, pedal, link = (parts[n] for n in ("Wheel", "Pedal", "Link"))
    pin, toe = parts["Pin"].pos, parts["Toe"].pos
    low, high, ground, drift = 0, 0, 1, 0
    frame = parts["Frame"]
    # Exclude the bearing and its pin, which intentionally meet the moving assembly.
    outside = np.all(frame.xyz[frame.faces, 0] > .115, axis=1)
    obstacles = frame.tree(mask=outside)
    for deg in range(360):
        pin_now = _spin(wheel.pos, "Z", radians(deg)) @ pin
        x, y, _ = pin_now - pedal.pos
        length = hypot(x, y)
        phi = atan2(y, x) - acos((length**2 + .382**2 - .589**2) / (.764 * length))
        move = _spin(pedal.pos, "Z", phi)
        low, high = min(low, phi), max(high, phi)
        delta = move @ toe - pin_now
        drift = max(drift, abs(delta.length - .589))
        ground = min(ground, (pedal.xyz @ np.array(move[1][:3])).min() + move.translation.y)
        if not deg % 3:
            rod = Matrix.Translation(pin_now - pin) @ _spin(link.pos, "Z", atan2(delta.x, -delta.y))
            _check(not obstacles.overlap(pedal.tree(move)), f"Pedal meets base at {deg}")
            _check(not obstacles.overlap(link.tree(rod)), f"Link meets base at {deg}")
    _check(ground > .01 and drift < .00001, "Crank travel")
    print(f"DRIVE pedal={low:.6f}..{high:.6f} rad, ground={ground:.5f}, drift={drift:.7f}")


def _armory(parts):
    obstacles = [parts[k].tree() for k in ("Frame", "Shield")]
    for name in ARMS:
        models = _read(MODELS / f"Tidearms/{name}.wpm")
        models = [piece for piece in models.values() if len(piece.xyz)]
        bottom = min(p.xyz[:, 1].min() for p in models)
        yaw = 90 if name == "Egret" else 0
        for side in ("Left", "Right"):
            mount = parts[side].pos - Vector((0, bottom, 0))
            world = Matrix.Translation(mount) @ Matrix.Rotation(radians(yaw), 4, "Y")
            for p in models:
                item = p.tree(world)
                for obstacle in obstacles:
                    hits = item.overlap(obstacle)
                    # A foot sitting on the leather pad is allowed to touch that plane.
                    contacts = [p.xyz[p.faces[a], 1].min() - bottom for a, b in hits]
                    _check(max(contacts, default=0) < .0001,
                           f"Rack intersects {name} {side} at {max(contacts, default=0):.6f}")
        print(f"RACK {name} socket offset={-bottom:.6f} yaw={yaw} "
              f"top={max(p.xyz[:, 1].max() for p in models) - bottom + .188:.4f}")


def _storage(parts):
    frame = parts["Frame"].tree()
    if "Keg" in parts:
        keg, tap = parts["Keg"], parts["Tap"]
        # Omit the taper of the plug below the handle where it turns in the socket.
        handle = np.all(tap.xyz[tap.faces, 1] > .55, axis=1)
        for i in range(31):
            turn = _spin(tap.pos, "Y", radians(3 * i))
            slide = Matrix.Translation((0, .003, .022 * i))
            _check(not frame.overlap(tap.tree(turn, handle)), f"Tap obstructed at {i * 3}")
            _check(not frame.overlap(keg.tree(slide)), f"Keg obstructed at {i * .022}")
        print("CELLAR turn=90 deg, slide=.660")
    else:
        for i in range(43):
            for key in ("Secret", "Key"):
                pull = parts[key].tree(Matrix.Translation((0, 0, .008 * i)))
                _check(not frame.overlap(pull), f"{key} obstructed at {i * .008}")
        print("LEDGER secret travel=.336")


def _mirror(parts):
    mirror, lid = parts["Mirror"], parts["Lid"]
    lids = [lid.tree(_spin(lid.pos, "X", radians(-i))) for i in range(104)]
    wings = parts["Frame"]
    # Only the upper half of the standards can meet the turning mirror. Exclude their axle.
    vert = wings.xyz[wings.faces]
    mask = np.all((vert[:, :, 1] > .85) & ((abs(vert[:, :, 0]) > .389)
                  | (abs(vert[:, :, 1] - 1.414) > .049)), axis=1)
    fixed = wings.tree(mask=mask)
    for a in range(-10, 11):
        tree = mirror.tree(_spin(mirror.pos, "X", radians(a)))
        _check(not fixed.overlap(tree), f"Mirror hits case at {a}")
        _check(not any(tree.overlap(t) for t in lids), f"Mirror meets lid at {a}")
    print("MIRROR tilt=-10..10 lid=-103..0")


def _pose_hands(person):
    moves, wrists = {}, []
    for side, yaw in (("L", 90), ("R", -90)):
        move = Matrix.Identity(4)
        for joint, axis, turn in (("Arm", "X", -20), ("Elbow", "X", -70), ("Hand", "Y", yaw)):
            key = joint + side
            move = move @ _spin(person[key].pos, axis, radians(turn))
            moves[key] = move
        wrists.append(move @ person["Hand" + side].pos)
    return sum(wrists, Vector()) / 2, moves


def _tray(parts):
    food = _read(MODELS / "Hearth/SeaSupper.wpm")
    for who in ("Galley", "Runner", "Galley_Far", "Runner_Far"):
        person = _read(MODELS / ("Harborfolk/" + who + ".wpm"))
        wrist, moves = _pose_hands(person)
        base = wrist + Vector((0, .0325, .161))
        tray = parts["Frame"].tree(Matrix.Translation(base))
        dishes = []
        for side in ("L", "R"):
            p = parts["Dish" + side].pos + base
            for body in food.values():
                if not len(body.xyz):
                    continue
                bowl = body.tree(Matrix.Translation(p))
                contacts = bowl.overlap(tray)
                _check(not any(body.xyz[body.faces[a], 1].min() > .0001 for a, b in contacts),
                       f"Bowl clips the tray at {side}")
                dishes.append(bowl)
        gaps = []
        for name, body in person.items():
            if not len(body.xyz):
                continue
            t = moves.get(name, Matrix.Identity(4))
            human = body.tree(t)
            _check(not human.overlap(tray), f"{who}/{name} meets board")
            _check(not any(human.overlap(b) for b in dishes), f"{who}/{name} meets bowl")
            if name.startswith("Hand"):
                pts = body.xyz @ np.array(t.to_3x3()).T + np.array(t.translation)
                closest = min(tray.find_nearest(Vector(x))[3] for x in pts)
                rest = (np.abs(pts[:, 2] - base.z) < .121) & (np.abs(pts[:, 0]) < .242)
                gap = float(base.y) - pts[rest, 1].max()
                gaps.append((round(float(closest), 5), round(float(gap), 5)))
                _check(closest < .005 and gap < .011, f"{who} hand {name} gap {closest}/{gap}")
        print(f"SUPPER {who} palm gaps={gaps} base y={base.y:.4f} z={base.z:.4f}")


def _hammer(parts):
    smith = _read(MODELS / "Harborfolk/Smith.wpm")
    move = Matrix.Identity(4)
    for key, turn in (("ArmR", -43), ("ElbowR", -41), ("HandR", 62)):
        move = move @ _spin(smith[key].pos, "X", radians(turn))
    grip = smith["HandR"].pos + Vector((.014, -.075, .02))
    mount = move @ Matrix.Translation(grip)
    head = parts["Frame"]
    shaft = head.xyz[abs(head.xyz[:, 2]) < .06]
    radius = np.linalg.norm(shaft[:, :2], axis=1).max()
    _check(.024 <= radius <= .0261, "Hammer is too thick for the palm")
    surface = head.tree(mount)
    _check(surface.overlap(smith["HandR"].tree(move)), "Hammer misses the hand")
    for key in ("Spine", "Head", "Bag", "Body", "HandL", "ArmL"):
        if len(smith[key].xyz):
            _check(not surface.overlap(smith[key].tree()), f"Hammer intersects {key}")
    face = mount @ parts["Strike"].pos
    print(f"HAMMER radius={radius:.5f} strike height={face.y:.5f}")


def _inspect(name, parts):
    meshes, markers = PARTS[name]
    solids = {key for key, p in parts.items() if len(p.xyz)}
    _check(solids == meshes | {"Frame"} and set(parts) == solids | markers | {""}, f"Parts of {name}")
    owners = {"Frame": "", "Toe": "Pedal", "Pin": "Wheel", "Key": "Secret"}
    for key in set(parts) - {""}:
        _check(parts[key].owner == owners.get(key, "Frame"), f"Wrong pivot {key}")
    points = np.vstack([p.xyz for p in parts.values()])
    lo, hi = points.min(axis=0), points.max(axis=0)
    if name != "RivetHammer":
        _check(max(abs(lo[1]), abs(lo[0] + hi[0]), abs(lo[2] + hi[2])) < .0001, f"Mount {name}")
        if name != "SupperTray":
            _check(1.3 <= hi[0] - lo[0] <= 2.0 and hi[2] - lo[2] < 1.1, f"Footprint {name}")
    source = SOURCES / (name + ".blend")
    game = MODELS / "Chambers" / (name + ".wpm")
    _check(source.stat().st_size > 0, f"No source for {name}")
    nodes = {key: [round(v, 5) for v in p.pos] for key, p in parts.items() if key and key != "Frame"}
    size = [round(float(v), 5) for v in hi - lo]
    tris = sum(len(p.faces) for p in parts.values())
    print(f"ROOM {name} size={size} tris={tris} meshes={len(solids)} nodes={nodes}")
    return dict(size=size, triangles=tris, meshes=len(solids), bytes=game.stat().st_size, pivots=nodes)


def main():
    for folder, ext in ((SOURCES, "blend"), (MODELS / "Chambers", "wpm")):
        _check({f.stem for f in folder.glob(f"*.{ext}")} == set(PARTS), f"Missing or extra models {folder}")
    models = {name: _read(MODELS / "Chambers" / (name + ".wpm")) for name in PARTS}
    results = {name: _inspect(name, parts) for name, parts in models.items()}
    _stone(models["Grindstone"])
    _armory(models["MusterRack"])
    _storage(models["CooperStand"])
    _storage(models["KeeperDesk"])
    _mirror(models["FerryMirror"])
    _tray(models["SupperTray"])
    _hammer(models["RivetHammer"])
    REPORT.parent.mkdir(exist_ok=True, parents=True)
    REPORT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print("CHAMBERS_OK", len(models), {k: sum(row[k] for row in results.values())
          for k in ("meshes", "triangles", "bytes")})


if __name__ == "__main__":
    main()
