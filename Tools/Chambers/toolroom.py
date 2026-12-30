"""Quench trough, treadle mechanism and the guard's loan weapons."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from finish import (
    ASH, INK, IVORY, LEAD, OAK, PAPER, RIVER, SALT, SCAR, SURF,
    chip, rivets, spray,
)
from joinery import (
    BRONZE, CHERRY, CORD, DARK, GOLD, IRON, LEATHER, PATINA, SEA, SIDES, SILVER,
    STEEL, TEAL, TRIM, WOOD, braid, hoop, plank, seven, strut, stud,
)
from regalia import bird
from stone import CHIPS, GLINT, SHALE, cut, dart

WHEEL = V((-.467, .053, .762))
WATER = "Water_Quench_177488"
GRIT = ("Stone_FineGrey_74777C", "Stone_Arkose_8A8986", "Stone_Basalt_676F76")


def _bath():
    p = Part("Dovetailed limestone quench trough and blueing salts", "Frame")
    for s in SIDES:
        for t in SIDES:
            x, y = .433 + s * .298, t * .241
            plank(p, (x, y, .201), (.136, .121, .315), WOOD)
            plank(p, (x, y, .303), (.153, .134, .064), TEAL)
            if t < 0:
                stud(p, (x, -.309, .305), .024, TRIM)
        plank(p, (.433, .233 * s, .343), (.873, .169, .084), OAK)
        plank(p, (.433 + s * .379, 0, .569), (.085, .602, .361), CHIPS[3], .017)
        plank(p, (.433, s * .335, .569), (.841, .079, .361), CHIPS[0], .017)
        plank(p, (.433, s * .361, .466), (.874, .044, .077), STEEL)
        plank(p, (.433 + s * .414, 0, .466), (.05, .713, .077), STEEL)
        for t in SIDES:
            stud(p, (.433 + t * .367, s * .387, .466), .024, GOLD, Y)
            plank(p, (.433 + t * .37, s * .335, .712), (.144, .107, .075), BRONZE)
    plank(p, (.433, 0, .403), (.844, .727, .092), SHALE)
    plank(p, (.433, 0, .606), (.688, .608, .139), WATER, .003)
    chip(p, (.496, -.375, .578), .326, SALT)
    chip(p, (.231, -.376, .627), .177, SALT)
    for j in range(3):
        c = V((.327, -.059, .676))
        p.rim(ellipse(c, (.091 + j * .049, .066 + j * .033), 15, X, Y), .0035, SURF, 4)
    pivot("Quench", c, "Frame")
    p.disk((.735, -.386, .561), Y, .053, .075, IRON)
    stud(p, (.735, -.433, .561), .041, BRONZE)
    for x in (.423, .545):
        p.sweep([(x, .087, .692), (x, .224, .722), (.482, .304, .784), (x, .371, .822)],
                [.018, .014, .026, .023], LEAD, 7, 1, X)
    p.disk((.482, .301, .801), Z, .028, .031, GOLD, 10)
    plank(p, (.483, .244, .722), (.205, .029, .058), IRON)


def _wheel():
    pivot("Wheel", WHEEL, "Frame")
    p = Part("Hand dressed gritstone with bronze hub", "Wheel")
    rim = [(-.094, .311), (-.084, .327), (-.069, .336), (.069, .336), (.084, .327), (.094, .311)]
    p.skin([ellipse(WHEEL - Y * y, (r, r), 40, X, Z) for y, r in rim],
           lambda i, j: GRIT[(i + j) % 3] if j in (1, 3) else GRIT[0 if j != 2 else 2], soft=False)
    for s in SIDES:
        c = WHEEL + s * Y * .095
        hoop(p, c, .303, .006, CHIPS[3], 40)
        p.disk(c, Y, .163, .037, LEAD, 24)
        p.disk(c + s * .017 * Y, Y, .137, .024, PATINA, 16)
        rivets(p, c + s * .034 * Y, .106, 7, .021, Y * s)
        for j in range(13):
            a = j * tau / 13
            d = X * sin(a) + Z * cos(a)
            start = c + d * .285
            end = c + d * (.198 + .041 * sin(a * 5)) + d.cross(Y) * .021
            p.sweep([start, end], [.009, .001], CHIPS[4] if j % 4 else SHALE, 4, 1, Y)
    p.sweep([WHEEL - .365 * Y, WHEEL + .338 * Y], .052, IRON, 12, 1)
    p.disk((-.467, -.288, .762), Y, .115, .054, BRONZE, 16)
    p.disk((-.467, -.312, .762), Y, .096, .031, TEAL, 16)
    p.sweep([(-.406, -.317, .762), (-.406, -.398, .762)], .025, IRON, 9, 1)
    pivot("Edge", WHEEL + .336 * Z, "Frame")


def _pedal():
    pivot("Pedal", (-.024, -.286, .173), "Frame")
    tread = Part("Scored ash footplate and crank pin", "Pedal")
    plank(tread, (-.237, -.297, .173), (.511, .068, .065), ASH, .012)
    plank(tread, (-.534, -.338, .173), (.266, .208, .054), OAK, .012)
    for j in range(5):
        plank(tread, (-.617 + .044 * j, -.338, .203), (.026, .177, .015), STEEL)
    tread.disk((-.024, -.302, .173), Y, .056, .113, IRON)
    stud(tread, (-.024, -.366, .173), .032, GOLD)
    tread.sweep([(-.406, -.308, .173), (-.406, -.391, .173)], .022, IRON, 9, 1)
    pivot("Toe", (-.406, -.359, .173), "Pedal")
    pivot("Pin", (-.406, -.359, .762), "Wheel")
    pivot("Link", (-.406, -.359, .762), "Frame")
    rod = Part("Drop link with replaceable bushes", "Link")
    strut(rod, (-.406, -.359, .173), (-.406, -.359, .762), .038, .047, STEEL, Y)
    for z in (.173, .762):
        rod.disk((-.406, -.359, z), Y, .045, .05, GOLD, 10)
        stud(rod, (-.406, -.397, z), .032, BRONZE)


def grindstone():
    p = Part("Splayed trestles and quenching rails", "Frame")
    for s in SIDES:
        plank(p, (s * .458, .102 if s < 0 else 0, .044), (.912, .639 if s < 0 else .875, .088), DARK, .012)
        plank(p, (-.467, s * .216 + .046, .304), (.798, .107, .093), OAK)
        y = .046 + s * .219
        for v in SIDES:
            strut(p, (-.467 + .314 * v, y, .077), (-.467 + .051 * v, y, .753), .075, .082, WOOD, Y)
            stud(p, (-.467 + .221 * v, y + .053 * s, .301), .024, GOLD, Y)
        plank(p, (-.467, y, .718), (.243, .108, .115), TEAL)
        p.disk((-.467, y, .762), Y, .097, .119, STEEL)
        p.disk((-.467, y + .061 * s, .762), Y, .068, .037, GOLD)
    plank(p, (-.024, -.222, .151), (.107, .088, .184), TEAL)
    p.sweep([(-.024, -.268, .173), (-.024, -.197, .173)], .028, IRON, 8, 1)
    plank(p, (0, .279, .061), (.151, .119, .083), STEEL)
    plank(p, (0, -.133, .061), (.151, .119, .083), STEEL)
    _bath()
    _wheel()
    _pedal()


def _watch_board():
    board = Part("Guard drill roll and missing seventh tag", "Frame")
    plank(board, (0, .075, .517), (.758, .076, .482), WOOD, .019)
    plank(board, (0, .032, .517), (.681, .026, .421), PAPER, .011)
    for j in range(6):
        x = -.267 + j * .088
        board.sweep([(x, .016, .426), (x, .016, .626)], .004, LEATHER, 4, 1)
        for i in range(2 + j % 3):
            z = .601 - i * .046
            strut(board, (x + .024, .015, z - .024), (x + .058, .015, z), .007, .013, INK, Y)
    for i in range(7):
        x = -.265 + .088 * i
        stud(board, (x, .016, .667), .019, BRONZE)
        if i < 6:
            dart(board, (x, .373), .053, .068, SEA, .013)
    hoop(board, (.265, .009, .636), .027, .007, GOLD, 9)
    pivot("Roster", (0, -.038, .515), "Frame")


def _shield():
    c = V((0, -.101, 1.279))
    pivot("Shield", c, "Frame")
    shield = Part("Repaired practice targe with a brass swallow", "Shield")
    shield.disk(c + Y * .031, Y, .32, .064, DARK, 28)
    shield.disk(c, Y, .314, .058, SEA, 28)
    hoop(shield, c - .019 * Y, .312, .018, GOLD, 32)
    hoop(shield, c - .023 * Y, .273, .011, BRONZE, 28)
    rivets(shield, c - .034 * Y, .289, 12, .012)
    for s in SIDES:
        x = .108 * s
        shield.sweep([(x, -.032, 1.192), (x, .071, 1.218), (x, .07, 1.351), (x, -.032, 1.368)],
                     .019, LEATHER, 8, 2)
        dart(shield, (s * .197, 1.237), .035, .054, GLINT, -.135)
    bird(shield, (0, -.135, 1.327), .349, 1, IVORY)
    spray(shield, (0, -.133, 1.145), .339)
    chip(shield, (-.168, -.133, 1.213), .089, SCAR)
    for j in range(3):
        strut(shield, (.192 + j * .016, -.137, 1.37 - j * .029),
              (.257 + j * .011, -.137, 1.381 - j * .031), .012, .024, GOLD, Y)


def muster_rack():
    p = Part("Pinned double arch with two open arm stands", "Frame")
    for s in SIDES:
        x = .871 * s
        plank(p, (x, 0, .055), (.248, .644, .11), DARK, .012)
        plank(p, (x, .114, .966), (.145, .148, 1.865), WOOD, .013)
        for z in (.21, 1.147, 1.834):
            plank(p, (x, .114, z), (.164, .183, .115), SEA)
            stud(p, (x, .018, z), .027, GOLD)
        strut(p, (x, -.221, .088), (x, .112, .618), .065, .094, CHERRY, X)
        strut(p, (x, .103, 1.504), (s * .453, .103, 1.861), .071, .095, ASH, Y)
        plank(p, (.62 * s, -.096, .158), (.37, .359, .04), STEEL)
        plank(p, (.62 * s, -.156, .183), (.298, .229, .01), LEATHER)
        for j in SIDES:
            # The two fork tips surround the widest blade without crossing its face.
            a = s * .62 + j * .156
            p.sweep([(a, .111, 1.157), (a, -.201, 1.157), (a, -.241, 1.18), (a, -.241, 1.227)],
                    .022, BRONZE, 8, 2, X)
            stud(p, (a, -.24, 1.231), .028, TRIM, Z)
        # A short stitched keeper across the fork captures slender poles and curved blades.
        plank(p, (s * .62, -.252, 1.187), (.326, .023, .049), LEATHER, .005)
        for v in SIDES:
            stud(p, (.62 * s + .154 * v, -.264, 1.187), .012, TRIM)
            p.stitch([(.62 * s - .131, -.265, 1.187 + v * .013),
                      (.62 * s + .129, -.265, 1.187 + v * .013)], CORD, .031, .002, .52)
        for sign in SIDES:
            plank(p, (.62 * s + sign * .166, -.156, .188), (.021, .211, .03), BRONZE)
        pivot("Left" if s < 0 else "Right", (.62 * s, -.156, .188), "Frame")
        for z in (.312, 1.687):
            chip(p, (x, .039, z), .078, SALT)
    plank(p, (0, 0, .111), (1.788, .562, .071), OAK, .011)
    plank(p, (0, .147, 1.156), (1.797, .092, .112), WOOD, .011)
    plank(p, (0, .126, 1.869), (1.963, .214, .125), DARK, .019)
    plank(p, (0, .123, 1.938), (1.988, .259, .054), TEAL)
    plank(p, (0, .142, 1.007), (.267, .094, 1.777), OAK)
    plank(p, (0, .045, 1.725), (.649, .109, .126), RIVER)
    seven(p, (0, -.014, 1.726), .077)
    cut(p, [(-.493, 1.917), (0, 2.111), (.493, 1.917)], .129, SEA, y=.083, bevel=.063)
    dart(p, (0, 2.011), .081, .141, GOLD, .011)
    p.disk((0, .047, 1.279), Y, .072, .161, BRONZE)
    _shield()
    _watch_board()


def rivet_hammer():
    # The smith's hand joint owns the origin. The original strike motion points along Unity +Z.
    p = Part("Leather-wrapped haft and pinned cross peen", "Frame")
    p.sweep([(0, .116, 0), (0, .087, 0), (0, -.185, 0), (0, -.432, 0)],
            [.034, .022, .023, .036], ASH, 10, 1)
    p.sweep([(0, .084, 0), (0, -.119, 0)], .0235, LEATHER, 10, 1)
    braid(p, (0, .078, 0), (0, -.115, 0), .0235, .0025, 7.417, CORD, X)
    for y in (.101, -.127, -.265, -.299):
        p.disk((0, y, 0), Y, .037, .015, GOLD)
    c = V((0, -.39, 0))
    plank(p, c, (.129, .149, .161), LEAD, .017)
    plank(p, c - .092 * Z, (.144, .157, .06), STEEL, .009)
    plank(p, c - .122 * Z, (.14, .152, .021), SILVER, .007)
    p.sweep([c + .051 * Z, c + .101 * Z, c + .151 * Z],
            [(.052, .071), (.046, .058), (.013, .049)], STEEL, 8, 1, X, power=.28)
    for s in SIDES:
        p.disk(c + s * X * .064, X, .053, .014, BRONZE)
        stud(p, c + s * X * .074, .034, GOLD, X)
    p.disk((0, -.467, .002), Y, .031, .021, GOLD, 8)
    pivot("Strike", (0, -.39, -.1325), "Frame")
