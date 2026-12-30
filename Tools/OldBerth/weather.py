"""Bent sills, mineral tide marks, shell growth, and the shared seventh-light tally."""
from __future__ import annotations

from math import cos, sin

from atelier import PARTS, Part, V, Y, Z, ellipse
from joinery import GOLD, SIDES, TRIM, stud
from stone import GLINT

PITCH = "Wood_RainedOn_493639"
OAK = "Wood_SplitOak_86553C"
EDGE = "Wood_FreshSplit_B17C4C"
CHALK = "Plaster_Drift_E3C698"
WET = "Plaster_Wash_679791"
INK = "Paint_NightInk_204656"
BRINE = "Paint_Drowned_326A71"
SALMON = "Paint_Tile_D06B4F"
RUST = "Metal_Canker_985432"
KELP = "Moss_SeaGrass_417465"
EELGRASS = "Leaf_SeaRibbon_7B9B51"
STONE = ("Stone_Mooring_86868A", "Stone_Greywacke_A79E91", "Stone_Basalt_667078",
         "Stone_Beach_988A7A", "Stone_Shingle_868C98", "Stone_Lichen_87958E")
SALT = "Stone_Halite_CFDBC6"
PAPER = "Fabric_OldPaper_FBD891"
SHARD = "Glass_SkyShard_77CFCD"
FLOOD = 1.58


def stain():
    """Bake a blue-black mineral gradient into the existing WPM3 tint channel."""
    for p in PARTS:
        if p.bone != "Frame":
            continue
        for i, (x, y, z) in enumerate(p.verts):
            edge = FLOOD + .014 * sin(x * 10 + y * 8)
            value = max(0, min(1, (edge - z) * 4))
            bloom = max(0, 1 - abs(z - edge) * 15)
            p.colors[i] = (1 - .408 * value, 1 - .189 * value + .12 * bloom, 1 - .046 * value)


def course(p, center, size, seed, mat=None):
    """Individually chipped blocks use small bevels with offset shoulders."""
    c = V(center)
    x, y, z = V(size) * .5
    radius = min(.066, x * .25, y * .32, z * .31)
    wall = []
    for s in SIDES:
        for depth in ((.29 * radius,) if s < 0 else (0, radius)):
            loop = []
            for i in range(4):
                a, b = ((1, -1), (1, 1), (-1, 1), (-1, -1))[i]
                corner = radius * (1.11 + .718 * sin(seed * 41 + i * 17 + s * 4))
                u, v = x - .632 * depth, y - .602 * depth
                interior = (corner * .554 if depth else corner)
                pair = ((u, v - interior), (u - interior, v))
                for du, dv in (pair if i % 2 else pair[::-1]):
                    h = z - (0 if depth else radius * .61)
                    loop.append(c + V((a * du, b * dv, s * h)))
            wall.append(loop)
    p.skin(wall, mat or STONE[seed % len(STONE)], soft=False)


def shells(p: Part, at, normal=-Y, scale=1):
    c = V(at)
    side = Z.cross(normal)
    for j, (u, v, r) in enumerate(((-.047, .033, .036), (.002, -.025, .049),
                                    (.073, .007, .033), (.012, .043, .021))):
        pos = c + scale * (u * side + v * Z)
        a = r * scale
        bases = ((-.491, .921), (.231, 1), (.692, .68), (.694, .38))
        rows = [ellipse(pos + normal * a * k, (a * r, a * r), 6, side, Z) for k, r in bases]
        p.skin(rows, lambda i, k: BRINE if k == 2 else SALT if j % 2 else CHALK, soft=False)


def frond(p, at, normal=-Y, length=.4, count=5):
    c = V(at)
    tangent = Z.cross(normal)
    for i in range(count):
        mag = length * (.69 + .27 * cos(i * 1.28))
        pts = []
        sizes = []
        for j in range(5):
            t = j / 4
            u = (i - (count - 1) * .5) * .047 + .042 * t * sin(i * 1.91 + j * .93)
            v = .024 + .023 * sin(t * 5.3 + 1.73 * i)
            pts.append(c + u * tangent + v * normal - Z * t * mag)
            sizes.append((.009 + .019 * sin(t * 3.51), .006))
        p.sweep(pts, sizes, KELP if i % 2 else EELGRASS, 4, 1, tangent, soft=False)
    p.sweep([c - tangent * .11, c + .053 * Z + .033 * normal, c + tangent * .11],
            [.021, .049, .016], KELP, 7, 2, Z)


def crust(p, center, width, normal=-Y):
    c = V(center)
    t = Z.cross(normal)
    for i in range(2):
        pts = [c + width * t * (j / 8 - .5) + Z * (.008 * sin(7.1 * j + i) - i * .036) for j in range(9)]
        p.sweep(pts, [.004, .012, .02, .013, .009, .017, .012, .009, .003],
                SALT if not i else WET, 4, 1, normal, soft=False)


def tally(p, pos, pitch, normal=-Y):
    """Six copper bars and the longer mark of the lost berth, legible without a font."""
    c = V(pos)
    t = Z.cross(normal)
    for i in range(-3, 4):
        q = c + t * i * pitch
        h = pitch * (1.67 if i == 3 else 1.29)
        p.sweep([q - Z * h * .5, q + Z * h * .5],
                [(pitch * .196, pitch * .131)] * 2, TRIM if i == 3 else GOLD, 6, 1,
                t, power=.27, soft=False)
        if i == 3:
            stud(p, q + .531 * h * Z, pitch * .245, GLINT, normal)


def broken_post(p, x, y, low, high, w, seed=0, mat=OAK):
    """Broken wood has a torn crown and exposed sapwood on a single jagged rim."""
    verts = []
    for a in range(8):
        u, v = ((1, -.73), (1, .67), (.75, 1), (-.78, 1), (-1, .71), (-1, -.75),
                (-.68, -1), (.75, -1))[a]
        verts.append(V((.5 * w * u, .5 * w * v, 0)))
    rows = [[V((x, y, low)) + v for v in verts]]
    for top in (0, 1):
        rows.append([V((x, y, high - (.158 if not top else 0) - .07 * sin(2.172 * i + seed)))
                     + v * (.853 if top else 1) for i, v in enumerate(verts)])
    p.skin(rows, lambda i, j: EDGE if j else mat, soft=False)


def scantling(p, center, size, hue):
    """A thin top bevel on repeat timbers keeps each at twenty-four triangles."""
    x, y, z = V(size) * .5
    r = min(.011, x * .31, y * .32, z * .44)
    c = V(center)
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    rows = [[c + V((u * (x - shrink), v * (y - shrink), h)) for u, v in corners]
            for h, shrink in ((-z, 0), (z - r, 0), (z, r * .77))]
    p.skin(rows, hue, soft=False)
