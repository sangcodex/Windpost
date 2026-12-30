"""Night-shift clothes and the small objects each resident carries to work."""
from __future__ import annotations

from math import cos, pi, sin

import atelier
from atelier import Part, V, X, Y, Z, clamp, ellipse
from craft import BONE, CLAY, COPPER, JADE, MINT, OAK, RED, ROSE, SAIL, SEA, SUN, TAR, plaque
from portrait import GOLD, LIGHT
from tailoring import ROLES, SHOE, TAN, THREAD, WALNUT, buckle, button
from workwear import _bib

from emblems import FOAM, HEATHER, HONEY, INK, KELP, MAUVE, SAGE, STEAM, light, tern

ROLES.update({
    "Cook": "A33C29 E79446 703039 3D8365 194744 F5DF9B 353046".split(),
    "Runner": "FFE7BA D08D4B 195257 D98B22 A14E30 F6D3A1 27394B".split(),
    "BellTender": "363859 995679 232340 803354 501F3D F1B561 382648".split(),
})


def _right_hand() -> None:
    """Curve four fingers around the independent 42 mm fillet-knife handle."""
    atelier.PARTS[:] = [p for p in atelier.PARTS if p.bone != "HandR"]

    def local(q: V) -> V:
        return V((.234 - q.x, -.076 - q.z, .587 + q.y))

    hand = Part("Right hand - curved fingers", "HandR", local)
    skin = "Skin_Honey_D2895E"
    hand.sweep([(0, .021, 0), (0, 0, .0), (-.004, -.022, .008), (-.013, -.042, .018), (-.017, -.052, .018)],
               [(.023, .031), (.03, .036), (.031, .047), (.023, .049), (.015, .044)], skin, 14, 3, X)
    for j in range(4):
        z = -.016 + .023 * j
        c = V((.014, -.075, z))
        path = [V((-.021, -.041, z)), V((-.021, -.053, z))]
        for i in range(7):
            a = pi + i * (.41 - .018 * abs(j - 1))
            path.append(c + .034 * (X * cos(a) + Y * sin(a)))
        hand.sweep(path, [.009, .013, .012, .012, .012, .012, .012, .011, .007], skin, 9, 2, Z)
    hand.sweep([(.016, -.01, -.015), (.031, -.03, -.018), (.047, -.047, -.016),
                (.051, -.064, -.009), (.047, -.079, .011)],
               [.012, .016, .014, .013, .01], skin, 10, 3, Z)
    hand.oval((.056, -.075, .009), (.003, .007, .007), "Skin_Nail_E3A878", 8, 5)
    for i, (x, y, z) in enumerate(hand.verts):
        center = V((.22, y, .512))
        offset = V((x, y, z)) - center
        if offset.length < .0225:
            hand.verts[i] = center + .0225 * offset.normalized()
    # The Unity wrist frame is left-handed. Preserve the outside of every knuckle.
    hand.faces = [face[::-1] for face in hand.faces]


def cook() -> None:
    """Split apron, embroidered soup bowl and an oilcloth spice roll."""
    atelier.PARTS[:] = [p for p in atelier.PARTS if not p.name.startswith("Coat - piping")]
    _right_hand()
    for p in atelier.PARTS:
        if p.bone.startswith("Hand"):
            p.name = "Portrait - working " + p.name
        if p.name.startswith("Wool - gauntlet"):
            p.verts = [(x, y, z + .011 * clamp((.67 - z) / .08)) for x, y, z in p.verts]
    apron = _bib(SAGE, KELP, .418)
    for s in (-1, 1):
        apron.sweep([(.117 * s, .079, .952), (.108 * s, .129, .901),
                     (.088 * s, .157, .853), (.053 * s, .159, .743)],
                    [(.018, .008)] * 4, KELP, 8, 4, X)
        apron.disk((.088 * s, .167, .853), Y, .009, .008, LIGHT, 8)
    plaque(apron, (0, -.155, .771), (.198, .032, .144), STEAM)
    apron.sweep([(-.102, -.171, .841), (.102, -.171, .841)], .006, HONEY, 8, 1)
    apron.stitch([V((-.096, -.173, .712)), V((.096, -.173, .712))], CLAY, .021, .0017)
    c = V((0, -.179, .772))
    apron.sweep([c - X * .056, c - X * .038 - Z * .024, c - Z * .033,
                 c + X * .038 - Z * .024, c + X * .056],
                [.004, .009, .011, .009, .004], RED, 8, 3, Z)
    apron.sweep([c - X * .061, c + X * .061], .005, HONEY, 7, 1)
    for j in range(-1, 2):
        a = c + X * j * .027
        apron.sweep([a + Z * .01, a + X * .007 + Z * .026,
                     a - X * .004 + Z * .042, a + Z * .054], [.001, .004, .003, .0008], KELP, 6, 3)
    sash = apron.loft([(.64, .196, .156), (.652, .202, .164), (.686, .194, .159),
                       (.699, .191, .156)], SAIL, 24, 2, power=.782)
    apron.rim(sash[1], .0034, HONEY)
    for j in range(7):
        x = (j - 3) * .027
        apron.disk((x, -.165 + .009 * abs(j - 3) / 3, .671), -Y, .006, .005, RED if j == 6 else KELP, 8)
    for side, s in (("L", -1), ("R", 1)):
        cuff = Part("Folded linen sleeve " + side, "Elbow" + side)
        for j in range(2):
            h = .672 + .029 * j
            y = -.036 + .013 * j
            rows = cuff.loft([(h - .023, .066, .065, .238 * s, y - .008),
                              (h, .072, .072, .238 * s, y), (h + .017, .064, .066, .237 * s, y + .007)],
                             STEAM, 16, 2, warp=lambda p, a: p - Z * (.021 * sin(a)))
            cuff.rim(rows[1], .0023, CLAY)
    bag = Part("Bag - three spice jars in towelling", "Bag")
    plaque(bag, (0, .17, .709), (.334, .093, .126), WALNUT)
    for j, tone in enumerate((SUN, SAGE, CLAY)):
        x = (j - 1) * .096
        bag.loft([(.653, .034, .035, x, .198), (.681, .043, .042, x, .198),
                  (.79, .041, .042, x, .198), (.812, .027, .025, x, .198)], tone, 12, 2)
        bag.disk((x, .198, .812), Z, .031, .026, OAK)
        bag.oval((x, .198, .837), (.012, .014, .013), GOLD, 9, 5)
        plaque(bag, (x, .239, .751), (.04, .007, .039), STEAM)
        bag.disk((x, .245, .751), Y, .012, .006, ROSE, 7)
    plaque(bag, (0, .241, .685), (.31, .019, .073), TAN)
    for x in (-.132, -.047, .047, .132):
        button(bag, (x, .252, .686), Y, .009, inset=False)
    for j in range(5):
        x = (j - 2) * .042
        a = V((x, .263 + .008 * cos(j * 2), .539 + .01 * sin(j)))
        bag.sweep([a, a + Z * .079, (x, .259, .712), (x, .229, .697)],
                  [(.024, .009)] * 4, STEAM if j % 2 else SAIL, 9, 3, X)
        bag.sweep([a + X * d + Z * .026 + Y * .011 for d in (-.023, .023)], .003, CLAY, 5, 1)


def runner() -> None:
    """Short bellhop vest and the brass ticket purse kept close to the waist."""
    atelier.PARTS[:] = [p for p in atelier.PARTS if not p.name.startswith("Coat - piping")]
    for p in atelier.PARTS:
        if p.bone.startswith("Hand"):
            p.name = "Portrait - carrying " + p.name
    vest = Part("Jacket - short double-breasted vest", "Spine")
    seam = vest.loft([(.713, .177, .13), (.741, .183, .144), (.797, .19, .147),
                      (.903, .193, .14), (.944, .171, .124), (.98, .109, .101)],
                     SEA, 30, 3, power=.83)
    vest.rim(seam[1], .003, GOLD)
    for s, side in ((-1, "L"), (1, "R")):
        lapel = [(s * .122, -.083, .975), (s * .093, -.131, .935),
                 (s * .047, -.145, .892), (0, -.154, .866)]
        vest.sweep(lapel, [(.024, .008), (.023, .012), (.014, .009), (.003, .003)], KELP, 9, 4, X)
        vest.sweep([V(p) - .011 * Y for p in lapel], .003, FOAM, 6, 4)
        for j in range(3):
            button(vest, (s * .051, -.15, .748 + j * .047), -Y, .0135, GOLD, False)
        cuff = Part("Bell rope cufflinks " + side, "Elbow" + side)
        p = V((.304 * s, -.063, .615))
        cuff.disk(p, X * s, .02, .009, GOLD, 12)
        cuff.disk(p + X * s * .006, X * s, .014, .006, KELP, 10)
        cuff.disk(p + X * s * .011, X * s, .008, .006, MINT, 7)
        arm = Part("Seven tacks on the upper sleeve " + side, "Arm" + side)
        row = arm.loft([(.765, .064, .067, .237 * s), (.779, .071, .072, .234 * s),
                        (.843, .075, .076, .213 * s), (.851, .073, .074, .208 * s)],
                       KELP, 20, 1)
        for j in (1, 2):
            arm.rim(row[j], .0033, SUN)
        for j in range(7):
            a = pi * (j / 7 - 1)
            p = V((.227 * s + .074 * cos(a), .077 * sin(a), .81))
            arm.sweep([p - Z * .015, p + Z * .014 - X * s * .009],
                      .0032, SUN if j == 6 else BONE, 6, 1)
    _purse()


def _purse() -> None:
    bag = Part("Bag - stamped crossings and broken seal", "Bag")
    # Belt tethers keep the purse below the shoulder scarf's articulation.
    for s in (-1, 1):
        bag.sweep([(.079 * s, .117, .77), (.079 * s, .164, .714), (.079 * s, .172, .601)],
                  [(.023, .008)] * 3, SHOE, 8, 2)
        buckle(bag, (.079 * s, .176, .739), .022, .019)
    plaque(bag, (0, .193, .64), (.31, .095, .141), WALNUT)
    for i, c in enumerate((STEAM, FOAM, SAIL)):
        x = (i - 1) * .077
        z = .739 + .021 * cos(i * 2.4)
        a = V((x, .223 + .006 * i, z))
        plaque(bag, a, (.094, .01, .14), c)
        for t in (-1, 1):
            bag.sweep([a + X * t * .039 + Y * .006, a + X * t * .039 + Z * .063 + Y * .006], .0017, RED, 5, 1)
        for j in range(7):
            p = a + X * (j - 3) * .011 + Z * .052 + Y * .006
            bag.disk(p, Y, .003, .003, TAR if j != 6 else RED, 6)
        bag.disk(a + Y * .008 + Z * .018, Y, .016, .006, RED, 9)
        bag.sweep([a - X * .013 + Y * .012 + Z * .013, a + X * .013 + Y * .012 + Z * .021], .002, STEAM, 5, 1)
    plaque(bag, (0, .248, .639), (.304, .032, .133), TAN)
    plaque(bag, (0, .266, .657), (.292, .021, .073), SHOE)
    bag.stitch([V((-.133, .278, .636)), V((.133, .278, .636))], SAIL, .018, .0019)
    bag.disk((0, .285, .651), Y, .034, .016, GOLD, 14)
    bag.disk((0, .294, .651), Y, .024, .007, SEA, 14)
    bag.disk((0, .298, .651), Y, .012, .006, LIGHT, 7)
    for s in (-1, 1):
        bag.disk((s * .127, .279, .664), Y, .009, .006, GOLD, 9)


def bell_tender() -> None:
    """Dusk livery, integrated walking skirts and a winged lamp on the keeper's back."""
    for part in atelier.PARTS:
        if part.bone.startswith("Coat"):
            def drape(x: float, y: float, z: float) -> tuple[float, float, float]:
                k = clamp((.65 - z) / .22)
                return x * (1 + .044 * k), y * (1 + .05 * k), z - .127 * k
            part.verts = [drape(*v) for v in part.verts]
    cape = Part("Ceremony - midnight velvet and amber braid", "Spine")

    def drop(p: V, a: float) -> V:
        hem = clamp((1.015 - p.z) / .186)
        return p + Z * hem * (.022 * cos(a * 6) - .122 * max(0, sin(a)))

    rim = cape.loft([(.812, .215, .165), (.826, .219, .168), (.85, .217, .165),
                     (.907, .209, .155), (.97, .179, .139), (1.014, .104, .116)],
                    MAUVE, 48, 3, warp=drop)
    for row, c in ((1, GOLD), (3, HEATHER), (6, HEATHER)):
        cape.rim(rim[row], .0037, c, 6)
    cape.stitch(rim[2], THREAD, .023, .0014)
    p = V((0, -.176, .915))
    for s in (-1, 1):
        cape.sweep([(s * .114, -.098, .969), (s * .077, -.151, .932), p], .0032, GOLD, 6)
        shoulder = Part("Ceremony - wing sleeve " + str(s), "ArmL" if s < 0 else "ArmR")
        rows = shoulder.loft([(.808, .077, .082, s * .224), (.831, .077, .082, s * .219),
                              (.884, .086, .088, s * .199), (.925, .084, .081, s * .178),
                              (.954, .069, .061, s * .169), (.973, .036, .038, s * .148)],
                             MAUVE, 20, 2)
        shoulder.rim(rows[0], .004, LIGHT)
        shoulder.rim(rows[2], .004, HEATHER)
    tern(cape, p, .096, STEAM)
    light(cape, p - Z * .062, .042)
    back = Part("Bag - the flying light of Pier Seven", "Bag")
    back.oval((0, .183, .75), (.154, .056, .156), INK, 20, 12, power=.522)
    back.rim(ellipse((0, .222, .754), (.14, .139), 24, X, Z, power=.522), .004, HEATHER, 7)
    tern(back, V((0, .239, .809)), .117, STEAM, True)
    light(back, V((0, .245, .719)), .061, True)
    for j in range(7):
        a = (j - 3) * .244
        back.disk((.114 * sin(a), .239, .74 - .104 * cos(a)), Y, .006, .006, GOLD, 8)
