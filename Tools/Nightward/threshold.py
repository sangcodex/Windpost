"""Outswing jail door. The locking bar must lift before the leaf can move."""
from __future__ import annotations

from math import pi, sin

from atelier import Part, V, X, Y, Z, ellipse, pivot
from finish import rivets, spray
from fittings import BLACK, ring
from joinery import BRONZE, GOLD, IRON, PATINA, SEA, SIDES, STEEL, TRIM, hoop, plank, strut, stud
from stone import CHALK, CHIPS, FLAX, GLINT, SHALE, cut, dart, masonry, salt_line

HINGE_X = -1.155
HINGE_Y = -.312


def _reveals(p: Part):
    for s in SIDES:
        masonry(p, (1.116 * s, 0, 1.215), .264, 2.43, .47, 1, 7, seed=2 if s > 0 else 3)
        for z in (.092, 2.337):
            plank(p, (1.122 * s, 0, z), (.284, .506, .184), SHALE, .015)
            plank(p, (1.122 * s, 0, z + (.036 if z < 1 else -.036)), (.282, .513, .033), BRONZE)
        for face in SIDES:
            k = s * 1.108
            plank(p, (k, face * .236, 1.212), (.063, .032, 2.135), IRON)
            for z in (.636, 1.893):
                dart(p, (k, z), .155, .225, STEEL, face * .247, .027)
                stud(p, (k, .266 * face, z), .03, GOLD, Y * face)
        salt_line(p, 1.102 * s, -.257, .423, .172)
    plank(p, (0, 0, 2.588), (2.516, .462, .316), SHALE, .015)
    for j in range(-4, 5):
        mat = CHALK if not j else CHIPS[(j * j + j + 1) % 5]
        plank(p, (j * .279, 0, 2.601), (.275, .478, .302), mat, .014)
    for side in SIDES:
        plank(p, (0, side * .243, 2.485), (2.484, .041, .063), STEEL)
        plank(p, (0, side * .244, 2.709), (2.505, .046, .025), BRONZE)
        dart(p, (0, 2.6), .317, .262, SEA, .263 * side, .046)
        dart(p, (0, 2.6), .168, .147, GOLD, .289 * side, .023)
        for s in SIDES:
            for j in range(3):
                stud(p, (s * (.231 + .277 * j), .248 * side, 2.584), .026, BRONZE, Y * side)


def _hinges(stone: Part, leaf: Part):
    for z in (.305, 1.203, 2.117):
        c = V((HINGE_X, HINGE_Y, z))
        stone.disk(c, Z, .021, .264, IRON, 12)
        ring(leaf, c, Z, .05, .025, .122, BRONZE, 14)
        for s in SIDES:
            k = c + Z * s * .096
            plank(stone, k + Y * .053, (.105, .127, .053), IRON)
            stone.disk(k, Z, .053, .047, STEEL, 12)
            stone.disk(k + Z * s * .034, Z, .025, .018, GOLD, 8)
        plank(leaf, (-.906, -.312, z), (.429, .046, .083), STEEL)
        plank(leaf, (-1.073, -.312, z), (.072, .055, .074), BRONZE)
        for x in (-.937, -.809):
            stud(leaf, (x, -.338, z), .019, TRIM)
        cut(leaf, [(-.742, z - .057), (-.602, z), (-.742, z + .057)],
            .044, PATINA, y=-.312, bevel=.103)


def _grille(leaf: Part):
    for s in SIDES:
        plank(leaf, (.901 * s, -.246, 1.215), (.112, .143, 2.364), IRON, .016)
        plank(leaf, (.898 * s, -.318, 1.212), (.039, .018, 2.272), STEEL)
    for j in range(-4, 5):
        x = j * .188
        strut(leaf, (x, -.223, .105), (x, -.223, 2.296), .044, .066, IRON)
        for z in (.431, 1.991):
            dart(leaf, (x, z), .079, .188, STEEL, -.218, .067)
            stud(leaf, (x, -.181, z), .015, BRONZE, Y)
    for z in (.107, .618, .966, 1.202, 1.793, 2.302):
        plank(leaf, (0, -.281, z), (1.854, .085, .13 if z in (.107, 2.302) else .079), STEEL, .009)
        for j in range(-4, 5, 2):
            x = j * .188
            stud(leaf, (x, -.328, z), .014, GOLD)
        for s in SIDES:
            plank(leaf, (.884 * s, -.329, z), (.111, .028, .118), PATINA)
            stud(leaf, (.884 * s, -.348, z), .024, GOLD)
    for j in range(-3, 4):
        x = j * .219
        for a, b in ((.62, .973), (1.803, 2.278)):
            strut(leaf, (x - .109, -.279, a), (x + .109, -.279, b), .026, .034, IRON, Y)
            strut(leaf, (x + .109, -.265, a), (x - .109, -.265, b), .026, .034, IRON, Y)
    for z in (.123, 2.302):
        plank(leaf, (0, -.185, z), (1.831, .044, .095), STEEL)
        for i in range(-4, 5, 2):
            stud(leaf, (i * .188, -.161, z), .014, BRONZE, Y)
    for z in (.264, 2.166):
        line = [V((.8 * i / 24, -.289, z + .048 * sin(i * pi / 12))) for i in range(-24, 25)]
        leaf.sweep(line, .013, BRONZE, 6, 1, Y)


def _sounding_board(leaf: Part):
    """Seven open channels share a recessed dark backing and a retaining brass rim."""
    plank(leaf, (0, -.301, 1.661), (1.603, .069, .304), BRONZE, .02)
    plank(leaf, (0, -.342, 1.661), (1.542, .035, .263), BLACK)
    xs = (-.625, -.46, -.196, -.031, .134, .299, .464)
    plank(leaf, (0, -.205, 1.661), (1.601, .062, .208), SEA)
    for j in range(7):
        x = -.592 + .171 * j + (.122 if j > 1 else 0)
        dart(leaf, (x, 1.661), .099, .131 if j > 1 else .079, PATINA, -.164, .019)
        stud(leaf, (x, -.154, 1.661), .015, GOLD, Y)
    start = -.767
    for j, x in enumerate(xs):
        h = .11 if j < 2 else .177
        x += .077
        end = x - .036
        plank(leaf, ((start + end) / 2, -.369, 1.661), (end - start, .023, .264), SEA, .003)
        start = x + .036
        for s in SIDES:
            plank(leaf, (x, -.369, 1.661 + s * (.132 + h * .5) * .5), (.072, .023, .132 - h * .5), SEA, .003)
            plank(leaf, (x + s * .041, -.381, 1.661), (.009, .008, h + .021), TRIM, .002)
            plank(leaf, (x, -.381, 1.661 + s * (h * .5 + .006)), (.088, .009, .011), GOLD, .002)
        name = f"Lamp{j}"
        pivot(name, (x, -.368, 1.661), "Door")
        lamp = Part(f"Signal lens {j + 1}", name)
        plank(lamp, (x, -.367, 1.661), (.058, .014, h - .012), GLINT if j < 2 else FLAX, .004)
    plank(leaf, ((start + .767) / 2, -.369, 1.661), (.767 - start, .023, .264), SEA, .003)
    for x in (-.705, -.251, .705):
        dart(leaf, (x, 1.661), .075, .118, GOLD, -.388, .014)
        stud(leaf, (x, -.397, 1.661), .013, PATINA)


def _buckle(p: Part, leaf: Part):
    # A captive heel turns upwards out of the fixed keeper before opening outwards.
    c = V((.754, -.430, 1.134))
    plank(p, (1.124, -.302, 1.092), (.186, .156, .262), IRON, .016)
    plank(p, (1.122, -.433, 1.063), (.149, .132, .047), BRONZE)
    plank(p, (1.122, -.494, 1.091), (.149, .037, .091), STEEL)
    for s in SIDES:
        stud(p, (1.122 + .043 * s, -.516, 1.091), .018, GOLD)
    plank(leaf, (.755, -.331, 1.132), (.258, .077, .391), IRON, .02)
    leaf.disk(c + Y * .060, Y, .118, .036, BRONZE, 15)
    leaf.disk(c + Y * .047, Y, .085, .037, PATINA, 15)
    leaf.disk(c + Y * .033, Y, .019, .020, GOLD, 9)
    pivot("Latch", c, "Door")
    latch = Part("Cam lever and return handle", "Latch")
    cut(latch, [(.572, 1.114), (.603, 1.082), (.717, 1.083), (.792, 1.097),
                (1.174, 1.097), (1.174, 1.168), (.794, 1.168), (.713, 1.193), (.605, 1.18)],
        .045, GOLD, y=c.y, bevel=.038)
    latch.disk(c - Y * .019, Y, .054, .034, BRONZE, 12)
    stud(latch, c - Y * .041, .027, TRIM)
    latch.disk(c + V((-.133, -.058, .0)), Y, .025, .101, STEEL, 10)
    latch.disk(c + V((-.133, -.118, .0)), Y, .036, .028, GOLD, 10)
    # The keyway is cut between a pair of lips in the face of the cast escutcheon.
    leaf.disk((.754, -.37, 1.281), -Y, .05, .026, BRONZE, 13)
    leaf.disk((.754, -.386, 1.291), -Y, .016, .009, BLACK, 9)
    cut(leaf, [(.743, 1.29), (.765, 1.29), (.776, 1.254), (.732, 1.254)],
        .008, BLACK, y=-.386)


def _knock(leaf: Part):
    c = V((0, -.364, 1.114))
    leaf.disk(c + Y * .064, Y, .27, .081, IRON, 22)
    leaf.disk(c + Y * .018, Y, .252, .044, SEA, 22)
    hoop(leaf, c - Y * .004, .223, .014, GOLD, 24)
    rivets(leaf, c - Y * .012, .223, 9, .015)
    leaf.disk((0, -.217, 1.113), Y, .178, .109, STEEL, 14)
    hoop(leaf, (0, -.16, 1.113), .139, .012, BRONZE, 16)
    dart(leaf, (0, 1.113), .173, .196, PATINA, -.158, .021)
    leaf.disk(c, Y, .059, .048, IRON, 11)
    pivot("Strike", c - .038 * Y, "Door")
    plate = Part("Hammered sounding boss", "Strike")
    plate.disk(c - .036 * Y, Y, .164, .048, BRONZE, 22)
    plate.disk(c - .064 * Y, Y, .137, .019, GOLD, 19)
    spray(plate, c - Y * .077, .202, IRON)
    pivot("Knocker", (0, -.471, 1.314), "Door")
    mallet = Part("Drop ring on trunnions", "Knocker")
    for s in SIDES:
        plank(leaf, (s * .155, -.41, 1.315), (.039, .154, .087), STEEL)
        stud(leaf, (s * .155, -.492, 1.315), .016, GOLD)
    leaf.disk((0, -.471, 1.314), X, .012, .324, IRON, 10)
    ring(mallet, (0, -.471, 1.314), X, .027, .014, .227, BRONZE, 12)
    mallet.rim(ellipse((0, -.478, 1.157), (.117, .122), 20, X, Z), .02, GOLD, 8)
    mallet.oval((0, -.476, 1.034), (.06, .032, .04), STEEL, 11, 7)


def latch_door():
    frame = Part("Rebated saltstone reveals", "Frame")
    _reveals(frame)
    pivot("Door", (HINGE_X, HINGE_Y, 0), "Frame")
    leaf = Part("Double-depth lattice door", "Door")
    _grille(leaf)
    _hinges(frame, leaf)
    _sounding_board(leaf)
    _buckle(frame, leaf)
    _knock(leaf)
