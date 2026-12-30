"""Edible, medicinal and marine shipments. Each can be removed while the carrier remains."""

from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z
from freight import DECK, HEMP
from joinery import CHERRY, CORD, GOLD, HONEY, MINT, SIDES, TRIM, TURQUOISE, hoop, spindle
from marks import AQUA, BRIAR, CRUST, FLAX, HERB, ICE, INDIGO, LIME, PURPLE, SHELL, TEAL, WAX, YELLOW
from mathutils import Euler
from wharf import _beam, _stud

SHADOW = "Fabric_Seaweed_294552"
CORAL = "Ceramic_Coral_D75454"
OYSTER = "Ceramic_Oyster_FDF7DF"
SPRUCE = "Leaf_Sprig_2C6F55"
SALT = "Fabric_Saltbag_E8BE7B"
WHEAT = "Paint_Wheat_FFB64C"
CRUMB = "Paint_Toasted_AD5428"
POPPY = "Paint_Seed_562638"


def _shell(c: V, angle, scale: float, hot: bool, far: bool) -> None:
    axes = Euler(angle).to_matrix()
    p = Part("Load - spiral shell", "Load", lambda q: c + (axes @ q) * scale)
    n = 13 if far else 25
    coral = CORAL if hot else "Ceramic_Violet_8A66AB"
    rim = SHELL if hot else "Ceramic_Pink_E6A7AC"
    path = []
    thickness = []
    for i in range(n):
        t = i / (n - 1)
        a = -0.826 + t * 1.73 * tau
        r = 0.165 * (1 - t) ** 2 + 0.007
        path.append(V((r * cos(a), -0.097 * t, r * sin(a))))
        width = 0.123 * (1 - t) ** 1.56 + 0.009
        thickness.append((width, width * 0.969))
    p.sweep(
        path, thickness, rim if far else lambda i, j: OYSTER if j % 5 == 1 else rim, 6 if far else 11, 1, Y
    )
    throat = [V((-0.099, -0.04, -0.207)), V((0.027, -0.01, -0.163)), path[0]]
    p.sweep(throat, [0.042, 0.078, 0.114], rim, 7 if far else 10, 1 if far else 2, Y)
    p.oval(
        (0.104, -0.119, -0.107),
        (0.134, 0.054, 0.083),
        OYSTER,
        7 if far else 11,
        3 if far else 5,
        tilt=(0, -0.351, 0),
    )
    p.oval(
        (0.113, -0.15, -0.103),
        (0.103, 0.035, 0.062),
        coral,
        6 if far else 10,
        3 if far else 5,
        tilt=(0, -0.351, 0),
    )
    if far:
        for j in (2, 3, 4):
            a = j * 1.73 * tau / (n - 1) - 0.826
            rise = V((cos(a), 0, sin(a))) * thickness[j][0]
            p.sweep(
                [path[j] + rise * 0.723, path[j] + rise * 1.603 - Y * 0.054],
                [0.041, 0.001],
                OYSTER,
                5,
                1,
                Y,
            )
        return
    strip = [pt - Y * thickness[j][0] for j, pt in enumerate(path)]
    p.sweep(strip, [0.013 - 0.01 * i / n for i in range(n)], coral, 5, 1, Y)
    for j in range(3, 11):
        a = j * 1.73 * tau / (n - 1) - 0.826
        q = path[j]
        out = V((cos(a), 0, sin(a)))
        r = thickness[j][0]
        p.sweep(
            [q + out * r * 0.731, q + out * (r + 0.024) - Y * 0.02, q + out * (r + 0.066) - 0.058 * Y],
            [0.034, 0.026, 0.001],
            OYSTER,
            7,
            2,
            Y,
        )


def shells(far: bool) -> None:
    p = Part("Load - knotted pearl net", "Load")
    p.loft(
        [(DECK, 0.359, 0.288), (0.229, 0.415, 0.324), (0.389, 0.459, 0.367), (0.418, 0.398, 0.305)],
        SHADOW,
        10 if far else 18,
        power=0.747,
    )
    _shell(V((-0.185, 0.062, 0.562)), (0.026, -0.592, -0.243), 1.112, True, far)
    _shell(V((0.184, 0.053, 0.541)), (-0.05, 0.468, 0.191), 0.932, False, far)
    _shell(V((-0.021, -0.184, 0.463)), (-0.812, 0.189, 0.129), 0.631, True, far)
    for j in range(6):
        a = j * tau / 6
        q = V((0.351 * cos(a), 0.282 * sin(a), 0.422 + 0.01 * (j % 2)))
        p.oval(
            q, (0.059, 0.058, 0.061), OYSTER if j in (1, 3, 4) else MINT, 6 if far else 10, 3 if far else 5
        )
    if far:
        return
    for j in range(3):
        c = V((0.287 + 0.048 * j, -0.311 + 0.026 * j, 0.389))
        for k in range(3):
            p.oval(c + (k - 1) * 0.025 * X + Z * 0.027 * sin(k), (0.026, 0.026, 0.027), OYSTER, 8, 5)
    # A piece of reclaimed sail lies between the shell ridges and the woven basket.
    for sign in SIDES:
        for i in range(3):
            x = sign * (0.237 + 0.049 * i)
            arc = [
                V((x, -0.227, 0.401)),
                V((x - 0.027 * sign, -0.144, 0.436)),
                V((x + 0.036 * sign, -0.043, 0.449)),
                V((x + 0.025 * sign, 0.072, 0.417)),
            ]
            p.sweep(
                arc,
                [(0.027, 0.018), (0.04, 0.039), (0.047, 0.044), (0.041, 0.024)],
                SHADOW if i != 1 else INDIGO,
                7,
                2,
                X,
            )
            p.sweep([q + Z * 0.017 for q in arc], 0.006, TURQUOISE if i != 2 else TEAL, 5, 2, Y)
    # The net runs from the inner lip over the front corner like a string of pearls.
    knots = []
    for j in range(6):
        a = 0.134 * j + 0.028
        c = V((0.443 * sin(a), -0.377 * cos(a), 0.41))
        line = [
            c + Y * 0.08 + Z * 0.032,
            c,
            c + V((0.018, -0.05, -0.014)),
            c + V((0.044, -0.059, -0.095 - 0.023 * (j % 2))),
        ]
        p.sweep(line, 0.008, HEMP, 6, 2, X)
        knots.append(line)
        p.oval(line[-1], (0.021, 0.021, 0.021), OYSTER, 8, 4)
    for k in (1, 2, 3):
        p.sweep([line[k] for line in knots], 0.006, CORD, 5, 1, Z)


def _loaf(c: V, spin: float, slant: float, length: float, far: bool) -> None:
    turn = Euler((slant, 0, spin)).to_matrix()
    p = Part("Load - scored loaf", "Load", lambda q: c + turn @ q)
    rows = p.oval(
        (0, 0, 0),
        (0.099, 0.118, length),
        CRUST,
        7 if far else 12,
        4 if far else 7,
        power=0.81,
        tint=lambda q, i, j: (1, 0.719 + 0.25 * (q.z / length), 0.681 + 0.296 * (q.z / length)),
    )
    for i in range(3):
        z = (i - 0.72) * 0.533 * length
        y = -0.116 * (1 - 0.28 * (z / length) ** 2)
        a = V((-0.065, y + 0.026, z - 0.022))
        b = V((0.065, y + 0.028, z + 0.022))
        p.sweep(
            [a, (a + b) * 0.5 - Y * 0.037, b],
            [0.003, 0.024, 0.002],
            YELLOW,
            5 if far else 8,
            1 if far else 2,
            Y,
        )
        if far:
            continue
        p.sweep(
            [a - Z * 0.016, (a + b) * 0.5 - Y * 0.04 - Z * 0.017, b - Z * 0.016],
            [0.001, 0.011, 0.001],
            CRUMB,
            5,
            2,
            Y,
        )
        for n in (8, 10):
            q = V(rows[i + 3][n])
            p.oval(q, (0.005, 0.004, 0.009), POPPY, 5, 3, tilt=(0.124, 0.294 * (n - 9), 0.086))


def _fold(p: Part, far: bool) -> None:
    path = [
        (-0.273, 0.206),
        (-0.329, 0.311),
        (-0.365, 0.379),
        (-0.407, 0.382),
        (-0.434, 0.322),
        (-0.449, 0.222),
    ]
    for i in range(1 if far else 7):
        x = 0.302
        n = 1 if far else 7
        a = x + 0.252 * (i / n - 0.5)
        b = a + 0.252 / n
        rows = []
        for j, (y, z) in enumerate(path):

            def drape(x, y, z, phase=j):
                return V((x, y - 0.011 * sin(71 * x), z + 0.009 * sin(47 * x + phase * 0.11)))

            rows.append(
                [
                    drape(a, y, z - 0.007),
                    drape(b, y, z - 0.007),
                    drape(b, y, z + 0.007),
                    drape(a, y, z + 0.007),
                ]
            )
        p.skin(rows, WAX if i % 3 == 1 or far else FLAX)
    if not far:
        p.sweep(
            [(0.302 + i * 0.041, -0.46, 0.252 + 0.007 * cos(i * 2)) for i in range(-3, 4)],
            0.007,
            CRUST,
            6,
            1,
            Z,
        )


def loaves(far: bool) -> None:
    k = Part("Load - flour wrap and reaped wheat", "Load")
    _beam(k, (0, 0.012, 0.182), (0.864, 0.641, 0.194), FLAX)
    _fold(k, far)
    _loaf(V((-0.327, -0.147, 0.482)), -0.124, -0.304, 0.246, far)
    _loaf(V((-0.137, -0.117, 0.553)), 0.074, -0.295, 0.306, far)
    _loaf(V((0.088, -0.128, 0.505)), 0.069, -0.213, 0.268, far)
    _loaf(V((-0.299, 0.137, 0.538)), -0.284, -0.143, 0.31, far)
    _loaf(V((-0.083, 0.144, 0.55)), 0.281, -0.193, 0.317, far)
    k.loft(
        [
            (0.245, 0.161, 0.229, 0.285, 0.062),
            (0.283, 0.178, 0.245, 0.285, 0.067),
            (0.507, 0.174, 0.244, 0.278, 0.074),
            (0.603, 0.093, 0.102, 0.295, 0.107),
            (0.642, 0.054, 0.051, 0.32, 0.117),
            (0.679, 0.083, 0.101, 0.332, 0.117),
            (0.715, 0.116, 0.117, 0.353, 0.102),
        ],
        SALT,
        8 if far else 14,
        1 if far else 2,
        warp=lambda q, a: q + V((0, 0.016 * cos(7 * a), 0.012 * sin(8 * a))),
    )
    spindle(k, 0.319, 0.113, [(0.618, 0.085), (0.657, 0.071)], WAX, 9)
    for j in (0, 3) if far else range(4):
        c = V((0.217 + j * 0.05, -0.096, 0.412))
        vec = V((0.091 * (j - 1.5), 0.031, 0.417 + 0.087 * sin(j)))
        k.sweep([c, c + vec], [0.012, 0.006], WHEAT, 5, 1)
        if far:
            k.sweep([c + vec * 0.734, c + vec * 0.92, c + vec * 1.139], [0.026, 0.045, 0.003], YELLOW, 5, 1)
            continue
        for i in range(4):
            q = c + vec * (0.743 + 0.083 * i)
            for s in SIDES:
                tip = q + X * s * (0.034 - i * 0.003) + vec * 0.125
                k.sweep(
                    [q, q.lerp(tip, 0.489), tip],
                    [0.009, 0.019, 0.001],
                    YELLOW if s == 1 else WHEAT,
                    6,
                    1,
                    X,
                )
    if not far:
        c = V((0.311, -0.168, 0.471))
        k.disk(c, -Y, 0.044, 0.026, WAX, 11)
        _stud(k, c - 0.015 * Y, 0.019, 0.006, GOLD, -Y, 8)


def _herb(c: V, s: int, far: bool) -> None:
    k = Part("Load - bunch of bitter herbs", "Load")
    k.sweep(
        [c + Y * 0.052 + Z * 0.126, c + Y * 0.053 + Z * 0.224, c - Y * 0.047 + Z * 0.224, c - Z * 0.054],
        0.02 if far else 0.013,
        HEMP,
        6,
        1,
        X,
    )
    k.sweep([c + Z * 0.112, c, c - Z * 0.177], [0.048, 0.023, 0.046], SPRUCE, 6, 1, X)
    k.disk(c, -Z, 0.047, 0.045, WAX, 7)
    for j in range(5 if far else 12):
        a = tau * j / 5.451
        d = V((cos(a), sin(a), 0))
        start = c - Z * (0.004 + 0.011 * j)
        length = 0.183 + 0.042 * sin(j * 7)
        end = start + d * (0.117 + 0.018 * cos(j)) - Z * length
        knee = start.lerp(end, 0.461) + d * 0.047
        k.sweep(
            [start, knee, end],
            [0.017, (0.055, 0.024), 0.001],
            (HERB if j % 3 else LIME) if s < 0 else (SPRUCE if j % 3 else HERB),
            5 if far else 7,
            1 if far else 2,
            Z.cross(d),
        )
        if not far:
            k.sweep([start + d * 0.009, knee + d * 0.019, end], [0.006, 0.008, 0.001], AQUA, 4, 2, X)
    for i in range(2 if far else 5):
        x = (i - 2) * 0.042 if not far else 0.031 * (i - 0.5)
        a = V((x, -0.116 - 0.024 * cos(i * 2), -0.191 + 0.05 * (i % 2)))
        k.sweep([c, c + a], 0.009, SPRUCE, 4, 1, Z)
        k.oval(c + a, (0.031, 0.027, 0.046), BRIAR if s == 1 else PURPLE, 6 if far else 9, 4)


def _phial(k: Part, x: float, y: float, h: float, r: float, color: str, far: bool) -> None:
    spindle(
        k,
        x,
        y,
        [
            (DECK, r * 0.771),
            (0.157, r),
            (h - 0.166, r),
            (h - 0.121, r * 0.841),
            (h - 0.098, r * 0.427),
            (h - 0.041, r * 0.338),
            (h - 0.013, r * 0.41),
        ],
        color,
        7 if far else 11,
    )
    k.disk((x, y, h - 0.008), Z, 0.366 * r, 0.039, HONEY, 7)
    if far:
        return
    k.disk((x, y, h - 0.043), Z, 0.472 * r, 0.021, TRIM, 10)
    k.disk((x, y - r, h - 0.208), -Y, 0.059, 0.012, ICE, 12)
    k.disk((x, y - r - 0.01, h - 0.209), -Y, 0.032, 0.017, BRIAR, 8)
    k.sweep(
        [(x - 0.029, y - r - 0.006, h - 0.164), (x + 0.029, y - r - 0.006, h - 0.164)], 0.003, HERB, 5, 1, Y
    )


def remedies(far: bool) -> None:
    k = Part("Load - glazed medicine bottles and pestle", "Load")
    for s in SIDES:
        _herb(V((0.179 * s, 0.176, 0.848)), s, far)
    _phial(k, -0.303, -0.149, 0.588, 0.126, TEAL, far)
    _phial(k, -0.061, -0.182, 0.537, 0.112, PURPLE, far)
    _phial(k, -0.194, 0.177, 0.496, 0.118, BRIAR, far)
    x, y = 0.255, -0.137
    spindle(
        k,
        x,
        y,
        [
            (DECK, 0.134),
            (0.149, 0.151),
            (0.208, 0.124),
            (0.353, 0.171),
            (0.442, 0.179),
            (0.454, 0.139),
            (0.386, 0.127),
            (0.325, 0.031),
        ],
        lambda i, j: (INDIGO, AQUA, TEAL, GOLD, ICE, INDIGO, INDIGO)[j],
        8 if far else 14,
    )
    k.sweep(
        [(x, y, 0.324), (x + 0.04, y + 0.047, 0.449), (x + 0.165, y + 0.098, 0.637)],
        [0.079, 0.038, 0.029],
        CHERRY,
        7 if far else 11,
        1,
    )
    if not far:
        hoop(k, (x, y, 0.381), 0.176, 0.016, GOLD, 16, X, Y)
        for j in range(5):
            v = V((x + 0.107 * cos(1.27 * j), y + 0.083 * sin(1.27 * j), 0.418))
            k.oval(v, (0.049, 0.021, 0.062), LIME if j % 2 else HERB, 8, 4, tilt=(0.51, 0.39, j))
