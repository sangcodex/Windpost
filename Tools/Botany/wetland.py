"""Wetland clumps, rush blades, lotus pads and flowers."""
from math import cos, sin, tau
from random import Random

from flora_mesh import GOLDEN, UP, X, Y, Plant, curve, frame, jitter, radial, shades, unit
from wildflowers import heart, petal, stalk

RUSH = shades('Grass', '485d29 5b7531 6c872d 849639 909e37 a7b444 baba4e c6c666')
STEM = shades('Stem', '739033 8e9c37 9eaa42 b6b047 c5af54')
CATT = shades('Fruit', '9d552a 964824 a86232 bb7236 80432c')
PADS = shades('Leaf', '316044 4a7945 517e49 679445 739c4b 72924b')
WATERLILY = shades('Flower', 'e38092 f9acb7 fbc5bf ffdfd8 fff3e3 fff9ea')


def rush(variation, lod):
    tree = Plant(737, lod)
    rng = tree.rng
    for j in range(9):
        a = GOLDEN * j
        dr = radial(a)
        root = dr * rng.uniform(.056, .246) - UP * .155
        target = root + dr * rng.uniform(.07, .28) + UP * rng.uniform(.925, 1.49)
        end = target - UP * rng.uniform(.16, .245)
        shoot = unit(target - root)
        stem = stalk(tree, root, target, jitter(rng, .039), .013, rng.choice(STEM))
        detail = Random(tree.seed * 43 + j)
        if tree.far:
            tree.flowers.tube([end, target], [.045, .032], CATT[0], 4)
        else:
            w = detail.uniform(.031, .044)
            tips = [end - shoot * .009, end + shoot * .02, target - shoot * .028, target]
            sides = 6 if lod else 13
            tree.flowers.tube(tips, [w * .62, w * 1.07, w, w * .38], CATT[0], sides, .095, .17,
                              [detail.choice(CATT) for _ in range(sides)])
            tree.wood.tube([target, target + shoot * .074], [.0052, .0019], 'Stem_b78446', 4)
            if not lod:
                for k in range(26):
                    p = end.lerp(target, detail.uniform(.128,.85))
                    v = radial(k * GOLDEN)
                    wing = v.cross(UP) * .006
                    p += v * w
                    tree.detail.tri(p - wing, p + wing, p + UP * .019 + v * .006, detail.choice(CATT))
        n = (12, 7, 4)[lod]
        for k in range(n):
            v = radial(a + k * GOLDEN + detail.uniform(-.31, .31))
            amount = detail.uniform(.47, 1.09)
            point = root + v * detail.uniform(.073,.387) + UP * amount
            shin = root.lerp(point, .37) - v * detail.uniform(.021,.091)
            arch = root.lerp(point, .78) + UP * detail.uniform(.085,.234) - v * .056
            frames = [root, shin, arch, point]
            half = unit(v.cross(UP)) * detail.uniform(.012,.036) * (1 + lod * .25)
            tint = detail.randint(1,6)
            if tree.far:
                tree.green.blade([root, arch, point], half, RUSH[tint])
            elif tree.mid:
                tree.green.blade(frames, half, RUSH[tint])
            else:
                coords = curve(frames, 2)
                f = []
                for i, p in enumerate(coords[:-1]):
                    q = (1. - (i / 6.) ** 2)
                    f.extend([p - half * q, p + v * q * .012, p + half * q])
                f.append(point)
                left = [(i, i+3, i+4, i+1) for i in range(0, 15, 3)] + [(15,18,16)]
                right = [(i+1, i+4, i+5, i+2) for i in range(0, 15, 3)] + [(16,18,17)]
                tree.green.add(f, left, RUSH[tint])
                tree.green.add(f, right, RUSH[tint+1])
    return tree


def pad(tree, center, radius, angle, tint, rng):
    divisions = (26, 16, 9)[tree.lod]
    ring = []
    veins = []
    amp = rng.uniform(.012, .035)
    for j in range(divisions+1):
        a = angle + .119 + (tau - .238) * j / divisions
        v = radial(a)
        d = radius * (1. + .043 * sin(a * 5.41) + .026 * cos(a * 9))
        pos = center + v * d + UP * amp * (.61 + .31 * cos(a*2.49) + .24 * sin(a*7.12))
        ring.append(pos)
        veins.append(center.lerp(pos, .63) - UP * .013)
    points = [center] + ring + veins
    faces = []
    for i in range(divisions):
        r = i + 1
        v = r + divisions + 1
        if tree.far:
            faces.append((0,r,r+1))
        else:
            faces.extend([(0,v,v+1), (v,r,r+1,v+1)])
        if i % 2 and not tree.lod:
            delta = ring[i] - center
            wing = unit(delta.cross(UP)) * .0027
            tree.detail.blade([center + UP * .0015, veins[i] + UP * .003, ring[i] + UP * .0014], wing, 'Leaf_94ad53')
    tree.green.add(points[:divisions+2] if tree.far else points, faces, tint)


def lily(tree, p, r, seed):
    rng = Random(seed)
    normal = unit(UP + jitter(rng, .12))
    x,y = frame(normal)
    for layer in range(3 if not tree.far else 2):
        n = 12 - layer * 2
        for j in range(n):
            q = tau * j / n + layer * 1.35
            v = x * cos(q) + y * sin(q)
            d = r * (1.1 - layer * .24) * rng.uniform(.91, 1.11)
            lift = r * (.29 + layer * .25 + rng.uniform(-.11, .14))
            tip = p + v * d + normal * lift
            mid = p + v * d * .68 + normal * lift * .27
            petal(tree.flowers, p, mid, tip, normal.cross(v) * d * .324, normal * r * .073,
                  WATERLILY[rng.choice([0,1]) + layer * 2], tree.lod)
    heart(tree, p + normal * r * .28, normal, r * .302, 'Flower_efab29', tree.lod)
    if not tree.lod:
        for j in range(9):
            q = tau * j/9.
            d = (x * cos(q) + y * sin(q)) * r * .197
            base = p + normal * r * .09
            tree.detail.tube([base, base + d + normal * r * .31], [.007, .004], 'Flower_ffc949', 4)


def lotus(variation, lod):
    tree = Plant(555, lod)
    pads = [(0, 0, .041, .223), (-.28, -.08, .017, .141), (.194, .21, .039, .151), (.093, -.22, .029, .135),
            (-.212, .19, .047, .167), (.36, -.06, .032, .171), (-.286, -.233, .024, .124)]
    for i, (x,y,z,size) in enumerate(pads):
        center = X*x+Y*y+UP*z
        pad(tree, center, size, i * GOLDEN, PADS[i % len(PADS)], Random(i*15))
        if i in (0,4,5):
            v = radial(i*GOLDEN)
            shoot = center + v * .046 + UP * (.171 if i == 0 else .097)
            tree.wood.tube([center - UP * .093, center, shoot], [.012, .011, .009], 'Stem_799048', 4 if lod else 7)
            lily(tree, shoot, .143 if not i else .092, i + 74)
    return tree
