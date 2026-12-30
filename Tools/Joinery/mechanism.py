"""Clockwork gauge, geared lock drive and hand-carried tide signal."""
from __future__ import annotations

from math import cos, pi, radians, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from ceremony import tongue
from joinery import (
    AMBER, BRONZE, CORD, GOLD, IRON, PATINA, SEA, SIDES, SILVER,
    STEEL, TEAL, TRIM, TURQUOISE, WOOD, hoop, plank, rose, seven, spindle, strut, stud,
)
from stone import EMBER, GLINT, KELP, OAK, cut, dart


def tide_dial():
    p = Part("Bolted bronze instrument case", "Frame")
    c = Z * .624
    for s in SIDES:
        for t in SIDES:
            pos = c + (.433 * X * s + .447 * Z * t)
            plank(p, pos, (.248, .156, .278), BRONZE, .028)
            p.disk(pos - Y * .092, Y, .048, .056, GOLD, 6)
            p.disk(pos + Y * .092, Y, .048, .056, IRON, 6)
    p.disk(c, Y, .624, .246, BRONZE, 48)
    p.disk(c - Y * .107, Y, .574, .081, KELP, 48)
    hoop(p, c - Y * .129, .583, .029, GOLD, 48)
    p.disk(c - Y * .145, Y, .488, .043, IRON, 48)
    hoop(p, c - Y * .163, .49, .011, PATINA, 48)
    p.disk(c + Y * .122, Y, .421, .055, IRON, 24)
    for j in range(8):
        d = X * sin(j * pi / 4) + Z * cos(j * pi / 4)
        stud(p, c + d * .518 + Y * .123, .037, TRIM, Y)
        strut(p, c + d * .092 + Y * .157, c + d * .404 + Y * .157, .051, .036, STEEL, Y)
    rose(p, c + Y * .194, .223, Y)
    scale = Part("Reef, harbour and flood scale", "Frame")
    for j in range(9):
        a, b = (-115 + j * 230 / 9, -115 + (j + 1) * 230 / 9)
        arc = [radians(a + 1.33 + (b - a - 2.66) * k / 6) for k in range(7)]
        track = [c + .53 * (X * sin(v) + Z * cos(v)) - .155 * Y for v in arc]
        hue = (TURQUOISE, GLINT, GLINT, PATINA, PATINA, PATINA, GOLD, AMBER, EMBER)[j]
        scale.sweep(track, .022, hue, 6, 1, Y)
    for i in range(-20, 21):
        major = i % 4 == 0
        a = radians(i * 5.75)
        d = Z * cos(a) + X * sin(a)
        start = .332 if major else .395
        strut(scale, c - .173 * Y + d * start, c - .173 * Y + d * .465,
              .018, .026 if major else .013, TRIM if major else SILVER, Y)
        if major:
            stud(scale, c - .172 * Y + d * .29, .014, TRIM, Y)
    for j in range(3):
        row = [(-.191 + .382 * k / 16, -.174, .233 + .041 * j + .017 * sin(.788 * k))
               for k in range(17)]
        scale.sweep(row, .012, GLINT if j > 0 else GOLD, 5, 1, Y)
    for s in SIDES:
        dart(scale, (s * .304, .294), .064, .112, EMBER if s > 0 else GLINT, -.172)
    seven(scale, (0, -.151, .099), .048)
    pivot("Needle", c - .221 * Y, "Frame")
    hand = Part("Counterweighted needle", "Needle")
    cut(hand, [(0, 1.083), (-.053, .631), (-.023, .538), (-.06, .454), (0, .418),
               (.06, .454), (.023, .538), (.053, .631)], .044, GOLD, y=-.212, bevel=.063)
    dart(hand, (0, .823), .041, .342, EMBER, -.237)
    hand.disk(c - .233 * Y, Y, .093, .092, BRONZE)
    hand.disk(c - .277 * Y, Y, .066, .048, TRIM, 8)
    stud(hand, c - .299 * Y, .042, TEAL)
    hand.disk(c - .191 * Y, Y, .032, .093, STEEL)


def _wheel(key, c, teeth, phase, hue):
    """Open spokes and hollow rim, common tooth pitch for both spur gears."""
    pivot(key, c, "Frame")
    p = Part(key + " wheel", key)
    r = teeth * .02
    n = teeth * 2
    for i in range(teeth):
        points = []
        for a, dr in ((-.318, -.047), (-.149, .031), (.149, .031), (.318, -.047)):
            angle = (i + a + phase) * tau / teeth
            points.append((c.x + (r + dr) * cos(angle), c.z + (r + dr) * sin(angle)))
        cut(p, points, .099, hue, y=c.y, bevel=.077)
    # Front and back shoulder bevels are a continuous annulus about the shaft.
    radii = ((r - .102, .061), (r - .046, .061), (r - .036, .052), (r - .036, -.052),
             (r - .046, -.061), (r - .102, -.061), (r - .102, .061))
    rings = [ellipse(c + Y * y, (radius, radius), n, X, Z) for radius, y in radii]
    p.skin(rings, hue, cap=False, soft=False)
    if key == "Gear":
        hoop(p, c - Y * .067, r - .079, .012, GOLD, n)
    for i in range(teeth // 3):
        a = tau * (i * 3 + phase) / teeth
        d = X * cos(a) + Z * sin(a)
        strut(p, c, c + d * (r - .074), .081, .089 if key == "Gear" else .059, hue, Y)
        stud(p, c - .077 * Y + d * (r - .079), .024, TRIM)
        if key == "Gear":
            stud(p, c - .044 * Y + d * .206, .021, GOLD)
    p.disk(c, Y, .138 if key == "Gear" else .088, .201, IRON, 14)
    p.disk(c - Y * .103, Y, .103 if key == "Gear" else .073, .039, GOLD, 10)


def _pulley(p, c):
    for sign in SIDES:
        p.disk(c + .046 * sign * Y, Y, .171, .027, GOLD, 20)
    p.disk(c, Y, .128, .093, WOOD, 18)
    p.disk(c - .059 * Y, Y, .107, .05, SEA, 16)
    for i in range(4):
        stud(p, c + (X * sin(i * pi / 2) + Z * cos(i * pi / 2)) * .073 - .087 * Y, .017, TRIM)


def lock_train():
    back = Part("Chestnut bed plate and bearing blocks", "Frame")
    for i in range(6):
        x = (i - 2.5) * .291
        plank(back, (x, .145, .81), (.29, .129, 1.619), OAK if i % 2 else WOOD, .014)
    for s in SIDES:
        for t in SIDES:
            plank(back, (0, .145 + s * .069, .807 + t * .72), (1.728, .063, .148), IRON)
            for i in (-2, -1, 0, 1, 2):
                stud(back, (i * .384, .145 + s * .104, .807 + t * .72), .027, GOLD, Y)
        for k in range(2):
            strut(back, (s * .787, .248 + .002 * k, .806), (0, .248 + .002 * k, .09 + k * 1.431), .083, .129, STEEL, Y)
        for x, z in ((s * .795, .806), (0, .807 + s * .717)):
            back.disk((x, .281, z), Y, .099, .045, BRONZE, 8)
            stud(back, (x, .307, z), .047, GOLD, Y)
    back.disk((0, .251, .809), Y, .263, .108, IRON, 16)
    rose(back, (0, .303, .809), .372, Y)
    a = V((-.296, -.152, .738))
    b = a + X * .72
    lower = V((b.x, -.031, b.z))
    upper = lower + Z * .524
    _wheel("Gear", a, 24, 0, BRONZE)
    _wheel("Pinion", b, 12, .5, PATINA)
    _pulley(Part("Shaft drum", "Pinion"), lower)
    pivot("Pulley", upper, "Frame")
    _pulley(Part("Driven sheave", "Pulley"), upper)
    for i, c in enumerate((a, b, upper)):
        back.sweep([c - .154 * Y, V((c.x, .132, c.z))], .041, STEEL, 10, 1)
        back.disk(c - .139 * Y, Y, .056, .048, GOLD, 8)
        stud(back, c - Y * .162, .03, SEA)
        back.disk((c.x, .036, c.z), Y, .136 if i == 0 else .099, .107, IRON, 13)
    line = Part("Continuous braided drive rope", "Frame")
    for y in (-.018, .018):
        path = [upper + Y * y + .144 * (X * cos(i * pi / 14) + Z * sin(i * pi / 14)) for i in range(15)]
        path += [lower + Y * y - .144 * (X * cos(i * pi / 14) + Z * sin(i * pi / 14)) for i in range(15)]
        line.rim(path, .017, CORD, 8)
    seven(back, (-.266, .066, 1.364), .096)


def keep_signal():
    cage = Part("Swing handle and vented copper bonnet", "Frame")
    spindle(cage, 0, 0, [(0, .191), (.021, .207), (.054, .207), (.082, .159),
                         (.13, .159), (.153, .191), (.169, .191)], BRONZE, 16)
    spindle(cage, 0, 0, [(.049, .184), (.07, .189), (.099, .179)], KELP, 16)
    spindle(cage, 0, 0, [(.506, .177), (.519, .209), (.548, .214), (.569, .171),
                         (.611, .156), (.669, .093), (.683, .096)], PATINA, 16)
    for z, r in ((.134, .183), (.546, .209), (.681, .096)):
        hoop(cage, Z * z, r, .012, GOLD, 16, X, Y)
    spindle(cage, 0, 0, [(.674, .089), (.704, .051), (.723, .052)], BRONZE, 14)
    for k in range(8):
        d = X * sin(k * tau / 8) + Y * cos(k * tau / 8)
        stud(cage, d * .189 + .122 * Z, .016, GOLD, d)
        cage.disk(d * .161 + Z * .589, d, .024, .016, IRON, 8)
    for s in SIDES:
        for t in SIDES:
            c = X * s * .116 + Y * t * .116
            cage.sweep([c + .149 * Z, c + .535 * Z], .016, GOLD, 7, 1)
        cage.disk((.161 * s, 0, .548), X, .042, .131, GOLD, 9)
    cage.sweep([(-.212, 0, .551), (-.214, 0, .713), (-.132, 0, .823),
                (.132, 0, .823), (.214, 0, .713), (.212, 0, .551)], .015, IRON, 8, 4, Y)
    cage.sweep([(-.126, 0, .827), (.126, 0, .827)], .027, WOOD, 8, 1)
    pivot("Shade", (0, 0, .155), "Frame")
    sleeve = Part("Lift sleeve with opposing green lenses", "Shade")
    wall = ((.157, .139), (.171, .141), (.309, .141), (.327, .136),
            (.327, .125), (.157, .125), (.157, .139))
    sleeve.skin([ellipse(Z * z, (r, r), 16) for z, r in wall],
                lambda i, j: SEA if j < 3 else BRONZE, cap=False, soft=False)
    for z in (.169, .311):
        hoop(sleeve, Z * z, .143, .007, GOLD, 16, X, Y)
    for t in SIDES:
        sleeve.disk((0, .143 * t, .239), Y, .065, .031, GOLD, 14)
        sleeve.disk((0, .158 * t, .239), Y, .05, .021, GLINT, 12)
        sleeve.sweep([(.137 * t, 0, .237), (.209 * t, 0, .237)], .019, BRONZE, 8, 1)
        sleeve.disk((.204 * t, 0, .237), X, .034, .032, TRIM, 8)
    spindle(cage, 0, 0, [(.154, .112), (.191, .093), (.219, .047)], GOLD)
    pivot("Flame", (0, 0, .217), "Frame")
    fire = Part("Signal wick", "Flame")
    tongue(fire, (0, 0, .217), .249, .079, AMBER)
    tongue(fire, (.006, -.042, .219), .191, .052, EMBER, -1)
