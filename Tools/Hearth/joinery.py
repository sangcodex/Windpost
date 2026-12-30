"""Metre-scale joinery and motifs shared by the craftspeople of Pier Seven."""
from __future__ import annotations

from math import cos, sin, tau
from mathutils import Euler
from atelier import Part, V, X, Y, Z, ellipse, pivot

CHERRY = "Wood_Chestnut_A25633"
HONEY = "Wood_WornEdge_D49151"
WOOD = "Wood_RiftSawn_80422F"
DARK = "Wood_BlackTea_472734"
TAR = "Wood_Pitch_342432"
TEAL = "Paint_Tidepool_157D82"
TURQUOISE = "Paint_SeaFoam_50BAAB"
SEA = "Paint_SeaGlass_174C5E"
NAVY = "Fabric_NightBlue_1D3850"
OCEAN = "Fabric_Indigo_236979"
SAGE = "Fabric_Sage_64ADA0"
CLOTH = "Fabric_Damask_B53532"
WINE = "Fabric_Oxblood_772034"
CREAM = "Fabric_Canvas_FFE6AF"
CORD = "Fabric_Hemp_C38B54"
GOLD = "Brass_Gold_F6B749"
TRIM = "Brass_Polished_FFDF88"
BRONZE = "Brass_Antique_A55728"
PATINA = "Brass_Patina_398783"
IRON = "Metal_Blued_263947"
STEEL = "Metal_Lapstrake_4C7485"
SILVER = "Metal_Edge_BBDADD"
CLAY = "Ceramic_Ivory_FCE7B8"
GLAZE = "Ceramic_Majolica_3F9BA6"
RUST = "Ceramic_RedClay_AF4731"
AMBER = "Glow_Light_FFB945"
MINT = "Eye_CutGlass_77F3DA"
LEATHER = "Leather_Binding_A63D28"
SUEDE = "Leather_Madder_802E33"
SIDES = (-1, 1)


def plank(p: Part, center, size, mat=WOOD, edge=.009, tilt=None, trim=None):
    """Planed boards with clipped arrises, a bright edge and flat broad faces."""
    c = V(center)
    a, b, h = V(size) * .5
    bev = min(edge, min(a, b, h) * .72)
    rotation = Euler(tilt).to_matrix() if tilt else None
    rows = []
    for shrink, z in ((.77 * bev, -h), (0, -h + bev), (0, h - bev), (.77 * bev, h)):
        x, y = a - shrink, b - shrink
        d = bev * (1 if not shrink else .41)
        rim = [V((x - d, -y, z)), V((x, -y + d, z)), V((x, y - d, z)), V((x - d, y, z)),
               V((-x + d, y, z)), V((-x, y - d, z)), V((-x, -y + d, z)), V((-x + d, -y, z))]
        rows.append([c + (rotation @ v if rotation else v) for v in rim])
    p.skin(rows, mat, soft=False)
    if trim:
        p.rim(rows[2], bev * .4, trim, 4, soft=False)


def strut(p: Part, start, end, width, depth, mat=WOOD, guide=X):
    """Beam with rounded corners perpendicular to the long axis."""
    p.sweep([start, end], [(width / 2, depth / 2)] * 2, mat, 8, 1, guide, power=.24, soft=False)


def spindle(p: Part, x, y, profile, mat=WOOD, sides=12):
    p.loft([(h, r, r, x, y) for h, r in profile], mat, sides)


def stud(p: Part, pos, radius=.015, mat=GOLD, axis=-Y):
    p.disk(pos, axis, radius, radius * .69, mat, 7)


def hoop(p: Part, c, r, tube, mat, n=20, u=X, v=Z):
    p.rim(ellipse(c, (r, r), n, u, v), tube, mat, 5)


def braid(p: Part, a, b, radius, thickness, loops, mat=CORD, guide=X):
    a, b = V(a), V(b)
    normal = (b - a).normalized()
    side = normal.cross(guide).normalized()
    count = round(loops * 10)
    path = []
    for i in range(count + 1):
        t = i / count
        q = tau * t * loops
        path.append(a.lerp(b, t) + radius * (guide * cos(q) + side * sin(q)))
    p.sweep(path, thickness, mat, 6, 1, normal)


def rose(p: Part, center, size, normal=-Y, count=8):
    """A wind rose in two shades of brass over blue enamel."""
    c = V(center)
    height = normal.cross(X)
    p.disk(c, normal, size * .69, size * .1, SEA, 20)
    hoop(p, c + normal * .054 * size, .685 * size, .036 * size, GOLD, 20, X, height)
    origin = c + normal * (.071 * size)
    for i in range(count):
        angle = tau * i / count
        direction = size * (X * sin(angle) + height * cos(angle))
        side = size * (X * cos(angle) - height * sin(angle))
        point = origin + direction * (.95 if i % 2 == 0 else .56)
        shoulder = origin + direction * .27
        apex = shoulder + normal * .14 * size
        for s in SIDES:
            edge = shoulder + side * (.132 * s)
            shape = (origin, edge, apex, point)
            a, b, d, e = [p.vertex(v) for v in shape]
            mat = TRIM if s > 0 else BRONZE
            p.face([a, b, d] if s > 0 else [a, d, b], mat, False)
            p.face([d, b, e] if s > 0 else [d, e, b], mat, False)
    p.disk(origin + normal * (.073 * size), normal, size * .158, size * .18, MINT, 9)


def seven(p: Part, pos, pitch, axis=X):
    """The unlisted seventh light has an amber lens."""
    for i in range(-3, 4):
        c = V(pos) + axis * i * pitch
        stud(p, c, pitch * (.228 if i < 3 else .31), GOLD)
        if i == 3:
            stud(p, c - Y * pitch * .113, pitch * .182, AMBER)


def handle(p: Part, pos, size=.052):
    c = V(pos)
    p.disk(c, -Y, size * .79, size * .35, BRONZE, 10)
    stud(p, c - Y * size * .23, size * .39, TRIM)
    hoop(p, c + (Y * -.42 - Z * .86) * size, size, size * .158, GOLD, 12)


def mould(p: Part, x, y, z, width, depth, base=WOOD):
    plank(p, (x, y, z), (width, depth, .068), base, .013)
    plank(p, (x, y, z + .041), (width + .036, depth + .036, .022), GOLD, .006)
    plank(p, (x, y, z + .083), (width + .084, depth + .084, .066), CHERRY, .013)


def panel(p: Part, center, width, height, mat=TEAL):
    c = V(center)
    plank(p, c, (width, .046, height), WOOD, .01)
    plank(p, c - .025 * Y, (width - .075, .037, height - .085), mat)
    for s in SIDES:
        plank(p, c + V((s * (width * .5 - .047), -.047, 0)), (.017, .014, height - .084), GOLD)
        plank(p, c + V((0, -.047, s * (height * .5 - .045))), (width - .085, .014, .018), GOLD)


def drawer(name: str, center, width, depth, height, mat=TEAL):
    x, y, z = center
    pivot(name, center, "Frame")
    p = Part("Sliding lockbox " + name, name)
    panel(p, center, width, height, mat)
    plank(p, (x, y + depth * .5, z - height * .34), (width - .035, depth, .028), DARK)
    for s in SIDES:
        plank(p, (x + s * (width / 2 - .031), y + depth * .5, z), (.029, depth, height * .72), CHERRY)
    plank(p, (x, y + depth, z), (width - .03, .024, height * .72), WOOD)
    handle(p, (x, y - .056, z + .022), min(.051, height * .22))
    return p


def carving(p: Part, c, dx, dz):
    """Scrolled stern rail with the stem pointing up."""
    for s in SIDES:
        curve = [V(c) + V((s * x * dx, 0, z * dz)) for x, z in
                 ((.01, -.4), (.23, -.06), (.52, .11), (.72, .61), (.89, .64),
                  (.97, .31), (.86, .08), (.78, .3))]
        p.sweep(curve, [.012, .014, .021, .021, .018, .015, .014, .022], GOLD, 6, 2, Y)
