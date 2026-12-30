"""Field flowers with bent stalks, layered petals and painted radial inflorescences."""
from math import cos, pi, sin, sqrt, tau
from random import Random

from flora_mesh import GOLDEN, UP, X, Y, Plant, curve, frame, interp, jitter, radial, shades, unit

LEAF = shades("Leaf", "4e773b 578341 649143 6b9643 7ca346 8daa36 9db855 adc756")
LANCE = shades("Leaf", "35714a 468059 56905a 76994e 529551 729c55 7dae5d")
STEM = shades("Stem", "507140 598445 739943")
DAISY = shades("Flower", "fff4db fffef5 e4e4f9 f9f6eb fff9ef ffffff")
YELLOW = shades("Flower", "f5a819 ffce36 ffc530 fdd94a fbc039 ffe588")
POPPY = shades("Flower", "ac2537 c3303b d93b3a ec4b41 ef444e fc6656")
CORN = shades("Flower", "5064be 7682d4 94a9e5 adcdf5 a6beeb")
LUPINE = shades("Flower", "6958a4 7053b1 8a68c9 9b7bdb b594e9 c1a3f1 d3b7ed ddc9f7 f4e6ff")
HYDRANGEA = shades("Flower", "606abb 6a78be 839ce5 96afe3 aecef4 d7e5ff c4c4ed 93adda")
HYDRANGEA_ROSE = shades("Flower", "a94574 c16291 d87e9a f397af fca7bb f9c2ce ffc4cd ed95be")


def stalk(tree, root, tip, bend, radius, color):
    mid = root.lerp(tip, .52) + bend
    nodes = [root, mid, tip]
    if tree.far:
        tree.wood.blade(nodes, X * radius * 1.9, color)
    elif tree.mid:
        tree.wood.blade(nodes, X * radius * 1.45, color)
        tree.wood.blade(nodes, Y * radius * 1.45, color)
    else:
        tree.wood.tube(curve(nodes, 2), [radius, radius * .82, radius * .57], color, 5)
    return nodes


def blades(tree, root, rng, span, n, palette=LEAF):
    angle = tau * rng.random()
    for j in range(n):
        x = radial(angle + j * GOLDEN + rng.uniform(-.31, .31))
        side = x.cross(UP)
        tip = root + span * (x * rng.uniform(.23, 1.05) + UP * rng.uniform(.21, 1.33))
        w = span * rng.uniform(.06, .186)
        bend = span * rng.uniform(.09, .39)
        color = rng.choice(palette)
        if tree.far and j % 3:
            continue
        if tree.mid and j % 2:
            continue
        tree.green.leaf(root, tip, side * w, color, bend, w * .36, 1 if not tree.lod else 0)


def petal(mesh, p, mid, tip, side, lift, color, detail):
    if detail == 2:
        mesh.tri(p, mid - side, tip + side * .62, color)
    elif detail == 1:
        mesh.quad(p, mid - side, tip, mid + side, color)
    else:
        mesh.add([p, mid - side * .86, tip - side * .59, tip + lift, tip + side * .59, mid + side * .86, mid + lift * .36],
                 [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)], color)


def heart(tree, p, normal, r, tint, detail=0):
    if detail==2:
        return
    x, y = frame(normal)
    n = 9 if not detail else 6
    u = p + normal * r * .26
    circle = [p + r * (x * cos(i * tau / n) + y * sin(i * tau / n)) for i in range(n)]
    tree.flowers.add(circle+[u], [(i,(i+1)%n,n) for i in range(n)], tint)
    if not detail:
        for j in range(11):
            d = r * (.25 + .57 * (j / 11))
            o = p + (x * cos(j * GOLDEN) + y * sin(j * GOLDEN)) * d + normal * r * .165
            tree.detail.tri(o - x * r * .11, o + x * r * .12, o + normal * r * .225 + y * r * .24, 'Flower_ffda75')


def disk_flower(tree, p, normal, r, rng, palette, double=False):
    x, y = frame(normal)
    spin = tau * rng.random()
    n = rng.randint(11, 15) if palette is DAISY else rng.randint(6, 9)
    if double and not tree.lod:
        n += 6
    if tree.far:
        n = 7
    for k in range(n):
        a = spin + k * tau / n + rng.uniform(-.052, .052)
        d = (x * cos(a) + y * sin(a)) * r * rng.uniform(.86, 1.12)
        side = normal.cross(d) * (pi / n * rng.uniform(.85, 1.17))
        tip = p + d + normal * r * rng.uniform(-.21, .17)
        mid = p + d * .68 + normal * r * .078
        petal(tree.flowers, p, mid, tip, side, normal * .067 * r, rng.choice(palette), tree.lod)
    heart(tree, p + normal * r * .103, normal, r * .316, 'Flower_b7681d' if palette is YELLOW else 'Flower_ffb621', tree.lod)
    if not tree.lod:
        for j in range(6):
            angle = j * tau / 6
            v = x * cos(angle) + y * sin(angle)
            base = p - normal * r * .186
            tree.green.leaf(base, p + v * r * .54 - normal * r * .103, normal.cross(v) * .098 * r,
                            rng.choice(LEAF[:3]), .002, .001, 0)


def poppy(tree, p, normal, r, rng):
    x,y = frame(normal)
    for i in range(5):
        a = tau * i / 5
        d = x * cos(a) + y * sin(a)
        side = normal.cross(d) * r * .64
        tip = p + d * r + normal * rng.uniform(.31, .65) * r
        mid = p + d * r * .62 + normal * r * .12
        color = rng.choice(POPPY[2:])
        petal(tree.flowers, p, mid, tip, side, normal * r * .147, color, tree.lod)
        if not tree.lod:
            tree.flowers.tri(p + normal * .002, mid.lerp(p, .54) - .21 * side, mid.lerp(p, .54) + .21 * side, 'Flower_652439')
    heart(tree, p + normal * r * .139, normal, r * .29, 'Flower_3b1a2e', tree.lod)


def daisy_stand(tree, main_count, diameter, mix):
    rng = tree.rng
    for j in range(main_count):
        angle = GOLDEN * j + rng.uniform(-.26, .26)
        v = radial(angle)
        spread = sqrt((j + 1) / main_count)
        root = v * diameter * .32 * spread - UP * .033
        q = root + (v * rng.uniform(.045, .154) + radial(tau * rng.random()) * rng.uniform(.0, .094)) * diameter
        height = diameter * (rng.uniform(.321, .54) + (.55 - spread) * .221)
        if mix:
            height += diameter * .114
        tip = q + UP * height
        normal = unit(UP + jitter(rng, .43) + v * rng.uniform(.23, .94))
        bow = radial(rng.random()*tau) * height * rng.uniform(.078, .198)
        radius = rng.uniform(.049, .081) * diameter
        stem = stalk(tree, root, tip, bow, .0063, rng.choice(STEM))
        detail = Random(tree.seed * 31 + j)
        blades(tree, root, detail, diameter * .155, 6)
        for i in range(3):
            leaf_axis = radial(angle + GOLDEN * i)
            base = interp(stem, .18 + i * .19)
            end = base + UP * .061 + leaf_axis * diameter * .083
            tree.green.leaf(base, end, UP.cross(leaf_axis) * diameter * .022, detail.choice(LEAF), .034, -.008, 0 if tree.lod else 1)
        if mix and j % 5 in (1, 3):
            poppy(tree, tip, normal, radius, detail)
        else:
            palette = [DAISY, YELLOW, CORN, YELLOW][j % 4] if mix else DAISY
            disk_flower(tree, tip, normal, radius, detail, palette, not mix)
        if j % 4 == 0 and not tree.lod:
            anchor = interp(stem, .62)
            p = anchor + v * .068 + UP * height * .23
            tree.wood.tube([anchor, p], [.005, .0035], STEM[2], 4)
            tree.flowers.bud(p, (.016, .016, .022), detail.choice(DAISY), unit(p - anchor), 7, 3)
    return tree


def daisies(variation, lod):
    return daisy_stand(Plant(116, lod), 19, 1.07, False)


def meadow(variation, lod):
    return daisy_stand(Plant(65, lod), 24, 1.21, True)


def lupine(variation, lod):
    tree = Plant(154, lod)
    rng = tree.rng
    for j in range(7):
        angle = j * GOLDEN + rng.uniform(-.36, .36)
        dr = radial(angle)
        outer = j > 3
        root = dr * rng.uniform(.045, .192) - UP * .037
        end = root + dr * rng.uniform(.11, .323) + UP * (rng.uniform(.62, .89) if outer else rng.uniform(.88, 1.21))
        stem = stalk(tree, root, end, dr * .056, .01, rng.choice(STEM))
        detail = Random(913 + j)
        tiers = (10, 8, 6)[lod]
        for k in range(tiers):
            t = .635 + .352 * (k + .5) / tiers
            start = interp(stem, t)
            count = (5, 4, 3)[lod]
            for i in range(count):
                a = k * .47 + (i + .093) * tau / count
                d = radial(a)
                r = (.065 + .026 * lod) * (1.3 - .77 * k / tiers)
                color = max(0,min(7, int(6.65 * k / tiers) + detail.randint(-1, 2)))
                side = UP.cross(d) * r * .47
                tip = start + (d * .92 + UP * .55) * r
                mid = start + (d * .68 + UP * .072) * r
                petal(tree.flowers, start, mid, tip, side, UP * .116 * r, LUPINE[color], lod)
                if not tree.far:
                    tree.flowers.quad(start, mid - side * .74 + UP * .009, tip + UP * .21 * r, mid + side * .74 + UP * .009,
                                      LUPINE[min(8, color + 2)])
                if not lod:
                    center = tip + d * .038 * r
                    tree.flowers.bud(center, (.0044, .006, .005), 'Flower_ffebbf', d, 4, 2)
        for k in range(4):
            v = radial(k * GOLDEN + angle)
            p = interp(stem, .129 + k * .121)
            center = p + v * detail.uniform(.097, .2) + UP * detail.uniform(.018, .098)
            if not lod:
                tree.wood.tube([p, center], [.004, .0017], STEM[1], 4)
            for i in range(4 if tree.far else 8):
                d = radial(i * tau / (4 if tree.far else 8))
                tip = center + UP * detail.uniform(.0, .11) + d * detail.uniform(.074, .17)
                tree.green.leaf(center, tip, UP.cross(d) * .028, detail.choice(LANCE), .021, -.008, 0 if lod else 2)
        blades(tree, root, detail, .162, 6, LANCE)
    return tree


def hydrangea(variation, lod):
    tree = Plant(627 + variation, lod)
    rng = tree.rng
    palette = HYDRANGEA_ROSE if variation else HYDRANGEA
    for j in range(7):
        a = GOLDEN * j + .44
        dr = radial(a)
        root = dr * .159 - UP * .068
        end = dr * rng.uniform(.289, .436) + UP * rng.uniform(.398, .77)
        if j==0:
            end = UP * .806 + dr * .054
        stem = stalk(tree, root, end, -dr * .053, .018, rng.choice(STEM))
        foliage = Random(tree.seed * 51 + j)
        for k in range(8):
            t = .16 + k * .102
            base = interp(stem, t)
            outward = radial(a + k * GOLDEN + foliage.uniform(-.183,.183)) + dr * .45
            tip = base + unit(outward) * foliage.uniform(.177, .29) + UP * (.06 + foliage.uniform(-.154, .148))
            width = unit(UP.cross(outward)) * foliage.uniform(.081, .14)
            tint = foliage.choice(LANCE)
            tree.green.leaf(base, tip, width, tint, .076, -.026, 2 - lod)
            if not lod:
                mid = base.lerp(tip, .52) + UP * .055
                tree.detail.blade([base, mid, tip], width * .038, 'Leaf_99bd68')
        bush_radius = rng.uniform(.174, .223)
        normal = unit(UP + dr * .38)
        x,y = frame(normal)
        n = (34, 19, 10)[lod]
        for i in range(n):
            z = .98 - (i+.5) / n * 1.33
            a = i * GOLDEN
            v = unit(normal * z + (x * cos(a) + y * sin(a)) * sqrt(1 - z * z))
            center = end + v * bush_radius * foliage.uniform(.76, 1.07)
            heart_pos = center + v * .01
            side1, side2 = frame(v)
            spin = foliage.uniform(0, tau)
            scale = bush_radius * (.342 + .17 * lod) * foliage.uniform(.81,1.14)
            tint = max(0, min(6, foliage.randint(1, 6) + int(z - .7)))
            for k in range(4):
                angle = spin + k * .5 * pi
                d = side1 * cos(angle) + side2 * sin(angle)
                tip = center + d * scale + v * scale * .28
                mid = center + d * scale * .68
                color = palette[min(7,tint + k % 2)]
                petal(tree.flowers, center, mid, tip, v.cross(d) * scale * .58, v * .058 * scale, color, lod)
            if not lod:
                heart(tree, heart_pos, v, .009, 'Flower_ffde9f', 1)
    return tree


def bush(variation, lod):
    tree = Plant(168, lod)
    rng = tree.rng
    for j in range(15):
        dr = radial(j * GOLDEN)
        root = dr * rng.uniform(.061, .152) - UP * .04
        radius = rng.uniform(.212, .476)
        tip = dr * radius + UP * (.903 - radius) * rng.uniform(.67, 1.11)
        trunk = stalk(tree, root, tip, dr * -.044, .012, 'Bark_6b5337')
        branch = Random(913 + j)
        for k in range(6):
            p = interp(trunk, .22 + k * .15)
            side = radial(k * GOLDEN)
            end = p + side * branch.uniform(.061, .19) + UP * branch.uniform(.048, .21)
            if not lod:
                tree.wood.tube([p, end], [.007, .0027], STEM[0], 4)
            count = (10, 8, 5)[lod]
            for i in range(count):
                aim = radial(i * GOLDEN + j)
                b = p.lerp(end, (i + .53) / count)
                goal = b + (aim + UP * branch.uniform(-.6, .74)) * branch.uniform(.082, .17) * (1 + lod * .19)
                half = unit(aim.cross(UP)) * branch.uniform(.026, .051) * (1.0 + lod * .27)
                color = LEAF[branch.randint(0, 3) + int(3.7 * min(end.z, 1))]
                tree.green.leaf(b, goal, half, color, .037, -.014, 0 if lod else 1)
            if not tree.far and k % 3==0:
                for i in range(2 if tree.mid else 3):
                    offset = radial(i * GOLDEN) * .024
                    tree.flowers.bud(end + offset, (.026,.026,.032), 'Fruit_cf4034', UP, 4 if tree.mid else 7, 2 if tree.mid else 4)
    return tree


def grass(variation, lod):
    tree = Plant(829 + variation, lod)
    rng = tree.rng
    tints = shades("Grass", "5b8133 7d9e39 8aa944 94b339 9cc14d a9c851 b0c85d bfd469")
    for i in range((21, 13, 7)[lod]):
        dr = radial(i * GOLDEN + rng.uniform(-.32, .31))
        foot = dr * rng.uniform(.02, .117) - UP * .043
        high = rng.uniform(.149, .398)
        tip = foot + dr * rng.uniform(.027, .142) + UP * high
        middle = foot.lerp(tip, .5) - dr * .029 + UP * .029
        width = dr.cross(UP) * rng.uniform(.009, .023) * (1 + lod * .31)
        tone = tints[rng.randint(0, 6)]
        if tree.far:
            tree.green.tri(foot - width, foot + width, tip, tone)
        else:
            points = [foot, middle, tip]
            tree.green.blade(curve(points, 2) if not lod else points, width, tone)
    return tree
