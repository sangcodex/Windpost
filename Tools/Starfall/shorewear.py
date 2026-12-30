"""Surf kit cut directly into the dressed coastal cage. Dimensions in metres unless marked."""

from __future__ import annotations

from collections.abc import Callable
from math import cos, pi, sin

import bmesh
import bpy
from anatomy import ramp
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from tailor_cut import X, Y, Z, bind, disk, dye

Point = Vector
Pattern = Callable[[Vector], float]


def _shorts(point: Point, knight: bool) -> float:
    x, y, z = point
    # The seat and inside hem continue lower than the outside leg.
    side = ramp(0.067, 0.192, abs(x))
    high = (0.982 if knight else 0.967) + 0.036 * ramp(-0.09, 0.085, y) + 0.012 * side
    low = (0.655 if knight else 0.724) + 0.047 * side - 0.017 * ramp(0.015, 0.10, y)
    return min(high - z, z - low, 0.242 - abs(x))


def _wrap(point: Point) -> float:
    x, y, z = point
    # Scoop under the axilla, raise the front over the bust.
    front = ramp(-0.018, -0.123, y)
    top = 1.259 + (0.091 + 0.021 * sin(x * 18) ** 2) * front + 0.028 * ramp(0.018, 0.075, y)
    low = 1.194 - 0.012 * front - 0.006 * cos(37 * x)
    return min(top - z, z - low, 0.171 - abs(x))


def _ease(bm: bmesh.types.BMesh, knight: bool) -> None:
    # Regularize the cloth across anatomical creases; preserve the unclothed cage elsewhere.
    for v in bm.verts:
        x, y, z = v.co
        if _shorts(v.co, knight) > 0:
            seat = ramp(0.014, 0.083, y) * ramp(0.081, 0.012, abs(x))
            seat *= ramp(0.790, 0.884, z) * ramp(1.023, 0.93, z)
            v.co.y += seat * (0.018 if knight else 0.026)
        if not knight and _wrap(v.co) > 0:
            v.co.y -= 0.015 * ramp(0.070, 0.014, abs(x)) * ramp(-0.084, -0.130, y) * ramp(1.209, 1.268, z)
    # Smooth only the covered central seams. Don't blend across the leg openings.
    for _ in range(5):
        update = {}
        for v in bm.verts:
            x, y, z = v.co
            quality = ramp(0.805, 0.853, z) * ramp(0.973, 0.929, z) * ramp(0.127, 0.045, abs(x))
            if not knight:
                quality += ramp(1.190, 1.234, z) * ramp(1.356, 1.317, z) * ramp(-0.075, -0.113, y)
            if quality > 0:
                mean = sum((edge.other_vert(v).co for edge in v.link_edges), Vector()) / len(v.link_edges)
                update[v] = v.co.lerp(mean, 0.54 * quality)
        for v, point in update.items():
            v.co = point
    bm.normal_update()


def _divide(bm: bmesh.types.BMesh, cut: Pattern, distances: tuple[float, ...]):
    """Use signed seam allowance as the cut coordinate; preserve actual height on edges."""
    height = bm.verts.layers.float.new("ShoreHeight")
    for v in bm.verts:
        v[height] = v.co.z
        v.co.z = cut(v.co)
    for d in distances:
        bmesh.ops.bisect_plane(
            bm,
            geom=[*bm.verts, *bm.edges, *bm.faces],
            plane_co=(0.0, 0.0, d),
            plane_no=(0.0, 0.0, 1.0),
            dist=0.000005,
        )
    allowance = []
    for v in bm.verts:
        allowance.append(v.co.z)
        v.co.z = v[height]
    bm.verts.layers.float.remove(height)
    bm.normal_update()
    return dict(zip(bm.verts, allowance, strict=True))


def _finish(
    bm: bmesh.types.BMesh,
    fabric: int,
    trim: int,
    wave: int,
    ribbon: int,
    piping: int,
    cut: Pattern,
    torso: bool,
    knight: bool,
) -> None:
    distances = (
        (0.0, 0.0035, 0.009, 0.014, 0.018, 0.022) if torso else (0.0, 0.0035, 0.009, 0.014, 0.027, 0.032)
    )
    margin = _divide(bm, cut, distances)
    tint = bm.verts.layers.float_color["Tint"]
    for face in bm.faces:
        offset = sum(margin[v] for v in face.verts) / len(face.verts)
        if offset <= 0:
            continue
        x, y, z = face.calc_center_median()
        band = z < 1.222 - 0.012 * ramp(-0.018, -0.123, y) - 0.006 * cos(37 * x) if torso else z > 0.909
        material = fabric
        if offset < 0.0035:
            material = trim
        elif offset < 0.009:
            material = piping if band else wave
        elif offset < 0.014:
            material = trim
        elif band and offset < distances[4]:
            material = ribbon
        elif band and offset < distances[5]:
            material = wave
        face.material_index = material
    for v, offset in margin.items():
        if offset < -0.00001:
            continue
        x, y, z = v.co
        band = z < 1.222 - 0.012 * ramp(-0.018, -0.123, y) - 0.006 * cos(37 * x) if torso else z > 0.909
        drape = 0.005 if torso else 0.009 if knight else 0.006
        # A short outward step, rolled lip and dropped inner facing form the edge in section.
        rise = 0.0062 * ramp(0.0, 0.0035, offset)
        rise += 0.0024 * ramp(0.0035, 0.009, offset) * ramp(0.014, 0.009, offset)
        rise = rise * (1 - ramp(0.009, 0.014, offset)) + drape * ramp(0.009, 0.014, offset)
        if band:
            rise += 0.003 * ramp(0.009, 0.014, offset) * ramp(distances[5], distances[4], offset)
        if not torso:
            rise *= 0.3 + 0.7 * ramp(0.009, 0.044, abs(x)) if z < 0.81 else 1.0
        v.co += v.normal * rise
        shade = 0.8 + 0.14 * sin(x * 60.0 + z * 11) * sin(y * 17 + z * 21)
        shade += 0.07 * ramp(0.008, 0.024, offset)
        v[tint] = (shade, shade, min(1.0, shade + 0.05), 1.0)
    bm.normal_update()


def _normalize(body: bpy.types.Object) -> None:
    for vertex in body.data.vertices:
        groups = sorted([(g.group, g.weight) for g in vertex.groups], key=lambda g: -g[1])
        if not groups or groups[0][1] <= 0:
            raise ValueError(f"Unweighted coastal vertex {vertex.index}")
        total = sum(w for _, w in groups[:4])
        if len(groups) <= 4 and abs(total - 1.0) < 1e-6:
            continue
        for group, _ in groups[4:]:
            body.vertex_groups[group].remove([vertex.index])
        for group, weight in groups[:4]:
            body.vertex_groups[group].add([vertex.index], weight / total, "REPLACE")


def _panels(body: bpy.types.Object, knight: bool):
    mesh = body.data
    base = dye("SailScarlet", "8E2634", 0.62) if knight else dye("SailNavy", "14365D", 0.52)
    trim = dye("WetHide", "422A29", 0.45) if knight else dye("SailInk", "14203C", 0.49)
    wave = dye("RedOak", "C3643D", 0.43) if knight else dye("Spindrift", "21BAC0", 0.37)
    ribbon = dye("Chestnut", "764237", 0.48) if knight else dye("Gyre", "076279", 0.39)
    piping = dye("SandGold", "F0BF6B", 0.32, 0.63) if knight else dye("MoonFoam", "D3E5D8", 0.31, 0.43)
    start = len(mesh.materials)
    for material in (base, trim, wave, ribbon, piping):
        mesh.materials.append(material)
    ids = tuple(range(start, start + 5))
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        _ease(bm, knight)
        _finish(bm, *ids, lambda p: _shorts(p, knight), False, knight)
        if not knight:
            _finish(bm, *ids, _wrap, True, False)
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    _normalize(body)
    for face in mesh.polygons:
        face.use_smooth = True
    return base, trim, wave, ribbon, piping


def dress(hero: str, body: bpy.types.Object, arm: bpy.types.Object) -> None:
    """Fit a single opaque starter kit onto the supplied coastal body in rest pose."""
    if hero not in {"Evelyn", "Kael"} or arm.type != "ARMATURE" or body.type != "MESH":
        raise ValueError("Expected an adult starter, a fitted body and an expedition armature")
    if len(body.data.materials) != 1 or not body.vertex_groups:
        raise ValueError("Expected the uncut coastal body with skin weights")
    knight = hero == "Kael"
    palette = _panels(body, knight)
    fit = _Fit(body)
    before = set(bpy.context.scene.objects)
    if not knight:
        _straps(fit, *palette)
    _knots(fit, knight, *palette)
    for obj in set(bpy.context.scene.objects) - before:
        fit.transfer(obj)


class _Fit:
    """Sample the same rigged shell for trim positions and skinning."""

    def __init__(self, body: bpy.types.Object):
        self.body = body
        mesh = body.data
        self.points = [v.co.copy() for v in mesh.vertices]
        self.faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        self.tree = BVHTree.FromPolygons(self.points, self.faces, all_triangles=True)

    def place(self, origin: Point, direction: Point, gap: float = 3) -> Point:
        position, normal, _, _ = self.tree.ray_cast(origin, direction)
        if position is None:
            raise ValueError(f"No fitted surface on ray {origin}, {direction}")
        return position * 1000 + normal * gap

    def front(self, x: float, z: float, gap: float = 3) -> Point:
        return self.place(Vector((0.001 * x, -0.5, 0.001 * z)), Y, gap)

    def transfer(self, obj: bpy.types.Object) -> None:
        mesh = self.body.data
        controls = {}
        for v in obj.data.vertices:
            closest, _, index, _ = self.tree.find_nearest(v.co)
            indices = self.faces[index]
            coeffs = barycentric_transform(closest, *(self.points[i] for i in indices), X, Y, Z)
            influence = {}
            for i, factor in zip(indices, coeffs, strict=True):
                for g in mesh.vertices[i].groups:
                    influence[g.group] = influence.get(g.group, 0.0) + max(0.0, factor) * g.weight
            pairs = sorted(influence.items(), key=lambda item: -item[1])[:4]
            total = sum(weight for _, weight in pairs)
            if total < 0.99:
                raise ValueError(f"Cannot transfer {obj.name} influence {index}")
            for key, weight in pairs:
                if weight < 0.000001:
                    continue
                if key not in controls:
                    controls[key] = obj.vertex_groups.new(name=self.body.vertex_groups[key].name)
                controls[key].add([v.index], weight / total, "REPLACE")


def _straps(fit: _Fit, cloth, edge, wave, ribbon, silver):
    pearl = dye("Seaglass", "42E4DC", 0.26, 0.31, 0.26)
    for s in (-1, 1):
        # The front straps ride the clavicle and cross on the back. All cords follow the shell.
        path = []
        for i in range(37):
            u = i / 36
            a = -0.235 + u * (pi + 1.185)
            x = 111 - 18 * sin(pi * u) - 164 * ramp(0.628, 1.0, u)
            origin = Vector((s * x * 0.001, 0.0, 1.394))
            p = fit.place(
                origin,
                Vector((0, -cos(a), sin(a))),
                2.5 + 4 * ramp(0.66, 0.77, u) * ramp(1.0, 0.805, u) * (s > 0),
            )
            path.append(p)
        rows = bind("Cross shoulder tape", edge, "torso", path, [(10.8, 4.0)] * len(path), 8, axis=X)
        # Follow the outward crest of each swept section even where the tape crosses on the back.
        braid = [p.lerp(row[6], 0.90) for p, row in zip(path, rows, strict=True)]
        bind("Inlaid braid", wave, "torso", braid, 2.1, 5)
        disk("Back catch", silver, "torso", path[-1] + Y * 3, Y, 10, 5, 8)
        disk("Catch inlay", ribbon, "torso", path[-1] + Y * 6, Y, 5, 4, 8)
        p = fit.front(s * 110, 1364, 6)
        disk("Tidal rivet", silver, "torso", p, -Y, 11.5, 5, 10)
        disk("Tidal pebble", pearl, "torso", p - Y * 4, -Y, 5.5, 4, 7, True)
        path = [
            fit.front(s * x, z, 2.0)
            for x, z in ((1, 1299), (18, 1306), (42, 1318), (67, 1325), (86, 1332), (100, 1344), (110, 1361))
        ]
        bind(
            "Breaking wave",
            ribbon,
            "torso",
            path,
            [(4, 2), (7, 3), (11, 4), (12, 5), (8, 4), (5, 3), (2, 2)],
            7,
            axis=Z,
        )
        bind(
            "Whitecap",
            silver,
            "torso",
            [p + Z * k - Y * 1.7 for p, k in zip(path, (2, 5, 8, 9, 6, 4, 0))],
            [1, 2, 2.4, 3, 2, 2, 1],
            5,
        )
        path = [
            fit.front(s * x, z, 2.5)
            for x, z in ((13, 1291), (30, 1296), (53, 1305), (73, 1311), (89, 1320), (100, 1336))
        ]
        bind("Undertow", wave, "torso", path, [1, 2, 3.5, 4, 2.5, 1], 6)
    spot = fit.front(0, 1302, 7)
    disk("Sea clasp", silver, "torso", spot, -Y, 15, 6, 8)
    disk("Sea stone", pearl, "torso", spot - Y * 5, -Y, 9, 7, 7, True)


def _knots(fit: _Fit, knight: bool, cloth, edge, wave, ribbon, metal):
    yoke = 966 if knight else 951
    for s in (-1, 1):
        # A tapered double seam along the lateral panel of the trunks.
        rays = []
        start = 717 if knight else 782
        for j in range(14):
            u = j / 13
            h = (start + (yoke - start) * u) * 0.001
            origin = Vector((s * 0.112, -0.027, h))
            direction = Vector((s, -0.57 + 0.41 * u, 0))
            rays.append(fit.place(origin, direction, 2.1))
        bind(
            "Outer panel",
            edge if knight else ribbon,
            "torso",
            rays,
            [(3 + 8 * sin(pi * j / 13), 3.0) for j in range(14)],
            8,
            axis=Y,
        )
        bind(
            "Side braid",
            metal if knight else wave,
            "torso",
            [p + s * X * 2.2 - Y * 1.5 for p in rays],
            2.1,
            5,
        )
        for j in (10, 12):
            disk("Panel rivet", metal, "torso", rays[j] + s * X * 4, Vector((s, -0.33, 0)), 5, 4, 8)
    x = 0 if knight else -69
    center = fit.front(x, yoke + 4, 6)
    normal = Vector((x * 0.004, -1, 0)).normalized()
    right = Z.cross(normal)
    if knight:
        loop = [center + right * (22 * cos(i * pi / 8)) + Z * (11 * sin(i * pi / 8)) for i in range(16)]
        bind("Boat buckle", metal, "torso", loop, 3.1, 6, axis=normal, loop=True)
        bind("Buckle pin", metal, "torso", [center - 12 * Z, center + Z * 11], 2.5, 6)
        for s in (-1, 1):
            p = fit.front(s * 41, yoke + 5, 3)
            bind(
                "Belt keeper",
                edge,
                "torso",
                [p + Z * k for k in (-20, -15, 12, 19)],
                [(7, 2), (7, 4), (7, 4), (7, 2)],
                6,
                axis=X,
            )
            disk("Cinch pin", metal, "torso", p - Y * 4, -Y, 4.8, 2.7, 7)
    else:
        disk("Waist anchor", metal, "torso", center, normal, 14, 6, 10)
        disk("Waist inlay", ribbon, "torso", center + normal * 4, normal, 9.5, 6, 8, True)
    for s in (-1, 1):
        # Two short tails, differing in length and falling across the upper thigh.
        path = [center - Z * 8 + right * s * 5]
        for j in range(1, 8):
            u = j / 7
            if knight:
                drop = 81 if s > 0 else 101
                drift = s * (5 + 26 * u + 10 * u * u)
                gap = 5 + 6 * sin(pi * u)
            else:
                # Lay both tails across the waist away from the fold at the right hip.
                drop = 84 if s > 0 else 61
                drift = s * (5 + 23 * u) + 52 * u
                gap = 8 + 5 * sin(pi * u)
            path.append(fit.front(x + drift, yoke - u * drop, gap))
        bind("Reef knot", edge if knight else ribbon, "torso", path, [(5.1, 3.0)] * 8, 7, axis=X)
        bind("Cord tip", metal, "torso", path[-2:], [(5.6, 3.8), (5.4, 4)], 7, axis=X)
