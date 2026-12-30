"""Heads, hair, eyewear and personal marks of the castle tradespeople."""
from __future__ import annotations

from math import cos, exp, sin, tau

import atelier
from atelier import Part, V, X, Y, Z, clamp, ellipse
from portrait import FACE, GOLD, LIGHT
from tailoring import SHOE

from craft import BLACK, CLAY, COPPER, JADE, MINT, PATINA, RED, SEA, SUN, braid
from portraits import Resident

FACE.update({
    "Galley": "CC7753 8E392F 402533 6D3532 BE6435 559285".split(),
    "Smith": "96523F 66302F 1A1724 332637 796268 F5A94F".split(),
    "Runner": "EAB886 C9614F 713526 BD6431 FDB953 228296".split(),
    "Ferrant": "B46A4B 803427 2D2034 533047 88505B C58A36".split(),
    "Scribe": "E9AC83 AB6651 746B72 ADA4A3 E2DAD0 626A86".split(),
})
INDIGO = "Fabric_Night_322D61"
IRIS = "Fabric_Route_654878"
DENIM = "Fabric_Washed_4F95A3"
SAGE = "Fabric_Cypress_465B4F"
IVORY = "Fabric_Paper_EFDDC0"


class Worker(Resident):
    cheeks = 1.
    jaw = 1.
    eyelids = 1.
    brow = 0.
    nose = 0.

    def section(self, z: float) -> tuple[float, float, float]:
        rx, ry, y = super().section(z)
        return rx*(self.cheeks+(self.jaw-1)*clamp((1.234-z)/.163)), ry, y

    def sculpt(self, x: float, z: float) -> float:
        return super().sculpt(x, z)-self.nose*exp(-((z-1.176)/.022)**2-(x/.043)**2)

    def portrait(self) -> None:
        super().portrait()
        eyes, brows = atelier.PARTS[-2:]
        eyes.verts = [(x, y, 1.222+(z-1.222)*self.eyelids) for x, y, z in eyes.verts]
        brows.verts = [(x, y-.001, z+(abs(x)-.094)*self.brow) for x, y, z in brows.verts]

    def temples(self, hair: Part, drop: float) -> None:
        for s in (-1, 1):
            self._lock(hair, [(.131, -.142, 1.381), (.19, -.118, 1.317),
                              (.218, -.094, 1.25), (.204, -.087, drop)], .042, s)


def wheat(k: Part, base: V, radius: float, slant: float) -> None:
    up = (X*slant+Z).normalized()*radius
    across = Y.cross(up)
    k.sweep([base, base+up*1.18], [.033*radius, .018*radius], GOLD, 6, 1)
    for i in range(4):
        for side in (-1, 1):
            pos = base+up*(.225+i*.193)
            d = .254*up+side*.185*across
            k.sweep([pos, pos+d*.49-Y*.003, pos+d], [.002, .079*radius, .001],
                    LIGHT if side > 0 else SUN, 8, 2, Y)


class Galley(Worker):
    cheeks, jaw, eyelids, brow, nose = 1.046, 1.032, .851, -.062, .009

    def haircut(self) -> None:
        hair = self._cap(.166, 1.168)
        self._tuck(hair, 1.187)
        self.temples(hair, 1.177)
        for s in [-1, 1]:
            for i in range(4):
                angle = .431+i*.385
                hair.oval((s*.196*cos(angle), .195*sin(angle), 1.169+.015*sin(i)),
                          (.055, .047, .054), self.hair if i%2 else self.shade, 10, 6)
            hair.oval((s*.23, -.052, 1.149), (.012, .011, .014), GOLD, 10, 5)
            for j in range(3):
                p = self.point(s*(.082+.02*j), 1.187-.008*j, .0015)
                hair.oval(p, (.008, .003, .004), IVORY, 8, 4)
        cap = Part("Portrait - flour dusted headcloth", "Head")
        def pleat(p: V, a: float) -> V:
            h = clamp((1.478-p.z)/.15)
            return p+Z*h*(.014*cos(a)-.066*max(0, sin(a))+.006*sin(5*a))
        rows = cap.loft([(1.326, .254, .233), (1.341, .263, .239), (1.395, .256, .231),
                         (1.434, .237, .216, 0, .021), (1.481, .22, .214, -.014, .055),
                         (1.53, .16, .159, -.012, .061), (1.554, .057, .055, -.021, .047)],
                        DENIM, 36, 2, warp=pleat)
        for j, tone in [(1, IVORY), (3, SEA), (5, IVORY)]:
            cap.rim(rows[j], .0045, tone, 6)
        cap.stitch(rows[2], IVORY, .034, .002)
        cap.oval((.009, .243, 1.297), (.057, .046, .045), SEA, 13, 6)
        for s in [-1, 1]:
            cap.sweep([(0, .241, 1.303), (.069*s, .279, 1.253), (.113*s, .296, 1.203),
                       (.105*s, .308, 1.163+s*.027)], [(.011, .006), (.037, .01), (.033, .009), (.004, .002)],
                      DENIM, 9, 4, X)
        brooch = V((-.055, -.234, 1.366))
        for s in [-1, 1]:
            wheat(cap, brooch, .119, s*.492)
            cap.oval(brooch+X*.027*s, (.026, .019, .021), RED, 10, 6)
        cap.oval(brooch-Y*.009, (.017, .013, .016), CLAY, 9, 5)


class Smith(Worker):
    cheeks, jaw, eyelids, brow, nose = 1.022, 1.149, .76, .211, .013

    def face(self) -> None:
        super().face()
        skin = atelier.PARTS[-2]
        for i, (x, y, z) in enumerate(skin.verts):
            if y > -.12:
                continue
            # Smudges diminish at their edges, with the larger one on the hammer side.
            streak = exp(-((z-1.164+.243*x)/.014)**2-((x+.119)/.046)**2)
            dust = exp(-((z-1.143-.112*x)/.022)**2-((x-.132)/.044)**2)
            shade = 1-.58*streak-.37*dust
            skin.colors[i] = tuple(c*shade for c in skin.colors[i])

    def haircut(self) -> None:
        k = self._cap(.226, 1.172)
        self.temples(k, 1.19)
        for j in range(11):
            a = j*tau/11
            k.oval((.137*cos(a), .134*sin(a), 1.439+.025*cos(4*a)),
                   (.106, .104, .107), self.hair if j%3 else self.shade, 12, 8)
        for j in range(6):
            a = j*tau/6
            k.oval((.076*cos(a), .066*sin(a), 1.524+.009*sin(2*a)),
                   (.094, .095, .093), self.hair if j%3 else self.shade, 12, 8)
        for side in [-1, 1]:
            for j in range(6):
                x = side*(.022+j*.032)
                z = 1.053+.003*j*j
                k.oval((x, self.y(x, z)-.002, z), (.032, .031, .039), self.hair, 10, 6)
            k.sweep([(side*.17, -.13, 1.13), (side*.192, -.121, 1.161),
                     (side*.21, -.09, 1.24)], [.032, .025, .009], self.hair, 9)
        band = Part("Portrait - raised furnace goggles", "Head")
        for h in [1.351, 1.38]:
            path = ellipse((0, 0, h), (.245, .245), 32)
            band.sweep(path, [(.021, .01)]*len(path), SHOE, 8, 1, Z, loop=True)
        for s in [-1, 1]:
            n = V((s*.22, -.94, .21)).normalized()
            p = V((s*.097, -.212, 1.377))
            across = X-n*X.dot(n)
            up = Z-n*Z.dot(n)
            band.disk(p, n, .09, .054, COPPER, 18)
            band.disk(p+n*.03, n, .081, .023, GOLD, 18)
            band.disk(p+n*.04, n, .072, .02, BLACK, 18)
            band.disk(p+n*.051, n, .063, .009, "Glass_Smoke_163B43", 18)
            band.sweep([p+n*.056+across*.009+up*.041, p+n*.056-across*.032+up*.016],
                       [.002, .006], "Glass_Highlight_80E2BE", 6, 1)
        band.sweep([(-.046, -.24, 1.376), (0, -.252, 1.394), (.046, -.24, 1.376)], .012, PATINA)


class Runner(Worker):
    cheeks, jaw, eyelids, brow = .961, .97, 1.012, -.122

    def haircut(self) -> None:
        k = self._cap(.213, 1.119)
        for s in [-1, 1]:
            for j in range(4):
                self._lock(k, [(-.069, -.013+j*.034, 1.468), (.061, -.175+j*.036, 1.381+.026*j),
                               (.171, -.132+j*.024, 1.319+.025*j), (.237, .078, 1.229+.046*j)],
                           .052, s)
            self._lock(k, [(.119, -.179, 1.338), (.204, -.113, 1.294),
                           (.2, -.145, 1.203), (.223, -.084, 1.163)], .032, s)
        self._lock(k, [(-.142, -.097, 1.409), (-.077, -.198, 1.364), (-.012, -.209, 1.3),
                       (.025, -.211, 1.292)], .053, 1)
        k.oval((0, .174, 1.463), (.081, .09, .08), SEA, 13, 8)
        for j in range(7):
            a = j*tau/7
            d = X*cos(a)+Y*sin(a)
            p = V((0, .179, 1.457))
            k.sweep([p, p+Z*.087+d*.063, p+Y*.122+Z*.082+d*.079,
                     p+Y*.185-Z*.032+d*.077, p+Y*.166-Z*.184+d*.072],
                    [.014, .044, .052, .035, .004], self.hair if j%3 else self.shade, 10, 3, X)
        k.rim(ellipse((0, .181, 1.488), (.101, .095), 22), .014, JADE, 9)
        k.disk((.105, .172, 1.491), X, .027, .018, GOLD, 12)


class Ferrant(Worker):
    cheeks, jaw, eyelids, brow, nose = .991, 1.062, .821, .104, .008

    def haircut(self) -> None:
        k = self._cap(.167, 1.107)
        self._tuck(k, 1.185)
        self.temples(k, 1.148)
        for s in [-1, 1]:
            k.rim(ellipse((s*.232, -.039, 1.135), (.017, .028), 16, X, Z), .005, GOLD)
            k.sweep([(.005*s, -.222, 1.151), (.057*s, -.211, 1.145), (.119*s, -.181, 1.14),
                     (.161*s, -.149, 1.163)], [.004, .016, .014, .001], self.hair, 9, 3, Z)
            k.sweep([(.013*s, -.156, 1.077), (.022*s, -.152, 1.045), (.008*s, -.169, 1.002)],
                    [.014, .025, .002], self.hair, 9, 3, X)
        silk = Part("Portrait - road silk and crescent", "Head")
        silk.oval((0, 0, 1.414), (.23, .209, .191), INDIGO, 24, 14)
        for j in range(4):
            ring = ellipse((0, 0, 1.33+.049*j), (.241-.003*j, .219-.003*j), 40)
            curve = [p+Z*((-.123+.085*j)*p.x-.039*max(0, p.y/.216)) for p in ring]
            silk.sweep(curve, [(.044, .034)]*len(curve), IRIS if j != 2 else INDIGO, 12, 1, Z, loop=True)
            seam = [v+V((v.x, v.y, 0)).normalized()*.034-Z*.007 for v in curve]
            silk.rim(seam, .004, GOLD)
        p = V((-.077, -.255, 1.398))
        silk.disk(p, -Y, .063, .021, GOLD, 17)
        silk.disk(p-Y*.012, -Y, .052, .012, INDIGO, 17)
        for j in range(7):
            a = j*tau/7
            d = X*cos(a)+Z*sin(a)
            silk.disk(p-Y*.021+d*.042, -Y, .005, .005, LIGHT, 6)
        silk.oval(p-Y*.023, (.019, .015, .031), MINT, 7, 5)
        for j in range(2):
            a = V((.031+j*.072, .235, 1.365))
            path = [a, a+V((-.04, .039, -.134)), a+V((-.074, .048, -.233))]
            silk.sweep(path, [(.031, .012), (.045, .016), (.043, .009)], INDIGO if j else IRIS, 9)
            silk.sweep([path[-1]+X*.033, path[-1]-X*.033], .005, GOLD)


class Scribe(Worker):
    cheeks, jaw, eyelids, brow, nose = .954, .977, .719, -.13, .012

    def haircut(self) -> None:
        hair = self._cap(.201, 1.172)
        for s in [-1, 1]:
            for j in range(5):
                self._lock(hair, [(-.013, -.125+j*.034, 1.407+j*.016), (.096, -.171+j*.023, 1.357+j*.022),
                                  (.206, -.081+j*.026, 1.253+j*.039), (.219, .074, 1.197+j*.035)], .047, s)
            for j in range(2):
                crease = [self.point(s*x, z-.013*j, .0012) for x, z in
                          [(.121, 1.205), (.143, 1.199), (.156, 1.205)]]
                hair.sweep(crease, [.001, .002, .0006], self.rose, 5, 3)
            hair.oval((.229*s, -.047, 1.147), (.012,)*3, IVORY, 10, 6)
        bun = V((0, .214, 1.318))
        hair.oval(bun, (.171, .136, .165), self.shade, 20, 10)
        circle = ellipse(bun+Y*.049, (.149, .147), 90, X, Z)
        braid(hair, circle+[circle[0]], .038, self.hair, self.shade, self.glint, 6)
        for j in range(2):
            x = .075+j*.026
            hair.sweep([(-x, .309, 1.206), (x, .314, 1.467)], .007, SAGE if j else GOLD, 7, 1)
            hair.oval((x, .314, 1.467), (.012, .015, .02), MINT, 9, 5)
        brass = Part("Portrait - reading glasses", "Head")
        for s in [-1, 1]:
            p = V((.089*s, -.261, 1.196))
            axis = V((1, s*.292, 0))
            brass.rim(ellipse(p, (.071, .053), 26, axis, Z), .0047, GOLD, 7)
            brass.sweep([(.159*s, -.239, 1.202), (.221*s, -.146, 1.224), (.235*s, -.039, 1.238)],
                        .005, COPPER, 7)
            brass.disk((.161*s, -.242, 1.207), -Y, .008, .009, GOLD, 9)
        brass.sweep([(-.023, -.281, 1.206), (0, -.282, 1.22), (.023, -.281, 1.206)], .005, GOLD, 7)
