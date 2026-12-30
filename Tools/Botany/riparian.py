"""Silver birches and weeping willows. Large branch and leaf details use separate seeds."""
from math import cos, pi, sin, tau
from random import Random
from mathutils import Vector

from flora_mesh import GOLDEN, UP, X, Y, Plant, curve, frame, interp, jitter, radial, shades, unit
from orchard import roots, wood_grain

SILVER = shades("Bark", "e5dcd0 d9d4cd fff1d6 efe3ce cbc4b6 f5f3ed")
SILVER_MARK = shades("Bark", "71574e 53443e 453732 836b60 3c342f 8f7666")
BIRCH_LEAF = shades("Leaf", "57903c 719c44 75a533 89ac32 91bb3a 9eb73b a5bf4a b6cb54 c9d854 d6dd62")
WILLOW_WOOD = shades("Bark", "66513d 594839 795e45 46372e 6f5340")
WILLOW_STEM = shades("Stem", "8c8937 9a903e a89a45 b0a861")
WILLOW_TINT = shades("Leaf", "4c7841 638d43 789d48 849d41 95ad41 a5b650 b3c64d c8cc5b e4d66a")


def birch_marks(tree, trunk, radii, density=110, scale=1.0):
    """Paper birch lenticels that follow the changing direction of the bole."""
    rng = Random(tree.seed + density)
    for _ in range(density):
        t = rng.uniform(.072, .97)
        point = interp(trunk, t)
        normal = unit(interp(trunk, t + .009) - interp(trunk, t - .009))
        x, y = frame(normal)
        angle = tau * rng.random()
        radius = interp(radii, t) * rng.uniform(1.004, 1.026)
        length = rng.uniform(.25, 1.6)
        h = max(.002, radius * rng.uniform(.018, .135))
        if t < .23 and rng.random() < .74:
            h *= 2.7
        tilt = rng.uniform(-.063, .083)
        pts, quads = [], []
        for j in range(6):
            k = j / 5.
            a = angle + length * k
            here = point + (x * cos(a) + y * sin(a)) * radius
            z = normal * (k * radius * tilt + h * rng.uniform(-.22, .22))
            thickness = h * (.18 + sin(pi * k) * .82) * rng.uniform(.58, 1.45) * scale
            pts.extend((here + z - normal * thickness, here + z + normal * thickness))
            if j:
                quads.append((j * 2 - 2, j * 2, j * 2 + 1, j * 2 - 1))
        tree.detail.add(pts, quads, rng.choice(SILVER_MARK if t<.4 or rng.random() < .67 else SILVER[:3]))


def birch_frond(tree, anchor, tangent, length, section, sun, shape):
    rng = Random(tree.seed * 111 + section)
    turn = unit(tangent.cross(UP))
    delta = tangent * length
    end = anchor + delta + UP * length * rng.uniform(-.77, .02)
    bend = anchor.lerp(end, .52) + UP * length * .26 + turn * length * rng.uniform(-.17, .17)
    if tree.far:
        for j in range(6):
            aim = unit(jitter(rng) + tangent * .28)
            pos = anchor.lerp(end, rng.uniform(.09, 1.0))
            color = BIRCH_LEAF[min(9, max(0, sun + rng.randint(-2, 2)))]
            tree.green.leaf(pos, pos + aim * .363, unit(aim.cross(UP)) * .154, color, .075, 0., 0)
        return
    nodes = [anchor, bend, end]
    if not tree.mid:
        tree.wood.tube(nodes, [.008, .004, .00087], rng.choice(SILVER_MARK), 3)
    count = rng.randint(8, 11) if tree.mid else rng.randint(11, 15)
    for j in range(count):
        t = (j + .4) / count
        base = interp(nodes, t)
        side = turn * ((1 if j % 2 else -1) * rng.uniform(.44, 1.13))
        v = unit(tangent * .57 + side + UP * (.26 - t * .76) + jitter(rng, .37))
        wing = unit(v.cross(UP + jitter(rng, .82)))
        size = (1.11 - t * .39) * rng.uniform(.143, .254) * shape * (1.24 if tree.mid else 1.)
        tip = base + v * size
        tint = min(9, max(0, sun + rng.randint(-2, 2) + int(.5 + t)))
        tree.green.leaf(base, tip, wing * rng.uniform(.31, .45) * size, BIRCH_LEAF[tint], size * .23,
                        -size * .102, 0 if tree.mid else 2 if j % 3 == 0 else 1)
    if not tree.mid and section % 8 == 0:
        for j in range(2):
            v = unit(-UP + jitter(rng, .35))
            root = interp(nodes, .45 + j * .11)
            tree.detail.tube([root, root + v * .093, root + v * .14],
                             [.004, .012, .004], 'Fruit_d99935', 5)


def birch(variation=0, lod=0):
    tree = Plant(223 + variation * 61, lod)
    far = tree.far
    rng = tree.rng
    h = 6.98 if not variation else 6.48
    nodes = [
        (0, 0, -.113), (0, 0, .04), (.03, .024, .51), (.112, .05, 1.36), (-.033, -.12, 2.15),
        (-.12, .07, 3.1), (-.23, .145, 4.36), (-.08, .13, 5.29),
        (.016, .18, 6.24), (.38, .13, 7.06)]
    controls = [Vector((x, y, z * h / 7.06)) for x, y, z in nodes]
    if variation:
        for i, p in enumerate(controls):
            p.x -= p.z * .13 + .091 * sin(i * 1.5)
            p.y += p.z * .041
    trunk = curve(controls, 1 if far else 4)
    radii = [.214, .2, .155, .137, .132, .103, .084, .054, .031, .009]
    n = 7 if far else 15
    tree.wood.tube(trunk, radii, SILVER[0], n, .042, .38, wood_grain(tree.stream, SILVER, n))
    roots(tree, .152, SILVER_MARK, controls[2] - UP * .06, 9)
    if not far:
        birch_marks(tree, trunk, radii, 42 if tree.mid else 262, 1.67 if tree.mid else 1.)
    leaders = [(controls, 18, 1.0)]
    if variation:
        side_stem = [Vector(p) for p in [
            (0, 0, -.09), (.25, .03, .68), (.38, .08, 1.42), (.79, .16, 2.55),
            (.87, .24, 3.31), (1.12, .03, 4.76), (1.74, -.05, 5.68)]]
        leaders.append((side_stem, 9, .72))
        path = curve(side_stem, 1 if far else 4)
        radii2 = [.112, .091, .086, .083, .071, .033, .006]
        tree.wood.tube(path, radii2, SILVER[2], 6 if far else 12, .047, .25)
        if not far:
            birch_marks(tree, path, radii2, 25 if tree.mid else 117, 1.67 if tree.mid else 1.)
    index = 0
    for stem, count, factor in leaders:
        for j in range(count):
            t = (j + .72) / count
            base = interp(stem, .447 + .546 * t)
            angle = j * GOLDEN + rng.uniform(-.38, .38) + variation * 1.6
            aim = radial(angle)
            side = UP.cross(aim)
            width = (.74 + sin(t * pi) * .33 + (.55 - t) * .61) * rng.uniform(1.23, 1.87) * factor
            tip = base + aim * width + UP * rng.uniform(.108, .73)
            bend = base.lerp(tip, .48) + UP * (.54 + rng.random() * .28)
            swing = side * rng.uniform(-.19, .23)
            branch = [base, base.lerp(bend, .32) + swing * .65, bend + swing,
                      tip.lerp(bend, .28) + UP * .13, tip]
            radius = .026 + .026 * (1 - t)
            tree.wood.tube(curve(branch, 1 if lod else 2), [radius, radius * .9, .026, .017, .006],
                           SILVER[4] if t < .48 else SILVER_MARK[5], 4 if lod else 7, .056, .12)
            if not lod:
                birch_marks(tree, branch, [radius, radius * .9, .026, .017, .006], 16, .97)
            for k in range(5):
                q = .26 + k * .18
                root = interp(branch, q)
                lateral = side * ((-1 if k % 2 == 0 else 1) * rng.uniform(.4, .78))
                end = root + lateral * factor + aim * rng.uniform(.17, .47) + UP * rng.uniform(-.36, .24)
                arc = [root, root.lerp(end, .5) + UP * rng.uniform(.11, .24), end]
                if not far or k % 2 == 0:
                    tree.wood.tube(arc, [.021, .014, .004], SILVER_MARK[2], 3 if lod else 5)
                for l in range(4):
                    anchor = interp(arc, .17 + l * .26)
                    tangent = unit(aim * .64 + lateral * .72 + side * (.64 if l % 2 else -.63) + UP * rng.uniform(-.7, .16))
                    length = rng.uniform(.46, .89) * factor
                    brightness = int(2 + 3 * t + q * 1.11) + rng.randint(-1, 1)
                    if not far or l != 0:
                        birch_frond(tree, anchor, tangent, length, index, brightness, .99)
                    index += 1
    return tree


def willow_drop(tree, start, angle, length, sprig_id, bright):
    rng = Random(sprig_id * 557 + tree.seed)
    dr = radial(angle)
    side = dr.cross(UP)
    end = start + dr * rng.uniform(.18, .69) + side * rng.uniform(-.31, .31) - UP * length
    end.x += length * .056
    points = [start, start.lerp(end, .21) + dr * .19 + side * .056,
              start.lerp(end, .61) + dr * .16 + side * .122, end - side * .08]
    bright = min(5, max(1, bright))
    if tree.far:
        tree.green.blade(points, side * .025, WILLOW_TINT[bright])
        spin = rng.random() * tau
        count = 10
        for j in range(count):
            p = interp(points, j / count)
            d = radial(j * GOLDEN + spin)
            tip = p + d * rng.uniform(.133, .296) - UP * rng.uniform(.27, .6)
            color = WILLOW_TINT[bright + rng.randint(0, 2)]
            tree.green.leaf(p, tip, d.cross(UP) * rng.uniform(.087, .147), color, .064, .0, 0)
        return
    nodes = curve(points, 2)
    tree.green.blade(nodes, (X if sprig_id % 2 else Y) * .011, rng.choice(WILLOW_STEM))
    tree.green.blade(nodes, (Y if sprig_id % 2 else X) * .009, rng.choice(WILLOW_STEM))
    n = max(9, int((6.6 if tree.mid else 12.6) * length))
    spin = rng.random() * tau
    for i in range(n):
        t = (i + .25) / n
        p = interp(nodes, t)
        theta = i * GOLDEN + spin
        aim = radial(theta)
        vitality = .65 + (.4 - t * .38)
        magnitude = rng.uniform(.24, .415) * vitality * (1.23 if tree.mid else 1.)
        v = aim * rng.uniform(.33, .65) - UP * .92
        tip = p + v * magnitude
        wing = unit(v.cross(aim + jitter(rng, .44)))
        shade = max(0, min(len(WILLOW_TINT) - 1, bright + rng.randint(-1, 2) + int(t * 1.52)))
        tree.green.leaf(p, tip, wing * magnitude * .127, WILLOW_TINT[shade], magnitude * .114, -magnitude * .052, 0 if tree.mid else 1)


def willow(variation=0, lod=0):
    tree = Plant(8133, lod)
    far = tree.far
    rng = tree.rng
    path = [Vector(p) for p in [
        (0, 0, -.14), (0, 0, .05), (-.15, .04, .58), (-.26, .13, 1.03), (-.11, .28, 1.68),
        (.16, .31, 2.17), (.4, .19, 2.63), (.47, .05, 3.11), (.98, .07, 3.86), (1.28, .02, 4.68)]]
    radii = [.37, .39, .34, .289, .25, .213, .189, .149, .111, .047]
    n = 7 if far else 24
    tree.wood.tube(curve(path, 1 if far else 4), radii, WILLOW_WOOD[0], n, .21, .61,
                   wood_grain(tree.stream, WILLOW_WOOD, n))
    roots(tree, .344, WILLOW_WOOD, path[2], 10)
    index = 0
    for i in range(12):
        u = i / 12
        angle = GOLDEN * i + .6 + rng.uniform(-.27, .27)
        direction = radial(angle)
        wing = UP.cross(direction)
        base = interp(path, .46 + .41 * u)
        span = rng.uniform(1.9, 2.8) * (1 - u * .43)
        cap = base + direction * span + UP * rng.uniform(1.18, 2.22)
        arc = [base, base.lerp(cap, .31) - wing * .29 + UP * .36,
               base.lerp(cap, .68) + wing * .08 + UP * .62, cap + UP * .26]
        root_r = .154 - u * .076
        tree.wood.tube(curve(arc, 1 if far else 3), [root_r, root_r * .83, .052, .017],
                       WILLOW_WOOD[1], 4 if far else 10, .156, -.32)
        for j in range(5):
            t = .3 + j * .17
            at = interp(arc, t)
            drift = (-1 if j % 2 else 1) * rng.uniform(.35, .94)
            top = at + wing * drift + direction * rng.uniform(.27, .62) + UP * rng.uniform(.08, .53)
            end = top + direction * .165 + wing * drift * .26 - UP * .15
            twig = [at, at.lerp(top, .53) + UP * .17, top, end]
            tree.wood.tube(curve(twig, 1 if far else 2), [.044, .023, .016, .008], WILLOW_WOOD[1], 3 if lod else 5)
            for k in range(5):
                r = .175 + k * .197
                p = interp(twig, r) + jitter(rng, .043)
                length = min(p.z - .46, rng.uniform(1.7, 3.75) * (.73 + t * .33))
                bearing = angle + rng.uniform(-1.6, 1.6)
                bright = int(1.22 + 2 * u + 2.15 * t + rng.uniform(-.82, .82))
                if not far or k in (0, 1, 2, 4):
                    willow_drop(tree, p, bearing, length, index, bright)
                index += 1
            if not lod:
                for _ in range(16):
                    r = tree.stream.uniform(.05, .99)
                    p = interp(twig, r)
                    aim = radial(tree.stream.uniform(0., tau))
                    tip = p + aim * tree.stream.uniform(.14, .37) + UP * tree.stream.uniform(-.11, .30)
                    tree.green.leaf(p, tip, aim.cross(UP) * .052, WILLOW_TINT[tree.stream.randint(2, 7)], .046, -.012)
    return tree
