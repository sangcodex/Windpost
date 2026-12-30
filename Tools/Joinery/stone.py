"""Dressed limestone, soffits, wavy tracery and bevelled masonry for the keep."""
from __future__ import annotations

from math import cos, pi, sin

import mathutils
from atelier import Part, V, X, Y, Z
from joinery import BRONZE, GOLD, SIDES, TEAL, TRIM, plank, stud

SHALE = "Stone_Shale_495260"
MORTAR = "Stone_Mortar_514E54"
CHALK = "Stone_Sandstone_DFC7A4"
CHIPS = ("Stone_Ridge_B2AAA0", "Stone_Reef_C2B5A0", "Stone_Cornice_AF9E8C",
         "Stone_Slate_A39991", "Stone_LowWater_9C9792", "Stone_Shell_B9ABAB")
GLINT = "Glow_Ice_76D2CE"
FLAX = "Glow_Flax_FFBD68"
EMBER = "Glow_Ember_F27439"
FOAM = "Glass_Foam_B4EACC"
OAK = "Wood_SmokedOak_653A2A"
KELP = "Paint_Kelp_1D6068"
MOSS = "Brass_Verdigris_4C857B"


def cut(p: Part, outline, depth, mat, *, y=0, bevel=.0):
    """Solid along the front normal. Ear clipping also supports concave spandrels."""
    path = [V((x, 0, z)) for x, z in outline]
    if sum(a.z * b.x - a.x * b.z for a, b in zip(path, path[1:] + path[:1])) > 0:
        path.reverse()
    center = sum(path, V()) / len(path)
    inset = [v.lerp(center, bevel) for v in path]
    h = depth * .5
    step = min(.011, .3 * h)
    sections = ((-h, inset), (-h + step, path), (h - step, path), (h, inset)) if bevel else ((-h, path), (h, path))
    ids = [[p.vertex(v + Y * (y + offset)) for v in row] for offset, row in sections]
    for i in range(len(path)):
        for back, front in zip(ids, ids[1:]):
            p.face([back[i-1], front[i-1], front[i], back[i]], mat, False)
    tris = mathutils.geometry.tessellate_polygon([inset])
    if not tris:
        raise ValueError(f"Invalid outline in {p.name}")
    for tri in tris:
        p.face([ids[0][i] for i in tri], mat, False)
        p.face([ids[-1][i] for i in reversed(tri)], mat, False)


def wedge(p: Part, z, rx, rz, thickness, depth, *, count=15, keystone=False):
    def point(a, r):
        return ((rx + r) * cos(a), z + (rz + r) * sin(a))
    for i in range(count):
        a = pi * i / count
        b = pi * (i + 1) / count
        special = keystone and 2 * i + 1 == count
        rim = thickness + (.053 if special else 0)
        hue = CHALK if special or i % 3 else CHIPS[(3 * i + 1) % 5]
        shape = [point(a, .0), point(a, rim), point(b, rim), point(b, .0)]
        cut(p, shape, depth + (.057 if special else 0), hue, bevel=.046)


def arc(p: Part, z, rx, rz, y, thickness, mat, n=32):
    pts = [(rx * cos(pi * i / n), y, z + rz * sin(pi * i / n)) for i in range(n+1)]
    p.sweep(pts, thickness, mat, 7, 1, Y)


def top_fill(p: Part, width, height, sill, rx, rz, depth):
    """A rectangular insert stays watertight above the curved opening."""
    for s in SIDES:
        outline = [(0, height), (s * width / 2, height), (s * width / 2, sill)]
        outline += [(s * rx * cos(pi * j / 40), sill + rz * sin(pi * j / 40)) for j in range(21)]
        cut(p, outline, depth, CHIPS[2])


def dart(p: Part, center, width, height, mat, y, depth=.019):
    x, z = center
    cut(p, [(x - width * .5, z), (x, z - height * .5), (x + width * .5, z),
            (x, z + height * .5)], depth, mat, y=y, bevel=.091)


def knot(p: Part, x, z, y, radius):
    """A mariner's eye over a six-pointed star, readable from both directions."""
    r = radius
    for s in SIDES:
        n = s * Y
        c = V((x, s * y, z))
        p.disk(c, n, r, .038, BRONZE, 14)
        p.disk(c + n * .022, n, r * .844, .021, TEAL, 14)
        for j in range(6):
            a = pi * j / 3
            d, f = X * sin(a) + Z * cos(a), X * cos(a) - Z * sin(a)
            p.sweep([c + n * .038, c + d * .319 * r + n * .047, c + d * .784 * r + n * .039],
                    [(r * .073, .012), (r * .177, .014), (.002, .002)],
                    TRIM if j % 2 else GOLD, 4, 1, f, soft=False)
        stud(p, c + n * .058, r * .171, GLINT, n)


def salt_line(p: Part, x, y, z, width):
    for j in range(3):
        c = V((x, y, z + j * .032))
        p.sweep([c - .43 * width * X, c + X * .08 * width + Z * .005, c + .4 * width * X],
                [.002, .008, .003], CHALK, 4, 1)


def masonry(p: Part, center, width, height, depth, cols, rows, *, seed=0):
    """Staggered stones over a recessed mortar bed, with no overhang at either edge."""
    x, y, z = center
    plank(p, center, (width, depth - .028, height), MORTAR, .004)
    pitch = height / rows
    for row in range(rows):
        n = cols + ((seed + row) % 2)
        for i in range(n):
            mid = x - width * .5 + (i + .5) * width / n
            h = z - height * .5 + pitch * (row + .5)
            k = (i * 7 + 17 * row + 31 * seed + 47 * row * i) % 23
            plank(p, (mid, y, h), (width / n - .011, depth - .004 * (k % 3), pitch - .009),
                  CHIPS[k % 6], .012)
