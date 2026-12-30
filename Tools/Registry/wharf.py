"""A gangway aligned to the shore, with two clear skiff approaches."""

from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    BRONZE,
    CHERRY,
    CORD,
    DARK,
    GOLD,
    HONEY,
    IRON,
    PATINA,
    SIDES,
    STEEL,
    TRIM,
    TURQUOISE,
    WOOD,
    braid,
    plank,
    spindle,
    strut,
    stud,
)
from marks import CHALK, FLAX, GLINT, GRAIN, HERB, INDIGO, SLATE, TEA, TEAL, badge, setting

PILING = "Wood_Pile_865331"
OLD = "Wood_BlackOak_40353D"
SALT = "Stone_Salt_E6D2A9"
MOSS = "Moss_Briny_496859"
CLEFT = "Wood_Sapwood_E3A85F"
BACK = "Metal_Slate_3C4B55"


def _stud(p: Part, c: V, radius: float, gauge: float, mat: str, normal: V = Z, n: int = 7) -> None:
    p.sweep([V(c), V(c) + normal * gauge], [radius, radius * 0.796], mat, n, 1, X, soft=False)


def _beam(p: Part, center, size, mat: str) -> None:
    """Square timber sawn to length with minimal triangles on the unseen ends."""
    x, y, z = V(size) * 0.5
    ids = [
        p.vertex(V(center) + V(t))
        for t in (
            (-x, -y, -z),
            (x, -y, -z),
            (x, y, -z),
            (-x, y, -z),
            (-x, -y, z),
            (x, -y, z),
            (x, y, z),
            (-x, y, z),
        )
    ]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        p.face([ids[j] for j in f], mat, False)


def _piles(p: Part, s: int, far: bool) -> None:
    for j, d in enumerate((0.49, 2.887, 5.537)):
        x = s * 1.193
        y = -d
        strata = [
            (-4, 0.194),
            (-2.892, 0.216),
            (-1.629, 0.192),
            (-1.453, 0.189),
            (-1.398, 0.202),
            (-0.916, 0.2),
            (-0.873, 0.199),
            (-0.688, 0.189),
            (-0.37, 0.193),
        ]
        p.loft(
            [(z, r, r, x, y) for z, r in strata],
            lambda i, k: (OLD, OLD, MOSS, MOSS, PILING, CHALK, PILING, WOOD)[k],
            n=8 if far else 10,
            soft=False,
        )
        for h in (-1.394, -0.682):
            _stud(p, (x, y, h), 0.219, 0.099, IRON, Z, 9)
        if not far:
            for a in range(5):
                theta = tau * (a + j * 0.066) / 5
                loc = V((x, y, -1.222 + 0.119 * sin(2 * theta))) + V((cos(theta), sin(theta), 0)) * 0.196
                normal = V((cos(theta), sin(theta), 0))
                _stud(p, loc, 0.043, 0.041, SALT, normal, 6)
                _stud(p, loc + normal * 0.038, 0.018, 0.012, BACK, normal, 6)
            for k in range(3):
                loc = V((x + s * 0.2, y + 0.067 * (k - 1), -1.396))
                p.sweep(
                    [
                        loc,
                        loc + V((s * 0.063, 0.039, -0.173)),
                        loc + V((s * 0.039, 0.092, -0.337 - k * 0.063)),
                    ],
                    [(0.04, 0.014), (0.066, 0.011), (0.002, 0.004)],
                    MOSS if k != 1 else HERB,
                    5,
                    1,
                    Y,
                )
        strut(p, (x, y, -1.154), (x - s * 0.786, y, -0.331), 0.161, 0.165, PILING, Y)
        if j < 2:
            mid = 2.887 if not j else 5.537
            strut(p, (x, y, -0.695), (x, -mid, -2.217), 0.13, 0.19, WOOD, X)
            strut(p, (x, y, -2.217), (x, -mid, -0.695), 0.16, 0.13, OLD, X)
            _stud(p, (s * 1.243, (y - mid) * 0.5, -1.456), 0.066, 0.074, BRONZE, s * X, 7)
        if j != 1:
            for h in (-2.622, -2.121):
                strut(p, (x, y, h), (0, y, h), 0.156, 0.196, OLD, Y)
        if far:
            continue
        braid(p, (x, y, -0.637), (x, y, -0.47), 0.193, 0.032, 3.1, CORD)
        _stud(p, (s * 1.353, y, -0.756), 0.047, 0.076, BRONZE, s * X)


def _bearers(p: Part, far: bool) -> None:
    for s in SIDES:
        _beam(p, (s * 0.455, -3, -0.24), (0.222, 5.851, 0.25), DARK)
        _beam(p, (s * 1.18, -3, -0.225), (0.232, 5.953, 0.22), TEA)
        _beam(p, (s * 1.402, -3, -0.201), (0.155, 6, 0.198), PILING)
        _beam(p, (s * 1.487, -3, -0.237), (0.026, 5.96, 0.04), GOLD if not far else HONEY)
    for i, z in enumerate((0.49, 2.887, 5.537)):
        _beam(p, (0, -z, -0.426), (2.874, 0.25, 0.182), WOOD)
        for s in SIDES:
            _beam(p, (s * 1.437, -z, -0.363), (0.12, 0.284, 0.317), IRON)
            if not far:
                _stud(p, (s * 1.456, -z, -0.397), 0.073, 0.044, TRIM, X * s)
                _stud(p, (s * 1.445, -z, -0.167), 0.049, 0.052, STEEL, X * s)
    # Two dressed courses take the weight at the shore end.
    for j in range(2):
        for i in range(4 + j):
            x = 2.898 * ((i + 0.5) / (4 + j) - 0.5)
            loc = (x, -0.225, -0.584 - 0.426 * j)
            size = (2.898 / (4 + j) - 0.011, 0.438, 0.429)
            mat = SLATE if (i + j) % 3 else CHALK
            if far:
                _beam(p, loc, size, mat)
            else:
                plank(p, loc, size, mat, 0.032)


def _boards(p: Part, far: bool) -> None:
    for i in range(22):
        y = -6 * (i + 0.5) / 22
        mat = (CHERRY, PILING, WOOD, GRAIN, PILING, CHERRY, WOOD)[i % 7]
        size = (3, 6 / 22 - 0.009, 0.118)
        if far:
            _beam(p, (0, y, -0.059), size, mat)
            continue
        plank(p, (0, y, -0.059), size, mat, 0.014)
        for s in SIDES:
            _stud(p, (s * 1.169, y, -0.002), 0.022, 0.005, IRON, n=6)
            if i % 5 == 1:
                _stud(p, (s * 0.456, y, -0.001), 0.018, 0.004, BRONZE, n=6)
        # Worn planes, shallow old saw cuts and two plugged knots.
        x = 0.713 * sin(i * 1.548)
        if i in (6, 14):
            _stud(p, (x, y, -0.003), 0.067, 0.004, DARK, n=9)
            _stud(p, (x + 0.007, y, -0.001), 0.046, 0.004, HONEY, n=8)
        points = [
            (x - 0.27, y + 0.073, 0.001),
            (x - 0.156, y + 0.082, 0.001),
            (x + 0.18, y + 0.073, 0.001),
            (x + 0.306, y + 0.061, 0.001),
        ]
        p.sweep(points, [0.0008, (0.007, 0.001), (0.011, 0.001), 0.001], CLEFT if i % 4 else DARK, 4, 1, Y)
    for s in SIDES:
        for d in (1.501, 5.046):
            _beam(p, (s * 1.379, -d, -0.002), (0.198, 0.052, 0.013), GOLD)
        if not far:
            for j in range(12):
                _beam(p, (s * 1.442, -1.77 - j * 0.2728, -0.003), (0.035, 0.159, 0.012), TURQUOISE)
    for i in range(7):
        x = (i - 3) * 0.136
        if not far:
            _stud(p, (x, -5.858, -0.004), 0.039, 0.008, GOLD if i < 6 else PATINA, n=8)
        else:
            _beam(p, (x, -5.858, -0.004), (0.062, 0.062, 0.012), GOLD if i < 6 else PATINA)


def _cleat(p: Part, x: float, y: float, far: bool) -> None:
    _beam(p, (x, y, 0.027), (0.304, 0.41, 0.056), IRON)
    spindle(
        p,
        x,
        y,
        [
            (0.03, 0.136),
            (0.081, 0.138),
            (0.11, 0.09),
            (0.236, 0.094),
            (0.254, 0.137),
            (0.292, 0.139),
            (0.302, 0.102),
        ],
        lambda i, k: GOLD if k in (0, 4) else IRON,
        8 if far else 12,
    )
    strut(p, (x, y - 0.278, 0.245), (x, y + 0.278, 0.245), 0.092, 0.068, BRONZE)
    if not far:
        for s in SIDES:
            _stud(p, (x + s * 0.107, y - 0.156, 0.055), 0.019, 0.018, TRIM)
            _stud(p, (x + s * 0.107, y + 0.156, 0.055), 0.019, 0.018, TRIM)
        braid(p, (x, y, 0.108), (x, y, 0.212), 0.114, 0.02, 3.16, CORD)
    else:
        _stud(p, (x, y, 0.106), 0.127, 0.105, CORD, n=8)


def _rim(p: Part, s: int, far: bool) -> None:
    x = 1.344 * s
    # Rubberised oak cheeks below deck, never over the transfer line.
    for d in (1.863, 4.754):
        _beam(p, (x, -d, -0.457), (0.302, 0.189, 0.719), OLD)
        _beam(p, (x, -d, -0.625), (0.312, 0.201, 0.058), TEAL)
    _cleat(p, 1.212 * s, -5.477, far)
    _cleat(p, 1.212 * s, -0.451, far)
    if far:
        return
    for d in (0.437, 5.465):
        line = [
            (x, -d, 0.24),
            (s * 1.449, -d + 0.027, 0.036),
            (s * 1.438, -d + 0.208, -0.182),
            (s * 1.443, -d + 0.306, -0.661),
            (s * 1.351, -d + 0.191, -0.803),
        ]
        _stud(p, (s * 1.442, -d + 0.044, -0.004), 0.053, 0.014, BRONZE, Z, 10)
        _stud(p, (s * 1.442, -d + 0.044, 0.009), 0.038, 0.004, IRON, Z, 10)
        p.sweep(line, 0.029, CORD, 7, 2, X)
        center = V((s * 1.325, -d + 0.188, -0.778))
        p.oval(center, (0.131, 0.138, 0.213), TEAL if s > 0 else BRONZE, 9, 6)
        p.disk(center, Z, 0.144, 0.091, FLAX, 11)
        _stud(p, center + Z * 0.186, 0.073, 0.041, DARK)


def ledger_pier(far: bool = False) -> None:
    p = Part("Sawn deck and port pilings", "Frame")
    _boards(p, far)
    _bearers(p, far)
    for s in SIDES:
        _piles(p, s, far)
        _rim(p, s, far)
        pivot("Board" + ("L" if s > 0 else "R"), (1.42 * s, -3.333, 0), "Frame")
    pivot("Shore", (0, 0, 0), "Frame")
    pivot("Bow", (0, -6, 0), "Frame")
    for i, (x, y, z) in enumerate(p.verts):
        low = max(0, min(1, (-z - 0.385) / 2.57))
        stain = 0.17 * (0.5 + 0.5 * cos(y * 23.111 + x * 3.72)) * max(0, min(1, 1 - abs(z + 1.14)))
        p.colors[i] = (
            1 - low * 0.63 - stain,
            1 - low * 0.465 - stain * 0.349,
            1 - low * 0.354 - stain * 0.303,
        )


def _standard(p: Part, far: bool) -> None:
    for h, w, d, t, mat in (
        (0.051, 0.512, 0.495, 0.102, SLATE),
        (0.137, 0.457, 0.43, 0.076, CHALK),
        (0.206, 0.414, 0.382, 0.084, BRONZE),
        (0.693, 0.218, 0.228, 0.928, TEA),
        (0.315, 0.303, 0.285, 0.129, TEAL),
        (0.234, 0.322, 0.312, 0.039, GOLD),
        (0.401, 0.287, 0.299, 0.033, TRIM),
        (0.971, 0.247, 0.249, 0.067, GOLD),
    ):
        if far:
            _beam(p, (0, 0, h), (w, d, t), mat)
        else:
            plank(p, (0, 0, h), (w, d, t), mat, 0.013)
    for s in SIDES:
        strut(p, (s * 0.057, 0, 0.775), (s * 0.376, 0, 1.257), 0.086, 0.124, BRONZE, Y)
        _beam(p, (s * 0.079, 0, 0.672), (0.023, 0.244, 0.483), GOLD)
        for face in SIDES:
            if not far:
                stud(p, (s * 0.118, 0.15 * face, 0.306), 0.021, TRIM, face * Y)
    p.disk((0, 0, 1.576), Y, 0.503, 0.183, WOOD, 16 if far else 24)
    for s in SIDES:
        center = V((0, 0.093 * s, 1.576))
        setting(p, center, 0.469, s * Y, simple=far)
        if not far:
            for j in range(7):
                a = (j - 3) * 0.151
                _stud(p, (0.486 * sin(a), s * 0.06, 1.576 + 0.486 * cos(a)), 0.012, 0.047, TRIM, s * Y, 6)
    for j, z in enumerate((2.063, 2.119, 2.311)):
        spindle(p, 0, 0, [(z - 0.041, 0.109), (z, 0.161), (z + 0.034, 0.11)], BRONZE if j != 1 else GOLD, 8)
    spindle(p, 0, 0, [(2.113, 0.086), (2.168, 0.133), (2.269, 0.113), (2.323, 0.074)], GLINT, 8)
    for s in SIDES:
        for f in SIDES:
            x = 0.093 * s
            p.sweep([(x, 0.09 * f, 2.109), (x, 0.09 * f, 2.323)], 0.017, INDIGO, 6, 1)
    spindle(p, 0, 0, [(2.346, 0.113), (2.406, 0.056), (2.443, 0.013)], PATINA, 8)
    pivot("Lamp", (0, 0, 2.21), "Frame")


def berth_sign(far: bool = False) -> None:
    _standard(Part("Cast shore seal", "Frame"), far)
    for n in range(1, 7):
        key = "Badge" + str(n)
        pivot(key, (0, 0, 1.576), "Frame")
        for s in SIDES:
            badge(key, V((0, s * 0.137, 1.576)), 0.464, n, reverse=s == 1, far=far)
