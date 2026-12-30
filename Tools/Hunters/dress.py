"""Grip profiles in metres. Local +Z follows each weapon axis in Unity."""
from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, pivot
from portrait import GOLD, LIGHT
from tailoring import PIPING, SHOE, TAN, THREAD, WALNUT, buckle, button, palette

SILVER = "Metal_SeaSteel_90ADBA"
STEEL = "Metal_Cobalt_354D63"
OXIDE = "Metal_Gunmetal_243346"
PATINA = "Brass_Verdigris_41766D"
GILT = "Brass_Burnished_B67237"
IVORY = "Fabric_Parchment_FBE4B9"
INK = "Fabric_Indigo_18243A"
AQUA = "Eye_Opal_54D6CE"
EMBER = "Eye_Garnet_E4503A"
PEARL = "Eye_Moonstone_EEFCF8"


def compass(part, center, r, metal=GOLD, gem=AQUA, front=-1, count=4):
    c = V(center)
    n = front * Y
    part.disk(c, n, r * .67, .008, GILT, 12)
    for j in range(count):
        a = tau * j / count
        arm = Z * cos(a) + X * sin(a)
        right = X * cos(a) - Z * sin(a)
        ray = r * (1 if j % 2 == 0 else .78)
        part.sweep([c, c + arm * ray * .39 + n * .005, c + arm * ray],
                   [(r * .21, .004), (r * .205, .008), (.001, .001)], metal,
                   4, 1, right, soft=False)
    part.oval(c + n * .009, (r * .23, .011, r * .255), gem, 8, 4)


def gloves():
    for side, sign in (("R", 1), ("L", -1)):
        parent = "Hand" + side
        wrist = V((.234 * sign, -.076, .587))

        def local(p):
            return wrist + V((-sign * p.x, -p.z, p.y))

        # Cut the palm in its closed pose around a 52 mm shaft.
        palm = Part("Glove - seamed palm " + side, parent, local)
        palm.sweep([(0, .023, -.002), (0, .001, 0), (-.005, -.022, .009),
                    (-.011, -.043, .017), (-.021, -.056, .018)],
                   [(.026, .033), (.034, .041), (.035, .054),
                    (.027, .056), (.019, .051)], SHOE, 14, 2, X, power=.78)
        palm.oval((-.035, -.024, .011), (.01, .029, .042), WALNUT, 10, 6, power=.78)
        palm.sweep([(-.032, .003, -.036), (-.042, -.011, -.019),
                    (-.046, -.013, .018), (-.036, -.007, .045)], .002, PIPING, 5, 2, X)
        palm.disk((-.044, -.023, .009), -X, .0085, .004, GILT, 8)
        for i in range(4):
            z = -.020 + .025 * i
            narrow = .0015 if i == 3 else 0.
            a = V((-.022, -.049, z))
            b = V((-.013 + narrow, -.102 + narrow, z))
            key = side + str(i)
            pivot("Digit" + key, local(a), parent)
            pivot("Tip" + key, local(b), "Digit" + key)
            finger = Part("Glove - flexor " + key, "Digit" + key, local)
            finger.sweep([a + Y * .008, a, (-.026, -.073, z), (-.022, -.092, z), b],
                         [(.012, .011), (.015, .014), (.013, .013),
                          (.012, .0125), (.011, .012)], SHOE, 8, 2, X)
            finger.sweep([(-.037, -.056, z), (-.039, -.071, z), (-.034, -.086, z)],
                         [.0009, .0015, .0008], PIPING, 4, 1, Z)
            tip = Part("Glove - fingertip " + key, "Tip" + key, local)
            tip.sweep([b - X * .005 + Y * .002, b, (.009, -.113, z),
                       (.031 - narrow, -.109, z), (.041 - narrow * 3, -.097, z)],
                      [.011, .012, .0115, .011, .006], SHOE, 8, 2, Z)
        thumb = V((.018, -.025, -.018))
        pivot("Thumb" + side, local(thumb), parent)
        thumb_pad = Part("Glove - opposing thumb " + side, "Thumb" + side, local)
        thumb_pad.sweep([thumb + Y * .01, thumb, (.041, -.042, -.021),
                         (.055, -.065, -.007), (.053, -.078, .012), (.05, -.08, .018)],
                        [.018, .021, .018, .016, .014, .006], SHOE, 10, 2, Z)
        thumb_pad.sweep([(.035, -.018, -.03), (.054, -.039, -.034),
                         (.065, -.059, -.015), (.065, -.071, .005)],
                        [.0009, .0016, .0014, .0008], TAN, 5, 2, Z)


def uniform(name):
    wool, edge, trim, wrap, _, accent, _ = palette("Courier")
    belt = Part("Waist - split sash and clasp", "Spine")
    rows = belt.loft([(.677, .179, .138), (.686, .182, .14), (.702, .176, .135),
                      (.737, .171, .132), (.746, .165, .127)], SHOE, 28, power=.89,
                     warp=lambda p, a: p + Z * (.012 * cos(a)))
    belt.rim(rows[1], .0031, PIPING)
    belt.rim(rows[3], .0025, TAN)
    belt.stitch(rows[2], THREAD, .016, .0013)
    buckle(belt, (0, -.143, .714), .037, .027, GOLD)
    belt.disk((0, -.145, .714), -Y, .021, .009, PATINA, 7)
    compass(belt, (0, -.151, .714), .019, LIGHT, EMBER if name == "Rivet" else AQUA)
    for side, sign in (("L", -1), ("R", 1)):
        for x in (.071, .094):
            belt.oval((sign * x, -.121 if x < .08 else -.115, .708 + sign * .007),
                      (.009, .016, .038), WALNUT, 8, 4, (0, .12, .3 * sign), power=.61)
        cuff = Part("Sleeve - wrist and guard " + side, "Elbow" + side)
        metal = SILVER if name == "Aegis" else GILT if name == "Rivet" else TAN
        band = cuff.loft([(.646, .07, .068, .238 * sign, -.049),
                          (.659, .072, .071, .238 * sign, -.044),
                          (.702, .069, .07, .237 * sign, -.025),
                          (.71, .066, .066, .237 * sign, -.021)], metal,
                         16, warp=lambda p, a: p - Z * (.028 * sin(a)))
        cuff.rim(band[1], .0036, GOLD)
        cuff.rim(band[2], .002, trim)
        button(cuff, (.301 * sign, -.063, .682), (sign, -.25, 0), .011)
        gaiter = Part("Stocking - bound gaiter " + side, "Knee" + side)
        guard = {"Aegis": STEEL, "Kestrel": SHOE, "Solstice": trim, "Reef": wool, "Rivet": TAN}[name]
        heel = .116 * sign
        edging = GOLD if name in ("Aegis", "Solstice") else accent
        welt = gaiter.loft([(.181, .073, .067, heel, .004), (.209, .074, .069, heel, -.002),
                            (.226, .073, .068, heel, -.004), (.271, .074, .071, heel, -.009),
                            (.283, .077, .073, heel, -.011), (.29, .074, .068, heel, -.011)],
                           guard, 18, warp=lambda p, a: p - Z * (max(0., p.z - .231) * .19 * sin(a)))
        gaiter.rim(welt[1], .0046, GILT)
        gaiter.rim(welt[4], .0039, edging)
        if name == "Aegis":
            gaiter.oval((heel, -.08, .277), (.056, .028, .053), SILVER, 12, 7)
            compass(gaiter, (heel, -.108, .274), .028, GOLD, AQUA)
        elif name in ("Rivet", "Kestrel"):
            for s in (-1, 1):
                gaiter.sweep([(heel + .058 * s, -.049, .211), (heel, -.075, .245),
                              (heel - .058 * s, -.056, .279)], .006, WALNUT, 6, 3)
            button(gaiter, (heel, -.081, .245), -Y, .011)
        else:
            compass(gaiter, (heel, -.079, .248), .036, edging, AQUA, count=6)
        if name == "Rivet":
            panel = Part("Leather - riveted apron " + side, "Coat" + side)
            apron = panel.loft([(.454, .057, .013, sign * .08, -.171),
                                (.475, .077, .014, sign * .08, -.169),
                                (.556, .073, .013, sign * .075, -.159),
                                (.675, .062, .012, sign * .061, -.142),
                                (.707, .051, .008, sign * .062, -.125)],
                               SHOE, 14, power=.52, warp=lambda p, a: p + Y * (1.21 * p.x ** 2))
            panel.rim(apron[1], .004, PIPING)
            for x in (.028, .128):
                button(panel, (sign * x, -.183 + 1.21 * x * x, .502), -Y, .009)
        if name == "Solstice":
            skirt = Part("Edge - star map " + side, "Coat" + side)
            for j in range(4):
                x = .029 + .042 * j
                y = -.163 + .96 * x * x
                z = .567 + .042 * sin(j * 2.5)
                compass(skirt, (x * sign, y, z), .012 + .012 * (j % 2), LIGHT, AQUA)
                if j:
                    skirt.sweep([last, (x * sign, y, z)], .0021, GOLD, 5, 1)
                last = (x * sign, y, z)
        if name == "Aegis":
            shoulder = Part("Vambrace - scalloped laminate " + side, "Arm" + side)
            for i in range(3):
                x = sign * (.208 - .009 * i)
                z = .82 + .039 * i
                rows = shoulder.loft([(z, .082, .082, x), (z + .009, .087, .089, x),
                                      (z + .033, .086, .091, x - sign * .009),
                                      (z + .062, .07, .081, x - sign * .015),
                                      (z + .087, .029, .053, x - sign * .027)],
                                     (STEEL, SILVER, STEEL)[i], 18,
                                     warp=lambda p, a: p - Z * (.007 * cos(a * 2)))
                shoulder.rim(rows[1], .005, GOLD)
                for a in (-1., 0, 1.):
                    v = V((sign * .087 * cos(a), .091 * sin(a), .024))
                    shoulder.oval((V((x - .003 * sign, 0, z)) + v), (.007, .007, .007), LIGHT, 7, 4)
        else:
            shoulder = Part("Shoulder - welt and epaulette " + side, "Arm" + side)
            x = sign * .192
            rows = shoulder.loft([(.866, .08, .083, x), (.879, .087, .09, x),
                                  (.917, .081, .088, x - sign * .005),
                                  (.956, .059, .073, x - sign * .014),
                                  (.964, .032, .047, x - sign * .028)], edge,
                                 18, warp=lambda p, a: p - Z * (.012 * cos(a * 2)))
            shoulder.rim(rows[1], .004, accent)
            button(shoulder, (sign * .266, -.027, .909), (sign, -.25, .14), .015)
