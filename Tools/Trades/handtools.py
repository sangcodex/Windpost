"""Separate implements; the common hardwood handle lies on the palm's local +Z axis."""

from __future__ import annotations

from math import cos, radians, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from craft import COPPER, PATINA
from dyes import (
    AMETHYST,
    BAY,
    BROWN,
    CLOVE,
    CORAL,
    CYAN,
    FLAX,
    GILT,
    IVORY,
    LILAC,
    MOSS,
    NACRE,
    PEARL,
    ROSE,
    SAND,
    SCALE,
    SEAL,
    STEEL,
    TIN,
    VELVET,
    WHEAT,
)
from mathutils import Matrix
from portrait import GOLD, LIGHT

SHAFT = -Y
PADS = (CORAL, IVORY, MOSS, AMETHYST, SCALE, CYAN)


def _handle(p: Part, index: int) -> None:
    # Keep all seams outside the knuckle span of the shared gripping hand.
    rings = (
        (-0.082, 0.014),
        (-0.073, 0.018),
        (-0.064, 0.019),
        (-0.057, 0.02),
        (0.049, 0.02),
        (0.061, 0.019),
        (0.07, 0.026),
        (0.084, 0.026),
        (0.091, 0.016),
    )
    p.sweep(
        [v * SHAFT for v, r in rings],
        [r for v, r in rings],
        lambda a, b: (GOLD, COPPER, BROWN, PADS[index - 1], BROWN, GOLD, COPPER, GILT)[b],
        11,
        1,
        X,
    )
    p.disk(0.078 * SHAFT + 0.024 * Z, Z, 0.009, 0.004, PATINA, 7)


def pearl(p: Part) -> V:
    # Curved pearl setting tongs. The jewel in the open shell remains visible.
    for s in (-1, 1):
        path = [
            0.078 * SHAFT,
            0.116 * SHAFT + s * 0.012 * X,
            0.206 * SHAFT + 0.016 * s * X,
            0.233 * SHAFT + 0.026 * s * X,
            0.254 * SHAFT + 0.021 * s * X,
        ]
        p.sweep(
            path,
            [(0.007, 0.013), (0.006, 0.009), (0.003, 0.011), (0.004, 0.008), (0.006, 0.011)],
            GOLD if s > 0 else PATINA,
            8,
            3,
            X,
        )
        p.disk(path[-1], s * X, 0.013, 0.006, SEAL, 8)
    c = 0.256 * SHAFT
    p.oval(c, (0.021, 0.024, 0.021), NACRE, 12, 6)
    p.oval(c - 0.016 * SHAFT + 0.012 * Z, (0.009, 0.008, 0.007), PEARL, 8, 5)
    return c + 0.024 * SHAFT


def _level(p: Part, c: V, pitch: float) -> None:
    # A bent neck keeps a full scoop or hanging weight approximately level in use.
    correction = Matrix.Rotation(radians(pitch), 3, "X")
    p.transform = lambda q: c + correction @ (q - c)


def flour(p: Part) -> V:
    # Deep grain ladle with a split-metal throat, a visible bed of meal and whole kernels.
    a = 0.078 * SHAFT
    p.sweep([a, 0.235 * SHAFT, 0.273 * SHAFT - 0.017 * Z], [0.015, 0.009, 0.016], BROWN, 9, 2, X)
    p.disk(0.209 * SHAFT, SHAFT, 0.016, 0.029, COPPER, 10)
    c = 0.295 * SHAFT - 0.014 * Z
    _level(p, c, 60)
    profile = (
        (-0.024, 0.039, 0.044),
        (-0.011, 0.063, 0.082),
        (0.021, 0.078, 0.091),
        (0.041, 0.072, 0.087),
        (0.031, 0.061, 0.081),
        (0.014, 0.058, 0.059),
    )
    p.loft(
        [(c.z + h, x, y, c.x, c.y) for h, x, y in profile],
        lambda i, j: (BROWN, FLAX, GILT, FLAX, BROWN)[j],
        14,
    )
    p.oval(c + Z * 0.017, (0.061, 0.072, 0.021), SAND, 12, 6)
    for j in range(8):
        a = j * tau / 8
        p.oval(
            c + Z * 0.036 + 0.034 * (cos(a) * X + sin(a) * Y),
            (0.009, 0.015, 0.007),
            WHEAT if j % 2 else IVORY,
            6,
            3,
            tilt=(0, 0, a + 0.56),
        )
    return p.transform(c + 0.089 * SHAFT + 0.014 * Z)


def press(p: Part) -> V:
    # An offset rolling shoe fits under the sliding rear cleat without striking its guide.
    p.sweep([0.08 * SHAFT, 0.17 * SHAFT, 0.234 * SHAFT], [0.016, 0.011, 0.015], FLAX, 9, 1, X)
    c = 0.234 * SHAFT
    p.sweep(
        [c - 0.024 * SHAFT, c + 0.01 * X, c + 0.038 * X, c + 0.077 * X],
        [0.011, 0.014, 0.011, 0.009],
        BROWN,
        8,
        2,
        Y,
    )
    p.disk(c + 0.049 * X, X, 0.014, 0.021, COPPER, 9)
    p.disk(c + 0.071 * X, X, 0.019, 0.008, GOLD, 11)
    p.disk(c + 0.086 * X, X, 0.023, 0.022, BAY, 12)
    p.disk(c + 0.1 * X, X, 0.016, 0.006, GOLD, 11)
    p.disk(c + 0.104 * X, X, 0.008, 0.005, TIN, 7)
    return c + 0.086 * X + 0.023 * SHAFT


def shuttle(p: Part) -> V:
    # Lacquered flat shuttle, built from a pair of fall-away rails enclosing a wound spindle.
    for s in (-1, 1):
        p.sweep(
            [
                0.079 * SHAFT,
                0.128 * SHAFT + 0.04 * s * X,
                0.25 * SHAFT + 0.043 * s * X,
                0.303 * SHAFT + 0.028 * s * X,
                0.344 * SHAFT,
            ],
            [0.013, 0.01, 0.009, 0.014, 0.008],
            BROWN if s < 0 else FLAX,
            7,
            2,
            Z,
        )
    p.sweep([0.082 * SHAFT, 0.334 * SHAFT], 0.011, FLAX, 8, 1, X)
    p.sweep(
        [0.151 * SHAFT, 0.171 * SHAFT, 0.25 * SHAFT, 0.284 * SHAFT],
        [0.029, 0.033, 0.031, 0.021],
        ROSE,
        11,
        1,
        Z,
    )
    for j in range(7):
        p.disk((0.164 + 0.013 * j) * SHAFT, SHAFT, 0.034, 0.006, LILAC if j % 2 else VELVET, 10)
    p.disk(0.125 * SHAFT, SHAFT, 0.029, 0.019, GOLD, 9)
    p.disk(0.288 * SHAFT, SHAFT, 0.026, 0.014, TIN, 9)
    p.oval(0.337 * SHAFT, (0.021, 0.024, 0.019), LIGHT, 9, 5)
    return 0.361 * SHAFT


def mallet(p: Part) -> V:
    # The felt mallet head has a separate hardwood back for checking a dull casting.
    p.sweep([0.077 * SHAFT, 0.187 * SHAFT, 0.255 * SHAFT], [0.014, 0.011, 0.016], FLAX, 9, 1, X)
    a = 0.249 * SHAFT
    p.sweep([a - 0.064 * X, a + 0.061 * X], 0.034, STEEL, 10, 1, Y)
    for s in (-1, 1):
        c = a + 0.061 * s * X
        collar = p.disk(c, X, 0.037, 0.014, GILT, 11)
        if s < 0:
            # The bell meets the lower lip of the brass ring.
            strike = min(collar[2], key=lambda pt: pt.z)
        p.oval(c + 0.014 * s * X, (0.023, 0.037, 0.037), CLOVE if s < 0 else BROWN, 10, 6, power=0.767)
    p.disk(0.21 * SHAFT, SHAFT, 0.02, 0.02, COPPER, 9)
    p.disk(a + 0.032 * Z, Z, 0.018, 0.014, GOLD, 8)
    return strike


def balance(p: Part) -> V:
    # A sealed standard weight is carried out over the weighing pan.
    p.sweep([0.074 * SHAFT, 0.24 * SHAFT, 0.307 * SHAFT], [0.017, 0.011, 0.015], BROWN, 8, 1, X)
    c = 0.303 * SHAFT
    _level(p, c, 59)
    p.sweep([c + 0.007 * Y, c, c - 0.008 * Y - 0.024 * Z], [0.013, 0.015, 0.009], GOLD, 7, 2, X)
    p.rim(ellipse(c - 0.038 * Z, (0.021, 0.022), 12, X, Z), 0.007, COPPER, 5)
    stamp = c - 0.127 * Z
    p.loft(
        [
            (stamp.z + h, r, r, 0, c.y)
            for h, r in ((0, 0.039), (0.006, 0.044), (0.055, 0.043), (0.062, 0.023), (0.077, 0.022))
        ],
        lambda i, j: (GILT, SEAL, GILT, COPPER)[j],
        10,
    )
    p.disk(stamp + Z * 0.02 - Y * 0.039, -Y, 0.016, 0.012, LIGHT, 9)
    return p.transform(stamp)


def make(no: int) -> None:
    pivot("Frame", (0, 0, 0))
    p = Part("Tool - bound grip", "Frame")
    _handle(p, no)
    compose = (pearl, flour, press, shuttle, mallet, balance)[no - 1]
    tip = compose(Part("Tool - " + compose.__name__, "Frame"))
    pivot("Tip", tip, "Frame")
