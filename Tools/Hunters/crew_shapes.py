"""Color, crest and hair primitives shared by the crew variants."""

from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse
from dress import AQUA, GILT, INK, compass
from portrait import GOLD

SILK = "Fabric_Porcelain_FFF5DC"
SCARLET = "Fabric_Buoy_E94837"
PLUM = "Fabric_Mulberry_601D47"
PINK = "Fabric_RosePetals_F4878E"
JADE = "Eye_Lagoon_16A7A9"
AMBER = "Eye_FireOpal_FFAC37"
AZURE = "Fabric_SailTrim_196E9F"
VIOLET = "Eye_IrisFire_A580FF"
MOON = "Metal_Moonlight_D9EEF3"
IRON = "Metal_Basalt_283042"
BRONZE = "Brass_Sunrise_EC8950"
WINE = "Fabric_Carmine_9B193D"


def anchor(part, center, size, shade, rear=False):
    c = V(center)

    def point(x, z):
        return c + size * (X * x + Z * z)

    part.rim(ellipse(point(0, 0.69), (0.21 * size, 0.21 * size), 14, X, Z), size * 0.081, shade, 7)
    part.sweep([point(0, 0.48), point(0, -0.78)], 0.112 * size, shade, 8, 1)
    part.sweep([point(-0.46, 0.29), point(0.46, 0.29)], 0.088 * size, shade, 7, 1)
    for s in (-1, 1):
        part.sweep(
            [point(0, -0.77), point(s * 0.47, -0.61), point(s * 0.71, -0.32), point(s * 0.76, -0.04)],
            [size * k for k in (0.12, 0.11, 0.1, 0.018)],
            shade,
            7,
            3,
            Y,
        )
        part.sweep(
            [point(s * 0.66, -0.39), point(s * 0.7, -0.24), point(s * 0.76, -0.03)],
            [(size * 0.1, size * 0.08), (size * 0.23, size * 0.08), (0.001, 0.001)],
            shade,
            5,
            1,
            X,
        )
    part.disk(c + Y * (0.004 if rear else -0.004), Y, size * 0.14, 0.01, AQUA, 9)


def rimmed(part, point, radius, gem, back=False, metal=GOLD):
    c = V(point)
    axis = Y if back else -Y
    for depth, r, mat in ((0, 1.12, GILT), (0.005, 1.0, metal), (0.009, 0.86, INK)):
        part.disk(c + axis * depth, axis, radius * r, 0.008, mat, 24)
    compass(part, c + axis * 0.017, radius * 0.98, metal, gem, 1 if back else -1, 8)


def curl(face, side, long=False):
    p = Part("Locks - brushed tide curls", "Head")
    for i in range(3):
        z = 1.061 - (0.036 * i if long else 0.012 * i)
        points = [
            (side * 0.154, -0.112 + 0.053 * i, 1.393),
            (side * (0.213 + 0.012 * i), -0.128 + 0.055 * i, 1.304),
            (side * (0.22 + 0.014 * i), -0.131 + 0.059 * i, 1.201),
            (side * (0.213 + 0.015 * i), -0.114 + 0.075 * i, z + 0.048),
            (side * (0.239 + 0.015 * i), -0.107 + 0.077 * i, z),
            (side * (0.255 + 0.015 * i), -0.125 + 0.079 * i, z + 0.021),
        ]
        p.sweep(points, [0.021, 0.035, 0.036, 0.028, 0.014, 0.001], face.hair if i != 1 else face.shade, 10, 3)
        p.sweep(
            [V(v) - Y * r + X * 0.004 for v, r in zip(points, (0.018, 0.032, 0.035, 0.028, 0.014, 0))],
            [0.001, 0.005, 0.004, 0.003, 0.001, 0.0003],
            face.glint,
            5,
            3,
            Y,
        )


def wave_hair(face, crest, lift):
    """A broad hair mass under irregular locks following a single parting."""
    p = Part("Locks - windward crown", "Head")
    p.oval((0, 0.002, 1.362), (0.234, 0.222, 0.162), face.hair, 28, 13)
    for j in range(17):
        a = tau * j / 17
        start = 1.312 + 0.014 * cos(a * 4)
        turn = (0.16 if crest else -0.19) * (1 + 0.28 * sin(a * 3))
        arc = [
            (0.226 * cos(a), 0.209 * sin(a), start),
            (0.229 * cos(a + turn), 0.207 * sin(a + turn), 1.379),
            (0.187 * cos(a + turn * 2), 0.172 * sin(a + turn * 2), 1.46),
            (0.129 * cos(a + turn * 3), 0.128 * sin(a + turn * 3), 1.505),
            (0.051 * cos(a + turn * 4), 0.042 * sin(a + turn * 4), 1.523),
        ]
        p.sweep(
            arc,
            [(0.017, 0.013), (0.029, 0.046), (0.032, 0.045), (0.025, 0.04), (0.014, 0.023)],
            face.hair if j % 4 else face.shade,
            9,
            3,
            (cos(a), sin(a), 0),
        )
    for j in range(5):
        x = -0.128 + j * 0.056
        if crest:
            lift = 0.007 + 0.048 * sin(j * pi / 4) ** 2
        path = [
            (x * 0.68, 0.036, 1.464),
            (x, 0.007, 1.518),
            (x + 0.027, -0.055, 1.537 + lift),
            (x + 0.081, -0.094, 1.511 + lift),
            (x + 0.094, -0.119, 1.452 + 0.4 * lift + 0.025 * sin(j * 1.9)),
        ]
        p.sweep(path, [0.022, 0.042, 0.047, 0.032, 0.002], face.hair if j != 0 else face.shade, 9, 3)
        p.sweep(
            [V(q) + Z * k for q, k in zip(path, (0.018, 0.034, 0.045, 0.029, 0.001))],
            [0.001, 0.003, 0.005, 0.003, 0.0005],
            face.glint,
            5,
            3,
        )
    if crest:
        for s in (-1, 1):
            p.sweep(
                [
                    (s * 0.183, -0.017, 1.396),
                    (s * 0.233, 0.013, 1.345),
                    (s * 0.259, 0.074, 1.323),
                    (s * 0.28, 0.109, 1.367),
                ],
                [0.035, 0.045, 0.032, 0.001],
                face.hair,
                9,
                3,
            )
