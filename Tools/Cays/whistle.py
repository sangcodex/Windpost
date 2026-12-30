"""The last foghorn on the inbound route. Its six stopped pipes surround one live reed."""
from __future__ import annotations

from math import cos, pi, sin, tau
from random import Random

import geo
from cays import CROWN, REED, TOP
from geo import FRONT, UP, V, X, Y, beam, block, box, outline, pipe, place, ring, rod, turned
from hardware import emblem
from nautical import disk, rivet
from palette import BRASS, BRONZE, CEDAR, DARK_GOLD, ESPRESSO, GOLD, OXIDE, PATINA
from shore import AUBURN, BED, INK, ROCK, SALT, SEAM, WET, landing_post, steps, strand

SOUND = "Glow_f5ad44"
BLUE = "Paint_206375"
CROWN_OXIDE = "Metal_3d8980"
DARK = "Metal_172930"
RUST = "Metal_a25132"


def _quay() -> None:
    strand([(0, .78, .408, 2.03, 2., False), (1.936, .971, .923, .71, .873, True),
            (-1.926, 1.53, 1.286, .798, .818, True), (1.985, -.385, .733, .767, .69, True),
            (-1.957, -.236, .712, .719, 1., True), (-1.728, -1.103, .437, .532, .545, True),
            (1.975, -1.235, .315, .552, .624, False), (-2.642, .561, .23, .735, .696, False),
            (2.641, .748, .079, .607, .71, False), (1.359, 2.417, .439, .594, .521, True),
            (-.512, 2.468, .375, .89, .754, False), (-2.456, -1.684, -.069, .6, .479, False),
            (2.46, -1.854, -.265, .54, .425, False)], 175)
    with block("Quay plinth"):
        box((0, -.913, (BED+.483)/2), (3.04, 1.361, .483-BED), WET[2])
        box((0, -.928, .417), (3.067, 1.346, .227), SEAM)
    with block("Quay courses", .011):
        for j in range(3):
            for i in range(-2, 3):
                box((.622*i, -.473-j*.451, TOP-.062), (.615, .445, .124), SALT[(i+j)%5])
        for s in [-1, 1]:
            beam((s*1.382, -.295, .631), (s*1.382, -1.639, .631), .139, CEDAR)
    for s in [-1, 1]:
        landing_post(X*(1.171*s)-Y*1.585, 1.19, AUBURN if s < 0 else BLUE)
    steps()


def _drum() -> None:
    with block("Salt damp mortar"):
        turned((0, 0, 0), [(.166, 1.109), (.609, 1.106), (1.768, .902)], SEAM, 24, smooth=False)
        turned((0, 0, 0), [(1.764, .931), (1.835, .946), (1.897, .903)], OXIDE, 24)
        turned((0, 0, 0), [(1.866, .713), (2.18, .713), (2.273, .545),
                            (3.381, .536), (3.505, .684)], BLUE, 24)
        for z, r in [(1.891, .754), (2.114, .741), (2.267, .614), (3.324, .597), (3.479, .687)]:
            disk(UP*z, UP, r, .052, BRASS, 24)
    with block("Wind worn voussoirs", .011):
        for layer in range(6):
            count = 10 if geo.far else 16
            h = .479+.214*layer
            outer = 1.176-.035*layer
            for j in range(count):
                a = (j+.5*(layer%2))*tau/count
                corners = [V((r*cos(t), r*sin(t), h)) for r, t in
                           [(outer-.219, a+.011), (outer, a+.011), (outer, a+tau/count-.011),
                            (outer-.219, a+tau/count-.011)]]
                tone = SALT[(j*3+layer)%5] if layer or j%2 else ROCK[j%7]
                geo.prism(corners, UP*.205, tone)
    if not geo.far:
        rng = Random(275)
        with block("Condensate trails and studs"):
            for j in range(16):
                v = X*cos(j*tau/16)+Y*sin(j*tau/16)
                rivet(v*.726+UP*1.917, UP, .027, BRONZE)
                rivet(v*.707+UP*2.006, v, .028, GOLD)
                for k in range(3):
                    h = 1.771-k*.093
                    p = v*(.944+(1.78-h)*.16)+UP*h
                    rod(p, p+.091*v-UP*.112, .014, PATINA[(j+k)%8], 5, .008)
            for i in range(21):
                with place(rot=rng.uniform(0, tau)):
                    for j in range(4):
                        h = rng.uniform(2.31, 3.27)
                        p = X*rng.uniform(-.056, .056)+UP*h
                        geo.ball(p+FRONT*.533, (rng.uniform(.018, .042), .011), rng.choice(PATINA), 8, 4, Y)
                        rod(p+FRONT*.536, p+FRONT*.536-UP*rng.uniform(.034, .107),
                            .014, rng.choice(PATINA), 5, .004)
            for i in [-5, -3, -2, 2, 3, 5, 7, 9]:
                with place(rot=pi*i/8):
                    for j in range(6):
                        h = rng.uniform(.521, 1.022)
                        p = FRONT*(1.141-.153*(h-.654))+UP*h+X*rng.uniform(-.145, .145)
                        geo.ball(p, (rng.uniform(.021, .054), .028), rng.choice(SALT), 7, 3, FRONT)


def _reed_bank() -> None:
    with block("Six stopped bronze pipes"):
        for j in range(6):
            angle = (j-2.5)*.367
            face = X*sin(angle)-Y*cos(angle)
            origin = face*.728
            peak = 2.626+.247*(j%2)+.221*cos(angle*3.)
            pipe([origin*.59+UP*2.012, origin+UP*2.012, origin*1.035+UP*2.124,
                  origin*1.031+UP*(peak-.036), origin*.911+UP*peak, origin*.59+UP*peak],
                 .076, RUST if j in (0, 4) else BRASS, 11)
            for h in (2.173, peak-.19):
                disk(origin*1.031+UP*h, UP, .093, .047, OXIDE, 12)
            if not geo.far:
                disk(origin*1.031+UP*(peak-.145), UP, .089, .026, GOLD, 12)
                disk(origin*1.137+UP*(peak-.099), face, .051, .027, BRONZE, 9)
                disk(origin*1.158+UP*(peak-.099), face, .041, .023, DARK, 9)
    with block("Pressure reservoir and service ladder"):
        for sign in (-1, 1):
            p = X*.241*sign+Y*.802
            rod(p+UP*1.693, p+UP*3.436, .041, BRONZE)
            for z in [2., 3.291]:
                rod(p+UP*z, p-Y*.379+UP*z, .039, OXIDE)
        for j in range(6):
            h = 1.877+.261*j
            rod((-.257, .798, h), (.257, .798, h), .031, BRASS)
        for j in [-1, 1]:
            p = X*.609*j+Y*.247
            turned(p, [(1.899, .095), (2.053, .178), (2.93, .178), (3.003, .162), (3.062, .057)],
                   PATINA[5], 12)
            for z in (2.139, 2.86):
                disk(p+UP*z, UP, .185, .051, BRONZE, 12)
            pipe([p+UP*3.051, p+UP*3.155, p*.71+UP*3.308], .056, BRASS)


def _recorder() -> None:
    with block("Signal number and pull stop", .007):
        box((0, -1.061, 1.167), (.891, .182, 1.004), CEDAR)
        for i in [-1, 0, 1]:
            box((.273*i, -1.166, 1.172), (.265, .052, .927), BLUE)
        for x in (-.412, .412):
            box((x, -1.184, 1.172), (.061, .066, 1.004), BRONZE)
        for h in (.703, 1.633):
            box((0, -1.184, h), (.912, .072, .075), BRASS)
    with block("Surviving reed"):
        turned((0, -1.185, 1.282), [(0, .195), (.052, .177), (.094, .116), (.173, .095),
                                    (.225, .146), (.26, .226)], DARK_GOLD, 24, FRONT)
        disk((0, -1.442, 1.282), FRONT, .206, .014, DARK, 24)
        ring((0, -1.451, 1.282), .223, .02, GOLD, FRONT, 22)
        ring((0, -1.456, 1.282), .128, .011, BRASS, FRONT, 18)
        if not geo.far:
            for i in range(-4, 5):
                x = .039*i
                h = (.194**2-x*x)**.5
                rod((x, -1.454, 1.282-h), (x, -1.454, 1.282+h), .007, BRONZE)
            for x in (-.412, .412):
                for z in [.724, .974, 1.365, 1.611]:
                    rivet((x, -1.218, z), FRONT, .022, GOLD)
        for sign in [-1, 1]:
            pipe([(.492*sign, -.913, .796), (.587*sign, -1.016, .932), (.588*sign, -.971, 1.816),
                  (.546*sign, -.876, 1.971), (.316*sign, -.565, 2.036)], .055, PATINA[1], 9)
            for h in [1.062, 1.688]:
                disk((.588*sign, -.99, h), UP, .084, .053, BRASS)
    with geo.pivot("Echo", (0, -1.469, 1.282)), block("Record lamp"):
        disk((0, -1.462, 1.282), FRONT, .076, .044, SOUND, 13)
    if not geo.far:
        emblem((0, -1.195, .909), .123)


def _cowl() -> None:
    with geo.pivot("Cowl", UP*CROWN), place(UP*CROWN):
        with block("Turning sound box"):
            turned((0, 0, 0), [(-.036, .482), (.061, .626), (.129, .664), (.209, .513),
                                (.632, .527), (.732, .621)], INK, 24)
            for h, r in [(.058, .645), (.163, .599), (.612, .531)]:
                disk(UP*h, UP, r, .048, BRASS, 24)
            for s in (-1, 1):
                with place((s*.294, -.267, .411), rot=(.066, 0, s*.327)):
                    turned((0, 0, 0), [(0, .173), (.181, .148), (.387, .106), (.643, .127), (.803, .177),
                                        (1.033, .286), (1.143, .345), (1.192, .377)], BRASS, 20, FRONT, caps=False)
                    turned((0, 0, 0), [(1.205, .361), (.942, .193), (.682, .094), (.456, .062)],
                           DARK, 20, FRONT, caps=False)
                    disk(FRONT*.468, FRONT, .077, .033, ESPRESSO, 12)
                    for d, r, w, c in [(.243, .142, .026, OXIDE), (.566, .126, .026, OXIDE),
                                       (.822, .193, .022, RUST), (1.19, .372, .029, GOLD)]:
                        ring(FRONT*d, r, w, c, FRONT, 20)
                    if not geo.far:
                        for j in range(7):
                            a = j*tau/7
                            u = X*cos(a)+UP*sin(a)
                            pipe([u*r+FRONT*t for t, r in [(.558, .12), (.807, .181),
                                  (1.033, .291), (1.169, .36)]], .009, PATINA[3], 5)
            for s in [-1, 1]:
                rod((s*.209, .392, .344), (s*.203, 1.198, .344), .052, BRONZE)
            rod((-.241, .826, .344), (.241, .826, .344), .066, BRASS)
            with place((0, .923, .372), rot=pi/2):
                outline([(-.366, -.029), (.326, -.192), (.209, .061), (.486, .287),
                         (.14, .184), (-.504, .283)], .0, .065, AUBURN)
                beam((-.498, 0, 0), (.461, 0, 0), .052, GOLD)
        with block("Verdigris scale hood"):
            turned((0, 0, 0), [(.623, .519), (.741, .976), (.776, .98), (.827, .835),
                                (1.14, .504), (1.202, .185), (1.324, .067)], CROWN_OXIDE, 24, smooth=False)
            for i in range(12):
                u = X*cos(i*pi/6)+Y*sin(i*pi/6)
                pipe([u*r+UP*z for r, z in [(.986, .77), (.85, .829), (.51, 1.147), (.174, 1.22)]],
                     .021, PATINA[i%8] if i%3 else BRASS, 6)
            ring(UP*.756, .981, .043, DARK_GOLD, UP, 24)
            rod(UP*1.213, UP*1.671, .067, BRONZE)
            geo.ball(UP*1.31, .146, BRASS, 13, 6)
            geo.ball(UP*1.649, .124, CROWN_OXIDE, 12, 6)
            for j in range(4):
                v = X*cos(j*pi/2)+Y*sin(j*pi/2)
                rod(v*.486+UP*1.086, v*.893+UP*1.082, .025, BRONZE)
                geo.ball(v*.93+UP*1.087, .069, GOLD)
    with geo.pivot("Vane", UP*(CROWN+1.668)), place(UP*(CROWN+1.668), rot=pi/2):
        with block("Fishbone vane"):
            rod((-.951, 0, .0), (.96, 0, .0), .027, GOLD)
            outline([(-1.036, 0), (-.668, .167), (-.756, 0), (-.668, -.152)], 0, .064, GOLD)
            outline([(.302, .0), (.615, .161), (.833, .142), (1.188, .291), (1.061, .021),
                     (1.187, -.251), (.826, -.122), (.622, -.16)], 0, .053, AUBURN)
            disk((.602, 0, .039), Y, .047, .078, GOLD, 11)
            for s in (-1, 1):
                beam((.737, 0, 0), (.845, 0, .141*s), .02, BRASS, .065)
            geo.ball(UP*.104, .072, GOLD)


def tower() -> None:
    _quay()
    with place((0, REED, 0)):
        _drum()
        _reed_bank()
        _recorder()
        _cowl()
