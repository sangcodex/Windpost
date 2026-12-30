"""The pilot sits aft, looking ahead with both oars trailed for entry through a lock."""
from __future__ import annotations

from math import cos, pi, sin, tau

import bpy
import geo
from craft import Clinker
from geo import UP, V, X, Y, beam, block, box, pipe, ring, rod, sweep, turned
from nautical import HEMP, TWINE, cleat, coil, disk, rivet, wrap
from palette import BRASS, BRONZE, CEDAR, GOLD, HONEY, OAK, OXIDE, PINE

from hardware import HOPE, INK, JADE, OIL, SEA, SHELL, SKY, emblem, lamp


def _sweep(hull: Clinker, side: int) -> None:
    side_key = "L" if side > 0 else "R"
    center = hull.pt(side, .096, 1)+UP*.132
    with block("Forged rowlock"):
        disk(center-UP*.082, UP, .037, .128, OXIDE)
        disk(center-UP*.1, UP, .057, .025, BRASS)
        for offset in [-.046, .046]:
            rod(center+X*offset-UP*.028, center-UP*.079, .012, BRONZE, 7)
    with geo.pivot("Oar"+side_key, center):
        with block("Ash shaft and grip"):
            ring(center, .055, .01, GOLD, Y, 18, 6)
            turned(center, [(-.56, .019), (-.551, .027), (-.424, .026), (-.413, .033), (-.096, .037),
                            (.106, .039), (.82, .025), (1.041, .017)], PINE, 12, Y)
            wrap(center-Y*.483, Y, .026, 7, .115, .008, HEMP)
            disk(center-Y*.554, Y, .028, .017, BRASS)
            turned(center, [(-.098, .041), (.093, .042)], "Leather_693328", 10, Y)
            for offset in [-.099, .093]:
                disk(center+Y*offset, Y, .044, .019, GOLD)
        with block("Fan blade"):
            profiles = [(.88, .023, .023), (.962, .055, .022), (1.125, .086, .018),
                        (1.32, .089, .017), (1.356, .087, .017), (1.46, .067, .013), (1.483, .045, .011)]
            sections = [[center+Y*h+X*(w*cos(tau*i/12))-UP*(d*sin(tau*i/12))
                         for i in range(12)] for h, w, d in profiles]
            for j, color in enumerate([OAK, PINE, JADE, SHELL, SEA, BRASS]):
                sweep(sections[j:j+2], color, caps=False)
            geo.face(sections[0][::-1], OAK)
            geo.face(sections[-1], BRASS)
            pipe([center+Y*t+UP*.019 for t in [.917, 1.03, 1.25]], [.014, .01, .002], OAK)
    hand = geo.locator("Grip"+side_key, center-Y*.483)
    hand.parent = bpy.data.objects["WP_Oar"+side_key]
    hand.location -= center


def _benches(hull: Clinker) -> None:
    for key, y in [("Seat", .61), ("Passenger", -.535)]:
        with block("Split oak thwarts", .007, 2):
            for j in [-1, 0, 1]:
                along = y+j*.113
                w = hull.width(along/hull.half, .94)-.055
                box((0, along, .369), (w*2, .108, .055), HONEY[j+1])
                with block("Rose head bolts"):
                    for side in [-1, 1]:
                        rivet((side*(w-.028), along, .396), UP, .011, BRONZE)
            for side in (-1, 1):
                beam((side*.217, y, .011), (side*.424, y, .349), .044, CEDAR, .063)
        with block("Oilcloth seat pad", .013, 2):
            box((0, y, .416), (.521, .292, .039), "Fabric_287576")
        with block("Pad bolster"):
            for side in [-1, 1]:
                rod((.223*side, y-.145, .437), (.223*side, y+.145, .437), .0045, SHELL, 5)
                rod((.204*side, y-.145, .437), (.204*side, y+.145, .437), .003, JADE, 5)
        geo.locator(key, (0, y, .436))


def _bow_badge(hull: Clinker) -> None:
    for side in (-1, 1):
        with block("Seven lanterns and feathering"):
            for j in range(-3, 4):
                t = j*.083-.18
                center = hull.pt(side, t, .877, .038)
                u = (hull.pt(side, t+.012, .877)-hull.pt(side, t-.012, .877)).normalized()
                r = .048 if not j else .022
                pts = [center-UP*r, center+u*r*.67, center+UP*r, center-u*r*.67]
                geo.prism(pts, X*side*.004, GOLD)
                if not j:
                    geo.prism([center.lerp(p, .64)+X*side*.006 for p in pts], X*side*.005, SKY)
            for offset in [0, .041]:
                pts = [hull.pt(side, -.95+.39*j/15, .727+offset+.059*sin(pi*j/15), .039)
                       for j in range(16)]
                pipe(pts, [.005+.004*sin(pi*j/15) for j in range(16)], SHELL, 5)


def _sole(hull: Clinker) -> None:
    """Fit the buried bilge beneath every plank so water never shows between them."""
    z = .104
    with block("Inner watertight lining"):
        for j in range(60):
            cross = []
            for i in (j, j+1):
                t = -.786+1.699*i/60
                h = max(.088, hull.bottom(t)+.079)
                u = (((h-hull.bottom(t))/(hull.free(t)-hull.bottom(t))-.059)/.941)**(1/1.22)
                width = hull.width(t, u)-.011
                cross.append((V((-width, t*hull.half, h)), V((width, t*hull.half, h))))
            geo.face([*cross[0], *cross[1][::-1]], CEDAR)
    hull.floor(z, .114, -.744, .84)
    with block("Kicking boards", .006):
        for y in [.139, -1.005]:
            box((0, y, z+.028), (.403, .061, .062), OAK)


def yawl() -> None:
    hull = Clinker(False)
    hull.half = 1.79
    hull.radius = .632
    hull.height = .453
    hull.draft = .248
    hull.boards = ["Wood_472d24", "Paint_703c2d", "Paint_904128", INK, SEA, JADE, SHELL, SEA]
    hull.shell()
    hull.trim()
    hull.frames()
    hull.stern()
    hull.bow()
    _sole(hull)
    with block("Heel plate and sweep rests"):
        pipe([(0, -1.61, -.114), (0, -1.482, -.125), (0, -1.28, -.133)], [.056, .051, .009], OXIDE)
        for side in [-1, 1]:
            p = hull.pt(side, .658, 1)
            beam(p, (side*.626, p.y, .541), .053, CEDAR)
            disk((side*.626, p.y, .548), UP, .051, .023, BRASS)
    _benches(hull)
    _bow_badge(hull)
    for side in [-1, 1]:
        _sweep(hull, side)
    with block("Butterfly brackets", .005):
        for y, z in [(-1.425, .597), (1.57, .522)]:
            for s in (-1, 1):
                beam((.161*s, y, z-.04), (.048*s, y, z+.115), .028, BRASS)
            box((0, y, z+.035), (.093, .098, .148), CEDAR)
    lamp(V((0, -1.425, .86)), "BowLight", OIL, .79)
    lamp(V((0, 1.57, .79)), "SternLight", HOPE, .73)
    with block("Hawser and lead"):
        coil((-.088, 1.09, .107), .132, 3.6, TWINE, .013, 1.13, .215, .027)
        pipe([(.061, 1.106, .117), (.17, 1.11, .145), (.22, 1.24, .33),
              (.18, 1.46, .579), (.085, 1.584, .635)], .014, TWINE)
    cleat((0, -1.314, .552), 0, .54)
    emblem((0, 1.836, .37), .116, pi)
    geo.locator("Painter", (0, -1.898, hull.free(-1)-.22))
