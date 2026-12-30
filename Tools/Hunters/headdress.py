"""Lighthouse, kestrel, sundial, coral and rivet. All brims leave the eyes exposed."""
from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, smooth
from portrait import GOLD, LIGHT
from tailoring import PIPING, SHOE, TAN, THREAD, WALNUT, button, palette

from dress import AQUA, EMBER, GILT, INK, IVORY, OXIDE, PATINA, PEARL, SILVER, STEEL, compass


def coif(part, metal):
    rows = part.loft([(1.306, .226, .201), (1.317, .24, .215),
                      (1.36, .239, .218), (1.376, .224, .204)],
                     metal, 36, steps=2, warp=lambda p, a: p - Z * (.025 * sin(a)))
    part.rim(rows[2], .0047, GOLD)
    part.rim(rows[-3], .003, GILT)
    return rows


def aegis(face):
    hat = Part("Aegis - open sallet", "Head")
    shell = hat.loft([(1.307, .231, .211), (1.32, .245, .219),
                      (1.405, .238, .212), (1.478, .192, .18),
                      (1.526, .123, .124), (1.54, .053, .066),
                      (1.543, .007, .007)], STEEL, 36, steps=3,
                     warp=lambda p, a: p - Z * (.025 * sin(a) * max(0, (1.5 - p.z) * 5)))
    hat.rim(shell[3], .006, GOLD)
    for i in (0, 6, 12, 18, 21, 24, 27, 30, 33):
        hat.sweep([row[i] for row in shell[2:-3]], .0048, SILVER, 6, 1, Y)
    hat.disk((0, .001, 1.544), Z, .073, .024, GILT, 20)
    hat.disk((0, .001, 1.562), Z, .057, .019, GOLD, 20)
    plume = Part("Aegis - wave crest", "Head")
    for i in range(-2, 3):
        x = i * .017
        plume.sweep([(x, 0, 1.56), (x * .97, -.017, 1.625),
                     (x * 1.31, .033, 1.677 - .009 * abs(i)), (x * 1.4, .147, 1.67),
                     (x * 1.1, .243, 1.57 - .013 * abs(i)),
                     (x, .26, 1.465 - .019 * abs(i)), (x, .307, 1.425 - .02 * abs(i))],
                    [(.011, .019), (.017, .038), (.017, .041),
                     (.016, .037), (.014, .026), (.012, .019), (.001, .001)],
                    palette("Courier")[3 + (i % 3)], 8, 3, X)
    guard = Part("Aegis - hinged cheeks", "Head")
    rim = coif(guard, STEEL)
    guard.rim(rim[2], .0055, LIGHT)
    for s in (-1, 1):
        rows = guard.sweep([(.219 * s, -.047, 1.35), (.226 * s, -.077, 1.297),
                            (.226 * s, -.099, 1.222), (.209 * s, -.112, 1.155),
                            (.185 * s, -.113, 1.115)],
                           [(.037, .079), (.035, .069), (.03, .053),
                            (.02, .04), (.007, .008)], STEEL, 10, 3, X, power=.69)
        for i in (2, 7):
            guard.sweep([row[i] for row in rows], .0039, GOLD, 6, 1)
        c = V((.255 * s, -.065, 1.295))
        n = V((s, -.19, -.04)).normalized()
        guard.disk(c, n, .049, .023, GILT, 12)
        guard.disk(c + .014 * n, n, .041, .012, GOLD, 12)
        guard.disk(c + .021 * n, n, .03, .009, OXIDE, 12)
        guard.disk(c + .027 * n, n, .015, .012, AQUA, 7)
        for j in range(1, 4):
            a = j * .28
            q = V((.25 * s * sin(a), -.229 * cos(a), 1.36 + .022 * cos(a)))
            guard.oval(q, (.007, .006, .007), LIGHT, 8, 5)
    compass(guard, (0, -.235, 1.39), .067, GOLD, AQUA)
    for s in (-1, 1):
        guard.sweep([(.018 * s, -.235, 1.379), (.057 * s, -.225, 1.387),
                     (.102 * s, -.205, 1.405), (.139 * s, -.178, 1.434)],
                    [(.015, .007), (.012, .006), (.01, .005), (.001, .001)], GOLD, 7, 3, Z)


def feather(part, p, q, r, width, base, tip):
    line = smooth([V(p), V(q), V(r)], 6)
    edges = [width * max(.01, sin(i * pi / (len(line) - 1))) ** .6 for i in range(len(line))]
    part.sweep(line, [(w, .006) for w in edges], lambda i, j: tip if j > 7 else base,
               10, 1, X)
    part.sweep([v - Y * .0056 for v in line], [.0036 - j * .00023 for j in range(len(line))],
               GILT, 5, 1)
    for i in (3, 5, 7, 9):
        for sign in (-1, 1):
            t = (line[i + 1] - line[i - 1]).normalized()
            off = Y.cross(t).normalized() * sign
            part.sweep([line[i] - Y * .006, line[i] + .014 * t + edges[i] * off * .9 - Y * .003],
                       [.0013, .0005], THREAD, 4, 1)


def braid(face, s):
    plait = Part("Kestrel - woven sidelock", "Head")
    for i in range(3):
        strand = []
        for j in range(20):
            u = j / 19
            t = i * tau / 3 + 10 * u
            strand.append((s * (.207 + .017 * sin(t) + .008 * sin(pi * u)),
                           .061 + .015 * cos(t) + .051 * u, 1.28 - .24 * u))
        plait.sweep(strand, [.024 - j * .00051 for j in range(20)],
                    (face.hair, face.glint, face.shade)[i], 8, 1, X)
    plait.disk((.207 * s, .113, 1.049), Z, .033, .019, GOLD, 12)
    plait.sweep([(.207 * s, .11, 1.049), (.211 * s, .136, 1.016), (.233 * s, .147, .984)],
                [.021, .03, .001], face.hair, 10, 3)


def kestrel(face):
    hat = Part("Kestrel - turned huntsman's cap", "Head")
    wool, edge, trim, wrap, _, accent, _ = palette("Courier")

    def curve(p, a):
        x, y, z = p
        w = max(0., min(1., (1.515 - z) / .18))
        roll = max(0., (x - .157) * 6) ** 2
        return V((x - .033 * roll, y, z + w * (-.058 * y - .1 * x + .106 * roll + .012 * cos(a * 3))))

    rows = hat.loft([(1.322, .205, .203), (1.316, .312, .272),
                     (1.324, .336, .299, 0, -.014), (1.335, .329, .298, 0, -.014),
                     (1.344, .245, .232), (1.405, .236, .216),
                     (1.481, .182, .194, -.022, .022), (1.524, .123, .147, -.042, .046),
                     (1.544, .071, .088, -.072, .079), (1.581, .008, .009, -.129, .141)],
                    lambda i, j: trim if j < 5 else wool if j < 10 else edge,
                    40, steps=2, warp=curve)
    hat.rim(rows[4], .005, accent)
    hat.rim(rows[6], .0032, trim)
    for j in (0, 6, 12, 18, 24, 30, 36):
        hat.sweep([row[j] for row in rows[9:-1]], .0031, wool, 5, 1)
    band = hat.loft([(1.35, .25, .24), (1.355, .25, .24), (1.398, .243, .227),
                     (1.405, .239, .222)], SHOE, 36, warp=curve)
    hat.rim(band[2], .0031, PIPING)
    hat.stitch(band[1], THREAD)
    feather(hat, (.134, -.216, 1.372), (.262, -.083, 1.563), (.282, .049, 1.741),
            .048, IVORY, wrap)
    feather(hat, (.143, -.208, 1.372), (.276, -.121, 1.483), (.351, -.022, 1.582),
            .029, wrap, IVORY)
    compass(hat, (.136, -.222, 1.38), .049, GOLD, EMBER, count=6)
    braid(face, -1)
    braid(face, 1)


def solstice(face):
    hat = Part("Solstice - celestial chart", "Head")
    wool, edge, trim, wrap, _, accent, _ = palette("Courier")

    def wave(p, a):
        w = max(0., min(1., (1.56 - p.z) * 4.5))
        radius = max(0., (abs(p.x) + abs(p.y) - .3) * 2)
        return p + Z * w * (.018 * cos(a * 3 + 1) - p.x * .055 - .066 * p.y + .022 * radius)

    brim = hat.loft([(1.334, .23, .217), (1.316, .314, .299),
                     (1.332, .369, .348), (1.343, .375, .354), (1.351, .362, .342),
                     (1.342, .305, .298), (1.369, .246, .237)],
                    lambda i, j: trim if j < 6 else wool, 48, steps=2, warp=wave)
    hat.rim(brim[6], .0055, GOLD)
    hat.rim(brim[9], .003, accent)
    for j in range(0, 48, 3):
        hat.oval(brim[7][j], (.006, .006, .006), PEARL, 7, 4)
    cone = hat.loft([(1.342, .247, .237), (1.438, .227, .214),
                     (1.515, .157, .164, -.011, .023), (1.57, .143, .128, -.021, .03),
                     (1.581, .146, .13, -.014, .03), (1.632, .094, .096, -.012, .037),
                     (1.732, .068, .067, .044, .053), (1.755, .037, .043, .129, .048),
                     (1.724, .025, .026, .192, .022), (1.673, .007, .007, .23, 0)],
                    wool, 36, steps=3, warp=wave)
    for j in (0, 9, 18, 27):
        hat.sweep([row[j] for row in cone[2:-4]], .0023, edge, 5, 1, X)
    band = hat.loft([(1.367, .251, .241), (1.375, .25, .239),
                     (1.426, .238, .228), (1.437, .23, .221)], wrap, 40, warp=wave)
    for i in (1, 2):
        hat.rim(band[i], .0036, GOLD)
    for i in (5, 9, 15, 19):
        path = [cone[i + j % 3][(j * 3 + i) % 36] for j in range(6)]
        hat.sweep(path, .0016, GILT, 5, 1)
        for j, c in enumerate(path):
            hat.oval(c, (.006, .006, .006), LIGHT if j != 2 else AQUA, 6, 4)
    base = V((-.116, -.226, 1.43))
    arc = [base + V((.054 * cos(a * .18 + .79), .002, .054 * sin(a * .18 + .79))) for a in range(27)]
    hat.sweep(arc, [.001 + .019 * sin(i * pi / 26) for i in range(27)], GOLD, 9, 1, Y)
    compass(hat, base + X * .018, .035, LIGHT, AQUA)
    for i in range(3):
        k = V((.229, 0, 1.674 - .014 * i))
        hat.rim(ellipse(k, (.007, .012), 10, X if i != 1 else Y, Z), .0028, GOLD)
    hat.oval((.229, 0, 1.618), (.018, .018, .024), AQUA, 7, 5)
    for sign in (-1, 1):
        for j in range(3):
            s = sign * (.19 - .039 * j)
            hat.sweep([(s, .088, 1.32), (s * 1.11, .113 + j * .038, 1.17),
                       (s * 1.04, .145 + .032 * j, 1.074), (s * 1.16, .117 + j * .031, 1.02),
                       (s * 1.22, .102 + j * .026, 1.045)],
                      [.034, .044, .036, .021, .002], face.hair if j != 1 else face.shade, 9, 3)


def reef(face):
    hat = Part("Reef - tide combs and pearls", "Head")
    wool, edge, trim, wrap, _, accent, _ = palette("Courier")
    # Braided coil and windward locks keep the uncovered crown readable.
    hat.oval((0, .016, 1.352), (.232, .212, .173), face.hair, 28, 14)
    for j in range(13):
        a = tau * j / 13
        line = [(.221 * cos(a), .002 + .193 * sin(a), 1.313),
                (.226 * cos(a + .1), .012 + .208 * sin(a + .1), 1.372),
                (.182 * cos(a + .29), .057 + .163 * sin(a + .29), 1.458),
                (.107 * cos(a + .5), .087 + .102 * sin(a + .5), 1.512),
                (.038 * cos(a + .6), .135 + .043 * sin(a + .6), 1.528)]
        hat.sweep(line, [(.013, .012), (.018, .05), (.028, .049), (.025, .04), (.01, .019)],
                  face.hair if j % 4 else face.glint, 8, 3, (cos(a), sin(a), 0))
    hat.oval((.036, .159, 1.591), (.128, .111, .117), face.hair, 18, 10)
    for j in range(7):
        a = j * tau / 7
        k = V((.036, .159, 1.591))
        plane = X * cos(a) + Y * sin(a)
        hat.sweep([k + plane * .086 - Z * .097, k + plane * .114,
                   k + plane * .078 + Z * .086, k + Z * .112],
                  [.019, .03, .027, .016], face.hair if j % 3 else face.glint, 8, 3, plane)
    hat.rim(ellipse((.036, .145, 1.516), (.119, .116)), .014, wrap, n=8)
    band = hat.loft([(1.304, .23, .21), (1.311, .245, .222),
                     (1.338, .247, .217), (1.349, .243, .211)], wool,
                    36, steps=1, warp=lambda p, a: p - Z * (.028 * sin(a) + .012 * cos(2 * a)))
    hat.rim(band[1], .0042, LIGHT)
    hat.rim(band[2], .0034, GOLD)
    compass(hat, (0, -.227, 1.363), .046, GOLD, EMBER)
    for s in (-1, 1):
        for j in range(3):
            line = [(.198 * s, -.118, 1.34 - j * .014),
                    ((.247 + j * .015) * s, -.099, 1.393 - j * .034),
                    ((.268 + j * .028) * s, -.068, 1.47 - j * .05),
                    ((.281 + j * .036) * s, -.039, 1.55 - j * .065)]
            hat.sweep(line, [.017, .024, .015, .001], (wrap, edge, accent)[j], 8, 3, Y)
            hat.sweep([V(q) - .015 * Y for q in line], [.003, .005, .003, .0005], GOLD, 5, 3, X)
        button(hat, (.213 * s, -.141, 1.313), (.7 * s, -.69, .09), .03, AQUA)
        for i in range(4):
            hat.oval((.248 * s, -.106, 1.293 - .023 * i), (.012, .012, .012), PEARL, 8, 5)
        hat.oval((.247 * s, -.106, 1.188), (.019, .019, .03), AQUA, 8, 5)
        for j in range(2):
            hat.sweep([(.177 * s, -.118, 1.37), (.203 * s, -.102, 1.276),
                       ((.207 + j * .015) * s, -.12, 1.197), (.19 * s, -.126, 1.124 - .039 * j)],
                      [.021, .025, .019, .001], face.hair if j else face.glint, 8, 3, X)


def rivet(face):
    hat = Part("Rivet - oilskin flying cap", "Head")
    wool, edge, trim, wrap, _, accent, _ = palette("Courier")
    crown = hat.loft([(1.314, .234, .21), (1.36, .248, .223),
                      (1.435, .233, .212), (1.496, .195, .181), (1.531, .121, .113),
                      (1.548, .049, .043), (1.549, .011, .009)],
                     lambda i, j: wool if (i // 6) % 2 else edge, 36, steps=3)
    for j in range(0, 36, 6):
        hat.sweep([q[j] for q in crown[:-2]], .0047, TAN, 6, 1)
    hat.disk((0, 0, 1.547), Z, .038, .019, GOLD, 12)
    coif(hat, WALNUT)
    hat.sweep([(-.107, -.248, 1.409), (0, -.258, 1.414), (.107, -.248, 1.409)],
              [.013, .008, .013], GILT, 8, 2)
    for sign in (-1, 1):
        c = V((sign * .102, -.219, 1.412))
        axis = V((sign * .34, -.91, .18)).normalized()
        for r, d, mat in ((.102, 0, SHOE), (.092, .022, GILT), (.086, .036, GOLD),
                          (.075, .044, OXIDE), (.065, .05, "Eye_Mercury_137984")):
            hat.disk(c + axis * d, axis, r, .023, mat, 24)
        across = axis.cross(Z).normalized()
        up = across.cross(axis)
        for j in range(8):
            a = tau * j / 8
            center = c + .081 * (across * cos(a) + up * sin(a)) + axis * .051
            hat.disk(center, axis, .005, .006, LIGHT, 6)
        for j in range(2):
            p = c + axis * .063 + up * .019 + across * (.013 + j * .021)
            hat.sweep([p - up * .026 + across * .026, p + up * .018 - across * .019],
                      [.005 - j * .002, .0035 - j * .001], AQUA if j else PEARL, 6, 1, axis)
        cover = hat.sweep([(.225 * sign, .014, 1.382), (.239 * sign, -.003, 1.31),
                           (.239 * sign, -.017, 1.195), (.218 * sign, -.034, 1.147)],
                          [(.02, .061), (.029, .104), (.033, .077), (.017, .042)], SHOE, 14, 3, X)
        hat.sweep([row[4] for row in cover], .006, PIPING, 6, 1)
        hub = V((.264 * sign, -.012, 1.246))
        n = sign * X
        for r, d, mat in ((.076, 0, STEEL), (.064, .013, GILT), (.052, .026, PATINA)):
            hat.disk(hub + d * n, n, r, .023, mat, 16)
        for j in (-1, 0, 1):
            p = hub + n * .038 + Z * (.024 * j)
            hat.sweep([p + Y * .031, p - Y * .031], .0041, OXIDE, 6, 1)
    hat.sweep([(-.278, .01, 1.294), (-.311, .032, 1.467),
               (-.324, .046, 1.544)], [.01, .006, .005], GILT, 8, 1)
    hat.oval((-.324, .046, 1.545), (.018, .018, .018), EMBER, 10, 6)


SHAPES = {"Aegis": aegis, "Kestrel": kestrel, "Solstice": solstice, "Reef": reef, "Rivet": rivet}
