"""Three roofless dwellings with an unobstructed entrance and a shared high water mark."""
from __future__ import annotations

from math import cos, sin

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    BRONZE, CORD, GOLD, SIDES, STEEL, TEAL, TRIM, hoop, plank, strut, stud,
)
from stone import cut, dart
from trade import (
    BONE, DEEP, DESK, RED, boat, boat_sign, canvas, crystal, paper, sail_sign, salt, salt_sign,
)
from weather import (
    BRINE, CHALK, EDGE, FLOOD, INK, OAK, PAPER, PITCH, SALMON, SALT, SHARD, STONE, WET,
    broken_post, course, crust, frond, scantling, shells, stain,
)


def _deck(seed):
    floor = Part("Stranded boards over a cracked stone raft", "Frame")
    plank(floor, (0, 0, .025), (4, 3, .05), STONE[2], .012)
    for i in range(10):
        y = (i - 4.5) * .298
        split = .471 * sin(i * 7.83 + seed)
        for s in SIDES:
            x = (1.976 * s + split) * .5
            mat = OAK if (i + seed + s) % 3 else EDGE
            scantling(floor, (x, y, .062), (1.969 - s * split, .293, .036), mat)
    pivot("Threshold", (0, -1.166, .08), "Frame")
    for s in SIDES:
        for i in range(4):
            y = (i - 1.5) * .586
            r = .136 + .061 * cos(seed + 1.917 * i)
            course(floor, (s * 1.599, y, .08 + .296 * r), (r * 2, r * 1.5, r * .614), 3 * i + seed)


def _side(s, seed, wall):
    p = Part("Scoured party wall " + str(s), "Frame")
    for j in range(5):
        k = (j - 2) * .457
        height = 2 + (j * 11 + seed + s) % 2
        if (s < 0 and seed != 2) or (s > 0 and seed == 2):
            height += (1, 0, 0, 2, 3)[j]
        for i in range(height):
            course(p, (1.839 * s, k, .263 + i * .375), (.243, .449, .372), seed * 7 + i * 7 + j * 4)
        if height >= 5:
            crust(p, (s * 1.718, k, FLOOD), .41, -s * X)
            crust(p, (s * 1.961, k, FLOOD), .41, s * X)
        elif j in (1, 3):
            frond(p, (s * 1.718, k, height * .375 + .05), -s * X, .291)
    if s == 1:
        broken_post(p, 1.81, -.177, .077, 1.051 + seed * .064, .177, seed)
        strut(p, (1.738, -.196, .86), (1.733, .808, 1.357), .091, .091, wall)
    shells(p, (s * 1.961, .362, .281), s * X, .977)
    shells(p, (s * 1.718, -.598, .253), -s * X, .811)


def _rear(seed, paint):
    back = Part("Sea-broken rear wall and exposed rafters", "Frame")
    scantling(back, (0, 1.342, .392), (3.56, .18, .636), STONE[3])
    for j in range(7):
        x = (j - 3) * .516
        for i in range(2):
            course(back, (x, 1.342, .233 + i * .315), (.508, .251, .311), i * 3 + j + seed)
    scantling(back, (0, 1.337, .782), (3.716, .258, .161), PITCH)
    if seed == 0:
        outer = [(-1.766, 1.84), (-1.388, 2.012), (-1.278, 2.666), (-.941, 2.654),
                 (-.728, 2.241), (-.156, 2.152), (.353, 1.886), (.794, 2.613),
                 (1.382, 2.739), (1.524, 2.562), (1.793, 1.448)]
    elif seed == 1:
        outer = [(-1.769, 2.09), (-1.131, 2.264), (-.972, 2.656), (-.548, 2.491),
                 (.041, 2.792), (.493, 2.438), (.806, 2.497), (1.154, 1.667),
                 (1.462, 1.425), (1.761, 1.495)]
    else:
        outer = [(-1.756, 2.531), (-1.239, 2.723), (-.738, 2.489), (-.725, 2.231),
                 (-.317, 2.218), (.081, 1.952), (.561, 1.667), (.867, 1.824),
                 (1.201, 1.153), (1.778, 1.061)]
    cut(back, [(-1.744, .837), *outer, (1.744, .837)], .173, CHALK, y=1.361)
    for s in SIDES:
        x = s * 1.83
        high = (2.321 if seed == 1 else 2.865) if s < 0 else (2.893 if seed == 0 else 1.597)
        broken_post(back, x, 1.317, .076, high, .269, seed + s, PITCH)
        for z in (.22, .812):
            scantling(back, (x, 1.317, z), (.299, .315, .114), BRONZE if z > .5 else STEEL)
        scantling(back, (s * .977, 1.237, 1.463), (.124, .113, 1.829), OAK)
        strut(back, (s * .927, 1.198, .852), (s * .373, 1.198, 1.423), .093, .081, OAK, Y)
        strut(back, (s * 1.821, 1.261, 1.197), (s * 1.819, .591, .729),
              .083, .076, paint)
    for y in (1.267, 1.452):
        side = Y if y > 1.38 else -Y
        crust(back, (-.144, y, FLOOD), 1.816, side)
    scantling(back, (-.296, 1.451, 1.133), (2.737, .046, .079), paint)
    for x in (-1.49, -.721, .054, .853):
        stud(back, (x, 1.479, 1.136), .026, BRONZE, Y)
    shells(back, (.359, 1.464, .381), Y, .934)
    frond(back, (-1.065, 1.403, .721), Y, .339)
    for x, top in ((-1.464, 1.783), (-.673, 1.949), (.167, 1.836), (1.001, 1.376)):
        scantling(back, (x, 1.447, (top + .834) * .5), (.075, .06, top - .834), OAK)
    back.sweep([(-1.418, 1.456, 1.771), (-1.361, 1.459, 1.592), (-1.133, 1.459, 1.48),
                (-1.237, 1.46, 1.382), (-1.201, 1.454, 1.19)],
               [.019, .011, .018, .007, .002], STONE[3], 4, 1)
    strut(back, (.176, 1.45, 1.315), (.788, 1.456, .829), .049, .081, PITCH, Y)
    if seed != 2:
        scantling(back, (-.093, 1.249, 2.566), (2.459, .124, .136), PITCH)
    else:
        strut(back, (-1.897, 1.257, 2.307), (-.204, 1.253, 2.079), .167, .173, PITCH, Y)
        frond(back, (-.561, 1.172, 2.058), -Y, .349)
    for i in range(3):
        x = -.881 + i * .661
        scantling(back, (x, .993, DESK - .061), (.112, .549, .114), PITCH)
    scantling(back, (0, .967, DESK - .041), (2.811, .606, .082), EDGE)
    scantling(back, (0, .708, DESK - .129), (2.821, .101, .124), paint)
    for s in SIDES:
        for y in (.767, 1.16):
            scantling(back, (s * 1.22, y, .417), (.087, .093, .691), OAK)
    pivot("Bench", (0, .969, DESK), "Frame")


def _door(s, seed, hue):
    p = Part("Flooded portal " + str(s), "Frame")
    for x in (.969, 1.839):
        outer = x > 1
        high = 2.562 if not outer else 2.486 + .148 * ((seed + s + 1) % 3)
        scantling(p, (s * x, -1.169, (high + .079) * .5), (.176, .239, high - .079), PITCH)
        for z in (.181, 2.193):
            scantling(p, (s * x, -1.17, z), (.213, .273, .136), hue)
            stud(p, (s * x, -1.316, z), .026, GOLD)
        if not outer:
            crust(p, (s * x, -1.298, FLOOD), .163)
            scantling(p, (s * .877, -1.188, 1.284), (.061, .209, 2.408), OAK)
        for y in (-1.28, -1.049):
            strut(p, (.893 * s, y, 2.174), (1.352 * s, y, 2.475), .067, .086, OAK, Y)
    for i in range(2):
        course(p, (s * 1.395, -1.173, .292 + i * .441), (.812, .189, .436), seed + i + s)
    plank(p, (s * 1.396, -1.193, .971), (.862, .396, .081), EDGE, .013)
    shells(p, (s * 1.316, -1.271, .416), -Y, 1.53)
    if s == (-1 if seed == 1 else 1):
        stucco = (CHALK, "Plaster_Saffron_DFBE7D", "Plaster_SaltBlue_A9C6C7")[seed]
        plank(p, (s * 1.405, -1.161, 1.725), (.757, .183, 1.439), stucco, .014)
        scantling(p, (s * 1.391, -1.252, 1.291), (.699, .039, .581), WET)
        crust(p, (s * 1.398, -1.284, FLOOD), .672)
        scantling(p, (s * 1.399, -1.283, 1.741), (.719, .104, .116), OAK)
        frond(p, (s * 1.622, -1.287, 1.016), -Y, .377)
        pivot("Plaque", (s * 1.374, -1.454, 1.412), "Frame")
        sign = (sail_sign, boat_sign, salt_sign)[seed]
        sign(p, s * 1.374)
        if seed == 0:
            for t in SIDES:
                strut(p, (s * 1.396 + .247 * t, -1.283, 2.241),
                      (s * 1.396, -1.284, 1.996), .043, .043, hue)
        elif seed == 1:
            for n in range(3):
                x = s * 1.4 + (n - 1) * .191
                dart(p, (x, 2.073), .159, .303 if n == 1 else .189, hue, -1.261)
        else:
            for k in range(3):
                for j in range(2 + k % 2):
                    width = .684 / (2 + k % 2)
                    x = 1.066 + width * (j + .5)
                    course(p, (x, -1.271, 1.863 + k * .176), (width - .007, .075, .169), 2 * k + j)
        p.sweep([(s * 1.191, -1.26, 1.897), (1.284 * s, -1.26, 1.806),
                 (s * 1.215, -1.26, 1.751)], [.014, .007, .003], STONE[2], 4, 1)
    else:
        scantling(p, (s * 1.399, -1.132, 1.702), (.074, .101, 1.438), hue)
        scantling(p, (s * 1.399, -1.141, 1.928), (.69, .099, .079), hue)
        edge = s * 1.693
        strut(p, (s * 1.116, -1.221, 1.657), (edge, -1.229, 1.078), .053, .091, PITCH, Y)
        if seed == 1:
            for t in SIDES:
                strut(p, (1.405, -1.21, 1.936), (1.405 + t * .293, -1.21, 2.286),
                      .046, .046, hue)
            boat(p, (s * 1.412, -1.291, 1.012), .471, RED, .154)
        elif seed == 2:
            for i in range(3):
                course(p, (-1.395 + (i - 1) * .231, -1.205, 2.252 - .067 * (i % 2)),
                       (.224, .231, .267), i + 1)
            for k in range(5):
                crystal(p, 1.411 * s + (k - 2) * .059, -1.259, 1.011,
                        .061, .186 + .126 * sin(.841 * k), .047 * (k - 1.5), SALT if k % 2 else SHARD)
        else:
            p.sweep([(-1.656, -1.302, 2.316), (-1.656, -1.299, 2.096)], .013, CORD, 6, 1)
            period = V((-1.656, -1.307, 2.082))
            p.disk(period, Y, .106, .099, BRONZE, 12)
            p.disk(period - Y * .048, Y, .076, .027, OAK, 12)
            stud(p, period - Y * .069, .028, GOLD)
            p.sweep([period - X * .09, (-1.727, -1.31, 1.678), (-1.678, -1.299, 1.555),
                     (-1.59, -1.299, 1.674), period + X * .072], .014, CORD, 6, 2, Y)
            for i, mat in enumerate((RED, DEEP)):
                y = -1.306 + .141 * i
                p.sweep([(-1.681, y, 1.079), (-1.132, y, 1.079)], .067, mat, 9, 1)
                hoop(p, (-1.392, y, 1.079), .072, .011, CORD, 10, Y, Z)
        frond(p, (s * 1.294, -1.378, .944), -Y, .476)


def _awning(seed, hue):
    p = Part("The last roof timbers", "Frame")
    plank(p, (0, -1.181, 2.458), (3.788, .288, .221), PITCH, .018)
    plank(p, (0, -1.335, 2.452), (1.984, .041, .102), hue)
    for s in SIDES:
        scantling(p, (s * 1.439, -1.184, 2.412), (.899, .232, .172), OAK)
        scantling(p, (s * 1.643, -1.188, .533), (.133, .068, .894), PITCH)
    for s in SIDES:
        stud(p, (s * .938, -1.372, 2.453), .033, GOLD)
        x_end = s * 1.837
        for y in (-1.326, -1.047):
            strut(p, (s * .751, y, 2.384), (s * 1.869, y, 2.592), .102, .086, EDGE, Y)
        length = .921 if s < 0 else .518
        plank(p, (x_end, -1.407 + length * .5, 2.617), (.146, length, .157), PITCH)
        stud(p, (x_end, -1.418, 2.612), .043, BRONZE)
    plank(p, (0, -1.192, 2.787), (.222, .181, .426), hue)
    for t in SIDES:
        dart(p, (0, 2.776), .146, .287, TRIM, -1.19 + t * .095, .026)
    if seed == 0:
        strut(p, (-1.748, -1.171, 2.566), (.018, -1.171, 2.891), .09, .094, EDGE, Y)
        strut(p, (1.132, -1.302, 2.566), (1.612, -1.172, 2.924), .122, .095, PITCH, Y)
        strut(p, (1.281, -1.262, 2.587), (1.748, -1.137, 2.871), .053, .049, EDGE, Y)
        strut(p, (.809, -1.171, 2.576), (.021, -1.171, 2.881), .09, .094, EDGE, Y)
        for i in range(5):
            x = -1.686 + i * .274
            h = 2.679 + .051 * i
            plank(p, (x, -1.133, h), (.279, .697, .104), RED if i % 2 else INK, .018,
                  (.129, -.164, 0))
            if i % 2:
                cut(p, [(x - .108, h - .069), (x + .106, h - .126), (x + .032, h - .312)],
                    .034, BONE, y=-1.448)
    elif seed == 1:
        p.sweep([(-1.84, -1.284, 2.666), (-.016, -1.442, 2.912), (1.84, -1.298, 2.656)], .016, CORD, 6, 2, Z)
        for s in SIDES:
            x = 1.486 * s
            cut(p, [(x - .128, 2.716), (x + .128, 2.716), (x, 2.504)], .036, RED, y=-1.342)
        for j in range(7):
            x = -.783 + .261 * j
            plank(p, (x, -1.079, 2.645), (.252, .789, .105), TEAL if j % 2 else BRINE,
                  .01, (.157, 0, 0))
            cut(p, [(x - .116, 2.599), (x + .116, 2.599), (x + .079, 2.447), (x, 2.412),
                    (x - .097, 2.442)], .032, PAPER if j % 2 else DEEP, y=-1.436, bevel=.097)
    else:
        for j in range(5):
            course(p, (1.46 - .632 * j, -1.175, 2.671), (.604, .307, .205), j, STONE[j])
        for j in range(2):
            course(p, (1.394 - .612 * j, -1.161, 2.851), (.596, .293, .151), j)
        frond(p, (1.437, -1.314, 2.887), -Y, .319)
        for j in range(5):
            crystal(p, -.978 + j * .126, -1.201, 2.746,
                    .127, .189 + .042 * sin(j), .067 * cos(1.63 * j), SHARD if j % 2 else SALT)
    for j in (-2, -1, 1, 2):
        stud(p, (.189 * j, -1.369, 2.455), .023, TRIM)


def _shell(seed, hue):
    _deck(seed)
    _rear(seed, hue)
    for s in SIDES:
        _side(s, seed, hue)
        _door(s, seed, hue)
    _awning(seed, hue)


def sail_loft():
    _shell(0, SALMON)
    canvas()
    stain()


def paper_workshop():
    _shell(1, TEAL)
    paper()
    stain()


def salt_cellar():
    _shell(2, INK)
    salt()
    stain()
