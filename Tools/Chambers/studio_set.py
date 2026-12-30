"""Generate individual editable Blender sources and optional posed renders."""
from __future__ import annotations

import argparse
from math import acos, atan2, cos, hypot, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE)] + [str(HERE.parent / d) for d in ("Characters", "Joinery", "Hearth", "Belfry")]
import atelier
import studio
from build import expose_glow
from finish import wear
from lanterns import ferry_mirror
from ledger import keeper_desk
from cellar import cooper_stand, supper_tray
from toolroom import grindstone, muster_rack, rivet_hammer

SCULPTS = (grindstone, muster_rack, cooper_stand, keeper_desk, ferry_mirror, rivet_hammer, supper_tray)
ROOT = HERE.parents[1]
OUT = ROOT / "ArtSource/Chambers"
REVIEW = ROOT / ".local/chambers"


def _center():
    bounds = [(min(vs), max(vs)) for vs in zip(*(v for p in atelier.PARTS for v in p.verts))]
    shift = Vector([(lo + hi) * .5 if i != 2 else lo for i, (lo, hi) in enumerate(bounds)])
    for part in atelier.PARTS:
        part.verts = [Vector(v) - shift for v in part.verts]
    for key, (obj, pos) in atelier.PIVOTS.items():
        if key == "Frame":
            continue
        if obj.parent == atelier.PIVOTS["Frame"][0]:
            obj.location -= shift
        atelier.PIVOTS[key] = obj, pos - shift


def _save(name):
    if name != "RivetHammer":
        _center()
        if name != "SupperTray":
            wear()
    atelier.finish(name, False)
    low, high = (Vector([fn(a) for a in zip(*(v for p in atelier.PARTS for v in p.verts))])
                 for fn in (min, max))
    focus = (low + high) * .5
    width, depth, height = high - low
    span = max(width + .399 * depth, depth + .261 * width, height + .43 * depth)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and obj.data.validate(verbose=True):
            raise ValueError(f"Invalid mesh for {name}/{obj.name}")
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active.region_3d
            view.view_distance = 1.511 * span
            view.view_location = focus
            view.view_rotation = Vector((-.496, 1, -.467)).to_track_quat("-Z", "Y")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    return focus, span


def _joint(key):
    return atelier.PIVOTS[key][0]


def work_stone(angle):
    # Two circles determine the toe position for a fixed-length connecting rod.
    dx = .443 - .061 * cos(angle)
    dz = .589 - .061 * sin(angle)
    distance = hypot(dx, dz)
    pedal = atan2(dz, dx) - acos((distance**2 + .382**2 - .589**2) / (.764 * distance))
    _joint("Wheel").rotation_euler.y = angle
    _joint("Pedal").rotation_euler.y = pedal
    bpy.context.view_layer.update()
    pin = _joint("Pin").matrix_world.translation
    toe = _joint("Toe").matrix_world.translation
    _joint("Link").location = pin
    _joint("Link").rotation_euler.y = atan2(pin.x - toe.x, pin.z - toe.z)


def _study(name, size, focus, span):
    studio.CHECKS = REVIEW
    studio.studio()
    bpy.context.scene.cycles.samples = 6
    if name == "RivetHammer":
        for o in bpy.context.scene.objects:
            if o.type == 'MESH' and not o.parent:
                o.location.z = -.162
    expose_glow()
    tilt = .694 if name in ("RivetHammer", "SupperTray") else .379
    yaw = 1.061 if name == "RivetHammer" else .334
    studio.photograph(name, yaw, focus.z, span * 1.077, tilt, size, 1, focus.xy)
    studio.photograph(name + "-back", -2.615, focus.z, span * 1.098, .41, size, 1, focus.xy)
    if name == "FerryMirror":
        _joint("Mirror").rotation_euler.x = radians(-8)
        _joint("Lid").rotation_euler.x = radians(-103)
        studio.photograph(name + "-repair", -.225, .987, 1.917, .511, size, 1.42, (0, -.116))
    if name == "KeeperDesk":
        _joint("Secret").location.y -= .336
        studio.photograph(name + "-key", .333, .333, 1.011, .811, size, 1.122, (.519, -.55))
        studio.photograph(name + "-journal", -.057, .899, 2.114, 1.209, size, 1.511, (0, -.081))
    if name == "CooperStand":
        _joint("Tap").rotation_euler.z = radians(-84)
        _joint("Keg").location.z += .003
        _joint("Keg").location.y -= .387
        studio.photograph(name + "-travel", -.506, .843, 2.588, .525, size, 1.024)
    if name == "Grindstone":
        work_stone(radians(94))
        studio.photograph(name + "-drive", -.21, .498, 1.499, .256, size, 1.143, (-.356, -.057))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("names", nargs="*")
    parser.add_argument("--pictures", action="store_true")
    parser.add_argument("--size", type=int, default=704)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    names = {fn.__name__.title().replace("_", "") for fn in SCULPTS}
    if not 192 <= args.size <= 4096 or set(args.names) - names:
        parser.error(f"Choose from {sorted(names)}, size 192 through 4096")
    OUT.mkdir(exist_ok=True, parents=True)
    for sculpt in SCULPTS:
        name = sculpt.__name__.title().replace("_", "")
        if args.names and name not in args.names:
            continue
        atelier.reset()
        atelier.pivot("Frame", (0, 0, 0))
        sculpt()
        focus, span = _save(name)
        if args.pictures:
            _study(name, args.size, focus, span)


if __name__ == "__main__":
    main()
