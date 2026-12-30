"""Field-repair bench, ceremonial harbour harness and ratchet windlass."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    BRONZE, CHERRY, CLOTH, CORD, DARK, GOLD, HONEY, IRON, LEATHER,
    PATINA, SEA, SIDES, SILVER, STEEL, TAR, TEAL, TRIM,
    WINE, WOOD, braid, drawer, handle, hoop, mould, plank, rose, seven,
    spindle, strut, stud,
)


def kiln_bench():
    p = Part("Split oak and through tenons", "Frame")
    for s in SIDES:
        for t in SIDES:
            x, y = .697 * s, .301 * t
            plank(p, (x, y, .342), (.156, .158, .684), WOOD, .018)
            plank(p, (x, y, .081), (.17, .17, .108), IRON)
            for z in (.079, .581):
                stud(p, (x, y - .083, z), .024, GOLD)
        plank(p, (s * .693, .331, .946), (.117, .09, .978), DARK)
        plank(p, (s * .791, 0, .742), (.074, .887, .149), IRON, .01)
    for j in range(5):
        plank(p, (0, .169 * (j - 2), .725), (1.527, .166, .141), CHERRY if j % 2 else WOOD)
    plank(p, (0, 0, .186), (1.383, .584, .071), DARK)
    drawer("Drawer", (-.299, -.341, .546), .569, .546, .22)
    for x in (.149, .386):
        for y in (-.28, -.192, -.104):
            plank(p, (x, y, .274), (.203, .079, .099), STEEL, .019)
        plank(p, (x, -.172, .365), (.204, .132, .075), SILVER, .019)
    plank(p, (.541, 0, .257), (.093, .558, .082), WOOD)
    plank(p, (0, .297, 1.319), (1.411, .062, .163), TEAL, .014, trim=GOLD)
    seven(p, (0, .259, 1.329), .061)
    anvil = Part("Billet anvil and tang", "Frame")
    for j, w in enumerate((.38, .328, .193, .267)):
        plank(anvil, (-.307, -.076, .822 + .053 * j), (w, .246, .062), IRON, .012)
    plank(anvil, (-.337, -.076, 1.056), (.423, .232, .118), STEEL, .019, trim=SILVER)
    anvil.sweep([(-.151, -.076, 1.048), (-.012, -.076, 1.059), (.082, -.076, 1.083)],
                [(.089, .058), (.056, .033), (.005, .009)], STEEL, 13, 2, Y)
    for i in (-1, 0, 1):
        stud(anvil, (-.329 + i * .096, -.195, 1.057), .019, GOLD)
    pivot("Hammer", (.657, -.176, .862), "Frame")
    hammer = Part("Copper-faced peening hammer", "Hammer")
    hammer.sweep([(.216, -.172, .868), (.698, -.172, .868)], .036, HONEY, 12, 1)
    plank(hammer, (.255, -.172, .868), (.115, .249, .144), STEEL, .021)
    plank(hammer, (.255, -.296, .868), (.119, .042, .139), BRONZE, .013)
    braid(hammer, (.487, -.172, .868), (.665, -.172, .868), .033, .011, 9, LEATHER, Z)
    tools = Part("Pin punches, saw and hot tongs", "Frame")
    for j in range(4):
        x = -.537 + .138 * j
        height = .923 + .058 * sin(j * 2)
        tools.sweep([(x, .161, height), (x, .161, 1.232)], .016, SILVER, 8, 1)
        tools.sweep([(x, .161, 1.183), (x, .161, 1.387)], [.024, .038], CHERRY, 10, 1)
        tools.disk((x, .161, 1.164), Z, .038, .047, GOLD)
    plank(tools, (-.325, .198, 1.121), (.587, .14, .044), DARK)
    for s in SIDES:
        tools.sweep([(.361 + s * .089, .178, .872), (.371, .178, 1.152),
                     (.366 - s * .045, .178, 1.227), (.359 - s * .019, .173, 1.286)],
                    [.022, .021, .017, .009], IRON, 8, 2)
    stud(tools, (.373, .152, 1.149), .03, GOLD)
    hoop(tools, (.378, .178, 1.252), .06, .008, GOLD, 12)
    tools.sweep([(.378, .14, 1.286), (.378, .312, 1.286)], .017, BRONZE, 8, 1)
    plank(tools, (.553, .205, 1.168), (.112, .053, .334), SILVER, .009)
    handle(tools, (.553, .244, 1.334))
    tools.sweep([(.553, .201, 1.334), (.553, .272, 1.334)], .014, GOLD, 8, 1)
    for j in range(7):
        plank(tools, (.619, .206, 1.022 + j * .035), (.033, .034, .031), STEEL, .004, (0, .71, 0))


def watch_armor():
    base = Part("Guard's harness tree", "Frame")
    mould(base, 0, 0, .034, .736, .536, DARK)
    spindle(base, 0, .044, [(.132, .146), (.208, .119), (.267, .074), (1.529, .057)], WOOD, 11)
    for s in SIDES:
        strut(base, (.233 * s, .04, .12), (0, .04, .453), .072, .079, CHERRY)
    base.disk((0, .044, .316), Z, .096, .032, GOLD)
    seven(base, (0, -.319, .115), .059)
    cape = Part("Split pennants and wool lining", "Frame")
    for s in SIDES:
        cape.sweep([(.127 * s, .226, .426), (.131 * s, .196, .763), (.122 * s, .121, 1.278)],
                   [(.126, .029), (.135, .037), (.13, .041)], WINE, 10, 2, X, power=.33)
    coat = Part("Three floating hip lames", "Frame")
    for j in range(3):
        z = .548 + j * .117
        rx, ry = .303 - j * .029, .224 - j * .024
        loops = coat.loft([(z, rx, ry), (z + .049, rx - .007, ry - .007),
                           (z + .134, rx - .058, ry - .042)], SEA if j % 2 else STEEL, 16, power=.71)
        coat.rim(loops[0], .009, GOLD)
    breast = Part("Chased breastplate", "Frame")
    loops = breast.loft([(.888, .219, .156), (.947, .218, .162), (1.114, .297, .224),
                         (1.234, .292, .184), (1.283, .201, .146), (1.322, .154, .132)],
                        STEEL, 19, 2, power=.78)
    for j in (1, -2):
        breast.rim(loops[j], .014, GOLD)
    breast.loft([(.82, .244, .188), (.893, .233, .18)], LEATHER, 18, power=.73)
    plank(breast, (0, -.188, .859), (.124, .03, .092), GOLD)
    plank(breast, (0, -.208, .859), (.084, .021, .048), TEAL)
    for s in SIDES:
        seam = [(.061 * s, -.159, .934), (.142 * s, -.21, 1.113),
                (.198 * s, -.152, 1.226), (.168 * s, -.086, 1.296)]
        breast.sweep(seam, .012, SILVER, 6, 3)
        for j in range(2):
            ch = .318 * s + s * j * .035
            z = 1.119 - j * .105
            loops = breast.loft([(z, .119, .192, ch), (z + .101, .127, .193, ch),
                                 (z + .199, .043, .081, .271 * s)],
                                TEAL if j == 0 else IRON, 13, 2, power=.89)
            breast.rim(loops[0], .014, GOLD)
            stud(breast, (ch, -.19, z + .049), .022, TRIM)
    rose(breast, (0, -.226, 1.12), .138)
    breast.disk(Z * 1.328, Z, .161, .059, CLOTH, 16)
    pivot("Helm", (0, 0, 1.36), "Frame")
    helm = Part("Fluted watch helm", "Helm")
    rings = helm.loft([(1.336, .187, .181), (1.419, .211, .197), (1.596, .195, .192),
                       (1.683, .137, .131), (1.716, .052, .049)], STEEL, 18, 2)
    helm.rim(rings[0], .014, GOLD)
    helm.rim(rings[4], .016, GOLD)
    helm.sweep([(0, -.192, 1.582), (0, -.134, 1.685), (0, 0, 1.731),
                (0, .131, 1.678), (0, .18, 1.589)], .022, GOLD, 8, 3)
    visor_path = [(.204 * sin(a * .17), -.206 * cos(a * .17), 1.522) for a in range(-8, 9)]
    helm.sweep(visor_path, [(.041, .017)] * len(visor_path), TAR, 8, 1, Z, power=.4)
    for j in (-2, -1, 0, 1, 2):
        a = j * .372
        x, y = .229 * sin(a), -.232 * cos(a)
        helm.sweep([(x * .78, y * .77, 1.356), (x, y, 1.519), (x * .902, y * .907, 1.609)],
                   .014 if j else .022, GOLD, 7, 2)
    for s in SIDES:
        helm.disk((.205 * s, .005, 1.509), X, .062, .033, GOLD)
    plume = Part("Red sea eagle crest", "Helm")
    plume.sweep([(0, 0, 1.717), (0, .027, 1.835), (0, .143, 1.893), (0, .249, 1.774)],
                [.032, .057, .067, .006], CLOTH, 10, 4)


def lock_windlass():
    stand = Part("Braced cheek pieces", "Frame")
    for s in SIDES:
        x = .374 * s
        plank(stand, (x, 0, .075), (.267, .936, .15), WOOD, .019, trim=BRONZE)
        plank(stand, (x, 0, .491), (.162, .258, .833), TEAL, .019)
        for t in SIDES:
            strut(stand, (x, .371 * t, .131), (x, .095 * t, .661), .124, .127, CHERRY)
            stud(stand, (x, t * .409, .163), .033, GOLD, Y)
        plank(stand, (x, 0, .889), (.18, .283, .122), GOLD, .011)
        stand.disk((s * .456, 0, .764), X, .135, .096, BRONZE, 16)
    plank(stand, (0, .133, .114), (.746, .176, .158), DARK)
    pivot("Drum", (0, 0, .765), "Frame")
    p = Part("Twelve-turn towline drum", "Drum")
    p.sweep([(-.755, 0, .765), (.781, 0, .765)], .069, IRON, 12, 1)
    p.sweep([(-.266, 0, .765), (.266, 0, .765)], .15, CHERRY, 20, 1)
    braid(p, (-.239, 0, .765), (.239, 0, .765), .167, .022, 12, CORD, Z)
    for s in SIDES:
        p.disk((s * .271, 0, .765), X, .217, .043, BRONZE, 18)
        x = .591 * s
        c = V((x, 0, .765))
        hoop(p, c, .314, .032, GOLD, 24, Y, Z)
        p.disk(c, X, .131, .136, TEAL, 14)
        p.disk(c + s * X * .096, X, .073, .082, GOLD, 10)
        for j in range(16):
            a = tau * j / 16
            d = Y * sin(a) + Z * cos(a)
            if not j % 2:
                strut(p, c + d * .089, c + d * .315, .058, .041, PATINA)
            if s < 0:
                plank(p, c + d * .345, (.065, .058, .077), BRONZE, .012, (-a, 0, 0))
            else:
                p.sweep([c + d * .308, c + d * .321 + X * .027], .014, TRIM, 7, 1)
        if s > 0:
            grip = c + .311 * Z
            p.sweep([grip, grip + X * .236], .032, DARK, 9, 1)
            p.disk(grip + X * .246, X, .044, .032, GOLD)
    pivot("Pawl", (-.58, -.361, .201), "Frame")
    latch = Part("Brake ratchet", "Pawl")
    latch.sweep([(-.58, -.362, .16), (-.58, -.311, .417), (-.58, -.201, .493)], .043, IRON, 8, 2)
    latch.disk((-.58, -.361, .201), X, .06, .17, GOLD, 10)
    plank(stand, (-.469, -.364, .166), (.215, .154, .124), WOOD)
