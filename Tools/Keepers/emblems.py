"""Livery dyes and the two old quarter emblems shared by the keeper clothing and headpieces."""
from __future__ import annotations

from atelier import Part, V, X, Y, Z
from craft import OIL, SUN
from portrait import GOLD, LIGHT

MAUVE = "Fabric_Iris_682D53"
INK = "Fabric_Lapis_242647"
HEATHER = "Fabric_Heather_995679"
HONEY = "Fabric_Egg_D68422"
SAGE = "Fabric_Dill_5D9273"
KELP = "Fabric_BlueKelp_185357"
FOAM = "Fabric_Foam_B6ECE5"
STEAM = "Fabric_Dumpling_FFE2B6"


def tern(p: Part, c: V, r: float, tone: str, back: bool = False) -> None:
    """Sew a fork-tailed tern above the vest, scaled to its bar or brooch."""
    normal = Y if back else -Y
    for s in (-1, 1):
        wing = [c + r * (X * x * s + Z * z) for x, z in
                ((0, 0), (.29, .25), (.56, .28), (1, .11))]
        p.sweep(wing, [(r * a, .0026) for a in (.085, .124, .078, .008)], tone, 7, 3, Z)
        p.sweep([c, c - r * Z * .19 + r * X * s * .069, c - r * Z * .42 + r * X * s * .199],
                [r * .08, r * .062, .0008], tone, 5, 2)
    p.oval(c + normal * .002 + Z * r * .082, (r * .108, .004, r * .168), tone, 9, 5)
    p.sweep([c + normal * .006 + Z * r * .153, c + normal * .006 + Z * r * .397],
            [r * .056, .0008], SUN, 5, 1)


def light(p: Part, c: V, r: float, back: bool = False) -> None:
    """Brass cage with a narrow luminous insert. No dynamic scene light."""
    normal = Y if back else -Y
    p.oval(c, (.54 * r, .24 * r, .73 * r), OIL, 9, 5)
    for s in (-1, 1):
        p.sweep([c + Z * r * .58, c + X * r * s * .57 + Z * r * .41,
                 c + X * r * s * .42 - Z * r * .6, c - Z * r * .77],
                .075 * r, GOLD, 6, 1)
    p.sweep([c + Z * r * .84, c + Z * r * .421, c + Z * r * .316],
            [(.08 * r, .06 * r), (.696 * r, .364 * r), (.69 * r, .311 * r)], LIGHT, 8, 1)
    p.sweep([c - Z * r * .61 - X * r * .523, c - Z * r * .61 + X * r * .523],
            .111 * r, GOLD, 6, 1, Z)
    p.sweep([c + normal * .246 * r - Z * r * .58, c + normal * .246 * r + Z * r * .411],
            .061 * r, GOLD, 6, 1)
