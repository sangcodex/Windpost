"""Each silhouette doubles as a clue to the wearer's trade."""
from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, ellipse
from portrait import GOLD, LIGHT
from tailoring import PIPING, SHOE, TAN, THREAD, WALNUT, buckle, button, palette

from dress import AQUA, EMBER, GILT, INK, IVORY, OXIDE, PATINA, PEARL, SILVER, STEEL, compass


def strap():
    strap = Part("Harness - twin straps and yoke", "Spine")
    for sign in (-1, 1):
        path = [(sign * .091, .155, .632), (sign * .115, .15, .818),
                (sign * .13, .129, .927), (sign * .139, .067, .976),
                (sign * .154, -.045, .963), (sign * .15, -.091, .917),
                (sign * .127, -.12, .855), (sign * .109, -.111, .731)]
        rows = strap.sweep(path, [(.02, .009)] * len(path), SHOE, 8, 3, X, power=.55)
        for i in (0, 4):
            strap.sweep([row[i] for row in rows], .0024, TAN, 5, 1)
        button(strap, (sign * .113, -.133, .792), (sign * .31, -.94, 0), .0125)
    strap.oval((0, .146, .827), (.162, .024, .077), WALNUT, 16, 6, power=.57)


def shield():
    plate = Part("Aegis - tide plate", "Spine")
    for i in range(3):
        z = .745 + i * .048
        rows = plate.loft([(z, .168 + .011 * i, .14 + .009 * i),
                           (z + .012, .177 + .011 * i, .145 + .009 * i),
                           (z + .053, .179 + .01 * i, .143 + .01 * i),
                           (z + .085, .156 + .009 * i, .128 + .009 * i)],
                          SILVER if i < 2 else STEEL, 34, power=.9,
                          warp=lambda p, a: p - Z * (.052 * max(0., -sin(a)) ** 4))
        plate.rim(rows[1], .0046, GOLD)
    for s in (-1, 1):
        plate.sweep([(.006 * s, -.163, .833), (.058 * s, -.16, .86),
                     (.115 * s, -.144, .868), (.16 * s, -.105, .881)],
                    [(.003, .003), (.012, .004), (.011, .004), (.001, .001)], GOLD, 7, 3, Z)
    cape = Part("Aegis - split sea mantle", "Bag")
    wool, edge, trim, wrap, shadow, accent, _ = palette("Courier")
    for s in (-1, 1):
        rows = []
        for i in range(18):
            u = i / 17
            row = []
            for j in range(24):
                a = j * tau / 24
                v = .5 + .5 * cos(a)
                x = s * (.001 + .034 * u + (.157 + .094 * u) * v)
                y = .173 + .072 * u + .073 * u * u - .054 * v * v
                y += .021 * sin(3.5 * pi * v + 1.32 * u) * (u + .18)
                y += .009 * sin(a)
                z = .938 - u * (.52 + .112 * sin(pi * v)) - .037 * v
                row.append(V((x, y, z)))
            rows.append(row[::-1] if s > 0 else row)
        cape.skin(rows, lambda i, j: accent if j == 15 else trim if j == 16 else wool)
        for j in (0, 12):
            cape.sweep([row[j] for row in rows], .0044, GOLD, 6, 1)
        cape.rim(rows[-1], .0038, GILT)
    compass(cape, (0, .212, .814), .079, GOLD, AQUA, 1, 8)
    cape.disk((0, .19, .814), Y, .062, .037, WALNUT, 14)


def quiver():
    strap()
    q = Part("Kestrel - beech quiver", "Bag")
    p = V((.108, .213, .529))
    d = V((-.56, .102, .82)).normalized()
    tangent = Y.cross(d).normalized()
    rows = q.sweep([p + d * x for x in (0, .02, .07, .226, .432, .495, .507)],
                   [.047, .062, .066, .071, .08, .088, .089], SHOE, 18, 2, Y)
    for j in (1, 5, 9, 12):
        q.rim(rows[j], .0056, GOLD, 6)
    for i in range(0, 18, 3):
        q.sweep([row[i] for row in rows], .0036, PIPING, 5, 1)
    q.disk(p + d * .511, d, .079, .009, WALNUT, 14)
    wool, edge, trim, wrap, shadow, accent, _ = palette("Courier")
    for j in range(5):
        a = j * tau / 5
        start = p + d * .492 + .049 * (cos(a) * tangent + sin(a) * Y)
        end = start + d * (.206 + .032 * sin(j * 4.76)) + .023 * (cos(a) * tangent + sin(a) * Y)
        q.sweep([start, end], .0076, "Wood_Ash_E3B875", 7, 1, Y)
        for direction in (Y, tangent, -tangent):
            q.sweep([end - d * .124, end - d * .089 + direction * .013,
                     end - d * .044 + direction * .017, end - d * .028 + direction * .023],
                    [(.003, .002), (.012, .003), (.014, .003), (.004, .002)],
                    IVORY if j % 2 else wrap, 6, 2, direction)
        for t in (.013, .114):
            q.disk(end - t * d, d, .009, .018, shadow, 6)
    compass(q, (-.077, .32, .814), .041, GOLD, EMBER, 1, 6)


def book():
    strap()
    atlas = Part("Solstice - brass bound chart book", "Bag")
    center = V((0, .207, .731))
    atlas.oval(center, (.149, .056, .17), IVORY, 16, 9, power=.32)
    for k in range(2):
        p = center + Y * (.11 * k - .055)
        atlas.oval(p, (.16, .01, .184), INK, 16, 9, power=.33)
        atlas.rim(ellipse(p + Y * .009, (.147, .17), 28, X, Z, .36), .004, GILT)
        for s in (-1, 1):
            for t in (-1, 1):
                atlas.oval(p + X * (s * .133) + Z * (t * .158),
                           (.026, .014, .026), GOLD, 9, 5, power=.61)
    atlas.oval(center + X * .148, (.026, .061, .18), WALNUT, 14, 9, power=.48)
    for j in range(5):
        atlas.oval(center + X * .149 + Z * ((j - 2) * .067), (.029, .064, .009), GILT, 10, 5)
    c = center + Y * .072
    for r in (.086, .111):
        atlas.rim(ellipse(c, (r, r), 32, X, Z), .004, GOLD)
    for j in range(16):
        a = j * tau / 16
        point = X * cos(a) + Z * sin(a)
        atlas.sweep([c + point * .108, c + point * (.129 if j % 2 == 0 else .119)],
                    .0021, LIGHT, 5, 1)
    compass(atlas, c, .086, GOLD, AQUA, 1, 8)
    atlas.sweep([(-.081, .216, .625), (-.079, .214, .546),
                 (-.084, .228, .47), (-.106, .249, .485)],
                [(.019, .004)] * 4, palette("Courier")[3], 8, 3, X)


def net():
    strap()
    pannier = Part("Reef - pearl basket", "Bag")
    wool, edge, trim, wrap, shadow, accent, _ = palette("Courier")
    rows = pannier.loft([(.586, .095, .049, 0, .216), (.597, .143, .065, 0, .217),
                         (.677, .154, .08, 0, .222), (.759, .146, .073, 0, .222),
                         (.79, .121, .069, 0, .212), (.822, .142, .079, 0, .215)],
                        wool, 24, 3)
    for j in range(1, 16, 2):
        pannier.rim(rows[j], .0041, TAN)
    for i in range(0, 24, 2):
        for sign in (-1, 1):
            pannier.sweep([row[(i + sign * (j // 3)) % 24] for j, row in enumerate(rows)],
                          .0043, PIPING, 5, 2)
    pannier.rim(rows[-1], .009, GOLD, 7)
    for j in range(12):
        x = .099 * sin(j * 2.4)
        p = V((x, .222 + .04 * cos(j * 3.25), .834))
        end = p + Z * (.041 + .07 * sin(j * 15.3) ** 2) + X * (.085 * sin(j))
        pannier.sweep([p, .5 * (p + end) + .029 * Y, end],
                      [.014, .011, .003], wrap if j % 3 else accent, 7, 3)
        pannier.oval(end, (.014, .014, .014), PEARL, 7, 4)
    compass(pannier, (0, .307, .696), .052, LIGHT, AQUA, 1, 6)


def tools():
    strap()
    pack = Part("Rivet - canvas tool roll", "Bag")
    wool, edge, trim, wrap, shadow, accent, _ = palette("Courier")
    pack.oval((0, .202, .758), (.168, .052, .143), SHOE, 20, 12, power=.41)
    for j in range(5):
        x = (j - 2) * .066
        pos = V((x, .247, .792))
        end = pos + V((.018 * (j - 2), .02, .17 + .056 * cos(j * 3.48)))
        pack.sweep([pos, end], .016, "Wood_Handle_C48C56", 10, 1)
        pack.disk(end - Z * .051, Z, .019, .023, GILT, 8)
        if j == 0:
            pack.oval(end, (.093, .034, .038), STEEL, 14, 8, (0, .17, 0), power=.45)
            pack.oval(end - X * .087 + Z * .014, (.012, .033, .037), SILVER, 10, 6, (0, .17, 0), power=.55)
        elif j == 2:
            pack.rim(ellipse(end, (.036, .041), 14, X, Z), .01, SILVER, 7)
        else:
            pack.sweep([end - Z * .045, end, end + Z * .021],
                       [(.009, .009), (.019, .008), (.021, .003)], SILVER, 8, 2)
        pack.oval((x, .259, .742), (.034, .031, .089), wool if j % 2 else TAN, 12, 7, power=.5)
        button(pack, (x, .29, .796), Y, .01)
    pack.oval((0, .254, .617), (.186, .06, .061), wrap, 20, 9, power=.87)
    for s in (-1, 1):
        pack.rim(ellipse((s * .108, .254, .617), (.061, .065), 18, Y, Z), .014, WALNUT, 7)
        buckle(pack, (s * .108, .328, .617), .018, .024)
    compass(pack, (0, .301, .746), .046, GOLD, EMBER, 1, 8)


PACKS = {"Aegis": shield, "Kestrel": quiver, "Solstice": book, "Reef": net, "Rivet": tools}
