"""Seven climbs of six, with heavy scarfed stringers and recessed guide lights."""
from __future__ import annotations

from math import cos, pi, sin, tau

from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    BRONZE, CHERRY, CORD, DARK, GOLD, HONEY, IRON, PATINA, SEA, SIDES, STEEL, TEAL,
    TRIM, WOOD, hoop, spindle, strut, stud,
)
from stone import CHIPS, FLAX, GLINT, KELP, MORTAR, OAK, SHALE

PALE = "Wood_Heart_E19A59"
STEPS = 42
TURN = tau / 28
RISE = 7.7 / STEPS
RAIL = 1.688
CORE = .43
EDGE = 1.73


def spoke(t: float) -> V:
    """Blender -X,-Y becomes +X,+Z in Unity. The first tread starts due south."""
    return V((sin(t * TURN), cos(t * TURN), 0))


def _prism(p, corners, lower, upper, mat, bevel=.0):
    center = sum(corners, V()) / len(corners)
    inner = [v.lerp(center, bevel) for v in corners]
    clips = [(lower, inner)]
    if bevel:
        b = min(.012, (upper - lower) * .28)
        clips.extend(((lower + b, corners), (upper - b, corners)))
    clips.append((upper, inner))
    p.skin([[v + Z * h for v in shape] for h, shape in clips], mat, soft=False)


def _tread(p: Part, i: int):
    start, finish = spoke(i), spoke(i + 1)
    h = (i + 1) * RISE

    def sector(r, s, a, b):
        return [u * radius for radius, u in ((r, a), (r, b), (s, b), (s, a))]
    # At the nose the overlying plank covers the dark riser edge.
    course = i % 6
    base = sector(.383, EDGE - .019, start, finish)
    _prism(p, base, max(0, h - RISE - .018), h - .052, SHALE if course == 5 else OAK, .024)
    timber = (CHERRY, WOOD, CHERRY, HONEY, WOOD, TEAL)[course]
    lid = sector(.383, EDGE, start, finish)
    _prism(p, lid, h - .065, h - .004, timber, .021)
    normal = V((-start.y, start.x, 0))
    # Bright brass is flush with the tread. The vertical trim catches the eye below.
    a, b = start * .482, start * 1.653
    _prism(p, [a - normal * .006, a - normal * .03, b - normal * .03, b - normal * .006],
           h - .055, h, BRONZE if course != 5 else GOLD)
    strut(p, start * .497 + normal * .002 + Z * (h - .048),
          start * 1.641 + normal * .002 + Z * (h - .048), .036, .017,
          PALE if course != 5 else TRIM, Z)
    for r in (.623, 1.522):
        stud(p, start * r + normal * .009 + Z * (h - .048), .016, TIN, normal)
    if course == 5:
        for r in (.727, 1.471):
            strut(p, start * (r - .054) + normal * .003 + Z * (h - .112),
                  start * (r + .054) + normal * .003 + Z * (h - .112), .026, .018, GLINT, Z)
    # A tide-green walking strip is sewn through with a thin line of copper.
    rows = []
    for r in (.79, .815, .83, 1.433, 1.448, 1.473):
        a, b = r * spoke(i + .159), r * spoke(i + .974)
        rows.append([a + Z * (h - .006), a + Z * h, b + Z * h, b + Z * (h - .006)])
    p.skin(rows, lambda k, j: GOLD if j in (1, 3) else SEA if course != 5 else KELP, soft=False)
    if i >= 2 and i % 3 == 2:
        v = spoke(i + .518)
        guide = V((v.y, -v.x, 0))
        strut(p, v * .372 + Z * max(h - .526, .072), v * 1.342 + Z * (h - .208), .077, .123, OAK, guide)
        strut(p, v * .352 + Z * (h - .198), v * 1.557 + Z * (h - .198), .096, .104, WOOD, guide)


TIN = "Metal_Grey_77899A"


def _column(p: Part):
    height = 8.706
    spindle(p, 0, 0, [(0, .382), (height, .382)], MORTAR, 28)
    for j in range(14):
        z = .619 * j
        for k in range(7):
            first = 4 * k + 2 * (j % 2)
            u, v, w = spoke(first + .049), spoke(first + 2), spoke(first + 3.951)
            profile = [u * .317, w * .317, w * .412, v * .412, u * .412]
            _prism(p, profile, z + .006, z + .61, CHIPS[(k + 3 * j) % 6], .065)
        if not j % 2:
            p.disk((0, 0, z + .055), Z, CORE, .092, IRON, 16)
            hoop(p, Z * (z + .09), .419, .011, GOLD if j else PATINA, 18, X, Y)
    spindle(p, 0, 0, [(8.576, .395), (8.651, .415), (8.706, .414), (8.746, .348),
                        (8.794, .312)], KELP, 20)
    hoop(p, Z * 8.691, .417, .013, TRIM, 24, X, Y)
    p.disk(Z * 8.79, Z, .296, .047, BRONZE, 18)
    for j in range(7):
        a = tau * j / 7
        u = cos(a) * X + sin(a) * Y
        stud(p, .214 * u + Z * 8.82, .037, GLINT if j < 2 else FLAX, Z)


def _plaques(p):
    for i in range(7):
        level = 1.407 + 1.10 * i
        u = spoke(i * 6 + .319)
        v = V((u.y, -u.x, 0))
        c = .406 * u + Z * level
        rim = [c + .118 * v, c + .177 * Z, c - .118 * v, c - .177 * Z]
        # Four lips laid into the mortar, with a pearl light and a forked wave.
        p.skin([[q + d * u for q in reversed(rim)] for d in (-.026, .012)], BRONZE, soft=False)
        p.skin([[q.lerp(c, .19) + u * d for q in reversed(rim)] for d in (.011, .015)], KELP, soft=False)
        stud(p, c + u * .026, .026, GLINT if i < 2 else FLAX, u)
        for s in SIDES:
            strut(p, c + u * .017 + .032 * Z, c + u * .017 + .065 * v * s + .085 * Z,
                  .011, .009, GOLD, u)


def _helix(p: Part, r, z, radius, mat, n=7, *, begin=0, end=STEPS, per=2, sag=0):
    path = []
    for i in range((end - begin) * per + 1):
        t = begin + i / per
        h = z + RISE * t - sag * sin(t * pi / 2) ** 2
        path.append(r * spoke(t) + h * Z)
    p.sweep(path, [radius] * len(path), mat, n, 1, spoke(begin))


def _rim(p: Part):
    # Steam-bent outer beam, a copper drip bead, and the lower cable.
    _helix(p, 1.595, -.118, (.089, .099), DARK, 8, begin=2)
    _helix(p, 1.662, -.128, .024, BRONZE, 6, begin=2)
    for i in range(STEPS + 1):
        level = i * RISE
        v = spoke(i)
        right = V((v.y, -v.x, 0))
        if i % 2:
            strut(p, RAIL * v + Z * (level - .074), RAIL * v + Z * (level + .942),
                  .037, .037, STEEL, v)
            continue
        big = i % 6 == 0
        r = .061 if big else .046
        c = v * RAIL
        start = max(level - .17, 0)
        strut(p, c + Z * start, c + Z * (level + .956), r * 1.64, r * 1.86, OAK, v)
        p.disk(c + (level + .197) * Z, Z, r + .009, .115, KELP if big else IRON, 8)
        stud(p, c + (r + .012) * v + Z * (level + .197), .022, GOLD, v)
        if big:
            p.disk(c + (level + .913) * Z, Z, .079, .146, SEA, 9)
            p.disk(c + (level + 1.002) * Z, Z, .072, .059, BRONZE, 9)
            spindle(p, c.x, c.y, [(level + 1.02, .044), (level + 1.069, .056),
                                  (level + 1.153, .046), (level + 1.176, .021)],
                    GLINT if i and i <= 12 else FLAX, 8)
            for s in SIDES:
                u = c + .047 * s * right
                strut(p, u + Z * (level + 1.015), u + Z * (level + 1.154), .015, .015, GOLD)
            p.disk(c + (level + 1.159) * Z, Z, .063, .041, GOLD, 8)
            p.disk(c + (level + 1.181) * Z, Z, .026, .036, TEAL, 8)
        else:
            p.disk(c + Z * (level + .862), Z, .053, .053, GOLD, 8)
        if i > 0:
            shoe = c + .484 * Z + Z * level
            strut(p, shoe, v * 1.591 + Z * (level + .483), .044, .044, BRONZE, Z)
    _helix(p, RAIL, .943, .057, WOOD, 9)
    _helix(p, RAIL, .994, .013, GOLD, 6)
    _helix(p, RAIL, .332, .025, STEEL, 6)
    _helix(p, 1.599, .493, .022, CORD, 6, sag=.062)
    _helix(p, 1.59, .488, .007, PALE, 5, sag=.062)
    # Inner guide runs above the stone and ties into it, independent of the outer railing.
    _helix(p, .495, .904, .037, GOLD, 8)
    for i in range(0, STEPS + 1, 3):
        u = spoke(i)
        h = i * RISE + .904
        strut(p, .32 * u + (h - .132) * Z, .496 * u + h * Z, .041, .055, IRON, Z)
        if i in (0, STEPS):
            stud(p, .495 * u + h * Z, .047, TEAL, V((-u.y, u.x, 0)))


def bell_stair():
    _column(Part("Stacked saltstone and seven compass lights", "Frame"))
    _plaques(Part("Two green bearings and five amber", "Frame"))
    steps = Part("Treads, nosings and radial beams", "Frame")
    for i in range(STEPS):
        _tread(steps, i)
    _rim(Part("Waxed guide rope and cast rail shoes", "Frame"))
    pivot("First", (0, 1.18, 0), "Frame")
    pivot("Last", (0, -1.18, 7.7), "Frame")
