"""Warm meals, dockside produce and salt-glazed crockery."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    AMBER, BRONZE, CHERRY, CLAY, CREAM, DARK, GLAZE, GOLD, HONEY, IRON, LEATHER,
    RUST, SEA, SIDES, SILVER, STEEL, TAR, TEAL, TRIM, WOOD,
    drawer, hoop, mould, plank, seven, spindle, stud,
)

CRUST = "Matte_Sourdough_C7732B"
CRUMB = "Matte_Sunrise_FFCE76"
FENNEL = "Matte_Fennel_72AC47"
PARSLEY = "Matte_Herb_35703D"
BERRY = "Matte_Cherry_E53619"
STEW = "Ceramic_Stock_E17828"
LEMON = "Matte_Lemon_FFC128"
TILE = "Tile_Tin_C32C23"
STONE = "Brick_Firebrick_8C5147"
SLATE = "Stone_SaltGrey_695459"
POT = "Brass_SpunCopper_B4542A"


def _greens(p: Part, c, radius, n=5):
    for j in range(n):
        a = tau * j / n + .74
        d = X * cos(a) + Y * sin(a)
        size = radius * (1 + .19 * sin(a * 3.71))
        start = V(c)
        pts = [start, start + (d * .59 + .32 * Z) * size, start + (d + .287 * Z) * size]
        p.sweep(pts, [(.0015, .001), (size * .235, .004), (.001, .001)],
                FENNEL if j % 2 else PARSLEY, 5, 2, d.cross(Z))


def _loaf(p: Part, c, s):
    c = V(c)
    p.oval(c, (.191 * s, .109 * s, .081 * s), CRUST, 13, 6, power=.8)
    for i in range(-1, 2):
        path = []
        for j in range(-2, 3):
            x = i * .071 + j * .01
            y = j * .035
            h = .0783 * max(.01, 1 - abs(x / .191) ** 2.5 - abs(y / .109) ** 2.5) ** .4
            path.append(c + V((x, y, h)) * s)
        p.sweep(path, [.002, .011 * s, .015 * s, .011 * s, .002], CRUMB, 6, 1)


def sea_supper():
    dish = Part("Salt-glazed bowl and gold rim", "Frame")
    spindle(dish, 0, 0, [(0, .086), (.011, .095), (.02, .096), (.036, .124),
                          (.094, .162), (.099, .157), (.092, .142), (.059, .128)], CLAY, 24)
    hoop(dish, Z * .091, .159, .007, GOLD, 24, X, Y)
    hoop(dish, Z * .067, .145, .008, GLAZE, 24, X, Y)
    pivot("Serving", (0, 0, .06), "Frame")
    broth = Part("Orange fish broth and dumplings", "Serving")
    broth.disk(Z * .068, Z, .143, .029, STEW, 20)
    for j in range(5):
        a = tau * j / 5
        c = V((.084 * cos(a), .086 * sin(a), .091))
        broth.oval(c, (.033, .031, .026), CRUMB if j % 2 else BERRY, 8, 4)
    _loaf(broth, (-.003, .021, .117), .546)
    _greens(broth, (.011, -.058, .116), .067)
    for j in range(7):
        angle = .515 * (j - 3)
        d = X * sin(angle) - Y * cos(angle)
        stud(dish, d * .138 + Z * .055, .008, GOLD if j != 6 else LEATHER, d)


def catch_board():
    p = Part("Salt-scored chopping block", "Frame")
    plank(p, (0, 0, .031), (.621, .383, .062), HONEY, .014)
    for x in (-.224, .224):
        plank(p, (x, .002, .031), (.038, .391, .06), CHERRY, .003)
    for i in range(8):
        p.sweep([(-.21 + i * .027, -.145, .061), (-.198 + i * .034, -.106, .063)],
                [.0014, .002], WOOD, 4, 1)
    fish = Part("Shore bream on the board", "Frame")
    fish.sweep([(-.273, -.017, .102), (-.194, -.017, .116), (-.093, -.017, .124),
                (.074, -.017, .106), (.143, -.017, .09)],
               [(.019, .011), (.066, .044), (.084, .065), (.056, .038), (.011, .012)],
               lambda i, j: SILVER if i in (4, 5, 6, 7, 8) else STEEL, 12, 2, Y)
    for s in SIDES:
        fish.sweep([(.12, -.017, .089), (.177, -.014 + s * .011, .087), (.217, -.017 + s * .058, .077)],
                   [(.011, .006), (.025, .01), (.006, .004)], GLAZE, 7, 2, Y)
    fish.disk((-.191, -.059, .152), Z, .014, .009, GOLD)
    fish.disk((-.191, -.061, .157), Z, .008, .006, IRON)
    fish.sweep([(-.137, -.097, .101), (-.151, -.094, .122), (-.137, -.076, .167),
                (-.121, -.055, .176)], .005, GOLD, 5, 2)
    fish.sweep([(-.124, -.088, .122), (-.089, -.116, .114), (-.05, -.121, .089)],
               [(.011, .004), (.021, .004), (.004, .004)], GLAZE, 7, 2, Z)
    for i in range(4):
        x = -.096 + i * .039
        fish.sweep([(x, -.068, .145 - .006 * i), (x + .013, -.02, .186 - .003 * i),
                    (x, .024, .154 - .006 * i)], .004, SILVER, 5, 2)
    for j in range(3):
        c = V((.189 + j * .034, -.129, .071 + j * .011))
        fish.disk(c, Z, .05, .018, LEMON, 13)
        fish.disk(c + Z * .009, Z, .042, .004, CRUMB, 13)
        for k in range(5):
            d = X * cos(tau * k / 5) + Y * sin(tau * k / 5)
            fish.sweep([c + Z * .012, c + Z * .012 + d * .041], .002, CREAM, 4, 1)
    _greens(fish, (-.211, -.11, .071), .075)
    pivot("Knife", (.194, .143, .088), "Frame")
    knife = Part("Short filleting blade", "Knife")
    knife.sweep([(.107, .137, .079), (-.058, .137, .08), (-.118, .153, .082)],
                [(.024, .009), (.02, .006), (.001, .001)], SILVER, 6, 1, Y)
    knife.sweep([(.099, .137, .083), (.267, .137, .083)], .021, DARK, 9, 1)
    knife.disk((.115, .137, .084), X, .032, .014, GOLD)
    for x in (.157, .227):
        stud(knife, (x, .137, .104), .005, TRIM, Z)


def _bottle(p: Part, x, y, base, s, mat):
    profile = [(0, .088), (.02, .108), (.074, .122), (.166, .108),
               (.199, .069), (.242, .067), (.254, .081), (.271, .075)]
    spindle(p, x, y, [(base + z * s, r * s) for z, r in profile], mat, 13)
    for z, r in ((.056, .12), (.182, .094)):
        hoop(p, (x, y, base + z * s), r * s, .008 * s, GOLD, 12, X, Y)
    p.disk((x, y, base + .277 * s), Z, .059 * s, .052 * s, WOOD, 9)
    stud(p, (x, y - .111 * s, base + .13 * s), .044 * s, CLAY if mat != CLAY else GLAZE)


def pantry_hutch():
    p = Part("Mess shelf with deep glazed back", "Frame")
    for z in (.056, 1.816):
        mould(p, 0, .029, z, 1.496, .52)
    for x in (-.687, .687):
        plank(p, (x, .016, .988), (.079, .461, 1.676), CHERRY)
        plank(p, (x, -.211, 1.27), (.084, .083, 1.122), WOOD, trim=GOLD)
    for j in range(-3, 4):
        plank(p, (j * .188, .219, .96), (.186, .048, 1.726), SEA if j % 2 else TEAL)
    for z in (.716, 1.356):
        plank(p, (0, -.031, z), (1.524, .629, .074), CHERRY, .012, trim=HONEY)
    for s in SIDES:
        drawer("BinL" if s < 0 else "BinR", (s * .324, -.182, .427), .635, .355, .481)
    jars = Part("Pickled kelp and salted citrus", "Frame")
    for j, mat in enumerate((CLAY, RUST, GLAZE, CLAY, RUST)):
        _bottle(jars, (j - 2) * .258, .044, 1.393, 1 + .179 * sin(7 * j), mat)
    _bottle(jars, -.485, -.109, .753, 1.12, GLAZE)
    _bottle(jars, -.238, -.032, .753, .777, RUST)
    bread = Part("Honey crusts", "Frame")
    plank(bread, (.301, -.122, .792), (.552, .411, .072), HONEY)
    for y in (-.176, .023):
        _loaf(bread, (.314, y, .891), .867)
    _loaf(bread, (.282, -.079, .999), .897)
    herbs = Part("Bundles of dried fennel", "Frame")
    for j in range(3):
        x = -.47 + j * .212
        hoop(herbs, (x, -.11, 1.286), .038, .007, BRONZE, 8)
        for i in range(5):
            d = V((sin(i * 2.41), cos(i * 2.41), 0))
            start = V((x, -.119, 1.272))
            herbs.sweep([start, start - Z * .091 + d * .024, start + d * .072 - Z * (.158 + i * .011)],
                        [.008, .027, .004], FENNEL if i % 2 else PARSLEY, 6, 2)
        herbs.disk((x, -.119, 1.242), Z, .032, .029, GOLD)
    seven(p, (0, -.285, 1.901), .083)


def pilot_stove():
    p = Part("Salt brick stove with arched firebox", "Frame")
    for j in range(4):
        for s in SIDES:
            x = s * .535
            plank(p, (x, 0, .144 + .167 * j), (.369, .776, .165), STONE if j % 2 else SLATE, .018)
            plank(p, (x, -.395, .144 + .167 * j), (.334, .032, .134), TEAL if j % 2 else SEA)
            stud(p, (x, -.418, .145 + .167 * j), .029)
    plank(p, (0, 0, .052), (1.516, .846, .104), SLATE, .021)
    plank(p, (0, .245, .36), (.801, .288, .69), TAR)
    for s in SIDES:
        plank(p, (s * .333, -.231, .213), (.174, .371, .228), SLATE, .01)
    for j in range(11):
        a = (j + .5) * tau / 22
        x, z = cos(a) * .334, .324 + sin(a) * .334
        plank(p, (x, -.231, z), (.173, .371, .101), BRONZE if j == 5 else SLATE, .011, (0, -a, 0))
    plank(p, (0, 0, .736), (1.493, .81, .111), IRON, .015, trim=GOLD)
    plank(p, (0, .334, .957), (1.41, .109, .34), TEAL, .018)
    seven(p, (0, .265, 1.008), .066)
    p.sweep([(-.69, .19, 1.19), (.69, .19, 1.19)], .019, GOLD, 10, 1)
    for s in SIDES:
        p.sweep([(.651 * s, .32, 1.041), (.651 * s, .32, 1.178), (.651 * s, .19, 1.19)], .024, GOLD, 8, 2)
    for j in (-1, 1):
        for k in range(2):
            x = j * (.424 + .128 * k)
            p.sweep([(x, .19, 1.203), (x, .09, .993)], .018, HONEY, 8, 1)
            p.oval((x, .082, .958), (.052, .021, .072), POT if k else STEEL, 9, 5)
    wood = Part("Blackened rowan", "Frame")
    pivot("Flames", (0, -.202, .148), "Frame")
    fire = Part("Glowing tongues", "Flames")
    for i in range(-2, 3):
        x = i * .111
        wood.sweep([(x, .119, .131), (x, -.347, .136)], .061, DARK, 8, 1)
        wood.disk((x, -.349, .136), Y, .044, .022, BRONZE, 8)
        fire.loft([(.149, .063, .033, x, -.185), (.238, .078, .069, x, -.207),
                   (.321, .044, .055, x + .032, -.195),
                   (.398 + .123 * cos(i), .004, .002, x - .027, -.192)], AMBER, 8, 2)
        fire.oval((x, -.242, .221), (.042, .054, .081), CRUMB, 7, 4)
    pot = Part("Hammered copper cauldron", "Frame")
    spindle(pot, 0, -.036, [(.789, .216), (.816, .244), (.942, .296),
                           (1.061, .261), (1.082, .265), (1.079, .242), (1.041, .23)], POT, 21)
    hoop(pot, (0, -.036, 1.069), .268, .023, GOLD, 21, X, Y)
    for s in SIDES:
        hoop(pot, (s * .302, -.033, .991), .066, .016, IRON, 13)
    pot.disk((0, -.036, 1.048), Z, .24, .022, STEW, 22)
    for j in range(8):
        a = tau * j / 8
        pot.oval((.158 * cos(a), -.036 + .14 * sin(a), 1.059), (.039, .036, .025),
                 FENNEL if j % 2 else CRUMB, 7, 4)
    pivot("Ladle", (0, -.036, 1.035), "Frame")
    spoon = Part("Stirring spoon", "Ladle")
    spoon.sweep([(.116, -.034, 1.045), (.259, -.078, 1.395)], [.017, .024], HONEY, 9, 1)
    spoon.oval((.112, -.033, 1.046), (.063, .05, .034), WOOD)
    spoon.oval((.262, -.081, 1.401), (.029, .024, .051), GOLD)
    _bottle(p, .516, -.225, .792, .84, CLAY)
    hoop(p, (-.494, -.194, .817), .115, .02, GLAZE, 14, X, Y)
    for i in range(3):
        p.oval((-.539 + .048 * i, -.185 - .036 * sin(i * 4), .846), (.053, .047, .044), BERRY, 10, 5)
