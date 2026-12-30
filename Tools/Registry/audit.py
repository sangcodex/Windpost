"""Check delivered geometry after quantisation, in Unity metres, using local triangle queries."""

from __future__ import annotations

import json
import sys
from collections import Counter
from math import radians
from pathlib import Path

import numpy as np
from mathutils import Matrix, Vector

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from nib import CLERK, GRIP, PAGE, TIP, writing
from packed import MODELS, Section, bake, read

ROOT = HERE.parents[1]
ART = ROOT / "ArtSource/Registry"
OUT = ROOT / ".local/registry"
TRADE = tuple(f"Badge{i}" for i in range(1, 7))
DRAWERS = tuple(f"Drawer{i}" for i in range(1, 7)) + ("Secret",)
Assembly = dict[str, Section]


def require(ok, msg: str) -> None:
    if not ok:
        raise ValueError(msg)


def bounds(v):
    return [row.astype(float).round(6).tolist() for row in (v.min(axis=0), v.max(axis=0))]


def geometry(name: str, joints: Assembly) -> dict:
    codes = Counter()
    materials = {v: k for k, v in bake.JOBS.items()}
    total = verts = 0
    shade = []
    info = {}
    for key, unit in joints.items():
        n = len(unit.vertices)
        total += len(unit.faces)
        verts += n
        entry = {
            "origin": unit.pos.astype(float).round(6).tolist(),
            "parent": unit.owner,
            "triangles": len(unit.faces),
        }
        info[key] = entry
        require(np.isfinite(unit.pos).all(), name + "/" + key + " pivot")
        if not n:
            continue
        where = name + "/" + key
        entry["bounds"] = bounds(unit.xyz)
        require(unit.faces.max() < n and np.isfinite(unit.xyz).all(), where + " mesh")
        normals = unit.vertices["normal"].astype(float) / 32767
        require(np.allclose(np.linalg.norm(normals, axis=1), 1, atol=0.0001), where + " normals")
        require(np.isfinite(unit.vertices["grain"]).all(), where + " grain")
        surfaces = unit.vertices["color"][unit.faces, 3]
        require((surfaces == surfaces[:, 0:1]).all(), where + " material mismatch")
        for ident, count in zip(*np.unique(surfaces[:, 0], return_counts=True), strict=True):
            require(
                ident in materials and (ident != 0 or key in ("Head", "Blink")), where + " missing material"
            )
            codes[materials[ident]] += int(count)
        shade.append(unit.vertices["ao"].min())
        a, b, c = unit.xyz[unit.faces].astype(float).transpose(1, 0, 2)
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        require(area.min() > 1e-12, where + " degenerate face")
        if key == "HandR" or name == "Quill":
            a, b, c = (unit.xyz[unit.faces] - unit.pos).astype(float).transpose(1, 0, 2)
            require(np.sum(a * np.cross(b, c)) > 0, where + " inward grip")
    require(name.endswith("_Far") or min(shade) < 255, name + " missing AO")
    lo, hi = bounds(np.concatenate([unit.xyz for unit in joints.values()]))
    size = np.round(np.subtract(hi, lo), 6).tolist()
    print(f"CHECKED {name} {total} triangles {verts} vertices {lo}..{hi}")
    return {
        "triangles": total,
        "vertices": verts,
        "min": lo,
        "max": hi,
        "size": size,
        "materials": codes,
        "joints": info,
        "bytes": (MODELS / (name + ".wpm")).stat().st_size,
    }


def check_chest(joints: Assembly, summary: dict) -> None:
    require(np.allclose(summary["size"], [3.45, 2.2, 0.86], atol=0.0001), "Cabinet extent")
    fixed = joints["Frame"].tree()
    require(joints["Receipt"].owner == "Secret", "Detached letter socket")
    for name in DRAWERS:
        slide = joints[name]
        require(slide.owner == "Frame", name + " parent")
        a, b = bounds(slide.xyz)
        for other in DRAWERS:
            if name == other:
                continue
            c, d = bounds(joints[other].xyz)
            require(any(a[i] > d[i] or b[i] < c[i] for i in range(2)), name + " against " + other)
        for dist in np.linspace(0, 0.32, 17):
            hits = fixed.overlap(slide.tree(Matrix.Translation((0, 0, dist))))
            if hits:
                bad = slide.xyz[slide.faces[np.unique([b for a, b in hits])]].reshape(-1, 3)
                raise ValueError(f"{name} at {dist:.3f} touches case {bounds(bad)}")
    print(
        f"DRAWERS 7 x 17 casts. Fully extended outer edge {max(joints[k].xyz[:, 2].max() for k in DRAWERS) + 0.32:.4f}"
    )


def check_pier(name: str, joints: Assembly, summary: dict) -> None:
    xyz = joints["Frame"].xyz
    require(
        np.allclose([summary["min"], summary["max"]], [[-1.5, -4, 0], [1.5, 0.302, 6]]), name + " footprint"
    )
    tree = joints["Frame"].tree()
    # Cast across each plank from the centreline up to the edge of the berth.
    for i in range(22):
        z = (i + 0.5) * 6 / 22
        width = 1.474 if 1.65 < z < 5 else 0.908
        for x in np.linspace(-width, width, 41):
            hit = tree.ray_cast((x, 2.2, z), (0, -1, 0))[0]
            require(hit is not None and abs(hit.y) < 0.009, name + f" walkway {x} {z} {hit}")
    fittings = xyz[xyz[:, 1] > 0.025]
    free = fittings[(fittings[:, 2] > 1.65) & (fittings[:, 2] < 5)]
    require(not len(free), name + " exposed side obstruction")
    require(np.allclose(joints["BoardL"].pos, (-1.42, 0, 3.333)), name + " left")
    require(np.allclose(joints["BoardR"].pos, (1.42, 0, 3.333)), name + " right")
    print(f"DECK {name} 902 positions, minimum centre passage {2 * np.abs(fittings[:, 0]).min():.4f}m")


def check_sign(name: str, joints: Assembly, summary: dict) -> None:
    sizes = []
    for key in TRADE:
        piece = joints[key]
        require(
            np.allclose(piece.pos, (0, 1.576, 0)) and piece.owner == "Frame", name + "/" + key + " centre"
        )
        sides = piece.xyz[piece.faces][:, :, 2].mean(axis=1)
        require(np.count_nonzero(sides < 0) == np.count_nonzero(sides > 0), name + "/" + key + " faces")
        radial = np.linalg.norm(piece.xyz[:, :2] - piece.pos[:2], axis=1)
        require(radial.max() < 0.467, name + "/" + key + " loose rim")
        sizes.append(len(joints["Frame"].faces) + len(piece.faces))
    summary["visibleTriangles"] = sizes
    print(f"PLAQUE {name} single badge active {sizes}")


def check_actor(summary: dict) -> None:
    courier = read(MODELS.parent / "Characters/Courier.wpm")[1]
    ledger = read(MODELS / "ClerkDesk.wpm")[1]
    quill = read(MODELS / "Quill.wpm")[1]
    require(np.allclose(ledger["Clerk"].pos, CLERK), "Clerk position")
    require(np.allclose(quill["Tip"].pos, TIP), "Quill tip")
    desk = ledger["Frame"].tree()
    for delta in np.linspace(0, 0.055, 15):
        press = ledger["Stamp"].tree(Matrix.Translation((0, -delta, 0)))
        require(not press.overlap(desk), f"Blocked stamp at {delta}")
    stamp_target = Vector(ledger["Seal"].pos) - Vector((0, 0.055, 0))
    require(desk.find_nearest(stamp_target)[3] < 0.0005, "Stamp does not reach paper")
    for key in ("TollTaker", "TollTaker_Far"):
        joints = read(MODELS / (key + ".wpm"))[1]
        require(set(joints) == set(courier), key + " joints")
        for k, orig in courier.items():
            now = joints[k]
            require(
                orig.owner == now.owner and np.allclose(orig.pos, now.pos, atol=1e-6),
                key + "/" + k + " hierarchy",
            )
            require(bool(len(orig.vertices)) == bool(len(now.vertices)), key + "/" + k + " geometry")
        require(summary[key]["triangles"] < (16000 if key.endswith("_Far") else 100000), key + " density")
        require(
            np.allclose(summary[key]["size"], summary["TollTaker"]["size"], atol=0.015), key + " silhouette"
        )
        check_writing(key, joints, desk, quill)


def angles(x: float, y: float, z: float) -> Matrix:
    return (
        Matrix.Rotation(radians(y), 4, "Y")
        @ Matrix.Rotation(radians(x), 4, "X")
        @ Matrix.Rotation(radians(z), 4, "Z")
    )


def check_writing(name: str, joints: Assembly, desk, quill: Assembly) -> None:
    socket = Matrix.Translation(Vector(joints["HandR"].pos) + GRIP)
    errors = []
    tips = []
    clearances = []
    fixed = {}
    for lift in (0, 4):
        for yaw in np.linspace(4, 16, 13):
            moves = {"Spine": Matrix.Translation(CLERK)}
            for key, turn in writing(yaw, lift).items():
                anchor = Vector(joints[key].pos)
                moves[key] = (
                    moves[joints[key].owner]
                    @ Matrix.Translation(anchor)
                    @ angles(*turn)
                    @ Matrix.Translation(-anchor)
                )
            mount = moves["HandR"] @ socket
            pen = quill["Frame"].tree(mount)
            nib = mount @ Vector(quill["Tip"].pos)
            hits = desk.overlap(pen)
            if lift:
                require(not hits and nib.y > PAGE + 0.008, name + " pen lift")
            else:
                require(hits, name + " nib floats")
                faces = [b for a, b in hits]
                near = quill["Frame"].points(mount)[quill["Frame"].faces[faces]]
                require(
                    near[:, :, 1].max() < PAGE + 0.006 and near[:, :, 1].min() > PAGE - 0.00025,
                    name + " nib",
                )
                tips.append(tuple(nib))
                errors.append(abs(nib.y - PAGE))
            for joint, pose in moves.items():
                unit = joints[joint]
                if joint in ("Head", "Spine"):
                    if joint not in fixed:
                        fixed[joint] = unit.tree(pose)
                    tree = fixed[joint]
                else:
                    tree = unit.tree(pose)
                require(not tree.overlap(pen), f"{name} {joint} at {yaw} pierced by quill")
                require(not tree.overlap(desk), f"{name} {joint} at {yaw} penetrates desk")
                if yaw == 4 and not lift and joint in ("HandR", "HandL"):
                    target = pen if joint == "HandR" else desk
                    gap = min(target.find_nearest(Vector(v))[3] for v in unit.points(pose))
                    require(gap < 0.003, name + " " + joint + f" {gap} gap")
                    clearances.append(round(gap, 6))
    print(
        f"WRITE {name} 13 contacts and 13 lifts. Nib {bounds(np.array(tips))} height error {max(errors):.8f}m hand clearances {clearances}"
    )


def check_berths(summary: dict) -> None:
    # Collide against the shipping yawl with oars stowed as in LanternYawl.HandleOars.
    ship = read(MODELS.parent / "Seafolk/LanternYawl.wpm")[1]
    xyz = np.concatenate([part.xyz for part in ship.values()])
    width = 0
    for pitch in (-2, 0, 2):
        for yaw in (-4, 0, 4):
            for roll in (-4, 0, 4):
                axis = np.array(angles(pitch, yaw, roll)[0][:3])
                width = max(width, float(np.abs(xyz @ axis).max()))
    require(width < 0.9, "Folded oars hit the landing")
    print(f"SKIFF 27 orientations. Ship X at +/-2.4, min width to deck {2.4 - 1.5 - width:.5f}")

    sign = read(MODELS / "BerthSign.wpm")[1]
    spot = Matrix.Translation((-0.977, 0.005, 1.18))
    parts = read(MODELS / "LedgerPier.wpm")[1]
    structure = parts["Frame"].tree()
    boards = sign["Frame"].points(spot)
    require(not structure.overlap(sign["Frame"].tree(spot)), "Sign intersects wharf")
    require(boards[:, 0].min() > -1.5, "Sign overhang")
    widths = []
    for i in range(1, 7):
        key = f"Freight{i}"
        here = Matrix.Translation((0.9, 0.005, 1.235)) @ angles(0, 180, 0)
        for item in (key, key + "_Far"):
            freight = read(MODELS / (item + ".wpm"))[1]
            require(set(freight) == {"", "Frame", "Load", "Seal"}, item + " pivots")
            require(np.allclose(freight["Load"].pos, (0, 0.108, 0)), item + " lift")
            w, h, d = summary[item]["size"]
            require(
                w <= 1.18 and d <= 1.14 and h <= 1.18 and summary[item]["min"][1] == 0, item + " bounds"
            )
            require(
                summary[item]["triangles"] < (2600 if item.endswith("_Far") else 14300), item + " density"
            )
            for part in (freight["Frame"], freight["Load"]):
                require(not structure.overlap(part.tree(here)), item + " catches fitting")
                points = part.points(here)
                require(
                    points[:, 0].max() < 1.5 and points[:, 2].max() < 1.68, item + " obstructs boarding"
                )
                widths.append(points[:, 0].min() - boards[:, 0].max())
    require(min(widths) > 0.8, "Undersize single passage")
    print(f"PIER 12 crates on deck. Straight passage at x=-0.07 width {min(widths):.5f}")


def main() -> None:
    summary = {}
    for src in sorted(ART.glob("*.blend")):
        name = src.stem
        model = MODELS / (name + ".wpm")
        _, joints = read(model)
        item = geometry(name, joints)
        summary[name] = item
        if name == "HarbourRegister":
            check_chest(joints, item)
        elif name.startswith("LedgerPier"):
            check_pier(name, joints, item)
        elif name.startswith("BerthSign"):
            check_sign(name, joints, item)
    require(
        len(summary) == 21 and set(summary) == {p.stem for p in MODELS.glob("*.wpm")}, "Registry inventory"
    )
    check_berths(summary)
    check_actor(summary)
    print(f"REGISTRY_OK {len(summary)} models {sum(i['bytes'] for i in summary.values())} bytes")
    OUT.mkdir(exist_ok=True, parents=True)
    (OUT / "bounds.json").write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
