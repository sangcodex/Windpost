"""The six index drawers share their insignia with the waterfront."""

from __future__ import annotations

from math import pi, sin

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    BRONZE,
    CHERRY,
    DARK,
    GOLD,
    IRON,
    PATINA,
    SIDES,
    TAR,
    TEAL,
    TRIM,
    TURQUOISE,
    WOOD,
    plank,
    strut,
    stud,
)
from marks import FLAGS, FLAX, GRAIN, ICE, INDIGO, TEA, WAX, badge, setting

_COLUMNS = (-0.808, 0.808)
_ROWS = (1.57, 1.052, 0.534)


def _posts(p: Part) -> None:
    for s in SIDES:
        x = s * 1.574
        for t in SIDES:
            y = t * 0.318
            plank(p, (x, y, 0.076), (0.216, 0.202, 0.152), TEA, 0.025)
            plank(p, (x, y, 0.134), (0.248, 0.209, 0.044), BRONZE, 0.007)
            plank(p, (x, y, 0.168), (0.243, 0.205, 0.038), GOLD)
            plank(p, (x, y, 0.198), (0.248, 0.211, 0.035), CHERRY)
        plank(p, (1.612 * s, 0.021, 1.148), (0.11, 0.728, 1.84), WOOD, 0.022)
        plank(p, (1.683 * s, 0.021, 1.161), (0.057, 0.663, 1.765), TEA, 0.01)
        for j in (-1, 0, 1):
            plank(
                p,
                (1.714 * s, 0.024 + j * 0.209, 1.159),
                (0.021, 0.203, 1.746),
                TEAL if j else INDIGO,
                0.009,
            )
        for j in (-1, 1):
            a = V((s * 1.678, 0.022 + j * 0.341, 1.122))
            plank(p, a, (0.091, 0.083, 1.786), CHERRY, 0.013)
            for h in (0.404, 1.808):
                stud(p, (s * 1.717, 0.022 + j * 0.341, h), 0.018, TRIM, X * s)
        for j, z in enumerate((0.264, 0.797, 1.311, 1.829, 2.084)):
            plank(p, (1.686 * s, 0.009, z), (0.075, 0.741, 0.051), GOLD if not j % 2 else BRONZE)
        post = (1.617 * s, -0.346, 1.154)
        plank(p, post, (0.117, 0.114, 1.733), TEA, 0.02)
        plank(p, (post[0], -0.398, 1.15), (0.044, 0.029, 1.716), BRONZE, 0.013)
        for h in (0.288, 0.791, 1.311, 1.826, 2.056):
            plank(p, (post[0], -0.357, h), (0.139, 0.139, 0.054), GOLD, 0.006)
            stud(p, (post[0], -0.423, h), 0.018, TRIM)
    plank(p, (0, 0.01, 0.221), (3.407, 0.815, 0.092), CHERRY, 0.017)
    plank(p, (0, 0.0, 0.19), (3.404, 0.821, 0.029), INDIGO)
    plank(p, (0, 0, 0.262), (3.433, 0.853, 0.025), GOLD, 0.007)
    plank(p, (0, 0, 2.089), (3.403, 0.818, 0.085), TEA, 0.017)
    plank(p, (0, 0, 2.139), (3.414, 0.836, 0.023), GOLD, 0.011)
    for j in range(4):
        plank(p, (0, -0.3225 + 0.215 * j, 2.171), (3.45, 0.215, 0.05), CHERRY if j % 2 else WOOD, 0.008)
    for x in (-1.586, 1.586):
        for y in (-0.372, 0.372):
            plank(p, (x, y, 2.191), (0.168, 0.093, 0.014), BRONZE, 0.003)
            for h in (-0.054, 0.054):
                p.disk((x + h, y, 2.195), Z, 0.014, 0.01, TRIM, 9)


def _case() -> None:
    p = Part("Case - six bays and a narrow attic", "Frame")
    _posts(p)
    for i in range(14):
        plank(p, ((i - 6.5) * 0.225, 0.389, 1.152), (0.221, 0.054, 1.78), WOOD if i % 3 else TEA, 0.008)
    plank(p, (0, 0.013, 1.051), (0.087, 0.725, 1.578), WOOD, 0.015)
    plank(p, (0, -0.355, 1.051), (0.053, 0.052, 1.578), GOLD, 0.015)
    for h in (0.793, 1.311, 1.829):
        plank(p, (0, 0.021, h), (3.17, 0.688, 0.037), TEA, 0.009)
        plank(p, (0, -0.335, h), (3.19, 0.071, 0.033), GRAIN, 0.009)
    for x in _COLUMNS:
        for h in (0.793, 1.311, 1.829):
            plank(p, (x, 0.417, h), (1.551, 0.025, 0.088), TEA, 0.008)
        for j, h in enumerate((0.534, 1.052, 1.57)):
            for t in SIDES:
                plank(
                    p,
                    (x + 0.597 * t, 0.053, h - (0.228 if j == 0 else 0.219)),
                    (0.081, 0.585, 0.072 if j == 0 else 0.054),
                    BRONZE,
                    0.006,
                )
                plank(p, (x + t * 0.497, 0.418, h), (0.04, 0.01, 0.278), GOLD, 0.002)
    for s in SIDES:
        x = s * 1.037
        plank(p, (x, 0.001, 1.946), (1.014, 0.699, 0.198), WOOD, 0.011)
        plank(p, (x, -0.346, 1.946), (1.036, 0.061, 0.194), INDIGO, 0.012)
        for j in range(3):
            curve = [
                V(
                    (
                        x + (0.914 / 22) * (k - 11),
                        -0.377,
                        1.921 + j * 0.022 + 0.037 * sin(k * pi / 5 + j * 0.373),
                    )
                )
                for k in range(23)
            ]
            p.sweep(curve, 0.0085, TRIM if j == 1 else TURQUOISE, 5, 1, Y)
        for t in SIDES:
            stud(p, (x + t * 0.486, -0.378, 1.946), 0.021, TRIM)
    # The old builder stamped a broken seventh tooth on the ridge of the hidden drawer.
    plank(p, (0, 0.393, 1.943), (0.979, 0.069, 0.196), TAR)


def _handle(p: Part, x: float, z: float) -> None:
    for sign in SIDES:
        cx = x + 0.117 * sign
        p.disk((cx, -0.346, z + 0.022), -Y, 0.057, 0.044, BRONZE, 10)
        p.disk((cx, -0.362, z + 0.022), -Y, 0.041, 0.044, TRIM, 10)
        stud(p, (cx, -0.388, z + 0.022), 0.019, IRON)
    wire = [
        (x + a, -0.38 - 0.023 * (1 - abs(a) / 0.117), z + h)
        for a, h in (
            (-0.117, 0.021),
            (-0.127, -0.016),
            (-0.089, -0.056),
            (0, -0.066),
            (0.089, -0.056),
            (0.127, -0.016),
            (0.117, 0.021),
        )
    ]
    p.sweep(wire, 0.016, GOLD, 7, 2, X)
    p.sweep(wire[2:-2], 0.021, TEA, 8, 2, Z)
    for i in (2, -3):
        p.disk(wire[i], X, 0.022, 0.017, TRIM, 9)


def _drawer(n: int, x: float, z: float) -> None:
    name = f"Drawer{n}"
    pivot(name, (x, -0.295, z), "Frame")
    p = Part("Beech till with turned bail " + name, name)
    plank(p, (x, -0.284, z), (1.481, 0.069, 0.46), CHERRY if n % 3 else GRAIN, 0.015)
    plank(p, (x, -0.317, z), (1.418, 0.023, 0.397), TEAL if n % 2 else INDIGO, 0.01)
    for s in SIDES:
        plank(p, (x + 0.702 * s, -0.332, z), (0.021, 0.016, 0.393), GOLD, 0.005)
        plank(p, (x, -0.332, z + 0.191 * s), (1.423, 0.016, 0.015), GOLD, 0.005)
        plank(p, (x + 0.676 * s, -0.341, z), (0.025, 0.023, 0.292), WOOD, 0.004)
        _handle(p, x + s * 0.447, z)
        for sign in SIDES:
            stud(p, (x + s * 0.675, -0.339, z + 0.165 * sign), 0.019, TRIM)
            strut(
                p,
                (x + s * 0.205, -0.34, z),
                (x + s * 0.298, -0.336, z + 0.103 * sign),
                0.021,
                0.018,
                FLAGS[n - 1],
                Y,
            )
        plank(p, (x + s * 0.701, 0.048, z - 0.047), (0.047, 0.603, 0.278), CHERRY, 0.006)
    plank(p, (x, 0.034, z - 0.171), (1.422, 0.637, 0.038), WOOD, 0.012)
    plank(p, (x, 0.333, z - 0.048), (1.393, 0.047, 0.262), GRAIN, 0.011)
    setting(p, V((x, -0.34, z)), 0.182)
    badge(name, V((x, -0.357, z)), 0.181, n)
    # Hand-sewn carbon copies slant towards the customer.
    records = Part("Stitched waybills " + str(n), name)
    for j in range(4):
        xj = x + (j - 1.5) * 0.282
        width = 0.262 if j != 2 else 0.247
        h = z + 0.051 + 0.029 * sin(n * 3 + j * 7)
        for k in range(3):
            y = -0.158 + k * 0.118
            plank(
                records,
                (xj, y, (z - 0.152 + h + 0.049) * 0.5),
                (width, 0.095, h - z + 0.201),
                TEA if k == 2 else FLAX,
                0.008,
            )
            plank(
                records,
                (xj, y, h + 0.052),
                (width + 0.002, 0.099, 0.026),
                FLAGS[n - 1] if not k else (GRAIN if k == 2 else FLAX),
                0.006,
            )
            if not k:
                plank(records, (xj, y, h + 0.065), (0.071, 0.081, 0.005), ICE, 0.002)
                stud(records, (xj + 0.075, y, h + 0.069), 0.019, WAX, Z)
    for side in SIDES:
        x1 = x + 0.628 * side
        records.sweep([(x1, -0.228, z - 0.092), (x1, 0.28, z - 0.092)], 0.049, FLAX, 9, 1, Z)
        for k in (-1, 1):
            records.disk((x1, 0.127 * k, z - 0.092), Y, 0.053, 0.023, TEAL, 9)


def _secret() -> None:
    pivot("Secret", (0, -0.326, 1.948), "Frame")
    p = Part("False cornice and a dark receipt", "Secret")
    plank(p, (0, -0.323, 1.948), (1.018, 0.074, 0.182), DARK, 0.012)
    plank(p, (0, -0.361, 1.948), (0.948, 0.035, 0.156), INDIGO, 0.011)
    for i in range(-3, 4):
        z = 1.946 + 0.022 * sin(i * 0.92)
        x = 0.117 * i
        p.sweep(
            [(x - 0.024, -0.382, z - 0.047), (x, -0.399, z), (x + 0.018, -0.387, z + 0.047)],
            [0.008, 0.027, 0.013],
            PATINA if i == 3 else GOLD,
            7,
            1,
            Y,
        )
        if i == 3:
            stud(p, (x, -0.419, z - 0.006), 0.012, TRIM)
    plank(p, (0, 0.002, 1.883), (0.969, 0.595, 0.024), WOOD, 0.008)
    for s in SIDES:
        plank(p, (s * 0.482, 0.006, 1.919), (0.03, 0.617, 0.081), CHERRY, 0.004)
    plank(p, (0, 0.288, 1.919), (0.978, 0.038, 0.081), CHERRY, 0.005)
    plank(p, (0, 0.004, 1.896), (0.914, 0.557, 0.011), TEAL, 0.004)
    for i in range(3):
        plank(
            p,
            (-0.131, -0.092, 1.909 + 0.014 * i),
            (0.457, 0.282, 0.016),
            FLAX if i != 1 else GRAIN,
            0.003,
            (0, 0, (i - 2) * 0.039),
        )
    for s in SIDES:
        plank(p, (-0.137, -0.092, 1.947), (0.415, 0.011, 0.006), INDIGO, 0.002, (0, 0, 0.391 * s))
    p.disk((-0.137, -0.092, 1.958), Z, 0.063, 0.023, WAX, 12)
    p.disk((-0.137, -0.092, 1.97), Z, 0.026, 0.008, TRIM, 8)
    for i in range(7):
        p.disk((0.177 + i * 0.04, -0.125, 1.918), Z, 0.018, 0.038, GOLD if i < 6 else PATINA, 9)
    for j in range(2):
        x = 0.213 + 0.115 * j
        p.sweep([(x, -0.04, 1.944), (x, 0.178, 1.944)], 0.047, FLAX, 9, 1, X)
        p.disk((x, 0.053, 1.944), Y, 0.05, 0.022, BRONZE, 10)
    pivot("Receipt", (-0.137, -0.092, 1.977), "Secret")


def harbour_register() -> None:
    _case()
    for j, z in enumerate(_ROWS):
        for k, x in enumerate(_COLUMNS):
            _drawer(j * 2 + k + 1, x, z)
    _secret()
