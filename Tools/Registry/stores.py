"""Reeled silk, bronze bells with signal clappers, and the last mackerel in ice."""

from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse
from freight import DECK, HEMP
from joinery import (
    BRONZE,
    DARK,
    GOLD,
    HONEY,
    IRON,
    MINT,
    PATINA,
    SIDES,
    SILVER,
    STEEL,
    TRIM,
    WOOD,
    hoop,
    spindle,
)
from marks import AQUA, ICE, INDIGO, PURPLE, SURF, TEA, TEAL, WAX
from mathutils import Euler
from wharf import _beam, _stud

ROYAL = "Fabric_Madder_963446"
ROSE = "Fabric_Thread_E0867C"
DEEP = "Fabric_Tapestry_4C406D"
GILT = "Fabric_Ikat_FFD883"
FOAM = "Fabric_Pale_A9E5D9"
JADE = "Fabric_Silk_2A8588"
BALLAST = "Fabric_Felt_863337"
WHITE = "Ceramic_Spray_DAEFED"
FROST = "Glass_Frost_A4D7D5"
SCALE = "Eye_Mackerel_3589B4"
LAPIS = "Eye_Shadow_274D6D"
FIN = "Paint_Fin_FC8F53"
BELLY = "Paint_Belly_FFEAC0"


def _spool(c: V, r: float, height: float, mat: str, thread: str, far: bool) -> None:
    p = Part("Load - spool and silk binding", "Load")
    n = 7 if far else 13
    h = c.z + height
    spindle(
        p,
        c.x,
        c.y,
        [
            (c.z, r),
            (c.z + 0.027, r),
            (c.z + 0.036, r * 0.861),
            (h - 0.036, r * 0.861),
            (h - 0.029, r),
            (h, r),
        ],
        lambda i, j: mat if j == 2 else HONEY if j != 1 else TEA,
        n,
    )
    _stud(p, (c.x, c.y, h - 0.005), r * 0.329, 0.037, WOOD, Z, n)
    _stud(p, (c.x, c.y, h + 0.029), r * 0.189, 0.006, DARK, Z, n)
    if far:
        return
    for end in (0.068, 0.799):
        hoop(p, c + height * end * Z, r * 0.882, 0.01, thread, 13, X, Y)
    for j in range(3):
        t = h - 0.18 + 0.051 * j
        hoop(p, (c.x, c.y, t), r * 0.871, 0.006, thread if j == 2 else mat, 14, X, Y)
    for s in SIDES:
        path = []
        for k in range(8):
            a = -pi * 0.856 + k * 0.329
            rho = r * 0.895
            path.append(
                V((c.x + rho * cos(a), c.y + rho * sin(a), c.z + (0.5 + s * (k - 3.5) * 0.078) * height))
            )
        p.sweep(path, 0.009, thread, 6, 1, Z)


def fleece(far: bool) -> None:
    k = Part("Load - folded brocades and shears", "Load")
    _spool(V((-0.286, -0.169, DECK)), 0.142, 0.491, JADE, FOAM, far)
    _spool(V((-0.268, 0.153, DECK)), 0.164, 0.686, ROYAL, ROSE, far)
    _spool(V((0.023, 0.156, DECK)), 0.131, 0.577, PURPLE, GILT, far)
    _spool(V((0.303, 0.154, DECK)), 0.125, 0.497, JADE, GILT, far)
    for i in range(4):
        z = DECK + 0.059 + 0.115 * i
        mat = (ROYAL, FOAM, DEEP, ROSE)[i]
        if far:
            _beam(k, (0.147, -0.169, z), (0.538, 0.275, 0.117), mat)
        else:
            k.sweep(
                [(-0.122, -0.169, z), (0.416, -0.169, z)], [(0.138, 0.059)] * 2, mat, 14, 1, Y, power=0.676
            )
            for s in SIDES:
                path = ellipse((0.149 + s * 0.158, -0.169, z), (0.138, 0.06), 16, Y, Z, 0.676)
                k.rim(path, 0.006, GILT, 5)
            k.sweep(
                [(0.416, -0.253, z), (0.427, -0.161, z - 0.015), (0.416, -0.096, z + 0.012)],
                0.005,
                GILT,
                6,
                2,
                X,
            )
    k.sweep(
        [
            (0.15, -0.302, 0.548),
            (0.15, -0.302, 0.571),
            (0.15, -0.283, 0.578),
            (0.15, -0.038, 0.578),
            (0.15, -0.032, 0.534),
        ],
        [(0.036, 0.012)] * 5,
        JADE,
        6,
        1,
        X,
    )
    # Spindle-keeper's two shears lie across the topmost bolt.
    if not far:
        c = V((0.161, -0.157, 0.599))
        for s in SIDES:
            tip = c + 0.131 * X + 0.067 * s * Y
            grip = c - 0.119 * X - 0.041 * s * Y
            k.sweep(
                [c - 0.11 * X - s * 0.041 * Y, c, tip],
                [(0.008, 0.012), (0.019, 0.012), (0.001, 0.003)],
                SILVER,
                7,
                1,
                Y,
            )
            hoop(k, grip, 0.039, 0.009, GOLD, 12, X, Y)
        _stud(k, c, 0.021, 0.021, GOLD, Z, 9)
        _stud(k, c + 0.019 * Z, 0.012, 0.006, IRON, Z, 8)


def _bronze(c: V, amount: float, tilt, far: bool, small: bool = False) -> None:
    basis = Euler(tilt).to_matrix()
    p = Part("Load - flared harbor bell", "Load", lambda v: c + amount * (basis @ v))
    # The lower lip curls inside the bell. The clapper remains visible below it.
    cross = [
        (0.274, 0.053),
        (0.263, 0.102),
        (0.216, 0.152),
        (0.145, 0.181),
        (0.065, 0.227),
        (0.009, 0.257),
        (0, 0.283),
        (0.035, 0.286),
        (0.053, 0.269),
        (0.069, 0.238),
        (0.212, 0.179),
        (0.352, 0.152),
        (0.402, 0.124),
        (0.423, 0.068),
        (0.43, 0.044),
    ]
    tone = STEEL if small else BRONZE
    main = PATINA if small else GOLD
    p.loft(
        [(z, r, r) for z, r in cross],
        lambda i, j: IRON if j < 5 else tone if j in (5, 7, 9, 11, 12) else main,
        9 if far else 15,
    )
    p.sweep([(0, 0, 0.29), (0, 0, -0.039)], 0.019, IRON, 6, 1)
    p.oval((0, 0, -0.031), (0.066, 0.064, 0.071), main, 7 if far else 11, 4 if far else 6)
    hoop(p, (0, 0, 0.464), 0.063, 0.023, BRONZE, 8 if far else 12)
    if far:
        return
    for h, r in ((0.077, 0.235), (0.202, 0.186), (0.311, 0.161)):
        hoop(p, (0, 0, h), r, 0.012, TRIM if not small else GOLD, 15, X, Y)
    c0 = V((0, -0.176, 0.223))
    _stud(p, c0, 0.064, 0.017, INDIGO, -Y, 12)
    _stud(p, c0 - 0.016 * Y, 0.043, 0.009, TRIM, -Y, 10)
    _stud(p, c0 - 0.024 * Y, 0.024, 0.011, MINT, -Y, 8)
    for j in range(9):
        a = j * tau / 9
        d = V((cos(a), sin(a), 0))
        _stud(p, d * 0.208 + Z * 0.129, 0.014, 0.022, PATINA if j == 6 else TRIM, d, 6)


def toll(far: bool) -> None:
    k = Part("Load - bell brace and wrapped yoke", "Load")
    k.oval((0, 0.009, 0.244), (0.459, 0.36, 0.152), BALLAST, 8 if far else 15, 4 if far else 6, power=0.49)
    _bronze(V((0, 0.052, 0.446)), 1.056, (0.105, 0, -0.127), far)
    _bronze(V((-0.246, -0.174, 0.395)), 0.609, (-0.216, -0.386, 0.129), far, True)
    _bronze(V((0.259, -0.178, 0.406)), 0.592, (0.338, 0.201, -0.091), far, True)
    # A pair of straps share the ring and loop back over the carrying beam.
    for s in SIDES:
        path = [
            (0.123 * s, 0.181, 1.051),
            (0.107 * s, 0.18, 1.142),
            (0.077 * s, 0.067, 1.149),
            (0.037 * s, -0.009, 0.991),
            (0.017 * s, 0.032, 0.925),
            (0.056 * s, 0.119, 0.969),
            (0.126 * s, 0.178, 1.053),
        ]
        k.sweep(path, [(0.027, 0.017)] * len(path), WAX if s == 1 else HEMP, 6, 1 if far else 2, X)
        if not far:
            _stud(k, (0.061 * s, 0.028, 1.057), 0.013, 0.027, TRIM, -Y)
    if not far:
        for j in range(5):
            a = j * 0.059
            k.sweep(
                [(-0.324, -0.22 + a, 0.248), (-0.337, -0.152 + a, 0.327), (-0.298, -0.066 + a, 0.324)],
                [(0.024, 0.017)] * 3,
                ROYAL,
                6,
                2,
                Y,
            )


def _fish(c: V, tilt, length: float, far: bool, hue: str) -> None:
    axes = Euler(tilt).to_matrix()
    p = Part("Load - striped channel mackerel", "Load", lambda q: c + axes @ q * length)
    body = [
        (-0.326, 0.02, 0.024),
        (-0.257, 0.04, 0.054),
        (-0.135, 0.091, 0.079),
        (0.059, 0.118, 0.097),
        (0.184, 0.102, 0.093),
        (0.245, 0.069, 0.074),
        (0.303, 0.014, 0.034),
    ]
    n = 6 if far else 12
    if not far:
        bands = [body[0], body[1]]
        for x, d, h in body[2:4]:
            ox, od, oh = bands[-1]
            for j in range(1, 6 if x < 0 else 8):
                t = j / (5 if x < 0 else 7)
                bands.append((ox + (x - ox) * t, od + (d - od) * t, oh + (h - oh) * t))
        body = bands + body[4:]

    def paint(i, j):
        if i >= n * 0.615 and i < n * 0.863:
            return BELLY
        if not far and j in (3, 7, 11) and i < n / 2:
            return AQUA if j == 7 else TEAL
        return LAPIS if 0.131 <= i / n < 0.324 else hue

    p.skin([ellipse((x, 0, 0), (d, h), n, Y, Z) for x, d, h in body], paint)
    for s in SIDES:
        p.sweep(
            [(-0.26, 0, 0), (-0.347, 0, 0.055 * s), (-0.428, 0, 0.139 * s)],
            [(0.043, 0.013), (0.056, 0.029), (0.006, 0.008)],
            FIN,
            5 if far else 7,
            1,
            Z,
        )
        _stud(p, (0.197, s * 0.08, 0.011), 0.036, 0.021, ICE, Y * s, 8)
        _stud(p, (0.201, s * 0.099, 0.015), 0.021, 0.01, INDIGO, Y * s, 8)
        if not far:
            _stud(p, (0.209, s * 0.108, 0.021), 0.007, 0.005, WHITE, Y * s, 6)
    p.sweep(
        [(0.019, 0, 0.067), (-0.079, 0, 0.106), (-0.152, 0, 0.163)],
        [(0.108, 0.019), (0.067, 0.013), (0.002, 0.003)],
        FIN,
        6,
        1,
        X,
    )
    if far:
        return
    for s in SIDES:
        p.sweep(
            [(0.134, s * 0.062, 0.07), (0.119, s * 0.106, -0.005), (0.153, s * 0.059, -0.073)],
            [0.006, 0.012, 0.005],
            LAPIS,
            6,
            2,
            X,
        )
        p.sweep(
            [(0.074, s * 0.106, 0.008), (0.014, s * 0.139, -0.024), (-0.041, s * 0.156, -0.058)],
            [(0.016, 0.007), (0.037, 0.013), (0.004, 0.006)],
            FIN,
            6,
            2,
            Z,
        )
        p.sweep(
            [(0.295, s * 0.017, -0.017), (0.263, s * 0.054, -0.032), (0.229, s * 0.072, -0.031)],
            [0.003, 0.006, 0.001],
            LAPIS,
            5,
            2,
            Y,
        )


def catch(far: bool) -> None:
    k = Part("Load - sawed ice and cedar paddle", "Load")
    k.loft(
        [(DECK, 0.433, 0.318), (0.251, 0.462, 0.343), (0.311, 0.444, 0.326), (0.345, 0.407, 0.288)],
        WHITE,
        9 if far else 16,
        power=0.424,
    )
    for j in range(6 if far else 24):
        a = j * 2.39996
        q = V((0.388 * cos(a), 0.302 * sin(a), 0.328 + 0.028 * sin(j * 3)))
        k.oval(
            q,
            (0.072, 0.055, 0.064),
            FROST if j % 3 else WHITE,
            5,
            3,
            tilt=(a, 0.63, 1.127 * a),
            power=0.581,
        )
    _fish(V((0.079, -0.155, 0.43)), (-0.83, -0.066, 0.011), 1.079, far, SCALE)
    _fish(V((-0.047, 0.174, 0.436)), (-0.737, 0.024, 3.034), 0.946, far, TEAL)
    _fish(V((0.016, 0.009, 0.539)), (-0.961, -0.031, -0.369), 0.807, far, SURF)
    if far:
        return
    # The old hook is deliberately lashed to the carrier below the ice, clear of the fillets.
    c = V((0.291, -0.439, 0.219))
    k.sweep(
        [
            c + Z * 0.128,
            c + Z * 0.021,
            c + X * 0.017 - Z * 0.051,
            c + X * 0.076 - Z * 0.054,
            c + X * 0.096 - Z * 0.007,
            c + X * 0.066 - Z * 0.021,
        ],
        [0.011, 0.009, 0.008, 0.009, 0.007, 0.002],
        SILVER,
        7,
        2,
        Y,
    )
    hoop(k, c + Z * 0.124, 0.028, 0.009, IRON, 12)
    k.sweep(
        [c + Z * 0.122, c + Z * 0.157 + Y * 0.016, c + Z * 0.164 + Y * 0.105, c + Z * 0.051 + Y * 0.162],
        0.012,
        HEMP,
        6,
        2,
        X,
    )
