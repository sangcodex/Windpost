"""A shared quay frontage: service counter, dry plinth, high canopy and brass seal."""

from __future__ import annotations

from math import cos, pi, sin

from atelier import Part, V, X, Y, Z, pivot
from carpentry import (
    CEDAR,
    GREY,
    INK,
    PAINT,
    PINE,
    TAR,
    block,
    diamond,
    lamp,
    nail,
    spar,
    wheel,
)
from fitments import BENCH
from instruments import TRADES
from joinery import BRONZE, CHERRY, CORD, CREAM, GOLD, HONEY, IRON, SIDES, TRIM, WOOD
from marks import FLAX, GRAIN, INDIGO, TEA, TEAL, badge, setting
from tradecloth import rail

OCCUPANT = (0.51, 0.55, 0)
LOAD = (-1.045, -0.6, 0.12)
POST = 1.764
LEG = 1.057
EAVE = 2.466
VALANCE = 1.358
RADIUS = 0.352
# Separate dyes, peaks and flounces survive the switch out to the hillside view.
DYES = (
    ("Fabric_RedMurex_B63B4C", "Fabric_Cameo_F98779", 0.169, 3.188),
    ("Fabric_Oven_C45020", "Fabric_Oat_FCB34A", 0.306, 3.063),
    ("Fabric_Meadow_22735B", "Fabric_SweetFlag_94BF53", -0.227, 3.136),
    ("Fabric_Murex_60376D", "Fabric_Heather_AD6CA4", -0.144, 3.216),
    ("Fabric_Auburn_8F4523", "Fabric_Coin_F0B036", 0.042, 3.275),
    ("Fabric_Sound_215780", "Fabric_Shallows_41AFBC", 0.197, 3.137),
)


def _cabinet(p: Part, index: int, far: bool) -> None:
    x, y = 0.54, -0.44
    for s in SIDES:
        for t in SIDES:
            cx, cy = x + 0.764 * s, y + 0.314 * t
            block(p, (cx, cy, 0.369), (0.117, 0.105, 0.738), CEDAR)
            block(p, (cx, cy, 0.079), (0.143, 0.124, 0.097), IRON)
            if not far:
                block(p, (cx, cy, 0.637), (0.157, 0.137, 0.067), HONEY)
        block(p, (x + 0.764 * s, y, 0.45), (0.083, 0.628, 0.448), WOOD)
        block(p, (x, y + 0.314 * s, 0.217), (1.592, 0.074, 0.102), TEA)
    block(p, (x, y, 0.396), (1.46, 0.603, 0.371), TAR)
    block(p, (x, y - 0.312, 0.453), (1.599, 0.071, 0.485), PAINT)
    block(p, (x, y + 0.303, 0.525), (1.591, 0.071, 0.344), TEA)
    block(p, (x, y, 0.695), (1.677, 0.731, 0.066), CEDAR)
    for j in range(3):
        block(p, (x, y + (j - 1) * 0.278, 0.754), (1.766, 0.274, 0.062), PINE if j == 0 else GRAIN)
    block(p, (x, y - 0.404, 0.711), (1.755, 0.024, 0.042), HONEY)
    # An apron shields the merchant's drawers from the salt spray.
    dark, pale, *_ = DYES[index - 1]
    block(p, (x, y - 0.359, 0.458), (1.382, 0.032, 0.385), dark)
    for t in SIDES:
        block(p, (x, y - 0.376, 0.458 + t * 0.15), (1.362, 0.014, 0.023), pale)
    center = V((x, y - 0.374, 0.451))
    diamond(p, center, 0.199, 0.226, 0.044, TEA)
    diamond(p, center - 0.02 * Y, 0.138, 0.163, 0.041, TRIM)
    diamond(p, center - 0.034 * Y, 0.079, 0.098, 0.025, PAINT)
    if far:
        return
    for s in SIDES:
        block(p, (x + s * 0.339, y + 0.348, 0.517), (0.644, 0.067, 0.276), CHERRY)
        block(p, (x + s * 0.339, y + 0.382, 0.517), (0.576, 0.023, 0.213), PINE)
        block(p, (x + s * 0.339, y + 0.385, 0.517), (0.16, 0.042, 0.043), INK)
        nail(p, (x + s * 0.339, y + 0.398, 0.517), 0.032, 0.047, GOLD, Y, 8)
        for j in range(3):
            a = center + X * s * (0.236 + j * 0.176)
            diamond(
                p,
                a - 0.011 * Y,
                0.037 if j % 2 == 0 else 0.075,
                0.069 if j % 2 == 0 else 0.095,
                0.024,
                pale,
            )
            if j == 1:
                diamond(p, a - 0.017 * Y, 0.029, 0.051, 0.029, CREAM)
        for h in (0.214, 0.649):
            nail(p, (x + 0.764 * s, y - 0.359, h), 0.029, 0.021, BRONZE, -Y)
    nail(p, center - 0.038 * Y, 0.031, 0.029, GOLD, -Y)


def _deck(p: Part, far: bool) -> None:
    # The merchant stands on the street. Only the freight needs to be lifted above the wash.
    for s in SIDES:
        block(p, (-1.045, -0.6 + s * 0.44, 0.043), (1.143, 0.132, 0.086), CEDAR)
    if far:
        block(p, (-1.045, -0.6, 0.094), (1.169, 1.115, 0.052), CHERRY)
        return
    for j in range(5):
        x = -1.045 + (j - 2) * 0.235
        block(p, (x, -0.6, 0.094), (0.229, 1.115, 0.052), HONEY if j % 2 else PINE)
    for t in SIDES:
        y = -0.6 + t * 0.493
        for s in SIDES:
            nail(p, (-1.045 + s * 0.465, y, 0.113), 0.016, 0.007, BRONZE, Z, 6)


def _frame(p: Part, far: bool) -> None:
    for s in SIDES:
        x = s * POST
        for t in SIDES:
            y = t * LEG
            block(p, (x, y, 1.244), (0.131, 0.136, 2.466), CEDAR)
            block(p, (x, y, 0.114), (0.241, 0.219, 0.228), GREY)
            block(p, (x, y, 0.259), (0.196, 0.188, 0.081), INK)
            block(p, (x, y, 2.337), (0.191, 0.179, 0.162), PAINT)
            if not far:
                for z in (0.352, 2.24):
                    block(p, (x, y, z), (0.159, 0.161, 0.074), HONEY)
                    block(p, (x, y, z + 0.043), (0.167, 0.163, 0.024), GOLD)
                    nail(p, (x, y + 0.078 * t, z), 0.023, 0.021, BRONZE, t * Y)
                for j in range(3):
                    block(p, (x + s * 0.061, y + 0.027 * (j - 1), 1.103), (0.014, 0.018, 1.407), WOOD)
                if t < 0:
                    spar(p, (x, y, 1.989), (x - s * 0.407, y, 2.334), 0.074, 0.089, CHERRY)
                spar(p, (x, y, 2.02), (x, y - 0.408 * t, 2.364), 0.074, 0.093, CHERRY, X)
        block(p, (x, 0, 2.403), (0.121, 2.791, 0.125), WOOD)
    for s in SIDES:
        block(p, (0, LEG * s, 2.383), (3.667, 0.123, 0.139), WOOD)
        if not far:
            block(p, (0, LEG * s, 2.342), (3.703, 0.138, 0.028), HONEY)
            for j in range(11):
                nail(p, ((j - 5) * 0.349, LEG * s + s * 0.057, 2.387), 0.023, 0.018, TRIM, s * Y, 6)
    if not far:
        for s in SIDES:
            for j in range(4):
                wheel(p, (s * POST, -LEG, 0.468 + 0.037 * j), 0.096, Z, 0.038, CORD, 8)
            for z in (0.652, 1.517):
                nail(p, (s * POST, -LEG - 0.062, z), 0.027, 0.018, TRIM, -Y)
    lamp(p, (POST, -1.281, 1.846), far, 0.781)
    pivot("Wick", (POST, -1.281, 1.846), "Frame")


def _seal(p: Part, index: int, far: bool) -> None:
    c = V((-0.992, -1.191, 1.937))
    for s in SIDES:
        block(p, (c.x + 0.186 * s, -1.121, 2.263), (0.041, 0.056, 0.307), BRONZE)
        block(p, (c.x + 0.186 * s, -1.151, 2.179), (0.051, 0.087, 0.055), GOLD)
    if far:
        wheel(p, c, RADIUS, Y, 0.064, BRONZE, 12)
        wheel(p, c - 0.031 * Y, RADIUS * 0.918, Y, 0.019, INDIGO, 12)
    else:
        setting(p, c, RADIUS, simple=True)
        wheel(p, c + 0.024 * Y, RADIUS * 0.811, Y, 0.022, PAINT, 12)
        diamond(p, c + 0.032 * Y, 0.115, 0.201, 0.026, TRIM)
    badge("Frame", c - 0.112 * RADIUS * Y, RADIUS, index, far=far)
    pivot("Seal", c, "Frame")


def _cap(p: Part, index: int, far: bool) -> None:
    _, _, crest, h = DYES[index - 1]
    # The bar ends carry the front and rear hems, the ridge rests on forked trestles.
    wheel(p, (0, crest, h - 0.097), 0.057, X, 3.857, CHERRY, 8)
    for t in SIDES:
        y = t * VALANCE
        wheel(p, (0, y, EAVE - 0.063), 0.048, X, 3.862, HONEY, 8)
    for s in SIDES:
        x = s * POST
        block(p, (x, crest, (h + 2.364) / 2), (0.117, 0.12, h - 2.326), CHERRY)
        for t in SIDES:
            y = t * VALANCE
            spar(p, (x, crest, h - 0.137), (x, y, EAVE - 0.129), 0.078, 0.069, WOOD, X)
        wheel(p, (x, crest, h + 0.022), 0.062, Z, 0.167, GOLD, 7)
        p.oval((x, crest, h + 0.111), (0.071, 0.071, 0.077), TEAL, 8, 4)
        if not far:
            block(p, (x, crest, 2.544), (0.153, 0.166, 0.064), INK)
            for y in (crest, -VALANCE, VALANCE):
                nail(
                    p,
                    (s * 1.913, y, h - 0.097 if y == crest else EAVE - 0.063),
                    0.057,
                    0.031,
                    TRIM,
                    s * X,
                    8,
                )


def _canvas(p: Part, index: int, far: bool) -> None:
    dark, pale, crest, h = DYES[index - 1]
    count = (11, 9, 11, 13, 9, 11)[index - 1]
    pitch = 3.829 / count

    def roof_height(x, y):
        f = (y - crest) / (VALANCE - crest) if y > crest else (crest - y) / (crest + VALANCE)
        return h * (1 - f) + f * EAVE - 0.087 * sin(f * pi) - 0.043 * cos(x * 0.82) ** 2 + 0.022

    # Each gore is closed along both seams. The cross section follows +Y under the ridge.
    steps = 1 if far else 3
    ys = [-VALANCE + (crest + VALANCE) * k / steps for k in range(steps)]
    ys.extend(crest + (VALANCE - crest) * k / steps for k in range(steps + 1))
    for i in range(count):
        x0 = (i - 0.5 * count) * pitch
        x1 = x0 + pitch
        light = FLAX if index in (1, 3, 4, 6) else CREAM
        tone = dark if i % 2 == 0 else light if i % 4 == 1 else pale
        if index == 4 and i % 4 == 1:
            tone = "Fabric_Lilac_E3B1C6"
        rows = []
        for y in ys:
            a = roof_height(x0, y)
            b = roof_height(x1, y)
            rows.append([(x0, y, a + 0.014), (x1, y, b + 0.014), (x1, y, b - 0.014), (x0, y, a - 0.014)])
        p.skin(rows, tone, soft=False)
        if not far:
            edge = [(x0, y, roof_height(x0, y) + 0.011) for y in ys]
            p.sweep(edge, 0.012, pale if i % 2 else dark, 4, 1, X, soft=False)
        for t in SIDES:
            hem = VALANCE * t
            x = (x0 + x1) * 0.5
            depth = (0.184, 0.175, 0.223, 0.219, 0.186, 0.195)[index - 1]
            z = roof_height(x, hem)
            width = 0.498 * pitch
            profile = (0.188, 0.756, 0.969, 0.995) if index % 3 else (0.066, 0.583, 0.918, 0.995)
            if index in (2, 5):
                profile = (0.761, 0.948, 1, 1)
            # Bow each flounce away from the trade sign and through the eave pole.
            rows = []
            for k in (0, 2, 3) if far else (0, 1, 2, 3):
                half = width * profile[k]
                height = z - (depth + 0.041 * (i % 2 == 0)) * (1, 0.849, 0.617, 0)[k]
                y = hem + t * (0.044, 0.037, 0.028, 0)[k]
                rows.append(
                    [
                        (x - half, y - 0.014, height),
                        (x + half, y - 0.014, height),
                        (x + half, y + 0.014, height),
                        (x - half, y + 0.014, height),
                    ]
                )
            p.skin(
                rows, (lambda a, b, tone=tone: tone if b else pale if tone == dark else dark), soft=False
            )
            if not far and t < 0 and i % 2 == 0:
                diamond(p, (x, hem - 0.029, z - 0.093), 0.033, 0.057, 0.023, CREAM)
    if not far:
        for s in SIDES:
            x = 1.907 * s
            p.sweep([(x, y, roof_height(x, y)) for y in ys], 0.024, dark, 6, 1, X)


def _shelter(p: Part, index: int, far: bool) -> None:
    # A lee cloth lives on the cargo side, keeping both shop entrances clear.
    dark, pale, *_ = DYES[index - 1]
    z0 = (1.184, 0.895, 0.713, 0.65, 1.027, 0.876)[index - 1]
    wheel(p, (-POST, 0, 2.382), 0.056, Y, 2.027, CHERRY, 7)
    for i in range(5):
        y0 = -0.976 + i * 0.391
        y1 = y0 + 0.389
        x = -POST
        z = z0 + 0.148 * sin(i * 1.194 + index * 0.885)
        rows = []
        for k in (0, 2, 4) if far else range(5):
            dx = (0.038, 0.056, 0.063, 0.057, 0)[k]
            height = (z, z + 0.091, z + 0.126, z + 0.367, 2.385)[k]
            rows.append(
                [
                    (x - dx - 0.014, y0, height),
                    (x - dx + 0.014, y0, height),
                    (x - dx + 0.014, y1, height),
                    (x - dx - 0.014, y1, height),
                ]
            )
        p.skin(
            rows,
            lambda a, b, i=i: pale if i % 2 == 0 and b else dark if i % 2 == 0 else (FLAX if b else pale),
            soft=False,
        )
    if not far:
        for i in range(4):
            y = -0.955 + 0.629 * i
            wheel(p, (-POST, y, 2.344), 0.048, X, 0.183, CORD, 6)


def stall(index: int, far: bool) -> None:
    pivot("Owner", OCCUPANT, "Frame")
    pivot("Call", ((0.823, 0.739, 0.695, 0.809, 0.823, 1.211)[index - 1], 0.423, 0), "Frame")
    pivot("Cargo", LOAD, "Frame")
    pivot("Top", (0.54, -0.44, BENCH), "Frame")
    pivot("Canopy", (0, 0, 2.327), "Frame")
    _frame(Part("Weathered timber and corner lantern", "Frame"), far)
    _deck(Part("Alder runners for the cage", "Frame"), far)
    _cabinet(Part("Cash drawer and salt apron", "Frame"), index, far)
    _seal(Part("Berth seal and straps", "Frame"), index, far)
    p = Part("Ridge bars and tie cords", "Canopy")
    _cap(p, index, far)
    _canvas(Part("Pieced lateen cloth and flounces", "Canopy"), index, far)
    _shelter(Part("Lee side windbreak", "Canopy"), index, far)
    rail(index, far)
    TRADES[index - 1](far)
