"""Rose gull with curved remiges, split wing bones and tucked webbed feet."""
from __future__ import annotations

from math import pi, sin

from atelier import Part, V, X, Y, Z, interpolate, pivot

from pigment import AMBER, BRICK, FLAME, FROST, NIGHT, PEARL, SLATE, SUN, TINT, dye, fan, gaze, section

MANTLE = "Matte_Mantle_769BB5"
SECONDARY = "Matte_Secondary_A9C6CE"
SOFT = "Matte_Cloud_FFF5E3"
ASH = "Matte_Primary_334C62"


def quill(k: Part, start: V, end: V, bulge: V, width: float, thickness: float, mat: str,
          far: bool, spot: bool = False, shaft: bool = True) -> None:
    axis = (end-start).cross(Z).normalized()
    if far:
        k.sweep([start, start.lerp(end, .57)+bulge, end],
                [(width*.49, thickness), (width, thickness), (.001, .001)], mat, 5, 1, axis)
        return
    curve = [start, start.lerp(end, .33)+bulge*.715, start.lerp(end, .67)+bulge,
             start.lerp(end, .917)+bulge*.351, end]
    k.sweep(curve, [(width*.42, thickness*.652), (width*.81, thickness),
                    (width, thickness*.796), (width*.585, thickness*.441), (.001, .001)],
            mat, 9, 2, axis, power=.812)
    if spot:
        k.sweep([curve[2].lerp(curve[3], .51)+Z*thickness*.695, curve[3]+Z*thickness*.546,
                 curve[3].lerp(end, .822)+Z*.001],
                [(width*.08, .001), (width*.432, .002), (.001, .001)], PEARL, 7, 2, axis)
    elif shaft:
        k.sweep([curve[i]+Z*thickness*scale for i, scale in enumerate([.6, .968, .718, .354])],
                [.0006, .0019, .0017, .0006], SECONDARY, 5, 1, axis)


def flight(side: str, s: int, far: bool) -> None:
    joint = "Wing"+side
    shoulder = V((.103*s, -.076, .247))
    wrist = V((.278*s, -.11, .246))
    pivot(joint, shoulder, "Body")
    pivot("Tip"+side, wrist, joint)
    wing = Part("Gull - carpal arch and secondaries "+side, joint)
    crown = [(.062*s, -.059, .225), (.117*s, -.033, .239),
             (.183*s, -.042, .25), (.24*s, -.067, .254), (.292*s, -.092, .246)]
    wing.sweep(crown, [(.046, .034), (.088, .047), (.091, .041), (.079, .034), (.05, .026)],
               MANTLE, 8 if far else 18, 1 if far else 3, Y)
    count = 5 if far else 11
    for i in range(count):
        u = i/(count-1)
        start = shoulder.lerp(wrist, u)+V((-.016*s, .087-.052*u, .009))
        target = V(((.098+.205*u)*s, .089-.01*u, .209+.023*u))
        quill(wing, start, target, Y*.014+Z*.016, .052 if far else .023, .006,
              FROST if i%3 == 0 else SECONDARY, far)
    if not far:
        for i in range(10):
            u = i/9
            a = shoulder.lerp(wrist, u)+V((-.006*s, .037-.017*u, .021))
            b = V(((.098+.197*u)*s, .068-.033*u, .231+.021*u))
            quill(wing, a, b, Y*.004+Z*.03, .019, .008, MANTLE, False, shaft=False)
        wing.sweep([(s*.079, -.125, .235), (s*.141, -.126, .247), (s*.207, -.142, .255),
                    (s*.275, -.144, .252)], [.009, .015, .012, .011], FROST, 9, 3)
    tip = Part("Gull - hand wing "+side, "Tip"+side)
    tip.sweep([wrist-X*.023*s, wrist+Y*.018, V((.351*s, -.068, .256)),
               V((.423*s, -.021, .258)), V((.493*s, .027, .24))],
              [(.035, .018), (.053, .026), (.062, .027), (.047, .018), (.012, .004)],
              MANTLE, 9 if far else 17, 1 if far else 3, Y)
    count = 6 if far else 11
    for j in range(count):
        t = j/(count-1)
        base = V(((.249+.164*t)*s, -.059-.029*sin(pi*t), .243+.015*t))
        end = V(((.308+.276*t)*s, .101+.044*sin(pi*t)-.018*t, .218+.019*sin(pi*t)-.018*t))
        curve = V((.015*s, -.017, .014))
        quill(tip, base, end, curve, .044 if far else .026, .007,
              SECONDARY if t < .22 else ASH if t < .68 else NIGHT, far, t > .37)
    if not far:
        for i in range(7):
            u = i/6
            a = V(((.253+.167*u)*s, -.091+.041*u, .256+.018*u))
            b = V(((.307+.152*u)*s, .051+.031*sin(pi*u), .253+.008*u))
            quill(tip, a, b, Y*.014+Z*.025, .024, .008, MANTLE, False, shaft=False)
        tip.sweep([(s*.27, -.145, .252), (s*.318, -.14, .253), (s*.415, -.08, .263),
                   (s*.524, .011, .227)], [.009, .011, .009, .0012], FROST, 8, 3, Y)


def leg(side: str, s: int, far: bool) -> None:
    ankle = V((.051*s, .009, .131))
    pivot("Foot"+side, ankle, "Body")
    k = Part("Gull - shank and webbed toes "+side, "Foot"+side)
    hock = V((.05*s, .031, .085))
    palm = V((.055*s, -.006, .018))
    k.sweep([ankle+Z*.021, hock, palm], [.015, .012, .009], AMBER,
            7 if far else 11, 1 if far else 3, X)
    toes = [V((s*.063+.041*i, -.072-.023*(i == 0), .007)) for i in [-1, 0, 1]]
    fan(k, [palm]+toes, Z, .004, AMBER, far)
    if not far:
        k.oval(hock, (.018, .019, .016), FLAME, 9, 6)
        k.sweep([palm, palm+V((0, .021, -.008)), palm+V((0, .034, -.008))], [.008, .009, .003],
                FLAME, 7, 3)
        for end in toes:
            k.sweep([palm, palm.lerp(end, .578), end], [.01, .008, .007], AMBER, 9, 2)
            k.sweep([end, end-Y*.012-Z*.004], [.005, .001], BRICK, 8, 2)


def face(far: bool) -> None:
    pivot("Head", (0, -.117, .25), "Body")
    k = Part("Gull - crown and hooked bill", "Head")
    def peach(p: V, i: int, j: int) -> tuple:
        return dye("F6C7AB", "FFFCEB", (p.z-.229)/.094)
    k.oval((0, -.173, .304), (.095, .109, .093), TINT, 12 if far else 29, 7 if far else 16, tint=peach)
    k.sweep([(0, -.25, .301), (0, -.279, .303), (0, -.319, .293), (0, -.351, .292),
             (0, -.365, .271)], [(.031, .014), (.029, .016), (.022, .012), (.018, .012), (.006, .002)],
            SUN, 7 if far else 13, 1 if far else 3, X)
    k.sweep([(0, -.252, .281), (0, -.295, .279), (0, -.339, .274), (0, -.355, .277)],
            [(.024, .013), (.023, .009), (.014, .013), (.01, .002)], AMBER, 7 if far else 11,
            1 if far else 3, X)
    for s in [-1, 1]:
        gaze(k, V((.069*s, -.228, .318)), V((.81*s, -.53, .17)), .022, AMBER, far)
        if not far:
            k.oval((.017*s, -.341, .277), (.005, .011, .011), BRICK, 11, 6)
            k.oval((.023*s, -.306, .296), (.002, .007, .0031), SLATE, 8, 5)
            k.sweep([(.024*s, -.267, .288), (.026*s, -.292, .286), (.019*s, -.336, .285)],
                    [.0012, .0023, .0012], NIGHT, 6, 2)
            for j in range(3):
                a = V((s*(.092-.003*j), -.171-.007*j, .301-.011*j))
                k.sweep([a, a+V((.002*s, .014, .006)), a+V((-.006*s, .029, .014))],
                        [.002, .006, .001], FROST if j != 1 else SOFT, 8)
    if not far:
        for i in [-1, 0, 1]:
            a = V((.032*i, -.158, .378))
            quill(k, a, a+V((.009*i, .113, .005-.008*abs(i))), Z*.011, .029, .009, PEARL, False)


def gull(far: bool) -> None:
    pivot("Body", (0, 0, .201))
    k = Part("Gull - chest and rounded undertail", "Body")
    contours = [(-.184, .25, .044, .053), (-.142, .229, .076, .11), (-.085, .197, .104, .107),
                (-.024, .188, .113, .102), (.064, .184, .099, .086), (.144, .177, .077, .057),
                (.207, .168, .043, .028)]
    def blush(p: V, i: int, j: int) -> tuple:
        return dye("F2D1C8", "FFFCEC", (p.z-.085)/.098)
    section(k, contours if far else interpolate(contours, 3), 10 if far else 30, TINT, blush)
    k.oval((0, -.111, .248), (.092, .096, .096), SOFT, 10 if far else 20, 6 if far else 11)
    pairs = 2 if far else 5
    for i in range(-pairs, pairs+1):
        u = i/pairs
        a = V((u*.048, .111, .179))
        b = V((u*.073, .315-.041*u*u, .191-.016*u*u))
        quill(k, a, b, Z*.017, .038 if far else .018, .009, SOFT if i%2 else FROST, far)
    for side, sign in [("L", -1), ("R", 1)]:
        flight(side, sign, far)
        leg(side, sign, far)
    face(far)
