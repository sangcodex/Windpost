"""Watchwalk signal and gutter-fed cooperage. Tube bores and basins remain open."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from finish import spray
from fittings import BLACK, link, ring, tube
from joinery import (
    BRONZE, CHERRY, CORD, CREAM, DARK, GOLD, IRON, LEATHER, PATINA, SEA, SIDES, STEEL, SUEDE, TEAL,
    TRIM, TURQUOISE, WOOD, braid, hoop, plank, spindle, strut, stud,
)
from stone import CHIPS, MOSS, OAK, SHALE


def _trumpet(p: Part):
    c = V((0, .111, 1.277))
    # Ring profiles return along the inside of the brass bell all the way to the throat.
    shape = [(-.165, .072), (.008, .084), (.166, .103), (.286, .139), (.442, .167),
             (.564, .207), (.65, .261), (.733, .349), (.782, .41), (.811, .418),
             (.828, .395), (.825, .369), (.761, .327), (.694, .253), (.62, .2),
             (.531, .164), (.444, .143), (.278, .113), (.149, .078), (.003, .056), (-.165, .048)]
    rows = tube(p, c, -Y, shape,
                lambda i, j: (GOLD if j in (7, 8, 9, 10, 11) else BRONZE if j in (1, 6, 12, 13, 14)
                              else SEA if j < 10 else BLACK if j > 16 else MOSS), 32)
    for j in (0, 3, 5, 8, 11, 14):
        p.rim(rows[j], .009 if j != 8 else .015, TRIM if j in (3, 8, 14) else GOLD, 6)
    for i in range(0, 32, 4):
        p.sweep([r[i] for r in rows[2:9]], [.003, .004, .006, .008, .01, .008, .003], GOLD, 6, 2, Y)
        stud(p, rows[9][i], .016, PATINA)
    p.disk(c - Y * .12, Y, .075, .012, BLACK, 15)
    pivot("Mouth", c - .826 * Y, "Frame")
    for s in SIDES:
        p.sweep([(0, .274, 1.277), (.099 * s, .452, 1.273), (.266 * s, .419, 1.156),
                 (.292 * s, .122, 1.084), (.269 * s, -.106, 1.171), (.192 * s, -.131, 1.341),
                 (.122 * s, .18, 1.389), (0, .281, 1.367)],
                .045, BRONZE if s == 1 else GOLD, 10, 5, X)
        for j in range(4):
            p.disk((.287 * s, .122 + .028 * j, 1.083), Y, .049, .024, GOLD if not j % 2 else PATINA, 11)


def _drone(p: Part):
    for s in SIDES:
        for t in SIDES:
            x, y = .233 * s, .344 * t
            plank(p, (x, y, .052), (.194, .176, .104), SHALE, .014)
            plank(p, (x, y, .162), (.151, .151, .183), WOOD, .012)
            stud(p, (x, y + .075 * t, .172), .016, GOLD, Y * t)
        plank(p, (.233 * s, 0, .214), (.123, .943, .112), OAK)
        strut(p, (.233 * s, .348, .266), (.166 * s, -.172, .906), .105, .098, CHERRY)
        strut(p, (.233 * s, -.347, .233), (.146 * s, -.187, .927), .093, .126, WOOD)
        strut(p, (.18 * s, -.178, .902), (.142 * s, -.224, 1.264), .09, .098, STEEL)
        p.disk((.171 * s, -.228, 1.264), X * s, .079, .079, PATINA, 12)
        stud(p, (.218 * s, -.228, 1.264), .041, GOLD, X * s)
    for y in (-.352, .352):
        plank(p, (0, y, .248), (.576, .096, .109), WOOD)
    plank(p, (0, -.176, .735), (.526, .145, .119), OAK)
    plank(p, (0, -.239, .719), (.416, .036, .161), TEAL, .013)
    spray(p, (0, -.261, .719), .258)
    for s in SIDES:
        stud(p, (.177 * s, -.263, .736), .016, GOLD)
    # Pleated leather and the pipe couple the warning horn to the rear cylinder.
    for h in (.456, .96):
        p.disk((0, .244, h), Z, .187, .066, OAK, 16)
        hoop(p, (0, .244, h), .187, .008, GOLD, 20, X, Y)
    for s in SIDES:
        strut(p, (.144 * s, .236, .446), (.213 * s, .238, .225), .056, .081, IRON, Y)
        p.sweep([(.189 * s, .23, .313), (.166 * s, .234, .924), (.091 * s, .276, 1.015)], .019, GOLD, 8, 2)
    bellows = [(.487 + .0245 * j, .154 if j % 2 else .11) for j in range(19)]
    spindle(p, 0, .244, bellows, lambda i, j: LEATHER if j % 2 else SUEDE, 20)
    p.sweep([(0, .247, .977), (0, .261, 1.154), (0, .32, 1.274), (0, .281, 1.367)],
            [.044, .049, .063, .047], STEEL, 12, 3)
    for j in range(3):
        p.disk((0, .247, 1.019 + .04 * j), Z, .057, .019, GOLD, 11)


def watch_horn():
    body = Part("Hewn pine and leather bellows", "Frame")
    _drone(body)
    _trumpet(Part("Coiled storm trumpet with an open brass bell", "Frame"))
    # The lever is on the player's left when approaching the bell.
    axle = V((-.474, .143, 1.236))
    strut(body, (-.017, .147, 1.238), axle, .072, .085, OAK, Z)
    body.disk(axle, Y, .076, .089, IRON, 14)
    hoop(body, axle - Y * .042, .072, .012, GOLD, 16)
    stud(body, axle - Y * .052, .022, TRIM)
    x, y = -.536, .143
    pivot("Rope", (x, y, 1.222), "Frame")
    rope = Part("Extending pull line", "Rope")
    rope.sweep([(x, y, 1.222), (x, y, .777)], .013, CORD, 7, 1)
    braid(rope, (x, y, 1.201), (x, y, .799), .013, .002, 5, CREAM)
    pivot("Pull", (x, y, .777), "Frame")
    pull = Part("Storm warning grip", "Pull")
    pull.disk((x, y, .76), Z, .029, .062, BRONZE, 9)
    hoop(pull, (x, y, .667), .078, .017, GOLD, 18)
    pull.disk((x, y, .59), X, .019, .134, SUEDE, 10)
    for s in SIDES:
        pull.disk((x + s * .063, y, .59), X, .021, .016, TRIM, 10)
    pivot("Grip", (x, y, .59), "Pull")


def _gutter(p: Part):
    for s in SIDES:
        x = .396 * s
        plank(p, (x, -.046, 2.037), (.123, .092, .628), OAK, .01)
        plank(p, (x, -.251, 2.211), (.104, .434, .094), WOOD)
        strut(p, (x, -.076, 1.92), (x, -.366, 2.21), .089, .089, CHERRY)
        for h in (1.794, 2.307):
            stud(p, (x, -.092, h), .02, GOLD)
    plank(p, (0, -.322, 2.308), (1.13, .682, .058), WOOD, .013, (.149, 0, 0))
    for j in range(7):
        x = (j - 3) * .156
        plank(p, (x, -.322, 2.354), (.156, .701, .039), CHIPS[(j + 2) % 6] if j % 2 else SHALE,
              .011, (.149, 0, 0))
        plank(p, (x, -.624, 2.337), (.16, .149, .035), SEA, .011, (.204, 0, 0))
    for s in SIDES:
        section = [(.064, .107), (.13, .108), (.477, .113), (.559, .117)]
        rows = []
        for dx, radius in section:
            c = V((dx * s, -.68, 2.244 + .055 * dx))
            outer = [c + radius * (cos(pi * i / 12) * Y - sin(pi * i / 12) * Z) for i in range(13)]
            inner = [c + (radius - .018) * (cos(pi * i / 12) * Y - sin(pi * i / 12) * Z)
                     for i in reversed(range(13))]
            rows.append(outer + inner)
        p.skin(rows if s > 0 else rows[::-1], BRONZE)
        for j in (1, 2):
            p.rim(rows[j], .007, GOLD)
    c = V((0, -.679, 2.111))
    tube(p, c, Z, [(-.087, .041), (-.062, .058), (.014, .067), (.073, .127),
                   (.109, .136), (.109, .117), (.071, .112), (.021, .044), (-.087, .029), (-.087, .041)],
         PATINA, 16)
    hoop(p, c + .106 * Z, .131, .009, TRIM, 20, X, Y)
    p.disk(c - .065 * Z, X, .011, .122, IRON, 8)
    for j in range(19):
        h = 2.003 - j * .061
        link(p, (0, -.679, h), X if j % 2 else Y, Z, .022, GOLD if j % 4 == 1 else BRONZE)
        if j in (4, 10, 16):
            tube(p, (0, -.679, h), Z, [(-.055, .034), (.018, .074), (.058, .084), (.058, .071),
                                       (.019, .062), (-.055, .026), (-.055, .034)], MOSS, 11)
            hoop(p, (0, -.679, h + .058), .081, .008, GOLD, 12, X, Y)
    pivot("Drip", (0, -.679, .854), "Frame")


def _vat(p: Part):
    c = V((0, -.561, 0))
    p.disk(c + Z * .058, Z, .396, .116, DARK, 22)
    for j in range(16):
        rows = []
        for a in ((j - .491) * tau / 16, (j + .491) * tau / 16):
            u = X * cos(a) + Y * sin(a)
            rows.append([c + u * r + Z * z for z, r in
                         ((.011, .407), (.076, .425), (.419, .448), (.743, .426),
                          (.771, .414), (.771, .373), (.029, .373))])
        p.skin(rows, (OAK, CHERRY, WOOD, CHERRY)[j % 4], soft=False)
    # Dark pitch under the narrow seams is continuous at all usable levels.
    tube(p, c, Z, [(.034, .393), (.768, .393), (.768, .375), (.034, .375), (.034, .393)], DARK, 32)
    for z, r in ((.109, .445), (.644, .45), (.744, .441)):
        ring(p, c + Z * z, Z, r, r - .028, .064 if z < .7 else .027, IRON if z < .7 else BRONZE, 24)
        for j in range(10):
            a = j * tau / 10
            u = X * cos(a) + Y * sin(a)
            if z < .7:
                stud(p, c + u * r + Z * z, .014, TRIM, u)
    for s in SIDES:
        p.disk(c + X * s * .449 + Z * .457, X, .058, .05, BRONZE)
        hoop(p, c + X * .478 * s + Z * .388, .079, .014, GOLD, 14, Y, Z)
    plank(p, (0, -.999, .365), (.131, .044, .375), TEAL, .014)
    for j in range(7):
        x = .044 if j % 3 else .01
        plank(p, (x * .5 - .014, -1.024, .226 + j * .047), (.105 - x, .012, .01), TRIM)
    p.disk((-.196, -.964, .248), -.413 * X - Y, .049, .077, BRONZE, 12)
    p.disk((-.217, -1.017, .248), -.413 * X - Y, .034, .064, IRON, 10)
    p.disk((-.233, -1.058, .248), Z, .024, .056, GOLD, 10)
    pivot("Water", (0, -.561, .437), "Frame")
    water = Part("Rainwater and chain ripples", "Water")
    rim = [c + .372 * (X * cos(a) + Y * sin(a)) for a in ((i - .5) * tau / 16 for i in range(16))]
    water.skin([[v + h * Z for v in rim] for h in (.423, .437)], "Glass_Cistern_367D8C", soft=False)
    for r in (.054, .137, .209):
        hoop(water, (0, -.679, .437), r, .003, TURQUOISE, 24, X, Y)


def rain_barrel():
    _gutter(Part("Cut eaves and verdigris gutter cups", "Frame"))
    _vat(Part("Half-barrel, scale and spigot", "Frame"))
