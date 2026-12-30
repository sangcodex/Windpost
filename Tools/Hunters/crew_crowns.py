"""Day and night silhouettes for three harbor heroes, all on the common hunter rig."""

from __future__ import annotations

from math import cos, pi, sin, tau

import atelier
import crew_shapes as shapes
import insignia
import kit
from atelier import Part, V, X, Y, Z, ellipse
from dress import AQUA, EMBER, GILT, IVORY, PEARL, SILVER, compass
from portrait import GOLD, LIGHT
from tailoring import SHOE, WALNUT, button, palette


def tide_crown(face, rose):
    shapes.wave_hair(face, False, 0)
    _, edge, trim, wrap, shadow, accent, _ = palette("Courier")
    p = Part("Diadem - ivory tide" if not rose else "Night garden - petals and lace", "Head")
    for s in (-1, 1):
        shapes.curl(face, s, True)
        if rose:
            # Fold a pleated, silk-lined bow around a dark rosette.
            base = V((s * 0.183, -0.142, 1.41))
            for j in range(3):
                ray = V((s * (0.069 * j + 0.025), 0.034 * j, 0.161 - 0.064 * j))
                p.sweep(
                    [base, base + ray * 0.29, base + ray * 0.74, base + ray],
                    [(0.009, 0.01), (0.033, 0.013), (0.047, 0.015), (0.002, 0.002)],
                    trim if j != 1 else shapes.WINE,
                    9,
                    3,
                    X,
                )
                p.sweep(
                    [base - Y * 0.015, base + ray * 0.62 - Y * 0.016, base + ray], [0.001, 0.004, 0.0007], LIGHT, 5, 3
                )
            for j in range(2):
                q = base + V((s * 0.019 * j, 0.026 * j, -0.047 * j))
                radius = 0.071 if j == 0 else 0.053
                axis = V((0.5 * s, -1, 0.18)).normalized()
                insignia.rose(p, q, radius, shadow, edge, axis)
                insignia.rose(p, q + axis * 0.012, radius * 0.65, shapes.WINE, shapes.PINK, axis)
            for j in range(8):
                f = j / 7
                p.oval(
                    (s * (0.222 - 0.14 * f), -0.134 - 0.063 * f, 1.409 + 0.068 * f - 0.04 * sin(pi * f)),
                    (0.009, 0.01, 0.01),
                    PEARL,
                    7,
                    4,
                )
        else:
            base = V((s * 0.201, -0.142, 1.326))
            for i in range(3):
                tip = V((s * (0.271 + 0.033 * i), -0.018, 1.551 - 0.077 * i))
                middle = V((s * (0.243 + 0.027 * i), -0.109, 1.408 - 0.027 * i))
                wing = p.sweep(
                    [base, middle, tip],
                    [(0.015, 0.012), (0.036, 0.022), (0.001, 0.001)],
                    (shapes.MOON, edge, shapes.SILK)[i],
                    10,
                    5,
                    X,
                )
                p.sweep([r[3] for r in wing], 0.0035, GOLD, 5, 1)
            rim = V((s * 0.217, -0.169, 1.33))
            shapes.rimmed(p, rim, 0.042, AQUA)
            for j in range(4):
                p.oval(rim - Z * (0.043 + j * 0.022), (0.011, 0.012, 0.012), PEARL, 9, 5)
            p.oval(rim - Z * 0.145, (0.018, 0.016, 0.034), shapes.JADE, 10, 6)
    for k in range(2):
        path = []
        for j in range(31):
            angle = (j - 15) * 0.089
            path.append(
                (
                    0.249 * sin(angle),
                    -0.238 * cos(angle),
                    1.398 + 0.065 * abs(sin(angle)) - 0.012 * cos(angle * 4) + 0.021 * k,
                )
            )
        p.sweep(path, 0.005 if k else 0.009, GOLD if k else trim, 8, 1, Y)
    shapes.rimmed(p, (0, -0.238, 1.39), 0.044, EMBER if rose else AQUA, metal=GOLD if rose else shapes.MOON)
    # Wind catches the hand-tucked mantle well behind the boots.
    cape = Part("Spindrift - petal mantle" if rose else "Spindrift - pairs of waves", "Bag")
    for s in (-1, 1):
        rings = []
        for j in range(16):
            u = j / 15
            points = []
            for i in range(24):
                a = i * tau / 24
                t = (cos(a) + 1) * 0.5
                x = s * (0.012 + 0.022 * u + (0.151 + 0.082 * u) * t)
                y = 0.17 + 0.035 * u + 0.091 * u * u - 0.048 * t**2 + 0.011 * sin(a) + 0.029 * u * sin(4 * pi * t + u)
                lobe = (
                    (0.16 * sin(t * pi) + 0.067 * cos(t * 4 * pi)) if rose else (0.19 * sin(t * 1.28 * pi) + 0.045 * t)
                )
                z = 0.944 - 0.041 * t - u * (0.325 + lobe)
                points.append(V((x, y, z)))
            rings.append(points[::-1] if s > 0 else points)
        cape.skin(rings, lambda i, j: GOLD if j == 13 else trim if j == 14 else edge if j == 12 else wrap)
        cape.rim(rings[-1], 0.0039, GOLD)
        for k in (0, 12):
            cape.sweep([r[k] for r in rings], 0.0046, LIGHT, 6, 1)
    plate = V((0, 0.183, 0.822))
    cape.oval(plate, (0.086, 0.025, 0.089), trim, 16, 8)
    if rose:
        insignia.rose(cape, plate + 0.032 * Y, 0.077, shapes.WINE, shapes.PINK, Y)
        insignia.rose(cape, plate + 0.049 * Y, 0.048, shadow, edge, Y)
    else:
        shapes.rimmed(cape, plate + 0.028 * Y, 0.062, AQUA, True, shapes.MOON)
    badge = Part("Spindrift - gorget", "Spine")
    for s in (-1, 1):
        badge.sweep(
            [(s * 0.012, -0.149, 0.885), (s * 0.062, -0.151, 0.903), (s * 0.14, -0.126, 0.96)],
            [(0.014, 0.009), (0.025, 0.011), (0.005, 0.005)],
            GOLD if rose else shapes.SILK,
            8,
            3,
            Z,
        )
    if rose:
        insignia.rose(badge, (0, -0.172, 0.905), 0.061, shadow, edge)
        insignia.rose(badge, (0, -0.186, 0.905), 0.037, edge, shapes.PINK)
    else:
        shapes.rimmed(badge, (0, -0.168, 0.905), 0.048, AQUA)


def knight(face, fire):
    shapes.wave_hair(face, True, 0.049 if not fire else 0.025)
    _, _, trim, wrap, _, accent, _ = palette("Courier")
    p = Part("Gloaming - orbital helm" if fire else "Oath - bay laurel", "Head")
    metal = shapes.BRONZE if fire else GOLD
    jewel = EMBER if fire else AQUA
    for side in (-1, 1):
        # The ornament wraps along the temple, clear of both eye lines.
        points = []
        for j in range(19):
            angle = j * 0.104
            points.append(
                V(
                    (
                        side * 0.257 * sin(angle),
                        -0.238 * cos(angle),
                        1.359 + 0.066 * sin(angle * 0.79) + 0.015 * cos(angle * 4),
                    )
                )
            )
        p.sweep(
            points,
            [(0.015, 0.011) if not fire else (0.039, 0.022)] * len(points),
            shapes.IRON if fire else trim,
            10,
            1,
            Z,
        )
        for k in (-1, 1):
            p.sweep([v + Z * (k * (0.032 if fire else 0.013)) for v in points], 0.005, metal, 6, 1)
        if not fire:
            for j in range(5):
                t = 7 + 2 * j
                start = points[t]
                towards = V((0.029 * side, 0.069, 0.027))
                for d in (-1, 1):
                    end = start + towards + Z * d * 0.064
                    mid = (start + end) * 0.5 + X * side * 0.017
                    p.sweep([start, mid, end], [0.005, (0.021, 0.008), 0.001], metal if d > 0 else LIGHT, 7, 3, Z)
                    p.sweep([start, mid + X * side * 0.007, end], [0.001, 0.002, 0.001], GILT, 5, 2, X)
            button(p, (side * 0.237, -0.043, 1.166), (side, -1, 0), 0.014, metal)
        else:
            start = V((0.218 * side, -0.143, 1.347))
            for j in range(3):
                end = V((side * (0.322 + 0.021 * j), 0.131, 1.672 - j * 0.111))
                line = [
                    start - Z * 0.031 * j,
                    (side * (0.259 + 0.028 * j), -0.062, 1.412 - 0.04 * j),
                    (side * (0.296 + 0.028 * j), 0.051, 1.538 - 0.079 * j),
                    end,
                ]
                crest = p.sweep(
                    line,
                    [(0.032, 0.053), (0.049, 0.06), (0.036, 0.052), (0.001, 0.001)],
                    lambda i, t: metal if i == 1 or t == 7 else shapes.IRON,
                    6,
                    3,
                    X,
                    soft=False,
                )
                p.sweep([r[1] for r in crest], 0.005, EMBER, 5, 1)
            hub = start + V((side * 0.018, -0.023, 0.005))
            shapes.rimmed(p, hub, 0.058, EMBER, False, metal)
            p.sweep(
                [hub, hub - Z * 0.092, hub + V((-0.035 * side, 0.014, -0.149))],
                [(0.044, 0.011), (0.034, 0.013), (0.003, 0.003)],
                shapes.IRON,
                7,
                2,
                X,
            )
    if fire:
        p.sweep(
            [(0, -0.243, 1.35), (0, -0.222, 1.443), (0, -0.131, 1.56), (0, -0.015, 1.649)],
            [(0.024, 0.009), (0.064, 0.024), (0.052, 0.023), (0.002, 0.002)],
            shapes.IRON,
            6,
            3,
            X,
            soft=False,
        )
    shapes.rimmed(p, (0, -0.251, 1.391), 0.048, jewel, False, metal)
    kit.shield()
    badge = Part("Oath - watch medallion", "Spine")
    shapes.rimmed(badge, (0, -0.17, 0.839), 0.055, jewel, False, metal)
    if fire:
        for side in (-1, 1):
            spaulder = Part("Falling star - fault line", "Arm" + ("R" if side > 0 else "L"))
            for j in range(3):
                s = side
                crest = spaulder.sweep(
                    [
                        (0.221 * s, 0.015, 0.913 - 0.033 * j),
                        (0.282 * s, 0.021, 0.965 - 0.043 * j),
                        ((0.319 + 0.024 * j) * s, 0.057, 1.048 - 0.042 * j),
                    ],
                    [(0.037, 0.08), (0.033, 0.052), (0.001, 0.001)],
                    shapes.IRON,
                    7,
                    3,
                    X,
                    soft=False,
                )
                spaulder.sweep([r[3] for r in crest], 0.005, shapes.BRONZE, 6, 1)
        # Retain the same alloy family across helm, shoulders, greaves and scale mail.
        for part in atelier.PARTS:
            if part.name.startswith(("Aegis -", "Vambrace -", "Stocking - bound", "Sleeve -")):
                replacements = {
                    SILVER: shapes.IRON,
                    "Metal_Cobalt_354D63": "Metal_Garnet_54373C",
                    GOLD: shapes.BRONZE,
                    AQUA: EMBER,
                }
                part.slots = {replacements.get(a, a): j for a, j in part.slots.items()}


def stargazer(face):
    shapes.wave_hair(face, False, 0)
    _, edge, trim, wrap, _, accent, _ = palette("Courier")
    p = Part("Astrolabe - circumpolar crown", "Head")
    for s in (-1, 1):
        shapes.curl(face, s, True)
        center = V((s * 0.194, 0.078, 1.48))
        p.oval(center, (0.119, 0.107, 0.116), face.shade, 22, 12)
        for j in range(8):
            angle = j * tau / 8
            radial = X * cos(angle) + Z * sin(angle)
            p.sweep(
                [
                    center - Y * 0.089 + radial * 0.047,
                    center - Y * 0.062 + radial * 0.095,
                    center + radial * 0.118,
                    center + Y * 0.065 + radial * 0.087,
                    center + Y * 0.101 + radial * 0.021,
                ],
                [0.017, 0.041, 0.044, 0.032, 0.009],
                face.hair if j % 3 else face.shade,
                9,
                3,
                radial,
            )
        p.rim(ellipse(center, (0.151, 0.146), 38, X, Z), 0.0051, GOLD, 7)
        p.rim(ellipse(center, (0.172, 0.051), 36, (X + s * 0.45 * Z).normalized(), Y), 0.0038, LIGHT, 6)
        p.oval(center + X * (0.152 * s), (0.018, 0.018, 0.018), AQUA, 10, 6)
        p.oval(center + Z * 0.146, (0.012, 0.012, 0.012), PEARL, 9, 5)
        clasp = V((s * 0.213, -0.149, 1.346))
        shapes.rimmed(p, clasp, 0.044, shapes.VIOLET)
        chain = [clasp + V((s * 0.078 * sin(j * 0.08), -0.03 * sin(j * 0.24), -0.235 * j / 16)) for j in range(17)]
        p.sweep(chain, 0.0031, GOLD, 6, 1)
        for j in (4, 7, 9, 12):
            p.oval(chain[j], (0.011, 0.011, 0.011), PEARL, 8, 5)
        compass(p, chain[-1], 0.047, LIGHT, shapes.VIOLET)
        for j in range(3):
            p.sweep(
                [
                    (s * 0.19, 0.071 + j * 0.01, 1.307),
                    (s * 0.205, 0.133 + 0.021 * j, 1.173),
                    (s * 0.227, 0.177 + 0.016 * j, 1.037),
                    (s * 0.242, 0.174 + 0.025 * j, 0.981),
                    (s * 0.291, 0.166 + 0.014 * j, 1.015),
                ],
                [0.032, 0.038, 0.038, 0.019, 0.001],
                face.hair if j != 1 else face.shade,
                9,
                3,
            )
    front = [
        V((0.245 * sin(a), -0.239 * cos(a), 1.38 + 0.077 * sin(a) ** 2)) for a in [(j - 16) * 0.086 for j in range(33)]
    ]
    p.sweep(front, 0.011, trim, 9, 1)
    p.sweep([v + 0.01 * Z for v in front], 0.004, GOLD, 6, 1)
    middle = V((0, -0.25, 1.422))
    arc = [middle + (0.071 * cos(a) * X + 0.071 * sin(a) * Z) for a in (0.62 + j * 0.194 for j in range(27))]
    p.sweep(arc, [0.001 + 0.017 * sin(j * pi / 26) for j in range(27)], LIGHT, 10, 1, Y)
    compass(p, middle + X * 0.019, 0.052, GOLD, shapes.VIOLET)
    kit.book()
    point = Part("Astrolabe - pearl mantle", "Spine")
    shapes.rimmed(point, (0, -0.159, 0.912), 0.047, shapes.VIOLET)
    for s in (-1, 1):
        for j in range(7):
            t = j / 6
            point.oval(
                (s * (0.046 + 0.102 * t), -0.152 + 0.048 * t * t, 0.906 + 0.031 * t - 0.039 * sin(pi * t)),
                (0.008, 0.008, 0.009),
                PEARL,
                8,
                5,
            )


def silhouette(name):
    wool, edge, trim, wrap, shadow, accent, _ = palette("Courier")
    if name == "Rose":
        atelier.PARTS[:] = [part for part in atelier.PARTS if not part.name.startswith("Edge - star map")]
    for part in atelier.PARTS:
        if part.bone in ("CoatL", "CoatR") and name in ("Rose", "Lyssia", "Evelyn", "Strand"):
            # Each coat half and its embroidery keep the original independent riding hinge.
            new = []
            for x, y, z in part.verts:
                t = max(0, min(1, (0.646 - z) / 0.196))
                if name == "Strand":
                    new.append((x, y, z + t * 0.041))
                    continue
                if name == "Lyssia":
                    l = 0.091 + 0.043 * abs(x) / 0.22
                    spread = 0.114
                elif name == "Rose":
                    l = 0.048 + 0.046 * (0.5 + 0.5 * cos(63 * x))
                    spread = 0.157
                else:
                    l = 0.037 + 0.036 * cos(19 * x)
                    spread = 0.045
                new.append((x * (1 + t * spread), y * (1 + t * spread), z - l * t))
            part.verts = new
    for s, side in ((-1, "L"), (1, "R")):
        plate = Part("Tail - " + name + " " + side, "Coat" + side)
        if name in ("Kael", "Meteor"):
            fire = name == "Meteor"
            metal = shapes.BRONZE if fire else GOLD
            alloy = shapes.IRON if fire else "Metal_Lamellar_43637A"
            for j in range(3):
                base = 0.477 + 0.067 * j
                x = s * (0.103 - 0.014 * j)
                width = 0.092 - 0.008 * j
                rows = plate.loft(
                    [
                        (base, 0.72 * width, 0.014, x, -0.184 + 0.007 * j),
                        (base + 0.011, width, 0.017, x, -0.181 + 0.007 * j),
                        (base + 0.072, width * 0.91, 0.014, x, -0.17 + 0.007 * j),
                        (base + 0.087, width * 0.76, 0.009, x, -0.163 + 0.007 * j),
                    ],
                    alloy,
                    18,
                    power=0.58,
                    warp=lambda p, a: p + 1.8 * p.x * p.x * Y + Z * (0.035 * cos(a) ** 2),
                )
                plate.rim(rows[1], 0.004, metal)
                for t in (-1, 1):
                    k = x + t * width * 0.67
                    button(plate, (k, -0.199 + 0.007 * j + 1.8 * k * k, base + 0.047), (0.97 * k, -1, 0), 0.009)
            ornament = Part("Girdle - lion stud " + side, "Spine")
            ornament.oval((s * 0.13, -0.108, 0.704), (0.039, 0.023, 0.043), alloy, 10, 7, tilt=(0, 0, 0.45 * s))
            compass(ornament, (s * 0.13, -0.131, 0.704), 0.028, metal, EMBER if fire else AQUA)
        elif name == "Strand":
            if s < 0:
                continue
            # A napped leather log pouch tied to a diagonal towline.
            pouch = V((0.091, -0.156, 0.62))
            plate.oval(pouch, (0.068, 0.035, 0.064), SHOE, 16, 10, power=0.43)
            plate.oval(pouch - Y * 0.024 + Z * 0.024, (0.071, 0.018, 0.037), WALNUT, 14, 8, power=0.43)
            button(plate, pouch - Y * 0.047 + Z * 0.009, -Y, 0.015, LIGHT)
            cord = Part("Deckhand - coiled waist rope", "Spine")
            for k in range(2):
                loop = [
                    (0.19 * cos(a), 0.155 * sin(a), 0.686 + 0.058 * cos(a) + k * 0.022 + 0.004 * sin(35 * a))
                    for a in [j * tau / 130 for j in range(130)]
                ]
                cord.rim(loop, 0.009, IVORY, 7)
            on = V((-0.124, -0.123, 0.676))
            cord.rim(ellipse(on, (0.03, 0.043), 22, X, Z), 0.006, GOLD, 7)
            cord.sweep(
                [on - Z * 0.03, on - Z * 0.067 - X * 0.013, on - Z * 0.099 + X * 0.016],
                [0.007, 0.007, 0.004],
                WALNUT,
                7,
                2,
            )
            pauldron = Part("Deckhand - tarred shoulder", "ArmL")
            for j in range(2):
                point = V((-0.215, -0.004, 0.86 + 0.041 * j))
                pauldron.oval(point, (0.086, 0.093, 0.057), WALNUT if j else SHOE, 18, 10)
                pauldron.rim(ellipse(point, (0.086, 0.092)), 0.004, GOLD)
            compass(pauldron, (-0.231, -0.095, 0.892), 0.032, LIGHT, EMBER)
        elif name == "Rose":
            center = V((s * 0.109, -0.175, 0.523))
            insignia.rose(plate, center, 0.036, shadow, shapes.PINK)
            for i in range(5):
                x = s * (0.037 + i * 0.032)
                plate.oval((x, -0.189 + 0.96 * x * x, 0.455 - 0.012 * cos(42 * x)), (0.007, 0.007, 0.007), LIGHT, 8, 4)
        elif name == "Evelyn":
            for j in range(3):
                x = s * (0.13 + 0.027 * j)
                plate.sweep(
                    [
                        (x * 0.71, -0.161 + x * x, 0.652),
                        (x, -0.174 + x * x, 0.544),
                        (x * 1.23, -0.17 + x * x, 0.417 + 0.04 * j),
                    ],
                    [(0.017, 0.011), (0.031, 0.011), (0.001, 0.001)],
                    edge if j != 1 else shapes.MOON,
                    8,
                    3,
                    X,
                )
        elif name == "Lyssia":
            prev = None
            for j in range(6):
                x = s * (0.027 + 0.032 * j)
                z = 0.388 - 0.24 * abs(x)
                point = V((x, -0.198 + 1.23 * x * x, z))
                plate.oval(point, (0.009, 0.009, 0.011), PEARL, 8, 5)
                if prev is not None:
                    plate.sweep([prev, (prev + point) * 0.5 - Z * 0.009, point], 0.0029, GOLD, 6, 2)
                prev = point
