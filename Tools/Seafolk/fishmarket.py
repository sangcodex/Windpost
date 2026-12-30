"""Salt market stand. The fish crest and scalloped edging read above a moving crowd."""
from __future__ import annotations

from math import cos, pi, sin, tau

import geo
from geo import UP, V, Y, ball, beam, block, box, face, outline, pipe, place, ring, rod, turned
from nautical import TWINE, bucket, coil, disk, rivet, wrap
from palette import BRASS, BRONZE, CEDAR, GOLD, HONEY, OAK, OXIDE, PINE

from hardware import CANVAS, CLAY, INK, OIL, SEA, SHADE, SHELL, SUN, TEAL, emblem, lamp

SILVER = "Metal_b7d8cb"
RUST = "Paint_d86639"


def _fish(scales: str, fin: str) -> None:
    # Model along +X. Each fish rests on its side on the salt.
    profile = [(-.22, .009, .008), (-.157, .027, .019), (-.065, .065, .038),
               (.025, .077, .044), (.12, .051, .032), (.161, .029, .024), (.187, .005, .007)]
    with block("Split-tailed bream"):
        rings = [[V((x, r*cos(j*tau/12), h*sin(j*tau/12))) for j in range(12)] for x, r, h in profile]
        for k in range(6):
            for j in range(12):
                n = (j+1)%12
                tone = scales if j in (0, 1, 10, 11) else SHELL if 4 <= j <= 7 else SILVER
                face([rings[k][j], rings[k][n], rings[k+1][n], rings[k+1][j]], tone, True)
        face(rings[0][::-1], scales)
        face(rings[-1], SILVER)
        def fin_shape(verts: list[tuple[float, float]], z: float = -.006) -> None:
            geo.prism([(x, y, z) for x, y in verts], UP*.012, fin)
        fin_shape([(-.19, .003), (-.288, .074), (-.271, .009), (-.275, -.065), (-.192, -.003)])
        fin_shape([(.066, .059), (-.08, .102), (-.07, .059)])
        fin_shape([(.049, .028), (-.056, .023), (.024, .006)], .036)
        ball((.12, .013, .031), .014, GOLD)
        ball((.122, .013, .039), .009, INK)
        for j in range(4):
            ball((-.112+.027*j, .027, .028+.003*j), .004, SHELL, 6, 3)


def _tray(x: float, tone: str) -> None:
    with place((x, -.39, .847), rot=(.202, 0, 0)):
        with block("Salt tray", .005):
            box((0, 0, .022), (.566, .535, .044), CEDAR)
            box((0, 0, .041), (.541, .487, .032), "Stone_e3dac1")
            for sign in (-1, 1):
                box((.275*sign, 0, .057), (.028, .56, .116), PINE)
                box((0, .266*sign, .057), (.523, .031, .116), OAK)
        for k in range(3):
            with place((.036, (k-1)*.148, .087), rot=-.093+(k%2)*.14, scale=.923):
                _fish(tone, RUST if tone == SEA else INK)


def _counter() -> None:
    with block("Planed cedar", .007):
        for side in [-1, 1]:
            for y in (-.588, -.072):
                box((side*.923, y, .379), (.116, .116, .758), CEDAR)
                box((side*.923, y, .079), (.131, .131, .158), OXIDE)
            box((0, -.347+side*.307, .66), (1.97, .059, .108), SEA)
        box((0, -.351, .209), (1.846, .537, .072), OAK)
        for j in range(15):
            box(((j-7)*.114, -.599, .448), (.11, .032, .493), geo.pick(HONEY))
        for j in range(6):
            box((0, -.746+j*.136, .772), (2.193, .129, .073), geo.pick(HONEY))
        for x in (-.444, .162):
            box((x, -.233, .851), (.497, .064, .13), OAK)
        for j in range(3):
            box((0, -.674, .703+j*.022), (2.006, .022, .013), GOLD if j == 1 else INK)
    with block("Tide ledger"):
        for j in range(7):
            x = (j-3)*.069
            rod((x, -.656, .346), (x, -.656, .43+.053*sin((j-1)*.87)), .012, GOLD, 6)
        for side in (-1, 1):
            pipe([(side*(.35+j*.033), -.648, .395+.071*sin(pi*j/16)) for j in range(17)], .012, TWINE)
    _tray(-.444, SEA)
    _tray(.162, CLAY)
    bucket((.746, -.386, .811), .157, .241)
    with block("Counter weights"):
        for i, height in enumerate([.085, .111, .073]):
            p = V((-.903, -.607+.156*i, .816))
            turned(p, [(0, .061), (.014, .068), (height, .038)], BRONZE, 8)
            ring(p+UP*(height+.017), .026, .007, GOLD, Y, 10, 5)
    emblem((-.683, -.657, .442), .128)
    emblem((.683, -.657, .442), .128)


def _awning() -> None:
    def point(x: float, ix: int) -> V:
        y = -.983+.116*ix
        z = 2.067+.519*sin(ix*pi/16)+.048*cos(x*3.3)
        return V((x, y, z))
    with block("Stitched canopy"):
        for j in range(13):
            left, right = (j-6.5)*.214, (j-5.5)*.214
            tone = (TEAL, SHADE, TEAL, CANVAS)[j%4]
            for i in range(16):
                patch = [point(left, i), point(right, i), point(right, i+1), point(left, i+1)]
                face(patch, tone, True)
                face([v-UP*.014 for v in patch[::-1]], tone, True)
            pipe([point(left, i) for i in range(17)], .009, TWINE)
            for ix in [0, 16]:
                hem = [point(left+(right-left)*k/8, ix)-UP*(.111+.074*sin(pi*k/8)) for k in range(9)]
                geo.prism([point(left, ix), point(right, ix), *hem[::-1]], Y*.014, tone)
                pipe(hem, .011, SUN, 5)
                rivet((hem[4].x, hem[4].y-.009, hem[4].z+.049), -Y, .018, BRASS)
        pipe([point(1.391, i) for i in range(17)], .011, TWINE)
        for side in [-1, 1]:
            pipe([point(side*1.209, i)-UP*.063 for i in range(17)], .046, CEDAR)
            rod((-1.406, side*.922-.058, 2.036), (1.406, side*.922-.058, 2.036), .039, OAK)
    with block("Post bases"):
        for x in [-1.184, 1.184]:
            for y in [-.648, .66]:
                rod((x, y, 0), (x, y, 2.243 if y < 0 else 2.124), .073, CEDAR, 10)
                for z in [.117, .771, 1.798, 2.163 if y < 0 else 2.066]:
                    disk((x, y, z), UP, .082, .092, SEA)
                    disk((x, y, z+.043), UP, .084, .015, BRASS)
                beam((x, y, 1.792), (x, y*.411, 2.423), .093, OAK)
                wrap((x, y, 1.904), UP, .081, 4.6, .104, .012)
        rod((-1.205, .654, 1.632), (1.205, .654, 1.632), .039, OAK)
        for side in [-1, 1]:
            rod((side*1.179, -.655, 1.891), (side*.961, -.655, 1.891), .02, GOLD)
            ring((side*.967, -.655, 1.825), .066, .01, BRASS, Y, 14)
    for side, key in [(-1, "RightLight"), (1, "LeftLight")]:
        lamp(V((side*.967, -.655, 1.571)), key, OIL, .729)
    with block("Painted fish crest", .009):
        outline([(-.63, 2.126), (-.398, 2.281), (-.112, 2.319), (.31, 2.211), (.585, 2.323),
                 (.503, 2.123), (.598, 1.961), (.298, 2.02), (-.136, 1.939), (-.491, 2.021)],
                -1.053, .059, INK)
    with block("Crest details"):
        disk((-.414, -1.09, 2.139), Y, .06, .041, GOLD)
        disk((-.419, -1.117, 2.141), Y, .031, .019, SEA)
        for j in range(3):
            pipe([(.21+j*.072+.033*sin(k*pi/9), -1.088, 2.072+.011*k) for k in range(10)],
                 .009, SHELL)
    emblem((-.077, -1.108, 2.128), .156)


def booth() -> None:
    with place((0, .121, 0)):
        _counter()
        _awning()
        with block("Tally book and coils"):
            coil((.327, -.346, .246), .147, 3, TWINE, .013)
            for k in range(2):
                with place((-.451, -.274, .247+k*.067), rot=.073-k*.084):
                    box((0, 0, .031), (.317, .24, .049), CANVAS)
                    box((0, 0, .056), (.329, .249, .009), SEA)
                    box((0, 0, .005), (.329, .249, .009), INK)
                    box((.093, 0, .03), (.032, .254, .068), BRONZE)
        geo.locator("Seller", (0, .334, 0))
        geo.locator("Counter", (0, -.809, .903))
