"""Intertidal geology, coastal plants and the eight rises from a swimmer's foot level."""
from __future__ import annotations

from math import cos, sin, tau
from random import Random

import geo
from cays import ACCESS, BED, LANDING, STEP, TOP, TREAD
from geo import FRONT, UP, V, X, Y, ball, beam, block, box, colors, pipe, place, rod
from nautical import HEMP, rivet
from palette import BRONZE, CEDAR, OAK, PINE

WET = colors("Stone", "3e5158 434355 474c5c 4a5460 345155")
ROCK = colors("Stone", "6e737d 766e71 7b7d83 7a7773 536372 666771 636776")
LIGHT = colors("Stone", "c3aea1 b9aca1 bba69a c8b5a3 978f8b b2927d")
SALT = colors("Stone", "dbcbb7 dac4a4 e5d4bd d8c9b5 e5dfc9")
MOSS = colors("Moss", "4d793f 649242 7ea64b 6b9448 86a64f")
RUSH = colors("Grass", "9eb150 a3b548 699741 94b159 d3be6e")
KELP = colors("Leaf", "4f8977 38967f 447257 579a68")
HONEYSUCKLE = colors("Flower", "f99f44 ffecc3 f5ba49 fdc375")
SEAM = "Stone_3E434C"
OYSTER = "Ceramic_d9c5aa"
VIOLET = "Ceramic_766287"
CORAL = "Ceramic_b45743"
AQUA = "Glow_75fbca"
INK = "Paint_1a3940"
AUBURN = "Paint_ae3a27"
PATINA = "Metal_39867b"


def bluff(pos: tuple[float, float], top: float, widths: tuple[float, float], bottom: float,
          seed: int, *, meadow: bool = False, submerged: bool = False) -> None:
    """Cut a tilted, faceted ledge from seven unequal strata, with a flat grass cap."""
    x, y = pos
    a, b = widths
    rnd = Random(seed)
    # Keep the boulder silhouette fixed across mesh swaps, including the waterline.
    n = 12
    angles = [(i+rnd.uniform(.1, .4))*tau/n for i in range(n)]
    profile = [rnd.uniform(.831, 1.08) for _ in angles]
    slope = V((rnd.uniform(-.27, .27)*a, rnd.uniform(-.24, .24)*b, 0))
    thick = min(.48, (top-bottom)*.26)
    strata = [(bottom, 1.13, 0), (top-thick*2.5, 1., .12), (top-thick*1.34, .897, -.12),
              (top-thick, 1.045, -.1), (top-thick*.26, .931, .13), (top, .765, 0)]
    if meadow:
        strata.append((top+.07, .684, 0))
    with block("Jointed basalt"):
        base = len(geo.buf.vertices)
        for z, r, t in strata:
            pts = []
            pivot = slope*min(1., (top-z)/thick/1.47)
            for h, s in zip(angles, profile):
                k = r*s*rnd.uniform(.975, 1.025)
                pts.append(pivot+V((x+a*k*cos(h), y+b*k*sin(h), z+thick*t*sin(h+.7))))
            geo.buf.points(pts)
        geo.buf.face(range(base+n-1, base-1, -1), SEAM)
        for i in range(len(strata)-1):
            for j in range(n):
                u, v = base+i*n+j, base+i*n+(j+1)%n
                tones = MOSS if i == 5 else WET if submerged or i < 2 else LIGHT if i == 4 else ROCK
                hue = tones[(i+j//2+seed)%len(tones)]
                geo.buf.face((u, v, v+n, u+n), hue)
        end = base+n*(len(strata)-1)
        geo.buf.face(range(end, end+n), MOSS[seed%5] if meadow else WET[0] if submerged else LIGHT[seed%6])
        top_ring = [V(q) for q in geo.buf.vertices[end:end+n]]
    if meadow and not geo.far:
        with block("Lichen clasp"):
            for j in range(2, n, 3):
                lip = top_ring[j]
                reach = (lip-V((x, y, top+.07)))
                for i in range(3):
                    p = lip.lerp(top_ring[j-1], .33*i)
                    low = p+reach*.422+slope*.59-UP*rnd.uniform(.117, .38)
                    pipe([p-UP*.014, p+reach*.258-UP*.078, low], [.068, .062, .013], rnd.choice(MOSS), 6)
    if meadow:
        for j in range(3 if not geo.far else 1):
            origin = (x+rnd.uniform(-.3, .3)*a, y+rnd.uniform(-.28, .28)*b, top+.046)
            tuft(origin, seed*10+j, min(1.42, a*1.79, b*1.84)*(.7+.159*(seed%3)))
    if not geo.far and not meadow and -.3 < top < .91:
        for j in range(4):
            p = V((x+rnd.uniform(-.35, .35)*a, y+rnd.uniform(-.37, .37)*b, top))
            with block("Limpets"):
                ball(p, (.054, .037), OYSTER if j%2 else VIOLET, 6, 3)
                ball(p+X*.042-Y*.038, (.036, .029), CORAL, 6, 3)


def tuft(point: tuple, seed: int, size: float = 1., *, shore: bool = False) -> None:
    rnd = Random(seed)
    leaves = KELP if shore else RUSH
    with place(point, scale=size), block("Saltwort" if shore else "Wind combed sedge"):
        for j in range(6 if geo.far else 13):
            a = tau*j/13
            u = X*cos(a)+Y*sin(a)
            root = u*rnd.uniform(.02, .132)-UP*.018
            tip = root+u*rnd.uniform(.12, .215)+UP*rnd.uniform(.137, .355)+X*.149
            middle = root.lerp(tip, .56)+UP*.086-X*.04
            w = u.cross(UP)*(.081 if shore else .051)
            rows = [[p+w*s, p+UP*.011*s, p-w*s, p-UP*.008*s]
                    for p, s in [(root, .34), (middle, 1.), (tip, .071)]]
            geo.sweep(rows, rnd.choice(leaves), reverse=True)
        if not shore and not geo.far:
            for _ in range(3):
                p = V((rnd.uniform(-.1, .17), rnd.uniform(-.14, .14), -.015))
                q = p+X*.214+UP*rnd.uniform(.28, .475)
                pipe([p, p.lerp(q, .64)-X*.066, q], .008, RUSH[2], 5)
                ball(q, (.027, .067), rnd.choice(HONEYSUCKLE), 6, 3, X*.7+UP)


def strand(rocks: list[tuple], seed: int, submerged: bool = False) -> None:
    for j, (x, y, top, a, b, grass) in enumerate(rocks):
        bluff((x, y), top, (a, b), BED, seed+j, meadow=grass, submerged=submerged)


def steps(*, wood: bool = False, start: int = 1) -> None:
    """Unity +Z walkway faces Blender -Y. The first riser lands on the apron at Y=.60."""
    half = ACCESS/2
    with block("Beach steps", .012):
        for n in range(start, 9):
            y, top = -(LANDING+TREAD*(n-.5)), TOP-n*STEP
            mat = [OAK, CEDAR, PINE][n%3] if wood else LIGHT[n%6]
            if wood:
                box((0, y, top-.067), (ACCESS, TREAD-.004, .134), mat)
                box((0, y+.103, top-.136), (ACCESS-.061, .082, .284), CEDAR)
            else:
                box((0, y, (top+BED-.107)/2), (ACCESS, TREAD-.003, top-BED-.107), WET[1])
                box((0, y, top-.071), (ACCESS+.016, TREAD-.004, .142), mat)
    with block("Step edges"):
        for sign in (-1, 1):
            if wood:
                beam((sign*.699, -1.43, .375), (sign*.699, -4.042, -1.435), .177, CEDAR)
            for n in range(start, 9):
                y, h = -(LANDING+TREAD*(n-.5)), TOP-n*STEP
                if not geo.far:
                    rivet((sign*.695, y, h+.001), UP, .023, BRONZE)
                    box((sign*.739, y-.102, h+.003), (.143, .023, .008), OYSTER)
            if wood:
                for d in [2.17, 3.76]:
                    z = .351-(d-1.43)*.69
                    rod((sign*.697, -d, BED), (sign*.697, -d, z), .094, CEDAR, 8)
                    if not geo.far:
                        geo.ring((sign*.697, -d, z-.18), .095, .019, HEMP, UP, 13, 6)
    geo.locator("Approach", (0, -2.35, TOP-3*STEP if start == 1 else TOP-4*STEP))


def landing_post(p: V, top: float, hue: str = AUBURN) -> None:
    with block("Port side tide gauge", .008):
        box(p+UP*((top+BED)/2), (.136, .136, top-BED), CEDAR)
        box(p+UP*(top-.17), (.148, .148, .256), hue)
        box(p+UP*(top-.023), (.156, .156, .04), OYSTER)
    if geo.far:
        return
    with block("Storm and spring records"):
        for i in range(-3, 6):
            box(p+FRONT*.071+UP*(.1*i), (.108 if not i%3 else .064, .012, .019), OYSTER)
        for i in range(3):
            geo.ring(p+UP*(top-.365-.026*i), .092, .016, HEMP, UP, 14)
