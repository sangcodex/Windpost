"""Read the shipping WPM3 meshes and test the assembly in Unity coordinates."""
from __future__ import annotations

from math import radians
from pathlib import Path
import sys

import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d) for d in ("Harborfolk", "Chambers")]
from audit import inspect
from verify_set import MODELS, _check, _pose_hands, _read
from duty import BLADE, BOARD, KNIFE, SERVICE, cooking

SOURCE = HERE.parents[1] / "ArtSource/Keepers"
FOLDER = MODELS / "Keepers"
RESIDENTS = ("Cook", "Runner", "BellTender")


def _turn(x: float, y: float, z: float) -> Matrix:
    return (Matrix.Rotation(radians(y), 4, "Y") @ Matrix.Rotation(radians(x), 4, "X")
            @ Matrix.Rotation(radians(z), 4, "Z"))


def _rigs() -> None:
    courier = inspect(MODELS / "Characters/Courier.wpm", reference=True)
    keys = {name + suffix for name in RESIDENTS for suffix in ("", "_Far")}
    for directory, extension in ((SOURCE, "*.blend"), (FOLDER, "*.wpm")):
        _check({p.stem for p in directory.glob(extension)} == keys, f"Unexpected files in {directory}")
    for name in RESIDENTS:
        near, far = (inspect(FOLDER / f"{name}{suffix}.wpm") for suffix in ("", "_Far"))
        for rig in (near, far):
            _check(courier.parents == rig.parents and courier.geometry == rig.geometry, name + " rig mismatch")
            for key, world in courier.poses.items():
                _check(np.allclose(world, rig.poses[key], atol=1e-6), name + " joint " + key)
        _check(np.allclose(near.bounds, far.bounds, atol=.015), name + " distant silhouette")
        _check(near.triangles < 100000 and far.triangles < 16000, name + " density")


def _cut(suffix: str) -> None:
    cook = _read(FOLDER / f"Cook{suffix}.wpm")
    fixture = _read(MODELS / "Hearth/CatchBoard.wpm")
    frame = fixture["Frame"].tree(Matrix.Translation(BOARD))
    knife = fixture["Knife"]
    grip = (Matrix.Translation(cook["HandR"].pos + Vector(KNIFE)) @ _turn(*BLADE)
            @ Matrix.Translation(-knife.pos))
    table = _read(MODELS / "Hearth/StraitTable.wpm")
    obstacles = [body.tree(Matrix.Translation((0, 0, .871))) for body in table.values() if len(body.xyz)]
    for key in ("Spine", "CoatL", "CoatR", "ArmL", "ArmR", "Head"):
        tree = cook[key].tree()
        _check(not any(tree.overlap(t) for t in (frame, *obstacles)), "Cook rest overlap " + key)
    wrist = cook["HandR"]
    # A mirrored hand still clears the knife, but bakes its shadows inside out.
    a, b, c = (wrist.xyz[wrist.faces] - np.array(wrist.pos)).transpose(1, 0, 2)
    volume = np.sum(a * np.cross(b, c)) / 6
    _check(volume > 0, f"Cook{suffix} right hand has inward faces ({volume:.8f})")
    blade = knife.tree(grip)
    gap = min(blade.find_nearest(Vector(v))[3] for v in wrist.xyz)
    _check(gap < .003 and not blade.overlap(wrist.tree()), f"Handle clearance {gap}")
    study = []
    for i in range(12):
        moves = {"Spine": Matrix.Identity(4)}
        for key, xyz in cooking(i / 11).items():
            node = cook[key]
            moves[key] = (moves[node.owner] @ Matrix.Translation(node.pos) @ _turn(*xyz)
                          @ Matrix.Translation(-node.pos))
        cutting = knife.tree(moves["HandR"] @ grip)
        for key in ("ArmR", "ElbowR", "HandR", "ArmL", "ElbowL", "HandL"):
            if key.endswith("L") and i:
                continue
            arm = cook[key].tree(moves[key])
            _check(not any(arm.overlap(t) for t in (frame, *obstacles)), f"{suffix} {key} at board {i}")
            _check(not cutting.overlap(arm), f"{suffix} {key} hits knife {i}")
        if i == 0:
            palm = min(frame.find_nearest(moves["HandL"] @ Vector(p))[3] for p in cook["HandL"].xyz)
            _check(palm < .005, f"Board clearance {palm}")
        hits = cutting.overlap(frame)
        for a, b in hits:
            _check(knife.xyz[knife.faces[a], 0].max() - knife.pos.x > .095, "Only blade touches food")
            _check(fixture["Frame"].xyz[fixture["Frame"].faces[b], 1].max() > .11, "Board strike")
        study.append(len(hits))
    _check(study[0] > 0 and not any(study[2:]), f"Knife stroke {study}")
    print(f"COOK{suffix} handle={gap:.5f} palm={palm:.5f} blade to fish={study}")


def _carry(suffix: str) -> None:
    runner = _read(FOLDER / f"Runner{suffix}.wpm")
    plate = _read(MODELS / "Chambers/SupperTray.wpm")
    meal = _read(MODELS / "Hearth/SeaSupper.wpm")
    mid, moves = _pose_hands(runner)
    pos = mid + Vector(SERVICE)
    tray = plate["Frame"].tree(Matrix.Translation(pos))
    food = [body.tree(Matrix.Translation(pos + plate["Dish" + s].pos)) for s in "LR"
            for body in meal.values() if len(body.xyz)]
    for key, body in runner.items():
        if not len(body.xyz):
            continue
        t = moves.get(key, Matrix.Identity(4))
        subject = body.tree(t)
        _check(not any(subject.overlap(a) for a in (tray, *food)), "Tray contact " + key + suffix)
        if key.startswith("Hand"):
            pts = body.xyz @ np.array(t.to_3x3()).T + np.array(t.translation)
            rest = (np.abs(pts[:, 2] - pos.z) < .121) & (np.abs(pts[:, 0]) < .242)
            gap = pos.y - pts[rest, 1].max()
            nearest = min(tray.find_nearest(Vector(p))[3] for p in pts)
            _check(0 <= gap < .005 and nearest < .005, f"{key} gap on tray {gap}/{nearest}")
            print(f"RUNNER{suffix} {key} palm={gap:.5f} tray={nearest:.5f}")


def _listen(suffix: str) -> None:
    person = _read(FOLDER / f"BellTender{suffix}.wpm")
    head = person["Head"]
    receiver = np.all(head.xyz[head.faces, 0] > .263, axis=1)
    _check(np.count_nonzero(receiver) > 120, "Receiver lost in reduction")
    shoulders = [person[k].tree() for k in ("Spine", "ArmL", "ArmR", "Bag", "Scarf")]
    for y in range(-35, 36, 5):
        for x in (-8, 0, 8):
            t = Matrix.Translation(head.pos) @ _turn(x, y, 6) @ Matrix.Translation(-head.pos)
            trumpet = head.tree(t, receiver)
            _check(not any(trumpet.overlap(t) for t in shoulders), f"Receiver at {x} {y}")
    print(f"BELL{suffix} 45 angles")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run the geometry checks without Python optimization")
    _rigs()
    for ending in ("", "_Far"):
        _cut(ending)
        _carry(ending)
        _listen(ending)
    print("KEEPERS_OK 6 models", sum(p.stat().st_size for p in FOLDER.glob("*.wpm")), "bytes")
