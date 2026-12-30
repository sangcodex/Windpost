"""Two arc leaves, a clerestory with seven panes, and a double-sided tide seal."""

from __future__ import annotations

from math import cos, pi, sin

from atelier import Part, V, X, Y, Z, pivot
from carpentry import (
    CEDAR,
    GESSO,
    GREY,
    INK,
    LAGOON,
    LIGHT,
    PAINT,
    ROCK,
    SALT,
    SEAFOAM,
    TAR,
    block,
    diamond,
    nail,
    prism,
    scroll,
    spar,
    wheel,
)
from joinery import BRONZE, CHERRY, GOLD, IRON, PATINA, SIDES, TRIM, WOOD, hoop
from marks import INDIGO, TEA

PIVOT = 1.34
HINGE = 4.632
OPEN = 1.372
SPRING = 2.619


def _arc_inner(a: float) -> tuple[float, float]:
    return OPEN * cos(a), SPRING + 1.025 * sin(a)


def _voussoirs(p: Part, far: bool) -> None:
    for s in SIDES:
        for i in range(8):
            z = (i + 0.5) * SPRING / 8
            block(
                p,
                (s * 1.496, 0, z),
                (0.252, 0.411 if i % 2 else 0.438, SPRING / 8 - 0.005),
                GREY if i % 3 else ROCK,
            )
        block(p, (s * 1.495, 0, 0.174), (0.302, 0.469, 0.351), GREY)
        block(p, (s * 1.49, 0, 0.397), (0.285, 0.461, 0.107), SALT)
        block(p, (s * 1.495, 0, 2.487), (0.307, 0.472, 0.136), GREY)
        block(p, (s * 1.499, 0, 2.571), (0.303, 0.484, 0.088), SALT)
        block(p, (s * 1.337, 0, 1.293), (0.111, 0.341, 2.596), WOOD)
    count = 15
    rim = lambda a: (1.623 * cos(a), SPRING + 1.278 * sin(a))
    for j in range(count):
        a = j * pi / count
        b = (j + 1) * pi / count
        xa, za = _arc_inner(a)
        xb, zb = _arc_inner(b)
        prism(p, [(xb, zb), (xa, za), (xa, 4.116), (xb, 4.116)], -0.159, 0.159, GESSO)
        depth = 0.228 if j != 7 else 0.25
        prism(
            p,
            [_arc_inner(a), rim(a), rim(b), _arc_inner(b)],
            -depth,
            depth,
            SALT if j == 7 else GREY if j % 2 else ROCK,
        )
        if not far:
            for t in SIDES:
                x, z = rim((a + b) * 0.5)
                cut = V((x * 0.918, depth * t, SPRING + (z - SPRING) * 0.876))
                nail(p, cut, 0.033, 0.014, BRONZE, t * Y, 7)
    block(p, (0, 0, 2.665), (2.773, 0.418, 0.121), CEDAR)
    block(p, (0, 0, 2.718), (2.841, 0.441, 0.049), GOLD)
    block(p, (0, 0, 4.035), (2.758, 0.377, 0.246), CEDAR)
    block(p, (0, 0, 4.142), (2.753, 0.438, 0.104), WOOD)
    for t in SIDES:
        diamond(p, (0, 0.259 * t, 3.771), 0.112, 0.147, 0.036, PAINT)
        diamond(p, (0, 0.281 * t, 3.771), 0.044, 0.084, 0.023, TRIM)


def _fan(p: Part, far: bool) -> None:
    base = V((0, 0, 2.676))
    for i in range(1, 7):
        a = i * pi / 7
        x, z = _arc_inner(a)
        spar(p, base, (x, 0, z), 0.113, 0.061, PAINT)
    # Amber panes are inset below the semicircular ventilation slots.
    for j in range(7):
        a, b = (j + 0.042) * pi / 7, (j + 0.958) * pi / 7
        outline = []
        for q, r in ((a, 0.344), (a, 0.758), (b, 0.758), (b, 0.344)):
            outline.append((1.327 * cos(q) * r, base.z + 0.948 * sin(q) * r))
        prism(p, outline, -0.022, 0.022, LAGOON if j == 3 else LIGHT)
        if not far:
            mid = (a + b) * 0.5
            c = V((1.336 * cos(mid) * 0.588, 0, base.z + 0.917 * sin(mid) * 0.588))
            diamond(p, c, 0.08, 0.097, 0.062, GOLD if j == 3 else PAINT)
            for t in SIDES:
                nail(p, c + t * 0.024 * Y, 0.024, 0.021, TRIM, t * Y, 7)

    # A half sun standing on the lintel keeps the full aperture free.
    def sun(r: float, front: float, back: float, mat: str) -> None:
        outline = [(r * cos(j * pi / 14), 2.705 + r * sin(j * pi / 14)) for j in range(15)]
        prism(p, outline, front, back, mat)

    sun(0.406, -0.101, 0.101, BRONZE)
    sun(0.354, -0.139, 0.139, INDIGO)
    for t in SIDES:
        c = V((0, 0.151 * t, 2.86))
        p.sweep(
            [c + X * 0.181 - 0.056 * Z, c + Z * 0.107, c - X * 0.181 - 0.056 * Z],
            [0.014, 0.031, 0.014],
            TRIM,
            6,
            1,
            Y,
        )
        diamond(p, c, 0.058, 0.106, 0.069, SEAFOAM)
        if not far:
            rim = [
                V((0.324 * cos(j * pi / 13), t * 0.142, 2.705 + 0.324 * sin(j * pi / 13)))
                for j in range(14)
            ]
            p.sweep(rim, 0.016, GOLD, 6, 1, Y)


def _hinges(p: Part, far: bool) -> None:
    for s in SIDES:
        for h in (0.456, 1.285, 2.18):
            block(p, (s * 1.532, -0.233, h), (0.181, 0.097, 0.163), INK)
            # Bearing cap and knuckle share an axle. Both clear the sash during the swing.
            for j in SIDES:
                z = h + j * 0.076
                wheel(p, (s * PIVOT, -0.292, z), 0.041, Z, 0.047, BRONZE, 8)
                block(p, (s * 1.43, -0.271, z), (0.168, 0.038, 0.036), IRON)
            if not far:
                nail(p, (s * 1.52, -0.276, h), 0.037, 0.023, TRIM, -Y, 9)


def _door(s: int, far: bool) -> None:
    name = "Door" + ("L" if s < 0 else "R")
    pivot(name, (s * PIVOT, -HINGE, 0), "Front")
    p = Part("Half of a port seal " + name, name)
    x = 0.627 * s
    y = -HINGE
    # Frames enclose a cedar panel on each side with six tally studs.
    block(p, (x, y, 1.308), (1.23, 0.069, 2.564), TAR)
    for j in range(6):
        cx = x + (j - 2.5) * 0.195
        block(p, (cx, y, 1.307), (0.191, 0.097, 2.548), WOOD if j % 2 else CHERRY)
        if not far:
            for face in SIDES:
                block(p, (cx, y + face * 0.05, 1.78), (0.179, 0.011, 1.047), LAGOON if j % 2 else PAINT)
    for t in SIDES:
        block(p, (x + t * 0.535, y, 1.312), (0.137, 0.137, 2.556), CEDAR)
        block(p, (x + t * 0.475, y, 1.310), (0.021, 0.149, 2.511), GOLD)
    for z in (0.113, 1.11, 2.511):
        block(p, (x, y, z), (1.221, 0.146, 0.129), CEDAR)
    for z in (0.197, 1.213, 2.344):
        block(p, (x, y, z), (1.176, 0.152, 0.031), TRIM)
    for h in (0.456, 1.285, 2.18):
        wheel(p, (s * PIVOT, y, h), 0.04, Z, 0.102, GOLD, 9)
        for face in SIDES:
            block(p, (s * 1.146, y + 0.06 * face, h), (0.212, 0.038, 0.093), INK)
            block(p, (s * 1.261, y + 0.018 * face, h), (0.161, 0.051, 0.079), IRON)
            if not far:
                nail(p, (s * 1.191, y + 0.073 * face, h), 0.028, 0.017, GOLD, face * Y)
                diamond(p, (s * 1.06, y + 0.066 * face, h), 0.096, 0.049, 0.043, IRON)
    for face in SIDES:
        d = face * Y
        # Compass rose on both sides.
        c = V((x, y + 0.058 * face, 1.776))
        diamond(p, c, 0.413, 0.473, 0.079, TEA)
        diamond(p, c + 0.026 * d, 0.362, 0.411, 0.055, PAINT)
        diamond(p, c + 0.051 * d, 0.081, 0.262, 0.025, TRIM)
        diamond(p, c + 0.051 * d, 0.224, 0.093, 0.026, TRIM)
        nail(p, c + 0.061 * d, 0.079, 0.023, GOLD, d, 8)
        nail(p, c + 0.083 * d, 0.049, 0.013, SEAFOAM, d, 8)
        if not far:
            hoop(p, c + 0.054 * d, 0.193, 0.017, PATINA, 15)
            for i in range(6):
                nail(p, (x + (i - 2.5) * 0.169, y + 0.044 * face, 0.895), 0.037, 0.021, BRONZE, d, 8)
            scroll(p, (x, y + 0.056 * face, 0.578), 0.909 * s, 0.599, GOLD, False)
        q = V((s * 0.251, y + 0.08 * face, 1.064))
        wheel(p, q, 0.108, Y, 0.047, BRONZE, 11)
        nail(p, q + 0.021 * d, 0.067, 0.067, TRIM, d, 9)
        hoop(p, q + 0.085 * d - 0.11 * Z, 0.122, 0.023, GOLD, 12)
    pivot("Grip" + name[-1], (0.251 * s, y - 0.165, 0.954), name)


def entry(front: Part, far: bool) -> None:
    _voussoirs(front, far)
    _fan(front, far)
    _hinges(front, far)
    for s in SIDES:
        _door(s, far)
    pivot("Threshold", (0, -4.396, 0), "Frame")
