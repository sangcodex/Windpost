"""A telescoping portcullis and counterweighted goods lift, in metres."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from joinery import (
    BRONZE, CHERRY, CORD, DARK, GOLD, IRON, PATINA, SEA, SIDES, STEEL,
    TEAL, TRIM, WOOD, braid, hoop, plank, rose, seven, strut, stud,
)
from stone import CHALK, CHIPS, GLINT, SHALE, dart, salt_line


def _portcullis(name, y, bottom, top):
    pivot(name, (0, y, bottom), "Frame")
    frame = Part("Forged grille " + name, name)
    for j in range(-5, 6):
        x = j * .208
        strut(frame, (x, y, bottom + .019), (x, y, top - .012), .061, .066, IRON)
        if name == "Gate":
            for t in SIDES:
                dart(frame, (x, bottom + .238), .108, .206, STEEL, y + .032 * t, .021)
        else:
            dart(frame, (x, top - .24), .081, .158, BRONZE, y, .08)
    for z in (bottom + .062, top - .063):
        plank(frame, (0, y, z), (2.319, .104, .122), STEEL, .011)
        for t in SIDES:
            for i in (-5, -3, -1, 1, 3, 5):
                stud(frame, (i * .208, y + .052 * t, z), .024, GOLD, Y)
    h = (bottom + top) * .5
    for s in SIDES:
        plank(frame, (s * 1.13, y, h), (.076, .129, top - bottom), PATINA, .009)
    if name == "Gate":
        for t in SIDES:
            path = [(i * .132, y + .047 * t, h + .109 * sin(i * .795)) for i in range(-8, 9)]
            frame.sweep(path, .029, BRONZE, 6, 2, Y)
            if t < 0:
                rose(frame, (0, y - .063, h), .21)
            else:
                frame.disk((0, y + .071, h), Y, .144, .019, TEAL, 13)
                dart(frame, (0, h), .119, .235, GOLD, y + .082, .012)
    else:
        for s in SIDES:
            for t in SIDES:
                strut(frame, (s * 1.069, y + t * .032, bottom + .121),
                      (0, y + t * .032, top - .123), .037, .074, PATINA, Y)
        frame.disk((0, y, h), Y, .152, .08, GOLD, 14)
        for t in SIDES:
            frame.disk((0, y + .037 * t, h), Y, .123, .023, SEA, 14)
            dart(frame, (0, h), .104, .192, TRIM, y + .045 * t, .024)
            stud(frame, (0, y + .061 * t, h), .029, GLINT, Y)


def cell_gate():
    pillars = Part("Salt-worn guide pillars", "Frame")
    for s in SIDES:
        x = s * 1.506
        for i in range(6):
            plank(pillars, (x, 0, .23 + i * .452), (.533, .557, .447), CHIPS[(i + s) % 6], .023)
        plank(pillars, (x, 0, .117), (.588, .683, .234), SHALE, .018)
        for z in (.258, 2.396):
            plank(pillars, (x, 0, z), (.561, .628, .074), BRONZE, .017)
        for t in SIDES:
            plank(pillars, (s * 1.188, t * .24, 1.38), (.123, .106, 2.76), IRON, .017)
            strut(pillars, (s * 1.244, t * .238, 2.278), (s * .892, t * .238, 2.686),
                  .101, .123, CHALK, Y)
            for i in range(6):
                z = .449 + i * .318
                stud(pillars, (s * 1.186, t * .296, z), .037, TRIM, Y)
                plank(pillars, (x, t * .288, z), (.233 if i % 2 else .129, .042, .035), BRONZE)
            salt_line(pillars, x, t * .278, 1.58, .477)
        plank(pillars, (s * 1.214, 0, 1.417), (.084, .433, 2.834), STEEL)
    cap = Part("Split guide slot and family seal", "Frame")
    for t in SIDES:
        plank(cap, (0, t * .281, 2.803), (3.6, .137, .394), SHALE, .021)
        plank(cap, (0, t * .318, 2.801), (3.449, .051, .281), SEA)
        for z in (2.645, 2.95):
            plank(cap, (0, t * .331, z), (3.477, .038, .041), GOLD)
        for i in range(-3, 4):
            x = i * .341
            dart(cap, (x, 2.802), .192 if i else .301, .23, GLINT if i == 0 else BRONZE,
                 .349 * t, .031)
            stud(cap, (x, .366 * t, 2.802), .036, TRIM, Y)
        for s in SIDES:
            plank(cap, (s * 1.518, t * .331, 2.751), (.438, .093, .424), CHALK, .023)
            rose(cap, (s * 1.518, t * .381, 2.754), .174, Y * t)
    _portcullis("Gate", -.095, .013, 1.27)
    _portcullis("Upper", .095, 1.218, 2.503)


def _gear(p, c, teeth, radius, phase, hue):
    """Straight-cut open spur wheel in the YZ plane, with an X axle."""
    for j in range(teeth):
        edge = []
        for u, dr in ((-.324, -.028), (-.147, .022), (.147, .022), (.324, -.028)):
            a = tau * (j + u + phase) / teeth
            edge.append(c + (Y * cos(a) + Z * sin(a)) * (radius + dr))
        p.skin([[v + X * dx for v in edge] for dx in (-.036, .036)], hue, soft=False)
    profile = ((radius - .067, -.042), (radius - .022, -.042), (radius - .022, .042),
               (radius - .067, .042), (radius - .067, -.042))
    p.skin([ellipse(c + X * dx, (r, r), teeth * 2, Y, Z) for r, dx in profile],
           hue, cap=False, soft=False)
    for j in range(teeth // 4):
        a = tau * j / (teeth // 4)
        d = Y * cos(a) + Z * sin(a)
        strut(p, c, c + d * (radius - .043), .054, .043, hue, X)
        stud(p, c + d * (radius - .047) - X * .043, .017, TRIM, X)
    p.disk(c, X, .071, .118, IRON, 12)
    p.disk(c - X * .059, X, .049, .029, GOLD, 8)


def _platform():
    pivot("Platform", (0, 0, .152), "Frame")
    p = Part("Seven deck planks and strapped oak subframe", "Platform")
    for j in range(-3, 4):
        x = j * .267
        plank(p, (x, 0, .106), (.262, 1.802, .092), CHERRY if j % 2 else WOOD, .009)
        for s in SIDES:
            stud(p, (x, .777 * s, .153), .018, GOLD, Z)
    for s in SIDES:
        plank(p, (s * .954, 0, .092), (.072, 1.86, .119), TEAL)
        plank(p, (0, s * .768, .039), (1.977, .175, .075), IRON)
        plank(p, (0, s * .892, .102), (1.975, .036, .097), STEEL)
        strut(p, (s * .798, -.783, .047), (-s * .798, .783, .047), .048, .063, BRONZE, Z)
        for t in SIDES:
            plank(p, (s * .906, t * .688, .302), (.101, .104, .312), TEAL)
            stud(p, (s * .963, t * .687, .352), .031, GOLD, X)
        plank(p, (s * .904, 0, .432), (.104, 1.491, .094), EDGE, .011)
        plank(p, (s * .904, -.031, .471), (.133, .186, .099), BRONZE)
        strut(p, (s * .826, -.031, .467), (s * .912, -.031, .467), .091, .101, BRONZE, Y)
        hoop(p, (s * .819, -.031, .536), .046, .014, GOLD, 12)
        plank(p, (s * .914, -.031, .276), (.094, .135, .216), IRON)
    plank(p, (0, .689, .431), (1.818, .096, .098), EDGE)
    plank(p, (0, -.908, .098), (.681, .015, .103), SEA)
    seven(p, (0, -.916, .099), .069)


EDGE = "Wood_Grain_BF7644"


def _transmission():
    axle = V((0, .19, 2.886))
    pivot("Drum", axle, "Frame")
    drum = Part("Helical winding drum and spur wheel", "Drum")
    drum.sweep([axle - X * 1.193, axle + X * 1.166], .081, IRON, 12, 1)
    drum.sweep([axle - X * .961, axle + X * .962], .191, WOOD, 20, 1)
    for s in SIDES:
        for x in (.638, .942):
            drum.disk(axle + s * x * X, X, .259, .039, BRONZE, 18)
        a = axle + s * .677 * X
        b = axle + s * .899 * X
        braid(drum, a, b, .197, .024, 5.1, CORD, Y)
        drum.disk(axle + s * .588 * X, X, .209, .061, TEAL, 18)
    drum.disk(axle + X * 1.113, X, .194, .066, BRONZE, 16)
    hoop(drum, axle + X * 1.113, .202, .021, CORD, 19, Y, Z)
    _gear(drum, axle - X * 1.176, 24, .324, 0, GOLD)
    pinion = axle - X * 1.176 - Z * .486
    pivot("Pinion", pinion, "Frame")
    cog = Part("Reduction pinion", "Pinion")
    _gear(cog, pinion, 12, .162, .5, PATINA)
    cog.sweep([pinion - X * .083, pinion + X * .165], .036, IRON, 8, 1)
    pivot("Ropes", (0, -.031, 2.886), "Frame")
    fall = Part("Two straight falls to platform bails", "Ropes")
    for s in SIDES:
        fall.sweep([(s * .819, -.031, 2.886), (s * .819, -.031, .57)], .024, CORD, 8, 1)
    pivot("ReturnRope", (1.113, .411, 2.886), "Frame")
    line = Part("Counterweight fall", "ReturnRope")
    line.sweep([(1.113, .411, 2.886), (1.113, .411, -2.514)], .021, CORD, 8, 1)
    pivot("Weight", (1.113, .411, -2.514), "Frame")
    mass = Part("Laminated iron weights", "Weight")
    for i in range(6):
        plank(mass, (1.113, .411, -2.612 - .113 * i), (.164, .221, .109),
              IRON if i % 2 else STEEL)
    for z in (-2.536, -3.251):
        plank(mass, (1.113, .411, z), (.179, .241, .059), GOLD)
    for s in SIDES:
        strut(mass, (1.113, .411 + s * .119, -2.536), (1.113, .411 + s * .119, -3.239),
              .069, .033, BRONZE)
    pivot("Brake", (-1.073, -.681, 1.235), "Frame")
    lever = Part("Offset ratchet and safety lever", "Brake")
    c = V((-1.073, -.681, 1.235))
    lever.sweep([c, c - .094 * Y + .056 * Z, c - .127 * Y + .326 * Z],
                [.042, .039, .026], GOLD, 9, 1, X)
    lever.sweep([c - .121 * Y + .249 * Z, c - .134 * Y + .447 * Z], .048, TEAL, 10, 1)
    lever.disk(c - .133 * Y + .443 * Z, Z, .049, .034, TRIM, 10)


def repair_shaft():
    timber = Part("Kitchen guides and footings", "Frame")
    for s in SIDES:
        x = s * 1.078
        for t in SIDES:
            y = t * .693
            plank(timber, (x, y, -.271), (.154, .129, 7.418), DARK, .014)
            plank(timber, (x, y + t * .069, -.182), (.106, .028, 7.091), WOOD)
            for z in (-3.897, -.328, .223, 1.942, 3.257):
                plank(timber, (s * 1.094, y, z), (.186, .179, .143), STEEL)
                stud(timber, (s * 1.191, y, z), .027, GOLD, X)
                stud(timber, (s * 1.001, y, z), .017, GOLD, X)
            stud(timber, (x, y + t * .089, 1.942), .034, GOLD, Y)
        for z in (-3.858, -.283, .412, 2.047, 3.366):
            if s < 0 or z > 3:
                plank(timber, (x, 0, z), (.114, 1.497, .126), WOOD)
            else:
                # Leave the counterweight and its return rope an unobstructed channel.
                plank(timber, (x, -.257, z), (.114, .983, .126), WOOD)
                plank(timber, (x, .669, z), (.114, .159, .126), WOOD)
        for z in (-3.025, -1.774, .721):
            strut(timber, (x, -.654, z - .279), (x, -.082, z + .577), .079, .079, CHERRY)
        timber.sweep([(x, -.031, -3.991), (x, -.031, 3.335)], .049, BRONZE, 10, 1)
        plank(timber, (s * 1.025, .19, 2.836), (.117, .17, 1.006), PITCH, .012)
        for z in (2.405, 2.886):
            timber.disk((s * 1.021, .19, z), X, .104, .105, STEEL, 12)
        strut(timber, (s * 1.068, -.691, 2.429), (s * .383, -.691, 3.313), .091, .097, EDGE, Y)
        plank(timber, (s * .946, -.691, 3.337), (.189, .213, .277), IRON)
        stud(timber, (s * .946, -.809, 3.332), .044, TRIM)
    for s in SIDES:
        plank(timber, (0, s * .692, 3.387), (2.477, .167, .214), WOOD, .018)
        plank(timber, (0, s * .702, 3.493), (2.419, .199, .054), TEAL, .008)
    plank(timber, (0, -.786, 3.393), (1.418, .039, .153), SEA)
    seven(timber, (0, -.814, 3.393), .119)
    for s in SIDES:
        dart(timber, (s * .578, 3.398), .083, .109, GOLD, -.813)
    for y in (.254, .57):
        timber.sweep([(1.115, y, -3.852), (1.115, y, 3.368)], .014, PATINA, 6, 1)
    timber.disk((-1.071, -.787, 1.235), Y, .134, .089, BRONZE, 12)
    timber.disk((-1.071, -.837, 1.235), Y, .087, .032, SEA, 12)
    stud(timber, (-1.071, -.859, 1.235), .043, GOLD)
    _platform()
    _transmission()


PITCH = "Wood_Pitch_352531"
