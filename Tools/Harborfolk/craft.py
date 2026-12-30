"""Pier Seven fittings and natural dyes. Positions are Blender metres, forward is -Y."""
from __future__ import annotations

from math import cos, sin, tau

from atelier import Part, V, X, Y, Z, ellipse
from portrait import GOLD, LIGHT

SEA = "Paint_Soundings_106671"
TEAL = "Fabric_Storm_168186"
JADE = "Fabric_Jade_44BDAA"
OIL = "Glow_Oil_FFC464"
DARK = "Glass_Sleep_223E49"
BONE = "Fabric_Linen_FFF2D3"
SAIL = "Fabric_Sail_F2CF84"
CLAY = "Fabric_Fox_D4462F"
TAR = "Leather_Tar_352128"
RED = "Paint_SealingWax_B03625"
SALT = "Metal_Tin_C0D6D1"
PATINA = "Brass_Salt_39827F"
DEPTH = "Metal_Plate_193957"
BLUE = "Metal_Brushed_24577A"
MINT = "Glass_Tide_66E4C9"
COPPER = "Brass_Worn_A86231"
OAK = "Wood_Honey_A76332"
ROSE = "Wood_Cherry_7E382B"
SUN = "Fabric_Sun_F5A82D"
BLACK = "Metal_Soot_2C313F"
LEAF = "Fabric_Fern_5B7651"


def plaque(part: Part, at: V, size: tuple[float, float, float], mat: str) -> None:
    x, y, z = at
    a, b, c = size
    part.loft([(z-c*.5, a*.46, b*.46, x, y), (z-c*.43, a*.5, b*.5, x, y),
               (z+c*.43, a*.5, b*.5, x, y), (z+c*.5, a*.46, b*.46, x, y)], mat,
              n=12, power=.26)


def seal(k: Part, p: V, r: float, front: int = -1) -> None:
    c, n = V(p), front*Y
    k.disk(c, n, r, .009, COPPER, 20)
    k.disk(c+n*.005, n, r*.922, .006, SEA, 20)
    k.rim(ellipse(c+n*.009, (r*.882, r*.882), 20, X, Z), r*.054, LIGHT, 5)
    for j in range(6):
        d = X*cos(j*tau/6)+Z*sin(j*tau/6)
        k.disk(c+d*(r*.663)+n*.01, n, r*.089, .004, GOLD, 7)
    center = c+n*.012
    for scale, tone in [(1, LIGHT), (.615, MINT)]:
        k.sweep([center-Z*r*.55*scale, center, center+Z*r*.55*scale],
                [(.001, .001), (.303*r*scale, .006), (.001, .001)], tone, 4, 1, X, soft=False)
        center += n*.005


def braid(k: Part, path: list[V], r: float, base: str, shade: str, light: str,
          loops: float, guide: V = Y) -> None:
    for j in range(3):
        points, glints = [], []
        for i, c in enumerate(path):
            d = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized()
            tangent = d.cross(guide).normalized()
            across = tangent.cross(d).normalized()
            a = tau*(j/3+loops*i/(len(path)-1))
            side = tangent*cos(a)+across*sin(a)
            points.append(c+side*r*.458)
            glints.append(c+side*r*.926)
        k.sweep(points, r*.54, [base, shade, base][j], 8, 1)
        k.sweep(glints, r*.088, light, 5, 1)
