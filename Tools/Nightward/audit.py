"""Check exported WPM3 solids and sample their mechanical travel in Unity metres."""
from __future__ import annotations

import gzip
from io import BytesIO
import json
from math import radians
from pathlib import Path
from struct import unpack
import sys

from mathutils import Matrix, Vector
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Chambers"))
from verify_set import MODELS, VERT, _check, _read, _spin, _text

OUTPUT = MODELS / "Nightward"
ROOT = HERE.parents[1]
SOURCE = ROOT / "ArtSource/Nightward"
REPORT = ROOT / ".local/nightward/bounds.json"
LENSES = [f"Lamp{i}" for i in range(7)]
JOINTS = {
    "LatchDoor": ({"Door", "Latch", "Strike", "Knocker", *LENSES}, set()),
    "PrisonCot": ({"Sling"}, {"Tally"}),
    "DeskLantern": ({"Bail", "Flame", "Scrap"}, {"Grip"}),
    "GateDesk": ({"Hourglass"}, {"Map", "Keys"}),
    "WatchHorn": ({"Rope", "Pull"}, {"Mouth", "Grip"}),
    "RainBarrel": ({"Water"}, {"Drip"}),
    "WinchBench": ({"Wheel"}, {"Grip", "Blanks"}),
}
HANDLES = {"DeskLantern": "Bail", "WinchBench": "Wheel", "WatchHorn": "Pull"}


def _surface(path, parts):
    stream = BytesIO(gzip.decompress(path.read_bytes()))
    stream.read(8)
    minimum = 255
    tags = set()
    for piece in parts.values():
        name, owner = _text(stream), _text(stream)
        _, _, _, count, size = unpack("<3fII", stream.read(20))
        if not count:
            continue
        data = np.frombuffer(stream.read(count * VERT.itemsize), VERT)
        stream.read(size * 4)
        key = f"{path.name}/{owner}/{name}"
        norm = np.linalg.norm(data["normal"].astype(float) / 32767, axis=1)
        _check(np.allclose(norm, 1, atol=.0001), f"{key} normal")
        _check(np.isfinite(data["grain"]).all(), f"{key} grain")
        materials = np.unique(data["color"][:, 3])
        _check(min(materials) > 0 and max(materials) < 30, f"{key} surface")
        tags.update(map(int, materials))
        minimum = min(minimum, data["ao"].min())
        a, b, c = piece.xyz[piece.faces].transpose(1, 0, 2)
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        _check(area.min() > 1e-12, f"{key} degenerate face")
    _check(minimum < 255 and len(tags) > 1 and not stream.read(), f"AO or products of {path}")
    return sorted(tags)


def _sizes(items):
    return [round(float(i), 5) for i in items]


def _inspect(name, parts):
    path = OUTPUT / f"{name}.wpm"
    tags = _surface(path, parts)
    meshes, markers = JOINTS[name]
    solids = {k for k, v in parts.items() if len(v.faces)}
    _check(solids == meshes | {"Frame"} and set(parts) == solids | markers | {""}, f"Nodes of {name}")
    for key in set(parts) - {""}:
        owner = "Frame"
        if key == "Frame":
            owner = ""
        if key == "Grip":
            owner = HANDLES[name]
        if key in ("Knocker", "Strike", "Latch", *LENSES):
            owner = "Door"
        _check(parts[key].owner == owner, f"Parent of {name}/{key}")
    points = np.vstack([p.xyz for p in parts.values()])
    lo, hi = points.min(axis=0), points.max(axis=0)
    size = _sizes(hi - lo)
    _check(abs(lo[1]) < .0001 and max(size) < 3, f"Scale or offset of {name}")
    _check((SOURCE / f"{name}.blend").stat().st_size > 0, f"Missing Blender file {name}")
    if name == "DeskLantern":
        _check(hi[1] <= .42 and abs(hi[1] - parts["Grip"].pos.y) < .02, "Lantern height")
    if name == "LatchDoor":
        _check(size[0] <= 2.54 and size[1] <= 2.78, "Jamb bounds")
    nodes = {k: _sizes(p.pos) for k, p in parts.items() if k and k != "Frame"}
    tris = sum(len(p.faces) for p in parts.values())
    print(f"NIGHT {name} size={size} triangles={tris} meshes={len(solids)} tags={tags}", flush=True)
    return dict(minimum=_sizes(lo), maximum=_sizes(hi), size=size, triangles=tris,
                meshes=len(solids), bytes=path.stat().st_size, pivots=nodes)


def _actuate(part, axis, degrees):
    return _spin(part.pos, axis, radians(degrees))


def _rotate(model, part, axis, start, stop):
    fixed = model["Frame"].tree()
    for i in range(start, stop + 1):
        moving = model[part]
        matrix = _actuate(moving, axis, i)
        _check(not moving.tree(matrix).overlap(fixed), f"{part} obstructed at {i}")
    print(f"ROTATE {part} {axis}={start}..{stop}", flush=True)


def _latch(model):
    stone, metal = model["Frame"], model["Door"]
    x, y = stone.xyz[stone.faces, 0], stone.xyz[stone.faces, 1]
    intrusion = (x.min(1) < .97999) & (x.max(1) > -.97999) & (y.min(1) < 2.42999)
    _check(not intrusion.any(), "Insufficient clear width and headroom")
    fixed, grille = stone.tree(), metal.tree()
    latch, knocker = model["Latch"], model["Knocker"]
    locked = latch.tree(_actuate(metal, "Y", 1))
    _check(locked.overlap(fixed), "The horizontal bar must catch on the keeper")
    for i in range(86):
        bolt = latch.tree(_actuate(latch, "Z", -i))
        _check(not bolt.overlap(fixed) and not bolt.overlap(grille), f"Lock obstructed at {i}")
    boss = model["Strike"].tree()
    for i in range(63):
        drop = knocker.tree(_actuate(knocker, "X", -i))
        _check(not drop.overlap(grille) and not drop.overlap(boss), f"Knocker obstructed at {i}")
    for mm in range(7):
        target = model["Strike"].tree(Matrix.Translation((0, 0, -.001 * mm)))
        angle = 1.5 + .2 * mm
        approach = knocker.tree(_actuate(knocker, "X", angle))
        stop = knocker.tree(_actuate(knocker, "X", angle + .05))
        _check(not approach.overlap(target) and stop.overlap(target) and not stop.overlap(grille),
               f"Ring fails to hit the plate at {mm} mm")
    for j, key in enumerate(LENSES):
        height = np.ptp(model[key].xyz[:, 1])
        _check(abs(height - (.098 if j < 2 else .165)) < .0001, f"Rhythm at {key}")
        _check(not model[key].tree().overlap(grille), f"Signal lens obstructed {key}")
    low, high = np.full(3, 99.), np.full(3, -99.)
    gap = 99.
    for i in range(91):
        move = _actuate(metal, "Y", i)
        for key in JOINTS["LatchDoor"][0]:
            part = model[key]
            matrix = move @ _actuate(latch, "Z", -85) if key == "Latch" else move
            _check(not fixed.overlap(part.tree(matrix)), f"{key} blocked on swing {i}")
            xyz = part.xyz @ np.array(matrix.to_3x3()).T + np.array(matrix.translation)
            low, high = np.minimum(low, xyz.min(0)), np.maximum(high, xyz.max(0))
            if i == 90:
                gap = min(gap, xyz[:, 0].min())
    _check(gap > .98, "Door too close to the opening")
    print(f"LATCH released sweep min={_sizes(low)} max={_sizes(high)} open x={gap:.5f}", flush=True)


def _translate(models):
    barrel, horn = models["RainBarrel"], models["WatchHorn"]
    for model, key, lo, hi in ((barrel, "Water", -280, 284), (horn, "Pull", -180, 0)):
        frame = model["Frame"].tree()
        for mm in range(lo, hi + 1, 2):
            moving = model[key].tree(Matrix.Translation((0, mm * .001, 0)))
            _check(not frame.overlap(moving), f"Translation {key} at {mm} mm")
    length = np.ptp(horn["Rope"].xyz[:, 1])
    _check(abs(length - .445) < .0001 and horn["Mouth"].pos.z > .7, "Horn line or direction")
    rim = np.ptp(models["WinchBench"]["Wheel"].xyz[:, :2], axis=0)
    _check(np.allclose(rim, .58, atol=.0001), "Wheel diameter")
    print("SLIDE Pull=0..-.18 Water=.157...721 step=2mm", flush=True)


def _pickup(lamp):
    """Compare the loose, upright light with each full-size hunter in a static carry pose."""
    for name in ("Aegis", "Kestrel", "Reef", "Rivet", "Solstice"):
        hunter = _read(MODELS / f"Hunters/{name}.wpm")
        arm = _actuate(hunter["ArmR"], "X", -28)
        elbow = arm @ _actuate(hunter["ElbowR"], "X", -6)
        wrist = elbow @ _actuate(hunter["HandR"], "X", 34)
        grip = wrist @ (hunter["HandR"].pos + Vector((.014, -.075, .02)))
        mount = Matrix.Translation(grip) @ Matrix.Rotation(radians(90), 4, "Y")
        mount = mount @ Matrix.Translation(-lamp["Grip"].pos)
        tools = {key: lamp[key].tree(mount) for key in ("Frame", "Bail", "Flame")}
        moves = {"ArmR": arm, "ElbowR": elbow, "HandR": wrist, "ThumbR": wrist}
        for key, piece in hunter.items():
            if not len(piece.faces):
                continue
            matrix = wrist if key.startswith(("DigitR", "TipR")) else moves.get(key)
            body = piece.tree(matrix)
            for tool, tree in tools.items():
                contact = key == "HandR" and tool == "Bail"
                _check(bool(body.overlap(tree)) == contact, f"{name} carrying light {key}/{tool}")
        _check(grip.y > .56, "Insufficient clearance for the base of the lantern")
    print(f"CARRY Hunters=5 grip={_sizes(grip)}", flush=True)


def main():
    for folder, ext in ((SOURCE, "blend"), (OUTPUT, "wpm")):
        _check({f.stem for f in folder.glob(f"*.{ext}")} == set(JOINTS), f"Wrong products {folder}")
    models = {k: _read(OUTPUT / f"{k}.wpm") for k in JOINTS}
    report = {name: _inspect(name, parts) for name, parts in models.items()}
    _latch(models["LatchDoor"])
    _rotate(models["WinchBench"], "Wheel", "Z", 0, 359)
    _rotate(models["PrisonCot"], "Sling", "X", -6, 6)
    _rotate(models["GateDesk"], "Hourglass", "X", 0, 180)
    _rotate(models["DeskLantern"], "Bail", "X", -31, 31)
    _translate(models)
    _pickup(models["DeskLantern"])
    REPORT.parent.mkdir(exist_ok=True, parents=True)
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("NIGHTWARD_OK", {k: sum(row[k] for row in report.values())
                           for k in ("triangles", "meshes", "bytes")})


if __name__ == "__main__":
    main()
