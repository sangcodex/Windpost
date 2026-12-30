"""A castaway's hammock with a notched tally board, and the broken-chain inspection light."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from finish import chip
from fittings import BLACK, LIGHT, SALT, TIN, link, ring
from joinery import (
    AMBER, BRONZE, CHERRY, CLAY, CLOTH, CORD, CREAM, DARK, GLAZE, GOLD, HONEY, IRON, LEATHER, NAVY,
    OCEAN, PATINA, SEA, SIDES, STEEL, TEAL, TRIM, WOOD, braid, hoop, plank, spindle, strut, stud,
)
from stone import CHIPS, OAK, salt_line


def _ledger(wall: Part):
    plank(wall, (0, -.045, 1.067), (1.294, .09, .41), DARK, .015)
    for i in range(3):
        plank(wall, (0, -.096, .94 + i * .128), (1.278, .044, .123), CHIPS[(2 * i + 1) % 6], .006)
    # Each cut sits behind the face. The floor of each notch catches the patina.
    for row in range(2):
        h = 1.035 + row * .137
        xs = [-.355 + .064 * i + (.076 if i > 1 else 0) for i in range(7)]
        if not row:
            xs += [.174, .238, .302, .366]
        lo = -.453
        for j, x in enumerate(xs):
            high = (.048 if j < 2 else .081) + .009 * sin(3 * j + row)
            plank(wall, ((lo + x - .008) * .5, -.129, h), (x - .008 - lo, .026, .134), OAK, .002)
            for s in SIDES:
                plank(wall, (x, -.129, h + s * (.134 + high) * .25), (.016, .026, (.134 - high) * .5),
                      OAK, .002)
            plank(wall, (x, -.122, h), (.014, .009, high), CREAM if row else HONEY, .002)
            lo = x + .008
        plank(wall, ((lo + .459) * .5, -.129, h), (.459 - lo, .026, .134), OAK, .002)
    for s in SIDES:
        plank(wall, (s * .516, -.124, 1.101), (.107, .064, .361), STEEL)
        for h in (.987, 1.232):
            stud(wall, (s * .516, -.154, h), .021, BRONZE)
    chip(wall, (-.26, -.117, .943), .128, SALT)
    wall.sweep([(.212, -.149, .927), (.291, -.156, .957), (.392, -.143, .931)], .005, PATINA, 6, 3)
    for j in range(3):
        wall.sweep([(.24 + .057 * j, -.151, .918), (.261 + .053 * j, -.154, .898)], .004, STEEL, 6, 1)


def _posts(wall: Part):
    for s in SIDES:
        x = 1.235 * s
        plank(wall, (x, -.062, 1.071), (.169, .124, .742), OAK, .018)
        for h in (.798, 1.351):
            plank(wall, (x, -.127, h), (.158, .041, .108), IRON)
            stud(wall, (x, -.152, h), .024, GOLD)
        plank(wall, (x, -.317, 1.211), (.117, .591, .118), WOOD, .013)
        strut(wall, (x, -.079, .922), (x, -.446, 1.193), .073, .083, CHERRY)
        plank(wall, (x, -.53, 1.213), (.138, .129, .14), BRONZE)
        wall.disk((x, -.53, 1.137), Z, .042, .048, IRON, 9)
        wall.disk((x, -.53, 1.076), X, .015, .157, STEEL, 12)
        for t in SIDES:
            plank(wall, (x + .052 * t, -.53, 1.116), (.021, .061, .117), IRON)
            stud(wall, (x + .072 * t, -.53, 1.076), .022, GOLD, X)
        salt_line(wall, x, -.126, 1.021, .144)


def _cloth(x, t):
    end = x / .932
    fold = .006 * cos(18 * t + x * 2.714)
    y = -.53 + (.369 - end * end * .124) * t
    z = .368 + .328 * end * end + .089 * t * t + fold
    return V((x, y, z))


def _sew(cloth, surface, outer, inner, depth):
    bottom = [[v - Z * depth for v in row] for row in surface]
    cloth.skin(surface, outer, closed=False, cap=False)
    cloth.skin(bottom[::-1], inner, closed=False, cap=False)
    for shell in (surface, bottom):
        for side in (0, -1):
            cloth.sweep([row[side] for row in shell], depth * .49, inner, 6, 1, Z)
    for side in (0, -1):
        cloth.sweep(surface[side], depth * .73, inner, 6, 1, Z)
    for side in (0, -1):
        a, b = [row[side] for row in surface], [row[side] for row in bottom]
        cloth.skin([b, a] if side == 0 else [a, b], inner, closed=False, cap=False)
        cloth.skin([surface[side], bottom[side]] if side == 0 else [bottom[side], surface[side]],
                   inner, closed=False, cap=False)


def _hammock(sling: Part):
    fabric = [[_cloth(.932 * (i / 12 - 1), j / 6 - 1) for i in range(25)] for j in range(13)]
    _sew(sling, fabric, lambda i, j: NAVY if j in (1, 10) else OCEAN, CREAM, .023)
    for j in (1, 11):
        sling.stitch([v + .007 * Z for v in fabric[j]], CREAM, .045, .0026)
    for s in SIDES:
        c = V((1.235 * s, -.53, 1.076))
        ring(sling, c, X, .035, .019, .052, BRONZE, 12)
        mid = c - .067 * s * X - .124 * Z
        sling.sweep([c - .032 * Z, mid], .016, CORD, 8, 1)
        for i in range(7):
            edge = _cloth(s * .932, i / 3 - 1)
            sling.sweep([edge, mid], .008, CREAM if i % 2 else CORD, 6, 1)
            stud(sling, edge, .016, GOLD, Z)
        sling.oval(mid, (.033, .036, .04), CORD, 11, 6)
        for j in range(3):
            hoop(sling, mid + Z * .012 * (j - 1), .033, .005, DARK, 12, X, Y)
        strut(sling, _cloth(s * .932, -1), _cloth(s * .932, 1), .038, .034, HONEY, X)
    pillow = Part("Old ticking pillow", "Sling")
    pillow.oval((-.643, -.53, .623), (.19, .243, .081), CREAM, 16, 9, (0, .438, -.102), .642)
    for j in range(3):
        z = .665 - j * .018
        pillow.sweep([(-.778 + .023 * j, -.704, z), (-.747 + .023 * j, -.722, z + .033),
                      (-.711 + .023 * j, -.69, z + .042)], .0041, CORD, 6, 2)
    blanket = Part("Salvaged pennant blanket", "Sling")
    folds = []
    for i in range(16):
        t = i / 14
        row = []
        for k in range(12):
            x = .146 + .046 * k + .019 * cos(t * 6)
            v = _cloth(x, -1 if i < 3 else 2 * t - 1.218)
            v.z += .045 + .012 * cos(k * 1.718) + .017 * sin(t * pi) - .072 * max(0, 2 - i)
            v.y -= max(0, 3 - i) * .034
            row.append(v)
        folds.append(row)
    _sew(blanket, folds, lambda i, j: CREAM if i in (1, 9) else CLOTH, LEATHER, .014)
    for i in range(7):
        k = i + 2
        a = folds[0][k]
        blanket.sweep([a, a - Y * .019 - Z * .032, a - Z * (.079 + .014 * sin(i))],
                      [.005, .007, .004], CREAM, 6, 2)


def _bowl(p: Part):
    c = V((-.787, -.72, 0))
    p.disk(c + .019 * Z, Z, .094, .038, CLAY, 14)
    # Close a broken sector at each torn edge to expose the thickness of the ceramic.
    profile = ((.023, .092), (.065, .126), (.148, .178), (.165, .178),
               (.165, .158), (.146, .157), (.072, .113), (.04, .088), (.023, .092))
    loops = []
    for i in range(16):
        a = -.471 + 4.372 * i / 15
        u = X * cos(a) + Y * sin(a)
        low = .023 * (1 + i % 3) if i in (0, 1, 14, 15) else 0
        loops.append([c + u * r + Z * (z - low if z > .1 else z) for z, r in profile])
    for i in range(15):
        for j in range(8):
            q = (loops[i][j], loops[i + 1][j], loops[i + 1][j + 1], loops[i][j + 1])
            p.face([p.vertex(v) for v in q], GLAZE if j in (1, 3) else CLAY, True)
    for end in (0, -1):
        for j in range(3):
            q = [loops[end][k] for k in (j, j + 1, 6 - j, 7 - j)]
            p.face([p.vertex(v) for v in (q if end == 0 else q[::-1])], CLAY)
        q = [loops[end][k] for k in (3, 4)]
        p.sweep(q, .003, CLAY, 5, 1)
    p.disk(c + Z * .041, Z, .091, .013, CLAY, 14)
    for j in range(3):
        p.oval(c + V((.071 * j - .053, -.136, .018)), (.022, .032, .014), GLAZE, 6, 4)
    p.sweep([(-.582, -.67, .015), (-.316, -.826, .013)], .013, OAK, 7, 1)
    p.oval((-.578, -.676, .013), (.061, .04, .013), HONEY, 11, 6, (0, 0, -.52))


def prison_cot():
    wall = Part("Dock staples and numbered chalkboard", "Frame")
    _posts(wall)
    _ledger(wall)
    _bowl(Part("Chipped broth bowl and spoon", "Frame"))
    pivot("Sling", (0, -.53, 1.076), "Frame")
    _hammock(Part("Corded sailor hammock", "Sling"))
    pivot("Tally", (0, -.143, 1.184), "Frame")


def desk_lantern():
    p = Part("Gear lantern with snapped safety chain", "Frame")
    spindle(p, 0, 0, [(0, .095), (.008, .103), (.022, .105), (.036, .084), (.047, .081)],
            BRONZE, 12)
    spindle(p, 0, 0, [(.029, .094), (.051, .096), (.061, .082), (.074, .072)], TEAL, 12)
    for z, r, mat in ((.028, .098, GOLD), (.064, .081, TRIM), (.221, .087, GOLD)):
        hoop(p, Z * z, r, .005, mat, 18, X, Y)
    for j in range(6):
        a = tau * j / 6
        u = X * cos(a) + Y * sin(a)
        p.sweep([Z * .052 + u * .075, Z * .121 + u * .094, Z * .227 + u * .071],
                [.009, .005, .008], BRONZE, 8, 3)
        stud(p, Z * .043 + u * .095, .008, TRIM, u)
    p.disk((0, 0, .083), Z, .043, .019, IRON, 12)
    p.disk((0, 0, .099), Z, .016, .023, BLACK, 10)
    spindle(p, 0, 0, [(.215, .077), (.235, .092), (.242, .091),
                        (.265, .048), (.277, .043)], SEA, 12)
    ring(p, Z * .251, Z, .088, .063, .016, BRONZE)
    for j in range(12):
        a = tau * j / 12
        u = X * cos(a) + Y * sin(a)
        plank(p, u * .09 + Z * .251, (.023, .024, .016), GOLD, .003, (0, 0, a))
    p.disk(Z * .281, Z, .046, .012, PATINA, 8)
    p.disk(Z * .291, Z, .028, .011, GOLD, 8)
    for s in SIDES:
        p.disk(X * .095 * s + Z * .228, X, .017, .071, STEEL, 9)
        p.disk(X * .132 * s + Z * .228, X, .018, .009, GOLD, 10)
    for j in range(4):
        link(p, (.103, .001, .193 - .044 * j), Y if not j % 2 else X, Z, .016, TIN, broken=j == 3)
    pivot("Scrap", (.151, -.061, 0), "Frame")
    loose = Part("Detached length left on the desk", "Scrap")
    for j in range(3):
        link(loose, (.128 + .039 * j, -.046 - .017 * j, .021 if j == 1 else .0043),
             Z if j == 1 else Y, -X, .016, TIN, broken=j == 2)
    pivot("Flame", (0, 0, .102), "Frame")
    flame = Part("Amber flame over a split wick", "Flame")
    flame.loft([(.101, .012, .014), (.118, .033, .028), (.143, .036, .032),
                (.164, .021, .021, -.006), (.207, .001, .001, .017)], AMBER, 12, 2)
    flame.oval((.003, -.026, .128), (.016, .013, .023), LIGHT, 11, 6)
    pivot("Bail", (0, 0, .228), "Frame")
    bail = Part("Cold leather grip", "Bail")
    for s in SIDES:
        ring(bail, X * .119 * s + Z * .228, X, .027, .019, .015, BRONZE, 12)
        bail.sweep([(s * .119, 0, .25), (s * .117, 0, .326), (s * .085, 0, .372),
                    (s * .054, 0, .378)], .009, GOLD, 9, 3)
    bail.disk(Z * .378, X, .016, .126, DARK, 10)
    braid(bail, (-.056, 0, .378), (.056, 0, .378), .016, .002, 7, CORD, Y)
    pivot("Grip", (0, 0, .378), "Bail")
