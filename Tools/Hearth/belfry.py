"""Movement pivots for the seven-light clock, bronze bell and ferry lamp."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    AMBER, BRONZE, CHERRY, CORD, CREAM, DARK, GOLD, HONEY, IRON, LEATHER,
    MINT, PATINA, SEA, SIDES, STEEL, TEAL, TRIM,
    WOOD, hoop, mould, panel, plank, rose, seven, spindle, strut, stud,
)


def harbor_bell():
    p = Part("Wedged belfry frame", "Frame")
    for s in SIDES:
        x = .708 * s
        plank(p, (x, 0, .089), (.327, 1.314, .178), DARK, .024, trim=GOLD)
        plank(p, (x, 0, 1.023), (.208, .246, 1.924), WOOD, .019)
        for t in SIDES:
            strut(p, (x, t * .529, .149), (x, t * .053, 1.268), .144, .177, CHERRY)
            stud(p, (x, t * .573, .215), .033, GOLD, Y)
        for z in (.188, 1.294, 1.881):
            plank(p, (x, 0, z), (.236, .276, .106), PATINA, .017, trim=GOLD)
        p.disk((x + .106 * s, 0, 1.602), X, .151, .065, GOLD, 16)
        p.disk((x + .142 * s, 0, 1.602), X, .113, .039, STEEL, 12)
        strut(p, (x, 0, 1.686), (x * .512, 0, 1.973), .131, .098, TEAL, Y)
    plank(p, (0, 0, 2), (1.912, .299, .173), WOOD, .02, trim=HONEY)
    plank(p, (0, -.149, 2), (1.598, .04, .097), SEA, .01)
    seven(p, (0, -.181, 2.003), .113)
    pivot("Yoke", (0, 0, 1.602), "Frame")
    yoke = Part("Shouldered headstock and gudgeons", "Yoke")
    yoke.sweep([(-.903, 0, 1.602), (1.049, 0, 1.602)], .079, IRON, 16, 1)
    plank(yoke, (0, 0, 1.596), (1.021, .222, .198), CHERRY, .018)
    for s in SIDES:
        plank(yoke, (.18 * s, 0, 1.537), (.081, .23, .344), IRON, .012)
        stud(yoke, (.18 * s, -.12, 1.588), .021, GOLD)
    body = Part("Hollow bronze bell and sound bow", "Yoke")
    silhouette = [(.376, .477), (.395, .523), (.468, .541), (.505, .501), (.538, .469),
                  (.678, .394), (.897, .326), (1.168, .297), (1.283, .273),
                  (1.341, .189), (1.367, .078), (1.288, .078), (1.268, .168),
                  (1.21, .221), (1.074, .247), (.806, .292), (.621, .35),
                  (.461, .425), (.381, .45), (.376, .477)]
    body.loft([(z, r, r) for z, r in silhouette], BRONZE, 32, cap=False)
    for z, r, thickness, mat in ((.422, .533, .019, GOLD), (.517, .495, .019, GOLD),
                                  (.663, .412, .016, PATINA), (.833, .352, .013, GOLD),
                                  (1.129, .302, .013, GOLD), (1.195, .299, .018, PATINA)):
        hoop(body, Z * z, r, thickness, mat, 30, X, Y)
    for j in range(16):
        a = tau * j / 16
        d = X * sin(a) - Y * cos(a)
        body.sweep([d * .406 + .679 * Z, d * .386 + .723 * Z,
                    d * .37 + .789 * Z], [.009, .026, .009], GOLD, 5, 1)
    rose(body, (0, -.346, .973), .158)
    stud(body, (0, .316, .987), .079, PATINA, Y)
    pivot("Clapper", (0, 0, 1.298), "Yoke")
    tongue = Part("Cast iron tongue", "Clapper")
    tongue.sweep([(0, 0, 1.351), (0, 0, .367)], .044, IRON, 12, 1)
    tongue.oval((0, 0, .404), (.103, .103, .139), STEEL, 14, 7)
    tongue.disk(Z * .4, Z, .111, .042, GOLD)
    hoop(tongue, (0, 0, .222), .067, .013, BRONZE, 14)
    spindle(body, 0, 0, [(1.303, .164), (1.344, .218), (1.471, .117), (1.501, .108)], GOLD, 18)
    wheel = Part("Rope wheel", "Yoke")
    ctr = V((1.037, 0, 1.602))
    hoop(wheel, ctr, .356, .043, TEAL, 24, Y, Z)
    hoop(wheel, ctr + X * .036, .356, .013, GOLD, 24, Y, Z)
    wheel.disk(ctr, X, .09, .146, GOLD)
    for j in range(6):
        strut(wheel, ctr, ctr + (Y * cos(j * tau / 6) + Z * sin(j * tau / 6)) * .344, .05, .056, HONEY)


def watch_clock():
    case = Part("Clock case and open pendulum bay", "Frame")
    for z in (.046, 1.334):
        mould(case, 0, 0, z, .802, .474)
    panel(case, (0, .177, .717), .692, 1.103, SEA)
    for s in SIDES:
        x = .323 * s
        plank(case, (x, 0, .776), (.09, .392, 1.243), WOOD)
        spindle(case, x, -.205, [(.136, .072), (.224, .06), (.292, .048), (1.178, .048),
                                 (1.272, .062), (1.354, .058)], TEAL)
        for z in (.183, .289, 1.213, 1.308):
            case.disk((x, -.205, z), Z, .069, .037, GOLD, 11)
        plank(case, (s * .408, 0, 1.551), (.081, .322, .39), CHERRY)
        stud(case, (.411 * s, -.196, 1.649), .038)
    c = V((0, -.188, 1.825))
    case.disk(c + Y * .226, Y, .477, .359, WOOD, 36)
    case.disk(c + Y * .073, Y, .446, .169, TEAL, 36)
    case.disk(c - Y * .001, Y, .387, .076, CREAM, 36)
    hoop(case, c - Y * .046, .385, .024, GOLD, 36)
    hoop(case, c - Y * .043, .253, .008, BRONZE, 36)
    rose(case, c - Y * .043, .235)
    for j in range(60):
        a = tau * j / 60
        d = X * sin(a) + Z * cos(a)
        end = c + d * .354 - Y * .046
        if j % 5:
            case.sweep([end - d * .024, end], .006, BRONZE, 4, 1)
        else:
            strut(case, end - d * .073, end, .013, .028, SEA, Y)
            if j == 35:
                stud(case, end - d * .089 - Y * .006, .026, LEATHER)
    case.disk(c - Y * .116, Y, .039, .082, GOLD)
    case.oval((0, -.188, 2.285), (.081, .076, .103), PATINA, 12, 7)
    for name, offset, reach, angle, metal in (("Hour", .086, .218, -.91, SEA),
                                               ("Minute", .111, .331, 1.034, IRON)):
        start = c - Y * offset
        pivot(name, start, "Frame")
        hand = Part("Escapement " + name, name)
        d = X * sin(angle) + Z * cos(angle)
        hand.sweep([start - d * .071, start + d * .033, start + d * reach * .779, start + d * reach],
                   [(.007, .016), (.008, .014), (.009, .032), (.004, .001)], metal, 6, 1, Y)
    stud(case, c - Y * .158, .031, MINT)
    seven(case, (0, -.284, 1.417), .068)
    pivot("Pendulum", (0, -.095, 1.324), "Frame")
    pend = Part("Tide-weighed brass pendulum", "Pendulum")
    pend.sweep([(0, -.095, 1.324), (0, -.095, .363)], .024, BRONZE, 8, 1)
    pend.disk((0, -.094, .441), Y, .156, .079, GOLD, 20)
    rose(pend, (0, -.137, .441), .136)
    for s in SIDES:
        x = .178 * s
        z = .778 if s > 0 else .686
        case.sweep([(x, .04, 1.342), (x, .04, z)], .009, CORD, 6, 1)
        spindle(case, x, .04, [(z - .034, .011), (z, .049), (z + .156, .049), (z + .184, .012)], GOLD, 11)


def beacon_lamp():
    p = Part("Brass lamp foot and vented hood", "Frame")
    spindle(p, 0, 0, [(0, .122), (.021, .153), (.043, .152), (.073, .112),
                       (.081, .136), (.104, .138)], BRONZE, 14)
    spindle(p, 0, 0, [(.362, .17), (.384, .169), (.401, .134), (.472, .081),
                       (.491, .061), (.522, .064)], TEAL, 14)
    for z, r in ((.037, .151), (.098, .141), (.378, .172), (.477, .076), (.52, .067)):
        hoop(p, Z * z, r, .009, GOLD, 14, X, Y)
    for j in range(7):
        angle = tau * j / 7 + .441
        d = X * sin(angle) - Y * cos(angle)
        p.sweep([d * .127 + Z * .09, d * .149 + Z * .368], .014, PATINA, 7, 1)
        stud(p, d * .143 + Z * .082, .014, MINT if j == 6 else TRIM, d)
        stud(p, d * .063 + Z * .499, .012, IRON, d)
    pivot("Bail", (0, 0, .466), "Frame")
    grip = Part("Swing handle bound in cord", "Bail")
    arc = []
    for i in range(17):
        t = (i / 16 - .5) * tau * .5
        arc.append((.141 * sin(t), 0, .466 + .231 * cos(t)))
    grip.sweep(arc, .013, GOLD, 8, 1)
    grip.sweep(arc[5:12], .022, LEATHER, 8, 1)
    for s in SIDES:
        p.disk((.104 * s, 0, .466), X, .028, .106, GOLD)
    p.disk(Z * .129, Z, .062, .062, GOLD)
    pivot("Flame", (0, 0, .138), "Frame")
    flame = Part("Beacon flame", "Flame")
    flame.loft([(.143, .024, .023), (.198, .065, .06), (.249, .043, .041, .009),
                (.317, .004, .003, -.017)], AMBER, 10, 2)
