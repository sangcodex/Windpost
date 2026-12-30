"""Hand-powered two-to-one spur train with a bell rope and a returning fall."""
from __future__ import annotations

from math import cos, sin, tau
from atelier import Part, V, X, Y, Z, pivot
from fittings import ring
from joinery import (
    BRONZE, CHERRY, CORD, GOLD, IRON, LEATHER, PATINA, SEA, SIDES, STEEL, TEAL, TRIM,
    braid, hoop, plank, strut, stud,
)
from regalia import bell_badge, bird
from stone import FLAX, OAK, SHALE

PIN = V((-.324, -.337, 1.066))
DRUM = V((.246, -.337, 1.066))


def _trestle(p):
    for x in (-.616, .616):
        plank(p, (x, 0, .075), (.179, .784, .15), SHALE, .017)
        plank(p, (x, 0, .162), (.167, .706, .061), BRONZE)
        for s in SIDES:
            strut(p, (x, .28 * s, .17), (x, .197 * s, .715), .124, .133, CHERRY)
            stud(p, (x, .326 * s, .292), .023, GOLD, Y * s)
    for s in SIDES:
        y = s * .196
        plank(p, (0, y, .664), (1.493, .146, .145), OAK, .016)
        plank(p, (0, y, .709), (1.507, .147, .035), PATINA)
        plank(p, (0, y, .221), (1.248, .116, .09), OAK)
        for x in (-.616, .616):
            stud(p, (x, s * .273, .663), .026, GOLD, Y * s)
            strut(p, (x * .944, s * .259, .229), (x * .423, y, .609), .062, .067, TEAL, Y)
        for v in (PIN, DRUM):
            c = V((v.x, y, v.z))
            ring(p, c, Y, .107, .04, .104, IRON)
            ring(p, c + s * Y * .051, Y, .078, .04, .021, GOLD)
            for t in SIDES:
                strut(p, (v.x + t * .165, y, .729), c + X * .04 * t - Z * .073,
                      .092, .061, BRONZE, Y)
        for x in (-.194, .194):
            plank(p, (x, s * .233, .467), (.047, .053, .351), IRON)
            stud(p, (x, s * .267, .582), .016, BRONZE, s * Y)
        plank(p, (0, s * .264, .451), (.546, .043, .219), SEA, .013, trim=GOLD)
        for t in SIDES:
            bird(p, (t * .154, s * .287, .45), .135, t)
        bell_badge(p, (0, .287 * s, .459), .177)


def _gear(p: Part, c, size, teeth, mat):
    root = size - .024
    ring(p, c, -Y, root, size - .069, .061, mat, 2 * teeth)
    hoop(p, c - .03 * Y, size - .053, .007, TRIM, 2 * teeth)
    for k in range(teeth):
        a = (k + (.5 if teeth == 28 else 0)) * tau / teeth
        u, v = X * cos(a) + Z * sin(a), -X * sin(a) + Z * cos(a)
        corners = [c + r * u + w * v for r, w in
                   ((root - .007, -.019), (size + .014, -.011), (size + .019, -.007),
                    (size + .019, .007), (size + .014, .011), (root - .007, .019))]
        p.skin([[q - y * Y for q in corners] for y in (-.025, .025)],
               GOLD if teeth == 14 else BRONZE, soft=False)
    for j in range(7):
        a = tau * j / 7
        u = X * cos(a) + Z * sin(a)
        v = -X * sin(a) + Z * cos(a)
        strut(p, c + .046 * u, c + (size - .051) * u, .037, .053, mat, Y)
        if teeth == 28:
            strut(p, c + .216 * u, c + .292 * u + .128 * v, .024, .024, PATINA, Y)
            stud(p, c + (size - .048) * u - .036 * Y, .015, FLAX if not j else GOLD)
    p.disk(c, Y, .066, .084, GOLD, 14)
    p.disk(c - Y * .047, Y, .052, .036, SEA, 10)
    stud(p, c - .07 * Y, .026, TRIM)
    p.disk((c.x, -.031, c.z), Y, .031, .676, STEEL, 12)
    p.disk((c.x, .29, c.z), Y, .055, .039, GOLD, 10)


def _spool(p: Part, frame: Part):
    c = V((DRUM.x, 0, DRUM.z))
    p.disk(c, Y, .166, .259, CHERRY, 18)
    braid(p, c - .091 * Y, c + .091 * Y, .181, .018, 5.5)
    for s in SIDES:
        p.disk(c + Y * .124 * s, Y, .216, .023, SEA, 18)
        hoop(p, c + Y * .124 * s, .213, .009, GOLD, 18)
        hoop(p, c - Y * .084 * s, .181, .018, CORD, 24)
        end = c + .2164 * X * s - .084 * Y * s
        frame.sweep([end, end + Z * .209, end + Z * .596],
                    [.017, .017, .017], CORD, 8, 1)
        for z in (1.514, 1.537):
            frame.disk((end.x, end.y, z), Z, .026, .018, LEATHER if z < 1.52 else GOLD, 8)
        pivot("Lead" if s < 0 else "Tail", end + .596 * Z, "Frame")
    # Raise the fairleads over the actual tangencies on the barrel.
    plank(frame, (.246, .217, 1.329), (.067, .064, .419), OAK)
    plank(frame, (.246, .216, 1.576), (.591, .082, .082), TEAL)
    for s in SIDES:
        tip = c + .2164 * X * s - .084 * Y * s + .514 * Z
        strut(frame, (tip.x, .239, tip.z), tip + .045 * Y, .042, .046, STEEL)
        ring(frame, tip, Z, .061, .036, .048, GOLD, 14)


def peal_drive():
    frame = Part("Quayside oak cradle and guides", "Frame")
    _trestle(frame)
    pivot("Pinion", PIN, "Frame")
    crank = Part("Fourteen-tooth pinion and winding handle", "Pinion")
    _gear(crank, PIN, .19, 14, SEA)
    crank.disk(PIN - .091 * Y, Y, .031, .136, STEEL, 8)
    strut(crank, PIN - .137 * Y - .048 * Z, PIN - .137 * Y + .205 * Z, .049, .061, BRONZE)
    for h in (.0, .183):
        crank.disk(PIN - .142 * Y + h * Z, Y, .049, .051, GOLD, 10)
    end = PIN + .183 * Z
    crank.disk(end - .229 * Y, Y, .029, .183, OAK, 10)
    crank.disk(end - .32 * Y, Y, .038, .019, GOLD, 9)
    braid(crank, end - .184 * Y, end - .288 * Y, .028, .005, 6, LEATHER)
    pivot("Grip", end - .239 * Y, "Pinion")
    pivot("Drum", DRUM, "Frame")
    drum = Part("Twenty-eight-tooth bell drum", "Drum")
    _gear(drum, DRUM, .38, 28, PATINA)
    _spool(drum, frame)
