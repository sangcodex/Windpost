"""Mess hall and guest quarters. Front is the foot of the bed."""
from __future__ import annotations

from math import cos, sin

from atelier import Part, V, X, Y, Z, ellipse, pivot
from joinery import (
    BRONZE, CHERRY, CLOTH, CORD, CREAM, DARK, GOLD, HONEY, LEATHER, NAVY, OCEAN,
    SAGE, SEA, SIDES, SUEDE, TEAL, TRIM, WINE, WOOD,
    carving, drawer, handle, hoop, mould, panel, plank, rose, seven, spindle, strut, stud,
)


def _cushion(p: Part, center, radii, mat, trim=CREAM):
    x, y, z = center
    rx, ry, rz = radii
    p.oval(center, radii, mat, 20, 7, power=.4)
    p.rim(ellipse((x, y, z), (rx, ry), 24, power=.4), .006, trim, 5)


def _leg(p: Part, x, y, height):
    spindle(p, x, y, [(0, .041), (.04, .046), (.066, .04), (.085, .029),
                       (height - .12, .036), (height - .072, .055), (height, .048)], WOOD, 9)
    for z in (.026, height - .069):
        p.disk((x, y, z), Z, .055 if z > .1 else .046, .024, GOLD, 9)


def lamp_chair():
    p = Part("Splayed legs and pierced back", "Frame")
    for x in (-.209, .209):
        for y in (-.188, .188):
            _leg(p, x, y, .341)
        plank(p, (x, 0, .201), (.033, .374, .042), CHERRY)
        strut(p, (x, .188, .35), (x * 1.12, .246, 1.071), .081, .07, WOOD)
        p.disk((x * 1.12, .246, 1.072), Z, .049, .042, GOLD, 9)
        p.oval((x * 1.12, .246, 1.11), (.038, .038, .051), TEAL, 9, 5)
    plank(p, (0, 0, .201), (.412, .038, .041), DARK)
    plank(p, (0, 0, .365), (.539, .489, .079), CHERRY, .018, trim=GOLD)
    seven(p, (0, -.246, .363), .045)
    for x in (-.126, 0, .126):
        strut(p, (x, .189, .415), (x * 1.08, .237, .943), .088 if x == 0 else .039, .036, TEAL)
    crown = [(x * .24, .225, .893 + .122 * (1 - x * x)) for x in (-1, -.68, 0, .68, 1)]
    p.sweep(crown, [(.038, .068)] * 5, CHERRY, 8, 2, Y, power=.32)
    p.sweep([V(c) + V((0, -.036, .045)) for c in crown], .008, GOLD, 5, 2)
    carving(p, (0, .172, .824), .181, .104)
    rose(p, (0, .164, .927), .108)
    velvet = Part("Buttoned red velvet", "Frame")
    _cushion(velvet, (0, -.024, .421), (.257, .211, .051), CLOTH)
    for s in SIDES:
        stud(velvet, (s * .1, -.03, .472), .013, WINE, Z)
    pivot("Seat", (0, -.031, .465), "Frame")


def strait_table():
    p = Part("Trestles and locking wedges", "Frame")
    for s in SIDES:
        x = s * .829
        plank(p, (x, 0, .059), (.216, .91, .118), DARK, .024, trim=HONEY)
        plank(p, (x, 0, .16), (.165, .73, .088), CHERRY, .021)
        for t in SIDES:
            strut(p, (x, t * .242, .148), (x, t * .141, .709), .158, .141, TEAL)
            strut(p, (x, t * .129, .384), (x, t * .38, .703), .082, .087, WOOD)
            stud(p, (x + s * .082, t * .197, .358), .024, GOLD, X)
        plank(p, (x, 0, .678), (.171, .941, .122), CHERRY, .015)
        plank(p, (x + .181 * s, 0, .322), (.044, .09, .245), GOLD, .01, (0, .074 * s, 0))
    plank(p, (0, 0, .313), (2.139, .165, .118), WOOD, .011)
    for s in SIDES:
        plank(p, (0, s * .437, .683), (1.62, .069, .107), SEA, .011)
        for j in (-1, 0, 1):
            for t in SIDES:
                stud(p, (.539 * j + t * .229, s * .472, .682), .02, GOLD, Y)
    for j in range(5):
        beam = Part("Chestnut slab " + str(j + 1), "Frame")
        plank(beam, (0, .209 * (j - 2), .787), (2.228, .205, .102), CHERRY if j % 2 else WOOD, .013)
    for s in SIDES:
        plank(p, (s * 1.167, 0, .787), (.113, 1.05, .102), HONEY, .014)
        for t in SIDES:
            stud(p, (1.17 * s, .427 * t, .837), .019, GOLD, Z)
    runner = Part("Woven sea runners", "Frame")
    for x in (-.852, .852):
        path = [(x, -.538, .481), (x, -.539, .807), (x, -.501, .848),
                (x, .501, .848), (x, .539, .807), (x, .538, .481)]
        runner.sweep(path, [(.111, .007)] * 6, OCEAN, 8, 1, X, power=.18)
        for s in SIDES:
            runner.sweep([V(c) + X * (s * .077) for c in path], .009, CREAM, 5, 1)
            for i in range(7):
                y = s * .538
                runner.sweep([(x + i * .03 - .09, y, .49), (x + i * .03 - .09, y, .426)], .009, CREAM, 5, 1)
        rose(runner, (x, -.55, .599), .083)
    pivot("Top", (0, 0, .838), "Frame")


def cabin_settle():
    p = Part("Carved window settle", "Frame")
    for s in SIDES:
        x = s * .815
        for t in SIDES:
            _leg(p, x, .247 * t, .312)
            strut(p, (x, .247 * t, .31), (x, .261 * t, .658), .095, .088, CHERRY)
        plank(p, (x, 0, .649), (.131, .681, .076), WOOD, .018, trim=GOLD)
        stud(p, (x, -.337, .648), .023, TRIM)
    plank(p, (0, 0, .316), (1.78, .625, .124), WOOD, .018, trim=HONEY)
    plank(p, (0, -.309, .308), (1.56, .032, .067), SEA)
    seven(p, (0, -.334, .302), .075)
    plank(p, (0, .262, .647), (1.7, .076, .615), TEAL, .01, ( -.08, 0, 0))
    plank(p, (0, .291, .963), (1.79, .096, .088), CHERRY, .015, trim=GOLD)
    soft = Part("Box-pleat velvet and buttons", "Frame")
    for s in SIDES:
        x = s * .378
        _cushion(soft, (x, -.05, .428), (.377, .279, .076), OCEAN)
        _cushion(soft, (x, .168, .709), (.377, .092, .209), SAGE, OCEAN)
        for t in SIDES:
            stud(soft, (x + t * .162, .076, .707), .016, BRONZE)
        pivot("SeatL" if s < 0 else "SeatR", (x, -.108, .495), "Frame")
        soft.oval((s * .646, -.035, .589), (.103, .218, .105), CLOTH, 12, 7)
        stud(soft, (s * .646, -.252, .589), .021)


def tidemark_bed():
    p = Part("Pennant bedstead", "Frame")
    for s in SIDES:
        x = s * .575
        plank(p, (x, 0, .322), (.083, 2.064, .247), CHERRY, .014, trim=GOLD)
        for y, h in ((.986, 1.199), (-.986, .689)):
            plank(p, (x, y, h / 2), (.112, .112, h), WOOD, .017)
            for t in (.071, h - .022):
                plank(p, (x, y, t), (.133, .133, .07), GOLD, .013)
            spindle(p, x, y, [(h, .046), (h + .058, .071), (h + .13, .017)], TEAL, 9)
            p.disk((x, y, h + .059), Z, .069, .016, TRIM)
    plank(p, (0, 0, .345), (1.16, 2.025, .123), DARK)
    panel(p, (0, -.988, .451), 1.072, .397, SEA)
    carving(p, (0, -1.054, .471), .435, .145)
    seven(p, (0, -1.051, .364), .049)
    for i in range(-4, 5):
        h = 1.196 - .0095 * i * i
        plank(p, (i * .114, .99, (h + .33) / 2), (.111, .076, h - .33), TEAL if i % 2 else SEA)
    p.sweep([(.135 * i, .989, 1.18 - .0094 * i * i) for i in range(-4, 5)],
            [(.069, .07)] * 9, CHERRY, 8, 2, Y, power=.34)
    rose(p, (0, .918, .973), .192)
    soft = Part("Saltwashed sheets", "Frame")
    _cushion(soft, (0, 0, .47), (.582, .951, .128), CREAM, CORD)
    # A single bolster under the sleeping hunter. The hair rests at 0.772 m.
    _cushion(soft, (0, .543, .684), (.542, .282, .102), CREAM, GOLD)
    for s in SIDES:
        _cushion(soft, (s * .483, .546, .69), (.061, .267, .102), TEAL, GOLD)
    quilt = Part("Quilt folded back over hem", "Frame")
    rows = []
    edge = [(-.62, .365), (-.624, .534), (-.592, .612), (-.524, .642)]
    edge += [(x * .059, .651) for x in range(-8, 9)]
    edge += [(-x, z) for x, z in edge[3::-1]]
    for j in range(22):
        y = -.886 + .062 * j
        rows.append([V((x, y + .007 * sin(x * 11 + y), z + .009 * sin(y * 19 + x * 4) + .006 * cos(21 * x)))
                     for x, z in edge])
    def patch(i, j):
        if j in (1, 3, 18):
            return CREAM
        if j in (2, 17):
            return SAGE
        return TEAL if ((i + 1) // 4 + j // 4) % 2 else OCEAN
    quilt.skin(rows, patch, closed=False, cap=False)
    for row in (rows[0], rows[-1]):
        quilt.sweep(row, .008, CREAM, 5, 1)
    for i in (0, -1):
        quilt.sweep([row[i] for row in rows], .009, CREAM, 5, 1)
    _cushion(soft, (0, .376, .663), (.617, .078, .05), CLOTH)
    pivot("Rest", (0, .023, .659), "Frame")


def port_wardrobe():
    p = Part("Dovetailed wardrobe", "Frame")
    for x in (-.554, .554):
        for y in (-.235, .235):
            plank(p, (x, y, .088), (.124, .132, .176), DARK, .018)
        plank(p, (x * 1.075, .04, 1.082), (.084, .581, 1.727), CHERRY, .016)
    for z in (.142, 1.913):
        mould(p, 0, .003, z, 1.287, .686)
    plank(p, (0, .321, 1.033), (1.168, .047, 1.748), DARK)
    for z in (.249, .487, 1.567):
        plank(p, (0, .018, z), (1.123, .597, .047), WOOD)
    drawer("Drawer", (0, -.289, .367), 1.121, .516, .204)
    p.sweep([(-.566, 0, 1.452), (.566, 0, 1.452)], .023, GOLD, 10, 1)
    clothes = Part("Seven coats and folded wool", "Frame")
    for j, mat in enumerate((NAVY, CLOTH, SAGE, SEA, CLOTH, OCEAN, CREAM)):
        x = (j - 3) * .144
        hoop(clothes, (x, 0, 1.428), .045, .008, GOLD, 10, Y, Z)
        clothes.loft([(.571 + .026 * cos(j * 8), .078, .214, x), (1.265, .053, .142, x),
                      (1.357, .059, .212, x), (1.402, .038, .056, x)], mat, 10, power=.58)
    for s in SIDES:
        for j in range(3):
            _cushion(clothes, (s * .261, .011, 1.647 + .091 * j), (.244, .212, .052), CREAM if j % 2 else SAGE, GOLD)
        joint = "DoorL" if s < 0 else "DoorR"
        pivot(joint, (.556 * s, -.314, 1.21), "Frame")
        door = Part("Painted doors " + joint, joint)
        x = s * .278
        panel(door, (x, -.294, 1.19), .549, 1.367, TEAL)
        panel(door, (x, -.344, 1.361), .362, .773, SEA)
        rose(door, (x, -.393, 1.412), .172)
        handle(door, (s * .101, -.356, 1.018), .043)
        for z in (.718, 1.692):
            plank(door, (x * 1.77, -.361, z), (.192, .025, .042), BRONZE)
            door.disk((s * .556, -.351, z), Z, .027, .11, GOLD)
        carving(door, (x, -.355, .777), .185, .108)


def sail_chest():
    p = Part("Oak battens over pitch lining", "Frame")
    for s in SIDES:
        plank(p, (s * .387, 0, .047), (.144, .554, .094), WOOD, .011)
        plank(p, (s * .462, 0, .246), (.068, .5, .335), WOOD)
        plank(p, (0, s * .261, .248), (.974, .051, .351), CHERRY)
    plank(p, (0, 0, .13), (.922, .521, .088), DARK)
    for z in (.111, .396):
        for s in SIDES:
            plank(p, (0, .268 * s, z), (1.016, .065, .049), TEAL, .008)
            plank(p, (.472 * s, 0, z), (.068, .481, .049), TEAL, .008)
    pivot("Lid", (0, .274, .431), "Frame")
    lid = Part("Arched lid with leather stays", "Lid")
    path = [(-.273, .437), (-.263, .502), (-.194, .556), (-.107, .591), (0, .601),
            (.107, .591), (.194, .556), (.263, .502), (.273, .437)]
    lid.sweep([(0, y, z) for y, z in path], [(.493, .029)] * len(path), CHERRY, 8, 1, X, power=.13)
    for s in SIDES:
        plank(p, (.335 * s, -.292, .242), (.078, .03, .336), SUEDE)
        for z in (.144, .226, .33):
            stud(p, (.335 * s, -.311, z))
        lid.sweep([(.335 * s, y * 1.091, z + .018) for y, z in path], [(.045, .023)] * len(path), LEATHER, 8, 1, X, power=.4)
        lid.sweep([(.486 * s, y, z + .018) for y, z in path], [(.024, .029)] * len(path), GOLD, 8, 1, X)
        lid.sweep([(.461 * s, y, .431 + (z - .431) * .5) for y, z in path[1:-1]],
                  [(.031, .007 + (z - .431) * .46) for y, z in path[1:-1]], TEAL, 8, 1, X, power=.22)
    panel(p, (0, -.276, .243), .376, .205, SEA)
    seven(p, (0, -.336, .217), .039)
    plank(lid, (0, -.305, .419), (.128, .063, .168), GOLD)
    rose(lid, (0, -.344, .425), .076)
    for i in range(-2, 3):
        spindle(p, i * .137, .032, [(.166, .063), (.238, .063)], GOLD, 8)
