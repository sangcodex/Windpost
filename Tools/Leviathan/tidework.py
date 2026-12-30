"""Shared palette and section drawing for the Bellback workshop."""
from __future__ import annotations

from atelier import Part, V, X, Y, Z, ellipse, frame, interpolate
from dress import AQUA, GILT, GOLD, OXIDE, PATINA, PEARL, SILVER, STEEL

SIDES = (("L", 1), ("R", -1))
MIDNIGHT = "Ceramic_DeepWater_132641"
SHADOW = "Matte_Lip_17182F"
BLUE = "Ceramic_Lapis_214375"
WAVE = "Ceramic_Morning_31768C"
TIDE = "Ceramic_Gulf_36A9A8"
MINT = "Eye_Foam_99EDD7"
SALT = "Ceramic_Salt_D1E3C7"
BONE = "Ceramic_Calcite_F6DA9C"
INK = "Eye_Ink_100F20"
AMBER = "Eye_Sun_FBB249"
LAMP = "Glow_Cabin_FFA536"
TEAK = "Wood_Teak_A3572C"
OAR = "Wood_Adze_D08B48"
WRECK = "Wood_OldOak_58312B"
PITCH = "Wood_Pitch_321F22"
RED = "Fabric_Pennant_B92829"
FLAX = "Fabric_Sail_E3B46C"
CORD = "Leather_Jute_98623D"
GREEN = "Brass_SeaGlass_238980"
BRONZE = "Brass_Antique_8D471E"


def blend(a, b, f):
    t = min(1., max(0., f))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def section(profile, depth):
    for a, b in zip(profile, profile[1:]):
        if a[0] <= depth <= b[0]:
            return blend(a, b, (depth - a[0]) / (b[0] - a[0]))
    raise ValueError(f"Section outside body at {depth}")


class Piece(Part):
    """Resolution-aware Atelier part. Example: Piece("Keel", "Body", far=False)."""

    def __init__(self, name: str, bone: str, *, far: bool):
        super().__init__(name, bone)
        self.far = far

    def line(self, points, width, mat, guide=X, *, smooth=True, steps=3, sides=7, power=1.):
        self.sweep(points, width, mat, n=4 if self.far else sides,
                   steps=1 if self.far else steps, guide=guide, power=power, soft=smooth)

    def beam(self, a, b, height, depth, mat, guide=Z):
        self.line([a, b], [(height * .5, depth * .5)] * 2, mat,
                  guide, sides=8, steps=1, power=.27, smooth=False)

    def ring(self, c, normal, r, width, mat, *, guide=X, count=20, sides=6):
        u, v = frame(V(normal), guide)
        row = ellipse(c, (r, r) if isinstance(r, (float, int)) else r, 9 if self.far else count, u, v)
        self.rim(row, width, mat, n=4 if self.far else sides)

    def lens(self, c, normal, radii, mat, *, guide=Z, count=14):
        d = V(normal).normalized()
        u, v = frame(d, guide)
        self.oval((0, 0, 0), radii, mat, 7 if self.far else count, 3 if self.far else count // 2,
                  warp=lambda p: V(c) + u * p.x + v * p.y + d * p.z)

    def shield(self, c, normal, r, mat, depth=.046, *, count=12):
        if self.far:
            self.sweep([c - normal * depth * .5, c + normal * depth * .5], r, mat, 7, 1)
        else:
            self.disk(c, normal, r, depth, mat, count)

    def blade(self, spine, mat, *, guide=Y, top=None):
        # Sections follow the leading edge of a tapered fin.
        path = interpolate(spine, 1 if self.far else 3)
        loops = []
        for k, (x, y, z, w, h) in enumerate(path):
            tangent = V(path[min(k+1, len(path)-1)][:3]) - V(path[max(k-1, 0)][:3])
            a, b = frame(tangent, guide)
            loops.append(ellipse((x, y, z), (max(.003, w), max(.003, h)), 6 if self.far else 14, a, b))
        return self.skin(loops, mat, tint=top)

    def scute(self, p, normal, length, width, thick, mat, guide=Y):
        a, b = frame(normal, guide)
        rim = [p + a * (length * k) + b * (width * h) for k, h in
               ((1, 0), (.23, .86), (-.12, 1), (-.57, .75), (-.75, 0),
                (-.57, -.75), (-.12, -1), (.23, -.86))]
        profile = ((1., -.4), (.89, .52), (.43, 1.)) if not self.far else ((1., -.27), (.49, .9))
        rows = [[p.lerp(q, t) + normal * (k * thick) for q in rim] for t, k in profile]
        self.skin(rows, mat)
