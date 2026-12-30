"""Palette and small sculpting tools for the animals of the inlet."""
from __future__ import annotations

from atelier import Part, V, X, Z, clamp, ellipse, rgb

BLACK = "Eye_Charcoal_101924"
SHINE = "Eye_Dawn_FFF9EB"
NIGHT = "Matte_DeepWater_1C3247"
PEARL = "Matte_MilkGlass_FFF4DB"
AMBER = "Matte_Amber_F7A237"
SUN = "Matte_LeafGold_F8CB71"
BRICK = "Matte_Brick_B83C23"
SLATE = "Matte_Storm_39596B"
FLAME = "Matte_Coral_FA6740"
MOSS = "Matte_Verdigris_227677"
FOAM = "Matte_Surf_B6E2DA"
TIDE = "Matte_Lagoon_2EC8BE"
GLIMMER = "Glow_Brine_68FFD6"
SPARK = "Glow_Amber_FFC970"
FROST = "Matte_Winter_E1EBE7"
IRIS = "Eye_Honey_AA6030"
LOAM = "Fur_SeaOtter_63505B"
TINT = "Matte_Pigment_FFFFFF"


def dye(low: str, high: str, blend: float, shade: float = 1.) -> tuple[float, float, float]:
    t = clamp(blend)
    return tuple(shade*(a+(b-a)*t) for a, b in zip(rgb(low), rgb(high)))


def gaze(k: Part, center: V, normal: V, size: float, rim: str, far: bool = False) -> None:
    n = normal.normalized()
    if far:
        k.oval(center, (size*.529, size*.792, size*.78), BLACK, 7, 4)
        return
    k.disk(center, n, size, size*.35, rim, 18)
    k.disk(center+n*(size*.21), n, size*.823, size*.175, NIGHT, 16)
    k.oval(center+n*size*.236, (size*.676,)*3, BLACK, 15, 8)
    ahead = n.cross(Z).normalized()
    shift = ahead if n.x > 0 else -ahead
    k.oval(center+(n*.794+Z*.252+shift*.229)*size, (size*.205,)*3, SHINE, 9, 5)
    k.oval(center+(n*.82-Z*.168-shift*.243)*size, (size*.079,)*3, SUN, 7, 4)


def fan(k: Part, outline: list[tuple], axis: V, gauge: float, mat: str,
        far: bool = False) -> None:
    """Close a tapered fin or membrane swept around its midpoint."""
    loop = [V(p) for p in outline]
    top = V()
    for p in loop:
        top += p/len(loop)
    if (loop[1]-loop[0]).cross(top-loop[0]).dot(axis) < 0:
        loop.reverse()
    cap = [[p+axis*gauge*sign for p in loop] for sign in [-1, 1]]
    if not far:
        cap.insert(1, [p.lerp(top, -.031) for p in loop])
    k.skin(cap, mat)


def section(k: Part, profile: list[tuple], count: int, mat: str, tint=None) -> None:
    """Tube advancing toward Blender +Y, with the lateral width and vertical depth independent."""
    rows = [ellipse((0, y, z), (w, h), count, X, -Z) for y, z, w, h in profile]
    k.skin(rows, mat, tint=tint)
