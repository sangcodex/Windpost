"""Reopen WPM3 actors and test their counter work, handoff, greeting, and leg clearance."""

from __future__ import annotations

import json
import sys
from itertools import product
from math import tau
from pathlib import Path

import numpy as np
from mathutils import Matrix as M
from mathutils import Vector as V

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "Ports"), str(HERE.parent / "Registry")]

import audit
from audit import Assembly, bounds, geometry, require
from fitments import CARGO
from packed import MODELS
from posture import BEATS, GRIP, SIDE, device, greeting, mount, recess, site, skeleton, worker
from verify_port import _bvh, _clear, _haul, _model, _walk

ROOT = HERE.parents[1]
ART = ROOT / "ArtSource/Trades"
OUT = ROOT / ".local/trades"
EXPORTS = MODELS.parent / "Trades"
audit.MODELS = EXPORTS
CABIN = (-1.625, -0.161, -0.765), (0.71, 1.819, -0.032)
LIMBS = ("ArmL", "ElbowL", "HandL", "ArmR", "ElbowR", "HandR")
SAMPLES = 33


def guard_actor(actor: Assembly, name: str, reference: Assembly, far: bool, metrics: dict) -> None:
    require(actor.keys() == reference.keys() and len(actor) == 21, name + " Person contract")
    for k, part in actor.items():
        other = reference[k]
        require(
            part.owner == other.owner and np.allclose(part.pos, other.pos), name + "/" + k + " hierarchy"
        )
        require(bool(len(part.faces)) == bool(len(other.faces)), name + "/" + k + " mesh")
    require(np.allclose(actor["HandR"].pos, SIDE), name + " grip rest")
    require(abs(metrics["min"][1]) < 0.002, name + " heel datum")
    require(1.535 < metrics["size"][1] < 1.673, name + " adult height")
    require(metrics["triangles"] < (16200 if far else 81000), name + " triangle budget")


def grip(actor, tool, name):
    mesh = tool["Frame"].tree(M.Translation(SIDE + GRIP))
    _clear(mesh, actor["HandR"].tree(), name + " grip")
    gap = min(mesh.find_nearest(V(p))[3] for p in actor["HandR"].xyz)
    require(0.00025 < gap < 0.004, name + " grip spacing")
    return round(gap * 1000, 3)


def crew_outline(actor):
    return {
        k: np.array(list(product(*zip(*bounds(p.xyz), strict=True))))
        for k, p in actor.items()
        if len(p.faces)
    }


class Stand:
    """Only skip exact triangle queries in a box proven free of even candidate triangles."""

    def __init__(self, index: int, suffix: str):
        self.index = index
        self.tag = f"Stall{index}" + suffix
        self.stall = _model(self.tag, "Ports")
        self.call = self.stall["Call"].pos
        self.walls = {}
        for key in ("Canopy", "Frame"):
            part = self.stall[key]
            _walk((part.xyz, part.faces), *CABIN, self.tag + "/" + key)
            self.walls[key] = part.tree()
        cargo = _haul(_model(f"Freight{index}" + suffix), M.Translation(CARGO))
        _walk(cargo, *CABIN, self.tag + " loaded")
        self.walls["Freight"] = _bvh(cargo)

    def prepare(self, q: float, forward=True) -> dict:
        lift, pose = device(self.index, q, forward)
        turns = skeleton(self.stall, (0, lift, 0), pose)
        movers = {}
        for k in pose:
            part = self.stall[k]
            _walk((part.points(turns[k]), part.faces), *CABIN, self.tag + "/" + k)
            movers[k] = part.tree(turns[k])
        return self.walls | movers


def clear(mesh, area, where):
    for obstacle, tree in area.items():
        _clear(mesh, tree, where + " vs " + obstacle)


def corridor(actor, outline, area, turns, where):
    for k, box in outline.items():
        turn = turns[k]
        lo, hi = CABIN
        points = box @ np.array(turn.to_3x3()).T + np.asarray(turn.translation)
        if np.all(points > lo) and np.all(points < hi):
            continue
        points = actor[k].points(turn)
        if np.all(points > lo) and np.all(points < hi):
            continue
        clear(actor[k].tree(turn), area, where + "/" + k)


def hand_space(meshes: dict, context: str) -> None:
    for limb in LIMBS:
        for feature in ("Head", "Bag", "Scarf", "Spine"):
            if feature == "Spine" and limb.startswith("Arm"):
                continue
            _clear(meshes[limb], meshes[feature], context + " " + limb + "-" + feature)


def trial(i, actor, tool, q, area, where, head=None):
    pose = worker(i, q)
    if head is not None:
        pose["Head"] = head
    turns = skeleton(actor, site(i), pose)
    body = {k: p.tree(turns[k]) for k, p in actor.items() if len(p.faces)}
    for name, mesh in body.items():
        clear(mesh, area, where + "/" + name)
    hand_space(body, where)
    socket = mount(turns)
    item = tool["Frame"]
    held = item.tree(socket)
    clear(held, body, where + " tool against actor")
    clear(held, area, where + " tool")
    dest = ("Device", "Frame", "Device", "Device", "Device", "PanR")[i - 1]
    wrist = turns["HandL"] @ V(actor["HandL"].pos)
    points = item.points(socket)
    gap, index = min((area[dest].find_nearest(V(p))[3], k) for k, p in enumerate(points))
    return {
        "q": round(float(q), 5),
        "grip": [round(float(v), 6) for v in socket.translation],
        "leftWrist": [round(float(v), 6) for v in wrist],
        "tip": [round(float(v), 6) for v in socket @ V(tool["Tip"].pos)],
        "closest": [round(float(v), 6) for v in points[index]],
        "nearestVertexMm": round(gap * 1000, 3),
    }


def station(booth, actor, tool, label):
    i = booth.index
    tests = []
    for q in np.linspace(-1, 1, SAMPLES):
        where = f"{label} work {q:.4f}"
        area = booth.prepare(q)
        tests.append(trial(i, actor, tool, q, area, where))
        if i in (2, 4):
            # Wheel speed and shoulder oscillation need not be phase locked.
            trial(i, actor, tool, -1, area, where + " lowered")
        if i == 5:
            trial(i, actor, tool, q, booth.prepare(q, False), where + " reverse")
        if q in (-1, 0, 1):
            for head in ((-3, -25, -1), (0, 25, -1), (12, -25, -4), (12, 25, -4), (8, 0, -1)):
                trial(i, actor, tool, q, area, where + " looking " + str(head), head)
    if i == 5 and not booth.tag.endswith("_Far"):
        hit = tests[SAMPLES // 2]
        require((V(hit["tip"]) - V(hit["closest"])).length < 0.001, label + " hammer mark")
    distances = [t["nearestVertexMm"] for t in tests]
    require(min(distances) < (43 if i == 2 else 17), label + " implement out of reach")
    print(f"WORK {label} nearest target samples {min(distances)}..{max(distances)} mm", flush=True)
    return tests


def transition(booth, actor, tool, label):
    i = booth.index
    checks = 0
    eyes = []
    outline = crew_outline(actor)
    for q in np.linspace(-1, 1, 5):
        area = booth.prepare(q)
        for place in ("Owner", "Call"):
            turns = skeleton(actor, booth.stall[place].pos, {})
            corridor(actor, outline, area, turns, label + " standing " + place)
        for phase in (*np.linspace(0, tau, 8, endpoint=False), None):
            for age in BEATS:
                point, pose = recess(i, booth.call, q, phase or 0, age, phase is None)
                turns = skeleton(actor, point, pose)
                tag = f"{label} age {age:.3f} stride {phase} q={q}"
                corridor(actor, outline, area, turns, tag)
                if age in (0.29, 0.311):
                    clear(tool["Frame"].tree(mount(turns)), area, tag + " tool")
                checks += 1
        # The customer sees the seller's face beyond the moving machinery.
        for x, y, z in ((-0.31, 1.563, 3.851), (-0.31, 2.43, 5.7), (-0.31, 3.2, 5.7), (-0.31, 1.943, 3.71)):
            eye = V((x, y, z))
            score = 0
            for dx, dy in product((-0.105, -0.07, 0, 0.07, 0.105), (1.156, 1.216, 1.286)):
                origin = V(booth.call) + V((dx, dy, 0.215))
                ray = eye - origin
                if not any(tree.ray_cast(origin, ray, ray.length)[0] for tree in area.values()):
                    score += 1
            eyes.append(score)
        for yaw in (-25, 0, 25):
            pose = greeting(q)
            pose["Head"] = (-3, yaw, -1)
            turns = skeleton(actor, booth.call, pose)
            meshes = {k: p.tree(turns[k]) for k, p in actor.items() if len(p.faces)}
            hand_space(meshes, label + f" greeting yaw={yaw} q={q}")
    require(min(eyes) >= 11, label + " obstructed face")
    print(f"ROUTE {label} {checks} poses, minimum {min(eyes)}/15 clear sightlines", flush=True)
    return {"samples": checks, "minClear": min(eyes)}


def ear_clearance(actor: Assembly, name: str) -> int:
    """Check the moving left forearm against the ear protectors and the broad rain hat."""
    arms = []
    for q in np.linspace(-1, 1, 9):
        pose = greeting(q)
        turns = skeleton(actor, (0, 0, 0), pose)
        arms.append((q, {k: actor[k].tree(turns[k]) for k in ("ArmL", "ElbowL", "HandL")}))
    tests = 0
    for pitch, yaw in product((-3, 0, 4, 8, 12), range(-25, 26, 5)):
        pose = greeting(0)
        pose["Head"] = (pitch, yaw, -1 if pitch <= 8 else -4)
        turns = skeleton(actor, (0, 0, 0), pose)
        head = actor["Head"].tree(turns["Head"])
        for q, limbs in arms:
            clear(head, limbs, f"{name} wave {q} gaze {pitch},{yaw}")
            tests += 1
    return tests


def test(i, reference):
    label = f"Owner{i}"
    use = f"Tool{i}"
    item = _model(use, "Trades")
    require(set(item) == {"", "Frame", "Tip"} and item["Tip"].owner == "Frame", use + " sockets")
    summary = {use: geometry(use, item)}
    require(summary[use]["triangles"] < 1600, use + " triangle budget")
    benches = [Stand(i, suffix) for suffix in ("", "_Far")]
    for suffix in ("", "_Far"):
        name = label + suffix
        actor = _model(name, "Trades")
        metrics = summary[name] = geometry(name, actor)
        guard_actor(actor, name, reference, bool(suffix), metrics)
        metrics["gripVertexMm"] = grip(actor, item, name)
        metrics["gazeSamples"] = ear_clearance(actor, name)
        metrics["checks"] = {}
        for bench in benches:
            pair = name + " / " + bench.tag
            metrics["checks"][bench.tag] = {
                "work": station(bench, actor, item, pair),
                "route": transition(bench, actor, item, pair),
            }
    delta = np.subtract(summary[label]["size"], summary[label + "_Far"]["size"])
    require(abs(delta).max() < 0.006, label + " mismatched extents")
    return summary


def main() -> None:
    reference = _model("TollTaker")
    report = {}
    for i in range(1, 7):
        report.update(test(i, reference))
    require(set(report) == {p.stem for p in ART.glob("*.blend")}, "Editable family mismatch")
    require(set(report) == {p.stem for p in EXPORTS.glob("*.wpm")}, "Baked family mismatch")
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "bounds.json").write_text(json.dumps(report, indent=2) + "\n")
    print(
        f"PASS {len(report)} WPM3 models and editable sources, {sum(v['bytes'] for v in report.values())} bytes"
    )


if __name__ == "__main__":
    main()
