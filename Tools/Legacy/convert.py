"""Convert one Windpost v1 Godot save to a new desktop Unity town JSON file."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

SCALE = 1.16
KINDS = ("Cottage Court PostOffice Windmill Cherry Birch Fir Willow Bush Hydrangea "
         "Meadow Daisies Lupine RockA MossStone Bench Postbox Lamp Fence Well Pot Dock Waterwheel").split()
OLD = {
    "house": KINDS[:4], "tree": ["Cherry", "Fir", "Willow"],
    "flowers": ["Daisies", "Meadow", "Lupine"], "rock": ["RockA"],
    "bench": ["Bench"], "post": ["Postbox"], "lamp": ["Lamp"], "fence": ["Fence"],
    "well": ["Well"], "pot": ["Pot"], "dock": ["Dock"],
}
NATIVE = {
    "tree": (.86, .86), "flowers": (.64, .64), "rock": (1.35, 1.13), "bench": (2.06, .71),
    "post": (.69, .62), "lamp": (.39, .39), "well": (2., 2.), "pot": (.59, .59), "dock": (2.85, 6.2),
}
ACTORS = ["Orange", "Florist", "Baker", "Keeper", "Visitor"]
VOYAGE = ["", "inbound", "land", "explore", "return", "board", "outbound"]


def decode(source, engine):
    with tempfile.TemporaryDirectory(prefix="windpost-") as work:
        folder = Path(work)
        shutil.copyfile(source, folder / "source.bin")
        shutil.copyfile(Path(__file__).with_name("decode.gd"), folder / "decode.gd")
        (folder / "project.godot").write_text('config_version=5\n[application]\nconfig/name="WindpostImport"\n')
        result = subprocess.run(
            [engine, "--headless", "--log-file", str(folder / "engine.log"), "--quit-after", "2",
             "--script", "decode.gd"], cwd=folder, capture_output=True, timeout=90,
            env={**os.environ, "HOME": work, "XDG_DATA_HOME": work, "XDG_CONFIG_HOME": work, "XDG_CACHE_HOME": work},
        )
        output = folder / "decoded.json"
        if result.returncode or not output.is_file() or b"ERROR:" in result.stderr:
            raise ValueError("Expected a complete Windpost version 1 Godot save.")
        return json.loads(output.read_text(encoding="utf-8"))


def vec(x, y):
    return {"x": round(x, 6), "y": round(y, 6)}


def position(point):
    x, z = point
    if max(abs(x), abs(z)) > 34:
        raise ValueError("A map coordinate is outside the old island.")
    return vec(-x * SCALE, z * SCALE)


def lot(o):
    key = o["kind"]
    variant = int(o["variant"])
    kinds = OLD[key]
    name = kinds[variant % len(kinds)]
    angle = -math.degrees(o["rot"])
    x, z = -o["x"] * SCALE, o["z"] * SCALE
    if key == "dock":
        # Leave the landward edge at the same point despite the longer pier.
        advance = (NATIVE[key][1] - o["d"] * SCALE) * .5
        x += math.sin(math.radians(angle)) * advance
        z += math.cos(math.radians(angle)) * advance
    size = NATIVE.get(key, (o["w"] * SCALE, o["d"] * SCALE))
    if max(abs(x), abs(z)) >= 40.5 or min(size) <= 0:
        raise ValueError(f"Out-of-bounds lot {o['id']}")
    paint = o["paint"]
    dye = [2, 1, 4, 3, 5][paint % 5] if key == "house" else 0
    if name == "Windmill" and paint % 5 == 2:
        dye = 0
    return {"id": o["id"], "born": o["born"], "natural": o["born"] < 0,
            "dye": dye, "variant": paint % 2 if key == "tree" else variant,
            "kind": KINDS.index(name), "at": vec(x, z), "size": vec(*size), "yaw": round(angle, 5)}


def stroke(line, ink):
    points = line["points"]
    width = line["width"] * SCALE
    if not points or not .05 <= width <= 30:
        raise ValueError(f"Invalid stroke {line['id']}")
    samples = [position(points[0])]
    for a, b in zip(points, points[1:]):
        position(b)
        # Keep every source bend, filling intervals wider than the Unity grid.
        n = math.ceil(math.dist(a, b) * SCALE / .31)
        for j in range(1, n + 1):
            samples.append(position([a[i] + (b[i] - a[i]) * j / n for i in (0, 1)]))
    return {"id": line["id"], "ink": ink, "width": round(width, 5), "style": 0, "points": samples}


def actor(i, data, perch):
    route = [position(p) for p in data[3]] if len(data) >= 6 else []
    return {"key": ACTORS[i], "at": position(data[:2]), "heading": -math.degrees(data[2]),
            "route": route, "next": max(0, min(len(route), data[4])) if route else 0,
            "pause": max(data[5], 0.) if len(data) >= 6 else 0.,
            "seat": max(perch, 0) if i == 0 else 0, "carrying": False}


def residents(state):
    saved = state.get("actors", [])
    people = [actor(i, a, state.get("perch", 0)) for i, a in enumerate(saved[:4])]
    if len(saved) > 4 and state.get("dock", -1) > 0 and state.get("voyage"):
        mode = state["voyage"]
        passage, shore = state["passage"], state["shore_time"]
        t = {"inbound": 1 - passage, "land": shore, "board": 1 - shore, "outbound": passage}.get(mode, 0.)
        # The new boat animation applies smoothstep to the stored fraction.
        progress = .5 - math.sin(math.asin(1 - 2 * max(0., min(1., t))) / 3)
        guest = actor(4, saved[4], 0)
        guest.update(stage=VOYAGE.index(mode), elapsed=state.get("time", 0.), seat=state["dock"],
                     distance=progress, delay=max(0., shore) if mode == "explore" else 0.)
        people.append(guest)
    return people


def town(record):
    data, terrain = record["content"], record["rock"]
    plan = data["map"]
    if data["shape"] not in range(3) or data["season"] not in range(4) or data["day"] < 1 or not 0 <= data["hour"] < 24:
        raise ValueError("Invalid island layout, season, day or hour.")
    if len(terrain) != 225 * 225 or len(plan["items"]) > 10000 or sum(len(plan[k]) for k in ("roads", "rivers", "edits")) > 10000:
        raise ValueError("World size is outside the supported Unity save format.")
    lots = [lot(o) for o in plan["items"]]
    lines = [stroke(s, 3 if s["amount"] > 0 else 4) for s in plan["edits"]]
    lines.extend(stroke(s, 2 if len(s["points"]) == 1 else 1) for s in plan["rivers"])
    lines.extend(stroke(s, 0) for s in plan["roads"])
    ids = [item["id"] for item in lots + lines]
    if any(not isinstance(i, int) or i < 1 for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("Map identifiers must be unique positive integers.")
    view = data.get("view", {})
    pivot = view.get("pivot", [0, 0, 0])
    neighbors = data.get("neighbors", {})
    mail = [{"day": m["day"], "season": m["season"], "house": m["id"], "trees": m["trees"],
             "kind": m["kind"], "hour": m["hour"], "distance": m["meters"],
             "read": m["read"], "crossed": m["crossed"]} for m in data.get("letters", [])]
    return {
        "version": 2, "layout": data["shape"], "seed": data["seed"],
        "serial": max(data["next_id"], max(ids, default=0) + 1), "season": data["season"],
        "day": data["day"], "hour": data["hour"], "affinity": neighbors.get("affinity", 0),
        "starter": any(o["kind"] == 2 and o["id"] == 1 for o in lots), "weather": 0, "lamp": False,
        "saved": record.get("stamp", "").replace(" ", "T"), "focus": position((pivot[0], pivot[2])),
        "heading": round(-math.degrees(view.get("yaw", .38)), 5),
        "elevation": min(83., max(9., math.degrees(view.get("pitch", .55)))),
        "zoom": min(107., max(8.2, view.get("radius", 49.) * SCALE)),
        "spawn": position(data.get("spawn", [-3.3, 5.5])),
        "legacyRock": terrain, "map": {"lots": lots, "strokes": lines}, "mail": mail, "actors": residents(neighbors),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path, help="A Godot bayN.bin or bayN.bin.bak")
    p.add_argument("output", type=Path, help="A new .json file, e.g. Imported-1.json")
    p.add_argument("--godot", default=shutil.which("godot") or shutil.which("godot4") or "godot")
    args = p.parse_args()
    dest = args.output.expanduser()
    if dest.suffix.lower() != ".json" or dest.name.casefold().startswith("slot-"):
        p.error("Use a new .json file. Native Unity slots are reserved.")
    if dest.exists() or dest.is_symlink():
        p.error("The destination already exists. Nothing was changed.")
    try:
        result = town(decode(args.source.expanduser(), args.godot))
        content = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        with dest.open("x", encoding="utf-8") as handle:
            handle.write(content)
    except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError, subprocess.SubprocessError) as exc:
        p.error(f"Could not convert save: {exc}")
    print(f"Created {dest} (lots={len(result['map']['lots'])}, strokes={len(result['map']['strokes'])}, mail={len(result['mail'])}).")


if __name__ == "__main__":
    main()
