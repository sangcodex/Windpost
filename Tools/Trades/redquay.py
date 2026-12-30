"""The pearl diver, the village baker and the woman who collects sea fennel."""

from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, clamp, ellipse
from craft import COPPER, braid
from dyes import (
    BAY,
    BERRY,
    CLOVE,
    CORAL,
    CRIMSON,
    GILT,
    GREEN,
    IVORY,
    LEAF,
    MINT,
    MOSS,
    NACRE,
    PEARL,
    PINK,
    RUST,
    SAND,
    SILK,
    WHEAT,
)
from people import Trader, lens, rosette
from portrait import GOLD, LIGHT
from residents import wheat


class Diver(Trader):
    cheeks, jaw, eyelids, brow, nose = 0.974, 1.015, 0.932, 0.182, 0.007
    arch, smile, sun = 0.01, 0.099, 0.471

    def haircut(self) -> None:
        hair = self._cap(0.196, 1.17)
        for s in (-1, 1):
            self.temples_short(hair, s)
            self.side_loop(hair, s, 0.056 if s > 0 else 0.083)
            for j in range(8):
                a = (j + 0.17) * pi / 16
                c = V((s * 0.22 * cos(a), 0.214 * sin(a), 1.246 + 0.029 * sin(3 * a)))
                self.tuft(hair, c, 0.054, self.hair if j % 2 else self.shade)
        self.bind(hair, 1.333, 0.118, 0.102)
        # A deliberately off-centre spiral knot framed by a string of seed pearls.
        origin = V((-0.087, 0.131, 1.471))
        hair.oval(origin, (0.151, 0.144, 0.147), self.shade, 14, 7)
        for i in range(10):
            a = tau * i / 10
            d = V((cos(a), sin(a), 0.331 * cos(a)))
            tip = origin + 0.114 * d + 0.022 * Z
            self.tuft(hair, tip, 0.069, self.shade if i % 3 == 0 else self.hair)
            hair.sweep(
                [tip + V((0, 0, 0.046)), origin + d * 0.077 + 0.107 * Z, origin + 0.143 * Z],
                [0.014, 0.033, 0.018],
                self.hair if i % 3 else self.shade,
                8,
                2,
                X,
            )
        rim = ellipse(origin + 0.069 * Z, (0.148, 0.135), 20)
        hair.rim(rim, 0.006, GILT, 5)
        for j, q in enumerate(rim):
            hair.oval(q, (0.017, 0.017, 0.017), PEARL if j % 3 else NACRE, 7, 4)
        self.swept(hair, 1, 0.284)
        self._tuck_forelocks(hair)
        g = Part("Portrait - paired reef goggles", "Head")
        bands = g.loft(
            [(1.351, 0.243, 0.226), (1.364, 0.259, 0.247), (1.411, 0.251, 0.242), (1.423, 0.201, 0.211)],
            CORAL,
            36,
            1,
            warp=lambda p, a: p + Z * (0.029 * cos(a) - 0.096 * max(sin(a), 0)),
        )
        for j in (1, 2):
            g.rim(bands[j], 0.005, CRIMSON, 5)
        g.sweep([(-0.024, -0.241, 1.385), (0, -0.25, 1.392), (0.028, -0.239, 1.387)], 0.014, COPPER, 8, 2)
        for s in (-1, 1):
            lens(g, V((s * 0.098, -0.218, 1.389 + s * 0.014)), 0.087, s)
            g.disk((s * 0.25, -0.066, 1.386 + s * 0.021), s * X, 0.026, 0.026, LIGHT, 9)
        knot = V((-0.219, -0.127, 1.407))
        for j in range(6):
            a = 0.301 + 0.43 * j
            tip = knot + V((cos(a) * 0.064, 0, sin(a) * 0.079))
            g.sweep([knot, tip], [0.004, 0.015], PINK if j % 2 else CORAL, 6, 1, Y)
        g.oval(knot - Y * 0.009, (0.019, 0.019, 0.019), NACRE, 8, 5)

    def temples_short(self, k: Part, s: int) -> None:
        self._lock(
            k,
            [
                (0.102, -0.168, 1.402),
                (0.184, -0.152, 1.313),
                (0.215, -0.085, 1.241),
                (0.166, -0.146, 1.161),
            ],
            0.052,
            s,
        )
        self._lock(
            k,
            [
                (0.139, -0.143, 1.413),
                (0.214, -0.104, 1.329),
                (0.239, -0.066, 1.236),
                (0.204, -0.111, 1.188),
            ],
            0.021,
            s,
        )

    @staticmethod
    def _tuck_forelocks(k: Part) -> None:
        k.verts = [(x, max(y, -0.196) if z > 1.314 and abs(x) < 0.169 else y, z) for x, y, z in k.verts]


class Baker(Trader):
    cheeks, jaw, eyelids, brow, nose = 1.043, 1.083, 0.804, -0.071, 0.017
    salt, smile, flour = 2, 0.052, 0.997

    def haircut(self) -> None:
        hair = self._cap(0.158, 1.144)
        self._tuck(hair, 1.247)
        self.moustache(hair, 0.116, 0.015, 0.019)
        for s in (-1, 1):
            for i in range(7):
                a = i * pi / 15
                self.tuft(
                    hair, V((s * 0.208 * cos(a), 0.208 * sin(a), 1.204 + 0.035 * cos(a))), 0.046, self.hair
                )
            for i in range(4):
                self.tuft(
                    hair,
                    V((s * (0.174 + 0.019 * i), -0.125 + 0.029 * i, 1.288 - 0.025 * i)),
                    0.051,
                    SILK if i == 3 else self.hair,
                )
            line = [
                self.point(x * s, z, 0.008)
                for x, z in ((0.013, 1.08), (0.059, 1.08), (0.117, 1.098), (0.163, 1.131), (0.192, 1.18))
            ]
            hair.sweep(line, [0.026, 0.032, 0.043, 0.035, 0.013], self.hair, 10, 3, Z)
            for j in range(5):
                a = s * (0.031 + 0.033 * j)
                v = self.point(a, 1.069 + 0.061 * (j / 4) ** 2, 0.021)
                hair.sweep(
                    [v - 0.01 * Z, v - 0.011 * Y + 0.017 * Z, v + 0.031 * Z],
                    [0.008, 0.019, 0.003],
                    self.hair if j != 3 else self.shade,
                    7,
                    2,
                    X,
                )
            for j in (0, 1, 2):
                flour = self.point(s * (0.091 + 0.013 * j), 1.169 - 0.011 * sin(j), 0.001)
                hair.oval(flour, (0.006, 0.003, 0.005), IVORY, 7, 3)
        hair.oval((0, -0.152, 1.078), (0.092, 0.04, 0.038), self.hair, 13, 7)
        for i in (-1, 0, 1):
            hair.oval((i * 0.021, -0.177, 1.066), (0.019, 0.021, 0.026), self.hair, 8, 5)
        self._flat_cap()

    def _flat_cap(self) -> None:
        p = Part("Portrait - seven cut oat cap", "Head")

        def folded(q, a):
            f = clamp((q.z - 1.372) / 0.078)
            d = 0.021 * cos(7 * a + 0.886) * f
            return q + V((cos(a) * d, sin(a) * d, 0.017 * cos(7 * a) * f - 0.102 * q.x))

        crown = p.loft(
            [
                (1.34, 0.241, 0.217),
                (1.366, 0.264, 0.238),
                (1.398, 0.309, 0.258, 0.021, 0),
                (1.455, 0.301, 0.271, 0.033, 0.013),
                (1.527, 0.248, 0.23, 0.042, 0.017),
                (1.556, 0.154, 0.151, 0.046, 0.019),
                (1.568, 0.049, 0.047, 0.047, 0.021),
            ],
            IVORY,
            49,
            2,
            warp=folded,
        )
        for j in range(7):
            k = (7 * j + 2) % 49
            p.sweep([ring[k] for ring in crown[5:-1]], 0.004, SAND, 5, 1, Z)
        p.oval((0.046, 0.022, 1.56), (0.039, 0.035, 0.027), WHEAT, 10, 5)
        band = p.loft(
            [(1.292, 0.254, 0.222), (1.299, 0.26, 0.231), (1.369, 0.258, 0.237), (1.388, 0.234, 0.207)],
            CLOVE,
            36,
            2,
            warp=lambda q, a: q - Z * (0.083 * q.x + 0.042 * sin(a)),
        )
        p.rim(band[1], 0.005, RUST)
        p.rim(band[-2], 0.006, SAND)
        p.stitch(band[2], IVORY, 0.033, 0.0022)
        for s in (-1, 1):
            button = V((s * 0.237, -0.103, 1.356 - s * 0.021))
            p.disk(button, s * X, 0.026, 0.025, COPPER, 8)
            p.disk(button + s * 0.014 * X, s * X, 0.018, 0.017, GOLD, 8)
        q = V((0.104, -0.221, 1.366))
        p.oval(q, (0.05, 0.019, 0.048), RUST, 9, 5)
        for i in (0, 1):
            wheat(p, q + V((-0.02 * i, -0.025, 0.003)), 0.103, -0.415 if i else 0.211)
        p.oval(q - 0.028 * Y, (0.018, 0.009, 0.018), SAND, 9, 5)


class Botanist(Trader):
    cheeks, jaw, eyelids, brow, nose = 0.968, 0.906, 0.846, 0.071, 0.006
    arch, smile, salt = -0.005, -0.083, 1

    def haircut(self) -> None:
        hair = self._cap(0.193, 1.142)
        self.temples(hair, 1.118)
        self.swept(hair, -1, 0.204)
        for s in (-1, 1):
            self._lock(
                hair,
                [
                    (0.19, -0.126, 1.332),
                    (0.216, -0.086, 1.223),
                    (0.202, -0.095, 1.145),
                    (0.16, -0.103, 1.096),
                ],
                0.034,
                s,
            )
            # Both braids turn up behind the ears so they cannot sweep the work surface.
            path = []
            for i in range(26):
                a = 0.318 + pi * 1.245 * i / 25
                path.append(
                    V((s * (0.211 - 0.046 * sin(a)), 0.113 + 0.128 * cos(a), 1.219 - 0.109 * sin(a)))
                )
            braid(hair, path, 0.034, self.hair, self.shade, self.glint, 3.75, X)
            c = path[16]
            hair.oval(c, (0.037, 0.037, 0.036), BERRY, 9, 5)
            hair.oval(c + 0.028 * X * s, (0.011, 0.013, 0.019), LIGHT, 8, 4)
        self.bind(hair, 1.296, 0.145, 0.113, 0.209, 0.184)
        hair.verts = [
            (
                x,
                y + 0.069 * clamp((z - 1.366) / 0.068) if y < -0.096 else y,
                z - 0.017 * clamp((z - 1.411) / 0.05),
            )
            for x, y, z in hair.verts
        ]
        for s in (-1, 1):
            hair.oval((s * 0.199, 0.046, 1.222), (0.044, 0.117, 0.087), self.hair, 12, 6)
        self._hood()
        self._glasses()

    def _glasses(self) -> None:
        p = Part("Portrait - reader's brass frames", "Head")
        for s in (-1, 1):
            u = V((0.958, 0.287 * s, 0))
            c = V((s * 0.093, -0.238, 1.211))
            ring = ellipse(c, (0.077, 0.062), 24, u, Z)
            p.rim(ring, 0.005, GOLD, 6)
            p.sweep(
                [ring[0 if s > 0 else 12], (0.193 * s, -0.163, 1.218), (0.225 * s, -0.051, 1.238)],
                0.006,
                COPPER,
                6,
                2,
                Z,
            )
            p.disk(ring[0 if s > 0 else 12], -Y, 0.009, 0.015, GOLD, 7)
        p.sweep([(-0.022, -0.254, 1.208), (0, -0.264, 1.218), (0.022, -0.254, 1.208)], 0.005, GOLD, 6, 3, Z)

    def _hood(self) -> None:
        p = Part("Portrait - bitter leaf kerchief", "Head")

        def knot(q, a):
            return q + Z * (
                0.158 * q.x + (0.019 * sin(3 * a) - 0.103 * max(0, sin(a))) * clamp((1.486 - q.z) / 0.16)
            )

        band = p.loft(
            [
                (1.314, 0.249, 0.23),
                (1.34, 0.273, 0.244),
                (1.383, 0.263, 0.241),
                (1.424, 0.235, 0.227),
                (1.498, 0.188, 0.174, -0.029, 0.038),
                (1.541, 0.104, 0.096, -0.052, 0.065),
                (1.553, 0.036, 0.031, -0.065, 0.082),
            ],
            GREEN,
            36,
            2,
            warp=knot,
        )
        for j, tone in ((1, MOSS), (3, IVORY), (4, MOSS), (6, BAY)):
            p.rim(band[j], 0.005, tone, 5)
        p.oval((-0.047, 0.219, 1.263), (0.079, 0.062, 0.055), MOSS, 11, 6)
        for s in (-1, 1):
            p.sweep(
                [
                    (-0.056, 0.215, 1.25),
                    (0.034 * s, 0.263, 1.216),
                    (0.111 * s, 0.267, 1.159),
                    (0.129 * s, 0.226, 1.11),
                ],
                [(0.012, 0.006), (0.044, 0.011), (0.038, 0.009), (0.003, 0.003)],
                MOSS if s > 0 else BAY,
                8,
                3,
                X,
            )
        c = V((0.176, -0.191, 1.393))
        for j, a in enumerate((-0.151, 0.284, 0.754, 1.261, 1.94)):
            d = X * cos(a) + Z * sin(a)
            b = c + d * (0.17 if j == 2 else 0.123)
            p.sweep(
                [c, c.lerp(b, 0.54) - 0.011 * Y, b],
                [0.008, (0.031, 0.014), 0.002],
                MINT if j % 2 else LEAF,
                8,
                2,
                Y.cross(d),
            )
            p.sweep([c - 0.02 * Y, b], [0.004, 0.001], MOSS, 4, 1, Y)
        rosette(p, c - 0.021 * Y, 0.058, BERRY, SAND)
        rosette(p, c - X * 0.069 - 0.034 * Y, 0.031, IVORY, WHEAT)
