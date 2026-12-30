"""A pair of ridged nacre valves and a catchable light in the intertidal zone."""
from __future__ import annotations

from math import cos, pi, sin

import geo
from geo import UP, V, Y, ball, block, pipe, place, rod
from palette import GOLD, OXIDE
from shore import AQUA, OYSTER

RIBS = geo.colors("Ceramic", "c85e51 dd795b ec995f efb78b fbe5ba d59586 b26872")
LINING = geo.colors("Ceramic", "eed5b2 f9d8be f5b8ab f4ccc3")
LUSTRE = "Glow_fae296"
IRIS = "Ceramic_609583"
PINK = "Ceramic_c7615b"
PIVOT = V((0, .226, .159))
GEM = V((0, -.047, .162))


def _ridge(u: float, v: float, sign: int, lining: bool = False) -> V:
    angle = (u-.5)*2.56
    fray = cos(26*pi*u)
    radius = (.562+.036*cos(angle)-.018*fray)*v
    z = .017+.116*(1.-.42*abs(u-.5))*(sin(pi*v)**.722)
    lift = z+.013*v-.016*lining-.013*fray*sin(pi*v)
    return PIVOT+V((sin(angle)*(radius*.935+.033), -radius*cos(angle), lift*sign))


def _valve(sign: int) -> None:
    with block("Fluted coral valve" if sign == 1 else "Nacre bowl"):
        count = 13 if geo.far else 52
        spans = 5 if geo.far else 12
        for i in range(count):
            u, w = i/count, (i+1)/count
            tint = RIBS[int((i+.5)*13/count)%len(RIBS)]
            inner = LINING[int((i+.5)*13/count)%len(LINING)]
            for j in range(spans):
                a, b = j/spans, (j+1)/spans
                quad = [(u, a), (u, b), (w, b), (w, a)]
                if sign == -1:
                    quad.reverse()
                outside = [_ridge(x, y, sign) for x, y in quad]
                inside = [_ridge(x, y, sign, True) for x, y in quad]
                geo.face(outside, tint if j < spans-1 else OYSTER)
                geo.face(inside[::-1], inner)
                for k in range(4):
                    p, q = quad[k-1], quad[k]
                    if p[0] == q[0] in (0, 1) or p[1] == q[1] in (0, 1):
                        geo.face([outside[k], outside[k-1], inside[k-1], inside[k]], PINK)
        if geo.far:
            return
        for j in range(13):
            u = (j+.5)/13
            line = [_ridge(u, .072+.902*q/12, sign) for q in range(13)]
            pipe(line, [.011+.012*q/12 for q in range(13)], RIBS[(j+2)%7], 6)
            for t in [.791, .861, .941]:
                ball(_ridge(u, t, sign, True)-UP*sign*.007, .012, OYSTER, 7, 4)


def scallop() -> None:
    _valve(-1)
    with block("Byssus and hinge"):
        ball((0, -.026, .049), (.193, .052), IRIS, 18, 5)
        rod((-.206, .225, .159), (.206, .225, .159), .036, OXIDE, 11)
        for s in [-1, 1]:
            ball((s*.213, .225, .159), .049, GOLD, 11, 6)
            pipe([(s*.042, .226, .159), (s*.174, .151, .114), (s*.213, -.042, .045),
                  (s*.166, -.187, .029)], .036, IRIS, 9)
    with geo.pivot("Lid", PIVOT):
        _valve(1)
    with geo.pivot("Pearl", GEM), block("Fisher's moon"):
        ball(GEM, .087, LUSTRE, 18, 11)
        if not geo.far:
            for i in range(6):
                a = pi*i/3
                ball(GEM+V((.119*cos(a), .106*sin(a), -.077)), .024, AQUA, 9, 5)


def colony(p: V, size: float, yaw: float) -> None:
    with place(p, rot=yaw, scale=size), block("Colonial shells"):
        ball((0, -.016, .043), (.234, .051), IRIS, 10, 4)
        for s in [-1, 1]:
            for i in range(9 if not geo.far else 5):
                a = i/(8 if not geo.far else 4)
                v = _ridge(a, .93, s)
                pipe([PIVOT, _ridge(a, .511, s), v], [.026, .099, .069], RIBS[i%7], 7)
                if not geo.far:
                    ball(v-Y*.019, .048, AQUA, 7, 4)
