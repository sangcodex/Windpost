"""The silver-haired weaver, the founder and the fisherman from the morning skiff."""

from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, clamp
from craft import COPPER, PATINA
from dyes import (
    AMETHYST,
    CLOVE,
    COAL,
    CYAN,
    FROST,
    GILT,
    INK,
    IVORY,
    LILAC,
    NACRE,
    OCHRE,
    PEARL,
    PURPLE,
    ROSE,
    RUST,
    SAND,
    SCALE,
    SEA,
    SEAL,
    TIN,
)
from people import Trader
from portrait import GOLD, LIGHT


class Loomkeeper(Trader):
    cheeks, jaw, eyelids, brow, nose = 1.021, 0.998, 0.786, -0.138, 0.011
    arch, smile, salt = 0.005, 0.127, 3

    def haircut(self) -> None:
        p = self._cap(0.197, 1.157)
        self.temples(p, 1.162)
        for s in (-1, 1):
            for i in range(5):
                a = 0.211 + 0.254 * i
                self.tuft(
                    p,
                    V((0.214 * cos(a) * s, 0.215 * sin(a), 1.196 + 0.044 * sin(a))),
                    0.047,
                    self.hair if i % 4 else self.shade,
                )
            self.side_loop(p, s, 0.049)
            self._lock(
                p,
                [(0, -0.183, 1.337), (0.079, -0.21, 1.313), (0.183, -0.129, 1.299), (0.211, -0.113, 1.226)],
                0.039,
                s,
            )
        self.bind(p, 1.318, -0.145, 0.083)
        # The last coil is also a pin cushion. Two bobbins hold the twist in place.
        bun = V((0.021, 0.111, 1.473))
        p.oval(bun, (0.156, 0.155, 0.14), self.hair, 17, 9)
        for k in range(5):
            path = []
            for i in range(18):
                a = tau * i / 18
                r = 0.139 - 0.012 * abs(k - 2)
                path.append(bun + V((r * cos(a), r * sin(a), 0.041 * (k - 1) + 0.026 * cos(a + k * 0.287))))
            p.rim(path, 0.034, self.glint if k == 2 else self.hair if k % 2 else self.shade, 8, guide=Z)
        self._pins()
        self._wrap()

    def _pins(self) -> None:
        p = Part("Portrait - bone pins and a lost bobbin", "Head")
        for i in (0, 1):
            c = V((-0.104 - i * 0.048, 0.028, 1.501 - 0.032 * i))
            d = V((-0.564 - 0.212 * i, 0.174, 0.813 - 0.196 * i)).normalized()
            p.sweep([c - 0.127 * d, c + 0.145 * d], [0.003, 0.012], IVORY, 7, 1, Y)
            p.sweep([c + 0.051 * d, c + 0.119 * d], 0.022, ROSE if i else AMETHYST, 8, 1, Y)
            for r in (0.044, 0.118):
                p.disk(c + r * d, d, 0.029, 0.014, LIGHT, 8)
            p.oval(c + 0.151 * d, (0.019, 0.016, 0.019), NACRE, 8, 4)

    def _wrap(self) -> None:
        p = Part("Portrait - pleated logwood turban", "Head")
        for s in (-1, 1):

            def bias(q, a, s=s):
                radius = 1.066 if s > 0 else 1
                return V(
                    (
                        q.x * radius,
                        q.y * radius,
                        q.z + 0.198 * q.x * s - 0.043 * max(0, sin(a)) + 0.009 * sin(4 * a),
                    )
                )

            rows = p.loft(
                [
                    (1.325, 0.247, 0.223),
                    (1.341, 0.262, 0.235),
                    (1.386, 0.258, 0.235),
                    (1.431, 0.241, 0.224),
                    (1.463, 0.203, 0.195),
                ],
                AMETHYST if s > 0 else PURPLE,
                38,
                2,
                warp=bias,
            )
            p.rim(rows[1], 0.006, LILAC)
            p.rim(rows[2], 0.004, GOLD)
            p.rim(rows[5], 0.006, ROSE)
        c = V((0.118, -0.218, 1.387))
        p.disk(c, -Y, 0.052, 0.034, GOLD, 12)
        p.disk(c - 0.018 * Y, -Y, 0.041, 0.028, PURPLE, 12)
        for i in range(4):
            a = (i + 0.5) * pi / 2
            q = c - 0.032 * Y + (X * cos(a) + Z * sin(a)) * 0.028
            p.oval(q, (0.011, 0.007, 0.011), PEARL, 7, 4)
        p.oval(c - 0.033 * Y, (0.021, 0.016, 0.021), NACRE, 8, 5)
        knot = V((-0.047, 0.227, 1.287))
        p.oval(knot, (0.047, 0.047, 0.063), ROSE, 10, 5)
        for s in (-1, 1):
            p.sweep(
                [knot, knot + V((s * 0.081, 0.061, 0.029)), knot + V((s * 0.107, 0.023, -0.033)), knot],
                [(0.014, 0.005), (0.027, 0.011), (0.018, 0.008), (0.013, 0.006)],
                ROSE,
                8,
                3,
                Z,
            )


class Founder(Trader):
    cheeks, jaw, eyelids, brow, nose = 1.054, 1.134, 0.794, 0.217, 0.013
    arch, smile, soot = 0.013, -0.183, 0.851

    def haircut(self) -> None:
        p = self._cap(0.193, 1.162)
        self._tuck(p, 1.196)
        for s in (-1, 1):
            for j in range(8):
                a = pi * j / 16
                c = V((s * 0.206 * cos(a), 0.202 * sin(a), 1.253 + 0.016 * sin(a)))
                self.tuft(p, c, 0.043, self.shade)
        self.bind(p, 1.307, 0.073, 0.108, 0.222, 0.199)
        # Closely shorn sides around a high swept crest. Banded locks lie clear of the ear defenders.
        for i in range(7):
            y = 0.057 * i - 0.176
            z = 1.447 + 0.067 * cos((i - 2) * 0.491)
            a = V((-0.121, y, 1.337))
            b = V((-0.099, y - 0.02, z - 0.007))
            c = V((0.02, y - 0.02, z + 0.041 + 0.017 * sin(i * 2.711)))
            d = V((0.099, y, z + 0.021))
            e = V((0.192, y + 0.047, z - 0.061))
            path = [a, b, c, d, e]
            p.sweep(
                path,
                [(0.03, 0.017), (0.043, 0.057), (0.046, 0.067), (0.047, 0.041), (0.004, 0.004)],
                self.hair if i % 4 else self.shade,
                11,
                3,
                Y,
            )
            p.sweep(
                [a - 0.024 * Y, b - 0.03 * Y + 0.027 * Z, c - 0.029 * Y + 0.052 * Z, d + 0.029 * Z, e],
                [0.001, 0.004, 0.009, 0.004, 0.0008],
                self.glint,
                6,
                3,
                Y,
            )
        for i in range(3):
            x = (i - 1) * 0.029
            p.sweep(
                [
                    self.point(x, 1.097, 0.004),
                    self.point(x, 1.08, 0.021),
                    V((x * 0.73, -0.172, 1.052 - 0.007 * cos(i * pi))),
                ],
                [0.012, 0.018, 0.003],
                self.hair,
                8,
                2,
                X,
            )
        p.oval((0, -0.076, 1.413), (0.147, 0.13, 0.103), self.shade, 14, 7)
        self._guards()
        self._chips(p)

    def _guards(self) -> None:
        p = Part("Portrait - leather ear defenders", "Head")
        for s in (-1, 1):
            c = V((s * 0.248, -0.012, 1.215))
            d = s * X
            p.disk(c, d, 0.103, 0.067, COAL, 15)
            p.disk(c + 0.035 * d, d, 0.092, 0.024, GILT, 14)
            p.disk(c + 0.049 * d, d, 0.081, 0.026, PATINA, 14)
            p.disk(c + 0.062 * d, d, 0.056, 0.015, SEAL, 12)
            for j in range(7):
                a = tau * j / 7
                q = c + 0.062 * d + 0.069 * (Y * cos(a) + Z * sin(a))
                p.disk(q, d, 0.009, 0.014, LIGHT, 7)
            p.disk(c + 0.067 * d, d, 0.026, 0.018, GOLD, 9)
            p.sweep(
                [
                    c + 0.014 * d + 0.077 * Z,
                    c + 0.025 * d + 0.131 * Z,
                    c - 0.026 * d + 0.184 * Z,
                    c - 0.088 * d + 0.222 * Z,
                ],
                [0.033, 0.031, 0.032, 0.033],
                SCALE,
                8,
                3,
                Y,
            )
            p.disk(c + 0.052 * d + 0.077 * Z, d, 0.016, 0.023, TIN, 8)

    def _chips(self, p: Part) -> None:
        for j in range(3):
            q = self.point(-0.129 + 0.013 * j, 1.163 - 0.019 * j, 0.002)
            p.oval(q, (0.005, 0.003, 0.008), OCHRE if not j else SCALE, 7, 4)
        band = Part("Headdress - brass tuning register", "Head")
        arc = band.loft(
            [(1.314, 0.236, 0.214), (1.325, 0.261, 0.22), (1.353, 0.255, 0.227), (1.37, 0.213, 0.209)],
            OCHRE,
            34,
            1,
            warp=lambda q, a: q + Z * (0.076 * q.x - 0.091 * max(0, sin(a))),
        )
        band.rim(arc[1], 0.004, CLOVE)
        for j in range(7):
            a = -0.147 + j * 0.129
            q = V((0.252 * sin(a), -0.224 * cos(a), 1.339 + 0.018 * sin(a)))
            band.disk(q, -Y, 0.009, 0.015, TIN if j < 6 else SEAL, 6)


class Fisher(Trader):
    cheeks, jaw, eyelids, brow, nose = 1.044, 1.156, 0.743, -0.09, 0.017
    arch, smile, salt, sun = 0.008, -0.037, 3, 0.811

    def haircut(self) -> None:
        hair = self._cap(0.16, 1.151)
        self._tuck(hair, 1.232)
        for s in (-1, 1):
            for j in range(7):
                a = -0.149 + j * 0.239
                self.tuft(
                    hair,
                    V((s * 0.218 * cos(a), 0.205 * sin(a), 1.203 + 0.033 * cos(3 * a))),
                    0.052,
                    self.shade if j % 3 else self.hair,
                )
            self._lock(
                hair,
                [
                    (0.199, -0.115, 1.328),
                    (0.233, -0.086, 1.244),
                    (0.191, -0.151, 1.156),
                    (0.176, -0.133, 1.114),
                ],
                0.051,
                s,
            )
        self._beard(hair)
        self.moustache(hair, 0.129, 0.045, -0.013)
        self._sou_wester()

    def _beard(self, p: Part) -> None:
        p.oval((0, -0.165, 1.057), (0.142, 0.067, 0.058), self.shade, 18, 8, power=0.851)
        for i in range(13):
            x = (i - 6) * 0.031
            q = abs(x) / 0.186
            a = self.point(x, 1.097 + 0.076 * q**2, 0.006)
            b = a + V((0, -0.023, -0.035))
            c = V((x * 0.844, -0.219 + 0.069 * q**2, 1.015 + 0.062 * q))
            tip = c + V((-0.009, 0.012, -0.014 - 0.018 * cos(i * 2.371)))
            path = [a, b, c, tip]
            p.sweep(
                path,
                [0.014, (0.041, 0.023), (0.028, 0.016), 0.003],
                self.hair if i % 4 else self.shade,
                8,
                3,
                X,
            )
            if i in (1, 5, 7, 11):
                p.sweep(
                    [a - 0.009 * Y, b - 0.022 * Y, c - 0.015 * Y, tip],
                    [0.0005, 0.002, 0.0018, 0.0007],
                    self.glint,
                    5,
                    2,
                    Y,
                )
        self.side_loop(p, -1, 0.077)

    def _sou_wester(self) -> None:
        p = Part("Portrait - storm cape hat", "Head")

        def rain(q, a):
            return q + Z * (
                0.056 * q.x - 0.153 * max(0, sin(a)) * clamp((1.517 - q.z) / 0.181) - 0.057 * q.y
            )

        crown = p.loft(
            [
                (1.36, 0.224, 0.201),
                (1.368, 0.273, 0.246),
                (1.435, 0.249, 0.224),
                (1.513, 0.196, 0.171),
                (1.534, 0.146, 0.141),
                (1.536, 0.071, 0.061),
            ],
            SEA,
            40,
            2,
            warp=rain,
        )
        p.rim(crown[2], 0.009, CYAN)
        p.rim(crown[8], 0.006, FROST)
        brim = p.loft(
            [
                (1.321, 0.354, 0.334, 0, 0.019),
                (1.333, 0.363, 0.346, 0, 0.021),
                (1.348, 0.341, 0.338, 0, 0.021),
                (1.397, 0.246, 0.23),
            ],
            CYAN,
            48,
            2,
            warp=rain,
        )
        p.rim(brim[1], 0.008, INK)
        p.rim(brim[4], 0.004, IVORY)
        p.stitch(brim[3], SAND, 0.028, 0.002)
        cord = p.loft(
            [(1.388, 0.267, 0.238), (1.407, 0.269, 0.244), (1.416, 0.255, 0.226)], INK, 34, 1, warp=rain
        )
        p.rim(cord[1], 0.006, RUST)
        p.rim(cord[0], 0.008, INK)
        c = V((0.019, -0.238, 1.423))
        p.disk(c, -Y, 0.05, 0.027, COPPER, 12)
        p.disk(c - 0.013 * Y, -Y, 0.038, 0.016, SEA, 12)
        p.oval(c - 0.023 * Y, (0.024, 0.009, 0.012), LIGHT, 9, 4)
        p.sweep(
            [c - 0.017 * X - 0.024 * Y, c - 0.029 * X - 0.024 * Y], [0.004, (0.015, 0.004)], GOLD, 6, 1, Z
        )
        for s in (-1, 1):
            p.disk((0.214 * s, -0.063, 1.479), s * X, 0.02, 0.026, COPPER, 10)
