"""Common expressions, cut hair and millinery. Heads use the project's existing face surface."""

from __future__ import annotations

from math import atan2, cos, exp, hypot, sin, tau

import atelier
from atelier import Part, V, X, Y, Z, clamp, ellipse
from craft import COPPER
from dyes import EYE, FOAM, GILT, PEARL, TIN
from portrait import GOLD
from residents import Worker


class Trader(Worker):
    smile = 0.0
    arch = 0.0
    salt = 0
    sun = 0.0
    soot = 0.0
    flour = 0.0

    def face(self) -> None:
        super().face()
        skin, details = atelier.PARTS[-2:]
        # Let the smile follow the cheek surface rather than stretching the mouth through the chin.
        for i, (x, y, z) in enumerate(details.verts):
            if z >= 1.15 or abs(x) > 0.066:
                continue
            h = z + self.smile * (0.872 * abs(x) + 0.116 * x)
            details.verts[i] = (x, y + self.y(x, h) - self.y(x, z), h)
        for i, (x, y, z) in enumerate(skin.verts):
            if y > -0.119:
                continue
            warm = self.sun * exp(-(((z - 1.177) / 0.061) ** 2) - ((abs(x) - 0.071) / 0.127) ** 2)
            dark = self.soot * (
                0.44 * exp(-(((z - 1.164 - 0.283 * x) / 0.014) ** 2) - ((x - 0.119) / 0.056) ** 2)
                + 0.28 * exp(-(((z - 1.162 + 0.195 * x) / 0.022) ** 2) - ((x + 0.115) / 0.041) ** 2)
            )
            pale = self.flour * (
                0.56 * exp(-(((z - 1.139 - 0.25 * x) / 0.013) ** 2) - ((x - 0.111) / 0.042) ** 2)
                + 0.4 * exp(-(((z - 1.18) / 0.022) ** 2) - ((x + 0.014) / 0.031) ** 2)
            )
            orig = skin.colors[i]
            skin.colors[i] = tuple(
                orig[j] * (1 - dark - warm * (0.074, 0.269, 0.313)[j]) + pale for j in range(3)
            )

    def portrait(self) -> None:
        super().portrait()
        brows = atelier.PARTS[-1]
        for i, (x, y, z) in enumerate(brows.verts):
            h = z + self.arch * clamp((z - 1.248) / 0.038) * (-0.271 if x < 0 else 1)
            brows.verts[i] = (x, y + self.y(x, h) - self.y(x, z), h)
        for s in (-1, 1):
            for j in range(self.salt):
                arc = [
                    self.point(s * x, z - 0.01 * j, 0.0018)
                    for x, z in ((0.131, 1.203), (0.147, 1.199), (0.161, 1.202))
                ]
                brows.sweep(arc, [0.001, 0.0027, 0.0005], self.rose, 5, 1, Z)
                if not j:
                    brows.sweep([pt + 0.004 * Z for pt in arc], [0.001, 0.0018, 0.001], self.skin, 5, 1, Z)

    def bind(self, p: Part, hem: float, slope: float, drop: float, rx=0.227, ry=0.201) -> None:
        """Taper hair at the actual lower edge of the cloth, leaving free locks below it."""
        for i, (x, y, z) in enumerate(p.verts):
            angle = atan2(y / 0.227, x / 0.245)
            edge = hem + slope * x - drop * max(sin(angle), 0)
            a = clamp((z - edge + 0.044) / 0.039)
            factor = 1 - a + a / max(1, hypot(x / rx, y / ry))
            p.verts[i] = (x * factor, y * factor, z)

    def moustache(self, p: Part, reach: float, droop: float, twist: float = 0) -> None:
        for s in (-1, 1):
            top = self.point(s * 0.021, 1.152, 0.021)
            b = self.point(s * 0.063, 1.143, 0.023)
            mid = self.point(s * reach, 1.156 - droop, 0.017)
            end = mid + V((s * 0.018, 0.008, twist))
            path = [self.point(0.005 * s, 1.152, 0.014), top, b, mid, end]
            p.sweep(
                path,
                [(0.01, 0.013), (0.019, 0.022), (0.021, 0.021), (0.014, 0.012), (0.003, 0.003)],
                self.hair,
                10,
                3,
                Z,
            )
            for j in (-1, 1):
                pts = [q - 0.021 * Y + 0.006 * j * Z for q in path[1:-1]]
                p.sweep(pts, [0.001, 0.002, 0.0005], self.glint if j > 0 else self.shade, 5, 2, Y)

    def tuft(self, p: Part, c: V, size: float, tone: str) -> None:
        p.oval(c, (size, size * 0.84, size * 0.945), tone, 9, 5)
        path = [
            c + V((x, -y, z)) * size
            for x, y, z in ((-0.609, 0.622, 0.341), (0.162, 0.786, 0.257), (0.621, 0.64, -0.081))
        ]
        p.sweep(path, [0.001, 0.004, 0.001], self.glint, 4, 2, Y)

    def swept(self, p: Part, s: int, cut: float = 0.28) -> None:
        for i in range(3):
            a = 0.061 * i
            u = s * (0.073 - a * 0.881)
            x = s * (0.19 - a * 0.326)
            path = [
                V((u, -0.137, 1.428 + 0.014 * i)),
                V((s * 0.112, -0.185, 1.392 + 0.019 * i)),
                V((x, -0.173, 1.337 + 0.029 * i)),
                V((s * (0.194 + a * 0.226), -0.102, 1 + cut + 0.02 * i)),
            ]
            p.sweep(
                path,
                [(0.036, 0.017), (0.05, 0.028), (0.031, 0.019), (0.002, 0.002)],
                self.shade if i == 1 else self.hair,
                10,
                3,
                Z,
            )
            p.sweep(
                [q - Y * d for q, d in zip(path, (0.018, 0.028, 0.019, 0.002), strict=True)],
                [0.001, 0.004, 0.003, 0.0008],
                self.glint,
                5,
                3,
                X,
            )

    def side_loop(self, p: Part, s: int, fall: float = 0.074) -> V:
        seat = V((s * 0.234, -0.048, 1.148))
        p.oval(seat, (0.009, 0.015, 0.011), GILT, 8, 4)
        height = fall / 2
        p.rim(ellipse(seat - height * Z, (0.024, height), 11, X, Z), 0.004, GOLD, 5)
        tip = seat - fall * Z
        p.oval(tip, (0.014, 0.014, 0.016), PEARL, 8, 5)
        return tip


def lens(p: Part, c: V, r: float, s: int) -> None:
    # Glass inset in a rolled rim tilted toward the hairline.
    a = V((-s * 0.221, 1, -0.216)).normalized()
    u = V((1, s * 0.221, 0)).normalized()
    v = u.cross(a)
    p.disk(c, a, r, 0.031, COPPER, 16)
    p.disk(c - 0.017 * a, a, r * 0.871, 0.016, EYE, 18)
    p.rim(ellipse(c - 0.022 * a, (r * 0.906, r * 0.906), 18, u, v), 0.006, GILT, 6)
    q = c - 0.026 * a
    p.sweep(
        [q - 0.43 * r * u - 0.141 * r * v, q + 0.155 * r * u + 0.462 * r * v], [0.006, 0.003], FOAM, 5, 1, Z
    )
    p.sweep(
        [q - 0.178 * r * u - 0.238 * r * v, q + 0.21 * r * u + 0.171 * r * v], [0.003, 0.001], TIN, 4, 1, Z
    )


def rosette(p: Part, c: V, r: float, tone: str, heart: str) -> None:
    for j in range(6):
        a = tau * j / 6
        d = X * cos(a) + Z * sin(a)
        p.oval(c + d * 0.672 * r, (r * 0.339, r * 0.226, r * 0.386), tone, 7, 4)
    p.oval(c - r * 0.21 * Y, (r * 0.406, r * 0.24, r * 0.41), heart, 8, 5)
