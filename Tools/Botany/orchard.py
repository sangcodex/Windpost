"""Hand-routed cherry scaffold, crown fans, and lightly irregular flowering spurs."""
from math import cos, sin, sqrt, tau
from random import Random

from flora_mesh import GOLDEN, ORIGIN, UP, Plant, Vector, curve, frame, interp, jitter, radial, shades, unit

CHERRY_BARK = shades("Bark", "573934 4c302d 674237 765140 422c29")
CHERRY_LEAF = shades("Leaf", "694431 745530 91a138 829432 a3ad47 57713c")
CHERRY_TIP = shades("Petal", "ec7a96 e993a9 f19eb0 f7a7ba ffb1bd fec9cc ffd1d7 ffdcda")
CHERRY_DEEP = shades("Petal", "c36986 df8198 f196a2 e9879f ffa5b4 f899ad fda9b2 e991ad")
PEACH_TIP = shades("Petal", "dc667f ec8d96 f4a4a3 f7acaa f8bfb8 fbc7b6 ffd6c7 ffe4cf")
MOSS = shades("Moss", "839243 7c803d 687036 545f2f 999845")


def wood_grain(rng, shadeset, n):
    return [rng.choice(shadeset) if rng.random() < .43 else None for _ in range(n)]


def roots(tree, radius, bark, bend=ORIGIN, count=9):
    rng = Random(tree.seed + 243)
    n = 4 if tree.far else count
    for i in range(n):
        dr = radial(tau * i / n + rng.uniform(-.18, .18))
        side = UP.cross(dr) * rng.uniform(-.7, .7) * radius
        start = bend + UP * rng.uniform(-.046, .03) + dr * radius * .12
        medium = dr * radius * 1.3 + UP * .114 + side * .45
        end = dr * radius * rng.uniform(2.2, 4.4) - UP * radius * .46 + side
        r = radius * rng.uniform(.38, .58)
        tree.wood.tube(curve([start, medium, medium.lerp(end, .52) + dr * .035, end], 1 if tree.lod else 3),
                       [r * .4, r, r * .52, r * .17], rng.choice(bark[:3]), 4 if tree.lod else 9, .17, .34)
        if tree.lod:
            continue
        for _ in range(rng.randint(2, 7)):
            p = medium + dr * rng.uniform(-.09, .22) + side * rng.random() * .5
            p.z = rng.uniform(.017, .084)
            q = rng.uniform(.051, .095)
            tree.detail.bud(p, (q, q * 1.3, q * .76), rng.choice(MOSS), UP, 6, 3)


def scar(tree, p, direction, radius, color, inner, height, angle):
    """Crown callus after a snapped limb. Rings converge toward the heartwood."""
    tangent = UP.cross(radial(angle))
    for offset, scale, mat in ((0, 1., color), (.014, .73, inner), (.018, .42, color)):
        a = unit(direction + UP * .3)
        center = p + a * offset
        t = tangent * radius * scale
        h = unit(t.cross(a)) * height * scale
        row = [center + t * cos(i * tau / 12) + h * sin(i * tau / 12) for i in range(12)]
        tree.detail.add(row + [center + a * .022], [(i, (i + 1) % 12, 12) for i in range(12)], mat)


def cherry_trunk(tree, path, radii):
    rng = Random(tree.seed * 105)
    n = 8 if tree.lod else 26
    tree.wood.tube(curve(path, 2 if tree.lod else 4), radii, CHERRY_BARK[0], n, .19, .87,
                   wood_grain(rng, CHERRY_BARK[:4], n))
    roots(tree, radii[2], CHERRY_BARK, path[2], 8)
    if tree.lod:
        return
    for _ in range(170):
        at = rng.uniform(.16, .9)
        r = interp(radii, at)
        a = rng.random() * tau
        angle = radial(a)
        axis = UP.cross(angle)
        p = interp(path, at)
        p += angle * (r * rng.uniform(.89, 1.12))
        length = r * rng.uniform(.16, .56)
        h = rng.uniform(.004, .02)
        tree.detail.quad(p - axis * length, p + axis * length + UP * h * .54, p + axis * length * .86 + UP * h,
                         p - axis * length * .94 + UP * h * .78, rng.choice(['Bark_a88265', 'Bark_332426', 'Bark_98725b']))
    for at, a in ((.36, -1.9), (.55, -1.3), (.49, .88), (.74, 3.3)):
        d = radial(a)
        r = interp(radii, at)
        p = interp(path, at)
        root = p + d * r * .68
        tip = p + d * r * 1.37 + UP * r * .25
        tree.wood.tube([root, tip], [r * .48, r * .34], CHERRY_BARK[1], 12, .058)
        scar(tree, tip, d, .35 * r, CHERRY_BARK[1], 'Bark_b38763', .39 * r, a)


def rosette(mesh, p, normal, radius, rng, color, special=False, dark='Petal_c44566', gold='Petal_ffc553'):
    x, y = frame(normal)
    spin = rng.random() * tau
    for j in range(5):
        a = spin + j * tau / 5
        d = (x * cos(a) + y * sin(a)) * radius * rng.uniform(.90, 1.12)
        wing = normal.cross(d) * .41
        m = p + d * .63 + normal * radius * .125
        lip = p + d + normal * radius * rng.uniform(.13, .34)
        if special:
            mesh.add([p, m - wing, lip - wing * .46, lip - d * .112, lip + wing * .46, m + wing, m - normal * radius * .16],
                     [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)], color)
        else:
            mesh.add([p, m - wing, lip - wing * .54, lip + wing * .54, m + wing],
                     [(0, 1, 4), (1, 2, 3, 4)], color)
    if special:
        for i in range(5):
            a = tau * i / 5
            n = .22 * (x * cos(a) + y * sin(a))
            tip = p + (n + normal * .35) * radius
            delta = normal.cross(n) * radius * .218
            mesh.tri(p - delta, p + delta, tip, dark)
            mesh.tri(tip + delta * 1.76, tip - delta * 1.76, tip + normal * radius * .12, gold)
    else:
        m = p + normal * radius * .132
        disk = [m + (x * cos(j * tau / 6) + y * sin(j * tau / 6)) * radius * .22 for j in range(6)]
        mesh.add(disk, [(0, 1, 2, 3, 4, 5)], dark)
        pollen = [m + normal * radius * .032 + (x * cos(j * tau / 5) + y * sin(j * tau / 5)) * radius * .107 for j in range(5)]
        mesh.add(pollen, [(0, 1, 2, 3, 4)], gold)


def cherry_spur(tree, p, axis, scale, high, index):
    rng = Random(tree.seed * 1329 + index)
    sunlight = min(max(.5 + (p.z - 3.6) * .225 + high * .25, 0.0), 1.0)
    tint = int(sunlight * 4)
    if tree.lod:
        count = 5 if tree.far else 12
        for j in range(count):
            z = 1.0 - 2 * (j + .5) / count
            v = radial(j * GOLDEN + rng.uniform(-.35, .35)) * sqrt(1 - z * z) + UP * z
            c = p + (v * rng.uniform(.49, 1.02) + axis * .33) * scale
            normal = unit(v * .75 + axis * .35 + UP * .26 + jitter(rng, .54))
            x, y = frame(normal)
            hue = tree.petals if (z + sunlight + rng.random()) > .48 else CHERRY_DEEP
            base = min(7, max(0, tint + rng.randint(-2, 2)))
            radius = scale * (.635 if tree.far else .505) * rng.uniform(.81, 1.09)
            spin = rng.random() * tau
            for l in range(4):
                a = spin + tau * l / 4
                d = (x * cos(a) + y * sin(a)) * radius
                tip = c + d * .69 + normal * radius * rng.uniform(-.15, .125)
                wing = normal.cross(d) * .475
                lip = c + d * rng.uniform(.91, 1.05) + normal * radius * rng.uniform(.14, .25)
                mesh_color = hue[max(0, min(7, base + rng.choice([-1, 0, 1])))]
                tree.flowers.quad(c, tip - wing + normal * .016, lip, tip + wing, mesh_color)
            if not tree.far and j % 2 == 0:
                disk = c + normal * .02
                h = radius * .208
                tree.flowers.quad(disk - x * h, disk - y * h, disk + x * h, disk + y * h, 'Petal_bc3a59')
        for j in range(2 if tree.far else 4):
            v = unit(radial(index + GOLDEN * j) + UP * rng.uniform(-.72,.64))
            start = p + v * scale * .29
            tree.green.leaf(start, start + v * scale, UP.cross(v) * scale * .23, rng.choice(CHERRY_LEAF),
                            .021, .0, 0)
        return
    n = rng.randint(15, 22)
    for j in range(n):
        z = 1.0 - 2 * (j + .5) / n
        phi = j * GOLDEN + rng.uniform(-.45, .45)
        v = radial(phi) * sqrt(1 - z * z) + UP * z
        f = rng.uniform(.55, 1.05)
        m = p + (v + axis * .36) * (scale * f)
        m.z -= (m.z - p.z) * .29
        normal = unit(v * .8 + axis * .45 + jitter(rng, .6) + UP * .3)
        hue = tree.petals if ((z + rng.random() + sunlight) > .46) else CHERRY_DEEP
        petal = hue[min(7, max(0, tint + rng.choice([-2, -1, 0, 1, 1, 2, 3])))]
        rosette(tree.flowers, m, normal, scale * rng.uniform(.325, .47), rng, petal, j % 9 == 0)
    for j in range(5):
        v = radial(GOLDEN * j + rng.random()) + UP * rng.uniform(-.67, .87)
        m = p + v * scale * rng.uniform(.36, .93)
        tip = m + v * scale * rng.uniform(.38, .71)
        side = unit(UP.cross(v)) * scale * rng.uniform(.13, .24)
        tree.green.leaf(m, tip, side, rng.choice(CHERRY_LEAF), scale * .12, -scale * .05)


SCAFFOLD_A = [
    (-.04, .05, -.19), (0., 0., .075), (-.15, .01, .61), (-.12, .01, 1.10),
    (.06, .02, 1.52), (.13, .04, 1.95), (.10, .17, 2.46), (.34, .09, 2.98),
    (.28, .02, 3.61), (.62, .08, 4.44)
]
SCAFFOLD_B = [
    (0., .0, -.19), (.0, 0., .075), (.12, -.04, .52), (.21, .10, .94),
    (.44, .15, 1.46), (.34, .11, 1.85), (0., .10, 2.41), (-.25, .16, 2.9),
    (-.4, .14, 3.59), (-.88, .1, 4.40)
]

LIMBS = [
    (4, (-1.1, -.55, 2.18), (-1.8, -.46, 2.39), (-2.43, -.71, 2.93)),
    (5, (.81, -.55, 2.22), (1.73, -.84, 2.28), (2.19, -1.1, 2.67)),
    (4, (.41, .87, 2.37), (.81, 1.65, 2.55), (1.22, 2.29, 2.75)),
    (6, (-.36, .97, 2.92), (-1.25, 1.39, 3.27), (-1.90, 1.61, 3.92)),
    (6, (.86, .45, 2.94), (1.79, .57, 3.21), (2.39, .55, 3.64)),
    (6, (-.24, -.63, 2.68), (-.48, -1.73, 2.88), (-.69, -2.01, 3.33)),
    (5, (-.73, .23, 2.79), (-1.18, .16, 3.8), (-1.56, -.05, 4.40)),
    (7, (.16, .35, 3.89), (.48, 1.10, 4.12), (.31, 1.6, 4.46)),
    (7, (.71, -.77, 3.87), (1.13, -1.16, 4.02), (1.58, -1.29, 4.2)),
    (7, (-.2, -.28, 3.89), (-.61, -.88, 4.32), (-.88, -1.30, 4.76)),
    (8, (.71, .16, 4.16), (1.18, .35, 4.66), (1.22, .39, 5.03)),
    (7, (-.08, .4, 4.04), (-.48, .6, 4.97), (-.34, .55, 5.42)),
]


def cherry(variant=0, lod=0):
    tree = Plant(749 + variant * 52, lod)
    tree.petals = PEACH_TIP if variant else CHERRY_TIP
    rng = tree.rng
    path = [Vector(v) for v in (SCAFFOLD_B if variant else SCAFFOLD_A)]
    cherry_trunk(tree, path, [.34, .36, .248, .25, .237, .20, .157, .113, .08, .023])
    index = 0
    for limb, (root, one, two, three) in enumerate(LIMBS):
        controls = [path[root]]
        for v in (one, two, three):
            p = Vector(v)
            if variant:
                p.x = -p.x * .895 - .38
                p.z += .39 * sin(limb * 2.4) + (.17 if limb < 4 else -.24)
                p.y += .22 * cos(limb * 1.59)
            controls.append(p)
        detail_nodes = curve(controls, 4)
        nodes = detail_nodes[::2] if lod else detail_nodes
        start_r = max(.071, .155 - limb * .008)
        tree.wood.tube(nodes, [start_r, start_r * .74, .058, .014], CHERRY_BARK[0], 5 if lod else 11, .15, .5)
        for j in range(4):
            v = .385 + .194 * j + rng.uniform(-.018, .018)
            base = interp(detail_nodes, v)
            tangent = unit(interp(detail_nodes, min(1, v + .07)) - base)
            side = unit(tangent.cross(UP))
            turn = (1 if j % 2 else -1) * (-1 if limb % 2 else 1)
            endpoint = base + side * turn * rng.uniform(.3, .85) + tangent * rng.uniform(.12, .44) + UP * rng.uniform(.32, .89)
            mid = base.lerp(endpoint, .49) + jitter(rng, .125)
            bough = curve([base, mid, endpoint], 3)
            tree.wood.tube(bough[::3] if lod else bough, [.047, .031, .012],
                           CHERRY_BARK[1], 3 if lod else 6, .06, .12)
            for k in range(4):
                a = limb * .38 + j * 2.9 + k * GOLDEN
                anchor = interp(bough, .41 + k * .188)
                axis = unit(radial(a) + UP * rng.uniform(-.04, .73))
                end = anchor + axis * rng.uniform(.27, .52)
                if not lod:
                    tree.wood.tube([anchor, end], [.021, .006], CHERRY_BARK[1], 4)
                else:
                    tree.wood.tube([anchor, end], [.028, .012], CHERRY_BARK[1], 3)
                cherry_spur(tree, end, axis, rng.uniform(.222, .39), k / 3., index)
                index += 1
    return tree
