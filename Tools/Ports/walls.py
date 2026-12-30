"""Structural bays, real openings, erosion courses and light grilles on both wall faces."""

from __future__ import annotations

from math import cos, pi, sin

from atelier import Part, V, X, Y, Z, pivot
from carpentry import (
    CEDAR,
    DAMP,
    FOOT,
    GESSO,
    GREY,
    GROWTH,
    LAGOON,
    PAINT,
    PINE,
    PLASTER,
    ROCK,
    SALT,
    SEAFOAM,
    SLATE,
    block,
    diamond,
    lamp,
    nail,
    scroll,
    spar,
    wheel,
)
from joinery import BRONZE, CHERRY, GOLD, HONEY, IRON, PATINA, SIDES, TRIM, WOOD
from marks import AQUA, GLINT, TEAL
from mathutils import Matrix


def _openings(p: Part, cuts, low, high, depth, tone, offset=0) -> None:
    for a, b in cuts:
        if b > a:
            block(p, ((a + b) / 2, offset, (low + high) / 2), (b - a, depth, high - low), tone)


def _stone(p: Part, a: float, b: float, far: bool) -> None:
    span = b - a
    if far:
        block(p, ((a + b) / 2, 0, 0.132), (span, 0.344, 1.19), ROCK)
        block(p, ((a + b) / 2, 0, 0.721), (span, 0.417, 0.173), GREY)
        return
    palette = (GREY, SLATE, ROCK, SLATE, GREY, ROCK, ROCK)
    block(p, ((a + b) / 2, 0, 0.129), (span, 0.291, 1.184), DAMP)
    for i in range(4):
        z0 = FOOT + 0.299 * i
        count = round(span / (0.903 if i % 2 else 1.126))
        for j in range(count):
            x = a + span * (j + 0.5) / count
            hue = palette[(i * 5 + j * j + 3 * j) % len(palette)] if i > 0 else DAMP
            depth = 0.351 + 0.007 * sin(i * 2 + j * 5)
            block(p, (x, 0, z0 + 0.149), (span / count - 0.011, depth, 0.289), hue)
            if i == 1 and j % 2:
                q = V((x - span / count * 0.341, -depth / 2, 0.013))
                line = [q + X * k * 0.073 + Z * (0.014 * sin(k * 2.418) - 0.011 * k) for k in range(5)]
                p.sweep(line, [0.004, 0.026, 0.014, 0.031, 0.002], GROWTH, 5, 1, Y)
            if i == 3 and j % 3 == 0:
                for t in (0, 1):
                    q = V((x - 0.21 + 0.184 * t, -depth / 2, z0 + 0.291))
                    p.sweep(
                        [q - X * 0.114, q - Z * 0.051, q + X * 0.046], [0.002, 0.014, 0.003], SALT, 5, 1, Y
                    )
    block(p, ((a + b) * 0.5, 0, 0.734), (span, 0.392, 0.109), GREY)
    block(p, ((a + b) * 0.5, 0, 0.797), (span, 0.421, 0.043), SALT)
    block(p, ((a + b) * 0.5, 0, 0.842), (span, 0.345, 0.057), CEDAR)


def _post(p: Part, x: float, far: bool) -> None:
    block(p, (x, 0, 2.483), (0.161, 0.396, 3.306), CEDAR)
    block(p, (x, 0, 1.017), (0.204, 0.411, 0.288), PAINT)
    block(p, (x, 0, 0.905), (0.226, 0.431, 0.057), GOLD)
    block(p, (x, 0, 3.811), (0.211, 0.432, 0.184), CHERRY)
    if far:
        return
    block(p, (x, 0, 3.881), (0.239, 0.437, 0.044), BRONZE)
    for sign in SIDES:
        d = V((0, sign, 0))
        block(p, (x, 0.199 * sign, 2.302), (0.078, 0.013, 2.247), WOOD)
        for h in (0.998, 1.288, 3.301):
            nail(p, V((x, 0.198 * sign, h)), 0.023, 0.019, TRIM, d, 7)


def _grille(p: Part, x: float, w: float, far: bool) -> None:
    # Leave a continuous through-light between each pair of muntins.
    base = 0.984
    top = 3.263
    block(p, (x, 0, top + 0.034), (w + 0.142, 0.415, 0.122), CEDAR)
    block(p, (x, 0, base - 0.079), (w + 0.194, 0.469, 0.127), PAINT)
    block(p, (x, 0, base - 0.012), (w + 0.257, 0.518, 0.051), CHERRY)
    for s in SIDES:
        block(p, (x + s * (w / 2 - 0.043), 0, 2.123), (0.107, 0.351, 2.29), PAINT)
    block(p, (x, 0, 2.157), (0.09, 0.18, 2.375), WOOD)
    for z in (1.475, 2.859):
        block(p, (x, 0, z), (w, 0.175, 0.089), PAINT)
        if not far:
            block(p, (x, 0, z + 0.047), (w, 0.194, 0.016), GOLD)
    if far:
        for s in SIDES:
            diamond(p, (x + s * w * 0.229, 0, 3.056), 0.183, 0.167, 0.077, SEAFOAM)
        return
    for sign in SIDES:
        cx = x + sign * w * 0.227
        for row in (-1, 1):
            h = 1.233 if row == -1 else 3.07
            zspan = 0.201 if row == -1 else 0.146
            n = 4
            for j in range(n):
                a = cx + w * 0.102 * (j - 2)
                b = a + w * 0.102
                for angle in SIDES:
                    spar(p, (a, 0, h + angle * zspan), (b, 0, h - angle * zspan), 0.036, 0.029, PATINA)
            diamond(p, (cx, 0.001, h), 0.131, zspan * 0.909, 0.055, GLINT if row == 1 else TEAL)
            for t in SIDES:
                nail(p, (cx, 0.022 * t, h), 0.046, 0.019, TRIM, t * Y, 8)
        block(p, (cx, 0, 2.163), (0.03, 0.058, 1.298), PATINA)
        diamond(p, (cx, 0, 2.203), 0.092, 0.118, 0.073, IRON)
        diamond(p, (cx, 0, 2.203), 0.048, 0.069, 0.086, AQUA)
    for t in SIDES:
        block(p, (x, t * 0.208, top + 0.044), (w - 0.102, 0.039, 0.044), GOLD)
        block(p, (x, t * 0.193, base - 0.066), (w - 0.122, 0.039, 0.019), BRONZE)
        for s in SIDES:
            nail(p, (x + s * w * 0.371, t * 0.193, base - 0.084), 0.026, 0.024, TRIM, t * Y, 7)
            spar(
                p,
                (x + s * w * 0.5, t * 0.155, top + 0.056),
                (x + s * (w * 0.5 - 0.33), t * 0.155, top + 0.429),
                0.085,
                0.104,
                CHERRY,
            )


def _bay(p: Part, a: float, b: float, midpoints, far: bool) -> None:
    w = 1.569
    _stone(p, a, b, far)
    block(p, ((a + b) / 2, 0, 3.678), (b - a, 0.32, 0.829), GESSO)
    block(p, ((a + b) / 2, 0, 0.936), (b - a, 0.32, 0.155), PLASTER)
    left = a
    for j, x in enumerate(midpoints):
        _openings(p, [(left, x - w * 0.5)], 1.008, 3.265, 0.32, GESSO)
        _grille(p, x, w, far)
        left = x + w * 0.5
    _openings(p, [(left, b)], 1.008, 3.265, 0.32, GESSO)
    for j, x in enumerate(midpoints):
        for s in SIDES:
            _post(p, x + s * (w * 0.5 + 0.064), far)
        if not far:
            block(p, (x, 0, 3.762), (w - 0.103, 0.349, 0.267), PAINT)
            for t in SIDES:
                for i in range(5):
                    diamond(
                        p,
                        (x + 0.261 * (i - 2), t * 0.182, 3.762),
                        0.076,
                        0.096,
                        0.036,
                        TRIM if i == 2 else SEAFOAM,
                    )
    block(p, ((a + b) * 0.5, 0, 4.032), (b - a, 0.379, 0.235), CEDAR)
    block(p, ((a + b) * 0.5, 0, 4.139), (b - a, 0.433, 0.106), WOOD)
    if not far:
        for t in SIDES:
            block(p, ((a + b) * 0.5, t * 0.197, 3.949), (b - a, 0.027, 0.045), HONEY)


def _coins(p: Part, far: bool) -> None:
    # Furnishing stays against the uninterrupted middle bay on the rear wall.
    for side in SIDES:
        x = 1.867 * side
        _post(p, x, far)
        for sign in SIDES:
            spar(p, (x, 0.168 * sign, 2.969), (1.113 * side, 0.168 * sign, 3.92), 0.106, 0.156, WOOD)
    if not far:
        for j in range(7):
            x = 0.397 * (j - 3)
            z = 3.164 + 0.223 * cos(j * 0.96 - 2.88)
            diamond(p, (x, -0.168, z), 0.155, 0.217, 0.048, LAGOON)
            diamond(p, (x, -0.194, z), 0.077, 0.109, 0.036, GOLD if j < 6 else PATINA)
        for side in SIDES:
            scroll(p, (side * 0.824, -0.166, 2.597), 1.543, 0.616, BRONZE, far)
    spar(p, (-1.741, 0.173, 3.084), (1.741, 0.173, 3.084), 0.102, 0.116, WOOD)
    if not far:
        for j in range(3):
            x = (j - 1) * 0.641
            wheel(p, (x, 0.223, 3.082), 0.108, Y, 0.023, BRONZE, 13)
            nail(p, (x, 0.231, 3.082), 0.071, 0.025, TRIM, Y, 9)


def _wall(title: str, x: float, y: float, angle: float, owner="Frame") -> Part:
    turn = Matrix.Rotation(angle, 3, "Z")
    return Part(title, owner, lambda q: V((x, y, 0)) + turn @ q)


def shell(far: bool) -> Part:
    p = Part("Four buttressed anchors", "Frame")
    for s in SIDES:
        side = _wall("Cedar arcade " + str(s), 4.84 * s, 0, s * pi / 2)
        _bay(side, -4.184, 4.184, (-2.722, 0, 2.722), far)
        for t in SIDES:
            x = 4.84 * s
            y = 4.34 * t
            block(p, (x, y, 1.858), (0.38, 0.382, 4.634), CEDAR)
            block(p, (x, y, 0.456), (0.454, 0.447, 1.833), ROCK)
            for j in range(4):
                block(p, (x, y, 0.328 + j * 0.308), (0.465, 0.461, 0.064), SLATE if j % 2 else GREY)
            block(p, (x, y, 1.405), (0.459, 0.458, 0.127), PINE)
            block(p, (x, y, 1.485), (0.472, 0.47, 0.054), GOLD)
            block(p, (x, y, 3.701), (0.44, 0.433, 0.387), PAINT)
            block(p, (x, y, 3.893), (0.459, 0.474, 0.112), BRONZE)
            if not far:
                block(p, (x + s * 0.174, y + t * 0.167, 2.467), (0.068, 0.069, 1.918), TEAL)
                for h in (1.229, 3.749):
                    nail(p, (x + s * 0.207, y, h), 0.046, 0.055, TRIM, s * X, 8)
                    nail(p, (x, y + t * 0.201, h), 0.046, 0.055, TRIM, t * Y, 8)
    back = _wall("Archive wall", 0, 4.34, pi)
    _bay(back, -4.867, 4.867, (-3.197, 3.197), far)
    _coins(back, far)
    pivot("Front", (0, -4.34, 0), "Frame")
    front = _wall("Public entry", 0, -4.34, 0, "Front")
    for s in SIDES:
        a, b = sorted((s * 1.372, s * 4.867))
        _bay(front, a, b, (s * 3.197,), far)
        _post(front, s * 1.962, far)
        lamp(front, (s * 1.946, -0.423, 2.268), far, 0.983)
        pivot("Lamp" + ("L" if s < 0 else "R"), (s * 1.946, -4.763, 2.268), "Front")
        if not far:
            for z in (1.841, 2.697):
                block(front, (s * 1.962, -0.214, z), (0.196, 0.089, 0.151), BRONZE)
                nail(front, (s * 1.962, -0.251, z), 0.044, 0.031, TRIM, -Y)
    return front
