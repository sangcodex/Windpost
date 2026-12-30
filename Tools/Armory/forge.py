"""Source meshes for the implements of Pier Seven. Grip axis is Blender +Z."""
from pathlib import Path
from math import cos, pi, sin, tau
import sys

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS / "Characters"))
sys.path.insert(0, str(TOOLS / "Hunters"))

import atelier
from atelier import Part, V, X, Y, Z, ellipse, pivot, smooth
from dress import AQUA, EMBER, GILT, GOLD, INK, IVORY, LIGHT, OXIDE, PATINA, PEARL, SILVER, STEEL, compass

OAK = "Wood_IronOak_68392A"
ASH = "Wood_GoldenAsh_C67B42"
WALNUT = "Wood_Blackwood_352128"
WRAP = "Leather_Burnished_753121"
LEAF = "Paint_DeepFir_165853"
SHADOW = "Metal_ColdSide_416880"
RIDGE = "Metal_Moonsteel_C7EAEB"
ENAMEL = "Paint_Lapis_0C586C"
LAGOON = "Paint_RiverIce_1B8893"
BONE = "Ceramic_Ivory_F8DBA2"
CORD = "Leather_Twine_B2412C"
GLOW = "Glow_Spark_BBFFFA"


def coil(part, a, b, r, turns, metal, width=.0026):
    band = []
    for j in range(round(turns * 12) + 1):
        u = j / (turns * 12)
        t = u * turns * tau
        band.append((r * cos(t), r * sin(t), a + u * (b - a)))
    part.sweep(band, width, metal, 6, 1, Z)


def ferrule(part, h, r, size=.018, mat=GOLD, lining=GILT):
    part.disk(Z * h, Z, r, size, mat, 14)
    if lining:
        for s in (-1, 1):
            part.disk(Z * (h + .39 * s * size), Z, r * 1.03, .004, lining, 14)


def hilt(part, a=-.121, b=.126, metal=GOLD, cord=ENAMEL, pommel=True):
    # Shaft clears the finger flexors and its tips extend on both sides of a closed glove.
    part.sweep([Z * a, Z * b], .0245, WRAP, 16, 1)
    count = round((b - a) / .028)
    coil(part, a + .007, b - .007, .024, count, cord, .0038)
    for h in (a, b):
        ferrule(part, h, .032, .023, metal)
    if pommel:
        part.loft([(a - .078, .006, .006), (a - .066, .029, .029),
                   (a - .032, .041, .041), (a - .018, .028, .028),
                   (a - .01, .023, .023)], metal, 8, soft=False)
        for s in (-1, 1):
            part.oval((0, .036 * s, a - .041), (.017, .009, .02), AQUA, 7, 4)


def gem(center, size, mat=AQUA):
    pivot("Socket", center, "Hilt")
    jewel = Part("Signal cut gem", "Socket")
    jewel.oval(center, (size, .61 * size, size * 1.17), mat, 7, 5)


def steel(part, profile, heavy=False):
    loops = []
    for h, width, d, offset in profile:
        ring = [(-1, 0), (-.76, -.76), (-.23, -.91), (-.115, -.69),
                (.115, -.69), (.23, -.91), (.76, -.76), (1, 0),
                (.76, .76), (.23, .91), (.115, .69), (-.115, .69),
                (-.23, .91), (-.76, .76)]
        loops.append([V((offset + width * x, d * y, h)) for x, y in ring])

    def facet(i, j):
        if i in (0, 6, 7, 13):
            return RIDGE
        if i in (3, 10):
            return OXIDE if heavy else PATINA
        if i in (2, 4, 9, 11):
            return STEEL if heavy else SHADOW
        return SHADOW if heavy else SILVER

    part.skin(loops, facet, soft=False)
    for s in (1, -1):
        line = [(x, s * .742 * d, z) for z, _, d, x in profile]
        part.sweep(line, [.0045 if j < len(line) - 2 else .001 for j in range(len(line))],
                   LIGHT if heavy else GLOW, 5, 1, X)


def crossguard(part, width, gem_size, raised=False):
    for s in (1, -1):
        end = V((width * s, 0, .19 if raised else .24))
        rows = part.sweep([(0, 0, .154), (.38 * width * s, 0, .15),
                           (.75 * width * s, 0, .171), end],
                          [(.042, .047), (.031, .036), (.026, .025), (.013, .019)],
                          GILT if raised else GOLD, 9, 2, Y, power=.69)
        for k in (0, 4):
            part.sweep([row[k] for row in rows], .006, LIGHT, 6, 1)
        for k in (1, 5):
            part.rim(rows[k], .0036, LAGOON)
        part.oval(end, (.019, .021, .023), ENAMEL, 8, 5)
        part.sweep([end + V((0, 0, -.014)), end + V((0, 0, .011)),
                    end + V((.019 * s, 0, .063))], [.019, .016, .001], GOLD, 7, 2)
        center = V((0, -.046 * s, .176))
        part.disk(center, -Y * s, gem_size * 1.92, .022, GILT, 8)
        part.disk(center - Y * s * .012, -Y * s, gem_size * 1.54, .014, ENAMEL, 8)
        part.rim(ellipse(center - Y * s * .019, (gem_size * 1.49, gem_size * 1.49), 10, X, Z), .004, GOLD)
        if s < 0:
            part.oval(center - Y * s * .024, (gem_size, gem_size * .59, gem_size), AQUA, 7, 5)
    gem((0, -.069, .176), gem_size)


def sword():
    blade = Part("Tide gauge - steel", "Hilt")
    hilt(blade)
    steel(blade, [(.137, .046, .026, 0), (.223, .077, .024, 0),
                  (.29, .059, .02, 0), (.99, .046, .015, 0),
                  (1.086, .036, .011, 0), (1.21, .0004, .0005, 0)])
    crossguard(blade, .183, .028)
    for face in (-1, 1):
        for j in range(13):
            z = .297 + .046 * j
            y = (.0186 - .00031 * j) * face
            x = .041 if j % 3 == 0 else .031
            blade.sweep([(.016, y, z), (x, y * .93, z + .013)], .0024, GOLD, 5, 1)
        for s in (-1, 1):
            blade.sweep([(.068 * s, face * .024, .203), (.042 * s, face * .022, .255),
                         (.014 * s, face * .022, .295)], [.011, .009, .001], GOLD, 7, 2)
        blade.oval((0, face * .014, 1.001), (.013, .004, .039), GILT, 6, 4)


def sheath():
    case = Part("Salt leather and brass chape", "Hilt")
    profile = [(.193, .086, .036), (.23, .084, .034), (.289, .073, .03),
               (.886, .062, .026), (1.06, .052, .022), (1.196, .023, .014), (1.237, .008, .006)]
    rows = [ellipse((0, 0, h), (w, d), 16) for h, w, d in profile]
    case.skin(rows, lambda i, j: GOLD if j in (0, 5) else ENAMEL if j != 4 else GILT)
    for j in (0, 1, 2, 3, 4, 5):
        case.rim(rows[j], .0045, GOLD if j < 4 else LIGHT)
    for j in (0, 4, 8, 12):
        case.sweep([r[j] for r in rows], .003, IVORY if j in (0, 8) else GOLD, 6, 1)
    for s in (-1, 1):
        for j in range(12):
            x, y, z = .047 - j * .0007, (.024 - j * .00023) * s, .305 + j * .047
            for side in (1, -1):
                case.sweep([(x * side, y, z), ((x + .006) * side, y, z + .011)], .0025, IVORY, 5, 1)
        compass(case, (0, .033 * s, .347), .043, GILT, PEARL, s, count=7)
    case.oval(Z * 1.235, (.014, .012, .017), GOLD, 9, 6)


def heavy():
    blade = Part("Keel - ballast and bevel", "Hilt")
    hilt(blade, -.315, .128, GILT, OXIDE)
    steel(blade, [(.131, .089, .044, 0), (.237, .145, .043, 0),
                  (.29, .12, .039, 0), (.354, .133, .035, 0),
                  (1.25, .112, .028, 0), (1.344, .089, .025, 0),
                  (1.363, .081, .023, 0), (1.53, .0005, .0008, 0)], True)
    crossguard(blade, .241, .039, True)
    for side in (-1, 1):
        for face in (-1, 1):
            for j in range(4):
                z = .292 + .072 * j
                y = (.038 - j * .0012) * face
                blade.sweep([(.022 * side, y, z), (.087 * side, y * .94, z + .03),
                             (.108 * side, y * .69, z + .07)],
                            [(.007, .012), (.006, .016), (.003, .001)],
                            GOLD if j == 0 else GILT, 7, 2, Y)
                blade.oval((.059 * side, y * 1.08, z + .02), (.006, .005, .007), LIGHT, 7, 4)
            tooth = [(.102 * side, .027 * face, .718), (.06 * side, .026 * face, .963),
                     (.036 * side, .027 * face, 1.247), (.017 * side, .021 * face, 1.335)]
            blade.sweep(tooth, [.001, .009, .006, .001], GILT, 6, 2)
        blade.sweep([(.065 * side, 0, .11), (.109 * side, 0, .094),
                     (.207 * side, 0, .112), (.234 * side, 0, .173)],
                    [.007, .018, .014, .009], STEEL, 7, 2, Y)


def hook():
    blade = Part("Undertow - crescent hook", "Hilt")
    hilt(blade, -.111, .127, GOLD, CORD)
    steel(blade, [(.13, .056, .025, 0), (.24, .052, .021, -.017),
                  (.358, .049, .02, -.007), (.51, .063, .019, .039),
                  (.623, .072, .016, .083), (.685, .053, .013, .087),
                  (.743, .036, .01, .061), (.82, .0004, .0004, 0)])
    crossguard(blade, .116, .021)
    blade.sweep([(.043, 0, .144), (.107, 0, .109), (.132, 0, .031),
                 (.107, 0, -.048), (0, 0, -.117)],
                [.016, .014, .013, .009, .007], GOLD, 8, 3, Y)
    for face in (-1, 1):
        blade.sweep([(.121, .012 * face, .621), (.137, .009 * face, .561),
                     (.136, .008 * face, .5), (.114, 0, .44)],
                    [(.011, .021), (.01, .021), (.006, .012), (.001, .001)], PATINA, 7, 2, Y)


def bow():
    riser = Part("Egret - double recurved riser", "Hilt")
    hilt(riser, -.105, .105, GILT, CORD, False)
    gem((0, -.074, .184), .02)
    for letter, s in (("Upper", 1), ("Lower", -1)):
        root = V((0, -.067, .268 * s))
        riser.sweep([Z * .113 * s, (0, -.031, .156 * s),
                     (0, -.057, .19 * s), root],
                    [(.029, .031), (.026, .04), (.024, .037), (.019, .023)], LAGOON, 12, 3, X)
        for j in (-1, 1):
            riser.sweep([(.024 * j, 0, .104 * s), (.028 * j, -.044, .17 * s),
                         (.024 * j, -.06, .21 * s), (.018 * j, -.068, .256 * s)],
                        [.007, .009, .008, .004], GOLD, 7, 2)
            riser.disk((.024 * j, -.05, .184 * s), X * j, .029, .009, GILT, 12)
            riser.disk((.029 * j, -.05, .184 * s), X * j, .021, .008, GOLD, 12)
            riser.oval((.033 * j, -.05, .184 * s), (.008, .015, .015), AQUA, 8, 5)
        riser.disk(root, Z, .029, .029, GOLD, 12)
        pivot(letter, root, "Hilt")
        arm = Part("Egret - spring limb " + letter, letter)
        tip = V((0, .149, .609 * s))
        arc = [root, (0, -.055, .324 * s), (0, -.009, .392 * s), (0, .076, .464 * s),
               (0, .137, .509 * s), (0, .161, .568 * s), tip, (0, .116, .646 * s)]
        rows = arm.sweep(arc, [(.021, .019), (.023, .019), (.022, .018), (.018, .015),
                              (.014, .013), (.012, .011), (.012, .009), (.001, .001)],
                         lambda i, j: IVORY if j > 14 else ASH if 3 <= i <= 6 else OAK, 10, 3, X)
        for j in (0, 5):
            arm.sweep([row[j] for row in rows], .0036, GOLD, 6, 1)
        for j in (1, 4, 13, 17, 18):
            arm.rim(rows[j], .0037, GOLD if j % 2 else ENAMEL, 6)
        for j in (0, 1, 2):
            end = (0, -.134 + j * .019, (.382 + .028 * j) * s)
            arm.sweep([(0, -.052 + j * .017, (.309 + .023 * j) * s),
                       (0, -.095 + j * .017, (.333 + .024 * j) * s), end],
                      [(.011, .013), (.014, .017), (.001, .001)],
                      BONE if j != 1 else GOLD, 7, 3, X)
        pivot("Notch" + letter, tip, letter)


def staff():
    pillar = Part("Ephemeris - meridian staff", "Hilt")
    hilt(pillar, -.154, .138, GOLD, LEAF, False)
    for a, b in ((-.558, -.155), (.143, .722)):
        pillar.sweep([Z * a, Z * b], .026, ENAMEL, 14, 1)
        for h in (a, b):
            ferrule(pillar, h, .034, .038, GOLD)
        coil(pillar, a + .03, b - .03, .026, 2, GILT)
    for j in range(4):
        ferrule(pillar, .265 + .054 * j, .029, .012, GOLD, None)
    for s in (-1, 1):
        pillar.sweep([(0, 0, .562), (.029 * s, 0, .645), (.099 * s, 0, .722),
                      (.126 * s, 0, .796), (.141 * s, 0, .812)],
                     [.006, .011, .022, .012, .001], GILT, 7, 2, Y)
    p = V((0, 0, .864))
    pillar.rim(ellipse(p, (.134, .134), 40, X, Z), .012, GOLD, 9, guide=Y)
    for j in range(16):
        a = tau * j / 16
        n = X * cos(a) + Z * sin(a)
        pillar.oval(p + n * .134, (.014, .015, .014), ENAMEL if j % 4 == 0 else GOLD, 8, 5)
        pillar.sweep([p + n * .119, p + n * (.102 if j % 4 == 0 else .111)], .0036, LIGHT, 5, 1)
    pivot("Orbit", p, "Hilt")
    orbit = Part("Ephemeris - suspended compass", "Orbit")
    orbit.rim(ellipse(p, (.094, .094), 28, X, Z), .006, PATINA, 7, guide=Y)
    for i in range(4):
        a = pi * i * .5
        n = X * cos(a) + Z * sin(a)
        orbit.sweep([p + n * .046, p + n * .075, p + n * .097],
                    [(.002, .002), (.01, .013), (.004, .007)], GOLD, 6, 1, Y)
    gem(p, .039, GLOW)


def spear():
    haft = Part("Ferry lance - wave breaker", "Hilt")
    hilt(haft, -.123, .147, GOLD, OXIDE, False)
    for a, b in ((-.419, -.123), (.147, 1.405)):
        haft.sweep([Z * a, Z * b], .025, OAK, 14, 1)
        for h in (a, b):
            ferrule(haft, h, .033, .032)
    coil(haft, .17, .393, .025, 8, ENAMEL, .003)
    for j in range(5):
        ferrule(haft, .781 + .117 * j, .025, .014, GILT, None)
    tip = Part("Ferry lance - anchor head", "Hilt")
    steel(tip, [(1.328, .037, .024, 0), (1.532, .041, .021, 0),
                (1.636, .074, .023, 0), (1.69, .051, .019, 0),
                (1.92, .0005, .0007, 0)])
    for s in (-1, 1):
        tip.sweep([(0, 0, 1.394), (.058 * s, 0, 1.436), (.091 * s, 0, 1.503),
                   (.078 * s, 0, 1.568), (.098 * s, 0, 1.652)],
                  [(.019, .028), (.017, .02), (.014, .018), (.011, .014), (.001, .001)],
                  PATINA, 8, 3, Y)
        tip.disk((0, .027 * s, 1.45), Y, .043, .013, GILT, 7)
        compass(tip, (0, .032 * s, 1.45), .052, GOLD, AQUA, s)
        root = V((s * .03, .012, 1.332))
        joint = "Pennon" + ("A" if s < 0 else "B")
        pivot(joint, root, "Hilt")
        cloth = Part("Ferry lance - wind tail " + joint, joint)
        row = cloth.sweep([root, (s * .057, .027, 1.254), (s * .064, .067, 1.173),
                           (s * .092, .052, 1.11 - .053 * s), (s * .119, .036, 1.04 - .05 * s)],
                          [(.01, .004), (.025, .004), (.031, .004), (.019, .004), (.001, .001)],
                          "Fabric_Flame_B42F27", 8, 3, X)
        cloth.sweep([r[0] for r in row], .0025, IVORY, 5, 1)
    gem((0, -.036, 1.45), .021)


def shield():
    plate = Part("Merchant seal - seven lamps", "Hilt")
    origin = V((0, .082, 0))
    plate.sweep([origin - Z * .089, origin + Z * .089], .024, WRAP, 10, 1)
    for s in (-1, 1):
        p = origin + s * Z * .087
        plate.sweep([p, p - Y * .021, p - Y * .068], [.023, .017, .021], STEEL, 10, 1)
    rows = [ellipse((0, y, 0), (r, r), 42, X, Z) for r, y in
            ((.232, .019), (.249, .012), (.25, -.013), (.224, -.022), (.149, -.04), (.079, -.053))]
    plate.skin(rows, lambda i, j: GILT if j <= 1 else GOLD if j == 2 else
               ENAMEL if (i // 3) % 2 else LAGOON)
    for i in (1, 2, 3):
        plate.rim(rows[i], .007, GOLD, 7, guide=Y)
    plate.rim(ellipse((0, -.038, 0), (.159, .159), 35, X, Z), .005, IVORY, 6, guide=Y)
    for j in range(7):
        a = j * tau / 7
        n = X * sin(a) + Z * cos(a)
        plate.sweep([n * .055 - Y * .054, n * .114 - Y * .048, n * .184 - Y * .032,
                     n * .231 - Y * .025], [(.01, .021), (.006, .012), (.005, .008), (.003, .001)],
                    GOLD, 7, 2, Y)
        plate.disk(n * .175 - Y * .034, -Y, .025, .009, GILT, 9)
        plate.oval(n * .175 - Y * .041, (.015, .008, .015), PEARL, 8, 5)
        for i in (-1, 1):
            q = X * sin(a + .18 * i) + Z * cos(a + .18 * i)
            plate.oval(q * .237 - Y * .022, (.007, .006, .007), IVORY, 7, 4)
    plate.disk((0, -.056, 0), -Y, .091, .021, GOLD, 14)
    plate.disk((0, -.067, 0), -Y, .076, .013, ENAMEL, 14)
    compass(plate, (0, -.08, 0), .073, GOLD, PEARL, count=7)
    gem((0, -.092, 0), .021, AQUA)


def arrow():
    shaft = Part("Gannet - reed shaft", "Hilt")
    shaft.sweep([-Z * .64, -Z * .041], .009, ASH, 7, 1)
    for j in range(3):
        line = X * cos(j * tau / 3) + Y * sin(j * tau / 3)
        shaft.sweep([line * .018 - Z * .626, line * .014 - Z * .56, line * .007 - Z * .499],
                    [(.017, .002), (.014, .002), (.002, .002)], IVORY if j > 0 else ENAMEL,
                    6, 1, line)
    for j in (.632, .51, .077):
        shaft.disk(-Z * j, Z, .011, .017, GILT, 7)
    steel(shaft, [(-.079, .011, .009, 0), (-.071, .028, .012, 0), (0, .0004, .0006, 0)])


PATTERNS = {"Gauge": sword, "Egret": bow, "Ephemeris": staff, "Undertow": hook,
            "Keel": heavy, "Breaker": spear, "SevenLamps": shield, "Gannet": arrow,
            "Sheath": sheath}


if __name__ == "__main__":
    atelier.SOURCE = atelier.PROJECT / "ArtSource" / "Tidearms"
    targets = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name in targets or PATTERNS:
        atelier.reset()
        pivot("Hilt", (0, 0, 0))
        PATTERNS[name]()
        atelier.finish(name)
