"""Seven-port packet boat with a battened, wind-filled sail and an aft bimini."""
from __future__ import annotations

from math import cos, pi, sin, tau

import geo
from craft import Clinker, lifering
from geo import UP, V, X, ball, beam, block, box, face, pipe, place, rod, turned
from nautical import HEMP, TWINE, cleat, coil, disk, hawser, wrap
from palette import BRASS, CEDAR, DARK_GOLD, GOLD, IRON, OAK, OXIDE

from hardware import CANVAS, INK, JADE, OIL, SEA, SHADE, SHELL, SUN, TEAL, cargo, emblem, lamp

MAST = V((0, -.822, 0))


def _cloth(u: float, v: float) -> V:
    # Leech rises aft, with a shallow billow and smaller hollows between the bamboo battens.
    x = .067+u*.094+.33*sin(u*pi)*sin(v*pi)+.047*sin(u*pi)*sin(v*pi*5)**2
    y = -1.511-.27*v+u*(3.15-.32*v)
    z = 1.87+.36*u+v*(1.59+1.067*u)-.06*sin(u*pi)
    return V((x, y, z))


def _sail() -> None:
    with block("Bound battens"):
        for j in range(6):
            v = j/5
            path = [_cloth(i/18, v) - X*.017 for i in range(19)]
            pipe(path, .028 if 0 < j < 5 else .042, OAK, 8)
            for k in (0, 18):
                ball(path[k], .045, GOLD, 8, 5)
            y = -.822
            u = (y+1.511+.27*v)/(3.15-.32*v)
            rod(MAST+UP*_cloth(u, v).z, _cloth(u, v), .027, IRON)
            wrap(MAST+UP*_cloth(u, v).z, UP, .087, 3.7, .078, .01)
        for u in (0, 1):
            pipe([_cloth(u, j/20) for j in range(21)], .021, TWINE)
    with block("Silk panels and seven lights"):
        for i in range(24):
            for j in range(30):
                verts = [_cloth((i+a)/24, (j+b)/30) for a, b in [(0, 0), (1, 0), (1, 1), (0, 1)]]
                cloth = (CANVAS, "Fabric_ead5aa", "Fabric_f3dfb1")[i//3%3]
                if i < 3 or j < 4 or i > 21 or j > 26:
                    cloth = TEAL if j < 2 or j > 28 or i == 0 or i == 23 else SHADE
                if i == 2 or i == 21 or j in (3, 26):
                    cloth = SUN
                face(verts, cloth, True)
                face([p-X*.009 for p in verts[::-1]], cloth, True)
        # Each piece of the circular insignia is conformed to the inflated cloth.
        for side in [-1, 1]:
            def motif(u: float, v: float, bias: float = 0) -> V:
                return _cloth(.558+u*.207, .51+v*.25)+X*side*(.035+bias)
            def patch(points: list[V], tone: str) -> None:
                face(points if side == 1 else points[::-1], tone, True)
            for j in range(48):
                a, b = tau*j/48, tau*(j+1)/48
                for inner, outer, tone in [(0, .34, TEAL), (.34, .64, TEAL), (.64, .845, TEAL),
                                            (.845, .924, SUN), (.924, 1, SHADE)]:
                    arc = [motif(r*cos(t), r*sin(t)) for r, t in
                           [(inner, a), (outer, a), (outer, b), (inner, b)]]
                    patch(arc if inner else arc[:3], tone)
            for j in range(6):
                a = j*tau/6
                patch([motif(.68*cos(a)+.075*cos(k*tau/8), .68*sin(a)+.075*sin(k*tau/8), .011)
                       for k in range(8)], CANVAS)
            for j in range(8):
                y0, y1 = (j-4)/4, (j-3)/4
                x0, x1 = .29*(1-abs(y0)), .29*(1-abs(y1))
                points = [motif(x, y*.531, .016) for x, y in
                          [(-x0, y0), (x0, y0), (x1, y1), (-x1, y1)]]
                patch(points[1:] if not x0 else points[:-1] if not x1 else points, SUN)
    with block("Sprung control lines"):
        for j in range(6):
            hawser(_cloth(1, j/5), (-.17, 1.966, 1.982), .08, .009)
        hawser((-.17, 1.966, 1.982), (-.48, 2.28, .682), .08, .018)


def _rigging(hull: Clinker) -> None:
    with block("Raked pine mast"):
        turned(MAST, [(.377, .139), (.62, .123), (.957, .09), (3.42, .072), (4.37, .043)], OAK, 14)
        for h, r in [(.473, .144), (.636, .124), (1.19, .102), (3.849, .073), (4.413, .078)]:
            disk(MAST+UP*h, UP, r, .071, BRASS, 14)
        wrap(MAST+UP*.867, UP, .105, 7, .179, .013)
        for side in [-1, 1]:
            for t in [-.48, .229]:
                anchor = hull.pt(side, t, 1)
                disk(anchor, UP, .063, .083, OXIDE)
                high = MAST+UP*3.82 if side < 0 else _cloth(.057 if t < 0 else .75, 0)
                hawser(anchor, high, 0, .015)
                wrap(anchor+(high-anchor).normalized()*.146, high-anchor, .019, 4, .083, .01, HEMP)
        disk((-.48, 2.28, .671), UP, .043, .11, OXIDE)
        hawser((0, -2.636, .936), MAST+UP*3.84, .084, .021)
        ball(MAST+UP*4.489, .079, GOLD, 12, 6)
    with geo.pivot("Pennant", MAST+UP*4.253), block("Trade pennant"):
        for j in range(19):
            def tip(i: int, side: int) -> V:
                t = i/19
                return MAST+V((.078*sin(t*11), .043+t*.87, 4.242+.05*sin(7*t)+side*(.129-.088*t)))
            stripe = [tip(j, -1), tip(j+1, -1), tip(j+1, 1), tip(j, 1)]
            color = SUN if j in (1, 2, 7) else "Fabric_be3e2d"
            face(stripe, color)
            face([v-X*.006 for v in stripe[::-1]], color)


def _canopy() -> None:
    with block("Afterdeck"):
        for x in [-.562, .562]:
            for y in [.805, 2.028]:
                rod((x, y, .391), (x, y, 1.652), .048, CEDAR, 9)
                for h in [.561, .91, 1.574]:
                    disk((x, y, h), UP, .054, .068, BRASS)
            hawser((x, .811, .91), (x, 2.03, .91), .094, .019)
        for y in [.805, 2.028]:
            pipe([(.692*cos(pi*j/16), y, 1.471+.467*sin(pi*j/16)) for j in range(17)], .032, OAK)
    with block("Waxed bimini"):
        def top(j: int, k: int) -> V:
            t = j*pi/18
            return V((.719*cos(t), .715+.161*k, 1.421+.556*sin(t)-.035*sin(k*pi/9)))
        for j in range(18):
            for k in range(9):
                strip = [top(j, k), top(j+1, k), top(j+1, k+1), top(j, k+1)]
                tone = TEAL if k%2 == 0 else SHADE
                face(strip, tone, True)
                face([v-UP*.012 for v in strip[::-1]], CANVAS, True)
        for k in [0, 4, 9]:
            pipe([top(j, k) for j in range(19)], .021, SUN)
        for j in [0, 18]:
            rod(top(j, 0), top(j, 9), .03, OXIDE)
    with geo.pivot("Tiller", (0, 2.935, .421)), block("Hinged rudder", .011):
        box((0, 2.971, .152), (.071, .18, .921), SEA)
        beam((0, 2.996, .541), (0, 2.464, .931), .071, CEDAR)
        rod((0, 2.464, .931), (0, 2.279, .931), .039, BRASS)
    with block("Pintles"):
        for z in (.063, .311, .509):
            beam((0, 2.81, z), (0, 2.972, z), .072, BRASS)
            disk((0, 2.951, z), UP, .067, .052, DARK_GOLD)


def trader() -> None:
    hull = Clinker(True)
    hull.half = 2.836
    hull.radius = 1.039
    hull.boards = ["Wood_532f26", "Wood_65311e", "Paint_962f25", "Paint_984728", INK,
                   SEA, JADE, SHELL, SEA, INK]
    hull.make()
    _rigging(hull)
    _sail()
    _canopy()
    for side in [-1, 1]:
        lifering((side*.927, 1.632, .557), side*X, .187)
        cleat((side*.933, -.094, .649), pi/2, .694)
        emblem((side*1.082, .043, .471), .126, side*pi*.5)
    for p, angle, scale in [((-.339, -1.433, .397), 0, .742), ((.261, -1.43, .399), .009, .607),
                             ((-.31, .117, .398), -.021, .913), ((-.314, .116, .855), -.036, .714),
                             ((-.07, 1.369, .4), .067, 1)]:
        with place(p, rot=angle, scale=scale):
            cargo()
    with block("Working rope"):
        coil((.49, .12, .421), .213, 4, HEMP, .018)
        wrap((.161, -2.426, .916), UP, .057, 3, .064, .011)
        rod((.161, -2.426, .784), (.161, -2.426, 1.09), .053, CEDAR)
        pipe([(0, -2.64, -.144), (0, -2.45, -.181), (0, -2.119, -.246)], [.053, .055, .019], OXIDE)
    lamp(V((.161, -2.426, 1.302)), "BowLight", OIL)
    geo.locator("Painter", (0, -2.953, .718))
    geo.locator("Dealer", (.273, .527, .395))
