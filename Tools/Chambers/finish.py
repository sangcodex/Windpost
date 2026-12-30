"""Dark worn edges, residual salt, brass keys and ownership marks."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import PARTS, Part, V, X, Y, Z
from joinery import BRONZE, GOLD, SIDES, STEEL, TRIM, hoop, strut, stud

BONE = "Paint_Bone_FFDB95"
IVORY = "Paint_Porcelain_FBEAC3"
SALT = "Stone_Bloom_C1D6BE"
SCAR = "Wood_Chisel_D59D5F"
ASH = "Wood_Ash_BA7744"
OAK = "Wood_Cooper_774528"
LEAD = "Metal_Graphite_263243"
RED = "Paint_Seal_E84C3F"
RIVER = "Paint_NightRiver_113D52"
SURF = "Paint_Shoal_B7ECCC"
PAPER = "Fabric_Chart_FBE5A7"
INK = "Paint_Pen_493441"
VELVET = "Fabric_Plush_722634"
JET = "Metal_Blackened_242438"


def wear() -> None:
    """Bake a restrained shadow at the foot of the furniture into the Tint channel."""
    for p in PARTS:
        if p.bone != "Frame":
            continue
        for i, (x, y, z) in enumerate(p.verts):
            fleck = .5 + .27 * cos(x * 5.4 - y * 3.8) + .23 * sin(y * 19 + z * 6.2)
            low = max(0, 1 - z / .276) * (.481 + .519 * fleck)
            p.colors[i] = (1 - .371 * low, 1 - .223 * low, 1 - .075 * low)


def chip(p: Part, c, span: float, mat=SCAR) -> None:
    x, y, z = c
    for j in range(3):
        pos = V((x + .127 * j * span, y, z - j * .014))
        line = [pos - X * span * .462, pos + .004 * Z, pos + X * span * (.53 - j * .091)]
        p.sweep(line, [.001, .005, .001], mat, 4, 1, Y)


def key(p: Part, c, length=.214) -> None:
    c = V(c)
    hoop(p, c + length * .134 * X, .123 * length, .033 * length, GOLD, 12, X, Y)
    p.sweep([c + length * .227 * X, c + length * X], length * .041, BRONZE, 7, 1, Y)
    for j in range(3):
        point = c + (.626 + .146 * j) * length * X
        strut(p, point, point - Y * length * (.185 if j % 2 else .113),
              length * .089, length * .066, GOLD)


def rivets(p: Part, c, radius, count, size, normal=-Y, hue=TRIM) -> None:
    tangent = normal.cross(X)
    for j in range(count):
        a = tau * j / count
        stud(p, V(c) + radius * (X * sin(a) + tangent * cos(a)), size, hue, normal)


def spray(p: Part, c, width: float, hue=SURF) -> None:
    x, y, z = c
    for s in SIDES:
        pts = [(x + width * (i / 14 - .5), y, z + .037 * width * (sin(i * .88) + 1.144 * s))
               for i in range(15)]
        p.sweep(pts, width * .016, hue if s > 0 else STEEL, 5, 1, Y)
