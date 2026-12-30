"""Three adult faces, headwear and the bell keeper's flared brass receiver."""
from __future__ import annotations

from math import cos, hypot, pi, sin, tau

from atelier import Part, V, X, Y, Z, clamp, ellipse, frame
from craft import BONE, CLAY, COPPER, DARK, JADE, MINT, RED, SAIL, SEA, SUN, TAR, braid
from portrait import FACE, GOLD, LIGHT
from residents import Worker
from tailoring import SHOE

from emblems import FOAM, HEATHER, INK, KELP, MAUVE, SAGE, STEAM, light, tern

FACE.update({
    "Cook": "D2895E 99452F 392231 753F33 C07842 4E6951".split(),
    "Runner": "AA6146 81322B 1B1F2D 342637 7B4B3D A76626".split(),
    "BellTender": "E6AE89 AB544F 413D55 8E8A97 E3DCCF 517DA2".split(),
})


def _tuck_at_band(hair: Part, height: float, slope: float) -> None:
    def fit(x: float, y: float, z: float) -> tuple[float, float, float]:
        u = clamp((z - height - x * slope) / .047)
        scale = 1 - u * (1 - 1 / max(1, hypot(x / .217, y / .192)))
        return x * scale, y * scale, z
    hair.verts = [fit(*p) for p in hair.verts]


class Cook(Worker):
    """Round cheeks, salt-streaked curls and a linen crown pleated like a steamed bun."""
    cheeks, jaw, eyelids, brow, nose = 1.059, 1.054, .82, -.161, .010

    def haircut(self) -> None:
        hair = self._cap(.174, 1.174)
        self._tuck(hair, 1.21)
        for s in (-1, 1):
            hair.oval((.222 * s, -.056, 1.278), (.042, .06, .068), self.hair, 12, 6)
            self._lock(hair, [(.114, -.174, 1.391), (.173, -.163, 1.304),
                              (.212, -.103, 1.228), (.197, -.109, 1.191)], .046, s)
            for j in range(8):
                a = (j - .78) * pi / 15
                hair.oval((s * .218 * cos(a), .212 * sin(a), 1.259 + .032 * cos(2 * a)),
                          (.047, .053, .055), self.hair if j % 3 else self.shade, 11, 7)
                if j % 2:
                    hair.oval((s * .193 * cos(a), .175 * sin(a), 1.184),
                              (.046, .046, .062), self.hair, 10, 6)
            hair.rim(ellipse((.234 * s, -.047, 1.148), (.016, .021), 14, X, Z), .004, GOLD)
            hair.oval((s * .234, -.047, 1.126), (.009, .009, .012), JADE, 8, 5)
            for j in range(2):
                loc = [self.point(s * x, z - j * .012, .001) for x, z in
                       ((.126, 1.21), (.149, 1.202), (.159, 1.203))]
                hair.sweep(loc, [.0009, .0019, .0004], self.rose, 6, 2, Z)
        for x, z in ((-.116, 1.177), (-.142, 1.169), (-.125, 1.157)):
            hair.oval(self.point(x, z, .0018), (.006, .003, .004), STEAM, 8, 4)
        _tuck_at_band(hair, 1.27, 0)
        _toque()


def _toque() -> None:
    cap = Part("Portrait - pepper and ivory toque", "Head")

    def pleats(p: V, a: float) -> V:
        roll = .022 * sin(a * 8 + 6.1 * p.z) * clamp((p.z - 1.427) / .08)
        return p + V((roll * cos(a), roll * sin(a), .012 * cos(a * 3) + .037 * p.x))

    rows = cap.loft([(1.345, .231, .223), (1.389, .241, .207), (1.442, .263, .242),
                     (1.508, .279, .258, 0, .022), (1.577, .244, .224, .014, .043),
                     (1.614, .148, .148, .017, .056), (1.62, .038, .028, .017, .063)],
                    STEAM, 64, 2, warp=pleats)
    for i in range(0, 64, 8):
        cap.sweep([row[i] for row in rows[3:-1]], [.001, .002, .003, .003, .0025, .002, .002, .001, .0006],
                  SAIL, 6, 1)
    band = cap.loft([(1.305, .24, .215), (1.318, .267, .231), (1.36, .277, .247),
                     (1.397, .274, .244), (1.407, .218, .19)], CLAY, 40, 2,
                    warp=lambda p, a: p + Z * (.012 * sin(2 * a) - .057 * max(sin(a), 0)))
    for i, c in ((1, SAIL), (3, RED), (6, SAIL)):
        cap.rim(band[i], .004, c)
    cap.stitch(band[4], BONE, .03, .0021)
    mark = V((.093, -.232, 1.362))
    for i in range(3):
        t = (i - 1) * .716
        tip = mark + .104 * (X * sin(t) + Z * cos(t))
        cap.sweep([mark, (mark + tip) * .5 - Y * .004, tip],
                  [(.006, .005), (.024, .012), (.001, .001)], SAGE if i != 1 else KELP, 9, 2, X)
        cap.sweep([mark - Y * .011, tip - Y * .002], [.003, .0006], FOAM, 5, 2)
    for i, x in enumerate((.0, -.021, .028)):
        cap.oval(mark + x * X - Y * (.027 if not i else .014), (.018, .019, .023),
                 RED if i else SUN, 11, 6)
    cap.oval((0, .241, 1.294), (.039, .027, .039), RED, 11, 7)
    for s in (-1, 1):
        cap.sweep([(0, .239, 1.293), (s * .078, .237, 1.327), (s * .117, .229, 1.304),
                   (s * .056, .251, 1.287), (s * .101, .251, 1.183)],
                  [(.01, .009), (.029, .011), (.031, .012), (.019, .009), (.027, .008)],
                  CLAY, 9, 4, Z)


class Runner(Worker):
    """Windblown curls, a listing ferry cap and a punched ticket for the seventh crossing."""
    cheeks, jaw, eyelids, brow, nose = .98, 1.115, .868, .16, .012

    def haircut(self) -> None:
        hair = self._cap(.163, 1.137)
        self._tuck(hair, 1.216)
        for s in (-1, 1):
            for j in range(6):
                a = (.41 + j * .227)
                hair.oval((s * .211 * cos(a), .204 * sin(a), 1.202 + .015 * cos(3 * j)),
                          (.043, .044, .052), self.shade if j % 2 else self.hair, 9, 6)
            for j in range(4):
                a = j / 3
                self._lock(hair, [(-.03, -.173, 1.362), (.094 + a * .038, -.193, 1.351),
                                  (.172 + a * .042, -.161 + a * .075, 1.322 + .04 * a),
                                  (.216 + a * .038, -.114 + a * .067, 1.248 + .042 * a)], .046, s)
            self._lock(hair, [(.116, -.161, 1.348), (.197, -.108, 1.263),
                              (.213, -.089, 1.197), (.193, -.112, 1.155)], .042, s)
            hair.oval((s * .233, -.05, 1.162), (.012, .009, .014), GOLD, 9, 6)
        for j in range(3):
            self._lock(hair, [(-.143, -.129, 1.427), (-.111 + .036 * j, -.19, 1.369),
                              (-.067 + .036 * j, -.209, 1.315), (-.091 + .063 * j, -.225, 1.279 + .011 * j)],
                       .041, 1)
        hair.sweep([self.point(-x, z, .002) for x, z in ((.12, 1.186), (.142, 1.168), (.15, 1.149))],
                   [.001, .0037, .0005], STEAM, 7, 3)
        _tuck_at_band(hair, 1.287, .171)
        _ferry_cap()


def _ferry_cap() -> None:
    k = Part("Portrait - skewed ferry cap", "Head")

    def brim(p: V, a: float) -> V:
        return p + Z * (.175 * p.x - .017 * sin(a))

    rim = k.loft([(1.334, .245, .221), (1.345, .257, .236), (1.372, .26, .234),
                  (1.391, .26, .227), (1.428, .253, .221)], KELP, 40, 2, warp=brim)
    for j in (1, 6):
        k.rim(rim[j], .005, GOLD)
    crown = k.loft([(1.374, .255, .231), (1.405, .292, .26, -.022, .017),
                    (1.434, .296, .268, -.035, .037), (1.474, .271, .244, -.044, .041),
                    (1.526, .196, .182, -.048, .071), (1.561, .046, .041, -.049, .077)],
                   SEA, 40, 2, warp=brim)
    k.rim(crown[2], .0056, JADE)
    for j in range(0, 40, 5):
        k.sweep([r[j] for r in crown[3:]], .0027, KELP, 6, 1)
    k.disk((-.049, .077, 1.547), Z, .042, .026, GOLD)
    visor = [V((x, -.281 + 3.26 * x * x, 1.348 + .166 * x)) for x in
             (-.203, -.166, -.116, -.058, .0, .058, .116, .166, .203)]
    k.sweep(visor, [(.021 if i in (0, 8) else .073, .01) for i in range(9)], SHOE, 12, 4, Y)
    k.sweep([v - Y * (.029 if abs(v.x) > .132 else .069) for v in visor[1:-1]],
            .0038, LIGHT, 6, 3)
    p = V((.089, -.224, 1.431))
    k.disk(p, -Y, .059, .019, GOLD, 18)
    k.disk(p - Y * .011, -Y, .05, .018, KELP, 18)
    p -= Y * .024
    k.sweep([p - X * .035 - Z * .019, p - Z * .026, p + X * .034 - Z * .014],
            [.003, .007, .002], LIGHT, 7, 2)
    for s in (-1, 1):
        k.sweep([p + X * s * .013 - Z * .012, p + X * s * .01 + Z * .006, p + X * s * .004 + Z * .034],
                [(.012, .003), (.009, .005), (.001, .001)], STEAM if s == 1 else SUN, 7, 1, X)


class BellTender(Worker):
    """Silver salt locks, a low coiled braid and a wearable directional ear trumpet."""
    cheeks, jaw, eyelids, brow, nose = .98, .938, .696, -.098, .013

    def haircut(self) -> None:
        k = self._cap(.224, 1.136)
        for s in (-1, 1):
            for i in range(6):
                self._lock(k, [(-.004, -.154 + .03 * i, 1.405 + .012 * i), (.105, -.19 + .028 * i, 1.37 + .023 * i),
                               (.199, -.112 + .019 * i, 1.313 + .022 * i), (.218, .052, 1.227 + .013 * i)],
                           .053, s)
            for i in range(3):
                k.sweep([self.point(s * x, z - .012 * i, .0021)
                         for x, z in ((.137, 1.199), (.149, 1.202), (.164, 1.212 + .001 * i))],
                        [.001, .0019, .0004], self.rose, 6, 2, Z)
            self._lock(k, [(.118, -.177, 1.369), (.181, -.145, 1.29),
                           (.198, -.101, 1.238), (.188, -.121, 1.205)], .029, s)
        k.oval((0, .201, 1.312), (.178, .147, .14), self.hair, 16, 9)
        coils = [V((.172 * cos(a), .251 + .051 * sin(2 * a), 1.313 + .133 * sin(a)))
                 for a in (i * tau / 83 for i in range(84))]
        braid(k, coils, .038, self.hair, self.shade, self.glint, 7)
        band = [V((.245 * sin(a), .019 + .024 * cos(a), 1.24 + .299 * cos(a)))
                for a in (pi * (i / 27 - .5) for i in range(28))]
        k.sweep(band, [(.041, .018)] * len(band), MAUVE, 10, 1, Y)
        for s in (-1, 1):
            k.sweep([p + Y * s * .036 for p in band], .004, GOLD, 6, 1)
        k.sweep([(.088, -.029, 1.438), (.172, -.061, 1.485), (.245, -.067, 1.536), (.301, -.073, 1.576)], .007, GOLD, 7)
        for j, tone in enumerate((FOAM, HEATHER, STEAM)):
            p = V((.169 + j * .039, -.073, 1.511 + j * .017))
            k.sweep([p, p + X * .024 + Z * .045, p + X * .022 + Z * .095],
                    [(.005, .003), (.021, .011), (.001, .001)], tone, 8, 3, X)
        k.oval((.19, -.083, 1.501), (.031, .019, .021), MAUVE, 12, 7)
        tern(k, V((.197, -.106, 1.511)), .074, LIGHT)
        k.rim(ellipse((.233, -.046, 1.149), (.014, .023), 14, X, Z), .0037, GOLD, 6)
        k.oval((.233, -.048, 1.111), (.012, .011, .021), MINT, 9, 6)
        k.oval(self.point(.104, 1.145, .0019), (.004, .003, .004), TAR, 8, 5)
        _receiver()


def _receiver() -> None:
    p = Part("Portrait - ear trumpet and brass ferrules", "Head")
    at = V((-.249, -.028, 1.202))
    p.disk(at, -X, .051, .046, SHOE, 16)
    p.disk(at - X * .023, -X, .046, .018, GOLD, 16)
    p.disk(at - X * .035, -X, .037, .011, KELP, 13)
    p.sweep([at - X * .031, (-.296, -.019, 1.207), (-.339, .006, 1.221),
             (-.357, -.033, 1.25), (-.339, -.082, 1.254)], .013, COPPER, 11, 5)
    p.sweep([(-.268, -.011, 1.194), (-.303, -.096, 1.172), (-.328, -.145, 1.252)], .007, GOLD, 9)
    c = V((-.339, -.081, 1.254))
    direction = V((.032, -.993, .094)).normalized()
    u, v = frame(direction, X)
    # The return wall and recessed dark throat keep the conical mouth readable at oblique angles.
    profile = [(-.012, .014), (.012, .019), (.018, .019), (.026, .016), (.064, .021),
               (.097, .039), (.133, .079), (.144, .087), (.144, .077), (.131, .068),
               (.094, .03), (.066, .013), (.058, .009)]
    rings = [ellipse(c + direction * z, (r, r), 28, u, v) for z, r in profile]
    p.skin(rings, lambda i, j: GOLD if j < 8 else COPPER if j < 10 else DARK)
    for i in (1, 5, 7):
        p.rim(rings[i], .0051 if i == 7 else .003, LIGHT, 7)
    for i in range(0, 28, 4):
        p.sweep([loop[i] for loop in rings[4:8]], .0018, KELP, 5, 2)
    p.disk(c + direction * .084, direction, .024, .009, DARK, 12)
    for i in range(7):
        a = tau * i / 7
        p.disk(c + direction * .091 + .016 * (u * cos(a) + v * sin(a)), direction, .003, .004, GOLD, 6)
    light(p, V((-.01, .352, 1.331)), .056, True)
