"""A curious young harbour seal with a starry coat and a heart-shaped nose."""
from __future__ import annotations

from math import cos, exp, sin

from atelier import Part, V, X, Y, Z, clamp, interpolate, pivot

from pigment import BLACK, IRIS, PEARL, SHINE, dye, section

VELVET = "Fur_Velvet_5C5054"
CREAM = "Fur_Cream_FAE6C4"
TINT = "Fur_Guardhair_FFFFFF"
SALT = "Fur_Salt_D9DBD2"
WHISKER = "Matte_Silk_FFF6E4"
PAW = "Fur_Flipper_928D8E"
SMOKE = "Fur_Shade_726871"
NOSE = "Matte_Leather_3C313C"


def flecks(p: V, i: int, j: int) -> tuple[float, float, float]:
    # Pigment built into the skin, so the silver spots stay attached in both LODs.
    u = abs(p.x)+.25*p.z+.004*sin(57*p.y)
    d = sin(113*u+19*p.y)+.71*cos(93*p.y-13*u)+.39*sin(135*p.y+41*p.x)
    ink = clamp((d-.46)*1.781)*clamp((p.z-.098)*13)
    return dye("FFEFDA", "858A9B", (p.z-.05)*4.85, 1-.505*ink)


def face(far: bool) -> None:
    pivot("Head", (0, -.205, .244), "Spine")
    pivot("Blink", (0, -.4, .356), "Head")
    skull = Part("Seal - domed brow and chin", "Head")
    eyes = Part("Seal - honey irises and lids", "Blink")
    def pale(p: V, i: int, j: int) -> tuple:
        roll = .4*exp(-((abs(p.x)-.083)/.052)**2-((p.z-.344)/.046)**2)*clamp((-p.y-.298)*9)
        return dye("FDE7C3", "A7ABBA", (p.z-.243)*3.71, 1-roll)
    skull.oval((0, -.28, .332), (.165, .16, .149), TINT, 15 if far else 48, 9 if far else 27,
               power=.92, warp=lambda p: p+Y*.015*clamp((p.z-.343)*7), tint=pale)
    skull.oval((0, -.385, .272), (.088, .06, .048), CREAM, 9 if far else 19, 5 if far else 11)
    whiskers = Part("Seal - vibrissae and muzzle", "Head")
    for s in [-1, 1]:
        n = V((s*.596, -.792, .124)).normalized()
        center = V((s*.081, -.4, .356))
        if far:
            eyes.oval(center+n*.004, (.029, .023, .032), BLACK, 9, 5)
            eyes.oval(center+n*.023+Z*.011, (.007,)*3, SHINE, 6, 3)
        else:
            eyes.disk(center-n*.002, n, .039, .013, VELVET, 19)
            eyes.disk(center+n*.004, n, .034, .013, IRIS, 18)
            eyes.oval(center+n*.009, (.031, .027, .032), BLACK, 17, 11)
            eyes.oval(center+n*.031+Z*.012-X*.005, (.009, .008, .009), SHINE, 11, 6)
            eyes.oval(center+n*.031-Z*.009+X*.008, (.0038,)*3, PEARL, 8, 5)
            a = center+V((s*.009, .001, .048))
            skull.sweep([a-X*s*.023, a+Y*.014+Z*.01, a+X*s*.016+Y*.036],
                        [.0013, .007, .002], SALT, 9, 3)
            skull.oval((s*.149, -.226, .35), (.012, .01, .009), SMOKE, 9, 5)
        whiskers.oval((s*.038, -.423, .298), (.061, .053, .047), CREAM,
                      10 if far else 20, 6 if far else 11)
        if far:
            continue
        for j in range(3):
            for i in range(3):
                x = .048+.014*i-.004*j
                z = .312-.014*j+.003*i
                r = max(0, 1-((x-.038)/.061)**2-((z-.298)/.047)**2)
                p = V((x*s, -.423-.052*r**.5, z))
                whiskers.oval(p, (.0034,)*3, SMOKE, 8, 4)
            for t in [-1, 1]:
                p = V((s*(.059+.007*t), -.454, .314-.015*j))
                tip = V((s*(.205+.021*t-.014*j), -.469+.021*j, .325-.044*j+.016*t))
                whiskers.sweep([p, p.lerp(tip, .434)-Y*.012+Z*.008, tip],
                               [.0021, .0016, .0004], WHISKER, 5, 3, Z)
    nose = Part("Seal - split nostrils", "Head")
    nose.loft([(.292, .008, .006, 0, -.475), (.307, .023, .019, 0, -.475),
               (.319, .024, .018, 0, -.471), (.326, .009, .007, 0, -.468)], NOSE, 9 if far else 18,
              1 if far else 3, power=.766)
    if not far:
        for s in [-1, 1]:
            nose.oval((s*.011, -.491, .311), (.004, .004, .008), BLACK, 11, 6, (0, s*.418, 0))
            nose.sweep([(0, -.473, .307), (0, -.466, .281), (.016*s, -.46, .267),
                        (.049*s, -.45, .259), (.076*s, -.427, .266)],
                       [.002, .0037, .0026, .0022, .0007], NOSE, 7, 3)
        nose.oval((-.005, -.489, .319), (.004, .003, .0019), SALT, 7, 4)


def fore(side: str, s: int, far: bool) -> None:
    pivot("Fore"+side, (s*.103, -.106, .132), "Body")
    k = Part("Seal - fore flipper "+side, "Fore"+side)
    origin = V((s*.109, -.108, .123))
    elbow = V((s*.168, -.112, .077))
    palm = V((s*.213, -.177, .034))
    k.sweep([origin-X*s*.037+Z*.021, origin, elbow, palm, palm+V((s*.021, -.032, -.012))],
            [(.043, .043), (.064, .058), (.063, .054), (.064, .029), (.028, .015)],
            PAW, 8 if far else 16, 1 if far else 4, Y+X*s*.557)
    count = 3 if far else 5
    for index in range(count):
        t = index/(count-1)-.5
        start = palm+V((s*.061*t, .056*t, 0))
        end = V((s*(.248+.119*t), -.261+.062*t+.045*t*t, .012))
        k.sweep([start, start.lerp(end, .678)-Z*.006, end],
                [(.029, .018), (.022 if far else .018, .014), (.009, .008)], PAW,
                6 if far else 10, 1 if far else 3, X)
        if not far:
            k.sweep([end-Z*.002, end+V((s*.006, -.015, -.006))], [.005, .001], VELVET, 7, 1)
            k.oval(start+Z*.013, (.007, .006, .004), SMOKE, 8, 4)


def hind(side: str, s: int, far: bool) -> None:
    pivot("Hind"+side, (s*.043, .293, .076), "Body")
    k = Part("Seal - webbed hind flipper "+side, "Hind"+side)
    base = V((s*.04, .281, .075))
    k.sweep([base, base+V((s*.026, .087, -.029)), base+V((s*.067, .162, -.041)),
             base+V((s*.091, .198, -.05))],
            [(.041, .043), (.054, .033), (.066, .019), (.058, .008)], PAW,
            8 if far else 13, 1 if far else 4, X)
    count = 3 if far else 5
    for index in range(count):
        t = index/(count-1)-.5
        p = V((s*(.101+t*.085), .412, .04))
        q = V((s*(.139+t*.149), .487+.131*t*t, .023+.058*t*t))
        k.sweep([p, p.lerp(q, .533)-Z*.005, q],
                [(.031, .019), (.029 if far else .022, .016), (.009, .007)],
                PAW if index%2 else SMOKE, 6 if far else 11, 1 if far else 3, X)
        if not far:
            k.oval(q, (.009, .017, .006), VELVET, 7, 5)


def seal(far: bool) -> None:
    pivot("Body", (0, 0, .116))
    pivot("Spine", (0, -.082, .139), "Body")
    pivot("Tail", (0, .301, .099), "Body")
    trunk = Part("Seal - silver speckles", "Body")
    profile = [(-.207, .144, .061, .065), (-.161, .142, .109, .124),
               (-.093, .133, .137, .137), (.015, .122, .162, .131), (.117, .114, .149, .119),
               (.214, .093, .117, .089), (.303, .074, .082, .058), (.349, .068, .023, .023)]
    section(trunk, profile if far else interpolate(profile, 8), 16 if far else 60, TINT, flecks)
    trunk.verts = [(x, y, z if z > .016 else .0005+(z+.011)*.545) for x, y, z in trunk.verts]
    neck = Part("Seal - cream bib", "Spine")
    def bib(p: V, i: int, j: int) -> tuple:
        return dye("FCEACB", "91919F", (.231+p.y-.087*p.z)*5.7)
    neck.loft([(.042, .067, .094, 0, -.123), (.097, .115, .116, 0, -.128),
               (.164, .124, .129, 0, -.145), (.216, .128, .14, 0, -.166),
               (.257, .122, .127, 0, -.207), (.321, .105, .091, 0, -.227)],
              TINT, 13 if far else 35, 1 if far else 4, tint=bib)
    tail = Part("Seal - short tail", "Tail")
    tail.sweep([(0, .294, .099), (0, .339, .119), (0, .369, .122), (0, .391, .109)],
               [(.028, .021), (.021, .016), (.013, .011), (.002, .004)],
               SMOKE, 7 if far else 13, 1 if far else 3)
    face(far)
    for side, s in [("L", -1), ("R", 1)]:
        fore(side, s, far)
        hind(side, s, far)
