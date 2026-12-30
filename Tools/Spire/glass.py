"""A sighting telescope with a compass race, elevation cage and swept rain hood."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from fittings import BLACK, ring, tube
from joinery import (
    BRONZE, CHERRY, GOLD, IRON, LEATHER, PATINA, SEA, SIDES, SILVER, STEEL, TEAL, TRIM,
    braid, hoop, spindle, strut, stud,
)
from stone import FLAX, GLINT, SHALE

BASE = .817
AXIS = 1.411
CROWN = V((0, 0, AXIS))
BLUE = "Glass_Horizon_2E99AC"
WINE = "Paint_Crimson_C94325"


def _stand(p: Part):
    # The two front feet spread towards the sea. The eye end is open for the viewer.
    for i in range(3):
        angle = pi + tau / 3 * i
        u = X * sin(angle) + Y * cos(angle)
        v = V((-u.y, u.x, 0))
        shoe = u * .42
        p.disk(shoe + Z * .041, Z, .086, .082, SHALE, 10)
        p.disk(shoe + Z * .078, Z, .079, .044, GOLD, 11)
        strut(p, shoe + Z * .086, u * .112 + Z * .738, .104, .112, CHERRY, v)
        strut(p, shoe + Z * .086, u * .354 + Z * .225, .12, .125, SEA, v)
        strut(p, u * .148 + Z * .673, u * .096 + Z * .777, .154, .136, BRONZE, v)
        strut(p, u * .333 + Z * .278, Z * .291, .048, .037, STEEL, v)
        for hand in SIDES:
            stud(p, shoe + Z * .147 + hand * v * .064 - u * .023, .023, GOLD, hand * v)
    spindle(p, 0, 0, [(.203, .021), (.266, .091), (.304, .074), (.621, .053), (.671, .082)], IRON, 12)
    hoop(p, Z * .306, .157, .015, PATINA, 18, X, Y)
    for j in range(3):
        v = X * sin(tau * j / 3) + Y * cos(tau * j / 3)
        strut(p, Z * .274, Z * .306 + v * .164, .024, .019, BRONZE, Z)
    spindle(p, 0, 0, [(.64, .099), (.676, .196), (.732, .259), (.772, .267), (.786, .265)], SEA, 28)
    for h, r in ((.677, .19), (.724, .25), (.769, .265)):
        hoop(p, Z * h, r, .013, GOLD, 28, X, Y)
    for j in range(28):
        t = tau * j / 28
        u = X * cos(t) + Y * sin(t)
        strut(p, Z * .79 + u * .245, Z * .79 + u * (.194 if j % 7 == 0 else .218),
              .011, .013, TRIM if j % 7 else WINE, Z)
    p.disk(Z * .781, Z, .12, .069, BRONZE, 20)


def _head(yoke: Part):
    c = CROWN
    yoke.disk(Z * .855, Z, .203, .069, IRON, 20)
    yoke.disk(Z * .868, Z, .182, .053, GOLD, 20)
    yoke.disk(Z * .892, Z, .154, .039, PATINA, 16)
    strut(yoke, (0, -.123, .855), (0, -.325, .828), .052, .032, BRONZE)
    stud(yoke, (0, -.308, .85), .018, FLAX, Z)
    for s in SIDES:
        a = X * s
        yoke.sweep([Z * .872, Z * .904 + a * .166, Z * 1.044 + a * .264,
                    Z * 1.192 + a * .287, Z * 1.342 + a * .286],
                   [(.045, .057), (.061, .054), (.069, .043), (.059, .037), (.078, .043)], SEA, 10, 3, Y)
        yoke.sweep([Z * .887 + a * .073, Z * .909 + a * .214, Z * 1.044 + a * .301,
                    Z * 1.192 + a * .326, Z * 1.356 + a * .33], .013, GOLD, 7, 3, Y)
        ring(yoke, c + .286 * a, X, .104, .036, .089, BRONZE, 18)
        ring(yoke, c + .331 * a, X, .081, .036, .018, GOLD, 18)
        for j in range(7):
            angle = pi * (j / 9 + .167)
            u = Y * cos(angle) + Z * sin(angle)
            stud(yoke, c + a * .346 + .065 * u, .009, TRIM, a)


def _tube(lens: Part):
    c = CROWN
    lens.disk(c, X, .029, .764, STEEL, 12)
    for s in SIDES:
        v = X * s
        lens.disk(c + v * .368, X, .053, .031, SEA, 14)
        lens.disk(c + v * .392, X, .026, .025, TRIM, 8)
        lens.disk(c + v * .185, X, .066, .087, BRONZE, 14)
        strut(lens, c + v * .365, c + v * .365 + .098 * Z, .014, .022, WINE, v)
    # Draw tubes overlap inside the brass breech and narrow towards the rubber eyecup.
    for r, low, high, mat in ((.171, -.128, .362, SEA), (.156, .344, .568, BRONZE),
                              (.183, .547, .799, TEAL), (.129, -.332, -.108, PATINA),
                              (.092, -.474, -.317, BRONZE), (.068, -.625, -.423, IRON)):
        lens.disk(c - Y * ((low + high) * .5), Y, r, high - low, mat, 24)
        for y in (low + .017, high - .017):
            lens.disk(c - Y * y, Y, r + .013, .031, GOLD, 22)
    for y in (.179, .26, .486, .597, .643, -.284):
        r = .17 if y < .35 else .158 if y < .54 else .184
        if y < 0:
            r = .133
        hoop(lens, c - y * Y, r, .009, TRIM, 20)
    braid(lens, c + Y * .348, c + Y * .448, .094, .009, 6, LEATHER)
    for j in range(12):
        a = tau * j / 12
        u = X * cos(a) + Z * sin(a)
        strut(lens, c + .186 * u - .649 * Y, c + .186 * u - .795 * Y, .017, .013, GOLD, u)
    hood = [(.775, .184), (.784, .211), (.81, .217), (.847, .214), (.885, .243), (.942, .245),
            (.954, .232), (.954, .213), (.905, .209), (.833, .179), (.788, .166), (.775, .184)]
    tube(lens, c, -Y, hood, lambda i, j: GOLD if j in (1, 4, 5, 6) else BRONZE if j < 7 else BLACK, 32)
    lens.oval(c - .858 * Y, (.197, .046, .197), BLUE, 26, 11)
    lens.oval(c - .899 * Y - X * .047 + Z * .046, (.026, .006, .047), GLINT, 11, 6, (0, -.562, 0))
    lens.oval(c - .898 * Y - X * .091 - Z * .008, (.013, .006, .018), SILVER, 9, 5)
    for i in range(2):
        s = (.069, .523)[i]
        strut(lens, c - s * Y + Z * .149, c - s * Y + Z * .217, .047, .045, BRONZE)
        ring(lens, c - s * Y + Z * .241, Y, .039, .022, .035, GOLD, 10)
    tube(lens, c, Y, [(.586, .063), (.622, .079), (.647, .08), (.659, .071),
                      (.659, .048), (.606, .045), (.586, .063)], BLACK, 18)
    lens.disk(c + .638 * Y, Y, .047, .022, BLUE, 16)
    for j in (-1, 1):
        a = c + .671 * Y + .22 * j * X
        lens.sweep([c + j * X * .094 + .211 * Y, c + j * X * .187 + .439 * Y - .029 * Z,
                    a - Y * .05 - Z * .038, a - Z * .062, a - Z * .114],
                   [(.022, .027), (.019, .021), (.019, .021), (.019, .021), (.019, .022)],
                   BRONZE, 8, 2, X, power=.419)
        pivot("HandleR" if j > 0 else "HandleL", a - Z * .166, "Pitch")
        lens.disk(a - Z * .162, Z, .026, .143, LEATHER, 11)
        lens.disk(a - Z * .228, Z, .031, .025, GOLD, 9)
    pivot("Eye", c + Y * .717, "Pitch")
    pivot("Objective", c - Y * .963, "Pitch")


def watch_glass():
    _stand(Part("Tern-foot stand and azimuth scale", "Frame"))
    pivot("Yaw", Z * BASE, "Frame")
    _head(Part("Twin bearing forks and fixed marks", "Yaw"))
    pivot("Pitch", CROWN, "Yaw")
    _tube(Part("Extension tubes, dark eyecup and graduated brass hood", "Pitch"))
