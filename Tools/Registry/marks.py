"""A shared set of coloured reliefs. One unit is the radius of the metal setting."""

from __future__ import annotations

from collections.abc import Callable
from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, ellipse
from joinery import BRONZE, GOLD, MINT, SIDES, SILVER, TRIM, hoop

INDIGO = "Paint_Oil_173950"
TEA = "Wood_Walnut_643338"
GRAIN = "Wood_Cider_CB8050"
WAX = "Paint_SealingWax_C73F37"
FLAX = "Fabric_Linen_F2DCBC"
PURPLE = "Fabric_Logwood_76588E"
ORANGE = "Paint_Tangerine_F79946"
BRIAR = "Paint_Rosehip_E45766"
SHELL = "Ceramic_Conch_FFAC85"
CRUST = "Paint_Biscuit_E1883A"
YELLOW = "Paint_Honey_FFDB7C"
TEAL = "Paint_Channel_22898D"
LIME = "Paint_Samphire_94CA51"
HERB = "Paint_Savory_3FAD75"
AQUA = "Paint_Foam_8AE0CA"
SURF = "Paint_Wake_38BDD5"
ICE = "Paint_Pearl_FFF3CE"
SLATE = "Stone_Storm_495560"
CHALK = "Stone_Greystone_938E86"
GLINT = "Glow_Guide_FFB763"
FLAGS = (BRIAR, CRUST, HERB, PURPLE, GOLD, SURF)


def _shell(p: Part) -> None:
    center = V((-0.089, -0.12, 0.142))
    for j in range(5):
        a = 0.28 + 0.254 * j
        p.oval(center + (X * cos(a) + Z * sin(a)) * 0.475, (0.143, 0.078, 0.143), SHELL, 7, 3)
    path = [
        center + (X * cos(tau * k / 16) + Z * sin(tau * k / 16)) * (0.49 - k * 0.0175) for k in range(26)
    ]
    path = [(0.209, -0.1, -0.585), (0.482, -0.12, -0.266)] + path
    p.sweep(
        path,
        [0.093, 0.167] + [0.174 - k * 0.00473 for k in range(26)],
        lambda i, j: SHELL if j % 5 else ICE,
        8,
        1,
        Y,
    )
    rib = [v - Y * (0.174 - k * 0.00473) for k, v in enumerate(path[3:23])]
    p.sweep(rib, 0.022, BRIAR, 4, 1, Y)
    p.sweep(
        [
            (0.33, -0.116, -0.369),
            (0.237, -0.109, -0.496),
            (0.033, -0.084, -0.618),
            (-0.254, -0.094, -0.648),
        ],
        [0.136, 0.132, 0.085, 0.038],
        SHELL,
        7,
        1,
        Y,
    )
    p.oval((0.373, -0.246, -0.418), (0.224, 0.064, 0.098), ICE, 9, 5, tilt=(0, 0.957, 0))
    p.oval((0.38, -0.287, -0.416), (0.161, 0.041, 0.064), BRIAR, 8, 4, tilt=(0, 0.957, 0))
    p.oval((-0.491, -0.113, -0.444), (0.105, 0.104, 0.105), MINT, 8, 4)


def _bread(p: Part) -> None:
    p.oval((0, -0.112, -0.075), (0.744, 0.178, 0.419), CRUST, 14, 6, tilt=(0, -0.31, 0), power=0.78)
    for k in (-1, 0, 1):
        x = k * 0.29
        path = [
            (x + 0.115, -0.252, -0.275 + x * 0.31),
            (x, -0.301, -0.047 + x * 0.31),
            (x - 0.153, -0.257, 0.142 + x * 0.31),
        ]
        p.sweep(path, [0.019, 0.075, 0.012], ICE, 7, 2, Y)
    for k in range(3):
        x = -0.324 + 0.232 * k
        z = 0.385 + 0.034 * k
        p.sweep(
            [(x, -0.059, z), (x + 0.051, -0.071, z + 0.125), (x - 0.061, -0.05, z + 0.26)],
            [0.034, 0.045, 0.009],
            YELLOW,
            6,
            2,
            Y,
        )
    for k in range(5):
        x = -0.362 + k * 0.15
        p.oval((x, -0.247, -0.327 + 0.32 * x), (0.027, 0.029, 0.034), YELLOW, 6, 3)


def _herbs(p: Part) -> None:
    for side in SIDES:
        root = V((-0.115 * side, -0.081, -0.69))
        p.sweep(
            [root, (0, -0.127, -0.317), (0.285 * side, -0.06, 0.483)], [0.049, 0.042, 0.031], HERB, 6, 2, Y
        )
        for k in range(3):
            a = V((side * (0.041 + 0.092 * k), -0.073, k * 0.246 - 0.324))
            b = a + V((side * (0.68 - 0.212 * k), -0.022, 0.259 + 0.137 * k))
            p.sweep(
                [a, (a + b) * 0.5 - Z * 0.06, b],
                [0.046, (0.197, 0.094), 0.012],
                LIME if (side + k) % 2 else HERB,
                8,
                2,
                Z,
            )
            p.sweep(
                [a - Y * 0.054, (a + b) * 0.5 - Y * 0.098 - Z * 0.06, b - Y * 0.009],
                [0.022, 0.028, 0.004],
                AQUA,
                4,
                1,
                Y,
            )
    for j in range(3):
        p.oval(
            ((j - 1) * 0.144, -0.143, 0.29 if j != 1 else 0.44),
            (0.101, 0.151, 0.132),
            BRIAR if j == 2 else SHELL,
            8,
            4,
        )
    p.sweep([(-0.178, -0.167, -0.386), (0.166, -0.177, -0.442)], 0.068, YELLOW, 6, 1, Z)


def _thread(p: Part) -> None:
    across = (X + Z * 0.238).normalized()
    up = across.cross(Y)
    c = V((-0.092, -0.09, 0.017))
    for side in SIDES:
        d = c + up * 0.508 * side
        p.sweep([d - across * 0.493, d + across * 0.493], 0.099, YELLOW, 7, 1, Y)
    for j in range(6):
        d = c + up * (j - 2.5) * 0.14
        p.sweep([d - across * 0.375, d + across * 0.375], 0.091, BRIAR if j % 2 else PURPLE, 7, 1, Y)
    for sign in SIDES:
        p.sweep(
            [
                c - across * 0.361 + sign * up * 0.397 - Y * 0.087,
                c + across * 0.361 - sign * up * 0.311 - Y * 0.084,
            ],
            0.036,
            SHELL,
            6,
            1,
            Y,
        )
    p.sweep(
        [(0.311, -0.072, -0.424), (0.576, -0.06, -0.21), (0.542, -0.062, 0.178), (0.312, -0.092, 0.256)],
        0.038,
        BRIAR,
        5,
        3,
        Y,
    )
    p.sweep([(0.571, -0.092, -0.316), (0.378, -0.124, 0.462)], [0.01, 0.041], SILVER, 6, 1, Y)
    p.rim(ellipse((0.35, -0.104, 0.521), (0.056, 0.086), 9, X, up), 0.026, ICE, 4)


def _bell(p: Part) -> None:
    hoop(p, (0, -0.082, 0.553), 0.143, 0.057, TRIM, 12)
    p.oval((0, -0.123, -0.49), (0.131, 0.108, 0.156), BRONZE, 8, 4)
    p.loft(
        [
            (-0.447, 0.619, 0.169, 0, -0.068),
            (-0.349, 0.617, 0.198, 0, -0.087),
            (-0.199, 0.424, 0.203, 0, -0.056),
            (0.292, 0.351, 0.145, 0, -0.074),
            (0.445, 0.246, 0.135, 0, -0.064),
            (0.485, 0.046, 0.067, 0, -0.068),
        ],
        GOLD,
        12,
    )
    p.sweep([(-0.546, -0.178, -0.369), (0, -0.286, -0.377), (0.546, -0.178, -0.369)], 0.055, TRIM, 6, 2, Y)
    p.disk((0, -0.236, 0.016), -Y, 0.175, 0.06, BRONZE, 10)
    p.disk((0, -0.274, 0.016), -Y, 0.112, 0.045, MINT, 8)
    for s in SIDES:
        p.sweep(
            [(0.529 * s, -0.074, 0.347), (0.643 * s, -0.072, 0.151), (0.658 * s, -0.072, -0.047)],
            [0.01, 0.042, 0.009],
            ICE,
            5,
            2,
            Y,
        )


def _fish(p: Part) -> None:
    c = V((0.127, -0.099, -0.014))
    p.oval(c, (0.573, 0.157, 0.359), SURF, 12, 6)
    p.oval((0.175, -0.161, -0.164), (0.43, 0.109, 0.207), AQUA, 11, 5)
    for side in SIDES:
        tail = V((-0.678, -0.09, 0.351 * side))
        p.sweep(
            [c - 0.409 * X, tail * 0.5 + V((-0.245, -0.049, 0)), tail],
            [0.126, (0.144, 0.084), 0.013],
            ORANGE,
            7,
            2,
            Z,
        )
        p.sweep(
            [c, c + side * 0.296 * Z, c - 0.264 * X + side * 0.536 * Z],
            [0.051, (0.173, 0.089), 0.013],
            ORANGE if side == 1 else AQUA,
            7,
            2,
            X,
        )
    p.disk((0.411, -0.243, 0.062), -Y, 0.109, 0.051, ICE, 10)
    p.disk((0.429, -0.273, 0.053), -Y, 0.064, 0.046, INDIGO, 9)
    for j in range(2):
        x = 0.091 - 0.187 * j
        p.sweep(
            [(x, -0.226, 0.221), (x - 0.096, -0.274, 0.026), (x - 0.043, -0.268, -0.175)],
            [0.022, 0.053, 0.014],
            TEAL,
            6,
            2,
            Y,
        )


MARQUES: tuple[Callable[[Part], None], ...] = (_shell, _bread, _herbs, _thread, _bell, _fish)


class _FarRelief(Part):
    """Retain the legible profile of the metal stamp beyond the harbor approach."""

    def oval(self, center, radii, mat, n=12, bands=7, **kw):
        return super().oval(center, radii, mat, max(5, n // 2), 3, **kw)

    def sweep(self, pts, radii, mat, n=8, steps=3, guide=X, **kw):
        return super().sweep(pts, radii, mat, 4, 1, guide, **kw)

    def disk(self, c, normal, r, depth, mat, n=14):
        a = normal * (depth * 0.5)
        self.sweep([V(c) - a, V(c) + a], r, mat, n, 1, X)


def badge(bone: str, where: V, radius: float, berth: int, *, reverse=False, far=False) -> None:
    sign = -1 if reverse else 1

    def place(q):
        return V(where) + radius * V((q.x * sign, (q.y * 1.21 + 0.074) * sign, q.z))

    relief = _FarRelief if far else Part
    work = relief(f"Pier {berth} relief {'out' if reverse else 'in'}", bone, place)
    MARQUES[berth - 1](work)
    for k in range(berth):
        alpha = ((berth - 1) * 0.5 - k) * 0.185
        work.disk((0.87 * sin(alpha), -0.072, -0.87 * cos(alpha)), -Y, 0.054, 0.078, TRIM, 6)


def setting(p: Part, c: V, radius: float, normal: V = -Y, *, simple=False) -> None:
    p.disk(c, normal, radius, radius * 0.145, BRONZE, 20 if simple else 28)
    p.disk(
        c + normal * 0.071 * radius, normal, radius * 0.933, radius * 0.045, INDIGO, 20 if simple else 28
    )
    hoop(p, c + normal * 0.084 * radius, 0.962 * radius, 0.043 * radius, TRIM, 20 if simple else 28)
