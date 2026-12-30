"""Reread WPM3. Exercise every moving group, furniture fit and adjacent passages in Unity coordinates."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from mathutils import Matrix as M
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "Registry")]
import audit
from audit import Assembly, angles, bounds, geometry, require
from fitments import CALL, CARGO, CHEST, DESK, HINGE, HINGE_Z, OCCUPATIONS, OWNER, SENTRY, SWING
from nib import CLERK, writing
from packed import MODELS, read

ROOT = HERE.parents[1]
ART = ROOT / "ArtSource/Ports"
OUT = ROOT / ".local/ports"
EXPORTS = MODELS.parent / "Ports"
MODELS_TO_CHECK = ("HarbourHall", *(f"Stall{i}" for i in range(1, 7)))
audit.MODELS = EXPORTS


def _rot(center, turn: tuple[float, float, float]) -> M:
    return M.Translation(center) @ angles(*turn) @ M.Translation(-V(center))


def _model(key: str, family: str = "Registry") -> Assembly:
    return read(MODELS.parent / family / (key + ".wpm"))[1]


def _assembly(joints: Assembly, poses: dict[str, M] | None = None):
    verts = []
    faces = []
    start = 0
    for name, part in joints.items():
        if not len(part.faces):
            continue
        verts.append(part.points(poses.get(name) if poses else None))
        faces.append(part.faces + start)
        start += len(part.vertices)
    return np.concatenate(verts), np.concatenate(faces)


def _bvh(data) -> BVHTree:
    xy, tri = data
    return BVHTree.FromPolygons(xy.tolist(), tri.tolist(), all_triangles=True)


def _walk(xyz_faces, lo, hi, context: str) -> None:
    points, indices = xyz_faces
    # Conservative test. If no triangle bounds overlap, the complete convex walk box is free.
    triangles = points[indices]
    tests = (triangles.max(axis=1) > lo) & (triangles.min(axis=1) < hi)
    touching = triangles[tests.all(axis=1)]
    if len(touching):
        raise ValueError(
            f"{context} passage has {len(touching)} candidate triangles at {bounds(touching.reshape(-1, 3))}"
        )


def _clear(a: BVHTree, b: BVHTree, context: str) -> None:
    hits = a.overlap(b)
    require(not hits, f"{context} with {len(hits)} intersections")


def _haul(joints: Assembly, move: M):
    return _assembly(joints, dict.fromkeys(joints, move))


def _writer() -> tuple:
    people = _model("TollTaker")
    start = M.Translation(V(DESK) + CLERK)
    moves = dict.fromkeys(people, start)
    for name, turn in writing().items():
        joint = people[name]
        moves[name] = moves[joint.owner] @ _rot(joint.pos, turn)
    return _assembly(people, moves)


def _check_office(hall: Assembly) -> dict:
    for name, where in (("Counter", DESK), ("Archive", CHEST), ("Guard", SENTRY)):
        require(np.allclose(hall[name].pos, where), f"{name} anchor drift")
    counter = _haul(_model("ClerkDesk"), M.Translation(DESK))
    writer = _writer()
    cabinet = _model("HarbourRegister")
    moves = {
        name: M.Translation(CHEST)
        @ M.Translation((0, 0, 0.32 if name.startswith("Drawer") or name == "Secret" else 0))
        for name in cabinet
    }
    archive = _assembly(cabinet, moves)
    guard = _haul(_model("Sentry", "Harborfolk"), M.Translation(SENTRY) @ angles(0, 52, 0))
    near = []
    for asset, data in (("Desk", counter), ("Scribe", writer), ("Archive", archive), ("Guard", guard)):
        # The furniture rests directly on the deck; test walls, not intentional foot contact.
        coords = data[0]
        extent = np.abs(coords[:, (0, 2)]).max(axis=0)
        require((extent < np.array((4.53, 4.107))).all(), f"{asset} mounting envelope {extent}")
        _walk(data, (-0.933, 0.028, -2.67), (-0.129, 1.994, 4.93), asset + " lane")
        _walk(data, (0.141, 0.028, -0.361), (0.966, 1.994, 4.93), asset + " return")
        _walk(data, (-1.657, 0.028, -2.875), (1.63, 1.95, -2.287), asset + " aisle")
        tree = _bvh(data)
        for other, ob in near:
            _clear(tree, ob, f"{asset} crosses {other}")
        near.append((asset, tree))
    margin = writer[0][:, 2].min() - archive[0][:, 2].max()
    require(margin > 0.59, f"Pinch point behind clerk {margin}")
    print(f"OFFICE all drawers extended, guard and writer. Rear gap {margin:.4f}m")
    return {"clerk_clearance": float(margin)}


def _check_hall(hall: Assembly, summary: dict) -> dict:
    low, high = summary["min"], summary["max"]
    require(
        max(abs(low[0]), high[0]) <= 5.48 and max(abs(low[2]), high[2]) <= 4.98 and high[1] < 7.35,
        "Roof extent",
    )
    require(summary["triangles"] < 60000, "Hall triangle count")
    require(hall["Roof"].owner == "Frame" and hall["Front"].owner == "Frame", "Independent cutaway")
    require(
        hall["Vane"].owner == "Roof" and all(hall[f"Glow{j}"].owner == "Roof" for j in range(1, 5)),
        "Missing roof nodes",
    )
    _walk(_assembly(hall), (-4.5, 0.011, -4), (4.5, 4.11, 4), "Interior")
    frame = hall["Frame"].tree()
    front = hall["Front"].tree()
    roof = hall["Roof"].tree()
    heights = []
    for x in np.linspace(-4.491, 4.491, 85):
        for z in np.linspace(-3.98, 3.98, 79):
            hit = frame.ray_cast((x, 0.325, z), (0, -1, 0))[0]
            require(hit is not None and -0.076 < hit.y < 0.011, f"Floor at {x},{z}")
            heights.append(hit.y)
    # Include the lip of the street ramp and check the opening from below the woodwork.
    lintels = []
    for x in np.linspace(-1.259, 1.259, 49):
        for z in np.linspace(4.137, 4.542, 23):
            point = front.ray_cast((x, 0.017, z), (0, 1, 0))[0]
            if point is not None:
                lintels.append(point.y)
        for z in np.linspace(4.014, 4.856, 43):
            hit = frame.ray_cast((x, 0.31, z), (0, -1, 0))[0]
            require(hit is not None and -0.076 < hit.y < 0.011, f"Ramp at {x},{z}")
    require(lintels and min(lintels) > 2.60, "Fanlight too low")
    swing = []
    leaves = []
    for angle in range(SWING + 1):
        pairs = {}
        for name, sign in (("DoorL", 1), ("DoorR", -1)):
            leaf = hall[name]
            require(
                leaf.owner == "Front" and np.allclose(leaf.pos, [sign * HINGE, 0, HINGE_Z]), f"{name} pivot"
            )
            pose = _rot(leaf.pos, (0, angle * sign, 0))
            world = leaf.points(pose)
            tree = leaf.tree(pose)
            for key, obj in (("Front", front), ("Frame", frame)):
                _clear(tree, obj, f"{name} {angle} degrees against {key}")
            pairs[name] = tree
            if angle == SWING:
                leaves.append(float(np.min(world[:, 0] * sign)))
            swing.append(bounds(world))
        _clear(pairs["DoorL"], pairs["DoorR"], f"Door crossing at {angle}")
    require(min(leaves) > 1.26, "Door grip in opening")
    vane = hall["Vane"]
    for a in range(0, 360, 5):
        _clear(vane.tree(_rot(vane.pos, (0, a, 0))), roof, f"Vane at {a}")
    reach = max(pair[1][2] for pair in swing)
    print(
        f"HALL {len(heights)} deck rays, {len(lintels)} header. Passage {sum(leaves):.4f} x {min(lintels):.4f}. "
        f"{SWING + 1} door angles. Max Z {reach:.5f}."
    )
    return {
        "floor": [min(heights), max(heights)],
        "width": sum(leaves),
        "header": min(lintels),
        "reach": reach,
    }


def _devices(joints: Assembly, index: int, t: float) -> dict[str, M]:
    pivot = joints["Device"].pos
    if index == 1:
        turn = _rot(pivot, (-36 * (1 + t), 0, 0))
    elif index == 2:
        turn = _rot(pivot, (0, 180 * t, 0))
    elif index == 3:
        turn = M.Translation((0, 0.064 * (1 + t), 0))
    elif index == 4:
        turn = _rot(pivot, (0, 0, 180 * t))
    else:
        turn = _rot(pivot, (0, 0, (14 if index == 5 else 10) * t))
    moves = {"Device": turn}
    if index == 5:
        moves["Clapper"] = turn @ _rot(joints["Clapper"].pos, (0, 0, -18 * t))
    if index == 6:
        for name in ("PanL", "PanR"):
            moves[name] = turn @ _rot(joints[name].pos, (0, 0, -10 * t))
    return moves


def _check_stall(joints: Assembly, index: int, far: bool, summary: dict) -> dict:
    name = f"Stall{index}" + ("_Far" if far else "")
    require(
        np.all(np.array(summary["size"]) < [3.9, 3.48, 2.96]) and abs(summary["min"][1]) < 1e-5,
        name + " footprint",
    )
    require(summary["triangles"] < (5800 if far else 17500), name + " triangle count")
    for k, point in (
        ("Owner", OWNER),
        ("Call", (-CALL[index - 1], 0, -0.423)),
        ("Cargo", CARGO),
        ("Top", (-0.54, 0.785, 0.44)),
    ):
        require(joints[k].owner == "Frame" and np.allclose(joints[k].pos, point), name + " " + k)
    require(joints["Device"].owner == "Frame", "Device parent")
    require(joints["Grip"].owner == ("Clapper" if index == 5 else "Device"), "Handle parent")
    equipment = {key: joints[key].tree() for key in ("Frame", "Canopy")}
    cargo = _model(f"Freight{index}" + ("_Far" if far else ""))
    load = _haul(cargo, M.Translation(CARGO))
    require(abs(load[0][:, 1].min() - 0.12) < 1e-5, name + " freight datum")
    # Do not count a shared face on top of the deck as a collision.
    above = _haul(cargo, M.Translation(V(CARGO) + V((0, 0.0001, 0))))
    cargo_tree = _bvh(above)
    _clear(cargo_tree, equipment["Frame"], name + " raised goods against trestles")
    _clear(cargo_tree, equipment["Canopy"], name + " against awning")
    equipment["Cargo"] = cargo_tree
    for group in (_assembly(joints), load):
        _walk(group, (-0.901, 0.007, -1.56), (-0.128, 1.873, -0.192), name + " back")
        _walk(group, (-2.148, 0.007, -0.804), (-0.516, 1.764, -0.153), name + " side")
    family, model = OCCUPATIONS[index - 1]
    resident = _model(model + ("_Far" if far else ""), family)
    physical = 0
    for status in ("Call", "Owner"):
        data = _haul(resident, M.Translation(joints[status].pos))
        actor = _bvh(data)
        for key in ("Frame", "Cargo", "Canopy"):
            _clear(actor, equipment[key], f"{name} {status} {model} vs {key}")
        equipment[status] = actor
    movement = []
    sockets = []
    for t in np.linspace(-1, 1, 37):
        poses = _devices(joints, index, t)
        bodies = equipment.copy()
        for key, pose in poses.items():
            part = joints[key]
            test = part.tree(pose)
            for k, tree in bodies.items():
                _clear(test, tree, f"{name} {key} against {k} t={t:.2f}")
                physical += 1
            points = part.points(pose)
            movement.append(points)
            bodies[key] = test
        grip = joints["Grip"]
        sockets.append(tuple(poses[grip.owner] @ V(grip.pos)))
    envelope = bounds(np.concatenate(movement))
    require(envelope[0][1] > 0.78 and envelope[1][1] < 1.907, name + " operation clearance")
    print(f"FIT {name} with {model} at both marks. {physical} group pairs. {envelope}")
    return {"grip": bounds(np.asarray(sockets)), "envelope": envelope, "checks": physical}


def main() -> None:
    catalogue = {}
    fitting = {}
    for stem in MODELS_TO_CHECK:
        near = None
        for far in (False, True):
            name = stem + ("_Far" if far else "")
            require((ART / (name + ".blend")).is_file(), "Missing original " + name)
            joints = read(EXPORTS / (name + ".wpm"))[1]
            if near is not None:
                require(set(near) == set(joints), name + " LOD node drift")
                for node, part in joints.items():
                    origin = near[node]
                    require(
                        part.owner == origin.owner and np.allclose(part.pos, origin.pos), name + " " + node
                    )
                require(
                    sum(len(q.faces) for q in joints.values()) < catalogue[stem]["triangles"] * 0.52,
                    name + " LOD density",
                )
            else:
                near = joints
            summary = geometry(name, joints)
            catalogue[name] = summary
            if stem == "HarbourHall":
                fitting[name] = _check_hall(joints, summary)
                if not far:
                    fitting[name].update(_check_office(joints))
            else:
                fitting[name] = _check_stall(joints, int(stem[-1]), far, summary)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "bounds.json").write_text(
        json.dumps({"assets": catalogue, "checks": fitting}, indent=2) + "\n", encoding="utf-8"
    )
    print(f"PORTS CHECKED {len(catalogue)} assets {sum(q['bytes'] for q in catalogue.values())} bytes")


if __name__ == "__main__":
    main()
