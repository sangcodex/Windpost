"""A copper roof over a timber hall, with a working tern vane and open trusses."""

from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from carpentry import (
    CEDAR,
    GESSO,
    LAGOON,
    LIGHT,
    PAINT,
    PINE,
    PLASTER,
    SALT,
    TAR,
    block,
    diamond,
    nail,
    prism,
    spar,
    wheel,
)
from joinery import BRONZE, CHERRY, GOLD, HONEY, IRON, PATINA, SIDES, TRIM, WOOD, hoop
from marks import AQUA, INDIGO, TEA, TEAL

TOP = 6.543
PITCH = 0.42
EDGE = 5.36
TILES = (
    "Roof_Salt_297071",
    "Roof_Seaward_23757D",
    "Roof_Seagrass_308582",
    "Roof_Patina_357A74",
    "Roof_Coast_478C85",
    "Roof_Bottle_236365",
    "Roof_Kelp_275661",
)
GUTTER = "Brass_Tarnished_21636B"


def _plumb(x: float) -> float:
    return TOP - abs(x) * PITCH


def _slope(p: Part, s: int, far: bool) -> None:
    run = V((s, 0, -PITCH))
    ridge = V((0, 0, TOP))
    normal = V((s * PITCH, 0, 1)).normalized()
    start = ridge + run * 0.027
    end = ridge + run * EDGE
    spar(p, start - normal * 0.057, end - normal * 0.057, 9.684, 0.178, TAR)
    if far:
        for i in range(8):
            a = start.lerp(end, i / 8)
            b = start.lerp(end, (i + 1) / 8)
            spar(p, a, b, 9.751, 0.139, TILES[(i * 3 + 2) % len(TILES)])
    else:
        # A second skin of fastened trays leaves the structural sheathing visible underneath.
        for row in range(10):
            left = start.lerp(end, row / 10)
            right = start.lerp(end, (row + 1) / 10)
            spar(p, left - 0.145 * normal, right - 0.145 * normal, 9.666, 0.036, WOOD if row % 2 else CEDAR)
            n = 16 + (row % 2)
            for j in range(n):
                shift = Y * 9.711 * ((j + 0.5) / n - 0.5)
                offset = 0.035 + 0.007 * sin(3.89 * j - row * 2.73)
                tone = TILES[(row * 2 + (j + 1) * (j + 3) + row * j) % 6]
                spar(
                    p,
                    left + shift + normal * offset,
                    right + shift + normal * (offset + 0.024),
                    9.711 / n - 0.011,
                    0.095,
                    tone,
                )
            spar(
                p,
                right + 0.073 * normal - 0.027 * run,
                right + 0.076 * normal + 0.014 * run,
                9.716,
                0.042,
                GUTTER,
            )
        for j in range(13):
            y = (j - 6) * 0.789
            spar(
                p,
                start + Y * y + 0.079 * normal,
                end + Y * y + 0.079 * normal,
                0.043,
                0.067,
                TEAL if j % 3 else PATINA,
            )
    spar(p, end - run * 0.073, end + run * 0.04, 9.853, 0.256, WOOD)
    block(p, (s * 5.399, 0, 4.304), (0.12, 9.832, 0.143), BRONZE)
    block(p, (s * 5.446, 0, 4.383), (0.049, 9.819, 0.067), TRIM)
    for t in SIDES:
        y = 4.836 * t
        spar(p, (0, y, 6.535), (s * 5.361, y, 4.28), 0.219, 0.245, PAINT)
        if not far:
            spar(p, (0, 4.947 * t, 6.556), (s * 5.323, 4.947 * t, 4.309), 0.038, 0.052, GOLD)
            for j in range(9):
                near_x = 0.423 + j * 0.564
                nail(p, (near_x * s, 4.945 * t, _plumb(near_x) - 0.051), 0.023, 0.021, TRIM, t * Y, 7)
            for j in range(5):
                x = (4.319 + 0.206 * j) * s
                block(p, (x, 4.587 * t, _plumb(x) - 0.192), (0.088, 0.578, 0.121), CEDAR)


def _truss(p: Part, y: float, far: bool) -> None:
    block(p, (0, y, 4.226), (9.969, 0.179, 0.209), CEDAR)
    if far or abs(y) > 4.4:
        return
    for s in SIDES:
        x = s * 5.071
        spar(p, (0, y, 6.318), (x, y, _plumb(x) - 0.221), 0.167, 0.146, PINE)
        spar(p, (s * 3.6, y, 4.278), (s * 2.084, y, _plumb(2.084) - 0.274), 0.139, 0.144, CHERRY)
        spar(p, (s * 0.056, y, 4.284), (s * 1.886, y, _plumb(1.886) - 0.197), 0.128, 0.139, CHERRY)
        block(p, (s * 2.034, y, 4.842), (0.124, 0.139, 1.182), CEDAR)
        for x in (0.291, 2.031, 3.693):
            block(p, (s * x, y, 4.243), (0.106, 0.196, 0.237), BRONZE)
            for t in SIDES:
                nail(p, (s * x, y + 0.092 * t, 4.232), 0.033, 0.021, TRIM, t * Y, 7)
    block(p, (0, y, 5.256), (0.182, 0.187, 2.164), TEA)
    block(p, (0, y, 4.469), (0.221, 0.221, 0.383), PAINT)
    block(p, (0, y, 4.632), (0.231, 0.231, 0.076), GOLD)


def _skeleton(p: Part, far: bool) -> None:
    for d in (-4.633, -2.758, 0, 2.758, 4.633):
        _truss(p, d, far)
    if not far:
        for t in SIDES:
            for side in SIDES:
                x = 1.171 * side
                y = 1.786 * t
                c = V((x, y, 4.646))
                spar(p, c + 0.196 * Z, (x, y, _plumb(x) - 0.184), 0.035, 0.035, IRON)
                p.loft(
                    [
                        (c.z + h, r, r, x, y)
                        for h, r in (
                            (-0.311, 0.037),
                            (-0.249, 0.152),
                            (-0.223, 0.155),
                            (0.083, 0.211),
                            (0.119, 0.284),
                            (0.159, 0.278),
                            (0.225, 0.135),
                            (0.281, 0.066),
                        )
                    ],
                    lambda i, j: (GOLD, BRONZE, LIGHT, BRONZE, GOLD, PAINT, TRIM)[j],
                    8,
                    soft=False,
                )
                for i in range(4):
                    d = V((cos(i * pi / 2), sin(i * pi / 2), 0))
                    spar(p, c + 0.147 * d - 0.23 * Z, c + 0.209 * d + 0.126 * Z, 0.028, 0.028, IRON)
                pivot(f"Glow{1 + (t > 0) * 2 + (side > 0)}", c, "Roof")
    else:
        for t in SIDES:
            for side in SIDES:
                pivot(f"Glow{1 + (t > 0) * 2 + (side > 0)}", (side * 1.171, t * 1.786, 4.646), "Roof")
    block(p, (0, 0, 6.262), (0.243, 9.511, 0.209), CEDAR)
    for s in SIDES:
        for j in range(1, 5):
            x = s * j * 1.171
            block(p, (x, 0, _plumb(x) - 0.211), (0.156, 9.383, 0.131), CEDAR)
        block(p, (s * 4.853, 0, 4.288), (0.277, 9.391, 0.307), WOOD)
        if not far:
            for i in range(11):
                y = (i - 5) * 0.87
                spar(p, (s * 4.755, y, 4.415), (s * 5.355, y, 4.175), 0.115, 0.111, HONEY)


def _gable(p: Part, s: int, far: bool) -> None:
    # Work from a square-to-circle transition. Both sides of the rose remain visible.
    y = s * 4.339
    z = 5.216
    w = 0.842
    low = 4.115

    def at(a):
        return cos(a), sin(a)

    def inner(a):
        return 0.659 * cos(a), z + 0.659 * sin(a)

    def outer(a):
        x, h = at(a)
        span = w / max(abs(x), abs(h))
        return x * span, z + h * span

    for i in range(16):
        a, b = tau * i / 16, tau * (i + 1) / 16
        prism(p, [inner(a), outer(a), outer(b), inner(b)], y - 0.16, y + 0.16, GESSO)
    block(p, (0, y, (z - w + low) * 0.5), (w * 2, 0.32, z - w - low), GESSO)
    prism(
        p,
        [(-w, z + w), (w, z + w), (w, _plumb(w) - 0.108), (0, TOP - 0.106), (-w, _plumb(w) - 0.108)],
        y - 0.16,
        y + 0.16,
        GESSO,
    )
    for t in SIDES:
        prism(
            p,
            [
                (t * w, low),
                (4.984 * t, low),
                (4.984 * t, _plumb(4.984) - 0.107),
                (t * w, _plumb(w) - 0.107),
            ],
            y - 0.16,
            y + 0.16,
            PLASTER,
        )
        for old in SIDES:
            v = y + 0.153 * old
            spar(p, (w * t, v, 4.216), (w * t, v, 6.132), 0.094, 0.111, CEDAR)
            spar(p, (w * t, v, 4.241), (2.523 * t, v, 5.267), 0.107, 0.136, HONEY)
            spar(p, (2.719 * t, v, 5.191), (3.673 * t, v, 4.193), 0.112, 0.143, CEDAR)
            if not far:
                for x in (1.717, 2.753, 3.707):
                    block(p, (t * x, v, (_plumb(x) + 4.034) * 0.5), (0.105, 0.081, _plumb(x) - 4.212), WOOD)
    block(p, (0, y, 4.232), (9.884, 0.376, 0.202), PAINT)
    for t in SIDES:
        c = V((0, y + 0.163 * t, z))
        hoop(p, c, 0.744, 0.124, TEA, 16 if far else 24)
        if not far:
            hoop(p, c + 0.095 * t * Y, 0.746, 0.027, TRIM, 24)
            hoop(p, c + 0.052 * t * Y, 0.635, 0.039, LAGOON, 20)
            for j in range(-3, 4):
                a = j * 0.417
                nail(
                    p,
                    (0.862 * sin(a), y + 0.155 * t, z + 0.862 * cos(a)),
                    0.035,
                    0.044,
                    BRONZE if j != 3 else PATINA,
                    t * Y,
                    8,
                )
    for j in range(12):
        a, b = tau * j / 12, tau * (j + 1) / 12
        if not far:
            prism(
                p,
                [(r * cos(t), z + r * sin(t)) for t, r in ((a, 0.418), (a, 0.684), (b, 0.684), (b, 0.418))],
                y - 0.053,
                y + 0.053,
                LAGOON if j % 2 else LIGHT,
            )
        d = V((cos(a), 0, sin(a)))
        spar(p, (0, y, z), V((0, y, z)) + 0.733 * d, 0.151, 0.037, GOLD)
    # The balance emblem on the clerk's counter recurs above the entry.
    q = V((0, y + s * 0.049, z))
    wheel(p, q, 0.537, Y, 0.267, INDIGO, 18)
    for t in SIDES:
        c = q + t * 0.158 * Y
        block(p, c, (0.049, 0.068, 0.614), GOLD)
        block(p, c + 0.151 * Z, (0.685, 0.066, 0.048), GOLD)
        for d in SIDES:
            v = c + 0.239 * d * X
            p.sweep(
                [v - 0.131 * X - 0.119 * Z, v + 0.154 * Z, v + 0.131 * X - 0.119 * Z], 0.019, TRIM, 5, 1, Y
            )
            p.oval(v - 0.121 * Z, (0.152, 0.036, 0.055), GOLD, 8, 4)
        diamond(p, c, 0.087, 0.096, 0.109, TRIM)
        diamond(p, c - 0.257 * Z, 0.066, 0.082, 0.102, AQUA)
        if not far:
            hoop(p, c - 0.012 * t * Y, 0.481, 0.023, BRONZE, 18)


def _peak(p: Part, far: bool) -> None:
    wheel(p, (0, 0, 6.547), 0.164, Y, 9.912, PAINT, 9)
    if not far:
        for i in range(-7, 8):
            wheel(p, (0, 0.68 * i, 6.551), 0.177, Y, 0.056, GOLD if i % 5 == 0 else PATINA, 9)
    for s in SIDES:
        wheel(p, (0, s * 4.907, 6.542), 0.171, Y, 0.114, BRONZE, 11)
        nail(p, (0, s * 4.956, 6.542), 0.103, 0.021, TRIM, s * Y, 8)
    x, y = 0, -2.331
    z = 6.689
    wheel(p, (x, y, z + 0.115), 0.038, Z, 0.287, BRONZE, 9)
    wheel(p, (x, y, z + 0.044), 0.136, Z, 0.079, GOLD, 9)
    pivot("Vane", (x, y, z + 0.293), "Roof")
    v = Part("Compass tern - wind vane", "Vane")
    c = V((x, y, z + 0.293))
    v.oval(c, (0.071, 0.068, 0.033), PATINA, 8, 6)
    v.sweep([c - 0.718 * X, c + 0.796 * X], 0.023, GOLD, 7, 1, Z)
    prism(
        v,
        [(-0.511, c.z), (-0.744, c.z + 0.178), (-0.702, c.z), (-0.744, c.z - 0.178)],
        y - 0.038,
        y + 0.038,
        LAGOON,
    )
    prism(v, [(0.612, c.z - 0.102), (0.882, c.z), (0.612, c.z + 0.102)], y - 0.027, y + 0.027, TRIM)
    wheel(v, c + 0.049 * Z, 0.042, Z, 0.079, GOLD, 8)
    v.oval(c + 0.143 * Z, (0.207, 0.075, 0.096), SALT, 10, 5)
    v.oval(c + 0.141 * X + 0.216 * Z, (0.083, 0.088, 0.08), PAINT, 9, 5)
    v.sweep([c + 0.188 * X + 0.211 * Z, c + 0.341 * X + 0.179 * Z], [0.04, 0.004], GOLD, 6, 1, Y)
    for s in SIDES:
        v.sweep(
            [
                c + 0.149 * Z,
                c + V((0, 0.146 * s, 0.244)),
                c + V((-0.141, 0.424 * s, 0.314)),
                c + V((-0.259, 0.655 * s, 0.298)),
            ],
            [(0.084, 0.039), (0.121, 0.031), (0.075, 0.021), (0.007, 0.003)],
            lambda i, j: TRIM if j < 2 else PAINT,
            7,
            1 if far else 2,
            X,
        )
        if not far:
            nail(v, c + 0.211 * Z + 0.158 * X + 0.073 * s * Y, 0.019, 0.022, TRIM, s * Y)
            v.sweep(
                [c + V((-0.102, 0, 0.141)), c + V((-0.37, 0.076 * s, 0.116))],
                [(0.052, 0.028), (0.014, 0.005)],
                PAINT,
                6,
                1,
                Y,
            )


def roof(far: bool) -> None:
    pivot("Roof", (0, 0, 4.1), "Frame")
    p = Part("Pitched roof - standing seams", "Roof")
    for s in SIDES:
        _slope(p, s, far)
    _skeleton(Part("King posts and braces", "Roof"), far)
    for s in SIDES:
        _gable(Part("Weigh house gable " + str(s), "Roof"), s, far)
    _peak(Part("Ridge and tern mast", "Roof"), far)
