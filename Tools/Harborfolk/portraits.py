"""Distinct silhouettes for the ferrier, engineer, apprentice and guard."""
from __future__ import annotations

from math import cos, exp, hypot, pi, sin, tau

import atelier
from atelier import Part, V, X, Y, Z, clamp, ellipse, smooth
from portrait import FACE, GOLD, LIGHT, Portrait

from craft import BLUE, BONE, CLAY, COPPER, DEPTH, JADE, MINT, PATINA, SEA, SUN, TAR, braid, seal

FACE.update({
    "Chixi": "E8A076 BA594C 1C1D2E 342334 735157 1A878C".split(),
    "MengYan": "C4825A 98412D 67575A B7A598 F5ECDB 86582D".split(),
    "Xiaohe": "FFCCA1 E67958 6D2D2C AC452A E58744 5D8C45".split(),
    "Sentry": "995641 70322E 1B1829 352232 75413A 639FA7".split(),
})


class Resident(Portrait):
    def section(self, z: float) -> tuple[float, float, float]:
        x, y, offset = super().section(z)
        jaw = clamp((1.221-z)/.166)
        if self.role == "MengYan":
            return x*(1.038+.116*jaw), y*1.05, offset
        if self.role == "Chixi":
            return x*(.991-.073*jaw), y, offset
        if self.role == "Sentry":
            return x*(1+.085*jaw), y, offset
        return x*1.035, y*1.015, offset

    def sculpt(self, x: float, z: float) -> float:
        n = super().sculpt(x, z)
        if self.role == "MengYan":
            return n-.011*exp(-((z-1.182)/.026)**2-(x/.044)**2)
        if self.role == "Sentry":
            return n-.005*exp(-((z-1.188)/.038)**2-(x/.041)**2)
        return n*.809 if self.role == "Xiaohe" else n

    def portrait(self) -> None:
        before = len(atelier.PARTS)
        super().portrait()
        if self.role == "MengYan":
            eyes = atelier.PARTS[before]
            eyes.verts = [(x, y, 1.222+(z-1.222)*.784) for x, y, z in eyes.verts]
        if self.role == "Sentry":
            brows = atelier.PARTS[before+1]
            brows.verts = [(x, y-.001, z+.176*(abs(x)-.09)) for x, y, z in brows.verts]
            eyes = atelier.PARTS[before]
            eyes.verts = [(x, y, 1.222+(z-1.222)*.86) for x, y, z in eyes.verts]
            smile = atelier.PARTS[before-1]
            smile.verts = [(x, y, z-.14*abs(x) if z < 1.15 else z) for x, y, z in smile.verts]

    def _cap(self, height: float, depth: float) -> Part:
        k = Part("Portrait - swept hairline", "Head")
        def shape(p: V) -> V:
            hairline = -.157+.891*max(0, 1.379-p.z)
            return p+Y*(.92*max(0, hairline-p.y))
        k.oval((0, .035, 1.3), (.233, .204, height), self.shade, 34, 18, warp=shape)
        for i in range(16):
            a = pi*(i+.5)/16
            d = V((cos(a), sin(a), 0))
            pts = [d*.154+Z*1.411, d*.219+Y*.013+Z*1.309, d*.216+Y*.011+Z*1.227,
                   d*.183+Z*(depth+.017*sin(i*1.73))]
            k.sweep(pts, [.022, .031, .029, .006], self.shade if i%3 == 0 else self.hair, 9, 3, d)
            k.sweep([p+d*r for p, r in zip(pts, [.018, .031, .029, .007])],
                    [.001, .0027, .0019, .001], self.glint, 4, 3, d)
        return k

    def _tuck(self, k: Part, height: float) -> None:
        # Taper the nape under the brim. Keep the lower tips free to move with the head.
        def tuck(x: float, y: float, z: float) -> tuple[float, float, float]:
            influence = clamp((z-height)/.045)
            scale = 1-influence*.94*(1-1/max(1, hypot(x/.235, y/.215)))
            return x*scale, y*scale, z
        k.verts = [tuck(*p) for p in k.verts]

    def _lock(self, k: Part, path: list[tuple], width: float, sign: int) -> None:
        curve = [V((sign*x, y, z)) for x, y, z in path]
        k.sweep(curve, [(width*.73, width*.462), (width, width*.54),
                        (width*.63, width*.418), (.001, .001)], self.hair, 12, 4, Z)
        line = [v-Y*(width*r) for v, r in zip(curve, (.389, .535, .39, .028))]
        k.sweep(line, [.001, .0035, .002, .0003], self.glint, 5, 3, X)


class Ferrier(Resident):
    def haircut(self) -> None:
        k = self._cap(.199, 1.136)
        for s in (-1, 1):
            for j in range(4):
                self._lock(k, [(-.051, -.13+j*.03, 1.407+.018*j),
                               (.108, -.177+j*.015, 1.359+.029*j),
                               (.185+.012*j, -.109+j*.019, 1.281+.031*j),
                               (.233, .039, 1.192+.031*j)], .055 if j < 3 else .04, s)
            self._lock(k, [(.154, -.157, 1.335), (.211, -.102, 1.264),
                           (.199, -.127, 1.178), (.177, -.141, 1.153)], .031, s)
            k.rim(ellipse((.231*s, -.046, 1.142), (.017, .023), 17, X, Z), .0036, GOLD)
            k.oval((.232*s, -.047, 1.106), (.011, .009, .02), MINT, 10, 6)
        self._lock(k, [(-.134, -.08, 1.457), (-.035, -.168, 1.406),
                       (.062, -.189, 1.342), (.172, -.15, 1.339)], .047, 1)
        c = V((.018, .155, 1.48))
        k.oval(c, (.144, .129, .126), self.shade, 20, 12)
        helical = []
        for j in range(134):
            t = j/133
            a = tau*t*2.291
            r = .142-.053*t*t
            helical.append(c+V((r*cos(a), r*sin(a), -.047+.172*t)))
        braid(k, helical, .038, self.hair, self.shade, self.glint, 9, Z)
        pin = Part("Portrait - tide comb and pearl tassels", "Head")
        pin.sweep([(-.176, .159, 1.524), (.222, .151, 1.571)], .008, GOLD, 9, 1)
        pin.sweep([(.216, .15, 1.568), (.238, .128, 1.561), (.238, .128, 1.38)], .0025, GOLD, 6, 2)
        for j in range(4):
            pin.sweep([(.192, .153, 1.567), (.224+j*.018, .146, 1.633-j*.024)],
                      [(.016, .009), (.004, .003)], JADE if j%2 else LIGHT, 7, 1)
        for j in range(6):
            pin.oval((.238, .128, 1.549-.025*j), (.009,)*3, MINT if j%2 else GOLD, 8, 4)
        pin.oval((.238, .128, 1.388), (.016, .015, .028), MINT, 10, 6)
        pin.oval(self.point(-.135, 1.188, .002), (.004, .004, .004), TAR, 8, 4)


class Keeper(Resident):
    def haircut(self) -> None:
        k = self._cap(.17, 1.151)
        k.oval((.018, .02, 1.412), (.193, .177, .112), self.hair, 22, 11, power=.79)
        for j in range(9):
            x = (j-4)*.045
            scale = 1-(j-4)**2*.037
            p = [V((x, -.161+x*x*2.29, 1.316+.041*scale)),
                 V((x+.037, -.136+.92*x*x, 1.39+.086*scale)), V((x+.03, .058, 1.397+.155*scale)),
                 V((x*.734, .2, 1.336))]
            k.sweep(p, [.012, .042*scale, .044*scale, .01], self.hair, 9, 3, X)
            k.sweep([p[0], p[1]-Y*.04*scale, p[2]+Z*.04*scale, p[3]],
                    [.0004, .004, .004, .001], self.glint, 5, 3, X)
        face = Part("Portrait - salt bleached brows and whiskers", "Head")
        for side in [-1, 1]:
            brow = [self.point(x*side, z, .011) for x, z in
                    [(.029, 1.266), (.068, 1.287), (.12, 1.296), (.16, 1.306)]]
            face.sweep(brow, [.004, .017, .012, .001], self.glint, 10, 3, Z)
            for i in range(2):
                wrinkle = [self.point(side*x, z-i*.011, .001) for x, z in
                           [(.139, 1.218), (.153, 1.219), (.174, 1.226)]]
                face.sweep(wrinkle, [.0007, .002, .0007], self.rose, 5, 2, Z)
            for j in range(3):
                path = [(.008*side, -.245, 1.157-j*.006), (.061*side, -.23, 1.15-j*.009),
                        (.114*side, -.19, 1.116-j*.012), (.151*side, -.162, 1.138-j*.017)]
                face.sweep(path, [.008, .021, .016, .002], self.glint if j == 0 else self.hair, 10, 3, Z)
            for j in range(5):
                x = side*(.025+j*.041)
                z = 1.019+.005*j*j
                path = [V((x, -.204+x*x*2.31, 1.109+.007*j)),
                        V((x*.801, -.209+.034*j, z)), V((x*.682, -.168+.019*j, z-.062))]
                face.sweep(path, [.025, .034, .004], self.hair if j%3 else self.shade, 10, 3)
                face.sweep([v-Y*n for v, n in zip(path, [.022, .031, .004])],
                           [.001, .005, .0008], self.glint, 4, 3)
        frame = Part("Portrait - engine loupe", "Head")
        lens = V((.093, -.251, 1.218))
        for d, size, tone in [(0, .072, COPPER), (.01, .071, LIGHT), (.01, .063, GOLD)]:
            frame.rim(ellipse(lens-Y*d, (size, size), 29, X, Z), .0056, tone, 7)
        for j in range(12):
            a = tau*j/12
            frame.oval(lens-Y*.015+.069*(X*cos(a)+Z*sin(a)), (.003,)*3, TAR, 6, 4)
        frame.sweep([(0, -.224, 1.22), (.009, -.248, 1.238), (.027, -.249, 1.232)], .004, GOLD)
        frame.sweep([(.163, -.247, 1.231), (.229, -.138, 1.242), (.241, -.037, 1.235)],
                    .008, COPPER)
        frame.sweep([(.054, -.256, 1.247), (.082, -.258, 1.267), (.097, -.253, 1.265)],
                    [.001, .003, .001], "Glass_Haze_D6FFFF", 5)
        for j in range(13):
            p = V((.162+.0024*j, -.234+.006*j, 1.202-.014*j))
            frame.rim(ellipse(p, (.0055, .009), 8, X if j%2 else Y, Z), .0018, GOLD, 4)


class Apprentice(Resident):
    def haircut(self) -> None:
        k = self._cap(.158, 1.115)
        self._tuck(k, 1.212)
        for side in (-1, 1):
            self._lock(k, [(.145, -.12, 1.37), (.193, -.109, 1.305),
                           (.217, -.078, 1.246), (.207, -.074, 1.222)], .039, side)
            for j in range(4):
                x = .019+j*.045
                self._lock(k, [(x-.039, -.105, 1.429), (x-.015, -.19+x*x*1.947, 1.362),
                               (x, -.211+x*x*1.9, 1.324+.013*cos(j*2)),
                               (x+.031, -.205+x*x*2, 1.299+.012*j)], .038, side)
            path = smooth([V((side*.19, .041, 1.268)), V((side*.252, .092, 1.19)),
                           V((side*.315, .104, 1.113)), V((side*.294, .09, 1.007))], 13)
            braid(k, path, .046, self.hair, self.shade, self.glint, 2.91)
            k.disk(path[-1], Z, .041, .025, SUN, 12)
            k.oval(path[-1]-Z*.036, (.038, .033, .065), self.hair, 10, 6)
        cap = Part("Portrait - mended kerchief", "Head")
        def slope(p: V, a: float) -> V:
            fall = -.054*max(0, sin(a))-.042*cos(a)
            return p+Z*fall*clamp((1.553-p.z)/.128)
        rows = cap.loft([(1.344, .251, .226), (1.37, .259, .237), (1.425, .269, .234, .017),
                         (1.499, .239, .199, .028), (1.55, .13, .125, .044),
                         (1.561, .016, .012, .034)], CLAY, 30, 2, warp=slope)
        cap.oval((.034, 0, 1.562), (.034, .033, .014), SUN, 12, 6)
        for i in [1, 3]:
            cap.rim(rows[i], .005, SUN, 6)
        cap.stitch(rows[2], BONE, .026, .002)
        for j in range(3):
            end = V((-.173-.029*j, -.105, 1.611-.036*j))
            cap.sweep([(-.14, -.162, 1.445), end], .0037, GOLD, 6, 1)
            cap.oval(end, (.014,)*3, [MINT, BONE, SUN][j], 9, 5)
        for j in range(3):
            p = self.point(-.115+.009*j, 1.175+.004*j, .003)
            k.oval(p, (.007, .003, .012), BONE if j != 1 else SUN, 9, 5, (0, -.293, -.44))


class Guardian(Resident):
    def haircut(self) -> None:
        k = self._cap(.163, 1.134)
        self._tuck(k, 1.187)
        for s in [-1, 1]:
            self._lock(k, [(.156, -.128, 1.315), (.191, -.135, 1.287),
                           (.205, -.109, 1.238), (.201, -.103, 1.217)], .03, s)
        cap = Part("Portrait - tidewatch sallet", "Head")
        def visor(p: V, a: float) -> V:
            fall = .084*max(0, sin(a))+.036*max(0, -sin(a))**22
            return p-Z*fall*clamp((1.521-p.z)/.142)
        rows = cap.loft([(1.319, .252, .239), (1.335, .27, .253), (1.358, .259, .241),
                         (1.415, .254, .226), (1.513, .18, .159), (1.548, .105, .092),
                         (1.577, .016, .016)], BLUE, 32, 2, warp=visor)
        for j, tone in [(0, COPPER), (1, GOLD), (4, PATINA)]:
            cap.rim(rows[j], .008, tone, 7)
        for j in range(0, 32, 4):
            cap.sweep([r[j] for r in rows[5:]], .0061, PATINA, 6, 1)
        for s in [-1, 1]:
            cap.oval((s*.239, -.016, 1.223), (.039, .111, .149), DEPTH, 12, 9, power=.717)
            cap.disk((s*.278, -.023, 1.248), s*X, .065, .023, COPPER, 16)
            cap.disk((s*.291, -.023, 1.248), s*X, .05, .011, PATINA, 14)
            cap.disk((s*.299, -.023, 1.248), s*X, .024, .012, GOLD, 7)
            cap.sweep([(s*.231, -.117, 1.318), (s*.225, -.135, 1.21), (s*.195, -.12, 1.111)],
                      [.017, .014, .007], GOLD, 8, 3)
        for j in range(11):
            a = -.94+1.903*j/10
            x = 1.324+.211*cos(a)
            y = .191*sin(a)
            cap.sweep([(0, y, x), (0, y+.016, x+.046), (0, y+.071, x+.138)],
                      [.023, .036, .017], PATINA if j%2 else SEA, 9, 2)
        cap.sweep([(0, -.189, 1.454), (0, -.089, 1.562), (0, .069, 1.566), (0, .187, 1.433)],
                  .033, GOLD, 10, 4)
        seal(cap, (0, -.246, 1.373), .064)
