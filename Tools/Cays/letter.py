"""An abandoned mail packet, split at the stern and wedged on the reef."""
from __future__ import annotations

from math import cos, pi, sin
from random import Random

import geo
from geo import FRONT, UP, V, X, Y, beam, block, box, outline, pipe, place, ring, rod, turned
from hardware import CANVAS, TEAL, emblem
from nautical import HEMP, TWINE, disk, rivet, wrap
from palette import BRASS, BRONZE, CEDAR, ESPRESSO, GOLD, OAK, OXIDE, PINE
from shore import INK, OYSTER, PATINA, steps, strand

SAFFRON = "Fabric_cf602f"
WINE = "Fabric_943e39"
WAX = "Paint_c13527"
CORDOVAN = "Leather_91462c"
TAN = "Leather_b56132"
LETTER = "Matte_ffefc0"
STATIONS = [(-1.594, 1.32, .03), (-.71, 1.417, 0), (.195, 1.436, .004), (1.02, 1.408, .029),
            (1.711, 1.291, .074), (2.398, 1.002, .188), (2.97, .608, .355),
            (3.414, .217, .497), (3.59, .052, .613)]
ROWS = [(.097, -.397), (.523, -.252), (.71, -.074), (.861, .119), (.923, .301), (.965, .512),
        (.993, .709), (1, .905), (1.03, 1.116)]
PLANKS = ESPRESSO, CEDAR, INK, PATINA, OAK, CEDAR, WAX, INK


def _station(j: int, k: int, s: int, offset: float = 0.) -> V:
    y, w, rise = STATIONS[j]
    breadth, height = ROWS[k]
    if not j:
        y -= [.375, .493, .149, .352, .727, .087, .419, .204, .472][k]*(1 if s > 0 else .689)
    if j == len(STATIONS)-1:
        y += height*.134
    return V((s*(w*breadth+offset), y, height+rise))


def _planking(s: int) -> None:
    with block("Carvel bow"):
        for k, tint in enumerate(PLANKS):
            stations = []
            for j in range(len(STATIONS)):
                p, q = _station(j, k, s), _station(j, k+1, s)
                inward = X*s*(.042 if j == len(STATIONS)-1 else .066)
                stations.append([p-inward, p, q, q-inward])
            geo.sweep(stations, tint, reverse=s == 1, smooth=False)
    with block("Boot stripe and rubbing strakes"):
        for k, d, tint in [(2, .028, CEDAR), (4, .034, BRASS), (6, .028, OYSTER),
                           (7, .019, GOLD), (8, .054, OAK)]:
            pipe([_station(j, k, s) for j in range(len(STATIONS))], d, tint, 7)
        for j in range(1, len(STATIONS)-1):
            pipe([_station(j, k, s, -.077) for k in range(8, 3, -1)], .067, CEDAR, 7)
            if not geo.far:
                for k in (3, 4, 6, 7, 8):
                    rivet(_station(j, k, s).lerp(_station(j, k-1, s), .341), X*s, .024, GOLD)
        if not geo.far:
            for k in range(8):
                a = _station(0, k, s)
                b = _station(0, k+1, s)
                for i in range(3):
                    t = i/3
                    p = a.lerp(b, t)+Y*.038
                    q = a.lerp(b, t+.264)+Y*.038
                    r = a.lerp(b, t+.127)-Y*(.054+.081*abs(sin(i*14+k*4)))
                    geo.prism([p, q, r], -X*s*.061, PINE)
            for j in [2, 3, 4]:
                c = _station(j, 7, s, .009)-UP*.091
                disk(c, X*s, .082, .042, BRONZE, 14)
                ring(c+X*s*.024, .074, .011, GOLD, X, 16)
                disk(c+X*s*.025, X*s, .049, .009, INK, 12)
            rng = Random(221+s)
            for _ in range(27):
                j = rng.randrange(0, 6)
                k = rng.choice([2, 3, 4, 6])
                t = rng.uniform(.053, .89)
                p = _station(j, k, s).lerp(_station(j+1, k, s), t)
                q = _station(j, k+1, s).lerp(_station(j+1, k+1, s), t)
                for n in range(3):
                    loc = p.lerp(q, rng.uniform(.13, .72))+Y*n*.025
                    geo.ball(loc, (rng.uniform(.015, .032), .034), OYSTER if k < 5 else PINE, 6, 3, X)


def _wreck() -> None:
    strand([(.145, .491, -.212, 1.563, 2.091, False), (-.104, 2.569, .084, .837, .68, False),
            (1.712, 1.647, .478, .683, .823, True), (-1.553, 1.385, .378, .674, .704, True),
            (-1.75, -.627, -.016, .69, .973, False), (1.72, -.45, -.081, .713, .751, False),
            (2.433, .542, .163, .456, .638, False), (-2.241, .706, .268, .52, .657, True),
            (-1.454, -1.71, -.283, .514, .531, False), (1.623, -1.996, -.137, .446, .591, False)], 229)
    with block("Keel and stem"):
        beam((0, -1.818, -.389), (0, 1.962, -.294), .272, ESPRESSO, .279)
        beam((0, 1.783, -.311), (0, 3.543, .312), .198, ESPRESSO, .248)
        beam((0, 3.492, .111), (0, 3.84, 1.884), .172, CEDAR, .247)
        pipe([(0, 3.622, .214), (0, 3.931, 1.843), (0, 3.86, 1.995),
              (0, 3.611, 2.014), (0, 3.588, 1.919)], .049, BRASS)
        for y, w, h in STATIONS[:-1]:
            beam((-w*.934, y, .471+h), (w*.934, y, .471+h), .104, CEDAR)
    with block("Splintered cargo deck", .005):
        box((0, .088, .547), (2.29, 3.374, .084), ESPRESSO)
        for j in range(14):
            y = -1.481+.244*j
            width = min(1.288, 1.201+.23*(1.662-y))
            box((0, y, .555), (width*2, .24, .09), OAK if j%3 else PINE)
        for s in [-1, 1]:
            beam((s*.934, -1.953, .465), (s*.934, 1.859, .465), .139, ESPRESSO)
    for s in (-1, 1):
        _planking(s)
    with block("Old salt and strake nails"):
        if not geo.far:
            for j in range(14):
                y = -1.477+.244*j
                for x in [-1.091, -.537, .537, 1.091]:
                    rivet((x, y, .601), UP, .014, BRONZE)
            for s in [-1, 1]:
                for k in range(5):
                    ring((s*1.164, -.807, .722+k*.043), .128, .022, HEMP, UP, 19)
                beam((s*1.164, -.801, .592), (s*1.164, -.801, 1.131), .204, OAK)
            wrap((-.892, -.412, .667), UP, .192, 3.42, .094, .026, HEMP)
            pipe([(-.973, -.575, .666), (-.837, -.772, .622), (-.91, -.975, .622),
                  (-1.154, -1.13, .623), (-1.162, -1.27, .626)], .022, TWINE)
            rng = Random(118)
            for j in range(14):
                for k in range(3):
                    p = V((rng.uniform(-1.06, .492), -1.48+j*.244+rng.uniform(-.1, .1), .598))
                    q = p+X*rng.uniform(.112, .382)
                    geo.prism([p, q, p.lerp(q, .667)+Y*.012], UP*.004, PINE if j%3 else OAK)
    steps(wood=True)


def _mast(h: float) -> V:
    return V((.876+.179*(h-.6), .862+.116*(h-.6), h))


def _yard(t: float) -> V:
    return _mast(4.099)+V((t, -.099+.049*t, -.182*t))


def _standing() -> None:
    with block("Leaning mast"):
        rod(_mast(.437), _mast(4.552), .154, CEDAR, 13, .092)
        for d in [-.093, .016, .126]:
            q = _mast(4.529)+X*d*.559
            rod(q-UP*.09, q+X*(.091+d*.277)+UP*(.227+d), .041, PINE, 6, .007)
        for h in [.685, .877, 3.779, 4.389]:
            disk(_mast(h), _mast(1.6)-_mast(.6), .179 if h < 2 else .12, .083, OXIDE, 14)
        rod(_yard(-3.145), _yard(1.237), .076, PINE, 12, .068)
        for t in [-3.051, .319, 1.139]:
            disk(_yard(t), _yard(1)-_yard(0), .088, .078, BRASS, 11)
        if not geo.far:
            wrap(_mast(1.088), _mast(1.6)-_mast(.6), .156, 5.251, .228, .023, HEMP)
            wrap(_mast(4.081), _mast(1.6)-_mast(.6), .191, 5.173, .273, .022, TWINE)
        for s in [-1, 1]:
            anchor = _station(5, 8, s)
            pipe([anchor, anchor.lerp(_mast(4.318), .489)-UP*.169, _mast(4.318)], .028, HEMP)
        p = _station(2, 8, -1)
        pipe([_yard(-3.046), _yard(-3.046).lerp(p, .57)-UP*.114-X*.225, p], .026, HEMP)
        pipe([_yard(1.162), _yard(1.179)-UP*.556+X*.124, _yard(1.142)-UP*1.202,
              _yard(1.152)-UP*1.542-X*.227], .017, TWINE)
        block_pin = _yard(1.152)-UP*1.542-X*.227
        turned(block_pin, [(-.137, .061), (.049, .099), (.144, .038)], OAK, 10)
        ring(block_pin, .102, .014, BRONZE, UP, 14)
    with block("Dispatch pennant"):
        center = _mast(4.266)
        with place(center):
            outline([(.036, .086), (.432, .074), (.812, .121), (1.387, .055), (1.057, -.087),
                     (1.401, -.226), (.759, -.146), (.291, -.216), (.027, -.19)], 0, .021, SAFFRON)
            outline([(.293, .066), (.428, .066), (.427, -.193), (.286, -.205)], 0, .032, CANVAS)


def _canvas() -> None:
    ends = [2.794, 2.709, 2.768, 3.481, 3.212, 3.019, 2.522, 2.617, 3.109, 2.624, 2.526, 2.614,
            2.476, 2.882, 2.659, 2.731, 2.652, 2.432, 2.333, 2.476, 2.857, 3.216, 2.439, 2.718, 2.662]
    def cloth(u: float, r: float) -> V:
        t = -2.901+3.799*u
        c = _yard(t)
        return c+V((-.189*r, -.486*sin(r*pi*.823)*sin(pi*u)**.474+.053*cos(22*u+4*r)*r,
                    -r*(1.937-.42*u)-.048))
    with block("Patched mail colours"):
        for i in range(24):
            a, b = i/24, (i+1)/24
            hue = SAFFRON if i in [0, 1, 17, 18, 23] else TEAL if i in [2, 16, 19, 22] else CANVAS
            end = []
            for u, n in [(a, i), (b, i+1)]:
                end.append((cloth(u, 0).z-ends[n])/(1.937-.42*u))
            last = .269
            knots = [0, .144, .163, .269]
            for j in [1, 2, 3]:
                low, high = knots[j-1:j+1]
                pts = [cloth(a, low), cloth(b, low), cloth(b, high), cloth(a, high)]
                geo.prism(pts, Y*.017, WINE if j == 2 else hue)
            for j in range(1, 5):
                loft = lambda u, e, v: cloth(u, last+(e-last)*v*.25)
                edge = [loft(a, end[0], j-1), loft(b, end[1], j-1), loft(b, end[1], j), loft(a, end[0], j)]
                geo.prism(edge, Y*.017, hue)
            if i%3 == 0:
                ring(_yard(-2.901+3.799*a), .089, .013, HEMP, X, 14)
            if not geo.far:
                length = end[0]
                pipe([cloth(a, length*j/7)-Y*.007 for j in range(8)], .006, TWINE, 5)
                for j in range(3):
                    t = .125+.25*j
                    p = cloth(a, end[0]).lerp(cloth(b, end[1]), t)+Y*.009
                    q = p+X*.016+FRONT*.036-UP*(.035+.063*abs(sin(6*i+j)))
                    rod(p+UP*.006, q, .012, hue, 5, .003)
        # A stitched envelope on the scrap of sail, following the curved fabric.
        for p, q in [((.257, .271), (.612, .271)), ((.612, .271), (.612, .644)),
                     ((.612, .644), (.257, .644)), ((.257, .644), (.257, .271)),
                     ((.257, .271), (.435, .537)), ((.435, .537), (.612, .271))]:
            pipe([cloth(p[0]+(q[0]-p[0])*j/8, p[1]+(q[1]-p[1])*j/8)-Y*.014 for j in range(9)],
                 .023, TEAL, 6)
        disk(cloth(.435, .534)-Y*.031, FRONT, .11, .043, WAX, 16)


def _satchel() -> None:
    with geo.pivot("Mail", (-.229, 1.518, .996)), place((-.229, 1.518, .591), rot=-.113):
        with block("Shoulder pouch", .028, 2):
            box((0, 0, .297), (.795, .327, .584), CORDOVAN)
            box((0, -.173, .401), (.768, .061, .268), TAN)
        with block("Stamped leather"):
            for s in [-1, 1]:
                x = .242*s
                box((x, -.168, .241), (.074, .037, .39), ESPRESSO)
                box((x, -.211, .39), (.072, .035, .391), ESPRESSO)
                box((x, .142, .389), (.073, .068, .421), ESPRESSO)
                box((x, -.013, .581), (.074, .421, .038), ESPRESSO)
                ring((x, -.236, .264), .052, .012, GOLD, Y, 11)
                for i in range(3):
                    rivet((x, -.231, .369+i*.058), FRONT, .013, BRASS)
                ring((s*.397, .0, .462), .063, .011, BRONZE, X, 12)
            pipe([(-.398, .0, .454), (-.453, -.005, .642), (-.454, .056, .845),
                  (-.222, .102, .871), (.321, .133, .698), (.429, .015, .507)], .026, CEDAR)
        with block("Wrong address"):
            for i, (x, h, rot) in enumerate([(-.133, .634, -.29), (.019, .666, .114), (.14, .709, .183)]):
                with place((x, -.044*i, h), rot=(0, rot, 0)):
                    box((0, 0, 0), (.252, .025, .176), LETTER)
                    for s in [-1, 1]:
                        beam((.121*s, -.014, .082), (0, -.014, -.014), .008, PINE)
                    disk((0, -.022, -.014), Y, .031, .016, WAX, 12)
                    if not geo.far:
                        rivet((.004, -.031, -.014), FRONT, .014, GOLD)
        emblem((0, -.203, .394), .101)


def _address_board() -> None:
    with block("Letter sorter", .008):
        for s in (-1, 1):
            x = s*.864
            box((x, 1.955, 1.193), (.11, .124, 1.269), CEDAR)
            box((x, 1.954, 1.811), (.137, .145, .083), BRASS)
            beam((x, 1.176, .61), (x, 1.963, 1.377), .059, CEDAR)
        for j in [0, 1]:
            box((0, 1.935, 1.468+j*.191), (1.721, .104, .184), OAK if j else CEDAR)
        for j in range(7):
            x = (j-3)*.233
            p = X*x+Y*1.861+UP*1.569
            if j == 4:
                box(p+Y*.022, (.197, .014, .297), PINE)
                continue
            box(p, (.189, .053, .282), PATINA if j%3 else BRONZE, (0, .068*sin(j*18), 0))
    with block("Six addresses and two nail holes"):
        for j in range(7):
            x = (j-3)*.233
            for h in [1.466, 1.671]:
                if j == 4:
                    disk((x, 1.874, h), Y, .012, .011, ESPRESSO)
                else:
                    rivet((x, 1.835, h), FRONT, .017, BRASS)
            if j != 4:
                for i in range((j if j < 4 else j-1)+1):
                    disk((x+(i%3-1)*.045, 1.831, 1.597-i//3*.055), FRONT, .019, .014, OYSTER, 8)
    geo.locator("Missing", (.233, 1.871, 1.569))
    _satchel()


def wreck() -> None:
    _wreck()
    _standing()
    _canvas()
    _address_board()
