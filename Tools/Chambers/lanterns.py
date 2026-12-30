"""The ferrier's work mirror and paired lamps, one of them without a flame."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from ceremony import tongue
from finish import BONE, IVORY, JET, OAK, RED, SALT, SURF, VELVET, chip
from joinery import (
    BRONZE, CHERRY, CORD, DARK, GOLD, SEA, SIDES, STEEL, TEAL,
    TRIM, WOOD, carving, handle, hoop, panel, plank, seven, spindle, strut, stud,
)
from regalia import bird
from stone import FLAX, GLINT, cut, dart

TOP = .762
GLASS = "Glass_TinFoil_80B9C9"
GLEAM = "Paint_WindowLight_D8FFF2"
COPPER = "Brass_SpunBrass_D98E46"
FIR = "Paint_BoatFir_1C6166"


def _chest():
    p = Part("Curved chest, salt worn rails and brass pulls", "Frame")
    for s in SIDES:
        x = s * .719
        for t in SIDES:
            y = t * .239
            spindle(p, x, y, [(0, .062), (.037, .081), (.096, .05),
                              (.136, .081), (.177, .069)], WOOD, 9)
            p.disk((x, y, .113), Z, .072, .023, GOLD, 10)
        plank(p, (x, .014, .413), (.108, .587, .551), SEA)
        plank(p, (x, -.284, .414), (.118, .057, .501), CHERRY)
        for z in (.261, .564):
            dart(p, (x, z), .085, .127, GOLD, -.317)
        chip(p, (x, -.314, .396), .064, SALT)
        panel(p, (.323 * s, -.263, .405), .628, .421, FIR)
        carving(p, (.323 * s, -.324, .346), .197, .134)
        handle(p, (.323 * s, -.321, .48), .048)
    plank(p, (0, .262, .45), (1.431, .074, .549), OAK)
    plank(p, (0, .013, .163), (1.605, .647, .073), WOOD, .011)
    plank(p, (0, .013, .611), (1.552, .631, .061), OAK)
    plank(p, (0, .029, .665), (1.639, .662, .052), GOLD)
    plank(p, (0, 0, .715), (1.727, .763, .086), DARK, .011)
    plank(p, (0, 0, .749), (1.66, .701, .026), CHERRY, .006)
    chip(p, (-.51, -.383, .739), .162)
    seven(p, (0, -.386, .713), .069)


def _mirror():
    p = Part("Turned mirror standards", "Frame")
    c = V((0, .21, 1.414))
    for s in SIDES:
        x = .453 * s
        spindle(p, x, .21, [(TOP, .084), (.811, .086), (.852, .052), (1.351, .039),
                             (1.416, .061), (1.483, .049), (1.537, .029)], WOOD, 10)
        for z, r in ((.826, .072), (1.334, .047), (1.486, .05)):
            p.disk((x, .21, z), Z, r, .027, GOLD, 10)
        p.disk(c + X * x, X, .041, .167, BRONZE, 10)
        stud(p, c + X * s * .513, .036, GOLD, X)
        stud(p, (x, .21, 1.551), .051, TEAL, Z)
    pivot("Mirror", c, "Frame")
    p = Part("Oval silvered mirror with split window highlights", "Mirror")
    profile = ((.06, .344, .467), (.031, .374, .497), (-.031, .374, .497),
               (-.057, .351, .469), (-.061, .329, .441), (-.049, .3, .413))
    rows = [ellipse(c + y * Y, (rx, rz), 36, X, Z) for y, rx, rz in profile]
    p.skin(rows, lambda i, j: (OAK, CHERRY, GOLD, FIR, GLASS)[j], soft=False)
    for row, mat in ((rows[1], BRONZE), (rows[3], GOLD), (rows[4], TRIM)):
        p.rim(row, .012, mat, 6)
    for j in range(14):
        a = tau * j / 14
        stud(p, c + V((.338 * sin(a), -.069, .456 * cos(a))), .012, TRIM)
    for x, z, w, h in ((-.093, 1.541, .057, .349), (-.164, 1.523, .021, .311),
                        (.114, 1.34, .071, .37), (.189, 1.339, .023, .244)):
        x1, x2 = x - .27 * h, x + .27 * h
        cut(p, [(x1 - w / 2, z - h / 2), (x1 + w / 2, z - h / 2),
                (x2 + w / 2, z + h / 2), (x2 - w / 2, z + h / 2)], .006,
            GLEAM if w < .05 else SURF, y=.157)
    bird(p, (.0, .146, 1.792), .127, 1, IVORY)
    strut(p, c - .187 * X + .066 * Y, c + .187 * X + .066 * Y, .043, .067, DARK, Y)
    for s in SIDES:
        stud(p, c + .154 * s * X + .091 * Y, .024, TRIM, Y)


def _lamp(s):
    x, y = s * .608, -.085
    p = Part("The home lamp" if s > 0 else "The passenger lamp", "Frame")
    spindle(p, x, y, [(TOP, .122), (.786, .146), (.807, .132), (.822, .076),
                      (.847, .103), (.873, .117), (.884, .056)], BRONZE, 12)
    hoop(p, (x, y, .799), .143, .009, GOLD, 14, X, Y)
    for t in SIDES:
        p.sweep([(x + t * a, y, z) for a, z in ((.095, .814), (.148, .886), (.162, .98),
                                                  (.138, 1.058), (.097, 1.108))],
                [(.021, .034), (.028, .036), (.019, .028), (.018, .02), (.012, .021)],
                TEAL if s > 0 else STEEL, 7, 2, X)
        p.sweep([(x + t * a, y + b, z) for a, b, z in
                 ((.021, -.088, .866), (.118, -.082, .954), (.084, -.056, 1.092))],
                .008, GOLD, 6, 2, X)
        stud(p, (x + .143 * t, y - .035, .936), .021, GOLD)
    spindle(p, x, y, [(1.082, .124), (1.109, .141), (1.132, .118),
                      (1.166, .064), (1.172, .036), (1.191, .032)], FIR, 12)
    hoop(p, (x, y, 1.109), .137, .009, TRIM, 12, X, Y)
    hoop(p, (x, y, 1.231), .055, .011, GOLD, 14)
    p.disk((x, y, .885), Z, .052, .03, COPPER, 10)
    p.sweep([(x, y, .888), (x, y, .952)], .012, JET, 7, 1)
    if s > 0:
        pivot("Flame", (x, y, .905), "Frame")
        fire = Part("One wick kept lit", "Flame")
        tongue(fire, (x, y, .903), .171, .061, FLAX)
        tongue(fire, (x + .009, y - .027, .905), .104, .038, GLINT, -1)
    else:
        pivot("Wick", (x, y, .905), "Frame")
        # One missing panel, a copper stitch, and a tied loop waiting for the ferrier.
        for j in range(4):
            path = [(x + .132, y - .029, .993 + j * .011),
                    (x + .149, y - .031, 1.003 + j * .011),
                    (x + .167, y - .018, 1.008 + j * .011)]
            p.sweep(path, .004, COPPER, 5, 1, Y)


def _mending_box():
    p = Part("Lined lamp repair case, nippers and spare oil", "Frame")
    plank(p, (0, -.191, .786), (.731, .293, .048), OAK, .009)
    plank(p, (0, -.191, .808), (.685, .251, .019), VELVET)
    for s in SIDES:
        plank(p, (.35 * s, -.191, .837), (.031, .291, .117), CHERRY)
        plank(p, (0, -.191 + .13 * s, .835), (.688, .027, .117), CHERRY)
        plank(p, (.13 * s, -.191, .831), (.019, .232, .092), OAK)
        p.disk((s * .231, -.043, .9), X, .022, .104, BRONZE, 8)
    for j in range(3):
        c = V((-.232, -.191, .825 + j * .013))
        hoop(p, c, .081 - .004 * j, .009, CORD, 14, X, Y)
    for s in SIDES:
        line = [(-.086, -.191 + .063 * s, .834), (.029, -.191, .835), (.079, -.191 - .032 * s, .836),
                (.102, -.191 - .017 * s, .838)]
        p.sweep(line, [.016, .019, .011, .004], STEEL, 6, 1, Z)
        p.sweep(line[:2], [.017, .009], RED, 6, 1, Z)
    stud(p, (.029, -.191, .849), .016, TRIM, Z)
    for j in range(2):
        hoop(p, (.239, -.245 + .106 * j, .829), .043, .011, GOLD, 12, X, Y)
    pivot("Lid", (0, -.043, .9), "Frame")
    lid = Part("Two terns inside the lid", "Lid")
    plank(lid, (0, -.191, .921), (.746, .304, .048), FIR, .009)
    for s in SIDES:
        plank(lid, (s * .311, -.191, .921), (.033, .31, .053), BRONZE)
        for t in SIDES:
            stud(lid, (s * .311, -.191 + .095 * t, .948), .014, GOLD, Z)
        # Fold an inlay from the front plane onto the underside of the lid.
        start = len(lid.verts)
        bird(lid, (s * .129, 0, 0), .204, s, BONE)
        for i in range(start, len(lid.verts)):
            x, y, z = lid.verts[i]
            lid.verts[i] = (x, -.191 - z, .895 + y)
    hoop(lid, (0, -.191, .947), .084, .007, TRIM, 16, X, Y)
    stud(lid, (0, -.191, .951), .042, SURF, Z)
    plank(lid, (0, -.348, .898), (.079, .022, .088), GOLD)
    stud(lid, (0, -.362, .886), .017, BRONZE)


def ferry_mirror():
    _chest()
    _mirror()
    for s in SIDES:
        _lamp(s)
    _mending_box()
