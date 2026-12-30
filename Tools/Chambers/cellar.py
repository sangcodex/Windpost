"""A cellar rack with oak staves, a travelling firkin and a two-person serving tray."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from finish import ASH, BONE, JET, OAK, RED, RIVER, SALT, SURF, chip, spray
from joinery import (
    BRONZE, CHERRY, CORD, DARK, GOLD, IRON, LEATHER, PATINA, SEA, SIDES, STEEL,
    TEAL, TRIM, WOOD, hoop, plank, rose, seven, spindle, strut, stud,
)
from stone import dart

APPLE = "Paint_Orchard_A8B865"
PEAR = "Fruit_Pear_E9A33E"
LOAM = "Ceramic_Stoneware_E3BE82"


def _cask(p, c, r, metal, axis=-Y):
    tangent = axis.cross(X)
    def section(h, ratio):
        return ellipse(c + h * r * axis, (r * ratio, r * ratio), 16, X, tangent)
    rows = [section(h, width) for h, width in ((-1, .879), (-.576, .961), (0, 1),
                                                 (.576, .961), (1, .879))]
    p.skin(rows, lambda i, j: (OAK, WOOD, CHERRY, ASH, OAK, CHERRY)[i % 6], soft=False)
    for i in range(16):
        p.sweep([row[i] for row in rows], .004, DARK, 4, 1, X)
    for j, (h, w) in enumerate(((-.898, .921), (-.379, .993), (.298, 1.006), (.89, .923))):
        p.skin([section(h + shift, w + v) for shift, v in ((-.073, -.044), (-.064, .008),
                                                             (.064, .008), (.073, -.044))],
               BRONZE if j in (0, 3) else metal, cap=False, soft=False)
        if j in (1, 2):
            for k in range(8):
                a = tau * (k + .25) / 8
                d = X * cos(a) + tangent * sin(a)
                stud(p, c + h * r * axis + d * w * r, r * .042, GOLD, d)
    for s in SIDES:
        top = c + s * r * axis
        hoop(p, top, r * .816, .049 * r, OAK, 16, X, tangent)
        p.disk(top, axis, r * .77, .037 * r, ASH, 16)
        for j in range(-2, 2):
            dx = .297 * (j + .5)
            offset = top + dx * r * X + s * .021 * r * axis
            span = (.536 - dx * dx) ** .5 * r
            p.sweep([offset - tangent * span, offset + tangent * span], .003, OAK, 4, 1, X)
        stud(p, top + s * .021 * r * axis, .08 * r, LEATHER, axis)


def _tap(p, c):
    p.disk(c, Y, .069, .064, PATINA)
    p.sweep([c - .01 * Y, c - .113 * Y, c - .189 * Y, c - .204 * Y - .046 * Z],
            [.047, .039, .031, .027], GOLD, 11, 2, X)
    p.disk(c - .171 * Y, Z, .054, .12, BRONZE)
    p.disk(c - .203 * Y - .039 * Z, Z, .037, .026, BRONZE, 11)
    p.disk(c - .203 * Y - .053 * Z, Z, .017, .006, JET, 9)
    pivot("Spout", c - .203 * Y - .055 * Z, "Frame")
    pivot("Tap", c - .171 * Y + .058 * Z, "Frame")
    key = Part("Slotted brass stopcock", "Tap")
    hub = c - .171 * Y + .1 * Z
    key.disk(hub - .023 * Z, Z, .025, .081, GOLD)
    key.sweep([hub - .098 * X, hub + .098 * X], .019, BRONZE, 10, 1, Y)
    for s in SIDES:
        key.oval(hub + .093 * s * X, (.04, .027, .027), TEAL, 9, 5)
    stud(key, hub + .018 * Z, .026, TRIM, Z)


def _fruit(p, c):
    for j in range(3):
        x, y, z = c + V((.112 * j, .045 * sin(4 * j), 0))
        p.oval((x, y, z), (.073, .07, .076), PEAR if j else RED, 8, 5)
        p.sweep([(x, y, z + .044), (x + .007, y, z + .104)], .007, DARK, 5, 1)
        p.sweep([(x, y, z + .078), (x + .038, y, z + .111), (x + .091, y, z + .115)],
                [(.01, .006), (.029, .007), (.002, .002)], APPLE, 5, 1, Y)


def _pitcher(p, c, size, mat):
    x, y, z = c
    spindle(p, x, y, [(z + size * h, r * size) for h, r in (
        (0, .286), (.106, .319), (.271, .405), (.537, .377), (.735, .217),
        (.803, .159), (.894, .154), (.925, .198), (.99, .206), (1, .149), (.891, .121))], mat, 11)
    for h, r in ((.138, .345), (.449, .389), (.517, .381), (.955, .192)):
        hoop(p, c + Z * (size * h), r * size, .019 * size, BONE, 11, X, Y)
    p.sweep([c + size * (X * a + Z * b) for a, b in
             ((.13, .811), (.414, .829), (.527, .681), (.489, .44), (.351, .357))],
            size * .057, mat, 6, 2, Y)


def _firkin():
    pivot("Keg", (.46, .041, .781), "Frame")
    p = Part("Travelling firkin and braided carrying rope", "Keg")
    c = V((.46, .041, 1.016))
    _cask(p, c, .224, IRON, Z)
    p.disk(c + .239 * Z, Z, .047, .039, OAK, 9)
    p.disk(c + .261 * Z, Z, .051, .024, RED, 9)
    path = [(s, h) for s, h in ((-.208, -.021), (-.284, .191), (-.188, .295), (0, .317),
                                (.187, .295), (.284, .191), (.208, -.021))]
    p.sweep([c + X * x + Z * z for x, z in path], .021, CORD, 7, 3, Y)
    p.sweep([c + X * x + Z * z for x, z in ((-.104, .309), (0, .317), (.104, .309))],
            .029, LEATHER, 8, 2, Y)
    for s in SIDES:
        p.disk(c + s * .228 * X, X, .052, .051, TEAL, 11)
        stud(p, c + s * .257 * X, .027, GOLD, X)
    p.sweep([c - .187 * Y + .102 * Z, c - .263 * Y + .038 * Z, c - .249 * Y - .072 * Z],
            .009, CORD, 5, 2)
    plank(p, c - .261 * Y - .073 * Z, (.121, .031, .124), RIVER)
    dart(p, (c.x, c.z - .077), .059, .099, SURF, c.y - .281, .014)


def cooper_stand():
    p = Part("Cider rack with crossed stays and barrel cradles", "Frame")
    for x in (-.85, .059, .846):
        for s in SIDES:
            y = .037 + .275 * s
            plank(p, (x, y, .92), (.099, .094, 1.786), WOOD, .011)
            plank(p, (x, y, .061), (.154, .153, .122), DARK)
            for z in (.246, 1.032, 1.778):
                plank(p, (x, y, z), (.128, .118, .096), TEAL)
                stud(p, (x, y + s * .061, z), .026, GOLD, Y)
        chip(p, (x, -.286, .294), .063, SALT)
    for s in SIDES:
        strut(p, (.802 * s, .379 + s * .012, .191), (-.796 * s, .379 + s * .012, 1.741), .056, .071, OAK, Y)
    p.disk((0, .409, .963), Y, .069, .031, BRONZE, 11)
    stud(p, (0, .43, .963), .037, GOLD, Y)
    for z in (.147, 1.761):
        plank(p, (0, .028, z), (1.883, .719, .087), CHERRY, .012)
    plank(p, (-.396, .034, 1.033), (1.078, .699, .077), ASH, .011)
    plank(p, (.455, .034, .739), (.831, .681, .084), ASH)
    plank(p, (.455, .034, 1.414), (.873, .688, .076), ASH)
    for s in SIDES:
        x = -.396 + .189 * s
        for z in (.227, 1.115):
            plank(p, (x, .021, z), (.123, .578, .096), DARK, .009)
    barrels = Part("Split staves, copper hoops and the chandler's seal", "Frame")
    _cask(barrels, V((-.396, .019, .589)), .358, STEEL)
    _cask(barrels, V((-.396, -.014, 1.393)), .293, SEA)
    _tap(barrels, V((-.396, -.343, .485)))
    spray(barrels, (-.396, -.354, .69), .295)
    rose(barrels, (-.396, -.324, 1.396), .173)
    plank(barrels, (-.396, -.317, 1.032), (.709, .039, .072), SEA)
    seven(barrels, (-.396, -.338, 1.033), .087)
    for j, hue in enumerate((LOAM, TEAL)):
        _pitcher(p, V((.266 + .333 * j, .058, .19)), .399 + .066 * j, hue)
    plank(p, (.431, -.063, 1.495), (.607, .392, .086), OAK)
    _fruit(p, V((.306, -.102, 1.583)))
    for s in SIDES:
        plank(p, (.427, -.053 + .184 * s, 1.546), (.607, .036, .066), TEAL)
    _firkin()


def supper_tray():
    p = Part("Inlaid serving board with two brass carrying ears", "Frame")
    plank(p, (0, 0, .012), (.757, .284, .024), WOOD, .006)
    plank(p, (0, 0, .019), (.714, .249, .018), RIVER, .004)
    for s in SIDES:
        plank(p, (0, .132 * s, .033), (.742, .019, .034), CHERRY)
        plank(p, (.363 * s, 0, .034), (.022, .274, .042), OAK)
        plank(p, (0, .132 * s, .048), (.736, .019, .007), GOLD)
        for t in SIDES:
            stud(p, (.363 * s, .129 * t, .05), .011, TRIM, Z)
        p.sweep([(s * .364, -.097, .031), (s * .399, -.094, .052), (s * .423, -.069, .059),
                 (s * .423, .069, .059), (s * .399, .094, .052), (s * .364, .097, .031)],
                .011, GOLD, 7, 3, X)
        pivot("EarL" if s < 0 else "EarR", (.423 * s, 0, .059), "Frame")
        pivot("DishL" if s < 0 else "DishR", (.181 * s, 0, .028), "Frame")
        # Bevelled skids support the open palms while leaving a recess for each thumb.
        plank(p, (.209 * s, 0, -.01125), (.067, .249, .0305), OAK, .005)
        plank(p, (.209 * s, 0, -.008), (.07, .166, .023), TEAL, .003)
        pivot("PalmL" if s < 0 else "PalmR", (.23 * s, .105, -.0265), "Frame")
        hoop(p, (.181 * s, 0, .028), .108, .002, TRIM, 20, X, Y)
    for i in range(-3, 4):
        stud(p, (0, .032 * i, .028), .009, TRIM if i else SURF, Z)
