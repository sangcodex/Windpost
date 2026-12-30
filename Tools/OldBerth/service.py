"""A wet customs book, the supper hoist and seven covered bowls on their last journey."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from joinery import (
    BRONZE, CORD, CREAM, GLAZE, GOLD, IRON, SIDES, STEEL, TRIM,
    hoop, plank, spindle, strut, stud,
)
from stone import GLINT
from trade import BONE, DEEP, RED, SAGE, SEAL, boat
from weather import (
    BRINE, EDGE, INK, OAK, PAPER, PITCH, SALMON, course, frond, shells,
    stain, tally,
)


def _paper_height(x, y):
    return .067 + .024 * sin((abs(x) - .033) * 8.76 + .261) + .003 * cos(26 * y)


def _writing(p, x, x2, y, hue, weight=.003):
    path = []
    for j in range(7):
        q = x + (x2 - x) * j / 6
        v = y + .0017 * cos(7.61 * j + 188 * y)
        path.append((q, v, _paper_height(q, v) + .001))
    p.sweep(path, [weight * .46] + [weight] * 5 + [weight * .416], hue, 4, 1, Z)


def seventh_register():
    p = Part("Leather binding, seven brass catches and dog-eared leaves", "Frame")
    for s in SIDES:
        center = .197 * s
        plank(p, (center, 0, .015), (.394, .527, .03), INK, .006)
        plank(p, (center, 0, .031), (.376, .509, .017), SEAL, .005)
        for y in (-.213, .211):
            plank(p, (.376 * s, y, .023), (.049, .094, .042), BRONZE, .007)
        for j in range(3):
            plank(p, (center, .002 * j, .044 + j * .008),
                  (.363 - .004 * j, .489, .01), PAPER if j % 2 else BONE, .002, (0, 0, j * .012))
        rows = []
        for j in range(10):
            row = []
            for i in range(12):
                x = s * (.031 + .0311 * i + .002 * cos(2 * j))
                y = -.239 + j * .053
                row.append((x, y, _paper_height(x, y)))
            rows.append(row if s > 0 else row[::-1])
        p.skin(rows, PAPER if s < 0 else CREAM, False, False)
        for i in (0, -1):
            edge = [r[i] for r in rows]
            p.skin([[*edge], [(x, y, .056) for x, y, z in edge]], PAPER, False, False, False)
        for j in (0, -1):
            edge = rows[j]
            p.skin([[*edge], [(x, y, .056) for x, y, z in edge]], BONE, False, False, False)
        for j in range(7):
            y = -.173 + .042 * j
            if s > 0:
                _writing(p, .061, .274 + .033 * cos(51 * y), y, BRINE, .002)
                _writing(p, .292, .341, y, INK, .003)
            else:
                _writing(p, -.328, -.137 + .047 * sin(77 * y), y - .019, INK, .0036)
                _writing(p, -.101, -.063, y - .019, SEAL, .0023)
        _writing(p, s * .058, s * .336, .166, BRINE, .004)
        _writing(p, s * .072, s * .253, .129, INK, .004)
    for i in range(7):
        y = (i - 3) * .066
        for s in SIDES:
            p.disk((.049 * s, y, .081), Z, .014, .014, BRONZE, 8)
        p.sweep([(.049 * cos(j * pi / 8), y, .083 + .053 * sin(j * pi / 8)) for j in range(9)],
                .0084, TRIM if i == 0 else GOLD, 6, 1, Y)
    for j in range(3):
        x = -.272 + .04 * j
        y = .201 + .012 * cos(4 * j)
        p.disk((x, y, _paper_height(x, y) + .001), Z, .016 - .003 * j, .003, SAGE, 7)
    p.rim([V((-.236 + .092 * cos(tau * i / 24), -.051 + .093 * sin(tau * i / 24),
              _paper_height(-.236 + .092 * cos(tau * i / 24), -.051 + .093 * sin(tau * i / 24))))
           for i in range(24)], .003, EDGE, 5)
    pivot("Slip", (.213, -.053, .088), "Frame")
    slip = Part("The salt-stained seventh receipt", "Slip")
    plank(slip, (.222, -.069, .097), (.219, .279, .009), BONE, .003, (0, 0, -.077))
    for i in range(4):
        x = .155 + .008 * i
        y = .024 - i * .03
        strut(slip, (x, y, .103), (.288 - .011 * (i % 2), y - .008, .104),
              .008, .004, BRINE if i != 0 else SEAL, Y)
    slip.disk((.233, -.133, .108), Z, .052, .015, SEAL, 11)
    hoop(slip, (.233, -.133, .117), .041, .004, SALMON, 11, X, Y)
    for j in range(7):
        x = .226 + (j - 3) * .021
        strut(slip, (x, -.197, .104), (x + .003, -.181, .104), .006, .004, SEAL, X)
    for i in range(4):
        a = pi * i / 2
        slip.sweep([(.233, -.133, .119), (.233 + .035 * sin(a), -.133 + .035 * cos(a), .118)],
                   [.011, .001], GOLD, 5, 1, Z)
    p.sweep([(-.145, -.201, .083), (-.147, -.244, .077), (-.144, -.264, .048),
             (-.128, -.321, .017)], [(.027, .006)] * 4, RED, 6, 2, X)


def _dish(p, x, y, base, special=False):
    spindle(p, x, y, [(base, .078), (base + .021, .083), (base + .071, .108),
                       (base + .091, .107), (base + .094, .092)],
            GLAZE if special else BONE, 11)
    spindle(p, x, y, [(base + .091, .105), (base + .109, .111),
                       (base + .151, .063), (base + .157, .021)],
            BRONZE if special else BRINE, 11)
    p.disk((x, y, base + .168), Z, .019, .023, GLINT if special else GOLD, 7)


def ration_cradle():
    posts = Part("Spliced legs of the supper lift", "Frame")
    for s in SIDES:
        x = .657 * s
        course(posts, (x, 0, .107), (.336, .678, .214), 3)
        plank(posts, (x, 0, 1.139), (.122, .143, 1.891), OAK)
        for z in (.291, .984, 1.868):
            plank(posts, (x, 0, z), (.154, .171, .091), BRINE)
            stud(posts, (x, -.092, z), .023, GOLD)
        for t in SIDES:
            strut(posts, (x, t * .296, .206), (x, t * .029, .941), .088, .062, PITCH, X)
        strut(posts, (x, 0, 1.776), (.416 * s, 0, 2.047), .077, .081, OAK, X)
        shells(posts, (x, -.342, .121), -Y, .86)
    plank(posts, (0, 0, 2.061), (1.591, .243, .149), PITCH, .013)
    for s in SIDES:
        posts.disk((0, .081 * s, 1.944), Y, .14, .041, GOLD, 15)
    posts.disk((0, 0, 1.943), Y, .104, .175, BRONZE, 12)
    stud(posts, (0, -.106, 1.944), .032, STEEL)
    pivot("Basket", (0, 0, 1.857), "Frame")
    q = Part("Seventh ration and the folded paper reply", "Basket")
    spindle(q, 0, 0, [(.66, .351), (.718, .361)], PITCH, 14)
    spindle(q, 0, 0, [(.718, .344), (.914, .368), (.914, .319), (.733, .311)], PITCH, 14)
    hoop(q, Z * .969, .395, .029, PITCH, 14, X, Y)
    for k in range(14):
        a = tau * k / 14
        d = V((cos(a), sin(a), 0))
        strut(q, .351 * d + .673 * Z, .386 * d + .973 * Z, .038, .149,
              EDGE if k % 3 else OAK, d)
    for j in range(3):
        hoop(q, (0, 0, .717 + j * .093), .38 + .013 * j, .017, CORD, 14, X, Y)
    for s in SIDES:
        for t in SIDES:
            q.sweep([(.289 * s, .221 * t, .936), (.062 * s, .035 * t, 1.641), (0, 0, 1.857)],
                    .016, CORD, 6, 1)
    hoop(q, (0, 0, 1.789), .074, .017, BRONZE, 12)
    q.oval((.002, .002, .819), (.302, .301, .121), BONE, 12, 6, power=.801)
    for i in range(4):
        a = i * pi / 2
        q.oval((.201 * cos(a), .191 * sin(a), .866), (.081, .09, .074), PAPER, 8, 4)
    _dish(q, .037, -.082, .929, True)
    boat(q, (-.016, .163, .931), .321, RED, -.321)
    plank(q, (0, -.396, .817), (.369, .047, .169), INK, .008)
    tally(q, (0, -.423, .814), .043)
    stain()


def _wheel(s):
    key = "WheelL" if s < 0 else "WheelR"
    c = V((s * .538, -.115, .394))
    pivot(key, c, "Frame")
    p = Part("Iron shoe and oak spokes " + key, key)
    profile = ((-.041, .331), (-.041, .379), (-.029, .394), (.029, .394),
               (.041, .379), (.041, .331), (-.041, .331))
    rings = [ellipse(c + X * o, (r, r), 24, Y, Z) for o, r in profile]
    p.skin(rings, lambda i, j: IRON if 1 <= j <= 3 else OAK, cap=False, soft=False)
    for i in range(8):
        a = tau * i / 8
        d = Y * cos(a) + Z * sin(a)
        strut(p, c, c + .354 * d, .041, .04, EDGE, X)
        stud(p, c + .359 * d + s * .044 * X, .018, GOLD, X)
    p.disk(c, X, .099, .17, OAK, 12)
    p.disk(c + s * .087 * X, X, .071, .033, BRONZE, 10)
    stud(p, c + s * .108 * X, .044, SEA_GLASS, X)


SEA_GLASS = "Paint_SaltBlue_60AB9D"


def meal_cart():
    p = Part("Weathered meal barrow and folding kickstand", "Frame")
    p.sweep([(-.587, -.115, .394), (.587, -.115, .394)], .057, STEEL, 10, 1)
    for s in SIDES:
        x = .337 * s
        plank(p, (x, -.119, .466), (.094, .143, .182), PITCH)
        strut(p, (x, -.531, .489), (x, .907, .705), .079, .067, OAK)
        p.sweep([(x, .862, .699), (x, 1.114, .736)], .051, BRINE, 10, 1)
        plank(p, (x, .347, .292), (.067, .071, .584), OAK)
        plank(p, (x, .347, .049), (.098, .114, .098), STEEL)
        _wheel(s)
    for i in range(4):
        plank(p, ((i - 1.5) * .216, -.074, .614), (.214, 1.111, .089), EDGE, .012)
    for s in SIDES:
        plank(p, (s * .421, -.064, .695), (.053, 1.129, .149), INK)
        plank(p, (.0, -.064 + s * .534, .708), (.832, .055, .133), BRINE)
        for t in SIDES:
            stud(p, (s * .338, -.064 + t * .561, .716), .026, GOLD, Y)
    tally(p, (0, -.632, .713), .069)
    plank(p, (0, -.088, .663), (.762, .91, .019), RED, .008)
    meals = Part("Six stoneware bowls", "Frame")
    for s in SIDES:
        for i in range(3):
            _dish(meals, .236 * s, -.364 + .265 * i, .672)
    pivot("Seventh", (0, -.057, .672), "Frame")
    q = Part("Sealed covered bowl", "Seventh")
    _dish(q, 0, -.057, .672, True)
    boat(p, (0, .229, .672), .257, DEEP, .17)
    frond(p, (-.284, -.624, .649), -Y, .242, 3)
    stain()
