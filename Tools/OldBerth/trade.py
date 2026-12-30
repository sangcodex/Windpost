"""The last three trades on the old quay, told through the work left unfinished."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    BRONZE, CORD, CREAM, GOLD, IRON, OCEAN, SIDES, SILVER, TRIM, WINE,
    hoop, plank, spindle, strut, stud,
)
from stone import cut
from weather import BRINE, EDGE, INK, OAK, PAPER, PITCH, SALT, SHARD, tally

DESK = .811
BUTTER = "Fabric_FadedYellow_E9B952"
DEEP = "Fabric_StormCanvas_256384"
RED = "Fabric_RustedRed_B04432"
BONE = "Fabric_Unbleached_E5C78B"
SEAL = "Paint_Seal_B84332"
SAGE = "Paint_JadeInk_60AB91"
GLASS = "Glass_Milk_A8EBE4"
LIGHT = "Glow_Sunstone_F2B455"


def _card(p, center, hue):
    x, y, z = center
    outline = [(x + a, z + b) for a, b in
               ((-.254, .123), (-.134, .219), (.153, .211), (.258, .122),
                (.243, -.126), (.066, -.219), (-.218, -.187))]
    cut(p, outline, .057, PITCH, y=y, bevel=.107)
    cut(p, [(x + (u - x) * .91, z + (v - z) * .896) for u, v in outline],
        .026, hue, y=y - .033, bevel=.055)
    for s in SIDES:
        p.sweep([(x + .178 * s, y, z + .134), (x + .233 * s, y + .071, z + .319)],
                .013, CORD, 6, 1)
        stud(p, (x + .183 * s, y - .056, z + .107), .022, GOLD)
    tally(p, (x, y - .057, z - .123), .039)


def nameplate(p, x, hue, shapes):
    c = V((x, -1.39, 1.412))
    _card(p, c, hue)
    for i, shape in enumerate(shapes):
        cut(p, [(x + u, c.z + v + .022) for u, v in shape],
            .024, CREAM if i % 2 else TRIM, y=c.y - .059, bevel=.046)


def sail_sign(p, x):
    nameplate(p, x, WINE, (((-.161, -.028), (.163, -.028), (.076, -.083), (-.087, -.083)),
                           ((-.129, -.009), (-.024, .123), (-.017, -.009)),
                           ((.001, .15), (.112, -.008), (.002, -.008))))


def boat_sign(p, x):
    nameplate(p, x, BRINE, (((-.158, .081), (-.091, -.068), (.107, -.064)),
                            ((-.076, -.076), (.103, -.061), (.164, .093)),
                            ((-.061, .047), (.011, .134), (.058, .047))))


def salt_sign(p, x):
    nameplate(p, x, INK, (((-.156, .051), (-.07, -.082), (-.017, -.052), (-.062, .062)),
                          ((-.058, .074), (.013, .148), (.058, .047), (.011, -.066)),
                          ((.059, -.075), (.153, .031), (.132, .079), (.044, .001))))


def _fold(p, points, mat):
    ids = [p.vertex(q) for q in points]
    p.face(ids, mat, False)
    p.face([p.vertex(q) for q in reversed(points)], mat, False)


def boat(p, c, length, hue, tilt=0):
    """Folded skiff with a double V-keel, inset gussets, and an open central tent."""
    def at(x, y, z):
        return V(c) + length * V((x * cos(tilt) - y * sin(tilt), x * sin(tilt) + y * cos(tilt), z))
    for s in SIDES:
        edge = [at(-.5, 0, .265), at(-.322, .137 * s, 0), at(.34, .137 * s, 0), at(.5, 0, .265)]
        mid = at(.07, .17 * s, .141)
        for j in range(3):
            _fold(p, [edge[j], edge[j + 1], mid], PAPER if j == 0 else hue)
        _fold(p, [at(-.222, .093 * s, .093), at(0, 0, .407), at(.185, .104 * s, .109)],
              CREAM if s == 1 else PAPER)
        _fold(p, [at(-.221, .093 * s, .095), at(0, 0, .409), at(-.221, 0, .082)], BONE)
        p.sweep([edge[0], mid, edge[3]], .015 * length, EDGE, 4, 1)
    _fold(p, [at(-.322, -.137, 0), at(.34, -.137, 0), at(.34, .137, 0), at(-.322, .137, 0)], BONE)


def _bobbin(p, x, y, base, radius, height, hue):
    for z in (base + .013, base + height - .013):
        p.disk((x, y, z), Z, radius, .029, EDGE, 10)
    p.disk((x, y, base + height), Z, radius * .348, .029, BRONZE, 8)
    p.disk((x, y, base + height / 2), Z, radius * .836, height - .028, hue, 10)
    for i in range(2):
        hoop(p, (x, y, base + height * (.38 + .16 * i)), radius * .829, .008, hue, 10, X, Y)


def _sail(p):
    def at(t, h):
        return V((-.935 + t * 1.836, .992 + .074 * sin(8 * t + h * 1.12) - .179 * h,
                  2.542 - (1.201 + .088 * sin(t * 8.43)) * h - .083 * sin(t * 3.14)))
    widths = (0, .06, .132, .234, .361, .473, .615, .73, .806, .911, 1)
    heights = (0, .064, .246, .295, .456, .535, .714, .802, .863, .913, 1)
    rows = [[at(u, v) for u in widths] for v in heights]
    for j in (2, 4, 5, 8, 10):
        rows[-1][j] += Z * (.047 if j == 5 else .181)
    for i in range(10):
        for j in range(10):
            if j == 9 and i in (3, 7, 8):
                continue
            hue = BONE if i in (0, 9) or j in (0, 8) else (RED if i < 5 else WINE)
            if 2 <= i < 4 and 3 <= j < 6:
                hue = BUTTER
            if 6 <= i < 8 and 2 <= j < 4:
                hue = DEEP
            _fold(p, [rows[j][i], rows[j+1][i], rows[j+1][i+1], rows[j][i+1]], hue)
    for x in (2, 4, 6, 8):
        j0 = 3 if x < 6 else 2
        for j in range(j0 * 3, j0 * 3 + 7):
            q = rows[j // 3][x].lerp(rows[j // 3 + 1][x], (j % 3) / 3) - .012 * Y
            p.sweep([q - X * .033, q + X * .031 + Z * .026], .008, CREAM, 5, 1)
    for i in (0, 2, 5, 8, 10):
        q = rows[0][i]
        p.disk(q - Z * .061, Y, .039, .042, GOLD, 8)
        p.sweep([q - .051 * Z, (q.x, .918, 2.625), (q.x, 1.052, 2.613), q + .036 * Y],
                .013, CORD, 6, 2, X)
    p.sweep([(-1.113, .988, 2.594), (1.128, .988, 2.594)], .039, PITCH, 9, 1)
    for s in SIDES:
        strut(p, (s * 1.06, .988, 2.594), (s * 1.06, 1.313, 2.594), .078, .072, OAK)
        for i in range(3):
            hoop(p, (s * (.998 + i * .039), .988, 2.594), .045, .013, CORD, 9, Y, Z)


def canvas():
    cloth = Part("Half repaired square sail", "Frame")
    _sail(cloth)
    p = Part("Bobbins, leather shears and needle case", "Frame")
    for i, hue in enumerate((OCEAN, CREAM, RED)):
        _bobbin(p, -.962 + .227 * i, .941, DESK, .104, .277 - .053 * i, hue)
    for s in SIDES:
        hoop(p, (.136 + s * .068, .903, DESK + .02), .061, .012, GOLD, 10, X, Y)
        strut(p, (.136 + s * .066, .937, DESK + .019), (.136 - s * .095, 1.203, DESK + .021),
              .033, .027, SILVER, X)
    stud(p, (.136, 1.05, DESK + .037), .022, BRONZE, Z)
    p.oval((.562, .931, DESK + .079), (.168, .117, .094), WINE, 12, 5)
    for i in range(4):
        pos = V((.481 + i * .039, .918, DESK + .123))
        tip = pos + V((.054 * (i - 1.33), .021 * i, .149))
        p.sweep([pos, tip], .008, SILVER, 5, 1)
        stud(p, tip, .021, TRIM, Z)
    for j in range(2):
        r = .091
        y = .861 + .23 * j
        p.sweep([(.887, y, DESK + r), (1.272, y, DESK + r)], r, DEEP if j else BUTTER, 11, 1)
        p.disk((.885, y, DESK + r), X, .057, .03, OAK, 9)
    pivot("Mending", (.038, .829, 1.825), "Frame")


def paper():
    p = Part("Rain-swollen paper, a cutter and an unfinished skiff", "Frame")
    for j in range(4):
        plank(p, (-.665 + j * .016, .961, DESK + .019 + j * .035), (.66, .391, .035),
              BONE if j % 2 else PAPER, .005, (0, 0, .028 * j))
    boat(p, (-.691, .972, DESK + .141), .563, DEEP, -.116)
    boat(p, (.216, .904, DESK), .491, RED, .18)
    for j in range(3):
        y = .87 + .12 * j
        p.sweep([(.728, y, DESK + .074), (1.157, y, DESK + .074)], .066, CREAM, 9, 1)
        hoop(p, (.944, y, DESK + .074), .068, .011, WINE, 9, Y, Z)
    p.disk((.603, .87, DESK + .079), Z, .059, .158, BRINE, 9)
    p.sweep([(.603, .87, DESK + .102), (.485, .902, DESK + .349)], .012, OAK, 6, 1)
    pivot("Mobile", (0, .973, 2.616), "Frame")
    q = Part("Folded paper fleet", "Mobile")
    q.sweep([(-1.1, .973, 2.289), (1.1, .973, 2.289)], .021, EDGE, 9, 1)
    for s in SIDES:
        q.sweep([(s * .837, .973, 2.289), (0, .973, 2.616)], .011, CORD, 5, 1)
    hoop(q, (0, .973, 2.616), .066, .017, GOLD, 12)
    for i in range(5):
        x = (i - 2) * .462
        z = 1.348 + .621 * sin(2.31 * i + .36) ** 2
        q.sweep([(x, .973, z + .104), (x, .973, 2.299)], .009, CORD, 5, 1)
        stud(q, (x, .973, z + .245), .037, GOLD, Z)
        boat(q, (x, .973, z), .443, (RED, OCEAN, BUTTER, OCEAN, RED)[i], .14 * cos(3 * i))
    p.sweep([(0, .975, 2.62), (0, 1.311, 2.62)], .036, BRONZE, 7, 1)


def crystal(p, x, y, base, radius, height, lean, mat):
    p.loft([(base, radius * .573, radius * .579, x, y),
            (base + .62 * height, radius, radius, x + lean * .614, y),
            (base + height, .006, .005, x + lean, y + height * .088)],
           mat, 5, soft=False)


def salt():
    p = Part("Brine scale and weights", "Frame")
    spindle(p, -.127, .981, [(DESK, .218), (.881, .185), (.925, .078), (1.861, .047),
                             (1.954, .088), (2.038, .008)], BRONZE)
    for z in (.902, 1.027, 1.711, 1.862):
        p.disk((-.127, .981, z), Z, .087, .044, GOLD, 10)
    p.disk((-.127, .963, 1.838), Y, .107, .156, INK, 10)
    stud(p, (-.127, .878, 1.838), .059, GOLD)
    strut(p, (-.763, .914, 1.739), (.509, .914, 1.937), .057, .056, GOLD, Y)
    for s in SIDES:
        x = -.127 + .549 * s
        high = 1.838 + s * .085
        z = high - .589
        stud(p, (x, .914, high), .058, GOLD)
        for j in range(3):
            angle = tau * j / 3
            p.sweep([(x, .914, high), (x + .228 * sin(angle), .914 + .228 * cos(angle), z + .073)],
                    .01, CORD, 5, 1)
        spindle(p, x, .914, [(z, .114), (z + .077, .248), (z + .089, .221), (z + .043, .134)],
                BRONZE, 14)
        hoop(p, (x, .914, z + .081), .237, .013, TRIM, 14, X, Y)
        if s < 0:
            for i in range(5):
                crystal(p, x + .052 * (i - 2), .913, z + .039, .062, .177 + .071 * sin(i * 2),
                        .034 * (i - 2), GLASS if i % 2 else SALT)
    for i in range(3):
        x = .001 + i * .163
        spindle(p, x, .846, [(DESK, .075), (.937 - .019 * i, .054), (.978 - .019 * i, .023)], IRON, 8)
        stud(p, (x, .846, .978 - .019 * i), .022, GOLD, Z)
    p = Part("Overflowing salt keg", "Frame")
    spindle(p, 1.207, .267, [(.075, .298), (.341, .368), (.873, .326), (.899, .289), (.807, .266)],
            lambda i, j: OAK if i % 2 else EDGE, 12)
    for z, r in ((.171, .33), (.471, .361), (.822, .332)):
        hoop(p, (1.207, .267, z), r, .027, BRONZE, 12, X, Y)
    for i in range(13):
        a = tau * i / 13
        crystal(p, 1.207 + .177 * cos(a), .267 + .173 * sin(a), .798,
                .092, .226 + .149 * sin(3.14 * i / 5.3), .066 * cos(a), (SALT, GLASS, SHARD)[i % 3])
    crystal(p, 1.187, .267, .813, .142, .474, .053, SALT)
    pivot("Weighing", (-.127, .896, 1.836), "Frame")
