"""Trade-specific silhouettes on the back rail, legible from the pier and the lane."""

from __future__ import annotations

from math import cos, sin

from atelier import Part, V, X, Y, Z
from carpentry import (
    INK,
    PINE,
    block,
    diamond,
    nail,
    spar,
    wheel,
)
from joinery import (
    BRONZE,
    CORD,
    GOLD,
    HONEY,
    PATINA,
    SIDES,
    TRIM,
    WOOD,
    hoop,
    spindle,
)
from marks import AQUA, BRIAR, HERB, ICE, LIME, PURPLE, SHELL, TEAL, WAX
from stores import BELLY, DEEP, FIN, FOAM, GILT, JADE, LAPIS, ROSE, ROYAL

BEAM = V((-0.998, 1.041, 2.343))


def _pendant(p: Part, v: V, length: float) -> V:
    c = v - length * Z
    p.sweep([v, c], 0.011, CORD, 5, 1, X)
    wheel(p, v - 0.032 * Z, 0.033, Z, 0.073, BRONZE, 6)
    return c


def _net(p: Part, far: bool) -> None:
    # A wet collecting net hangs open. Two rows of copper sinkers pull it into a catenary.
    ends = []
    for j in range(7):
        a = j - 3
        left = BEAM + X * 0.153 * a
        lower = left + V((-0.044 * a, -0.139 + 0.013 * a * a, -1.056 + 0.029 * a * a))
        mid = left.lerp(lower, 0.548) - 0.075 * Y
        p.sweep([left, mid, lower], 0.011 if far else 0.009, CORD, 5, 1, X)
        p.oval(lower, (0.043, 0.043, 0.072), GOLD if j % 2 else PATINA, 6, 3)
        p.oval(left - 0.056 * Z, (0.043, 0.049, 0.068), SHELL if j % 2 else ICE, 6, 3)
        ends.append((left, mid, lower))
    for i in (1, 2, 3, 4, 5):
        if far and not i % 2:
            continue
        points = [a.lerp(b, i * 0.37) if i < 3 else b.lerp(c, (i - 2.69) * 0.427) for a, b, c in ends]
        p.sweep(points, 0.008, CORD, 4, 1, Y)
        if not far and i in (1, 3, 5):
            x = (1, 4, 6)[i // 2]
            c = points[x]
            p.oval(c, (0.061, 0.023, 0.054), SHELL, 7, 4)
            p.oval(c - 0.023 * Y, (0.028, 0.017, 0.028), ICE, 7, 4)


def _peels(p: Part, far: bool) -> None:
    for i in range(3):
        s = i - 1
        c = _pendant(p, BEAM + X * 0.359 * s, 0.157)
        base = c + X * 0.039 * s - Z * (0.681 - 0.124 * s * s)
        spar(p, c, base, 0.039, 0.051, WOOD)
        head = base - 0.093 * Z
        p.oval(
            head,
            (0.16, 0.032, 0.218),
            PINE if i == 1 else HONEY,
            7 if far else 12,
            4 if far else 6,
            power=0.553,
        )
        if not far:
            block(p, base + 0.092 * Z, (0.056, 0.061, 0.053), BRONZE)
            for face in SIDES:
                diamond(p, head + Y * 0.03 * face, 0.078, 0.146, 0.019, WOOD)
                nail(p, head + Y * 0.035 * face, 0.031, 0.028, BRONZE, Y * face, 7)
            for j in range(3):
                wheel(p, c - 0.094 * Z - j * 0.025 * Z, 0.045, Z, 0.021, CORD, 7)


def _medicine(p: Part, far: bool) -> None:
    for j in range(3):
        v = BEAM + X * 0.358 * (j - 1)
        c = _pendant(p, v, 0.218 + 0.17 * (j % 2))
        wheel(p, c, 0.043, Z, 0.092, WAX, 7)
        for i in range(5 if far else 9):
            a = i * 2.391
            d = X * cos(a) + Y * sin(a)
            tip = c + d * 0.165 - Z * (0.356 - 0.085 * cos(2 * a))
            p.sweep(
                [c, c + d * 0.142 - 0.206 * Z, tip],
                [0.019, (0.056, 0.026), 0.007],
                HERB if (i + j) % 2 else LIME,
                5,
                1 if far else 2,
                Z.cross(d),
            )
            if not far and i % 2:
                p.oval(tip, (0.05, 0.041, 0.063), BRIAR if j % 2 == 0 else PURPLE, 8, 4)


def _weaving(p: Part, far: bool) -> None:
    for i in range(3):
        mat = (ROYAL, DEEP, JADE)[i]
        x = BEAM.x + (i - 1) * 0.321
        top = BEAM.z
        end = top - 0.778 - 0.314 * (i % 2)
        rows = []
        for j in range(8):
            z = end + (top - end) * (0, 0.061, 0.096, 0.139, 0.197, 0.243, 0.887, 1)[j]
            y = BEAM.y + 0.065 * sin(j * 0.731 + i * 0.441)
            rows.append(
                [
                    (x - 0.151, y - 0.022, z),
                    (x + 0.151, y - 0.022, z),
                    (x + 0.151, y + 0.022, z),
                    (x - 0.151, y + 0.022, z),
                ]
            )
        p.skin(rows, lambda a, b, mat=mat: (mat, FOAM, mat, GILT, mat, mat, FOAM)[b], soft=False)
        if far:
            continue
        for j in range(6):
            base = V((x + (j - 2.5) * 0.048, rows[0][0][1] + 0.02, end + 0.011))
            p.sweep([base, base - Z * 0.039, base - Z * 0.087], [0.011, 0.008, 0.017], GILT, 5, 1, Y)
        for s in SIDES:
            c = V((x, BEAM.y + sin(i * 0.441 + 4.022) * 0.065 + 0.021 * s, (top + end) * 0.5))
            diamond(p, c, 0.117, 0.163, 0.041, ROSE)
            diamond(p, c + 0.021 * s * Y, 0.086, 0.128, 0.034, mat)
            diamond(p, c + 0.046 * s * Y, 0.049, 0.076, 0.028, GILT)


def _chimes(p: Part, far: bool) -> None:
    for i in range(5):
        v = BEAM + X * 0.222 * (i - 2)
        c = _pendant(p, v, 0.283 + 0.155 * i)
        profile = ((-0.208, 0.104), (-0.167, 0.101), (-0.113, 0.069), (-0.026, 0.054), (0.012, 0.019))
        spindle(
            p,
            c.x,
            c.y,
            [(c.z + z, r) for z, r in profile],
            lambda a, b, i=i: TRIM if b == 0 else PATINA if i % 2 else GOLD,
            7 if far else 10,
        )
        p.oval(c - 0.227 * Z, (0.035, 0.034, 0.052), INK, 7, 4)
        if not far:
            hoop(p, c - 0.116 * Z, 0.071, 0.008, BRONZE, 9, X, Y)
            nail(p, c + V((0, -0.06, -0.088)), 0.022, 0.015, TRIM, -Y)


def _smoke(p: Part, far: bool) -> None:
    for i in range(4):
        c = _pendant(p, BEAM + X * (i - 1.5) * 0.27, 0.207 + 0.148 * (i % 2))
        h = 0.742 - 0.12 * (i % 3)
        wheel(p, c, 0.038, Z, 0.051, BRONZE, 7)
        profiles = ((0, 0.013), (0.089, 0.017), (0.33, 0.055), (0.584, 0.103), (0.827, 0.091), (1, 0.031))
        p.loft(
            [(c.z - h * f, r, 0.77 * r, c.x, c.y) for f, r in reversed(profiles)],
            lambda a, b, i=i: BELLY if a in (8, 9, 0) else TEAL if i % 2 == 0 else LAPIS,
            7 if far else 10,
        )
        for s in SIDES:
            p.sweep(
                [c - 0.171 * h * Z, c + V((s * 0.101, 0.015, -0.033))],
                [0.017, (0.036, 0.019)],
                FIN,
                6,
                1,
                X,
            )
            d = c + V((0.023, s * 0.053, -0.846 * h))
            nail(p, d, 0.03, 0.019, ICE, s * Y, 7)
            nail(p, d + 0.018 * Y * s, 0.019, 0.011, INK, s * Y, 6)
            if not far:
                p.sweep(
                    [c + V((s * 0.081, 0, -0.691 * h)), c + V((s * 0.117, 0, -0.533 * h))],
                    [(0.046, 0.012), (0.006, 0.005)],
                    FIN,
                    5,
                    1,
                    Z,
                )
                for k in (0, 1, 2):
                    a = c - Z * (0.412 + k * 0.093) * h
                    p.sweep(
                        [a + Y * s * 0.053 + 0.019 * X, a + Y * s * 0.077, a + Y * s * 0.046 - X * 0.055],
                        0.008,
                        AQUA,
                        4,
                        1,
                        Z,
                    )


def rail(index: int, far: bool) -> None:
    p = Part("Work hung up to dry", "Frame")
    (_net, _peels, _medicine, _weaving, _chimes, _smoke)[index - 1](p, far)
