"""Pearl boxes, the miller's quern, and a cold herbal press."""

from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from carpentry import (
    CEDAR,
    GREY,
    LAGOON,
    LEATHER,
    PAINT,
    PINE,
    ROCK,
    SALT,
    TAR,
    block,
    nail,
    spar,
    wheel,
)
from fitments import BENCH
from joinery import (
    BRONZE,
    CHERRY,
    CLAY,
    GLAZE,
    GOLD,
    HONEY,
    MINT,
    PATINA,
    SIDES,
    TRIM,
    WOOD,
    hoop,
    spindle,
)
from market import CORAL, CRUMB, OYSTER, SPRUCE, WHEAT, _phial
from marks import BRIAR, CRUST, FLAX, HERB, ICE, INDIGO, LIME, PURPLE, SHELL, TEAL, YELLOW

NACRE = "Eye_MoonPearl_FDF4BC"
MALLOW = "Paint_Blossom_F0829A"
FOOD = "Paint_Milled_E7CD8A"


def _fan(q: Part, c: V, lid: bool, far: bool) -> None:
    """Polar ribs. A pair of continuous sheets are joined at all four edges."""
    s = 1 if lid else -1
    n = 12 if far else 32
    length = 4 if far else 7

    def vertex(i: int, j: int, outside: int) -> V:
        f = j / length
        t = 0.055 + 0.945 * f if lid else 0.16 + 0.84 * f
        phi = i * 2 / n - 1
        x = 0.419 * sin(phi * 1.262)
        z = 0.02 + 0.152 * (1 - phi**2) * sin(pi * f) + 0.014 * (1 - phi**2) * f
        fold = 0.5 - 0.5 * cos(phi * 8 * pi)
        z += fold * 0.009 * sin(f * pi * 0.816)
        y = -(0.568 - 0.244 * phi**2 + 0.026 * fold)
        return c + V((t * x, t * y, s * (z + 0.029 * outside)))

    idx = [[[q.vertex(vertex(i, j, d)) for i in range(n + 1)] for j in range(length + 1)] for d in range(2)]

    def face(v, mat: str) -> None:
        q.face(v[::-1] if lid else v, mat)

    for j in range(length):
        for i in range(n):
            a, b = idx[0][j : j + 2]
            face((a[i], b[i], b[i + 1], a[i + 1]), OYSTER if lid else SHELL)
            a, b = idx[1][j : j + 2]
            rim = CORAL if i % max(2, n // 8) == 0 else SHELL if lid else MALLOW
            face((a[i], a[i + 1], b[i + 1], b[i]), rim)
        for i in (0, n):
            low = idx[0][j][i], idx[0][j + 1][i]
            high = idx[1][j + 1][i], idx[1][j][i]
            face(low + high if i == n else (low + high)[::-1], SHELL)
    for i in range(n):
        for j in (0, length):
            front = idx[0][j][i], idx[0][j][i + 1], idx[1][j][i + 1], idx[1][j][i]
            face(front if not j else front[::-1], OYSTER)
    if far:
        return
    for i in range(n // 16, n, n // 8):
        path = [vertex(i, j, 0) for j in range(length + 1)]
        q.sweep(
            path, [0.003 + 0.009 * j / length for j in range(length + 1)], SHELL if lid else ICE, 5, 1, X
        )
    edge = [vertex(i, length, 0) for i in range(n + 1)]
    q.sweep(edge, 0.011, TRIM, 5, 1, Z)


def _jeweller(p: Part, far: bool) -> None:
    c = V((0.986, -0.439, BENCH))
    block(p, c + 0.046 * Z, (0.644, 0.672, 0.093), CHERRY)
    block(p, c + 0.101 * Z, (0.603, 0.647, 0.044), INDIGO)
    for s in SIDES:
        block(p, c + X * s * 0.303 + 0.105 * Z, (0.034, 0.672, 0.057), HONEY)
        block(p, c + Y * s * 0.317 + 0.105 * Z, (0.626, 0.032, 0.057), HONEY)
    levels = 8 if far else 14
    for i in range(levels):
        a = tau * i / levels
        x, y = 0.23 * cos(a), 0.255 * sin(a)
        r = 0.034 if not far else 0.047
        q = c + V((x, y, 0.119 + r))
        p.oval(q, (r, r, r), MINT if not i % 3 else NACRE, 6 if far else 9, 3 if far else 5)
    if not far:
        p.rim(ellipse(c + Z * 0.15, (0.23, 0.255), 28), 0.006, TRIM, 4)
    # A branching red mariner's coral on a copper pedestal in the middle of the necklace.
    spindle(p, c.x, c.y, [(BENCH + 0.12, 0.127), (BENCH + 0.172, 0.116), (BENCH + 0.19, 0.05)], GOLD, 9)
    root = c + 0.158 * Z
    p.sweep(
        [
            root,
            root + V((-0.034, 0, 0.14)),
            root + V((0.047, 0.034, 0.257)),
            root + V((0.043, 0.043, 0.454)),
        ],
        [0.043, 0.032, 0.023, 0.016],
        CORAL,
        7,
        2 if not far else 1,
        Y,
    )
    for j in range(3):
        s = (-1, 1, -1)[j]
        a = root + V((-0.031 if j == 0 else 0.031, 0.019 * j, 0.13 + j * 0.073))
        b = a + V((s * 0.114, 0.018, 0.057))
        d = a + V((s * 0.133, 0, 0.177))
        p.sweep([a, b, d], [0.027, 0.022, 0.009], CORAL, 6, 2 if not far else 1, Y)
        p.oval(d, (0.021, 0.021, 0.021), SHELL, 6, 3)
        if not far:
            p.sweep(
                [b, b + V((s * 0.05, 0.022, 0.041)), b + V((s * 0.062, 0.028, 0.082))],
                [0.017, 0.015, 0.01],
                MALLOW,
                6,
                2,
                Y,
            )


def jeweller(far: bool) -> None:
    c = V((0.165, -0.161, 1.047))
    pivot("Device", c, "Frame")
    pivot("Pearl", c + V((0, -0.328, -0.036)), "Frame")
    pivot("Grip", c + V((0, -0.559, 0.064)), "Device")
    p = Part("The last pearl on a cushion of shell", "Frame")
    q = Part("Sunrise nacre lid", "Device")
    _fan(p, c, False, far)
    _fan(q, c, True, far)
    # The hinge sleeve is split from two capped trunnions. Only the centre leaf rotates.
    wheel(q, c, 0.049, X, 0.121, GOLD, 8)
    for s in SIDES:
        wheel(p, c + s * 0.091 * X, 0.051, X, 0.056, PATINA, 8)
        block(p, c + V((0.094 * s, 0.031, -0.131)), (0.05, 0.059, 0.262), BRONZE)
    block(p, c + V((0, -0.022, -0.069)), (0.21, 0.142, 0.039), BRONZE)
    d = c + V((0, -0.328, -0.036))
    p.oval(d, (0.097, 0.097, 0.097), NACRE, 9 if far else 16, 6 if far else 10)
    p.oval(d - 0.106 * Z, (0.139, 0.126, 0.049), MALLOW, 9 if far else 14, 5)
    spindle(
        p, d.x, d.y, [(BENCH - 0.001, 0.253), (BENCH + 0.031, 0.264), (BENCH + 0.079, 0.183)], BRONZE, 10
    )
    if not far:
        hoop(p, d - Z * 0.092, 0.101, 0.014, TRIM, 14, X, Y)
        p.oval(d + V((0.039, -0.074, 0.045)), (0.024, 0.012, 0.021), ICE, 8, 4)
        hoop(p, d - Z * 0.235, 0.242, 0.019, PAINT, 15, X, Y)
    _jeweller(Part("Coral tree and fine pearls", "Frame"), far)


def _bread(p: Part, far: bool) -> None:
    c = V((0.948, -0.508, BENCH))
    block(p, c + 0.049 * Z, (0.641, 0.616, 0.098), CHERRY)
    block(p, c + 0.103 * Z, (0.611, 0.582, 0.044), FLAX)
    for s in SIDES:
        block(p, c + s * 0.296 * X + 0.142 * Z, (0.052, 0.622, 0.164), HONEY)
        block(p, c + s * 0.276 * Y + 0.132 * Z, (0.593, 0.043, 0.125), PINE)
    for i in range(3):
        q = c + V((0.114 * (i % 2) - 0.019, 0.119 * (i - 1), 0.178 + 0.076 * i))
        p.oval(q, (0.203, 0.148, 0.1), CRUST if i % 2 == 0 else CRUMB, 9 if far else 13, 4 if far else 7)
        if far:
            continue
        for j in range(3):
            tip = q + X * 0.087 * (j - 1)
            p.sweep(
                [
                    tip + V((-0.026, -0.107, 0.042)),
                    tip + Z * (0.104 - 0.012 * abs(j - 1)),
                    tip + V((0.038, 0.106, 0.049)),
                ],
                [0.006, 0.026, 0.009],
                YELLOW,
                6,
                3,
                X,
            )
    if far:
        return
    for i in range(3):
        a = c + V((0.143 - 0.021 * i, 0.238, 0.096))
        b = a + V((0.105 * (1 - i), -0.036, 0.293 + 0.074 * i))
        p.sweep([a, b], 0.009, WHEAT, 5, 1, X)
        for k in range(7):
            v = a.lerp(b, 0.694 + 0.052 * k)
            p.oval(
                v, (0.019, 0.017, 0.051), YELLOW, 7, 4, tilt=(0, 0.263 * (1 - i) + 0.379 * (-1) ** k, 0.11)
            )


def miller(far: bool) -> None:
    c = V((0.164, -0.417, 1.082))
    pivot("Device", c, "Frame")
    p = Part("Oak frame and miller's spout", "Frame")
    q = Part("Runner stone and hand spindle", "Device")
    block(p, c - 0.219 * Z, (0.602, 0.588, 0.159), CEDAR)
    for s in SIDES:
        block(p, c + X * 0.279 * s - 0.209 * Z, (0.052, 0.615, 0.172), HONEY)
    for j in range(3):
        lift = 0.037 * j - 0.107
        wheel(p, c + Z * lift, 0.326, Z, 0.067, (BRONZE, ROCK, GREY)[j], 11 if far else 17)
    block(p, c - 0.326 * Y - 0.088 * Z, (0.171, 0.169, 0.079), GOLD)
    block(p, c - 0.412 * Y - 0.093 * Z, (0.124, 0.01, 0.038), TAR)
    # A wooden nut keys the rotating stone. The white grain at the eye remains in the hopper.
    spindle(
        q,
        c.x,
        c.y,
        [(c.z + 0.006, 0.317), (c.z + 0.093, 0.324), (c.z + 0.153, 0.272), (c.z + 0.18, 0.105)],
        lambda i, j: ROCK if j == 0 else SALT if j == 1 else GREY,
        11 if far else 17,
    )
    wheel(q, c + 0.118 * Z, 0.304, Z, 0.038, BRONZE, 11 if far else 17)
    wheel(q, c + 0.181 * Z, 0.126, Z, 0.047, HONEY, 9)
    wheel(q, c + 0.204 * Z, 0.083, Z, 0.017, FOOD, 9)
    v = c + X * 0.209
    spindle(
        q,
        v.x,
        v.y,
        [
            (v.z + 0.116, 0.043),
            (v.z + 0.188, 0.048),
            (v.z + 0.221, 0.029),
            (v.z + 0.344, 0.026),
            (v.z + 0.361, 0.04),
            (v.z + 0.395, 0.04),
        ],
        lambda i, j: (GOLD, LAGOON, PINE, BRONZE, TRIM)[j],
        7,
    )
    pivot("Grip", v + 0.293 * Z, "Device")
    if not far:
        for i in range(12):
            a = (i + 0.058) * tau / 12
            d = X * cos(a) + Y * sin(a)
            spar(q, c + d * 0.133 + Z * 0.174, c + d * 0.287 + 0.152 * Z, 0.008, 0.023, PATINA, Z)
            nail(q, c + 0.317 * d + 0.052 * Z, 0.024, 0.01, TRIM, d, 6)
        wheel(p, c - 0.271 * Z - 0.371 * Y, 0.082, Z, 0.041, CLAY, 10)
        wheel(p, c - 0.249 * Z - 0.371 * Y, 0.077, Z, 0.018, FOOD, 9)
        for j in range(6):
            a = tau * j / 6
            q.oval(c + 0.212 * Z + 0.046 * (cos(a) * X + sin(a) * Y), (0.016, 0.009, 0.008), YELLOW, 6, 3)
    _bread(Part("Three oat loaves for the dawn watch", "Frame"), far)


def _flower(p: Part, c: V, s: int, j: int, far: bool) -> None:
    tip = c + V((0.211 * s, -0.014 + 0.054 * j, 0.33 + 0.061 * j))
    mid = c + V((0.09 * s, 0.027 * j, 0.233))
    p.sweep([c, mid, tip], [0.012, 0.008, 0.005], SPRUCE, 5, 1 if far else 2, X)
    for i in range(3):
        start = mid.lerp(tip, i * 0.241)
        d = V((s * (-1) ** i * 0.127, 0.018 - 0.051 * i, 0.116))
        p.sweep(
            [start, start + d * 0.471 - 0.016 * Z, start + d],
            [0.006, (0.047, 0.017), 0.004],
            HERB if i % 2 else LIME,
            6,
            1 if far else 2,
            X,
        )
    if far:
        p.oval(tip, (0.058, 0.044, 0.049), BRIAR, 7, 4)
        return
    for k in range(6):
        a = k * tau / 6
        p.oval(
            tip + V((cos(a) * 0.038, 0, sin(a) * 0.038)), (0.03, 0.021, 0.029), BRIAR if j else MALLOW, 7, 4
        )
    p.oval(tip - Y * 0.014, (0.029, 0.022, 0.029), YELLOW, 8, 4)


def _pharmacy(p: Part, far: bool) -> None:
    c = V((1.042, -0.281, BENCH))
    spindle(
        p,
        c.x,
        c.y,
        [
            (BENCH, 0.116),
            (BENCH + 0.171, 0.14),
            (BENCH + 0.281, 0.075),
            (BENCH + 0.291, 0.084),
            (BENCH + 0.322, 0.084),
        ],
        GLAZE,
        10,
    )
    hoop(p, c + 0.236 * Z, 0.099, 0.011, TRIM, 10, X, Y)
    for i in range(2):
        _flower(p, c + 0.276 * Z, 2 * i - 1, i, far)
    vials = Part("Two messages in glass", "Frame", lambda v: v + Z * (BENCH - 0.108))
    _phial(vials, 0.781, -0.584, 0.547, 0.117, TEAL, far)
    _phial(vials, 1.05, -0.617, 0.492, 0.108, PURPLE, far)
    if not far:
        block(p, (1.26, -0.601, BENCH + 0.026), (0.133, 0.296, 0.054), FLAX)
        block(p, (1.26, -0.601, BENCH + 0.049), (0.041, 0.303, 0.025), LEATHER)
        nail(p, (1.26, -0.601, BENCH + 0.061), 0.029, 0.013, BRONZE)


def herbalist(far: bool) -> None:
    # The wearer lifts the pestle vertically. The convex foot clears the glazed lip.
    c = V((0.202, -0.423, BENCH))
    p = Part("Green glaze and a wreath of spring herbs", "Frame")
    q = Part("Polished hardwood pestle", "Device")
    n = 11 if far else 18
    spindle(
        p,
        c.x,
        c.y,
        [
            (BENCH + a, r)
            for a, r in (
                (0, 0.21),
                (0.059, 0.206),
                (0.107, 0.163),
                (0.143, 0.194),
                (0.196, 0.262),
                (0.34, 0.316),
                (0.373, 0.323),
                (0.391, 0.304),
                (0.376, 0.261),
                (0.267, 0.216),
                (0.196, 0.155),
            )
        ],
        lambda i, j: (PAINT, GOLD, INDIGO, GLAZE, GLAZE, BRONZE, GOLD, CLAY, GLAZE, PAINT)[j],
        n,
    )
    wheel(p, c + 0.221 * Z, 0.184, Z, 0.042, HERB, n)
    v = c + 0.247 * Z
    pivot("Device", v, "Frame")
    spindle(
        q,
        v.x,
        v.y,
        [
            (v.z + a, r)
            for a, r in (
                (0, 0.052),
                (0.027, 0.091),
                (0.085, 0.087),
                (0.142, 0.048),
                (0.325, 0.039),
                (0.363, 0.062),
                (0.406, 0.059),
                (0.444, 0.035),
                (0.505, 0.049),
                (0.528, 0.044),
            )
        ],
        lambda i, j: (GREY, SALT, ROCK, HONEY, BRONZE, TEAL, TRIM, CHERRY, GOLD)[j],
        8 if far else 12,
    )
    # The rear guide and runner share the action. The stop keeps the handle above the plants.
    rear = c + 0.344 * Y
    block(p, rear + 0.359 * Z, (0.144, 0.057, 0.72), WOOD)
    for z in (0.068, 0.71):
        block(p, rear + z * Z, (0.172, 0.092, 0.039), BRONZE)
    block(q, c + V((0, 0.161, 0.522)), (0.079, 0.305, 0.047), PINE)
    block(q, c + V((0, 0.282, 0.522)), (0.229, 0.041, 0.048), GOLD)
    for s in SIDES:
        block(q, c + V((s * 0.098, 0.354, 0.522)), (0.035, 0.121, 0.047), GOLD)
    block(q, c + 0.416 * Y + 0.522 * Z, (0.232, 0.037, 0.054), LAGOON)
    wheel(q, c + 0.521 * Z, 0.051, Z, 0.053, GOLD, 9)
    pivot("Grip", v + 0.431 * Z, "Device")
    for k in range(7):
        a = tau * k / 7
        d = X * cos(a) + Y * sin(a)
        tip = c + d * (0.281 if k != 1 else 0.229) + (0.442 + 0.035 * cos(a)) * Z
        p.sweep(
            [c + 0.14 * d + 0.237 * Z, c + 0.183 * d + 0.371 * Z, tip],
            [0.016, (0.065, 0.025), 0.006],
            LIME if k % 2 else HERB,
            6,
            1 if far else 2,
            Z.cross(d),
        )
        if not far:
            p.oval(c + 0.172 * d + 0.29 * Z, (0.052, 0.048, 0.049), BRIAR if k % 2 else MALLOW, 7, 4)
            nail(p, c + 0.283 * d + 0.245 * Z, 0.029, 0.021, TRIM, d)
    _pharmacy(Part("Petals and delivery phials", "Frame"), far)
