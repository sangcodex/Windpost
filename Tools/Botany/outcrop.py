"""Weathered granite slabs. Chipped strata, lichen patches, moss caps and fern fans."""
from math import cos, sin, pi, tau, tanh
from random import Random

from flora_mesh import GOLDEN, UP, X, Plant, Vector, curve, interp, radial, shades, unit
from wildflowers import blades, disk_flower, DAISY

TINT = shades("Stone", "94887c ac9c89 84796e a09382 a9997d 958c81 837f79 737374 837f7d 9b9585 9c917e a29c8f")
GREEN = shades("Moss", "5c7334 7d8738 98ab40 859531 9e9d3b b3b64e 8b9e35 77853b")
FERN = shades("Leaf", "3c6833 577735 668f38 83a439 92b943 a5c456")


def signed_power(x, power):
    return (1 if x >= 0 else -1) * abs(x) ** power


def mineral(point, seed):
    x,y,z = point
    lay = z + .15 * y - .18 * x
    wide = .09 * sin(5 * x + 12.5 * lay + seed) + .088 * sin(2.3 * y + seed)
    thin = .043 * cos(lay * 59 + .83 * sin(13 * y+8*x))
    grain = .063 * sin(113*x + 37*y + seed) * sin(169 * y - 61 * z)
    rift = .193 * abs(sin(5.2 * lay + .73 * cos(4.9 * y) + seed)) ** 31
    wet = 1 - .37 * (1 - min(1., max(0., z * 4.4)))
    shade = (1. + wide + thin + grain - rift) * wet
    return (shade, shade * (1. + .15 * thin), shade * (1. - .38 * wide), 1.)


class RockGroup(Plant):
    def finish(self):
        objects = super().finish()
        for obj in objects:
            if obj.name != 'Stone beds':
                continue
            attr = obj.data.color_attributes.new("Tint", type='FLOAT_COLOR', domain='POINT')
            for v, tint in zip(obj.data.vertices, attr.data):
                tint.color = mineral(v.co, self.seed)
        return objects


def weathered(p, scale, azimuth, latitude, seed, flat):
    """Rounded corners with two non-parallel faults and an overhanging shelf."""
    b = seed * .041
    rim = signed_power(cos(latitude), .74 if not flat else .57)
    x = signed_power(cos(azimuth), .77) * rim
    y = signed_power(sin(azimuth), .84) * rim
    z = signed_power(sin(latitude), .83 if not flat else .52)
    layer = .71 * z + .23 * y - .17 * x
    strata = .14 * sin(3.2*x + b + 4.1*y) + .11 * cos(4.5*z - .54*b + y)
    fracture = .112 * abs(sin(layer * 4.2 + b * 1.7 + .168 * sin(5*x))) ** 19
    chip = .16 * abs(sin(-1.25*x + 1.78*y - .84*z + b)) ** 27
    noise = .019 * cos(19.7*x + 8.4*z + b) * sin(17.2*y - 8.3*z)
    knot = .061 * sin(7.1*x + 2.17*y - 5.83*z + b)
    r = 1 + .48 * strata - .65 * fracture - .44 * chip + noise + .53 * knot
    dx = x * r + z * .147 * cos(b) + .124 * tanh(6.*layer + .187) + .08 * y
    dy = y * r + .091 * sin(b*.67 + 2.*z) + .136 * x
    dz = z * (.87 + strata * .46) - .13 * x + .11 * y + .029 * tanh((x + .36*y) * 24 + .46)
    dz += knot * .48 + .99 * noise - .43 * chip
    return p + Vector((scale.x * dx, scale.y * dy, scale.z * dz))


def cushion(tree, base, rng, size):
    tree.detail.bud(base, (.94 * size, size * .75, size * .58), rng.choice(GREEN[1:6]), UP, 6, 3)
    for i in range(3):
        v = radial(i*GOLDEN)
        side = UP.cross(v) * size * .147
        p = base + UP * size * .38
        tree.detail.tri(p - side, p + side, p + v * size * .42 + UP * size * .56, rng.choice(GREEN[2:]))


def boulder(tree, center, dims, order, tone, coverage, main=False, slab=False):
    mesh = tree.wood
    seed = tree.seed + 71 * order
    rng = Random(seed * 227)
    n = (44, 22, 12)[tree.lod] if main else (23, 13, 7)[tree.lod]
    bands = (23, 11, 6)[tree.lod] if main else (12, 7, 4)[tree.lod]
    shift = rng.uniform(.12, .63) * pi
    pts = [weathered(center, dims, shift, -.5*pi, seed, slab)]
    for j in range(1, bands):
        latitude = pi * (j / bands - .5)
        for i in range(n):
            theta = shift + tau * (i + rng.uniform(-.17,.17)) / n
            phi = latitude + rng.uniform(-.142,.142) * pi / bands
            pts.append(weathered(center, dims, theta, phi, seed, slab))
    top = len(pts)
    pts.append(weathered(center, dims, shift, .5 * pi, seed, slab))
    faces = []
    for i in range(n):
        a = i + 1
        b = (i + 1) % n + 1
        faces.append((0, b, a))
        for j in range(bands - 2):
            faces.append((a + j*n, b + j*n, b + (j+1)*n, a + (j+1)*n))
        faces.append((a+(bands-2)*n, b+(bands-2)*n, top))
    mesh.add(pts, faces, tone)
    if coverage <= 0:
        return
    tuft = tree.green
    green_faces = []
    upper = []
    for face in faces:
        middle = sum((pts[i] for i in face), Vector()) / len(face)
        x,y,z = middle - center
        v = unit((pts[face[1]] - pts[face[0]]).cross(pts[face[2]] - pts[face[0]]))
        if v.z < .21 or middle.z < .046:
            continue
        upper.append(middle)
        damp = .38 * sin(7.14*x + 1.2*y + seed) + .27 * cos(4.54*y + 7.*z + .28*seed)
        damp += .14 * sin(21.2*x - 12.2*y + .91*seed) + .17 * cos(22.3*z + 30.2*y)
        if damp + .86 * coverage + v.z * .46 > .87:
            green_faces.append(face)
            if not tree.lod and rng.random() < (.257 if main else .33):
                size = rng.uniform(.021, .069)
                cushion(tree, middle + v * .018, rng, size)
            elif tree.mid and rng.random() < .18:
                tree.detail.bud(middle + v * .018, (.058,.05,.042), rng.choice(GREEN), UP, 4, 2)
    if green_faces:
        used = sorted({index for f in green_faces for index in f})
        mapped = {orig: target for target, orig in enumerate(used)}
        cap = [pts[i] + unit(pts[i]-center) * rng.uniform(.008,.033) for i in used]
        tuft.add(cap, [[mapped[a] for a in face] for face in green_faces], GREEN[(order+2)%len(GREEN)])
    if not tree.lod:
        for p in upper:
            if rng.random() < .051:
                for _ in range(rng.randint(2,5)):
                    offset = radial(rng.random()*tau) * rng.uniform(.009,.029)
                    r = rng.uniform(.008,.024)
                    tree.detail.bud(p + offset, (r,r*.74,r*.5), rng.choice(['Moss_cac58d','Moss_d3bf66','Moss_b0a566']), UP, 5, 2)


def fern(tree, root, seed, size):
    for j in range(8):
        rng = Random(seed + j*81)
        angle = j * GOLDEN + rng.random() * .21
        v = radial(angle)
        side = UP.cross(v)
        length = size * rng.uniform(.61, 1.03)
        end = root + (v * .93 + UP * rng.uniform(.22, .89)) * length
        crest = root + (v * .42 + UP * rng.uniform(.67, .92)) * length
        path = curve([root, crest, end], 3)
        if tree.far:
            tree.green.leaf(root, end, side * .084, FERN[rng.randint(2,4)], size * .45, .0, 0)
            continue
        tree.green.blade(path, side * .0069, FERN[0])
        n = 7 if tree.mid else 11
        for k in range(n):
            h = .156 + .81 * k / n
            base = interp(path, h)
            tangent = unit(interp(path, h+.02) - base)
            width = (sin(pi * (h + .05)) * .14 + .051) * length
            for sign in (-1,1):
                p = base + tangent * .013 * sign
                tip = p + ((side * sign) + tangent * .56) * width + UP * .008
                tint = FERN[max(0,min(5,int(h*4.95) + rng.randint(-1,1)))]
                tree.green.leaf(p, tip, tangent * width * (.31 if tree.mid else .215), tint, .012, .004, 0 if tree.mid else 1)


ROCKS = [
    [
        ((-.13,.01,.28),(.78,.64,.67),0,.18,False),
        ((.49,-.24,.155),(.35,.38,.32),3,.26,True),
        ((-.63,.35,.09),(.21,.24,.29),2,.64,False),
    ],
    [
        ((.08,-.025,.19),(.73,.69,.42),6,.21,True),
        ((-.34,.18,.18),(.48,.45,.62),4,.68,True),
        ((.43,.14,.204),(.45,.41,.46),9,.33,True),
    ],
    [
        ((-.32,-.12,.125),(.57,.39,.32),8,.017,False),
        ((.16,.25,.19),(.63,.48,.44),9,.42,False),
        ((.38,-.26,.13),(.49,.25,.26),6,.066,False),
        ((-.63,.23,.08),(.22,.29,.246),2,.08,False),
    ],
    [
        ((-.155,.036,.289),(.68,.576,.678),5,.706,False),
        ((.47,.146,.194),(.364,.424,.388),6,.815,False),
        ((-.26,-.44,.096),(.49,.312,.26),9,.71,True),
        ((.476,-.36,.071),(.29,.379,.195),11,.5,True),
    ],
]


def rock(variation, lod):
    tree = RockGroup(169 + variation * 173, lod)
    tree.wood.name = 'Stone beds'
    tree.green.name = 'Weathered crowns'
    for i,(p,dims,color,cover,flat) in enumerate(ROCKS[variation]):
        boulder(tree, Vector(p), Vector(dims), i, TINT[color], cover, i==0, flat)
    for j in range((6,8,9,7)[variation]):
        rng = Random(tree.seed * 5 + j * 3)
        dr = radial(j * GOLDEN)
        r = rng.uniform(.064, .139)
        p = dr * rng.uniform(.53,.866) + UP * .026
        if tree.far:
            continue
        mesh_tone = rng.choice(TINT)
        boulder(tree,p,Vector((r*1.21,r,r*.907)),j+4,mesh_tone,0.,False,True)
    if variation == 3:
        fern(tree, Vector((.221,-.315,.19)), 218, .396)
        fern(tree, Vector((-.47,.361,.223)), 191, .372)
        if not tree.far:
            for j in range(4):
                root = Vector((-.43 + j*.15,-.55,.164))
                blades(tree,root,tree.stream,.113,7,FERN)
                stem = root + radial(j * GOLDEN)*.064 + UP * .157
                tree.green.blade([root, stem], X*.005, 'Stem_6e873b')
                disk_flower(tree,stem,unit(UP + radial(j*GOLDEN)),.04,tree.stream,DAISY)
    return tree
