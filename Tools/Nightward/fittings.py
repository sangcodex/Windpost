"""Turned fittings, captive chains and working timber joints in Blender metres."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, ellipse, frame
from joinery import BRONZE, CHERRY, DARK, GOLD, IRON, SIDES, STEEL, TEAL, TRIM, WOOD, hoop, plank, strut, stud
from stone import OAK

BLACK = "Metal_Stove_192232"
SALT = "Stone_Efflorescence_CDD9B8"
LIGHT = "Glow_Lamp_FFDB87"
INK = "Paint_Chart_324358"
TIN = "Metal_Pewter_78919B"


def tube(p: Part, c, axis, profile, mat, n=20, soft=True):
    """Turn a meridian around the local axis. Each section is (distance, radius)."""
    origin = V(c)
    along = V(axis).normalized()
    u, v = frame(along, X)
    rows = [ellipse(origin + along * z, (r, r), n, u, v) for z, r in profile]
    return p.skin(rows, mat, soft=soft, cap=False)


def ring(p: Part, c, axis, outer, inner, height, mat=BRONZE, n=18):
    h = height * .5
    b = min(.006, h * .3, (outer - inner) * .211)
    return tube(p, c, axis, [(-h, outer - b), (b - h, outer), (h - b, outer), (h, outer - b),
                             (h, inner), (-h, inner), (-h, outer - b)], mat, n)


def link(p: Part, c, u, v, r, mat=IRON, *, broken=False):
    center = V(c)
    pts = [center + r * (u * cos(tau * i / 14) + v * 1.711 * sin(tau * i / 14)) for i in range(14)]
    if broken:
        pts[1] += u * r * .15 + u.cross(v) * .37 * r
        p.sweep(pts[1:], r * .264, mat, 7, 1, u.cross(v))
    else:
        p.rim(pts, r * .264, mat, 6)


def turn_key(p: Part, c, scale=1, upside=False):
    c = V(c)
    d = Z if upside else -Z
    hoop(p, c, .036 * scale, .008 * scale, GOLD, 12)
    p.sweep([c + .035 * scale * d, c + .196 * scale * d], .011 * scale, BRONZE, 8, 1)
    for j in range(3):
        start = c + scale * (.126 + .029 * j) * d
        strut(p, start, start + X * (.049 if j != 1 else .031) * scale,
              .017 * scale, .021 * scale, GOLD, Y)
    p.disk(c + .067 * scale * d, Z, .017 * scale, .015 * scale, TRIM, 10)


def worktop(width, depth, height, y, label):
    """Four tenoned legs and a cradled stretcher support a chestnut work surface."""
    p = Part(label, "Frame")
    dx, dy = width * .5 - .137, depth * .5 - .118
    for s in SIDES:
        for t in SIDES:
            x0, y0 = s * dx, y + t * dy
            plank(p, (x0, y0, (height - .082) * .5), (.126, .137, height - .082), WOOD, .014)
            plank(p, (x0, y0, .049), (.152, .16, .098), DARK, .012)
            plank(p, (x0, y0, .107), (.145, .155, .022), BRONZE)
            plank(p, (x0, y0, height - .172), (.145, .156, .176), TEAL)
            stud(p, (x0, y0 + t * .079, height - .166), .019, GOLD, Y * t)
        plank(p, (s * dx, y, .233), (.087, depth - .183, .091), OAK)
        plank(p, (s * dx, y, height - .141), (.091, depth - .181, .126), OAK)
        plank(p, (0, y + s * dy, height - .142), (width - .242, .098, .113), OAK)
        strut(p, (dx * s, y + dy, .299), ((dx - .322) * s, y + dy, height - .157),
              .055, .071, WOOD, Y)
    plank(p, (0, y, .256), (width - .219, .106, .086), OAK)
    for j in range(4):
        plank(p, (0, y + (j - 1.5) * depth * .25, height - .047),
              (width, depth * .25, .094), CHERRY if j != 2 else WOOD, .007)
    for s in SIDES:
        for j in range(4):
            c = V((s * (width * .5 - .064), y + (j - 1.5) * depth * .25, height))
            stud(p, c, .015, STEEL, Z)
    return p
