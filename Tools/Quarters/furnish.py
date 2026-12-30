"""Give the original guest furnishings independent, floor-centred pivots."""
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ArtSource" / "TrailKit" / "Bedroom.blend"
DEST = ROOT / "ArtSource" / "Quarters" / "NightRoom.blend"

PIVOTS = {
    "Cupboard": (2.45, 3.12, 0),
    "Library": (-2.45, 3.12, 0),
    "Writing": (-2.62, .25, 0),
    "Cherry": (3.118, .175, 0),
    "Tripod": (3.148, -1.55, 0),
}


def group(obj):
    """Keep complete tools on their owner's table, including scraps of paper."""
    if obj.name.startswith("Tea "):
        return "Tripod"
    if obj.name.startswith(("Cherrywood", "Fluted ends", "Feather bed", "Patchwork", "House shoes")):
        return "Cherry"
    center = sum((Vector(v) for v in obj.bound_box), Vector()) * .125
    if center.y > 2.3:
        return "Cupboard" if center.x > 0 else "Library"
    if center.x < -1.3:
        return "Writing"
    raise ValueError((obj.name, tuple(center)))


def main():
    bpy.ops.wm.open_mainfile(filepath=str(SOURCE), load_ui=False, use_scripts=False)
    collection = bpy.context.scene.collection
    pivots = {}
    for name, at in PIVOTS.items():
        root = bpy.data.objects.new("WP_" + name, None)
        root.empty_display_size = .14
        collection.objects.link(root)
        root.location = at
        pivots[name] = root
    bpy.context.view_layer.update()
    count = Counter()
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH" and obj.name != "WP_Bed":
            continue
        name = group(obj) if obj.type == "MESH" else "Cherry"
        count[name] += 1
        if obj.parent:
            raise ValueError(f"{obj.name} is already parented")
        world = obj.matrix_world.copy()
        obj.parent = pivots[name]
        obj.matrix_world = world
    if count["Cherry"] != 6 or count["Tripod"] != 3 or count["Writing"] < 6:
        raise ValueError(count)
    bpy.context.view_layer.update()
    DEST.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(DEST), check_existing=False, compress=True)
    print("QUARTERS", dict(count))


if __name__ == "__main__":
    main()
