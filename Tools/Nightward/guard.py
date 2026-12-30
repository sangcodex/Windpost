"""The harbour warden's chart of the night watch and a reversible tide timer."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from finish import IVORY, PAPER, RED, chip, spray
from fittings import ring, turn_key, worktop
from joinery import (
    BRONZE, CHERRY, CLOTH, CREAM, GOLD, HONEY, IRON, PATINA, SEA, SIDES, SILVER, STEEL, TEAL, TRIM,
    WOOD, hoop, plank, rose, spindle, stud,
)
from stone import FOAM, OAK, dart


def _arms(p: Part):
    for x in (.379, 1.083):
        plank(p, (x, .381, 1.291), (.071, .086, 1.041), OAK)
        p.disk((x, .381, 1.806), Z, .051, .036, GOLD, 8)
    for z in (.882, 1.577):
        plank(p, (.731, .372, z), (.777, .059, .109), WOOD)
    for i in range(4):
        x = .483 + .166 * i
        h = 2.037 + .037 * (i % 2)
        for z in (.88, 1.577):
            plank(p, (x, .324, z), (.046, .099, .038), IRON)
            ring(p, (x, .277, z), Z, .052, .029, .049, BRONZE, 10)
        spindle(p, x, .277, [(.834, .029), (.882, .024), (h - .032, .019)], CHERRY, 9)
        for z in (.935, 1.717, h - .104):
            p.disk((x, .277, z), Z, .026, .023, STEEL, 8)
        spindle(p, x, .277, [(h - .071, .031), (h - .033, .031), (h, .018)], PATINA, 9)
        p.sweep([(x, .277, h - .018), (x, .277, h + .054), (x, .277, h + .103), (x, .277, h + .299)],
                [(.019, .014), (.062, .028), (.048, .024), (.0019, .0019)],
                lambda j, k: SILVER if j in (0, 3) else STEEL, 4, 1, X, soft=False)
        dart(p, (x, h + .07), .022, .081, GOLD, .244, .01)
        for j in range(2):
            q = V((x + .023 * (2 * j - 1), .259, h - .062))
            p.sweep([q, q - Y * .027 - Z * .069, q + X * .022 - Y * .024 - Z * (.179 + .027 * j)],
                    [(.009, .006), (.024, .008), (.004, .003)], CLOTH if i in (0, 3) else TEAL, 8, 2, X)


def _roster(p: Part):
    for s in SIDES:
        x = -.421 + .602 * s
        plank(p, (x, .367, 1.085), (.061, .089, .533), CHERRY)
        stud(p, (x, .32, 1.277), .022, GOLD)
    plank(p, (-.421, .366, 1.354), (1.273, .105, .254), WOOD)
    plank(p, (-.421, .312, 1.354), (1.188, .029, .207), SEA)
    plank(p, (-.421, .374, 1.497), (1.34, .144, .06), CHERRY, .011, trim=GOLD)
    for i in range(7):
        x = -.889 + .154 * i
        z = 1.332
        dart(p, (x, z), .122, .144, BRONZE, .276, .027)
        p.disk((x, .299, z + .074), Y, .012, .071, GOLD, 8)
        stud(p, (x, .262, z + .074), .017, TRIM)
        p.disk((x, .258, z), Y, .038, .016, TEAL if i != 6 else CLOTH, 11)
        for j in range(1 + i % 3):
            u = .019 * (j - (i % 3) / 2)
            plank(p, (x + u, .246, z), (.009, .008, .031), TRIM, .002)
    for i in range(3):
        x = -.364 + i * .159
        p.disk((x, .346, 1.24), Y, .01, .184, STEEL, 8)
        turn_key(p, (x, .267, 1.203), .88 + i * .134)
        stud(p, (x, .254, 1.24), .017, TRIM)
    chip(p, (-.688, .294, 1.268), .117)
    pivot("Keys", (-.205, .267, 1.119), "Frame")


def _sand(p: Part):
    c = V((-.836, -.114, 1.09))
    p.disk((c.x, c.y, .86), Z, .203, .047, SEA, 18)
    hoop(p, (c.x, c.y, .879), .174, .009, GOLD, 18, X, Y)
    for s in SIDES:
        x = c.x + .165 * s
        spindle(p, x, c.y, [(.871, .026), (.94, .018), (1.059, .023), (1.112, .029)], WOOD, 10)
        p.disk((x, c.y, 1.091), X, .039, .041, BRONZE, 11)
        p.disk((x, c.y, 1.09), X, .012, .137, STEEL, 9)
        stud(p, (x + .027 * s, c.y, 1.09), .018, TRIM, s * X)
    pivot("Hourglass", c, "Frame")
    k = Part("Reversible sand timer and cage", "Hourglass")
    for s in SIDES:
        ring(k, c + s * .103 * X, X, .031, .014, .023, GOLD, 12)
        k.sweep([c + s * .103 * X + Z * .021, c + s * .089 * X + Z * .089, c + s * .084 * X + Z * .142],
                .008, PATINA, 8, 2)
        k.sweep([c + s * .103 * X - Z * .021, c + s * .089 * X - Z * .089, c + s * .084 * X - Z * .142],
                .008, PATINA, 8, 2)
        k.disk(c + s * .151 * Z, Z, .113, .026, GOLD, 15)
        k.disk(c + s * .172 * Z, Z, .093, .018, OAK, 15)
        hoop(k, c + s * .178 * Z, .073, .006, TRIM, 14, X, Y)
    glass = "Glass_Shore_3C7781"
    spindle(k, c.x, c.y, [(1.09 + h, r) for h, r in
            ((-.14, .078), (-.113, .082), (-.074, .067), (-.022, .022), (.0, .016), (.022, .022),
             (.093, .081), (.134, .083), (.143, .08))],
             lambda i, j: CREAM if j in (0, 1, 2, 7) else glass, 16)
    k.sweep([c - Y * .079 - Z * .114, c - Y * .045 - Z * .045, c - Y * .019,
             c - Y * .044 + Z * .047, c - Y * .088 + Z * .113], .003, HONEY, 5, 2)
    for j in (-1, 1):
        k.sweep([c + X * j * .043 - Y * .073 + Z * .106, c + X * j * .027 - Y * .053 + Z * .066],
                [.006, .002], FOAM, 6, 1)


def _chart(p: Part):
    c = V((.145, -.103, .849))
    plank(p, c, (1.119, .574, .018), PAPER, .006)
    plank(p, c + Z * .012, (1.029, .518, .011), TEAL, .003)
    for s in SIDES:
        x = c.x + .567 * s
        p.disk((x, c.y, .878), Y, .042, .597, PAPER, 12)
        for t in SIDES:
            p.disk((x, c.y + t * .302, .878), Y, .023, .029, WOOD, 9)
    island = [(cos(i * tau / 24), sin(i * tau / 24)) for i in range(24)]
    for j, (dx, dy, scale) in enumerate(((-.187, .071, .198), (.28, -.137, .122), (.352, .101, .052))):
        coast = [V((c.x + dx, c.y + dy, .863)) + scale * (X * x + Y * y * .629)
                 * (.97 + .124 * cos(i * 3 + j) + .091 * sin(i * 4 + j)) for i, (x, y) in enumerate(island)]
        p.skin([coast, [a + Z * .009 for a in coast]], HONEY, soft=False)
        p.rim([v + Z * .009 for v in coast], .006, CREAM, 5)
    for i in range(6):
        x = -.184 + i * .065
        y = -.165 + .011 * cos(i)
        plank(p, (x, y, .877), (.038, .106, .021), OAK)
        stud(p, (x, y - .036, .892), .01, TRIM, Z)
    for i in range(7):
        p.disk((.041 + i * .072, -.29 + .036 * i, .864), Z, .009, .008, TRIM if i != 6 else RED, 7)
    for x in (-.099, -.027):
        spindle(p, x, -.024, [(.87, .027), (.911, .027), (.958, .004)],
                lambda i, j: IVORY if not j else RED, 8)
    rose(p, (.511, .029, .87), .102, Z)
    pivot("Map", c + .026 * Z, "Frame")


def gate_desk():
    desk = worktop(2.368, .916, .839, 0, "Guard desk, knee bay and worn stretcher")
    _sand(desk)
    _chart(Part("Relief chart of the lost landing", "Frame"))
    _arms(Part("Four sheathed socket spears", "Frame"))
    _roster(Part("Seven reversible shift tags and three jail keys", "Frame"))
    plank(desk, (.947, -.11, .891), (.206, .284, .105), WOOD, .014)
    for j in range(3):
        y = -.184 + j * .067
        plank(desk, (.947, y, .954), (.14, .051, .029), CHERRY if j == 2 else GOLD)
    spray(desk, (.753, -.411, .705), .274)
