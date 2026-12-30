"""A lock keeper's seven tide staffs, chart book and concealed key drawer."""
from __future__ import annotations

from math import pi, sin

from atelier import Part, V, X, Y, Z, pivot
from finish import ASH, BONE, INK, IVORY, OAK, PAPER, RED, RIVER, SALT, chip, key, spray
from joinery import (
    BRONZE, CHERRY, DARK, GOLD, LEATHER, PATINA, SEA, SIDES,
    TEAL, TRIM, WOOD, handle, hoop, panel, plank, spindle, strut, stud,
)
from regalia import bird
from stone import GLINT, cut

TOP = .816
TIDES = (.172, .247, .183, .28, .234, .269, .402)


def _leg(p, x, y):
    spindle(p, x, y, [(0, .068), (.038, .079), (.119, .077), (.166, .047),
                      (.231, .066), (.288, .056), (.527, .046), (.629, .097),
                      (.697, .077), (.778, .062)], WOOD, 10)
    for z, r in ((.067, .085), (.232, .069), (.599, .087), (.671, .091)):
        p.disk((x, y, z), Z, r, .031, GOLD if z in (.232, .671) else TEAL, 10)


def _case():
    p = Part("Desk carcass, raised shelf and sliding cabinet", "Frame")
    plank(p, (0, 0, TOP - .042), (1.802, .851, .084), CHERRY, .016)
    plank(p, (0, 0, TOP - .08), (1.777, .819, .023), GOLD)
    plank(p, (0, 0, TOP - .127), (1.679, .754, .088), OAK)
    for s in SIDES:
        _leg(p, -.72, .283 * s)
        plank(p, (-.72, .3 * s, .682), (.156, .154, .091), OAK)
        x = .536 + .273 * s
        plank(p, (x, 0, .399), (.067, .666, .651), OAK)
        plank(p, (x, -.319, .406), (.084, .053, .593), TEAL)
        for z in (.181, .625):
            stud(p, (x, -.351, z), .022, GOLD)
        for t in SIDES:
            plank(p, (x, t * .262, .052), (.094, .114, .104), DARK)
    plank(p, (.536, .301, .394), (.552, .056, .68), DARK)
    for z, h in ((.117, .063), (.368, .049), (.573, .032)):
        plank(p, (.536, 0, z), (.613, .698, h), WOOD)
        plank(p, (.536, -.342, z), (.59, .023, .02), BRONZE)
    panel(p, (.536, -.301, .486), .462, .174, SEA)
    handle(p, (.536, -.358, .496), .032)
    for j in range(3):
        plank(p, (.514, -.018, .607 + .031 * j), (.352, .426, .029),
              PAPER if j != 1 else LEATHER, .006, tilt=(0, 0, .1 * (j - 1)))
    plank(p, (-.72, 0, .164), (.085, .607, .068), CHERRY)
    plank(p, (-.241, .263, .263), (1.031, .079, .096), WOOD)
    strut(p, (-.708, .26, .242), (-.23, .261, .68), .068, .073, OAK, Y)
    chip(p, (-.341, -.425, .786), .221)
    chip(p, (.538, -.35, .128), .159, SALT)


def _secret():
    pivot("Secret", (.536, -.299, .246), "Frame")
    p = Part("False plinth with waxed lining and a wrapped key", "Secret")
    plank(p, (.536, -.299, .246), (.447, .061, .181), WOOD)
    plank(p, (.536, -.331, .246), (.421, .018, .143), TEAL)
    spray(p, (.536, -.345, .248), .339, TRIM)
    for s in SIDES:
        stud(p, (.536 + s * .183, -.346, .245), .016, BRONZE)
        plank(p, (.536 + .202 * s, -.043, .229), (.027, .452, .106), ASH)
    plank(p, (.536, .184, .228), (.409, .028, .109), OAK)
    plank(p, (.536, -.051, .187), (.419, .481, .024), OAK)
    plank(p, (.536, -.051, .201), (.366, .413, .012), RIVER)
    plank(p, (.543, -.103, .213), (.299, .211, .011), PAPER, .004, tilt=(0, 0, .087))
    for j in range(7):
        stud(p, (.421 + .036 * j, -.046, .221), .009, RED if j == 6 else INK, Z)
    pivot("Key", (.529, -.129, .228), "Secret")
    key(Part("Key to the missing pier", "Key"), (.399, -.129, .228), .255)


def _staffs():
    p = Part("One flood after another", "Frame")
    plank(p, (0, .341, 1.151), (1.542, .068, .654), SEA, .018)
    crest = [(-.808, 1.458), (-.751, 1.556), (-.362, 1.536), (0, 1.695),
             (.362, 1.536), (.751, 1.556), (.808, 1.458)]
    cut(p, crest, .088, OAK, y=.328, bevel=.037)
    for s in SIDES:
        plank(p, (.768 * s, .312, 1.157), (.072, .11, .722), CHERRY)
        p.disk((.768 * s, .311, 1.517), Z, .062, .059, GOLD, 10)
        stud(p, (s * .768, .251, .903), .019, GOLD)
        strut(p, (s * .763, .014, .812), (s * .763, .32, 1.193), .05, .047, BRONZE)
    bird(p, (0, .277, 1.565), .202, -1, IVORY)
    for z in (.857, 1.473):
        plank(p, (0, .301, z), (1.507, .067, .039), GOLD)
    for j, tide in enumerate(TIDES):
        x = (j - 3) * .199
        height = .551 if j == 6 else .489 + .076 * sin(j * pi / 6)
        plank(p, (x, .257, .888 + height * .5), (.136, .069, height),
              ASH if j % 2 == 0 else OAK, .009)
        plank(p, (x, .221, .936 + tide * .5), (.125, .011, tide + .031), PATINA, .004)
        for k in range(10):
            strut(p, (x - .057, .212, .949 + .04 * k),
                  (x + (.007 if k % 3 else .039), .212, .949 + .04 * k),
                  .009, .009, IVORY if k < 1 + tide * 25 else BONE, Y)
        plank(p, (x, .21, .949 + tide), (.149, .022, .027), RED if j == 6 else TRIM, .004)
        stud(p, (x, .215, .854 + height), .023, GLINT if j == 6 else BRONZE)
        stud(p, (x, .215, .911), .013, BRONZE)
    pivot("HighWater", (.597, .196, 1.351), "Frame")


def _ledger():
    p = Part("Ink strokes and seven sounded depths", "Frame")
    x, y = -.184, -.091
    plank(p, (x, y, TOP + .017), (.79, .492, .034), LEATHER, .008)
    p.sweep([(x, y - .254, TOP + .036), (x, y + .254, TOP + .036)], .034, DARK, 9, 1, X)
    pivot("Log", (x, y, TOP + .11), "Frame")

    def page(s, u, v, extra=.0):
        height = TOP + .068 + sin(pi * u) * .035 - .007 * u
        return V((x + s * (.015 + u * .352), y + v * .221, height + extra))

    for s in SIDES:
        plank(p, (x + s * .187, y, TOP + .048), (.368, .451, .04), BONE, .005)
        order = range(13) if s > 0 else range(12, -1, -1)
        rows = [[page(s, j / 12, v, d) for j in order] for v, d in
                ((-1, -.04), (-1, 0), (1, 0), (1, -.04))]
        p.skin(rows, lambda i, j: PAPER if j == 1 else BONE, cap=False, closed=False, soft=False)
    for j in range(7):
        path = [page(-1, .094 + .708 * k / 8, .487 - .174 * j, .002) for k in range(9)]
        p.stitch(path, INK, .049 + .004 * (j % 3), .004, .733)
    for j in range(4):
        line = [page(1, .084 + k * .102, -.534 + .347 * j, .001) for k in range(9)]
        p.sweep(line, .0027, LEATHER, 4, 1, Z)
    trace = [page(1, .092 + j * .128, tide * 4.18 - 1.078, .005) for j, tide in enumerate(TIDES)]
    p.sweep(trace, .008, RIVER, 5, 2, Z)
    for j, v in enumerate(trace):
        stud(p, v + .004 * Z, .013, RED if j == 6 else TEAL, Z)
    p.sweep([(x, .143, .875), (x, -.307, .884), (x, -.369, .852), (x, -.377, .828)],
            [(.022, .007)] * 4, RED, 5, 1, X)


def _ink():
    p = Part("Capped inkwell and split tern feather", "Frame")
    x, y = .518, -.056
    spindle(p, x, y, [(TOP, .077), (.849, .093), (.931, .091), (.967, .046),
                      (.992, .039), (1.008, .059)], RIVER, 9)
    hoop(p, (x, y, .993), .045, .012, GOLD, 12, X, Y)
    hoop(p, (x, y, .856), .091, .008, GOLD, 12, X, Y)
    c = V((x, y, 1.004))
    p.sweep([c, c + X * .064 + Z * .198, c + X * .163 + Z * .327],
            [.009, .009, .003], BRONZE, 6, 2)
    for j in range(7):
        p.sweep([c + .019 * (j + 1) * X + Z * (.115 + j * .029),
                 c + (.116 + j * .01) * X + Z * (.139 + j * .029)],
                [(.021, .012), (.003, .007)], IVORY, 5, 1, Z)
    for j in range(2):
        y = -.172 - j * .083
        p.sweep([(-.779, y, .862), (-.647, y, .862)], .043, PAPER, 9, 1)
        p.disk((-.719, y, .862), X, .046, .032, RED, 10)


def keeper_desk():
    _case()
    _secret()
    _staffs()
    _ledger()
    _ink()
