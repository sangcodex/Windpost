"""Metre-scale local carpentry. The X/Z facade faces negative Blender Y."""

from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z
from joinery import (
    BRONZE,
    GOLD,
    IRON,
    PATINA,
    SIDES,
    TRIM,
    hoop,
)
from marks import GLINT
from wharf import _beam as block
from wharf import _stud as nail

GESSO = "Plaster_Oat_FAE1B4"
PLASTER = "Plaster_Tallow_E7BD8D"
OCHRE = "Plaster_Burnt_CD8E58"
PINE = "Wood_Pale_BC7045"
CEDAR = "Wood_Tidewood_6D3E37"
TAR = "Wood_Caulk_392A35"
SALT = "Stone_Mortar_B8B199"
SLATE = "Stone_Harbor_555461"
GREY = "Stone_Keystone_877C76"
DAMP = "Stone_Wash_43525A"
ROCK = "Stone_Granite_6C6870"
GROWTH = "Moss_Tidewall_365959"
PAINT = "Paint_Pier_174B5A"
LAGOON = "Paint_Harbour_1A7873"
SEAFOAM = "Paint_Ornament_89DAC0"
LIGHT = "Glow_Hearth_FFB969"
KELP = "Leaf_Kelp_75874F"
RED = "Paint_Hearth_CF4D37"
PLUM = "Fabric_Assize_7B3447"
INK = "Metal_BlackIron_28313D"
LEATHER = "Leather_Moorings_A5542E"
FOOT = -0.463
LINTEL = 4.20


def prism(p: Part, outline: list[tuple[float, float]], front: float, back: float, mat: str) -> None:
    """Convex polygon extruded in depth, with its own inner faces."""
    if back <= front:
        raise ValueError("Missing extrusion depth")
    signed = sum(x * z1 - x1 * z for (x, z), (x1, z1) in zip(outline, outline[1:] + outline[:1]))
    if signed < 0:
        outline = list(reversed(outline))
    a, b = ([p.vertex((x, y, z)) for x, z in outline] for y in (front, back))
    p.face(a, mat, False)
    p.face(list(reversed(b)), mat, False)
    for j in range(len(a)):
        p.face((a[j - 1], b[j - 1], b[j], a[j]), mat, False)


def spar(p: Part, a, b, width: float, depth: float, mat: str, guide=Y) -> None:
    a, b = V(a), V(b)
    direction = (b - a).normalized()
    first = guide - direction * direction.dot(guide)
    if first.length < 0.00001:
        first = direction.orthogonal()
    first.normalize()
    second = direction.cross(first)
    u = first * width * 0.5
    v = second * depth * 0.5
    rows = [[c + u + v, c - u + v, c - u - v, c + u - v] for c in (a, b)]
    p.skin(rows, mat, soft=False)


def wheel(p: Part, c, r: float, axis, thickness: float, mat: str, sides=12) -> None:
    a = V(axis).normalized() * thickness * 0.5
    p.sweep([V(c) - a, V(c) + a], r, mat, sides, 1, Z, soft=False)


def window_glints(p: Part, side: int, far: bool) -> None:
    """A tiny star slit inset at the crown of a facade lamp."""
    for a in (0, pi * 0.5) if far else (0, pi * 0.25, pi * 0.5, pi * 0.75):
        d = V((cos(a), 0, sin(a)))
        cross = Y.cross(d)
        normal = V((0, -0.18, 2.927))
        loc = normal + X * (1.959 * side)
        for s in SIDES:
            length = 0.137 if a in (0, pi * 0.5) else 0.083
            tip = loc + d * s * length
            prism(
                p,
                [(v.x, v.z) for v in (loc + cross * 0.027, tip, loc - cross * 0.027)],
                -0.213,
                -0.137,
                TRIM,
            )


def lamp(p: Part, point, far: bool, scale: float = 1) -> None:
    """A frosted mooring lantern on an inward-facing wall bracket."""
    c = V(point)
    s = scale
    block(p, c + 0.147 * s * Y, (0.084 * s, 0.319 * s, 0.081 * s), IRON)
    r = [
        (-0.286, 0.052),
        (-0.244, 0.116),
        (-0.211, 0.137),
        (-0.186, 0.118),
        (-0.172, 0.104),
        (0.101, 0.142),
        (0.137, 0.172),
        (0.161, 0.167),
        (0.257, 0.066),
        (0.282, 0.026),
    ]
    tones = (GOLD, INK, GOLD, IRON, LIGHT, BRONZE, GOLD, PATINA, TRIM)
    p.loft(
        [(c.z + z * s, r * s, r * s, c.x, c.y) for z, r in r],
        lambda i, j: tones[j],
        6 if far else 9,
        soft=False,
    )
    if not far:
        for i in range(4):
            a = tau * (i + 0.5) / 4
            d = s * V((cos(a), sin(a), 0))
            spar(
                p, c + 0.098 * d - 0.189 * s * Z, c + 0.142 * d + 0.116 * s * Z, 0.018 * s, 0.018 * s, IRON
            )
        hoop(p, c + 0.336 * s * Z, 0.068 * s, 0.013 * s, BRONZE, 11)
        nail(p, c - 0.257 * s * Z, 0.042 * s, 0.04 * s, GLINT, -Z, 7)


def shade(parts) -> None:
    """Tint weathered feet without flattening the sheen of bronze or the red lacquer."""
    for part in parts:
        if part.bone not in ("Frame", "Front", "DoorL", "DoorR"):
            continue
        for i, (x, y, z) in enumerate(part.verts):
            near = max(0, min(1, (0.496 - z) / 0.73))
            salt = 0.82 + 0.12 * sin(x * 9.57 + y * 1.94) + 0.06 * cos(y * 21.22 + x * 0.7)
            old = part.colors[i]
            k = near * salt
            part.colors[i] = (old[0] * (1 - 0.435 * k), old[1] * (1 - 0.263 * k), old[2] * (1 - 0.147 * k))


def diamond(p: Part, c, w: float, h: float, d: float, mat: str) -> None:
    x, y, z = c
    prism(p, [(x - w, z), (x, z + h), (x + w, z), (x, z - h)], y - d / 2, y + d / 2, mat)


def scroll(p: Part, c, width: float, height: float, tone: str, far: bool) -> None:
    """A carved sheer line ending in a water curl."""
    if far:
        return
    wave = [
        (-0.5, 0.213),
        (-0.453, -0.014),
        (-0.292, -0.246),
        (-0.136, -0.154),
        (0.037, 0.095),
        (0.233, 0.254),
        (0.409, 0.183),
        (0.487, -0.093),
        (0.394, -0.261),
        (0.31, -0.097),
        (0.356, 0.029),
    ]
    p.sweep(
        [V(c) + V((x * width, 0, z * height)) for x, z in wave],
        [0.012, 0.029, 0.041, 0.029, 0.021, 0.039, 0.033, 0.026, 0.017, 0.012, 0.009],
        tone,
        5,
        2,
        Y,
    )
