"""The arch door, folding shutters and seven-light window. Front is Blender -Y."""
from __future__ import annotations

from math import cos, pi, sin, sqrt, tau

from atelier import Part, V, Y, Z, pivot
from joinery import (
    BRONZE, DARK, GOLD, IRON, SEA, SIDES, STEEL,
    TEAL, TRIM, WOOD, handle, hoop, plank, rose, seven, strut, stud,
)
from stone import (
    CHALK, CHIPS, EMBER, FLAX, FOAM, GLINT, KELP, MOSS, OAK, SHALE,
    arc, cut, dart, knot, masonry, salt_line, top_fill, wedge,
)


def _hinge(p: Part, x, y, z, radius):
    for i in range(3):
        p.disk((x, y, z + (i - 1) * radius * 1.91), Z, radius, radius * 1.91,
               GOLD if i != 1 else BRONZE, 10)
    for s in SIDES:
        p.disk((x, y, z + s * radius * 2.973), Z, radius * 1.111, radius * .47, TRIM, 10)


def _oak_leaf(s):
    key = "DoorL" if s < 0 else "DoorR"
    pivot(key, (1.284 * s, -.239, .04), "Frame")
    p = Part("Arched oak boards " + key, key)

    def crest(x):
        return 2.085 + .597 * sqrt(1 - (x / 1.072) ** 2)

    for j in range(6):
        x0, x1 = .011 + .175 * j, .011 + .175 * (j + 1) - .004
        outline = [(x0 * s, .019), (x1 * s, .019)]
        for k in range(5):
            x = x1 + (x0 - x1) * k * .25
            outline.append((x * s, crest(x)))
        cut(p, outline, .122, WOOD if j % 2 else OAK, y=-.148, bevel=.009)
        for t in SIDES:
            if j in (0, 5):
                plank(p, ((x0 + .061) * s, -.148 + t * .08, 1.12),
                      (.082, .046, 2.16), DARK)
    for y, t in ((-.225, -1), (-.069, 1)):
        for z in (.325, 1.135, 1.957):
            plank(p, (.626 * s, y, z), (1.188 if t < 0 else .839, .039, .106), IRON)
            for j in range(4):
                stud(p, ((.239 + .213 * j) * s, y + t * .024, z), .021, GOLD, Y)
            dart(p, (.156 * s, z), .223, .198, BRONZE, y + t * .014)
            stud(p, (.156 * s, y + t * .028, z), .032, TRIM, Y)
        plank(p, (.538 * s, y, .112), (1.031, .037, .167), KELP, .009, trim=BRONZE)
        strut(p, (.922 * s, y, .387), (.21 * s, y, 1.068), .036, .084, DARK, Y)
        strut(p, (.922 * s, y, 1.918), (.21 * s, y, 1.201), .036, .084, DARK, Y)
        c = V((.29 * s, y + .013 * t, 1.211))
        p.disk(c, Y, .115, .024, BRONZE)
        stud(p, c + .023 * t * Y, .044, TRIM, Y)
        hoop(p, c + .048 * t * Y - Z * .118, .124, .019, GOLD, 19)
    for z in (.325, 1.135, 1.957):
        plank(p, (s * 1.189, -.237, z), (.19, .038, .104), STEEL)
    ornament = Part("Brass tide inlay " + key, key)
    rose(ornament, (.49 * s, -.214, 2.228), .192)
    for k in range(3):
        x = (.261 + .181 * k) * s
        stud(ornament, (x, -.214, crest(x) - .111), .029, GOLD)


def gate_arch():
    wall = Part("Four metre portal", "Frame")
    for s in SIDES:
        x = s * 1.556
        masonry(wall, (x, 0, 1.055), .888, 2.11, .32, 1, 5, seed=3 if s < 0 else 2)
        masonry(wall, (s * 1.644, 0, 2.555), .712, .89, .32, 1, 2, seed=6 if s < 0 else 1)
        for j in range(5):
            # Keep the end stones just behind the slate collars within the reveal.
            setback = .009 if j in (0, 4) else 0
            plank(wall, (s * (1.211 + setback * .5), 0, .211 + j * .422), (.282 - setback, .441, .417),
                  CHALK if j % 2 else CHIPS[1], .019)
        for z in (.127, 2.034):
            plank(wall, (s * 1.232, 0, z), (.324, .467, .153), SHALE, .013)
            plank(wall, (s * 1.257, 0, z + .088 if z < 1 else z - .088),
                  (.351, .453, .029), GOLD, .006)
        for t in SIDES:
            plank(wall, (s * 1.688, t * .217, .105), (.616, .187, .21), SHALE, .024)
            plank(wall, (s * 1.671, t * .176, 2.917), (.644, .077, .149), CHALK)
            salt_line(wall, s * 1.701, t * .16, .267, .422)
        knot(wall, s * 1.641, 1.582, .163, .154)
        for z in (.325, 1.135, 1.957):
            _hinge(wall, s * 1.284, -.239, z, .047)
        _oak_leaf(s)
    top_fill(wall, 2.576, 3, 2.11, 1.076, .613, .32)
    wedge(wall, 2.11, 1.07, .609, .209, .447, count=17, keystone=True)
    for t in SIDES:
        arc(wall, 2.11, 1.115, .647, t * .227, .014, GOLD)
        dart(wall, (0, 2.852), .104, .161, KELP, t * .258)
    pivot("Clearance", (0, 0, 1.05), "Frame")


def coast_shutter():
    frame = Part("Salt-resistant casement", "Frame")
    for s in SIDES:
        x = s * .749
        plank(frame, (x, 0, .929), (.162, .34, 1.619), CHALK, .013)
        plank(frame, (.665 * s, 0, .929), (.081, .312, 1.633), WOOD)
        for t in SIDES:
            plank(frame, (.739 * s, .158 * t, .919), (.079, .04, 1.549), TEAL)
            for h in (.453, 1.411):
                stud(frame, (x, t * .179, h), .029, GOLD, Y)
    for z in (.071, 1.789):
        plank(frame, (0, 0, z), (1.66, .612, .142), CHALK, .016)
        for t in SIDES:
            plank(frame, (0, t * .296, z), (1.61, .025, .051), KELP)
    seven(frame, (0, -.308, 1.792), .076)
    lattice = Part("Brass and oak storm grille", "Frame")
    plank(lattice, (0, .031, .928), (.061, .132, 1.591), OAK)
    for z in (.619, 1.251):
        plank(lattice, (0, .02, z), (1.307, .127, .057), OAK)
    for s in SIDES:
        for i in range(4):
            z = .145 + i * .391
            points = [(.024 * s, .07, z + .19), (.334 * s, .07, z),
                      (.641 * s, .07, z + .19), (.334 * s, .07, z + .39)]
            lattice.rim(points, .012, GOLD, 5)
            stud(lattice, (.334 * s, .069, z), .023, BRONZE, Y)
        key = "ShutterL" if s < 0 else "ShutterR"
        pivot(key, (s * .713, -.236, .176), "Frame")
        leaf = Part("Canted louvers " + key, key)
        for x in (.047, .613):
            plank(leaf, (s * x, -.191, .927), (.081, .093, 1.533), SEA, .009)
        for h in (.241, .931, 1.612):
            plank(leaf, (s * .348, -.193, h), (.609, .091, .129), TEAL)
            plank(leaf, (s * .571, -.237, h), (.288, .023, .054), BRONZE)
            _hinge(frame, .713 * s, -.236, h, .029)
            stud(leaf, (s * .483, -.258, h), .018, TRIM)
        for j in range(10):
            z = .347 + .113 * (j % 5) + .694 * (j // 5)
            plank(leaf, (.331 * s, -.184, z), (.506, .029, .109),
                  TEAL if j % 2 else KELP, .005, (.601, 0, 0))
        handle(leaf, (.128 * s, -.251, .93), .049)
        dart(leaf, (s * .312, 1.611), .132, .082, TRIM, -.249)


def _wave(p, base, high, hue):
    rim = []
    for k in range(21):
        t = k / 20
        rim.append((t * 1.371 - .6855, base + high * sin(t * 2 * tau + .76)))
    cut(p, rim + [(x, z - .155) for x, z in reversed(rim)], .039, hue)
    for s in SIDES:
        p.sweep([(x, s * .025, z) for x, z in rim], .016, FOAM, 6, 2, Y)
        p.sweep([(x, s * .023, z - .147) for x, z in rim], .013, IRON, 6, 2, Y)


def tide_glass():
    p = Part("Arched limestone reveal", "Frame")
    for s in SIDES:
        x = .771 * s
        plank(p, (x, 0, 1.149), (.177, .342, 2.179), CHALK, .013)
        for t in SIDES:
            plank(p, (.701 * s, .174 * t, 1.188), (.052, .058, 2.136), BRONZE)
            plank(p, (.81 * s, .174 * t, 1.188), (.041, .08, 2.136), KELP)
        for z in (.227, 2.137):
            plank(p, (s * .766, 0, z), (.201, .423, .122), SHALE)
            for t in SIDES:
                dart(p, (s * .766, z), .114, .084, GOLD, t * .218)
    plank(p, (0, 0, .081), (1.74, .516, .162), CHALK, .016)
    top_fill(p, 1.74, 3.1, 2.229, .699, .691, .297)
    wedge(p, 2.229, .689, .684, .175, .363, count=13)
    for t in SIDES:
        arc(p, 2.229, .696, .686, .189 * t, .026, GOLD)
        arc(p, 2.229, .79, .79, .189 * t, .015, KELP)
    glass = Part("Two breakers below the old shipping lane", "Frame")
    _wave(glass, .979, .114, "Glass_Tide_1D8697")
    _wave(glass, .621, .093, "Glass_Deep_234E83")
    for j in range(-3, 4):
        x = j * .197
        dart(glass, (x, .316), .137, .261, GLINT if j == 0 else FOAM, .001, .028)
        strut(glass, (x, 0, .16), (x, 0, .596), .019, .022, BRONZE)
    glass.sweep([(-.695, 0, 1.175), (.695, 0, 1.175)], .026, MOSS, 8, 1)
    for s in SIDES:
        d = .467 * s
        cut(glass, [(.199 * s, 1.523), (.641 * s, 1.55), (.625 * s, 2.071),
                    (.575 * s, 1.822), (d, 1.684)], .026, "Glass_Surf_3AB1AF")
        glass.sweep([(.111 * s, 0, 1.511), (.196 * s, 0, 1.511), (d, 0, 1.675),
                     (.609 * s, 0, 1.926), (.644 * s, 0, 2.076), (.701 * s, 0, 2.241)], .024, GOLD, 6, 2, Y)
        glass.sweep([(0, 0, 1.198), (.345 * s, 0, 1.398), (.695 * s, 0, 1.587)],
                    .03, BRONZE, 8, 2, Y)
        for j in range(3):
            x = (.371 + .101 * j) * s
            glass.sweep([(x, 0, 1.182), (x, 0, 1.426 + j * .068)], .012, GOLD, 5, 1)
        cut(glass, [(.184 * s, 1.594), (.396 * s, 1.708), (.588 * s, 2.127), (.238 * s, 1.937)],
            .023, "Glass_Deep_234E83")
        glass.sweep([(.118 * s, 0, 1.557), (.188 * s, 0, 1.579),
                     (.396 * s, 0, 1.702), (.59 * s, 0, 2.127), (.683 * s, 0, 2.325)], .014, MOSS, 6, 1)
        glass.sweep([(.074 * s, 0, 1.911), (.238 * s, 0, 1.937), (.598 * s, 0, 2.127)], .019, TRIM, 6, 1)
    cut(glass, [(-.136, 1.367), (.136, 1.367), (.075, 2.076), (-.075, 2.076)], .032, SEA)
    dart(glass, (0, 1.351), .294, .299, GOLD, 0, .05)
    for s in SIDES:
        glass.sweep([(.111 * s, .0, 1.407), (.056 * s, 0, 2.047)], .018, TRIM, 6, 1)
    knot(glass, 0, 2.155, .011, .232)
    p = Part("Seven coloured lamp lenses", "Frame")
    for i in range(7):
        angle = (.074 + .142 * i) * pi
        d = V((cos(angle), 0, sin(angle)))
        c = Z * 2.155
        color = (FLAX, FOAM, EMBER, GLINT, FLAX, FOAM, EMBER)[i]
        p.sweep([c + d * .198, c + d * .782], .021, IRON, 7, 1)
        shape = []
        side = d.cross(Y)
        for u, v in ((.218, 0), (.419, -.074), (.669, 0), (.419, .074)):
            q = c + u * d + v * side
            shape.append((q.x, q.z))
        cut(p, shape, .046, "Glass_SeaGreen_2B6983", bevel=.04)
        p.disk(c + d * .551, Y, .103, .055, GOLD, 14)
        p.disk(c + d * .551, Y, .079, .072, color, 12)
        for s in SIDES:
            p.sweep([c + d * .249 + Y * .028 * s, c + d * .45 + Y * .028 * s],
                    [.009, .022], color, 6, 1)
    for j in range(-3, 4):
        x = j * .197
        glass.sweep([(x, 0, .519), (x, 0, 1.177)], .011, MOSS, 5, 1)
