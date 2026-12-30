"""Conifers built from a curved leader, whorls, feathered lateral shoots and seed cones."""
from math import sin, cos, pi, tau
from random import Random

from flora_mesh import GOLDEN, UP, Plant, Vector, curve, interp, jitter, radial, shades, unit
from orchard import roots, wood_grain

FIR_TRUNK = shades("Bark", "684a36 593c2f 48362d 7b5943 8a6143")
FIR_SHADE = shades("Needle", "214738 2d5e4e 386e58 427a58 4e835a 548e5e 69a165 7fb567 9cc776 b4d989")
FIR_BLUE = shades("Needle", "24494a 2b5956 366765 447370 4e827e 5b9385 63a28d 75af94 87be9d a3c8ae")
FIR_CONE = shades("Fruit", "8f5730 bc7e40 c48a4e 98603a b5753e")


def fir_cone(tree, root, rng):
    axis = unit(-UP + jitter(rng, .35))
    length = rng.uniform(.12, .22)
    tree.detail.bud(root + axis * length * .51, (.045, .045, length * .52), FIR_CONE[0], axis, 9, 5)
    for j in range(13):
        dr = radial(j * GOLDEN)
        x = j / 14.
        q = root + axis * (length * x) + dr * (.023 + .014 * sin(pi * x))
        end = q + axis * .044 + dr * .019
        tree.detail.leaf(q, end, unit(dr.cross(axis)) * .021, rng.choice(FIR_CONE), .009, .005)


def feather(tree, root, tip, top, tint, seed):
    """Layered sprays with two heights, gaps along the shaft and short emerging tips."""
    rng = Random(seed)
    aim = unit(tip - root)
    side = unit(aim.cross(UP))
    d = (tip - root).length
    crown = unit(side.cross(aim))
    mid = root.lerp(tip, .56) + UP * d * rng.uniform(.05, .22)
    w = d * rng.uniform(.16, .24)
    base = max(0, min(7, tint + rng.randint(-1, 1)))
    nodes = [root, mid, tip]
    if tree.far:
        tree.green.blade(nodes, side * w * 1.5, top[base])
        tree.green.blade([root, tip + UP * .04], crown * w * 1.15, top[min(9, base + 1)])
        return
    tree.green.blade(nodes, side * w * .56, top[base])
    count = 3 if tree.mid else 8
    for i in range(count):
        t = .05 + .87 * i / count
        p = interp(nodes, t)
        for sign in [-1, 1]:
            wing = side * sign * w * (.9 + .42 * sin(pi * t)) * rng.uniform(.62, 1.09)
            end = p + aim * d * rng.uniform(.19, .37) + wing + crown * rng.uniform(-w * .77, w * .89)
            shade = top[max(0, min(9, base + rng.randint(-1, 1) + int(i / count * 1.5)))]
            if tree.mid:
                tree.green.tri(p, end, p + wing * 1.14 + crown * rng.uniform(-w, w), shade)
            else:
                s = unit((end - p).cross(crown + jitter(rng, .4))) * (.34 * w)
                m = p.lerp(end, .39) + crown * w * .21
                tree.green.quad(p, m + s, end, m - s, shade)
        if not tree.mid and i % 2 == 0:
            high = p + aim * d * .28 + crown * w * rng.uniform(.64, 1.5)
            tree.green.tri(p - side * w * .32, high, p + side * w * .32, top[min(9, base + 1)])
    if not tree.mid:
        twig = UP * .31 * w
        for i in range(3):
            end = tip + twig + side * (i - 1) * .49 * w + aim * d * .097
            p = interp(nodes, .77)
            tree.green.tri(p - side * w * .26, end, p + side * w * .26, top[min(9, base + 2)])


def bough(tree, p, angle, length, z, tint, palette, seed):
    rng = Random(seed)
    aim = radial(angle)
    wing = UP.cross(aim)
    y = .27 * z - .32 + rng.uniform(-.17, .085)
    swirl = wing * rng.uniform(-.27, .27)
    stem = [
        p,
        p + (aim * .36 + swirl * .38 + UP * (.5 * y + .036)) * length,
        p + (aim * .75 + swirl * .79 + UP * (y + .077 * z)) * length,
        p + (aim + swirl + UP * (y + .15 + .13 * z)) * length,
    ]
    radius = max(.012, .034 * length)
    if not tree.far:
        tree.wood.tube(stem, [radius, radius * .83, .017, .004], FIR_TRUNK[1], 3 if tree.mid else 5)
    else:
        tree.wood.blade(stem, wing * radius, FIR_TRUNK[1])
    n = 7
    for i in range(n):
        u = .077 + .825 * i / n
        p = interp(stem, u)
        width = length * (.17 + sin(pi * (u + .08)) * .21) * (1.09 - u * .28)
        for sign in [-1, 1]:
            spread = wing * sign * rng.uniform(.49, .88)
            slope = UP * rng.uniform(-.79 + .21 * z, .41 + .03 * z)
            end = p + (spread + aim * rng.uniform(.61, .96) + slope) * width
            if tree.far and i in (1, 4):
                continue
            feather(tree, p, end, palette, min(8, tint + int(u * 2.8)), seed * 38 + 2 * i + sign)
    end = stem[-1]
    feather(tree, stem[-2], end, palette, min(8, tint + 2), seed + 2537)
    if not tree.far:
        for j in range(3):
            k = .22 + .29 * j
            p = interp(stem, k)
            end = p + length * (aim * .23 + wing * rng.uniform(-.153, .153) + UP * rng.uniform(.115, .352))
            feather(tree, p, end, palette, tint + 2, seed + 19 + j)
    if not tree.lod and z < .66 and rng.random() < .37:
        fir_cone(tree, interp(stem, rng.uniform(.66, .89)), rng)


def fir(variation=0, lod=0):
    tree = Plant(1771 + 231 * variation, lod)
    rng = tree.rng
    palette = FIR_BLUE if variation else FIR_SHADE
    h = 6.54 if variation else 7.62
    trunk = [Vector((0, 0, -.14)), Vector((0,0,.035)), Vector((.02,-.011,.48))]
    for i in range(1, 9):
        z = .48 + i * (h - .48) / 8.
        trunk.append(Vector((sin(z * .81) * .084 + cos(z * 1.1) * .059, .061 * cos(z * .99), z)))
    sides = (19, 9, 6)[lod]
    tree.wood.tube(curve(trunk, 1 if tree.lod else 3), [.237, .22, .171, .144, .127, .103, .092, .071, .057, .032, .005],
                   FIR_TRUNK[0], sides, .137, .87, wood_grain(tree.stream, FIR_TRUNK, sides))
    roots(tree, .184, FIR_TRUNK, trunk[2], 8)
    spin = rng.uniform(0, tau)
    for tier in range(16):
        z = 1. - (1. - tier / 16.) ** 1.32
        height = .985 + (h - .985) * z
        n = 8 if tier < 8 else 7 if tier < 13 else 6
        radius = (.162 + (1 - z) ** .78 * 1.58) * (1.03 if variation else 1.0)
        spin += GOLDEN
        for j in range(n):
            short = j % 3 == 1
            off = rng.uniform(-.178, .178) + (.174 if short else 0)
            p = interp(trunk, .2 + ((height + off - .48) / (h - .48)) * .8)
            a = spin + j * tau / n + rng.uniform(-.21, .21)
            length = radius * rng.uniform(.79, 1.2) * (.81 if short else 1.)
            start = 1 + int(2.24 * z) + rng.randint(0, 1)
            bough(tree, p, a, length, z, start, palette, tree.seed * 100 + tier * 10 + j)
    for j in range(15):
        p = trunk[-1] - UP * (.65 - .042 * j)
        end = p + radial(GOLDEN * j) * (.41 - .021 * j) + UP * .29
        feather(tree, p, end, palette, 4 + int(j / 6), 4 * tree.seed + j)
    return tree


def silhouette(variation, lod=0):
    """A distant fir with irregular stepped boughs and no billboard texture."""
    tree = Plant(229 + variation * 31)
    rng = tree.rng
    palette = FIR_BLUE if variation else FIR_SHADE
    height = 6.817 if variation else 7.907
    points = [Vector((.0,.0,-.139)),UP*.44]
    for i in range(1,5):
        p = UP * (height * i / 4)
        points.append(p + Vector((.086*sin(i*1.68), .038*cos(i*1.52), 0)))
    tree.wood.tube(points,[.189,.168,.123,.087,.037,.005],FIR_TRUNK[1],4)
    turns = 11
    spin = rng.uniform(0,tau)
    for tier in range(turns):
        t = 1 - (1-tier/turns)**1.30
        h = .943 + t * (height-.943)
        layer = .134 + 1.904*(1.-t)**.864
        spin += GOLDEN
        n = 6 if tier < 9 else 5
        for j in range(n):
            angle = spin + j*tau/n + rng.uniform(-.212,.212)
            d = radial(angle)
            side = UP.cross(d)
            origin = interp(points,.2+.8*h/height) + UP*rng.uniform(-.187,.156)
            length = layer*rng.uniform(.689,1.067)
            rise = min(height-origin.z,.39+.164*length)
            tip = origin + UP * rise
            crest = origin + d * length * .446 + UP * rise*.12
            rim = [tip]
            for span,way,lift in [(.21,-.29,-.154),(.59,-.474,-.348),(.53,-.18,-.151),
                                  (.939,-.239,-.347),(.836,-.058,-.153),(1.04,.017,-.259),
                                  (.759,.101,-.121),(.84,.301,-.317),(.56,.229,-.195),
                                  (.569,.419,-.423),(.211,.249,-.118)]:
                pos = d*span + side*way + UP*(lift+rng.uniform(-.095,.093)+t*.137)
                rim.append(origin + length * pos)
            tint = max(1,min(6,int(1+t*3.2)+rng.randint(0,2)))
            dark = palette[max(0,tint-2)]
            high = palette[tint]
            for k in range(len(rim)):
                tone = high if k in (1,3,5,6,9,10) else dark
                tree.green.tri(crest,rim[k],rim[(k+1)%len(rim)],tone)
    tip = points[-1]
    for j in range(7):
        d = radial(GOLDEN*j)
        side = d.cross(UP)
        anchor = tip-UP*.626
        p = anchor+d*.328
        tree.green.tri(anchor-side*.167,p,tip,palette[5])
        tree.green.tri(tip,p,anchor+side*.126,palette[4])
    return tree
