"""Bronze binnacle chandelier, embers under a carved lintel, and twin pennants."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from joinery import (
    AMBER, BRONZE, CLOTH, CREAM, DARK, GOLD, IRON, NAVY, OCEAN,
    SEA, SIDES, TAR, TEAL, TRIM, WINE, WOOD, carving, hoop, plank, rose, seven,
    spindle, strut, stud,
)
from stone import (
    CHALK, CHIPS, EMBER, FLAX, GLINT, KELP, MOSS, SHALE, arc, cut, dart, masonry,
    top_fill, wedge,
)


def tongue(p, pos, h, radius, mat=FLAX, lean=1):
    x, y, z = pos
    p.loft([(z + a * h, k * radius, k * radius * .83, x + lean * shift * radius, y)
            for a, k, shift in ((0, .55, 0), (.254, 1, -.16), (.58, .54, .24), (1, .028, -.29))],
           mat, 7, soft=False)


def hall_corona():
    hub = Part("Copper bell and pendant", "Frame")
    hoop(hub, (0, 0, -.133), .099, .034, GOLD, 20)
    spindle(hub, 0, 0, [(-1.272, .194), (-1.105, .358), (-.973, .344), (-.91, .127),
                        (-.46, .067), (-.31, .192), (-.245, .173), (-.149, .055)], BRONZE, 24)
    for z, r in ((-.248, .19), (-.345, .165), (-.948, .223), (-1.102, .36), (-1.252, .206)):
        hoop(hub, (0, 0, z), r, .024, GOLD, 24, X, Y)
    spindle(hub, 0, 0, [(-1.512, .008), (-1.356, .155), (-1.213, .13)], GLINT, 8)
    rim = Part("Raised band and twelve branch arms", "Frame")
    profile = [(-1.183, 1.163), (-1.162, 1.251), (-1.019, 1.251),
               (-.998, 1.163), (-1.153, 1.149), (-1.183, 1.163)]
    rim.skin([ellipse((0, 0, z), (r, r), 48) for z, r in profile],
             lambda i, j: MOSS if j == 1 else BRONZE, cap=False, soft=False)
    for z in (-1.162, -1.019):
        hoop(rim, (0, 0, z), 1.25, .022, GOLD, 48, X, Y)
    pivot("Flames", (0, 0, -.651), "Frame")
    wax = Part("Hand dipped tapers", "Frame")
    light = Part("Wick and flame", "Flames")
    for j in range(12):
        a = tau * j / 12
        radial = X * cos(a) + Y * sin(a)
        tangent = Z.cross(radial)
        x, y, _ = radial * 1.46
        def offset(r, z):
            return r * radial + z * Z
        if j % 2 == 0:
            rim.sweep([offset(.133, -.327), offset(.39, -.561), offset(.832, -.803),
                       offset(1.202, -1.079)], .034, GOLD, 7, 2, tangent)
            strut(rim, offset(.231, -1.072), offset(1.201, -1.092), .068, .087, BRONZE, tangent)
            rim.sweep([offset(.53, -1.062), offset(.687, -.874), offset(.852, -.866),
                       offset(.955, -.945), offset(.903, -1.006), offset(.836, -.96)],
                      .023, BRONZE, 6, 2, tangent)
        rim.sweep([offset(1.231, -1.087), offset(1.405, -1.043), offset(1.46, -.935)],
                  [.054, .038, .058], BRONZE, 8, 2, tangent)
        stud(rim, offset(1.253, -1.088), .059, TRIM, radial)
        spindle(wax, x, y, [(-1.006, .037), (-.961, .053), (-.897, .14),
                            (-.862, .14), (-.851, .073)], GOLD, 12)
        spindle(wax, x, y, [(-.881, .061), (-.71, .059), (-.676, .063), (-.645, .044)], CREAM, 9)
        wax.sweep([(x, y, -.672), (x, y, -.604)], .008, TAR, 5, 1)
        tongue(light, (x, y, -.641), .147 + .017 * (j % 3), .046, FLAX, (-1) ** j)
        b = a + tau / 24
        at = 1.219 * (X * cos(b) + Y * sin(b))
        spindle(rim, at.x, at.y, [(-1.386, .003), (-1.274, .066), (-1.175, .003)],
                GLINT if j % 2 else AMBER, 6)
        spindle(rim, at.x, at.y, [(-1.246, .045), (-1.188, .043), (-1.151, .068)], BRONZE, 8)


def _firebox():
    rack = Part("Bronze andirons and ash pan", "Frame")
    plank(rack, (0, -.119, .255), (1.779, .606, .109), IRON, .017, trim=BRONZE)
    for i in range(-4, 5):
        x = i * .172
        rack.sweep([(x, -.446, .497), (x, -.416, .319), (x, .083, .319), (x, .147, .473)],
                   .026, BRONZE, 7, 1, X)
        if i % 4 == 0:
            spindle(rack, x, -.457, [(.193, .073), (.244, .061), (.522, .031), (.57, .059),
                                     (.616, .025), (.686, .054), (.735, .006)], GOLD, 9)
    rack.sweep([(-.728, -.449, .469), (.728, -.449, .469)], .029, GOLD, 9, 1)
    wood = Part("Oak and clinker", "Frame")
    for i in range(6):
        z = .394 + (i % 3) * .067
        a = V((-.724 + .107 * (i % 3), -.317 + .279 * (i // 3), z))
        b = V((.719 - .091 * (i % 2), a.y + .053, .417 + .086 * ((i + 1) % 3)))
        d = (b - a).normalized()
        wood.sweep([a, b], .095, TAR if i % 2 else DARK, 8, 1, Y, soft=False)
        for at in (a, b):
            wood.disk(at, d, .08, .016, WOOD, 9)
        wood.sweep([a - .086 * Y, a.lerp(b, .47) - .092 * Y - .013 * Z, b - .091 * Y],
                   [.005, .017, .008], EMBER, 5, 1)
    pivot("Flames", (0, -.167, .483), "Frame")
    fire = Part("Broken tongues of fire", "Flames")
    for i in range(-4, 5):
        x = .151 * i
        h = .864 - abs(i) * .113 + .142 * sin(1.77 * i)
        tongue(fire, (x, -.117, .453), h, .122, EMBER, -1)
        tongue(fire, (x, -.241, .483), h * .762, .09, AMBER)
        if i % 2:
            tongue(fire, (x + .042, -.309, .493), h * .549, .063)


def great_hearth():
    p = Part("Sea-worn sandstone hearth", "Frame")
    plank(p, (0, 0, .098), (3.4, 1.1, .196), SHALE, .028)
    plank(p, (0, .288, 1.041), (2.342, .458, 1.706), SHALE, .023)
    service = Part("Chimney sweep access panel", "Frame")
    for x in (-1.058, -.365, .365, 1.058):
        plank(service, (x, .519, 1.043), (.049, .039, 1.456), IRON)
        for z in (.412, .975, 1.686):
            stud(service, (x, .534, z), .03, GOLD, Y)
    for i in range(4):
        plank(service, (0, .524, .794 + .097 * i), (.606, .042, .043), IRON)
    dart(service, (0, 1.721), .138, .183, TEAL, .539, .021)
    seven(service, (0, .541, 1.395), .07)
    for j in range(6):
        for i in range(6):
            x = (i - 2.5) * .339
            plank(p, (x, .068, .32 + .233 * j), (.331, .089, .222), IRON if i % 3 else SHALE, .008)
    for s in SIDES:
        masonry(p, (1.256 * s, 0, .693), .532, .998, .919, 1, 3)
        for z in (.29, 1.131):
            plank(p, (1.272 * s, 0, z), (.581, .983, .144), CHALK, .019)
            plank(p, (1.272 * s, 0, z), (.59, .991, .034), GOLD)
        plank(p, (1.247 * s, -.461, .707), (.29, .083, .68), SHALE)
        dart(p, (s * 1.247, .717), .244, .564, KELP, -.507, .037)
        rose(p, (s * 1.247, -.513, .722), .14)
    top_fill(p, 3.042, 1.935, 1.188, .991, .398, .884)
    wedge(p, 1.188, .993, .409, .218, 1.014, count=13, keystone=True)
    arc(p, 1.188, 1.041, .451, -.514, .017, GOLD)
    dart(p, (0, 1.718), .143, .227, TEAL, -.535)
    for z, w, d, h, mat in ((1.954, 3.169, .972, .103, SHALE), (2.023, 3.25, 1.031, .039, GOLD),
                            (2.11, 3.327, 1.089, .141, CHALK), (2.961, 2.222, 1.026, .078, SHALE)):
        plank(p, (0, 0, z), (w, d, h), mat, .013)
    p.loft([(2.159, 1.463, .461, 0, .033), (2.916, 1.061, .299, 0, .199),
            (2.986, 1.031, .289, 0, .199)], CHIPS[2], 12, power=.178, soft=False)
    for s in SIDES:
        strut(p, (s * 1.287, -.399, 2.143), (s * .91, -.081, 2.939), .156, .095, SHALE)
        strut(p, (s * .96, -.391, 2.155), (s * .64, -.094, 2.953), .043, .044, GOLD)
    panel = Part("Mantel and memory of the seventh quay", "Frame")
    cut(panel, [(-.689, 2.221), (.689, 2.221), (.491, 2.801), (0, 2.919), (-.491, 2.801)],
        .147, SEA, y=-.317, bevel=.04)
    rose(panel, (0, -.399, 2.569), .296)
    carving(panel, (0, -.406, 2.472), .573, .25)
    seven(panel, (0, -.427, 2.285), .128)
    _firebox()


def _banner(s):
    x = s * .882
    key = "FlagL" if s < 0 else "FlagR"
    pivot(key, (x, 0, 1.958), "Frame")
    cloth = Part("Two-sided taffeta " + key, key)
    field, base = (OCEAN, NAVY) if s < 0 else (CLOTH, WINE)
    def at(u, v, t=0):
        return V((x + .362 * u + .03 * sin(v * 6) * s,
                  .05 * sin(7.4 * u + v * 1.76) * (.55 + .45 * v) + t,
                  1.898 - (1.894 - .25 * abs(u)) * v))
    heights = (0, .055, .076, .132, .229, .347, .449, .569, .653, .77, .829, .846, .938, .957, 1)
    widths = (-1, -.928, -.88, -.739, -.5, -.25, 0, .25, .5, .739, .88, .928, 1)
    def color(i, j):
        k = min(i, len(widths) - 2 - i)
        if k == 1 or j in (1, 10, 12):
            return TRIM
        if k == 0 or j in (0, 13) or j >= 11:
            return base
        return field
    for t in SIDES:
        rows = [[at(u, v, .007 * t) for u in widths] for v in heights]
        cloth.skin(rows if t > 0 else [row[::-1] for row in rows], color, False, False)
        for j in range(3):
            wave = [at(u, .66 + .041 * j + .023 * sin(u * 7.01), .024 * t) for u in widths[2:-2]]
            cloth.sweep(wave, .012, CREAM if j else GOLD, 5, 2, Y)
        c = at(0, .362, .067 * t)
        cloth.disk(c - Y * t * .037, Y, .098, .104, base, 10)
        rose(cloth, c, .222, Y * t)
        for j in (-1, 0, 1):
            stud(cloth, at(j * .404, .133, t * .021), .022, GOLD, Y * t)
    for u in (-1, 1):
        cloth.sweep([at(u, v) for v in heights], .01, GOLD, 5, 1)
    for i in range(3):
        xx = x + .246 * (i - 1)
        hoop(cloth, (xx, 0, 1.914), .067, .014, GOLD, 14, Y, Z)
        cloth.sweep([at(.681 * (i - 1), .029), (xx, 0, 1.928)], .024, base, 7, 1)


def house_colors():
    stand = Part("Banner pole and finials", "Frame")
    stand.sweep([(-1.408, 0, 1.958), (1.408, 0, 1.958)], .035, BRONZE, 10, 1)
    for s in SIDES:
        _banner(s)
        stand.disk((1.339 * s, 0, 1.958), X, .066, .046, GOLD, 9)
        stand.sweep([(s * 1.352, 0, 1.958), (s * 1.465, 0, 1.958), (s * 1.583, 0, 1.958)],
                    [.01, .079, .003], TRIM, 7, 1, Z, soft=False)
        plank(stand, (.312 * s, .072, 1.948), (.156, .133, .161), BRONZE)
    plank(stand, (0, 0, 1.564), (.59, .115, .766), DARK)
    p = Part("Double skinned lighthouse escutcheon", "Frame")
    outline = [(-.47, 1.829), (0, 1.978), (.47, 1.829), (.452, 1.355),
               (.343, 1.097), (0, .793), (-.343, 1.097), (-.452, 1.355)]
    cut(p, outline, .207, GOLD, bevel=.136)
    outline = [(.894 * x, 1.411 + .896 * (z - 1.411)) for x, z in outline]
    cut(p, outline, .229, SEA, bevel=.099)
    for t in SIDES:
        rose(p, (0, .121 * t, 1.473), .366, t * Y)
        for j in range(-3, 4):
            x = .103 * j
            stud(p, (x, .12 * t, 1.843 - abs(x) * .287), .023, TRIM, t * Y)
        dart(p, (0, 1.046), .129, .221, GLINT, .124 * t)
