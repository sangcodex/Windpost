"""Reed and bronze tackle, a willow funnel trap and a weighted lifting net."""
from __future__ import annotations

from math import cos, pi, sin, tau

import geo
from geo import UP, V, X, Y, ball, beam, bezier, block, pipe, place, ring, rod, turned
from nautical import CORD, HEMP, TWINE, WICKER, disk, rivet, wrap
from palette import BRASS, BRONZE, CEDAR, DARK_GOLD, GOLD, OAK, OXIDE, PINE

from hardware import CLAY, INK, JADE, OIL, SEA, SHELL, emblem


def _banded_cork(center: V, axis: V, size: float) -> None:
    turned(center, [(-.89*size, .34*size), (-.62*size, .57*size), (.62*size, .57*size),
                    (.89*size, .34*size)], CLAY, 8, axis)
    disk(center, axis, .583*size, .672*size, SHELL, 8)


def trap() -> None:
    with place((0, .011, -.0046)):
        _basket()


def _basket() -> None:
    def contour(t: float, angle: float, lift: float = 0) -> V:
        r = .328+.063*sin(pi*t)-.128*t*t+lift
        return V((r*cos(angle), .844*r*sin(angle), .021+.436*t))
    with block("Willow funnel"):
        for j in range(22):
            pipe([contour(k/7, tau*j/22) for k in range(8)], .008, geo.pick(WICKER), 5)
        for j in range(13):
            t = j/12
            cord = [contour(t, tau*k/22, .007 if (j+k)%2 else -.007) for k in range(22)]
            pipe(cord, .007 if 1 < j < 11 else .011, geo.pick(WICKER), 5, True)
        for ang in range(10):
            t = ang*tau/20
            for offset in (-1, 1):
                p = V((.303*offset*cos(t), .261*offset*sin(t), .016))
                rod(UP*.017, p, .012, CEDAR, 5)
        for j in range(1, 6):
            pipe([V((.055*j*cos(k*tau/19), .048*j*sin(k*tau/19), .021)) for k in range(19)],
                 .008, HEMP, 4, True)
        for j in range(16):
            p = contour(1, tau*j/16)
            rod(p, p*.44+UP*.037, .009, SEA, 6)
        ring(UP*.239, .084, .011, BRASS, UP, 16)
        for t in (.109, .821):
            pipe([contour(t, tau*k/28, .019) for k in range(28)], .012, JADE, 6, True)
    with block("Hauling bridle"):
        for sign in (-1, 1):
            p = contour(.8, pi if sign < 0 else 0)
            ring(p, .036, .008, BRASS, Y, 13, 5)
            pipe(bezier(p, p+UP*.168, (.13*sign, 0, .738), (0, 0, .729), 10), .012, TWINE)
        wrap(UP*.709, X, .026, 5, .109, .011, HEMP)
        ring(UP*.759, .034, .009, BRASS, Y, 12, 5)
        _banded_cork(V((-.226, -.193, .37)), UP, .096)
        _banded_cork(V((.226, .193, .37)), UP, .096)
    emblem((0, -.326, .205), .074)
    geo.locator("Hitch", (0, 0, .785))


def net() -> None:
    """Suspend a diamond-mesh net between two stakes with corks and a weighted foot rope."""
    def sample(u: float, v: float) -> V:
        slack = sin(pi*u)
        return V((1.82*(u-.5), .105*slack*(sin(pi*v)-.34), .137+.814*v-.111*slack))
    with block("Seine supports"):
        for side in (-1, 1):
            p = X*side*.921
            turned(p, [(0, .031), (.149, .044), (1.094, .044), (1.126, .03)], CEDAR, 10)
            disk(p+UP*1.061, UP, .049, .116, SEA)
            disk(p+UP*1.12, UP, .053, .021, BRASS)
            for h in (.135, .951):
                wrap(p+UP*h, UP, .048, 5, .088, .0092, TWINE)
        for v in (0, 1):
            pipe([sample(k/30, v) for k in range(31)], .014, CORD, 6)
        for j in range(11):
            u = (j+.5)/11
            _banded_cork(sample(u, 1), X, .072)
            disk(sample(u, 0), X, .022, .065, OXIDE, 7)
    with block("Knotted mesh"):
        for direction in (1, -1):
            for j in range(-9, 21):
                points = []
                for k in range(11):
                    u = (j+k)/20
                    if 0 <= u <= 1:
                        p = sample(u, .1*k if direction == 1 else 1-.1*k)
                        points.append(p+.003*Y*direction)
                if len(points) > 1:
                    pipe(points, .005, HEMP if direction == 1 else TWINE, 4)
        for j in range(1, 10):
            for k in range(1, 5):
                disk(sample(j*.1, k*.2), Y, .012, .014, SEA, 5)
    geo.locator("Line", sample(.5, 1))


def bobber() -> None:
    with block("Water bell"):
        turned((0, 0, 0), [(-.096, .009), (-.062, .017), (-.039, .044), (-.012, .052),
                           (.025, .047), (.058, .03), (.064, .017)], CLAY, 14)
        turned((0, 0, 0), [(-.013, .0525), (.012, .0512), (.022, .048)], SHELL, 14)
        disk(UP*.05, UP, .037, .007, GOLD, 12)
        rod(UP*.057, UP*.152, .008, INK, 9)
        turned((0, 0, 0), [(.104, .018), (.125, .011), (.129, .007)], BRASS)
        ball(UP*.15, .014, OIL, 10, 6)
        ring(UP*-.104, .014, .003, BRASS, Y, 10, 4)
    geo.locator("Line", UP*.154)


def reel_rod() -> None:
    def cane(t: float) -> V:
        return V((0, -.231*t**3, .191+1.743*t))
    def guide(t: float) -> V:
        return cane(t)-Y*(.039-.022*t)
    with block("Segmented cane"):
        for j in range(4):
            pts = [cane(j*.25+k/32) for k in range(9)]
            pipe(pts, [.018-.012*(j*.25+k/32) for k in range(9)], PINE if j%2 else OAK, 12)
            for k, color in [(0, BRASS), (1, SEA)]:
                disk(pts[k], pts[2]-pts[0], .022-.003*j, .046, color)
        rod(UP*-.282, UP*.194, .022, CEDAR, 12)
        for j in [-1, 1]:
            disk(UP*(j*.107), UP, .028, .022, GOLD)
        wrap((0, 0, 0), UP, .022, 11, .191, .009, "Leather_935232")
        turned((0, 0, 0), [(-.314, .011), (-.289, .037), (-.235, .031), (-.219, .025)], SEA)
        disk(-UP*.281, UP, .039, .009, DARK_GOLD)
        for t in [0, .24, .49, .69, .862, 1]:
            r = .017-.009*t
            rod(cane(t), guide(t)+Y*r, .004, BRONZE)
            ring(guide(t), r, .003, GOLD, UP, 13, 5)
        pipe([guide(i/30) for i in range(31)], .00165, TWINE, 4)
    center = V((0, -.088, -.146))
    with block("Granulated reel frame"):
        beam(UP*-.147, center, .021, OXIDE)
        disk(center, X, .054, .074, HEMP, 16)
        for side in [-1, 1]:
            disk(center+X*side*.04, X, .072, .012, SEA, 18)
            ring(center+X*side*.046, .063, .005, GOLD, X, 18, 5)
            for i in range(7):
                a = tau*i/7
                rivet(center+X*side*.047+.044*(Y*cos(a)+UP*sin(a)), X*side, .006, BRASS)
        pipe([center+Y*.055, guide(0)], .0018, TWINE, 4)
    with geo.pivot("Reel", center), block("Crank"):
        disk(center, X, .024, .116, BRASS, 12)
        beam(center-X*.06, center-X*.06+UP*.057, .014, OXIDE)
        rod(center-X*.065+UP*.057, center-X*.11+UP*.057, .012, OAK)
    geo.locator("Tip", guide(1))
