"""Fitted clothes by trade. Hems ride on the two coat hinges and packs follow the bag pivot."""

from __future__ import annotations

from math import cos, sin, tau

import atelier
from atelier import Part, V, X, Y, Z, clamp, ellipse
from craft import COPPER, plaque
from dyes import (
    AMETHYST,
    BAY,
    BERRY,
    BROWN,
    CLOVE,
    COAL,
    CORAL,
    CRIMSON,
    CYAN,
    FLAX,
    FOAM,
    GILT,
    GREEN,
    HEMP,
    HIDES,
    INK,
    IVORY,
    LACQUER,
    LEAF,
    LILAC,
    MINT,
    MOSS,
    NACRE,
    OCHRE,
    PEARL,
    PINK,
    PURPLE,
    ROSE,
    RUST,
    SAND,
    SCALE,
    SEA,
    SEAL,
    STEEL,
    TIN,
    VELVET,
    WELTS,
    WHEAT,
)
from livery import _right_hand
from people import rosette
from portrait import FACE, GOLD, LIGHT
from residents import wheat
from tailoring import PIPING, SHOE, TAN, THREAD, buckle, button, palette
from workwear import _bib

SIDES = (-1, 1)


def finish(name: str, no: int) -> None:
    # Give the right hand a cylindrical grip. Its actual tool stays a separate model.
    atelier.PARTS[:] = [p for p in atelier.PARTS if not p.name.startswith("Coat - piping")]
    _right_hand()
    body, edge, _, wrap, shade, accent, _ = palette(name)
    for p in atelier.PARTS:
        if p.bone.startswith("Hand"):
            p.name = "Portrait - " + p.name
            p.slots = {
                ("Skin_Honey_" + FACE[name][0] if tone.startswith("Skin_Honey") else tone): i
                for tone, i in p.slots.items()
            }
        if p.name.startswith("Wool - gauntlet"):
            p.verts = [(x, y, z + 0.012 * clamp((0.67 - z) / 0.081)) for x, y, z in p.verts]
        if p.name.startswith("Wool - gathered"):
            # The old contrast seam otherwise shows through the armband in a raised pose.
            p.assign = [p.slots[body] if j == p.slots[edge] else j for j in p.assign]
        if p.name.startswith("Boot - cut vamp"):
            leather = {SHOE: HIDES[no - 1], PIPING: WELTS[no - 1]}
            p.slots = {leather.get(tone, tone): slot for tone, slot in p.slots.items()}
    # Separate cuff badges stay on the sleeves and never move with a grasping hand.
    for side, s in (("L", -1), ("R", 1)):
        p = Part("Brass cuff and bead " + side, "Elbow" + side)
        c = V((s * 0.302, -0.057, 0.622))
        p.disk(c, s * X, 0.017, 0.012, COPPER, 10)
        p.disk(c + s * 0.007 * X, s * X, 0.012, 0.009, accent, 9)
        c = V((s * 0.213, 0.001, 0.845))
        k = Part("Work sleeve " + side, "Arm" + side)
        rows = k.loft(
            [
                (h, r, r, x * s, 0)
                for h, r, x in (
                    (0.803, 0.074, 0.223),
                    (0.808, 0.082, 0.221),
                    (0.846, 0.084, 0.211),
                    (0.858, 0.08, 0.206),
                )
            ],
            shade if no % 2 else edge,
            n=14,
        )
        k.rim(rows[1], 0.0035, accent, 5)
        k.rim(rows[-1], 0.0025, wrap, 5)
        for j in range(no):
            a = (j - 0.5 * (no - 1)) * 0.221
            d = s * X * cos(a) - Y * sin(a)
            k.disk(c + d * 0.083 - Z * 0.016, d, 0.005, 0.008, LIGHT, 6)
    (diver, baker, botanist, weaver, founder, fisher)[no - 1]()


def _vest(base: str, trim: str) -> Part:
    k = Part("Twill - waistcoat", "Spine")
    rows = k.loft(
        [
            (0.712, 0.179, 0.143),
            (0.738, 0.179, 0.141),
            (0.813, 0.195, 0.146),
            (0.893, 0.196, 0.141),
            (0.94, 0.182, 0.129),
            (0.966, 0.149, 0.112),
        ],
        base,
        24,
        2,
        power=0.859,
    )
    for j in (1, 9):
        k.rim(rows[j], 0.004, trim, 6)
    return k


def _sling(p: Part, sign: int, tone: str, edge: str) -> None:
    # A diagonal strap wraps over the shoulder, ending behind the satchel.
    pts = [
        (-0.128, 0.106, 0.689),
        (-0.066, 0.146, 0.77),
        (0.074, 0.136, 0.896),
        (0.124, 0.083, 0.951),
        (0.112, 0.006, 0.973),
        (0.12, -0.087, 0.941),
        (0.049, -0.139, 0.861),
        (-0.058, -0.144, 0.771),
        (-0.147, -0.091, 0.694),
    ]
    path = [V((sign * x, y, z)) for x, y, z in pts]
    rows = p.sweep(path, [(0.024, 0.009)] * len(path), tone, 8, 2, X, power=0.621)
    for j in (0, 4):
        p.sweep([r[j] for r in rows], 0.003, edge, 5, 1, Z)
    plaque(p, (-0.047 * sign, -0.155, 0.779), (0.049, 0.016, 0.051), COPPER)
    p.disk((-0.047 * sign, -0.165, 0.779), -Y, 0.017, 0.012, LIGHT, 8)


def _badge(p: Part, c: V, r: float, mat: str, stone: str) -> None:
    p.disk(c, -Y, r, 0.024, COPPER, 12)
    p.disk(c - 0.014 * Y, -Y, r * 0.851, 0.011, mat, 12)
    p.rim(ellipse(c - 0.019 * Y, (r * 0.784, r * 0.784), 12, X, Z), 0.003, GOLD, 5)
    p.oval(c - 0.021 * Y, (r * 0.254, r * 0.172, r * 0.254), stone, 8, 5)


def diver() -> None:
    p = _vest(CRIMSON, CORAL)
    for s in SIDES:
        v = V((s * 0.133, -0.094, 0.926))
        p.sweep(
            [v, v - X * s * 0.074 - Y * 0.049 - 0.088 * Z, (0, -0.152, 0.796)],
            [(0.024, 0.009), (0.02, 0.009), (0.009, 0.006)],
            PINK,
            7,
            3,
            X,
        )
    for j in range(7):
        x = (j - 3) * 0.029
        p.oval(
            (x, -0.149 + 0.302 * x * x, 0.839 + x * x * 5.8),
            (0.011, 0.008, 0.011),
            PEARL if j != 6 else NACRE,
            8,
            4,
        )
    c = V((0, -0.155, 0.815))
    for j in range(7):
        a = 0.31 * j - 0.93
        d = X * sin(a) + Z * cos(a)
        p.sweep(
            [c - 0.052 * Z, c + d * 0.053 - 0.052 * Z], [0.004, 0.011], PINK if j % 2 else CORAL, 7, 1, Y
        )
    p.oval(c - 0.052 * Z - 0.009 * Y, (0.015, 0.012, 0.015), PEARL, 8, 5)
    # A shell creel with its drawcord threaded through alternating turquoise and bone floats.
    pack = Part("Bag - mother of pearl creel", "Bag")
    rows = pack.loft(
        [
            (0.537, 0.112, 0.052, 0, 0.198),
            (0.596, 0.143, 0.079, 0, 0.198),
            (0.721, 0.163, 0.091, 0, 0.192),
            (0.849, 0.145, 0.077, 0, 0.187),
            (0.87, 0.149, 0.075, 0, 0.188),
            (0.877, 0.108, 0.057, 0, 0.188),
        ],
        INK,
        24,
        2,
    )
    for j in range(1, 10, 2):
        pack.rim(rows[j], 0.005, HEMP, 5)
    for j in range(2, 12):
        pts = [ring[j] for ring in rows]
        pack.sweep(pts, 0.004, FOAM, 5, 1, X)
        q = pts[-3]
        pack.oval(q, (0.015, 0.017, 0.016), PEARL if j % 2 else NACRE, 8, 4)
    for s in SIDES:
        p.sweep(
            [
                (s * 0.127, 0.153, 0.801),
                (s * 0.134, 0.119, 0.908),
                (s * 0.128, 0.061, 0.968),
                (s * 0.104, -0.068, 0.964),
                (s * 0.101, -0.126, 0.882),
            ],
            [(0.019, 0.009)] * 5,
            SCALE,
            8,
            2,
            X,
        )
        button(p, (s * 0.099, -0.136, 0.88), -Y, 0.011, GOLD, False)
        pack.oval((s * 0.081, 0.208, 0.871), (0.047, 0.048, 0.052), FOAM if s < 0 else CORAL, 9, 5)


def baker() -> None:
    p = _bib(IVORY, CLOVE, 0.399)
    c = V((0, -0.151, 0.78))
    plaque(p, c, (0.208, 0.022, 0.122), RUST)
    plaque(p, c - 0.013 * Y, (0.183, 0.006, 0.104), CLOVE)
    p.stitch(
        [c - 0.017 * Y - 0.042 * Z - 0.083 * X, c - 0.017 * Y - 0.042 * Z + 0.083 * X], IVORY, 0.017, 0.0018
    )
    for s in SIDES:
        wheat(p, c - 0.023 * Y - 0.027 * Z, 0.061, s * 0.594)
        p.sweep(
            [(s * 0.101, 0.123, 0.893), (s * 0.105, 0.144, 0.814), (s * 0.096, 0.162, 0.729)],
            0.012,
            CLOVE,
            7,
            2,
        )
    p.loft([(0.657, 0.196, 0.164), (0.671, 0.201, 0.165), (0.701, 0.186, 0.158)], RUST, 23, 2, power=0.841)
    for j in range(7):
        x = (j - 3) * 0.025
        p.oval((x, -0.166 + x * x * 1.561, 0.679), (0.007, 0.004, 0.008), SAND, 7, 3)
    # The flour sack and tasting spoon travel with the baker. The cloth is gathered at the neck.
    bag = Part("Bag - flour and oven peel", "Bag")
    plaque(bag, (0, 0.19, 0.714), (0.351, 0.112, 0.239), SHOE)
    plaque(bag, (0, 0.249, 0.673), (0.347, 0.055, 0.151), TAN)
    rows = bag.loft(
        [
            (0.694, 0.096, 0.054, 0.041, 0.231),
            (0.744, 0.121, 0.076, 0.041, 0.231),
            (0.844, 0.081, 0.053, 0.042, 0.225),
            (0.872, 0.054, 0.031, 0.034, 0.232),
            (0.913, 0.066, 0.047, 0.03, 0.243),
        ],
        IVORY,
        18,
        2,
        warp=lambda q, a: q + X * 0.009 * sin(7 * a),
    )
    bag.rim(rows[6], 0.008, CLOVE)
    q = V((-0.11, 0.237, 0.711))
    bag.sweep([q, q + Z * 0.216], 0.014, FLAX, 8, 1, X)
    bag.oval(q + Z * 0.239, (0.046, 0.017, 0.067), FLAX, 12, 6, power=0.641)
    bag.disk(q + Y * 0.017 + Z * 0.239, Y, 0.019, 0.009, WHEAT, 8)
    plaque(bag, (0, 0.282, 0.68), (0.319, 0.043, 0.079), SCALE)
    for s in SIDES:
        button(bag, (s * 0.13, 0.304, 0.679), Y, 0.012, LIGHT, False)
        cord = V((0.035, 0.261, 0.872))
        bag.sweep(
            [
                cord,
                cord + X * s * 0.037 + 0.008 * Y,
                cord + X * s * 0.053 - 0.021 * Z + 0.02 * Y,
                cord - 0.008 * Z,
            ],
            0.005,
            HEMP,
            6,
            2,
            Z,
        )
    bag.oval((0.038, 0.266, 0.872), (0.011, 0.008, 0.013), GILT, 7, 4)
    for i in range(3):
        base = V((0.02 * (i - 1), 0.304, 0.662))
        bag.sweep(
            [base, base + 0.018 * Z, base + 0.041 * Z], [0.002, (0.008, 0.004), 0.001], WHEAT, 6, 1, X
        )


def botanist() -> None:
    p = _vest(BAY, MOSS)
    _sling(p, -1, TAN, SAND)
    for s in SIDES:
        a = V((s * 0.089, -0.119, 0.884))
        p.sweep(
            [a, a + V((s * 0.034, -0.003, 0.043)), a + 0.078 * Z],
            [0.009, (0.018, 0.011), 0.003],
            LEAF,
            6,
            2,
            X,
        )
    for j in range(3):
        c = V((-0.091 + 0.019 * j, -0.148, 0.819 - 0.041 * j))
        p.oval(c, (0.011, 0.012, 0.019), BERRY, 8, 4)
    rosette(p, V((-0.078, -0.161, 0.878)), 0.033, BERRY, WHEAT)
    bag = Part("Bag - pressed foliage book and salve", "Bag")
    for i, (y, tone) in enumerate(((0.182, GREEN), (0.227, SCALE))):
        h = 0.251 - 0.039 * i
        plaque(bag, (-0.034, y, 0.737), (0.269, 0.064, h), tone)
        plaque(bag, (-0.028, y, 0.739), (0.264, 0.053, h - 0.022), IVORY)
    plaque(bag, (-0.035, 0.256, 0.735), (0.269, 0.028, 0.211), MOSS)
    plaque(bag, (0.028, 0.273, 0.737), (0.041, 0.023, 0.237), SHOE)
    button(bag, (0.027, 0.288, 0.738), Y, 0.016, GOLD, False)
    # A dried stem is embossed on the specimen album.
    stem = V((-0.083, 0.271, 0.68))
    bag.sweep([stem, stem + 0.032 * Z, stem + 0.107 * Z + 0.023 * X], 0.003, IVORY, 5, 2, Y)
    for i in range(5):
        d = X * (-1 if i % 2 else 1)
        start = stem + Z * (0.025 + i * 0.014) + X * (0.003 * i)
        finish = start + 0.043 * d + 0.027 * Z
        bag.sweep(
            [start, start.lerp(finish, 0.48), finish],
            [0.002, (0.011, 0.006), 0.001],
            IVORY if i > 1 else LEAF,
            6,
            2,
            Y.cross(finish - start),
        )
    for i in range(3):
        a = V((-0.121, 0.239, 0.821))
        b = a + V((0.069 * (i - 1), 0.024, 0.123 + 0.026 * cos(i)))
        bag.sweep(
            [a, (a + b) * 0.5 - Y * 0.013, b], [0.003, (0.024, 0.011), 0.001], LEAF if i else MINT, 7, 2, X
        )
    bag.loft(
        [
            (0.624, 0.036, 0.037, 0.127, 0.188),
            (0.637, 0.052, 0.056, 0.127, 0.188),
            (0.769, 0.051, 0.056, 0.127, 0.188),
            (0.804, 0.031, 0.034, 0.127, 0.188),
        ],
        NACRE,
        11,
        2,
    )
    bag.disk((0.127, 0.188, 0.807), Z, 0.038, 0.052, BROWN, 9)
    bag.disk((0.127, 0.188, 0.69), Z, 0.061, 0.053, SCALE, 12)
    button(bag, (0.127, 0.245, 0.69), Y, 0.011, LIGHT, False)


def weaver() -> None:
    p = _vest(PURPLE, LILAC)

    def bias(q: V, a: float) -> V:
        return q + Z * (0.023 * cos(8 * a) * clamp((0.975 - q.z) / 0.136) - 0.04 * max(0, sin(a)))

    rows = p.loft(
        [
            (0.856, 0.231, 0.161),
            (0.874, 0.229, 0.161),
            (0.922, 0.216, 0.15),
            (0.966, 0.174, 0.125),
            (0.998, 0.104, 0.096),
        ],
        AMETHYST,
        40,
        2,
        warp=bias,
    )
    for i, mat in ((0, PURPLE), (1, LIGHT), (2, ROSE), (4, LILAC)):
        p.rim(rows[i], 0.004, mat, 5)
    for j in range(28, 34):
        v = rows[0][j]
        p.sweep([v, v - 0.024 * Z, v - 0.043 * Z], [0.003, 0.004, 0.009], WHEAT if j % 2 else ROSE, 6, 1, Y)
    _badge(p, V((0, -0.158, 0.911)), 0.043, PURPLE, NACRE)
    tape = [(-0.156, -0.066, 0.753), (-0.074, -0.147, 0.761), (0.044, -0.151, 0.77), (0.139, -0.108, 0.779)]
    p.sweep(tape, [(0.017, 0.005)] * 4, SAND, 7, 2, Z)
    for i in range(7):
        q = V((-0.073 + 0.021 * i, -0.153, 0.765))
        p.sweep([q, q + Z * (0.009 if i % 2 else 0.015)], 0.0023, VELVET, 4, 1, Y)
    bag = Part("Bag - travelling loom and pair of shuttles", "Bag")
    plaque(bag, (0, 0.181, 0.732), (0.301, 0.099, 0.214), PURPLE)
    for i in range(7):
        x = (i - 3) * 0.037
        plaque(bag, (x, 0.238, 0.737), (0.034, 0.038, 0.19), LILAC if i % 2 else ROSE if i % 3 else SAND)
    for s in SIDES:
        plaque(bag, (s * 0.139, 0.233, 0.745), (0.032, 0.057, 0.236), FLAX)
        plaque(bag, (0, 0.242, 0.744 + s * 0.089), (0.298, 0.052, 0.036), BROWN)
        q = V((s * 0.084, 0.204, 0.863))
        bag.sweep([q - Z * 0.075, q, q + Z * 0.076], [0.009, (0.032, 0.02), 0.003], SAND, 7, 1, X)
        for t in SIDES:
            button(bag, (s * 0.137, 0.269, 0.745 + t * 0.087), Y, 0.011, GOLD, False)


def founder() -> None:
    p = _bib(SCALE, COAL, 0.426, True)
    plaque(p, (0, -0.147, 0.771), (0.243, 0.03, 0.157), COAL)
    plaque(p, (0, -0.162, 0.76), (0.23, 0.032, 0.104), SCALE)
    p.stitch([V((-0.094, -0.18, 0.728)), V((0.094, -0.18, 0.728))], THREAD, 0.019, 0.002)
    for s in SIDES:
        for j in range(3):
            button(p, (s * 0.087, -0.173, 0.82 - 0.041 * j), -Y, 0.008, LIGHT, False)
    c = V((0, -0.18, 0.769))
    for s in SIDES:
        p.sweep([c + s * 0.018 * X, c + s * 0.058 * X + Z * 0.049], 0.005, OCHRE, 5, 1, Y)
    p.oval(c, (0.027, 0.007, 0.028), GILT, 8, 5)
    p.oval(c - 0.011 * Y, (0.013, 0.008, 0.014), SEAL, 8, 5)
    bag = Part("Bag - bell punches and spare ear pad", "Bag")
    plaque(bag, (0, 0.177, 0.739), (0.321, 0.106, 0.218), COAL)
    plaque(bag, (0, 0.228, 0.682), (0.316, 0.071, 0.147), INK)
    for i in range(4):
        v = V((-0.094 + 0.064 * i, 0.229, 0.723))
        a = v + Z * (0.173 - 0.036 * sin(i * 2))
        bag.sweep([v, a], 0.017, BROWN, 7, 1, X)
        if i % 2:
            bag.disk(a, Z, 0.029, 0.069, STEEL, 7)
        else:
            bag.disk(a, X, 0.029, 0.081, GILT if not i else TIN, 8)
        bag.disk(a - 0.041 * Z, Z, 0.021, 0.017, COPPER, 7)
    plaque(bag, (0, 0.259, 0.726), (0.31, 0.031, 0.081), SCALE)
    for s in SIDES:
        buckle(bag, (s * 0.066, 0.278, 0.73), 0.023, 0.023, LIGHT)
    bag.disk((0, 0.269, 0.681), Y, 0.065, 0.044, COAL, 12)
    bag.disk((0, 0.294, 0.681), Y, 0.047, 0.023, COPPER, 12)
    bag.disk((0, 0.309, 0.681), Y, 0.031, 0.021, STEEL, 11)


def fisher() -> None:
    p = _vest(SEA, CYAN)
    for j in range(3):
        h = 0.768 + 0.058 * j
        c = V((0, -0.153, h))
        p.sweep([c - X * 0.071, c + X * 0.071], 0.006, SAND, 6, 1, Z)
        p.oval(c - 0.009 * Y, (0.042, 0.011, 0.018), IVORY, 10, 5)
        p.sweep(
            [c - X * 0.03 - Y * 0.008, c - X * 0.052 - Y * 0.008], [0.006, (0.021, 0.007)], WHEAT, 6, 1, Z
        )
        p.disk(c + X * 0.019 - Y * 0.019, -Y, 0.005, 0.006, INK, 7)
    _sling(p, 1, COAL, HEMP)
    bag = Part("Bag - wet line and cork floats", "Bag")
    plaque(bag, (0, 0.171, 0.766), (0.341, 0.083, 0.241), SCALE)
    plaque(bag, (0, 0.219, 0.764), (0.351, 0.052, 0.163), LACQUER)
    for j in range(4):
        bag.rim(
            ellipse((0, 0.251, 0.762), (0.082 + 0.021 * j, 0.067 + 0.021 * j), 23, X, Z), 0.013, HEMP, 6
        )
    for i in range(3):
        a = tau * (i + 0.142) / 3
        c = V((0.132 * cos(a), 0.267, 0.761 + 0.114 * sin(a)))
        bag.oval(c, (0.033, 0.031, 0.056), CORAL if i else SAND, 8, 5)
        bag.disk(c, Z, 0.034, 0.022, IVORY, 9)
    bag.sweep(
        [(-0.059, 0.232, 0.689), (-0.082, 0.272, 0.613), (-0.04, 0.285, 0.584), (-0.016, 0.284, 0.629)],
        [0.017, 0.013, 0.011, 0.002],
        TIN,
        7,
        3,
        Y,
    )


def distant_bands(name: str, index: int) -> None:
    """Single-shell armbands keep the narrow raised seam from turning into a spike at distance."""
    import bpy

    body, edge, _, wrap, shade, accent, _ = palette(name)
    band = shade if index % 2 else edge
    rows = (
        (0.732, 0.046, 0.236),
        (0.761, 0.064, 0.236),
        (0.801, 0.071, 0.226),
        (0.805, 0.083, 0.222),
        (0.812, 0.084, 0.221),
        (0.852, 0.085, 0.209),
        (0.858, 0.081, 0.205),
        (0.884, 0.079, 0.193),
        (0.921, 0.074, 0.18),
        (0.949, 0.053, 0.166),
        (0.959, 0.021, 0.162),
    )
    colors = (body, body, band, accent, band, wrap, body, body, body, body)
    for side, s in (("L", -1), ("R", 1)):
        joint = "Arm" + side
        pivot = bpy.data.objects["WP_" + joint]
        for source in list(pivot.children):
            if source.name.startswith(("Wool - gathered", "Work sleeve")):
                bpy.data.objects.remove(source, do_unlink=True)
        atelier.PIVOTS[joint] = pivot, pivot.matrix_world.translation.copy()
        p = Part("Heavy work sleeve " + side, joint)
        p.loft([(h, r, r, s * x) for h, r, x in rows], lambda i, j: colors[j], 10)
        obj = p.bake()
        tint = obj.data.color_attributes.new(name="Tint", type="FLOAT_COLOR", domain="POINT")
        tint.data.foreach_set("color", [1.0] * (4 * len(obj.data.vertices)))
        for material, n in p.slots.items():
            obj.data.materials[n] = bpy.data.materials[material]
    atelier.material.cache_clear()
