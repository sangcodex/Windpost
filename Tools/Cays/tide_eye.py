"""A wave-cut basalt eye with a sunken path, algal drifts and six sister shells."""
from __future__ import annotations

from math import pi, sin
from random import Random

import geo
from cays import BED, CAUSEWAY, DECK, SHELL
from geo import FRONT, UP, V, X, Y, ball, block, box, pipe, place
from nautical import HEMP
from palette import BRASS, OXIDE
from shell import colony, scallop
from shore import AQUA, KELP, LIGHT, MOSS, ROCK, SEAM, WET, bluff, steps, strand, tuft

# (inner edge x, inner height, outer edge x, outer height, half depth)
SLICES = [
    (-1.288, BED, -3.169, BED, 1.19), (-1.163, -.281, -3.124, -.239, 1.216),
    (-1.288, .329, -3.412, .693, 1.041), (-1.392, .861, -3.15, 1.663, .978),
    (-1.163, 1.493, -3.574, 2.479, .938), (-.864, 1.812, -2.93, 3.621, 1.045),
    (-.326, 2.024, -1.801, 3.396, 1.113), (.264, 1.941, -.733, 3.302, .811),
    (.782, 1.729, .414, 2.742, .842), (1.108, 1.474, 1.397, 2.883, .889),
    (1.223, 1.055, 2.558, 2.256, 1.19), (1.273, .47, 2.965, 1.586, 1.323),
    (1.117, .041, 3.231, .601, 1.118), (1.248, -.591, 3.029, -.443, 1.236),
    (1.276, BED, 3.39, BED, 1.167)
]


RIM = [(.0, -.407), (.201, -.966), (.476, -1.09), (.823, -.882),
           (1., -.449), (.962, .283), (.841, .902), (.502, 1.01), (.219, .791), (.018, .364)]


def _ledge(i: int, j: int) -> V:
    x, z, a, b, depth = SLICES[i]
    u, v = RIM[j]
    return V(((1-u)*x+u*a, v*depth+.074*sin(i*.883+v), (1-u)*z+u*b))


def _tunnel() -> None:
    n = len(RIM)
    with block("Vault of the tide eye"):
        for i in range(len(SLICES)):
            geo.buf.points([_ledge(i, j) for j in range(n)])
        geo.buf.face(range(n), SEAM)
        for i in range(len(SLICES)-1):
            for j in range(n):
                k = (j+1)%n
                p, q = i*n+j, i*n+k
                hue = WET[(i+j)%5] if j == 9 or i < 2 or i >= 12 else ROCK[(i+3*j)%7]
                if 4 <= i <= 9 and j in [3, 4]:
                    hue = LIGHT[i%6]
                geo.buf.face((p, p+n, q+n, q), hue)
        end = (len(SLICES)-1)*n
        geo.buf.face(range(end+n-1, end-1, -1), SEAM)


def _fragments() -> None:
    strand([(-2.93, -.74, 1.613, .724, 1.071, True), (-2.24, -1.163, .946, .876, .93, False),
            (-2.338, -2.121, .163, .896, .736, True), (-1.54, -1.992, -.063, .537, .651, False),
            (-1.816, -2.656, -.117, .478, .76, False), (-3.231, .729, 1.217, .532, .841, True),
            (-2.096, 1.669, .773, 1.107, .866, False), (-1.911, 2.456, .181, .75, .763, True),
            (2.779, 1.37, 1.599, .973, .754, False), (2.51, .616, 2.454, .791, .755, True),
            (2.41, -1.158, 1.23, .855, .831, True), (2.891, -1.821, .496, .912, .666, False),
            (1.757, -1.691, .277, .731, 1.039, True), (1.362, -2.129, -.042, .49, .631, False),
            (2.29, 1.997, .215, .712, .821, True), (1.853, 2.869, -.153, .899, .838, False),
            (-.977, 3.332, .104, .614, .611, False)], 328)
    bluff((-2.43, -.027), 3.713, (.798, .745), 2.563, 468, meadow=True)
    bluff((-2.928, .2), 4.136, (.454, .517), 3.274, 479, meadow=True)
    bluff((-1.715, .076), 3.388, (.732, .717), 2.813, 438, meadow=True)
    bluff((1.439, -.13), 2.763, (.795, .792), 2.031, 401, meadow=True)
    bluff((1.959, -.311), 3.142, (.399, .469), 2.071, 408, meadow=False)


def _drapes() -> None:
    rng = Random(395)
    for i in range(5, 10):
        with block("Crown of thrift"):
            for n in range(5):
                t, u = n*.2, (n+1)*.2
                a, b = [_ledge(i, 4).lerp(_ledge(i+1, 4), v) for v in [t, u]]
                c, d = [_ledge(i, 3).lerp(_ledge(i+1, 3), v) for v in [t, u]]
                delta = UP*(.21+.035*sin(i+n*1.3))+FRONT*.079
                geo.prism([a-UP*.114, b-UP*.114, d-UP*.114, c-UP*.114], delta, MOSS[(i+n//3)%5])
                tip = _ledge(i, 2).lerp(_ledge(i+1, 2), .5*(t+u))
                mid = c.lerp(d, .5)
                p = mid.lerp(tip, .254+.214*sin(i*2+n*4.66))
                spread = FRONT*.16+UP*.079
                geo.prism([c-Y*.026-UP*.02, d-Y*.026-UP*.02, p+Y*.063-UP*.042], spread, MOSS[(i+n//3)%5])
        for k in [.189, .629, .873]:
            point = _ledge(i, 4).lerp(_ledge(i+1, 4), k)-UP*.037+FRONT*.09
            with block("Heather tussock"):
                ball(point-UP*.046, (.245, .104), MOSS[i%5], 9, 4)
            tuft(point, i*21+int(8*k), rng.uniform(.534, 1.32))
        with block("Overhanging samphire"):
            for k in range(3 if geo.far else 8):
                t = rng.uniform(.079, .954)
                a, b = [_ledge(i, n).lerp(_ledge(i+1, n), t) for n in [3, 2]]
                foot = a.lerp(b, rng.uniform(.226, .721))
                length = min(rng.uniform(.221, .651), foot.z-1.819)
                tip = V((foot.x+.113*sin(k*4.19), b.y-.171, foot.z-length))
                neck = V((foot.x, b.y-.124, foot.z+.019))
                bend = neck.lerp(tip, .51)-X*.069
                root = a.lerp(foot, .614)+Y*.084
                pipe([root, neck, bend, tip], [.041, .026, .018, .007], rng.choice(MOSS), 6)
                if not geo.far:
                    for j in range(8):
                        row = (j%4)*.224+.061
                        stem = neck.lerp(bend, row) if j < 4 else bend.lerp(tip, row)
                        off = X*(.041 if j%2 else -.041)
                        tint = rng.choice(KELP if j > 3 else MOSS)
                        ball(stem+FRONT*.013+off, (.046, .082), tint, 6, 3, off*22-UP)
                else:
                    ball(bend, (.068, .116), rng.choice(KELP), 6, 3)


def _passage() -> None:
    with block("Sunken basalt sill"):
        box((0, -.733, (CAUSEWAY+BED-.015)/2), (1.99, 4.126, CAUSEWAY-BED-.015), WET[1])
        box((0, 1.493, (BED-.083)/2), (2., .439, -.083-BED), WET[4])
        box((0, 2.729, (BED+.166)/2), (2.483, 2.046, .166-BED), WET[2])
    with block("Water scored flagstones", .016):
        for j in range(10):
            for s in (-1, 1):
                p = V((s*.509, -2.594+.41*j, CAUSEWAY-.097))
                box(p, (1.012, .407, .194), ROCK[(j+s*2)%7])
        box((0, 1.499, -.116), (2.051, .414, .172), ROCK[3])
        for j in range(4):
            for s in [-1, 1]:
                box((s*.63, 1.964+j*.516, DECK-.102), (1.251, .512, .204), LIGHT[(j+s)%6])
    steps(start=5)
    with place((0, SHELL, DECK)):
        scallop()
    geo.locator("LowMark", (0, -.777, CAUSEWAY))
    geo.locator("Shelf", (0, 2.16, DECK))
    with block("Watermark in the rock"):
        for s in [-1, 1]:
            for i in range(13):
                p = V((s*(.839+.029*sin(1.64*i)), -2.63+i*.318, CAUSEWAY+.003))
                if not geo.far:
                    ball(p, (.043, .017), AQUA if i%3 == 0 else KELP[3], 7, 4)
                    for k in (-1, 1):
                        ball(p+.061*X*k+Y*.042, .018, AQUA if i%2 else KELP[0], 6, 3)
            for j in range(4):
                p = X*s*1.061+Y*(2.094+.399*j)+UP*DECK
                ball(p, (.117, .061), ROCK[j], 9, 4)
                ball(p+Y*.131+X*s*.023, (.067, .056), AQUA, 8, 4)
    for j, (x, y, z, k) in enumerate([
        (-2.264, -1.232, .948, .653), (-1.587, -2.016, -.046, .449),
        (-1.891, -2.691, -.123, .386), (1.329, -2.089, -.046, .368),
        (2.931, -1.761, .491, .624), (2.032, 1.78, .21, .482)
    ]):
        colony(V((x, y, z)), k, .713*sin(j*5))
    for j, y in enumerate([-.512, -1.101, -2.333, 2.881, 3.446]):
        for s in (-1, 1):
            tuft(((.923 if y < 2 else 1.034)*s, y, CAUSEWAY if y < 2 else DECK), j*24+s, .75, shore=True)


def _tide_beads() -> None:
    with block("Seed pearls in the seams"):
        rng = Random(6222)
        for i in [1, 2, 3, 4, 6, 9, 10, 11, 12]:
            for _ in range(2 if geo.far else 8):
                t, u = rng.uniform(.036, .934), rng.uniform(.011, .59)
                a = _ledge(i, 0).lerp(_ledge(i, 1), u)
                b = _ledge(i+1, 0).lerp(_ledge(i+1, 1), u)
                p = a.lerp(b, t)
                r = rng.uniform(.041, .091)
                ball(p, (r, r*.8), rng.choice(KELP), 7, 4)
                if rng.random() < .61:
                    ball(p+FRONT*r*.763, r*.456, AQUA, 7, 4)
                    if not geo.far:
                        for s in [-1, 1]:
                            ball(p+FRONT*r*.69+X*s*r*.479+UP*.021, r*.261, AQUA, 6, 3)
    if not geo.far:
        with block("Drift strands"):
            for i in range(7):
                p = V((-1.866+i*.151, -.912, 2.311+.047*i))
                q = p+V((.019, -.182, -.371-.233*sin(pi*i/6)))
                pipe([p+Y*.497, p, q], .018, HEMP, 7)
                geo.ring(q, .066, .013, BRASS, FRONT, 12)
                ball(q-UP*.072, (.051, .071), OXIDE, 7, 4)
                ball(q-UP*.126, .031, AQUA, 7, 4)


def grotto() -> None:
    _tunnel()
    _fragments()
    _drapes()
    _passage()
    _tide_beads()
