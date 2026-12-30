"""Threshold and all-weather flooring. Walking datum is exactly zero."""

from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, Z, pivot
from carpentry import (
    CEDAR,
    DAMP,
    GREY,
    LAGOON,
    PAINT,
    PINE,
    ROCK,
    SALT,
    SLATE,
    TAR,
    block,
    nail,
    spar,
    wheel,
)
from joinery import BRONZE, CHERRY, GOLD, PATINA, SIDES, TRIM, WOOD


def _flagstones(p: Part, far: bool) -> None:
    block(p, (0, 0, -0.286), (9.471, 8.469, 0.423), DAMP)
    for s in SIDES:
        for j in range(10):
            y = (j - 4.5) * 0.842
            block(p, (s * 4.246, y, -0.048), (0.948, 0.834, 0.096), GREY if j % 2 else ROCK)
            x = (j - 4.5) * 0.754
            block(p, (x, s * 3.757, -0.049), (0.743, 0.903, 0.098), ROCK if j % 3 else SLATE)
        block(p, (s * 3.694, 0, -0.053), (0.145, 6.633, 0.106), TAR)
        block(p, (0, s * 3.224, -0.053), (7.308, 0.155, 0.106), TAR)
        if not far:
            block(p, (s * 3.722, 0, 0.0005), (0.031, 6.591, 0.003), BRONZE)
            block(p, (0, s * 3.239, 0.0005), (7.405, 0.031, 0.003), BRONZE)
    block(p, (0, 0, -0.046), (7.341, 6.381, 0.078), TAR)
    for i in range(12 if far else 24):
        n = 12 if far else 24
        x = ((i + 0.5) / n - 0.5) * 7.237
        tone = (WOOD, CEDAR, CHERRY, PINE, WOOD, CHERRY)[i % 6]
        block(p, (x, 0, -0.044), (7.237 / n - 0.009, 6.283, 0.088), tone)
        if not far:
            for s in SIDES:
                nail(p, (x, 2.954 * s, -0.002), 0.021, 0.004, BRONZE, Z, 6)
            if i % 3:
                y = 2.404 * sin(i * 7.333)
                block(p, (x, y, 0), (0.295, 0.009, 0.002), TAR)
    # A three-centimetre bevel blends the street datum into the threshold.
    block(p, (0, -4.385, -0.252), (2.846, 0.416, 0.503), SLATE)
    block(p, (0, -4.391, -0.052), (2.735, 0.385, 0.104), GREY)
    spar(p, (-1.314, -4.719, -0.05), (1.314, -4.719, -0.05), 0.308, 0.075, PINE, V((0, 1, 0.109)))
    block(p, (0, -4.654, -0.171), (2.691, 0.391, 0.203), DAMP)
    if not far:
        for i in range(7):
            nail(p, ((i - 3) * 0.229, -4.302, -0.001), 0.039, 0.004, GOLD if i < 6 else PATINA, Z, 7)


def _rose(p: Part, far: bool) -> None:
    # The inlaid compass only rises by the thickness of the brass.
    c = V((0, -0.866, 0.001))
    wheel(p, c, 1.232, Z, 0.004, PAINT, 20 if far else 36)
    wheel(p, c + Z * 0.001, 1.101, Z, 0.005, LAGOON, 20 if far else 36)
    for i in range(12):
        a = tau * i / 12
        d = V((cos(a), sin(a), 0))
        cross = Z.cross(d)
        base = c + d * 0.282 + Z * 0.0036
        tip = c + d * (1.022 if i % 3 == 0 else 0.729) + Z * 0.0036
        for s in SIDES:
            corners = [base, base + s * 0.137 * cross, tip]
            vertices = [p.vertex(v) for v in corners]
            p.face(vertices if s < 0 else vertices[::-1], GOLD if s < 0 else TRIM, False)
        if not far:
            nail(p, c + 1.152 * d, 0.032, 0.004, SALT, Z, 7)
    wheel(p, c + Z * 0.002, 0.383, Z, 0.007, BRONZE, 15)
    wheel(p, c + Z * 0.003, 0.289, Z, 0.007, PAINT, 15)
    wheel(p, c + Z * 0.004, 0.142, Z, 0.007, GOLD, 11)


def flagstones(far: bool) -> None:
    p = Part("Floor - shoreward bearings", "Frame")
    _flagstones(p, far)
    _rose(p, far)
    pivot("Counter", (-0.993, 1.214, 0), "Frame")
    pivot("Archive", (0, 3.659, 0), "Frame")
    pivot("Guard", (2.502, -2.918, 0), "Frame")
    pivot("Compass", (0, -0.866, 0.009), "Frame")
