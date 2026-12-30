"""Returning terns and the harbour bell, repeated in bronze, enamel and lamplight."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, X, Y, Z, pivot
from ceremony import tongue
from joinery import (
    BRONZE, CHERRY, DARK, GOLD, IRON, PATINA, SEA, SIDES, SILVER, STEEL,
    TEAL, TRIM, hoop, plank, spindle, strut, stud,
)
from stone import FLAX, GLINT, KELP, cut, dart

OCHRE = "Brass_Copper_C37D3B"
INK = "Paint_BlackTide_1D3946"
SEAFOAM = "Paint_Foam_B8F3D7"
RED = "Paint_FiredClay_C84D35"
COPPER = "Brass_CastBell_B76F37"
BLACK = "Metal_DeepSound_433D40"
WHITE = "Paint_Ivory_FAF2CA"


def bird(p, c, width, flip=1, mat=WHITE):
    """A split-tailed tern banking into the wind."""
    x, y, z = c
    wing = [(-.53, .268), (-.228, .232), (-.02, .096), (.22, .387), (.556, .502),
            (.292, .234), (.134, -.089), (.286, -.328), (.024, -.189), (-.195, -.37),
            (-.079, -.112), (-.285, .091)]
    cut(p, [(x + u * width * flip, z + v * width) for u, v in wing], .046 * width, mat, y=y, bevel=.054)


def bell_badge(p, c, width, color=GOLD):
    x, y, z = c
    profile = [(-.451, -.292), (-.346, -.18), (-.265, .16), (-.195, .277),
               (-.092, .341), (-.081, .434), (.079, .434), (.095, .343),
               (.191, .271), (.279, .173), (.343, -.18), (.459, -.292)]
    cut(p, [(x + width * u, z + width * v) for u, v in profile],
        .051 * width, color, y=y, bevel=.044)
    p.disk((x, y, z - .324 * width), Y, .087 * width, .059 * width, TRIM, 10)
    for s in SIDES:
        strut(p, (x - width * .328, y + s * .029 * width, z - width * .177),
              (x + width * .328, y + s * .029 * width, z - width * .177),
              .012, .035 * width, OCHRE, Y)


def _crest_wave(p, y, z, width, mat):
    pts = [(width * (i / 16 - .5), y, z + .049 * width * sin(i * pi / 4)) for i in range(17)]
    p.sweep(pts, width * .019, mat, 6, 1, Y)


def house_crest():
    board = Part("Rebated oak shield and riveted brass edge", "Frame")
    outer = [(0, 1.472), (.219, 1.322), (.55, 1.381), (.521, .803),
             (.429, .436), (.192, .168), (0, 0), (-.192, .168), (-.429, .436),
             (-.521, .803), (-.55, 1.381), (-.219, 1.322)]

    def scaled(r):
        return [(x * r, .762 + (z - .762) * r) for x, z in outer]

    cut(board, outer, .14, CHERRY, bevel=.04)
    cut(board, scaled(.989), .054, GOLD, y=-.086, bevel=.041)
    cut(board, scaled(.868), .042, BRONZE, y=-.114, bevel=.057)
    cut(board, scaled(.826), .052, SEA, y=-.123, bevel=.045)
    for x, z in scaled(.933):
        stud(board, (x, -.113, z), .018, TRIM)
    for z in (.574, 1.096):
        plank(board, (0, .081, z), (.619, .065, .083), DARK, .013)
        for s in SIDES:
            stud(board, (.208 * s, .116, z), .022, BRONZE, Y)
    hoop(board, (0, .117, 1.168), .097, .018, GOLD, 13)
    crest = Part("The lost light below two homeward terns", "Frame")
    for s in SIDES:
        bird(crest, (.239 * s, -.16, 1.077), .274, s)
        dart(crest, (.351 * s, .896), .065, .097, GOLD, -.159, .028)
    bell_badge(crest, (0, -.158, .908), .493)
    dart(crest, (0, 1.211), .084, .174, GLINT, -.159, .037)
    _crest_wave(crest, -.158, .662, .772, GLINT)
    _crest_wave(crest, -.158, .579, .716, SILVER)
    for i in range(-3, 4):
        x = .089 * i
        z = .308 + .051 * abs(i)
        crest.disk((x, -.157, z), Y, .039 if i else .061, .024, GOLD, 9)
        stud(crest, (x, -.174, z), .023 if i else .044, GLINT if not i else TRIM)
    pivot("Hook", (0, .117, 1.265), "Frame")


def _bell_shell():
    shell = Part("Lost-wax casting, open mouth and turned sound bow", "Yoke")
    profile = [(-1.988, .875), (-1.972, .933), (-1.912, .95), (-1.861, .946),
               (-1.836, .881), (-1.752, .808), (-1.605, .729), (-1.429, .662),
               (-1.146, .572), (-.851, .543), (-.762, .51), (-.718, .438), (-.67, .28),
               (-.66, .117), (-.732, .114), (-.763, .277), (-.819, .423), (-.934, .453),
               (-1.194, .494), (-1.473, .57), (-1.701, .661), (-1.871, .743),
               (-1.986, .791), (-1.988, .875)]
    shell.loft([(z, r, r) for z, r in profile],
               lambda i, j: BLACK if 14 <= j < 22 else OCHRE if j in (1, 2, 9) else COPPER,
               44, cap=False)
    for z, r, thickness, hue in ((-1.847, .918, .019, GOLD), (-1.751, .808, .023, BRONZE),
                                  (-1.641, .754, .021, GOLD), (-1.566, .715, .024, GOLD),
                                  (-1.446, .665, .024, PATINA), (-.974, .566, .029, GOLD),
                                  (-.899, .556, .019, PATINA), (-.791, .528, .029, GOLD)):
        hoop(shell, Z * z, r, thickness, hue, 40, X, Y)
    for j in range(28):
        a = tau * j / 28
        radial = X * sin(a) - Y * cos(a)
        side = Z.cross(radial)
        start = radial * .679 - Z * 1.462
        shell.sweep([start, radial * .705 - Z * 1.511, radial * .716 - Z * 1.569],
                    [(.008, .012), (.047, .024), (.009, .015)],
                    TRIM if j % 4 else PATINA, 4, 1, side, soft=False)
    for j in range(14):
        a = tau * j / 14
        radial = X * sin(a) - Y * cos(a)
        c = radial * .599 - Z * 1.178
        normal = (radial + .215 * Z).normalized()
        shell.disk(c, normal, .122 if j % 7 else .179, .031, GOLD, 16)
        shell.disk(c + normal * .018, normal, .098 if j % 7 else .152, .042, SEA, 13)
        if j % 7:
            stud(shell, c + normal * .046, .042, TRIM, normal)
        stud(shell, radial * .653 - Z * 1.351, .037, GOLD, normal)
    for s in SIDES:
        # Tilt the bird with the curved wall so its feet also meet the enamel.
        start = len(shell.verts)
        bird(shell, (0, s * .641, -1.171), .207, s, GLINT)
        for i in range(start, len(shell.verts)):
            x, y, z = shell.verts[i]
            shell.verts[i] = (x, y - s * .215 * (z + 1.171), z)
    hoop(shell, -Z * 1.953, .779, .027, BRONZE, 36, X, Y)
    for k in range(7):
        a = tau * k / 7
        d = X * cos(a) + Y * sin(a)
        shell.sweep([d * .392 - Z * .722, d * .216 - Z * .511, d * .048 - Z * .549],
                    .059, BRONZE, 8, 3, Z.cross(d))


def crown_bell():
    posts = Part("Ceiling plate and gudgeon bearings", "Frame")
    plank(posts, (0, 0, -.062), (1.891, .539, .124), DARK, .013)
    for s in SIDES:
        x = s * .807
        plank(posts, (x, 0, -.223), (.169, .398, .342), STEEL, .029)
        posts.disk((x, 0, -.31), X, .175, .214, BRONZE, 16)
        posts.disk((x * 1.134, 0, -.31), X, .116, .056, GOLD, 13)
        for t in SIDES:
            stud(posts, (x, .208 * t, -.185), .035, GOLD, Y)
    pivot("Yoke", (0, 0, -.31), "Frame")
    beam = Part("Crossbeam and bell crown", "Yoke")
    beam.sweep([(-.929, 0, -.31), (.929, 0, -.31)], .084, IRON, 12, 1)
    plank(beam, (0, 0, -.31), (1.361, .225, .213), CHERRY, .017)
    for s in SIDES:
        plank(beam, (.404 * s, 0, -.313), (.139, .242, .235), KELP)
        for t in SIDES:
            stud(beam, (.404 * s, .137 * t, -.31), .044, GOLD, Y)
    spindle(beam, 0, 0, [(-.686, .218), (-.632, .284), (-.547, .207), (-.496, .143), (-.354, .129)],
            OCHRE, 17)
    _bell_shell()
    pivot("Clapper", (0, 0, -.744), "Yoke")
    clapper = Part("Counterweighted wrought iron tongue", "Clapper")
    clapper.sweep([(0, 0, -.679), (0, 0, -2.11)], .067, STEEL, 12, 1)
    clapper.oval((0, 0, -1.988), (.166, .166, .18), IRON, 13, 7)
    clapper.disk((0, 0, -1.982), Z, .177, .06, GOLD, 15)
    hoop(clapper, (0, 0, -2.202), .091, .021, BRONZE, 16)


def seventh_light():
    case = Part("Two little skiffs bringing a lamp home", "Frame")
    spindle(case, 0, 0, [(0, .173), (.027, .201), (.061, .185), (.077, .121),
                         (.092, .156), (.113, .146), (.141, .062)], BRONZE, 14)
    hoop(case, (0, 0, .051), .194, .012, GOLD, 16, X, Y)
    for s in SIDES:
        case.sweep([(s * .067, .0, .054), (s * .211, 0, .131),
                    (s * .251, 0, .304), (s * .194, 0, .413), (s * .073, 0, .519)],
                   [(.036, .044), (.053, .07), (.018, .028), (.019, .036), (.024, .045)],
                   PATINA, 7, 3, X, power=.811)
        for t in SIDES:
            bird(case, (s * .178, .113 * t, .164), .136, s, GOLD)
            strut(case, (s * .141, t * .123, .171), (s * .062, t * .042, .123), .024, .023, GOLD)
        case.sweep([(s * .064, -.141, .114), (s * .177, -.148, .251),
                    (s * .186, -.083, .394), (s * .119, 0, .467)], .012, GOLD, 6, 2, Y)
        case.sweep([(s * .064, .141, .114), (s * .177, .148, .251),
                    (s * .186, .083, .394), (s * .119, 0, .467)], .012, GOLD, 6, 2, Y)
    spindle(case, 0, 0, [(.443, .171), (.461, .18), (.476, .154), (.513, .132),
                         (.544, .074), (.579, .052)], SEA, 14)
    hoop(case, Z * .464, .179, .012, TRIM, 19, X, Y)
    hoop(case, Z * .627, .075, .012, GOLD, 17)
    for j in range(7):
        a = tau * j / 7
        d = X * sin(a) - Y * cos(a)
        stud(case, d * .143 + Z * .5, .019, TRIM if j else TEAL, d)
    case.disk((0, 0, .152), Z, .074, .064, GOLD, 11)
    case.sweep([(0, 0, .146), (0, 0, .247)], .016, BLACK, 7, 1)
    pivot("Flame", (0, 0, .202), "Frame")
    fire = Part("Seventh tide flame", "Flame")
    tongue(fire, (0, 0, .191), .241, .084, FLAX)
    tongue(fire, (.0, -.041, .187), .175, .063, GLINT, -1)
    for j in range(3):
        stud(fire, (.077 - .008 * j, -.021, .351 + .027 * j), .009, GLINT, Z)
