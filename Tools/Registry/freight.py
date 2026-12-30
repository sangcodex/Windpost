"""Cargo carriers with a common clearance envelope. The frame survives unloading."""

from __future__ import annotations

from atelier import Part, V, X, Y, Z, ellipse, pivot
from joinery import BRONZE, CHERRY, CORD, GOLD, HONEY, IRON, SIDES, TRIM, WOOD, plank, strut
from marks import FLAGS, INDIGO, TEA, badge, setting
from wharf import _beam, _stud

DECK = 0.108
HEMP = "Fabric_Lashing_DDA365"
LAMINATE = "Wood_Wicker_BC7045"


def _trade(p: Part, number: int, y: float, z: float, far: bool) -> None:
    c = V((0, y, z))
    pivot("Seal", c, "Frame")
    if far:
        _stud(p, c + 0.009 * Y, 0.108, 0.047, GOLD, -Y, 10)
        _stud(p, c - 0.035 * Y, 0.079, 0.017, FLAGS[number - 1], -Y, 10)
    else:
        setting(p, c, 0.112, simple=True)
        badge("Frame", c - 0.011 * Y, 0.111, number, far=True)
        for s in SIDES:
            _stud(p, c + X * s * 0.147 + Y * 0.011, 0.013, 0.027, TRIM, -Y)


def _basket(far: bool) -> None:
    p = Part("Frame - crabber's round basket", "Frame")
    sides = 12 if far else 28
    p.loft([(0, 0.396, 0.309), (0.024, 0.413, 0.329), (DECK, 0.444, 0.35)], WOOD, sides, power=0.668)
    profile = [
        (0.047, 0.413, 0.321),
        (0.103, 0.466, 0.376),
        (0.324, 0.509, 0.409),
        (0.389, 0.501, 0.404),
        (0.408, 0.493, 0.393),
        (0.406, 0.461, 0.366),
        (DECK, 0.407, 0.322),
    ]
    p.loft(
        profile, lambda i, j: (LAMINATE, CHERRY, TEA, FLAGS[0], HEMP, WOOD)[j], sides, power=0.69, cap=False
    )
    if not far:
        for i in range(6):
            a = i / 5
            ring = ellipse(
                (0, 0, 0.111 + a * 0.208), (0.469 + 0.044 * a, 0.379 + 0.036 * a), 32, X, Y, power=0.69
            )
            p.rim(ring, 0.013, HEMP if i == 5 else HONEY, 4)
        for i in range(16):
            points = [ellipse((0, 0, h), (w, d), 16, X, Y, power=0.69)[i] for h, w, d in profile[:5]]
            p.sweep(points, [0.012, 0.017, 0.019, 0.019, 0.012], CHERRY if i % 3 else BRONZE, 6, 1)
    for s in SIDES:
        handle = [
            (s * x, y, z)
            for x, y, z in (
                (0.49, -0.149, 0.336),
                (0.511, -0.157, 0.432),
                (0.529, -0.109, 0.501),
                (0.531, 0.107, 0.501),
                (0.511, 0.151, 0.44),
                (0.49, 0.143, 0.348),
            )
        ]
        p.sweep(handle, 0.023, HEMP, 5 if far else 7, 1 if far else 2, Z)
        if not far:
            p.sweep([(s * 0.531, -0.072, 0.51), (s * 0.531, 0.072, 0.51)], 0.027, TEA, 8, 1, X)
    _beam(p, (0, -0.413, 0.258), (0.341, 0.038, 0.164), INDIGO)
    _trade(p, 1, -0.436, 0.259, far)


def _basket_box(number: int, far: bool) -> None:
    p = Part("Frame - tagged returnable crate", "Frame")
    color = FLAGS[number - 1]
    for s in SIDES:
        _beam(p, (s * 0.361, 0, 0.03), (0.137, 0.723, 0.06), TEA)
        if not far:
            for t in SIDES:
                _beam(p, (s * 0.361, t * 0.299, 0.032), (0.144, 0.045, 0.055), IRON)
    if far:
        _beam(p, (0, 0, 0.084), (0.988, 0.769, 0.048), WOOD)
    else:
        for i in range(5):
            _beam(p, (0, (i - 2) * 0.156, 0.084), (0.989, 0.152, 0.048), WOOD if i % 2 else CHERRY)
    for s in SIDES:
        for t in SIDES:
            x, y = s * 0.475, t * 0.354
            _beam(p, (x, y, 0.222), (0.071, 0.079, 0.301), CHERRY)
            if not far:
                _beam(p, (x, y, 0.336), (0.074, 0.085, 0.035), TRIM)
                _beam(p, (x, y, 0.361), (0.072, 0.081, 0.02), TEA)
    for i, h in enumerate((0.137, 0.245, 0.324)):
        tone = (TEA if number == 5 else CHERRY, HONEY if number in (2, 4) else WOOD, color)[i]
        for s in SIDES:
            r = 0.098 if i < 2 else 0.046
            if far:
                _beam(p, (0, s * 0.39, h), (1.044, 0.053, r), tone)
                _beam(p, (s * 0.501, 0, h), (0.063, 0.754, r), tone)
            else:
                plank(p, (0, s * 0.39, h), (1.044, 0.053, r), tone, 0.007)
                plank(p, (s * 0.501, 0, h), (0.063, 0.754, r), tone, 0.007)
                for j in SIDES:
                    _stud(p, (j * 0.41, s * 0.414, h), 0.013, 0.011, TRIM if i == 2 else IRON, s * Y, 6)
                    _stud(p, (s * 0.528, j * 0.302, h), 0.011, 0.012, TRIM if i == 2 else IRON, s * X, 6)
    if not far:
        for s in SIDES:
            for t in SIDES:
                x = 0.303 * s
                _beam(p, (x, t * 0.419, 0.213), (0.047, 0.009, 0.258), BRONZE)
                for v in (0, 1):
                    _stud(p, (x, t * 0.424, 0.127 + 0.166 * v), 0.009, 0.009, TRIM, t * Y, 6)
            p.sweep(
                [
                    (s * 0.51, -0.122, 0.265),
                    (s * 0.547, -0.127, 0.232),
                    (s * 0.552, 0, 0.183),
                    (s * 0.547, 0.127, 0.232),
                    (s * 0.51, 0.122, 0.265),
                ],
                0.016,
                CORD,
                6,
                2,
                X,
            )
            for t in SIDES:
                _stud(p, (s * 0.518, t * 0.122, 0.271), 0.028, 0.022, GOLD, s * X, 7)
    # Also readable from the back of the shipment, where only the tally studs are visible.
    _beam(p, (0, -0.42, 0.221), (0.345, 0.021, 0.171), INDIGO)
    _trade(p, number, -0.434, 0.221, far)
    if not far:
        for j in range(number):
            _stud(p, ((j - (number - 1) / 2) * 0.047, 0.412, 0.241), 0.017, 0.018, GOLD, Y, 6)


def _rack(number: int, far: bool) -> None:
    p = Part("Frame - harness crosspiece", "Frame")
    y = 0.127 if number == 5 else 0.196
    h = 1.079 if number == 5 else 1.008
    w = 0.098 if number == 5 else 0.064
    for s in SIDES:
        x = 0.416 * s
        _beam(p, (x, y, (DECK + h) * 0.5), (w, w, h - DECK + 0.02), CHERRY)
        strut(p, (x, y, 0.621), (x, y - 0.274, 0.112), w * 0.706, w * 0.724, TEA, X)
        _beam(p, (x, y, h - 0.175), (w + 0.009, w + 0.014, 0.068), FLAGS[number - 1])
        if not far:
            _beam(p, (x, y, h - 0.154), (w + 0.012, w + 0.017, 0.014), GOLD)
            for t in SIDES:
                _stud(p, (x, y + w * 0.49 * t, h - 0.19), 0.015, 0.014, TRIM, t * Y)
            for j in range(3):
                h1 = h - 0.119 + 0.02 * j
                _beam(p, (x, y, h1), (w + 0.016, w + 0.016, 0.017), CORD if j % 2 else HEMP)
        if number == 5:
            strut(p, (x, y, h - 0.277), (s * 0.191, y, h - 0.02), 0.062, 0.063, WOOD, Y)
    if far:
        _beam(p, (0, y, h), (1.038, w + 0.023, w + 0.013), TEA)
    else:
        plank(p, (0, y, h), (1.038, w + 0.023, w + 0.013), TEA, 0.015)
        for s in SIDES:
            _stud(p, (s * 0.417, y - w * 0.494 - 0.01, h), 0.026, 0.024, GOLD, -Y)
            _beam(p, (s * 0.476, y, h), (0.027, w + 0.032, w + 0.02), BRONZE)


def freight(number: int, far: bool = False) -> None:
    from market import loaves, remedies, shells
    from stores import catch, fleece, toll

    if number == 1:
        _basket(far)
    else:
        _basket_box(number, far)
    if number in (3, 5):
        _rack(number, far)
    pivot("Load", (0, 0, DECK), "Frame")
    (shells, loaves, remedies, fleece, toll, catch)[number - 1](far)
