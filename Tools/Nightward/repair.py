"""Cell locksmith's tensioner. The drum, crank and handle share an open shaft."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from finish import RED, chip, key, spray
from fittings import BLACK, TIN, link, ring, worktop
from joinery import (
    BRONZE, CHERRY, CORD, GOLD, HONEY, IRON, LEATHER, PATINA, SEA, SIDES,
    STEEL, TEAL, TRIM, WOOD, braid, hoop, plank, spindle, strut, stud,
)
from stone import OAK, cut, dart


def _drive(p: Part):
    x, z = -.368, 1.173
    c = V((x, -.298, z))
    for y in (-.157, .285):
        plank(p, (x, y, .834), (.493, .103, .066), OAK)
        for s in SIDES:
            strut(p, (x + .176 * s, y, .849), (x + s * .035, y, z - .042),
                  .084, .079, STEEL, Y)
            stud(p, (x + s * .178, y, .872), .026, GOLD, Z)
        ring(p, (x, y, z), Y, .098, .038, .1, IRON)
        ring(p, (x, y - .042, z), Y, .069, .036, .033, GOLD)
    pivot("Wheel", c, "Frame")
    w = Part("Capstan and take-up reel", "Wheel")
    w.disk((x, .011, z), Y, .03, .69, TIN, 14)
    w.disk((x, .347, z), Y, .056, .023, BRONZE, 10)
    w.disk((x, .056, z), Y, .114, .263, CHERRY, 16)
    braid(w, (x, -.054, z), (x, .166, z), .121, .014, 8, CORD)
    for y in (-.079, .19):
        w.disk((x, y, z), Y, .16, .021, SEA, 18)
        hoop(w, (x, y, z), .157, .009, GOLD, 18)
    ring(w, c, -Y, .29, .233, .058, PATINA, 32)
    for y in (-.026, .026):
        hoop(w, c + y * Y, .278, .008, GOLD, 32)
    w.disk(c, Y, .074, .079, BRONZE, 16)
    w.disk(c - .043 * Y, Y, .053, .019, STEEL, 10)
    w.disk(c - .06 * Y, Y, .033, .023, TRIM, 6)
    for i in range(8):
        t = tau * i / 8
        u = X * sin(t) + Z * cos(t)
        v = X * cos(t) - Z * sin(t)
        w.sweep([c + u * .055, c + u * .172 + .026 * v, c + .246 * u],
                [(.03, .032), (.017, .017), (.026, .033)], BRONZE, 8, 3, Y)
        stud(w, c + .256 * u - .032 * Y, .013, TRIM if i != 0 else RED)
    handle = c + Z * .254
    w.disk(handle - .099 * Y, Y, .021, .189, STEEL, 10)
    w.disk(handle - .124 * Y, Y, .032, .119, WOOD, 10)
    for y in (.059, .183):
        w.disk(handle - Y * y, Y, .035, .016, GOLD, 12)
    braid(w, handle - .079 * Y, handle - .163 * Y, .032, .004, 6, LEATHER)
    pivot("Grip", handle - .123 * Y, "Wheel")


def _tools(p: Part):
    for x in (.083, .797):
        plank(p, (x, .331, 1.135), (.082, .087, .663), OAK)
        stud(p, (x, .33, 1.474), .027, GOLD, Z)
    for j in range(4):
        plank(p, (.439, .273, 1.021 + .117 * j), (.817, .052, .116), TEAL if j != 2 else SEA)
    plank(p, (.439, .271, 1.457), (.863, .126, .052), CHERRY, .009, trim=GOLD)
    for x in (.164, .371, .559, .706):
        p.disk((x, .208, 1.357), Y, .012, .139, STEEL, 8)
        stud(p, (x, .141, 1.357), .018, GOLD)
        hoop(p, (x, .181, 1.33), .037, .009, BRONZE, 12)
    # Keyhole scraper with split jaws and a stepped file.
    x = .164
    cut(p, [(x + u, z) for u, z in ((-.019, 1.31), (-.017, 1.119), (-.062, 1.082),
        (-.065, 1.015), (-.049, .997), (-.035, 1.06), (.032, 1.06), (.041, .998),
        (.064, 1.011), (.061, 1.082), (.018, 1.119), (.021, 1.31))], .026, TIN, y=.181)
    plank(p, (x, .18, 1.196), (.054, .041, .132), LEATHER)
    spindle(p, .371, .181, [(1.021, .017), (1.195, .025), (1.204, .018),
                           (1.225, .026), (1.31, .021)], lambda i, j: TIN if not j else HONEY, 7)
    for j in range(6):
        p.disk((.371, .181, 1.054 + j * .024), Z, .024, .009, IRON, 8)
    for s in SIDES:
        start = V((.559 + .024 * s, .181, 1.314))
        p.sweep([start, (.559, .181, 1.171), (.559 - s * .072, .181, 1.064),
                 (.559 - s * .048, .181, .993)], [.011, .016, .012, .003], STEEL, 8, 3, Y)
    stud(p, (.559, .163, 1.171), .024, TRIM)
    for j in range(5):
        link(p, (.706, .181, 1.254 - j * .06), X if j % 2 else Y, Z, .023, TIN)
    chip(p, (.268, .246, 1.362), .118)
    plank(p, (.467, -.159, .829), (.664, .359, .051), OAK)
    plank(p, (.467, -.159, .86), (.604, .303, .016), BLACK)
    key(p, (.212, -.09, .881), .326)
    key(p, (.224, -.216, .879), .265)
    for i in range(2):
        x = .618 + .083 * i
        ring(p, (x, -.088, .88), Z, .039, .021, .022, TIN, 12)
        plank(p, (x, -.216, .884), (.043, .128, .031), BRONZE)
        stud(p, (x, -.171, .905), .015, TRIM, Z)
    pivot("Blanks", (.391, -.177, .87), "Frame")


def winch_bench():
    p = worktop(1.882, .856, .804, 0, "Cradle bed and workbench")
    _drive(p)
    _tools(Part("Filing tools, pins and the two uncut keys", "Frame"))
    spray(p, (-.323, -.428, .761), .28)
    chip(p, (.39, -.429, .772), .264)
    for s in SIDES:
        dart(p, (s * .724, .764), .061, .067, GOLD, -.429, .009)
