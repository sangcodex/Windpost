"""The last height marks, a broken quay, the missing tally, and a fouled anchor."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from joinery import (
    BRONZE, CORD, GOLD, IRON, SIDES, STEEL, TRIM, hoop, plank, strut, stud,
)
from stone import cut, dart
from trade import RED
from weather import (
    BRINE, CHALK, EDGE, FLOOD, INK, OAK, PITCH, RUST, SALT, broken_post, course,
    crust, frond, shells, stain, tally,
)


def _marks(p, s, heights, hue):
    for i, z in enumerate(heights):
        width = .097 + .069 * (1 + sin(12.61 * i + z * 2.69)) * .5
        x = s * (1.152 - width * .5)
        cut(p, [(x - width * .5, z - .009), (x + width * .5, z - .015),
                (x + width * .421, z + .021), (x - width * .5, z + .014)],
            .016, hue, y=-.149)
        if i == len(heights) - 1 or not i:
            dart(p, (s * .958, z), .044, .064, GOLD, -.153)
        else:
            strut(p, (s * .968, -.153, z - .027), (s * .936, -.153, z + .034), .013, .017, EDGE, Y)


def notched_jamb():
    posts = Part("Oak doorway washed clean of its house", "Frame")
    for s in SIDES:
        x = s * 1.041
        course(posts, (x, 0, .141), (.38, .448, .282), 2)
        plank(posts, (x, 0, 1.284), (.269, .294, 2.339), OAK, .018)
        for h in (.302, 1.926, 2.184):
            plank(posts, (x, 0, h), (.326, .353, .106), BRINE if h > 1 else IRON)
            for t in SIDES:
                stud(posts, (x, .187 * t, h), .036, BRONZE if h < 1 else GOLD, Y)
        plank(posts, (s * 1.181, .04, 1.226), (.045, .184, 1.812), PITCH)
        strut(posts, (s * 1.101, .149, 2.125), (s * .712, .15, 2.354), .081, .077, PITCH, Y)
        crust(posts, (x, -.153, FLOOD), .235)
        crust(posts, (x, .153, FLOOD), .235, Y)
        shells(posts, (x, -.225, .161), -Y, 1.072)
        posts.sweep([(x + .031 * s, -.149, .428), (x + .063 * s, -.151, .489),
                     (x + .029 * s, -.147, .553), (x + .074 * s, -.148, .731)],
                    [.006, .013, .004, .002], PITCH, 4, 1)
    plank(posts, (0, 0, 2.377), (2.5, .373, .207), PITCH, .019)
    plank(posts, (0, 0, 2.511), (2.451, .327, .058), EDGE)
    for s in SIDES:
        tally(posts, (0, .192 * s, 2.376), .086, Y * s)
        for x in (-1.031, 1.031):
            stud(posts, (x, .196 * s, 2.376), .048, GOLD, s * Y)
    marks = Part("Two different childhoods", "Frame")
    _marks(marks, -1, (.647, .754, .841, .983, 1.103, 1.241, 1.378), CHALK)
    _marks(marks, 1, (.643, .751, .844, .975), RED)
    for s, z, hue in ((-1, 1.378, BRINE), (1, .975, RED)):
        mark = V((1.044 * s, -.176, z))
        marks.sweep([mark, mark - .119 * Z + .041 * s * X], .006, CORD, 6, 1)
        dart(marks, (1.086 * s, z - .164), .099, .133, hue, -.182)
        stud(marks, mark, .021, GOLD)
        stud(marks, mark + .042 * s * X - .166 * Z - .018 * Y, .019, TRIM)
    frond(posts, (1.094, -.174, 1.868), -Y, .261, 3)
    pivot("TallMark", (-1.042, -.191, 1.378), "Frame")
    pivot("LastMark", (1.042, -.191, .975), "Frame")
    stain()


def quay_ruin():
    wall = Part("Staggered wave-break with loose coping", "Frame")
    for i in range(5):
        course(wall, ((i - 2) * .556, 0, .122), (.547, .602, .244), i + 1)
    for i in range(6):
        x = (i - 2.5) * .451
        if i == 3:
            course(wall, (x, .009, .299), (.402, .438, .11), 0)
        else:
            course(wall, (x, 0, .362), (.437, .534, .244), i * 3 + 1)
    for x, width in ((-.727, 1.307), (.887, .926)):
        course(wall, (x, 0, .53), (width, .588, .131), 1, SALT)
    broken_post(wall, -.951, .002, .559, 1.181, .196, mat=OAK)
    broken_post(wall, 1.092, -.021, .557, .911, .176, 7, PITCH)
    for x, h in ((-.951, 1.023), (1.092, .773)):
        plank(wall, (x, 0, .649), (.238, .259, .108), STEEL)
        for k in range(3):
            hoop(wall, (x, 0, h - .039 * k), .134, .022, CORD, 10, X, Y)
    strut(wall, (-1.321, .036, 1.091), (-.154, .046, 1.036), .11, .124, BRINE, Y)
    strut(wall, (-.351, .039, 1.021), (-.117, .031, 1.118), .071, .043, EDGE, Y)
    wall.sweep([(-.928, -.12, .948), (-.516, -.163, .786), (.207, -.194, .631),
                (.78, -.151, .657), (1.082, -.133, .721)], .026, CORD, 7, 3, Y)
    for x, z, facing in ((-.782, .318, -1), (.528, .412, -1), (1.089, .159, 1)):
        shells(wall, (x, facing * (.263 if z > .28 else .303), z), Y * facing, 1.24)
    frond(wall, (-.371, -.29, .601), -Y, .391)
    frond(wall, (.976, .286, .593), Y, .371)
    crust(wall, (-.872, -.307, .129), .681)
    stain()


def berth_tally():
    pole = Part("A nailed tally for the unregistered berth", "Frame")
    for s in SIDES:
        x = .467 * s
        course(pole, (x, 0, .123), (.341, .447, .246), 1)
        broken_post(pole, x, .0, .176, 1.424 + s * .061, .191, s)
        for z in (.256, .391):
            hoop(pole, (x, 0, z), .125, .027, BRONZE, 9, X, Y)
        shells(pole, (x, -.224, .129), -Y, 1.129)
    outline = [(-.776, .674), (-.708, .881), (-.763, 1.199), (-.619, 1.251),
               (.518, 1.224), (.733, 1.171), (.639, 1.092), (.778, 1.037),
               (.603, .972), (.742, .899), (.697, .721), (.264, .668), (.081, .741),
               (-.033, .682), (-.426, .718)]
    cut(pole, outline, .221, EDGE, bevel=.073)
    panel = Part("Six worn marks and the seventh glint", "Frame")
    for s in SIDES:
        cut(panel, [(x * .964, .944 + (z - .944) * .841) for x, z in outline],
            .041, INK, y=.118 * s)
        tally(panel, (0, s * .151, .956), .148, Y * s)
        for t in SIDES:
            for z in (.814, 1.106):
                stud(panel, (t * .554, .144 * s, z), .026, GOLD, Y * s)
        crust(panel, (.403 * s, .129 * s, .742), .409, Y * s)
    frond(panel, (-.562, -.112, .739), -Y, .406)
    pivot("Seventh", (.444, -.164, 1.087), "Frame")
    stain()


def _chain(p, points, radius):
    # Alternating oval links on a sampled centreline, including the return under the stock.
    for i, c in enumerate(points):
        d = (points[min(len(points) - 1, i+1)] - points[max(0, i-1)]).normalized()
        side = d.cross(Y if abs(d.y) < .92 else Z).normalized()
        v = side if i % 2 else d.cross(side)
        edge = ellipse(c, (radius * 1.63, radius), 10, d, v)
        p.rim(edge, radius * .291, RUST if i % 4 == 0 else STEEL, 6)


def wreck_anchor():
    iron = Part("Corroded shank and flukes", "Frame")
    iron.sweep([(0, 0, .046), (0, 0, .196), (0, 0, 1.182), (0, 0, 1.466)],
               [.119, .106, .076, .094], IRON, 8, 1, X, power=.419, soft=False)
    iron.sweep([(-.603, 0, 1.189), (.603, 0, 1.189)], .084, OAK, 10, 1)
    for s in SIDES:
        iron.sweep([(0, 0, .122), (.273 * s, 0, .159), (.479 * s, 0, .31), (.621 * s, 0, .569)],
                   [.114, .108, .085, .061], IRON, 8, 3, Y, power=.591, soft=False)
        cut(iron, [(s * .398, .593), (s * .726, .864), (s * .791, .393), (s * .623, .492)],
            .123, STEEL, bevel=.151)
        for x in (.496, .306):
            iron.disk((x * s, 0, 1.189), X, .099, .068, BRONZE, 9)
        shells(iron, (s * .363, -.085, .233), -Y, .973)
    iron.disk((0, 0, 1.377), Z, .104, .104, BRONZE, 10)
    hoop(iron, (0, 0, 1.577), .146, .037, RUST, 18)
    iron.disk((0, 0, .177), Y, .124, .252, STEEL, 11)
    stud(iron, (0, -.132, .177), .074, GOLD)
    chain = Part("Alternating fouled mooring chain", "Frame")
    circle = [V((.161 * cos(i * tau / 10), .162 * sin(i * tau / 10), .336 + .0293 * i))
              for i in range(23)]
    _chain(chain, circle, .048)
    loose = [V((-.537 + i * .1074, -.152, 1.201 - .327 * sin(i * pi / 10))) for i in range(11)]
    for t in SIDES:
        bend = [V((t * .537, y, z)) for y, z in ((-.093, 1.286), (.018, 1.311),
                                                 (.109, 1.263), (.138, 1.141), (.122, 1.036))]
        loose = bend[::-1] + loose if t < 0 else loose + bend
    _chain(chain, loose, .054)
    frond(iron, (-.393, -.096, 1.211), -Y, .469, 4)
    frond(iron, (.638, -.062, .572), -Y, .298, 3)
    pivot("Ring", (0, 0, 1.577), "Frame")
    stain()
