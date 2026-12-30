"""Six pennants, a hidden sound, the keeper's citadel and the movable compass."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    BRONZE, CHERRY, CLOTH, CREAM, DARK, GOLD, PATINA, SEA, SIDES,
    TEAL, TRIM, WOOD, hoop, plank, rose, spindle, strut, stud,
)
from stone import CHALK, FLAX, GLINT, KELP, MOSS, cut, dart

DEEP = "Paint_OldSound_174965"
SHALLOWS = "Paint_Lagoon_0B9399"
REEDS = "Paint_Sandgrass_AEBF6A"
COVE = "Paint_Saltmarsh_75B978"
SAND = "Stone_QuaySand_F5D282"
LIGHT = "Paint_SaltCrystal_8CDECE"
FLAG = "Fabric_Beacon_E4493B"
PORTS = ((-.976, .269), (-.711, -.261), (-.291, -.411),
         (.235, -.405), (.877, .333), (.397, .469))


def _stand():
    base = Part("Braced trestles of the pilots' table", "Frame")
    for s in SIDES:
        x = s * 1.056
        plank(base, (x, 0, .052), (.34, 1.337, .104), DARK, .018)
        plank(base, (x, 0, .123), (.268, 1.223, .049), BRONZE, .009)
        plank(base, (x, 0, .173), (.206, 1.163, .076), WOOD, .012)
        plank(base, (x, 0, .661), (.249, 1.383, .119), DARK, .014)
        for t in SIDES:
            y = .416 * t
            spindle(base, x, y, [(.173, .117), (.241, .131), (.304, .079), (.476, .077),
                                  (.569, .121), (.671, .122)], CHERRY)
            for z, r in ((.255, .122), (.532, .112), (.582, .13)):
                base.disk((x, y, z), Z, r, .029, GOLD if z != .532 else TEAL, 10)
            strut(base, (.617 * s, .452 * t, .682), (.997 * s, y, .316), .083, .088, DARK, Y)
        plank(base, (x, 0, .393), (.142, .307, .446), SEA)
        for j in (-1, 0, 1):
            stud(base, (s * 1.132, j * .089, .393), .023, TRIM, X)
    plank(base, (0, 0, .364), (2.194, .133, .151), WOOD)
    plank(base, (0, 0, .706), (2.562, 1.462, .101), CHERRY, .014)
    for s in SIDES:
        plank(base, (0, .731 * s, .696), (2.289, .034, .115), SEA)
        for j in range(-4, 5):
            dart(base, (.248 * j, .701), .112, .079, GOLD, s * .748)
    rim = Part("Chart frame and indexing notches", "Frame")
    plank(rim, (0, 0, .774), (2.72, 1.58, .097), WOOD, .018)
    plank(rim, (0, 0, .831), (2.661, 1.523, .038), BRONZE, .009)
    plank(rim, (0, 0, .846), (2.551, 1.425, .011), DEEP, .003)
    for s in SIDES:
        for j in range(-11, 12):
            x = .106 * j
            length = .041 if j % 3 else .068
            strut(rim, (x, .693 * s, .852), (x, (.693 + length) * s, .852), .011, .009, TRIM)
        for t in SIDES:
            plank(rim, (s * 1.266, t * .695, .84), (.168, .163, .047), GOLD, .011, trim=BRONZE)
            stud(rim, (s * 1.266, t * .697, .866), .03, PATINA, Z)
        for j in range(-5, 6):
            y = .101 * j
            strut(rim, (s * 1.261, y, .852), (s * 1.314, y, .852), .011, .009, TRIM, Y)


def _relief(p, x, y, rx, ry, phase, little=False):
    n = 12 if little else 28
    coast = []
    for j in range(n):
        a = j * tau / n
        r = 1 + .192 * sin(4 * a + phase) + .11 * sin(7 * a + phase * 1.7)
        coast.append(V((rx * r * cos(a), ry * r * sin(a), 0)))
    rows = []
    for z, w in ((.85, 1.149), (.861, 1.097), (.866, 1), (.886, .914), (.892, .808)):
        rows.append([V((x, y, z)) + v * w for v in coast])
    p.skin(rows, lambda i, j: (SHALLOWS, LIGHT, SAND, COVE if not little else REEDS)[j], soft=False)
    p.rim(rows[2], .005, TRIM, 4)


def _harbour(p, x, y, index):
    c = V((x, y, .87))
    p.disk(c, Z, .052, .044, EDGE, 10)
    p.disk(c + Z * .022, Z, .045, .013, GOLD, 9)
    p.sweep([c + Z * .024, c + Z * .213], .009, BRONZE, 6, 1)
    stud(p, c + Z * .213, .017, TRIM, Z)
    d = -1 if index == 4 else 1
    cloth = [(x, 1.007), (x + d * .13, 1.043), (x, 1.077)]
    cut(p, cloth, .022, FLAG if index % 2 else CREAM, y=y)
    heading = V((-.111 - x, .117 - y, 0)).normalized()
    normal = Z.cross(heading)
    for s in SIDES:
        foot = c + .022 * s * normal - .016 * Z
        strut(p, foot + .045 * heading, foot + .165 * heading, .013, .018, DARK, normal)
    for i in range(4):
        pt = c + heading * (.054 + i * .034)
        strut(p, pt - .036 * normal, pt + .036 * normal, .023, .011, EDGE, heading)


EDGE = "Wood_ScaleModel_C0894E"


def _citadel(p):
    c = V((-.133, .11, .884))
    plank(p, c + Z * .059, (.331, .243, .121), CHALK, .011)
    plank(p, c + Z * .16, (.167, .139, .106), SAND, .012)
    p.loft([(1.088, .154, .113, c.x, c.y), (1.214, .021, .042, c.x, c.y)], KELP, 6, soft=False)
    for s in SIDES:
        for t in SIDES:
            at = c + .164 * s * X + .124 * t * Y
            p.disk(at + .082 * Z, Z, .064, .194, CHALK, 10)
            p.disk(at + .179 * Z, Z, .069, .031, SAND, 10)
            p.loft([(1.078, .083, .083, at.x, at.y), (1.212, .005, .005, at.x, at.y)], TEAL, 8, soft=False)
            stud(p, at + .334 * Z, .015, GOLD, Z)
    plank(p, c - .121 * Y + .042 * Z, (.061, .017, .078), DARK, .006)
    for s in SIDES:
        for t in SIDES:
            plank(p, c + .042 * s * X + .069 * t * Y + .16 * Z, (.022, .013, .044), DARK, .003)
    spindle(p, c.x, c.y, [(1.189, .026), (1.222, .047), (1.249, .021)], GOLD, 10)
    stud(p, c + .37 * Z, .021, GLINT, Z)


def _needle():
    c = V((.876, -.293, .868))
    face = Part("Rim and mother-of-pearl compass card", "Frame")
    face.disk(c, Z, .279, .032, BRONZE, 28)
    face.disk(c + .019 * Z, Z, .251, .019, DEEP, 28)
    hoop(face, c + .038 * Z, .253, .009, TRIM, 28, X, Y)
    for i in range(24):
        a = tau * i / 24
        d = X * cos(a) + Y * sin(a)
        tip = c + .033 * Z + .23 * d
        face.sweep([tip, tip - d * (.052 if i % 3 == 0 else .019)], .006, CHALK, 5, 1, Z)
    rose(face, c + .037 * Z, .177, Z)
    c += Z * .076
    pivot("Needle", c, "Frame")
    arrow = Part("Needle and balancing vane", "Needle")
    for s in SIDES:
        arrow.sweep([c + .007 * s * Y, c + .094 * s * Y, c + .217 * s * Y],
                    [(.067, .017), (.046, .022), (.002, .003)], CLOTH if s < 0 else TRIM, 4, 1, X, soft=False)
    arrow.disk(c, Z, .048, .047, GOLD, 14)
    stud(arrow, c + .027 * Z, .031, GLINT, Z)


def _secret():
    c = V((.286, -.094, .85))
    panel = Part("Disguised well at the missing approach", "Frame")
    panel.disk(c, Z, .078, .022, BRONZE)
    panel.disk(c + Z * .011, Z, .064, .012, SEA)
    hoop(panel, c + .022 * Z, .062, .007, MOSS, 16, X, Y)
    pivot("Seventh", c, "Frame")
    pin = Part("The drowned light", "Seventh")
    spindle(pin, c.x, c.y, [(.659, .021), (.775, .022), (.784, .035), (.816, .035),
                              (.837, .029), (.847, .012)], BRONZE, 10)
    pin.disk(c - Z * .031, Z, .041, .049, GLINT, 8)
    for i in range(4):
        a = i * pi / 2
        d = .038 * (X * cos(a) + Y * sin(a))
        pin.sweep([c - .073 * Z, c + d - .032 * Z, c - .007 * Z], .005, GOLD, 4, 1)


def seamap():
    _stand()
    chart = Part("Dredged channels and harbour walls", "Frame")
    for i, (x, y, w, r) in enumerate(((-.922, .367, .175, .123), (-.685, -.33, .182, .153),
                                      (-.217, -.432, .161, .132), (.311, -.451, .143, .102),
                                      (.976, .336, .147, .171), (.407, .475, .134, .111),
                                      (-.626, .491, .079, .064), (-1.079, -.296, .067, .14))):
        _relief(chart, x, y, w, r, i, True)
    _relief(chart, -.146, .114, .401, .283, .456)
    _citadel(chart)
    for j, (x, y) in enumerate(PORTS):
        _harbour(chart, x, y, j)
    for i, (x, y) in enumerate(((-.92, 0), (-.852, -.069), (-.772, -.12),
                                (-.521, -.307), (-.43, -.339), (-.103, -.442), (.052, -.45),
                                (.423, -.324), (.481, -.217), (.54, -.066), (.625, .045),
                                (.723, .132), (.804, .177), (.716, .389), (.628, .417))):
        stud(chart, (x, y, .856), .019 if i % 3 == 0 else .014, FLAX if i % 4 == 0 else GOLD, Z)
    for x, y in ((-.643, .201), (.644, .537), (.586, .243), (-.868, -.542), (.023, .588)):
        for j in range(2):
            path = [(x + .151 * k / 6, y + .009 * sin(k * 1.81) - j * .03, .855) for k in range(7)]
            chart.sweep(path, .006, LIGHT, 4, 1, Z)
    _needle()
    _secret()
