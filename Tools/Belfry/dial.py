"""The gatehouse astronomical clock and separate tide gauge."""
from __future__ import annotations

from math import cos, pi, radians, sin, tau

from atelier import Part, X, Y, Z, ellipse, pivot
from joinery import BRONZE, GOLD, IRON, PATINA, SIDES, TEAL, TRIM, hoop, strut, stud
from regalia import INK, OCHRE, RED, SEAFOAM, WHITE, bird
from stone import FLAX, GLINT, dart

ORIGIN = 1.37 * Z
LOW = .855 * Z
NIGHT = "Paint_Evening_173254"


def _radial(angle):
    return X * sin(angle) + Z * cos(angle)


def _chapter_ring():
    p = Part("Cast concentric flanges and sixty-minute chapter ring", "Frame")
    sections = (
        (.189, 1.153, IRON), (.142, 1.272, IRON), (.118, 1.37, BRONZE),
        (.012, 1.37, OCHRE), (-.033, 1.314, GOLD), (-.047, 1.264, BRONZE),
        (-.069, 1.227, PATINA), (-.07, 1.178, INK), (-.066, .972, GOLD),
        (-.048, .896, NIGHT), (-.045, .856, NIGHT),
    )
    p.skin([ellipse(ORIGIN + y * Y, (r, r), 72, X, Z) for y, r, _ in sections],
           lambda i, j: sections[j][2], soft=False)
    for y, r, thick, mat in ((-.063, 1.254, .026, GOLD), (-.066, 1.204, .016, TRIM),
                             (-.067, .964, .013, TRIM), (-.059, .902, .012, BRONZE)):
        hoop(p, ORIGIN + y * Y, r, thick, mat, 60)
    for j in range(60):
        a = tau * j / 60
        d = _radial(a)
        c = ORIGIN - .077 * Y
        if j % 5:
            strut(p, c + 1.093 * d, c + 1.156 * d, .019, .027, WHITE, Y)
            continue
        mat = GLINT if j % 15 == 0 else GOLD
        count = .085 if j % 15 == 0 else .061
        p.sweep([c + .976 * d, c + 1.106 * d, c + 1.177 * d],
                [(.005, .009), (count, .024), (.009, .008)], mat, 4, 1, Y.cross(d), soft=False)
        stud(p, c + 1.091 * d - .02 * Y, .028, BRONZE)
        p.disk(ORIGIN + 1.296 * d - .047 * Y, Y, .043, .046, TRIM, 9)
        stud(p, ORIGIN + 1.296 * d - .078 * Y, .024, BRONZE)
        stud(p, ORIGIN + 1.025 * d + .19 * Y, .055, GOLD, Y)


def _daylight():
    p = Part("Dawn over the seven beacons", "Frame")
    c = ORIGIN - .054 * Y + .433 * Z
    for i in range(13):
        d = _radial(pi * (i / 12 - .5))
        length = .284 if i % 2 else .354
        p.sweep([c + d * .171, c + d * .213, c + d * length],
                [(.009, .008), (.042, .011), (.005, .005)], GOLD, 4, 1, Y.cross(d), soft=False)
    p.disk(c - .004 * Y, Y, .203, .028, OCHRE, 32)
    p.disk(c - .018 * Y, Y, .179, .019, FLAX, 32)
    for s in SIDES:
        bird(p, c + .491 * s * X - .004 * Y - .032 * Z, .303, s)
        bird(p, c + .683 * s * X - .004 * Y - .235 * Z, .167, -s, SEAFOAM)
        for j in range(4):
            path = [(.33 + .047 * i, .011 * sin(i * .94 + .614 * j)) for i in range(11 - j)]
            p.sweep([(s * x, -.055, 1.259 - .092 * j + z) for x, z in path],
                    .011 if j % 2 else .016, SEAFOAM if j == 0 else TEAL, 5, 1, Y)
        dart(p, (s * .743, 1.352), .113, .097, GOLD, -.059)
    for j in range(-3, 4):
        pos = ORIGIN + .82 * _radial(.197 * j)
        p.disk(pos - .059 * Y, Y, .049 if not j else .033, .041, GOLD, 9)
        stud(p, pos - .084 * Y, .028 if not j else .019, GLINT if not j else TRIM)


def _tide():
    bezel = Part("Ebb and flood sector", "Frame")
    bezel.disk(LOW - .052 * Y, Y, .36, .031, OCHRE, 32)
    bezel.disk(LOW - .067 * Y, Y, .333, .024, INK, 32)
    hoop(bezel, LOW - .077 * Y, .343, .014, GOLD, 36)
    for j in range(-5, 6):
        d = _radial(radians(j * 22))
        a = LOW - .084 * Y + d * .297
        hue = GLINT if j < 0 else FLAX if j > 0 else WHITE
        strut(bezel, a, a - d * (.067 if j % 5 else .093), .019, .025, hue, Y)
    for s in SIDES:
        z = .744 + s * .035
        for j in range(2 if s > 0 else 1):
            path = [(.144 * s + .109 * (i / 6 - .5), -.088, z + .009 * sin(i) - .033 * j)
                    for i in range(7)]
            bezel.sweep(path, .01, SEAFOAM if s < 0 else GOLD, 5, 1, Y)
    c = LOW - .117 * Y
    pivot("Tide", c, "Frame")
    arm = Part("Vermilion tide hand", "Tide")
    arm.sweep([c - .093 * Z, c + .073 * Z, c + .266 * Z], [(.036, .011), (.034, .017), (.006, .011)],
              RED, 6, 1, X)
    arm.disk(c, Y, .053, .039, GOLD, 12)


def _hands():
    # Separate planes let the indicators pass one another without interpenetration.
    plate = Part("Centre jewel", "Frame")
    plate.disk(ORIGIN - .072 * Y, Y, .163, .065, BRONZE, 24)
    plate.disk(ORIGIN - .155 * Y, Y, .054, .192, GOLD, 16)
    plate.disk(ORIGIN - .242 * Y, Y, .114, .041, TEAL, 16)
    stud(plate, ORIGIN - .268 * Y, .063, GLINT)
    c = ORIGIN - .164 * Y
    pivot("Hour", c, "Frame")
    hour = Part("Gilt spade hand", "Hour")
    hour.sweep([c - .202 * Z, c, c + .418 * Z, c + .586 * Z, c + .759 * Z],
               [(.033, .016), (.079, .017), (.042, .018), (.112, .019), (.007, .007)],
               GOLD, 6, 1, X, soft=False)
    dart(hour, (0, 1.956), .089, .157, OCHRE, -.18, .018)
    c = ORIGIN - .211 * Y
    pivot("Minute", c, "Frame")
    minute = Part("Ivory minute hand and counterpoise", "Minute")
    minute.sweep([c - .309 * Z, c, c + .736 * Z, c + 1.036 * Z],
                 [(.028, .011), (.039, .012), (.031, .014), (.004, .009)], WHITE, 6, 1, X)
    hoop(minute, c - .228 * Z, .067, .017, TRIM, 16)
    dart(minute, (0, 2.212), .089, .211, WHITE, -.21, .034)


def tide_clock():
    _chapter_ring()
    _daylight()
    _tide()
    _hands()
