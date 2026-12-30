"""A bent goose feather and a counting desk. The ledger stays flat at the nib contact."""

from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    AMBER,
    BRONZE,
    CHERRY,
    DARK,
    GOLD,
    IRON,
    MINT,
    PATINA,
    SIDES,
    TRIM,
    WOOD,
    hoop,
    plank,
    spindle,
    strut,
    stud,
)
from marks import AQUA, BRIAR, FLAGS, FLAX, GRAIN, ICE, INDIGO, TEA, TEAL, WAX
from nib import ACROSS, CLERK, OUT, PAGE, TIP, TOP, UP, blender
from wharf import _beam, _stud

FLOSS = "Fabric_Barb_FFEAC9"
ROUGE = "Fabric_DyedTip_B83642"
FAWN = "Fabric_Barb_FFAB75"
SHAFT = "Wood_Shaft_5F3532"
INK = "Paint_Cuttlefish_27203C"
CARD = "Fabric_Morning_FFDEA0"
PLUME = V((-0.133, 0.041, 0.254))


def _quill_tip(k: Part) -> None:
    # Everything starts at the grip. The circular nib has a physical centre for assembly checks.
    k.sweep(
        [(-0.019, 0.035, 0.1), (0, 0, 0), TIP * 0.693, TIP * 0.777, TIP * 0.953, TIP],
        [0.003, 0.0051, 0.0051, 0.009, 0.003, 0.00027],
        lambda i, j: SHAFT if j < 2 else GOLD if j < 4 else INK,
        10,
        1,
        ACROSS,
    )
    for a in (-0.061, -0.056, 0.057, 0.062):
        k.disk(UP * a, UP, 0.0064, 0.0035, TRIM, 9)
    k.sweep(
        [TIP * 0.746 + OUT * 0.008, TIP * 0.903 + OUT * 0.004, TIP * 0.979 + OUT * 0.0013],
        0.00085,
        INK,
        5,
        1,
    )
    k.disk(TIP * 0.84 + OUT * 0.006, OUT, 0.0023, 0.001, INDIGO, 9)


def _vane(k: Part) -> None:
    line = [
        V(p)
        for p in (
            (-0.014, 0.026, 0.074),
            (-0.024, 0.041, 0.116),
            (-0.042, 0.064, 0.162),
            (-0.066, 0.072, 0.205),
            (-0.102, 0.061, 0.239),
            PLUME,
        )
    ]
    k.sweep(line, [0.0043, 0.005, 0.004, 0.003, 0.002, 0.0006], FLOSS, 8, 4, ACROSS)
    # Each barb bends in two directions. A few splits stay visible at arm's length.
    d = (X + 0.235 * Y + 0.47 * Z).normalized()
    for s in SIDES:
        steps = (
            (0, 0.008),
            (0.15, 0.017),
            (0.273, 0.034),
            (0.321, 0.031 if s < 0 else 0.039),
            (0.352, 0.041),
            (0.533, 0.045),
            (0.558, 0.032),
            (0.59, 0.044),
            (0.674, 0.04),
            (0.729, 0.034),
            (0.774, 0.026 if s > 0 else 0.033),
            (0.788, 0.031),
            (0.918, 0.012),
            (1, 0.001),
        )
        strips = []
        for j, (t, w) in enumerate(steps):
            n = min(4, int(t * 5))
            c = line[n].lerp(line[n + 1], 5 * t - n)
            c -= OUT * 0.0014
            w *= 0.958 if s > 0 else 0.79
            radial = s * d + UP * (0.313 + s * 0.096)
            row = [
                c - 0.0013 * d * s,
                c + radial * 0.47 * w - OUT * 0.003,
                c + w * radial,
                c + radial * 0.47 * w + OUT * 0.004,
            ]
            strips.append(row if s > 0 else row[::-1])
        k.skin(strips, lambda i, j: ROUGE if j >= 9 else FAWN if (j in (1, 2, 6) or i == 1) else FLOSS)
        for n in (2, 4, 7, 8, 10):
            knot = strips[n][0 if s > 0 else 3]
            out = strips[n][2 if s > 0 else 1]
            k.sweep(
                [knot, knot.lerp(out, 0.51) + OUT * 0.004, out - OUT * 0.001],
                [0.001, 0.0017, 0.0006],
                FLOSS if n < 10 else FAWN,
                5,
                1,
                Y,
            )
    k.sweep(
        [
            line[0],
            line[1] + OUT * 0.004,
            line[2] + OUT * 0.004,
            line[3] + 0.004 * OUT,
            line[4] + 0.003 * OUT,
            PLUME,
        ],
        [0.0028, 0.002, 0.002, 0.0016, 0.001, 0.0003],
        TRIM,
        6,
        2,
        ACROSS,
    )


def quill() -> None:
    k = Part("Tern feather and a split nib", "Frame", blender)
    _quill_tip(k)
    _vane(k)
    # The HandR-to-Blender map changes handedness.
    k.faces = [f[::-1] for f in k.faces]
    pivot("Tip", blender(TIP), "Frame")
    pivot("Plume", blender(PLUME), "Frame")


def _base() -> None:
    p = Part("Counter - carved knee braces", "Frame")
    for s in SIDES:
        x = s * 0.698
        plank(p, (x, 0, 0.056), (0.252, 0.737, 0.112), TEA, 0.016)
        plank(p, (x, 0, 0.109), (0.228, 0.719, 0.039), GOLD, 0.009)
        for t in SIDES:
            y = t * 0.257
            plank(p, (x, y, 0.417), (0.174, 0.159, 0.594), CHERRY, 0.018)
            plank(p, (x, y, 0.156), (0.19, 0.189, 0.056), BRONZE, 0.009)
            plank(p, (x, y, 0.204), (0.182, 0.181, 0.054), TEAL, 0.009)
            plank(p, (x, y, 0.614), (0.188, 0.192, 0.051), GOLD)
            for a in SIDES:
                _beam(p, (x + a * 0.061, y, 0.398), (0.021, 0.166, 0.246), TEA)
            stud(p, (x, y + 0.08 * t, 0.506), 0.025, TRIM, Y * t)
            stud(p, (x, y + 0.08 * t, 0.282), 0.021, TRIM, Y * t)
            strut(p, (x, y, 0.466), (x - s * 0.205, y, 0.663), 0.093, 0.118, WOOD, Y)
        plank(p, (x, 0, 0.649), (0.207, 0.727, 0.081), CHERRY, 0.013)
        _beam(p, (x, 0, 0.373), (0.088, 0.456, 0.479), INDIGO)
        for j in range(5):
            _beam(
                p, (x + s * 0.053, 0.062 * (j - 2), 0.378), (0.028, 0.058, 0.461), TEAL if j % 2 else INDIGO
            )
            stud(p, (x + s * 0.067, 0.062 * (j - 2), 0.231), 0.011, GOLD, X * s)
    _beam(p, (0, -0.236, 0.275), (1.292, 0.146, 0.082), TEA)
    _beam(p, (0, -0.274, 0.263), (1.255, 0.083, 0.021), GOLD)
    for j in range(10):
        x = (j - 4.5) * 0.122
        _beam(p, (x, -0.252, 0.469), (0.118, 0.089, 0.344), INDIGO if j % 2 else TEAL)
        for k in (0, 1):
            stud(p, (x, -0.299, 0.325 + k * 0.267), 0.012, TRIM)
    spindle_points = [V((0.616 * s, -0.314, 0.455)) for s in SIDES]
    p.sweep(spindle_points, 0.018, GOLD, 7, 1, Z)
    for s in SIDES:
        c = V((0.399 * s, -0.301, 0.443))
        for j in range(3):
            wave = [
                c + X * ((i - 7) * 0.027) + Z * (0.053 * (j - 1) + 0.024 * sin(i * 0.78 + j * 0.547))
                for i in range(15)
            ]
            p.sweep(wave, 0.012, TRIM if j == 1 else AQUA, 5, 1, Y)
    c = V((0, -0.312, 0.461))
    p.disk(c, -Y, 0.197, 0.056, TEA, 24)
    p.disk(c - Y * 0.031, -Y, 0.177, 0.028, TEAL, 24)
    hoop(p, c - 0.047 * Y, 0.17, 0.009, GOLD, 24)
    c -= 0.058 * Y
    p.sweep([c - 0.098 * Z, c + 0.106 * Z], 0.014, GOLD, 8, 1)
    p.sweep([c - 0.113 * X + 0.067 * Z, c + 0.113 * X + 0.067 * Z], 0.011, TRIM, 7, 1, Y)
    for s in SIDES:
        q = c + 0.084 * s * X
        p.sweep([q - 0.046 * X - 0.029 * Z, q + 0.064 * Z, q + 0.046 * X - 0.029 * Z], 0.006, GOLD, 6, 1, Y)
        p.oval(q - 0.034 * Z, (0.054, 0.012, 0.017), TRIM, 10, 5)
    p.disk(c - Z * 0.091, -Y, 0.024, 0.024, MINT, 11)
    plank(p, (0, 0, 0.679), (1.636, 0.683, 0.109), TEA, 0.017)
    plank(p, (0, 0, 0.717), (1.692, 0.747, 0.021), GOLD, 0.005)
    for i in range(4):
        plank(p, (0, (i - 1.5) * 0.2, TOP - 0.029), (1.76, 0.2, 0.058), CHERRY if i % 2 else WOOD, 0.006)
    for s in SIDES:
        x = s * 0.824
        for t in SIDES:
            y = 0.343 * t
            plank(p, (x, y, TOP), (0.084, 0.09, 0.009), BRONZE, 0.003)
            stud(p, (x, y, TOP + 0.007), 0.016, RIM, Z)


RIM = "Brass_Reeded_DF9145"


def _ledger() -> None:
    p = Part("Ledger - six sections and an unfinished line", "Frame")
    plank(p, (0, 0.171, TOP + 0.0049), (0.608, 0.341, 0.0102), TEA, 0.003)
    for s in SIDES:
        plank(p, (s * 0.142, 0.174, TOP + 0.015), (0.286, 0.331, 0.014), CARD, 0.003)
        plank(p, (s * 0.142, 0.174, TOP + 0.024), (0.282, 0.327, 0.009), FLAX, 0.002)
        # Book opens to two pages. The flat last third meets the writing hand.
        plank(p, (s * 0.147, 0.174, PAGE - 0.003), (0.27, 0.326, 0.006), ICE, 0.001)
        for i in range(7):
            y = 0.083 + 0.032 * i
            _beam(p, (s * 0.144, y, PAGE), (0.227, 0.002, 0.0004), CARD)
            if i == 6 and s > 0:
                continue
            _beam(p, (s * 0.252, y + 0.009, PAGE), (0.019, 0.01, 0.0008), FLAGS[min(i, 5)])
            for j in range(3):
                x = s * (0.069 + 0.059 * j)
                w = 0.036 + 0.019 * cos(i * 7 + j * 9)
                _beam(p, (x, y + 0.012, PAGE), (w, 0.002, 0.0008), INDIGO)
                for k in range(2):
                    u = x + (0.016 * k - 0.009) * s
                    _beam(
                        p,
                        (u, y + 0.007, PAGE),
                        (0.003 + 0.005 * k, 0.007 + 0.004 * sin(j * 5 + k * 3), 0.0006),
                        TEA,
                    )
        for j in range(2):
            x = s * (0.037 + 0.188 * j)
            _beam(p, (x, 0.193, PAGE), (0.002, 0.292, 0.0004), GRAIN)
        for k in range(3):
            _beam(p, (s * (0.187 - k * 0.056), 0.042, PAGE), (0.051, 0.013, 0.001), WAX if k == 1 else TEAL)
    strut(p, (0, 0.008, TOP + 0.02), (0, 0.344, TOP + 0.02), 0.014, 0.015, TEA)
    for j in range(9):
        y = 0.032 + 0.036 * j
        p.sweep([(-0.022, y, 0.814), (0, y, 0.822), (0.022, y, 0.814)], 0.0028, GOLD, 5, 2, Y)
    for k in range(6):
        x = 0.047 * k - 0.117
        _beam(p, (x, 0.002, 0.797), (0.033, 0.037, 0.005), FLAGS[k])
    pivot("Page", (0.144, 0.292, PAGE), "Frame")
    # The clipped seventh entry slips under a removable stamp.
    px = 0.483
    for k in range(4):
        plank(
            p,
            (px, -0.214, TOP + 0.0024 + k * 0.00419),
            (0.192, 0.203, 0.005),
            FLAX if k != 3 else ICE,
            0.001,
            (0, 0, (k - 3) * 0.038),
        )
    for j in range(4):
        _beam(p, (px, -0.286 + j * 0.011, TOP + 0.018), (0.092 + 0.037 * sin(4 * j), 0.004, 0.001), TEA)
    p.disk((px - 0.057, -0.148, TOP + 0.018), Z, 0.018, 0.002, WAX, 11)


def _stamp() -> None:
    p = Part("Dock press - split bearing and lift", "Frame")
    x = 0.483
    y = -0.193
    for s in SIDES:
        plank(p, (x + 0.119 * s, y, 0.885), (0.035, 0.076, 0.201), IRON, 0.008)
        plank(p, (x + 0.119 * s, y, 0.811), (0.049, 0.117, 0.056), BRONZE, 0.005)
        _stud(p, (x + 0.119 * s, y - 0.037, 0.922), 0.013, 0.009, TRIM, -Y)
    for s in SIDES:
        plank(p, (x + 0.081 * s, y, 0.985), (0.128, 0.083, 0.044), BRONZE, 0.007)
    for s in SIDES:
        _beam(p, (x, y + 0.028 * s, 0.985), (0.042, 0.023, 0.044), GOLD)
    key = "Stamp"
    pivot(key, (x, y, 0.857), "Frame")
    k = Part("Dock press - returning seal", key)
    spindle(
        k,
        x,
        y,
        [
            (0.856, 0.046),
            (0.868, 0.046),
            (0.882, 0.043),
            (0.894, 0.016),
            (0.908, 0.013),
            (1.071, 0.013),
            (1.092, 0.027),
            (1.1, 0.031),
        ],
        lambda i, j: WAX if not j else GOLD,
        14,
    )
    k.oval((x, y, 1.118), (0.068, 0.049, 0.036), TEAL, 14, 7)
    k.disk((x, y, 1.151), Z, 0.027, 0.009, TRIM, 11)
    pivot("Seal", (x, y, 0.856), key)


def _stationery() -> None:
    p = Part("Ink caddy, wax sticks, coins and mail slots", "Frame")
    for i, color in enumerate((INDIGO, WAX)):
        x = 0.404 + 0.137 * i
        y = 0.243
        spindle(
            p,
            x,
            y,
            [
                (TOP, 0.035),
                (TOP + 0.008, 0.052),
                (TOP + 0.039, 0.056),
                (TOP + 0.063, 0.049),
                (TOP + 0.079, 0.031),
                (TOP + 0.092, 0.04),
                (TOP + 0.101, 0.036),
            ],
            color,
            12,
        )
        hoop(p, (x, y, TOP + 0.089), 0.037, 0.007, TRIM, 12, X, Y)
        p.disk((x, y, TOP + 0.102), Z, 0.026, 0.005, INK if not i else BRIAR, 12)
    pivot("Ink", (0.404, 0.243, TOP + 0.105), "Frame")
    for j in range(3):
        y = 0.047 + j * 0.036
        p.sweep(
            [(0.379, y, TOP + 0.015), (0.567, y - 0.014, TOP + 0.015)],
            0.016,
            WAX if j % 2 else TEA,
            8,
            1,
            Z,
        )
        p.disk((0.41, y - 0.003, TOP + 0.015), X, 0.018, 0.019, TRIM, 9)
    for i in range(5):
        for j in range(1 + i % 3):
            x = 0.684 + 0.048 * cos(i * 1.257)
            y = 0.193 + 0.061 * sin(i * 1.257)
            p.disk((x, y, TOP + 0.0048 + 0.009 * j), Z, 0.028, 0.01, GOLD if i % 3 else BRONZE, 9)
    for s in SIDES:
        _beam(p, (-0.519 + 0.193 * s, 0.101, TOP + 0.081), (0.029, 0.392, 0.162), TEA)
    _beam(p, (-0.519, 0.099, TOP + 0.019), (0.394, 0.39, 0.037), WOOD)
    for j in range(6):
        y = -0.057 + 0.061 * j
        z = TOP + 0.166 - 0.01 * j
        _beam(p, (-0.519, y, z - 0.039), (0.363, 0.042, 0.122 - 0.008 * j), CHERRY if j % 2 else DARK)
        for n in range(2):
            _beam(
                p,
                (-0.519, y - 0.012 + 0.021 * n, z + 0.014),
                (0.293, 0.018, 0.107 + 0.022 * cos(7 * j + n)),
                FLAX if n else CARD,
            )
        _beam(p, (-0.658 + j * 0.055, y - 0.018, z + 0.063), (0.051, 0.022, 0.069), FLAGS[j])
        _stud(p, (-0.658 + j * 0.055, y - 0.027, z + 0.078), 0.009, 0.01, GOLD, -Y)
    p.sweep([(-0.73, 0.246, TOP + 0.156), (-0.727, -0.082, TOP + 0.156)], 0.011, TRIM, 8, 1, X)


def _lantern() -> None:
    p = Part("Lamp - harbor wicket and conical hood", "Frame")
    x, y = -0.682, -0.236
    spindle(
        p,
        x,
        y,
        [
            (TOP, 0.079),
            (0.819, 0.103),
            (0.838, 0.105),
            (0.85, 0.071),
            (0.9, 0.049),
            (0.913, 0.09),
            (0.948, 0.089),
        ],
        lambda i, j: TEA if j == 1 else RIM if j in (2, 4) else INDIGO,
        12,
    )
    spindle(p, x, y, [(0.941, 0.047), (0.974, 0.074), (1.095, 0.064), (1.122, 0.039)], AMBER, 12)
    for i in range(6):
        q = V((x + 0.076 * cos(i * tau / 6), y + 0.076 * sin(i * tau / 6), 0.935))
        p.sweep([q, q + Z * 0.182], 0.008, IRON, 6, 1)
    spindle(
        p,
        x,
        y,
        [(1.106, 0.085), (1.117, 0.102), (1.134, 0.099), (1.176, 0.041), (1.193, 0.047)],
        lambda i, j: TRIM if j == 1 else PATINA if j == 2 else BRONZE,
        12,
    )
    hoop(p, (x, y, 1.23), 0.043, 0.009, GOLD, 13)
    pivot("Wick", (x, y, 1.04), "Frame")


def clerk_desk() -> None:
    _base()
    _ledger()
    _stamp()
    _stationery()
    _lantern()
    pivot("Clerk", blender(CLERK), "Frame")
