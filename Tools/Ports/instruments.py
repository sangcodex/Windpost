"""Mechanical exhibits. Coordinates are absolute in the Blender assembly, including child joints."""

from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from carpentry import (
    CEDAR,
    INK,
    LAGOON,
    LEATHER,
    PAINT,
    PINE,
    block,
    diamond,
    nail,
    spar,
    wheel,
)
from counterwork import herbalist, jeweller, miller
from fitments import BENCH
from joinery import (
    BRONZE,
    CHERRY,
    CORD,
    GOLD,
    HONEY,
    IRON,
    PATINA,
    SIDES,
    STEEL,
    TRIM,
    WOOD,
    hoop,
    spindle,
)
from marks import AQUA, ICE, INDIGO, PURPLE, TEA, TEAL
from stores import BELLY, DEEP, FIN, FOAM, GILT, JADE, LAPIS, ROSE, ROYAL, SCALE


def _bobbins(p: Part, far: bool) -> None:
    for j, (x, y, h) in enumerate(
        ((0.842, -0.317, 0.391), (1.101, -0.287, 0.532), (0.951, -0.593, 0.243), (1.213, -0.621, 0.317))
    ):
        mat = (PURPLE, ROYAL, JADE, ROSE)[j]
        profile = (
            (0, 0.116),
            (0.024, 0.117),
            (0.036, 0.099),
            (h - 0.036, 0.099),
            (h - 0.023, 0.117),
            (h, 0.116),
        )
        spindle(
            p,
            x,
            y,
            [(BENCH + a, r) for a, r in profile],
            lambda i, k, mat=mat: mat if k == 2 else HONEY,
            7 if far else 10,
        )
        nail(p, (x, y, BENCH + h - 0.006), 0.048, 0.029, CEDAR)
        if far:
            continue
        for k in (1, 2, 3, 5, 8):
            hoop(
                p,
                (x, y, BENCH + 0.019 + (h - 0.039) * k / 9),
                0.099,
                0.007,
                DEEP if k % 3 else GILT,
                11,
                X,
                Y,
            )
        p.sweep(
            [
                (x - 0.06, y - 0.076, BENCH + 0.029),
                (x, y - 0.104, BENCH + 0.5 * h),
                (x + 0.068, y - 0.076, BENCH + h - 0.032),
            ],
            0.009,
            FOAM,
            4,
            3,
            Y,
        )
    if not far:
        strand = [
            (0.952, -0.681, BENCH + 0.164),
            (0.861, -0.724, BENCH + 0.032),
            (0.821, -0.793, BENCH + 0.009),
            (0.771, -0.858, BENCH + 0.009),
            (0.736, -0.879, BENCH - 0.073),
            (0.763, -0.894, BENCH - 0.237),
        ]
        p.sweep(strand, 0.011, JADE, 5, 2, X)
        p.oval(strand[-1], (0.034, 0.031, 0.035), GILT, 7, 4)


def spinner(far: bool) -> None:
    c = V((0.146, -0.414, 1.286))
    pivot("Device", c, "Frame")
    p = Part("Dyed thread and wheel frame", "Frame")
    q = Part("Swift with wrapped warp and turning handle", "Device")
    _bobbins(Part("Warp bobbins and the spare end", "Frame"), far)
    block(p, c - 0.472 * Z, (0.718, 0.559, 0.059), CEDAR)
    for s in SIDES:
        block(p, c + 0.317 * s * X - 0.422 * Z, (0.049, 0.576, 0.053), HONEY)
        spar(p, c + 0.208 * Y + 0.328 * s * X - 0.464 * Z, c + 0.208 * Y, 0.078, 0.063, CHERRY)
    block(p, c + 0.208 * Y - 0.175 * Z, (0.087, 0.085, 0.496), CHERRY)
    wheel(p, c + 0.162 * Y, 0.091, Y, 0.174, PATINA, 8)
    wheel(p, c + 0.274 * Y, 0.047, Y, 0.061, GOLD, 8)
    wheel(q, c - 0.037 * Y, 0.093, Y, 0.216, HONEY, 8)
    wheel(q, c - 0.156 * Y, 0.056, Y, 0.063, BRONZE, 9)
    for i in range(8):
        a = i * tau / 8
        d = X * cos(a) + Z * sin(a)
        spar(q, c, c + d * 0.377, 0.061, 0.039, PINE if i % 2 else WOOD)
        v = c + d * 0.339
        wheel(q, v, 0.031, Y, 0.153, CHERRY, 7)
        if not far:
            nail(q, v - Y * 0.072, 0.024, 0.017, TRIM, -Y, 6)
            block(q, v - 0.021 * d, (0.052, 0.072, 0.052), GOLD)
    n = 12 if far else 20
    hoop(q, c, 0.386, 0.026, TEA, n)
    hoop(q, c - 0.052 * Y, 0.369, 0.013, GOLD, n)
    for j in (0,) if far else (-1, 0, 1):
        hoop(q, c + 0.024 * j * Y, 0.323, 0.016, ROYAL if j else ROSE, 8)
    palm = c + 0.217 * X - 0.261 * Y
    spar(q, c - 0.168 * Y, palm + 0.093 * Y, 0.032, 0.051, GOLD)
    wheel(q, palm, 0.034, Y, 0.192, LAGOON, 8)
    nail(q, palm - 0.092 * Y, 0.036, 0.031, TRIM, -Y, 7)
    pivot("Grip", palm, "Device")


def _hammer(p: Part, far: bool) -> None:
    a = V((0.895, -0.199, BENCH + 0.041))
    b = V((1.063, -0.688, BENCH + 0.065))
    p.sweep([a, b], 0.042, CHERRY, 7, 1, X)
    d = V((0.85, 0.519, 0))
    wheel(p, b, 0.061, d, 0.327, INK, 7)
    for s in SIDES:
        wheel(p, b + 0.165 * s * d, 0.067, d, 0.042, STEEL, 8)
    if not far:
        p.sweep([a, a.lerp(b, 0.314)], 0.049, LEATHER, 8, 1, X)
        for t in (0.021, 0.291):
            wheel(p, a.lerp(b, t), 0.052, b - a, 0.018, BRONZE, 7)
    # A brass tuning fork and a model bell compare two pitches.
    block(p, (0.761, -0.467, BENCH + 0.014), (0.033, 0.394, 0.029), BRONZE)
    for s in SIDES:
        block(p, (0.761 + 0.049 * s, -0.535, BENCH + 0.023), (0.023, 0.244, 0.043), TRIM)
    block(p, (0.761, -0.412, BENCH + 0.026), (0.118, 0.029, 0.052), GOLD)
    spindle(
        p,
        1.168,
        -0.222,
        [
            (BENCH, 0.119),
            (BENCH + 0.047, 0.106),
            (BENCH + 0.081, 0.076),
            (BENCH + 0.197, 0.057),
            (BENCH + 0.216, 0.027),
        ],
        GOLD,
        9,
    )
    hoop(p, (1.168, -0.222, BENCH + 0.233), 0.031, 0.012, BRONZE, 8)


def founder(far: bool) -> None:
    c = V((0.192, -0.432, 1.498))
    p = Part("Bell testing gantry with contact gauge", "Frame")
    pivot("Device", c, "Frame")
    pivot("Clapper", c - Z * 0.166, "Device")
    q = Part("Cast bell with ranging yoke", "Device")
    tongue = Part("Swinging clapper", "Clapper")
    block(p, c - 0.681 * Z, (0.92, 0.726, 0.072), CEDAR)
    for s in SIDES:
        block(p, c + Y * s * 0.322 - Z * 0.626, (0.849, 0.044, 0.054), HONEY)
        for a in SIDES:
            spar(p, c + V((a * 0.283, s * 0.305, -0.641)), c + s * 0.305 * Y, 0.062, 0.069, CHERRY)
            if not far:
                nail(p, c + V((a * 0.24, s * 0.331, -0.556)), 0.039, 0.021, BRONZE, s * Y)
        wheel(p, c + s * 0.305 * Y, 0.073, Y, 0.162, BRONZE, 9)
        nail(p, c + s * 0.379 * Y, 0.05, 0.029, TRIM, s * Y)
    # The yoke and clapper both swing in the facade plane; the mouth is hollow.
    wheel(q, c, 0.036, Y, 0.441, IRON, 8)
    block(q, c, (0.361, 0.088, 0.086), PINE)
    for s in SIDES:
        block(q, c + 0.109 * s * X - Z * 0.071, (0.046, 0.059, 0.172), BRONZE)
        block(q, c + 0.111 * s * X, (0.068, 0.095, 0.047), GOLD)
    profile = (
        (-0.127, 0.074),
        (-0.145, 0.131),
        (-0.169, 0.166),
        (-0.327, 0.178),
        (-0.406, 0.202),
        (-0.445, 0.256),
        (-0.484, 0.258),
        (-0.489, 0.222),
        (-0.43, 0.185),
        (-0.34, 0.151),
        (-0.19, 0.128),
        (-0.16, 0.073),
    )
    mats = (GOLD, TRIM, GOLD, BRONZE, GOLD, TRIM, BRONZE, BRONZE, BRONZE, BRONZE, IRON)
    n = 11 if far else 21
    q.loft(
        [(c.z + a, r, r, c.x, c.y) for a, r in reversed(profile)], lambda i, j: mats[len(mats) - 1 - j], n
    )
    for z, r, mat in ((-0.199, 0.169, PATINA), (-0.344, 0.181, TRIM), (-0.386, 0.196, PATINA)):
        hoop(q, c + Z * z, r, 0.013, mat, 11 if far else 19, X, Y)
    if not far:
        for i in range(7):
            a = (i - 0.013) * tau / 7
            d = X * sin(a) - Y * cos(a)
            nail(q, c - 0.266 * Z + 0.168 * d, 0.029, 0.014, TRIM if i < 6 else PATINA, d, 7)
    wheel(tongue, c - 0.328 * Z, 0.018, Z, 0.316, INK, 7)
    tongue.oval(c - 0.483 * Z, (0.056, 0.056, 0.057), BRONZE, 10 if not far else 7, 5)
    wheel(tongue, c - 0.553 * Z, 0.022, Z, 0.079, GOLD, 7)
    pivot("Clap", c - 0.483 * Z, "Clapper")
    pivot("Grip", c - 0.582 * Z, "Clapper")
    _hammer(Part("A fork, a mallet and the bell maker's model", "Frame"), far)


def _mackerel(p: Part, c: V, far: bool) -> None:
    # The fish is resting on its belly. The hook is closed before it is weighed.
    profile = (
        (-0.173, 0.018, 0.023),
        (-0.132, 0.027, 0.031),
        (-0.042, 0.056, 0.062),
        (0.04, 0.072, 0.063),
        (0.127, 0.056, 0.052),
        (0.168, 0.033, 0.032),
        (0.191, 0.008, 0.013),
    )
    n = 6 if far else 10
    p.skin(
        [ellipse(c + X * x, (ry, rz), n, Y, Z) for x, ry, rz in profile],
        lambda i, j: BELLY if 0.591 < i / n < 0.879 else SCALE if i / n > 0.394 else LAPIS,
    )
    for s in SIDES:
        p.sweep(
            [c - 0.15 * X, c - 0.208 * X + 0.029 * s * Z, c - 0.243 * X + 0.078 * s * Z],
            [(0.025, 0.015), (0.027, 0.012), (0.007, 0.004)],
            FIN,
            6,
            1,
            Z,
        )
        nail(p, c + V((0.125, 0.044 * s, 0.009)), 0.024, 0.018, ICE, s * Y)
        if not far:
            nail(p, c + V((0.125, 0.061 * s, 0.009)), 0.013, 0.004, INK, s * Y)
            p.sweep(
                [c + V((0.059, 0.055 * s, 0.006)), c + V((-0.014, 0.092 * s, -0.026))],
                [(0.029, 0.013), (0.007, 0.002)],
                FIN,
                6,
                1,
                Z,
            )
            for j in range(3):
                m = c + X * (0.037 - 0.046 * j)
                p.sweep(
                    [m + Z * 0.061, m + Z * 0.038 + Y * 0.055 * s, m + Y * 0.063 * s],
                    [0.006, 0.009, 0.003],
                    AQUA,
                    5,
                    2,
                    X,
                )
    p.sweep(
        [c + Z * 0.046, c + Z * 0.078 - 0.044 * X, c + Z * 0.111 - 0.097 * X],
        [(0.058, 0.016), (0.031, 0.01), (0.007, 0.003)],
        FIN,
        6,
        1,
        X,
    )


def _platter(c: V, s: int, far: bool) -> None:
    name = "PanL" if s < 0 else "PanR"
    pivot(name, c, "Device")
    p = Part("Catch" if s < 0 else "Test weights", name)
    a = c - Z * 0.472
    n = 9 if far else 14
    spindle(
        p,
        a.x,
        a.y,
        [
            (a.z + h, r)
            for h, r in ((0, 0.146), (0.029, 0.18), (0.069, 0.228), (0.079, 0.218), (0.021, 0.141))
        ],
        lambda i, j: (BRONZE, GOLD, TRIM, BRONZE)[j],
        n,
    )
    for i in range(3):
        phi = pi * 0.5 + tau * i / 3
        point = a + V((cos(phi) * 0.221, sin(phi) * 0.221, 0.073))
        p.sweep([c, point], 0.008 if not far else 0.011, CORD, 5, 1, Z)
        if not far:
            p.oval(point, (0.019, 0.019, 0.019), IRON, 6, 4)
    p.oval(c, (0.026, 0.028, 0.025), GOLD, 8, 4)
    if s < 0:
        _mackerel(p, a + V((0.023, -0.008, 0.086)), far)
        pivot("Fish", a + 0.086 * Z, name)
    else:
        for j in range(3):
            ang = 0.24 + tau * j / 3
            x, y = a.x + 0.084 * cos(ang), a.y + 0.084 * sin(ang)
            h = 0.13 - 0.026 * j
            r = 0.061 - 0.006 * j
            spindle(
                p,
                x,
                y,
                [
                    (a.z + 0.019, r),
                    (a.z + h, r),
                    (a.z + h + 0.016, r * 0.647),
                    (a.z + h + 0.037, r * 0.713),
                ],
                lambda i, k: (PAINT, BRONZE, TRIM)[k],
                7,
            )
            if not far:
                hoop(p, (x, y, a.z + h + 0.055), 0.019, 0.008, BRONZE, 8)


def fishmonger(far: bool) -> None:
    c = V((0.399, -0.443, 1.396))
    p = Part("Pearwood scale and brass zero mark", "Frame")
    q = Part("Swinging equal-arm balance", "Device")
    pivot("Device", c, "Frame")
    block(p, c + V((0, 0.216, -0.572)), (0.395, 0.323, 0.081), CHERRY)
    block(p, c + V((0, 0.223, -0.265)), (0.105, 0.101, 0.592), WOOD)
    for s in SIDES:
        spar(p, c + V((s * 0.192, 0.223, -0.558)), c + V((0, 0.223, -0.326)), 0.052, 0.047, HONEY)
    wheel(p, c + 0.172 * Y, 0.106, Y, 0.218, BRONZE, 11)
    for i in range(-2, 3):
        a = i * 0.469
        d = 0.122 * (X * sin(a) + Z * cos(a))
        if i % 2 == 0:
            nail(p, c + 0.205 * Y + d, 0.021, 0.019, GOLD, -Y)
    wheel(q, c + 0.006 * Y, 0.076, Y, 0.107, IRON, 9)
    for s in SIDES:
        tip = c + X * s * 0.487
        spar(q, c, tip, 0.033, 0.032, HONEY)
        spar(q, c + 0.111 * Z, tip, 0.029, 0.029, GOLD)
        wheel(q, tip, 0.03, Y, 0.077, GOLD, 6)
        _platter(tip - Y * 0.068, s, far)
        if not far:
            block(q, c + X * s * 0.143 + 0.044 * Z, (0.027, 0.026, 0.092), TEAL)
    nail(q, c - 0.043 * Y, 0.054, 0.031, TRIM, -Y)
    diamond(q, c + 0.114 * Z, 0.035, 0.124, 0.044, GOLD)
    pivot("Grip", c + 0.221 * Z, "Device")
    # A short weight rack at the end of the table. All pans swing clear of it.
    c = V((1.281, -0.437, BENCH))
    block(p, c + 0.021 * Z, (0.182, 0.601, 0.048), PINE)
    for j in range(3):
        height = 0.125 + 0.044 * j
        spindle(
            p,
            c.x,
            c.y + 0.169 * (j - 1),
            [
                (c.z + 0.043, 0.073),
                (c.z + height, 0.066),
                (c.z + height + 0.021, 0.027),
                (c.z + height + 0.054, 0.034),
            ],
            lambda i, k: (INDIGO, GOLD, BRONZE)[k],
            7,
        )


TRADES = (jeweller, miller, herbalist, spinner, founder, fishmonger)
