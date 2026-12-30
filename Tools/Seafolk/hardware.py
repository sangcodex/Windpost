"""Shared fittings, tide marks and wax seals."""
from __future__ import annotations

from math import cos, sin, tau

import geo
from geo import UP, V, X, Y, beam, block, box, outline, pipe, place, ring, rod, turned
from nautical import HEMP, TWINE, disk, rivet, wrap
from palette import BRASS, BRONZE, CEDAR, DARK_GOLD, GOLD, OAK, OXIDE, PINE

INK = "Paint_163845"
SEA = "Paint_12616a"
JADE = "Paint_24948b"
SKY = "Glass_7ed4bb"
SHELL = "Paint_f9e0a3"
CLAY = "Paint_b83d29"
SUN = "Fabric_e5993e"
CANVAS = "Fabric_f6e3bb"
TEAL = "Fabric_247777"
SHADE = "Fabric_1a505b"
OIL = "Glow_ffb143"
HOPE = "Glow_78ffdb"


def emblem(center: V, radius: float, angle: float = 0) -> None:
    """Six moorings encircle a seventh light. The finished face looks down -Y."""
    with place(center, rot=angle, scale=radius), block("Harbour seal"):
        disk((0, 0, 0), Y, 1, .12, BRONZE, 24)
        disk((0, -.08, 0), Y, .92, .08, INK, 24)
        ring((0, -.14, 0), .89, .066, GOLD, Y, 24, 5)
        for j in range(6):
            a = tau*j/6
            disk((.677*cos(a), -.133, .677*sin(a)), Y, .087, .068, GOLD, 7)
        for z, w, d, tone in [(.55, .32, -.15, GOLD), (.385, .175, -.205, SKY)]:
            outline([(0, z), (w, 0), (0, -z), (-w, 0)], d, .067, tone)


def lamp(p: V, key: str, glow: str, size: float = 1) -> None:
    """The opaque unlit panes are inset beneath a separately switchable luminous skin."""
    with place(p, scale=size):
        with block("Riveted storm lantern"):
            turned((0, 0, 0), [(-.216, .12), (-.189, .128), (-.157, .073), (-.119, .142),
                               (-.101, .139), (-.086, .109)], OXIDE, 12)
            turned((0, 0, 0), [(-.138, .124), (-.118, .144), (-.108, .144)], BRASS, 12)
            turned((0, 0, 0), [(-.104, .098), (.098, .119)], "Glass_234451", 8, smooth=False)
            for j in range(8):
                a = j*tau/8
                u = X*cos(a)+Y*sin(a)
                rod(u*.116-UP*.109, u*.139+UP*.1, .009, BRASS, 6)
            turned((0, 0, 0), [(.089, .155), (.103, .163), (.116, .145), (.154, .074),
                               (.19, .053), (.217, .073), (.236, .036)], SEA, 12)
            for h, r in [(.1, .161), (.19, .059), (.221, .071)]:
                disk(UP*h, UP, r, .014, GOLD, 12)
            ring(UP*.251, .036, .008, BRASS, Y, 12, 5)
            for h in [-.044, .038]:
                ring(UP*h, .124+h*.098, .0045, BRONZE, UP, 16, 5)
        with geo.pivot(key, (0, 0, 0)), block("Signal light"):
            turned((0, 0, 0), [(-.104, .106), (.098, .127)], glow, 8, smooth=False)


def cargo() -> None:
    """Interlocking pine boards, dovetailed corners and a paired linen tie."""
    with place((0, .0168, 0)):
        _case()


def _case() -> None:
    with block("Salt trade packing", .004):
        for j in range(5):
            box((0, (j-2)*.113, .025), (.798, .11, .05), CEDAR)
            box((0, (j-2)*.113, .457), (.796, .111, .044), PINE if j%2 else OAK)
        for sign in (-1, 1):
            for j in range(4):
                box((0, sign*.258, .099+j*.096), (.804, .048, .093), OAK if j%2 else PINE)
                box((sign*.38, 0, .099+j*.096), (.042, .469, .093), PINE if j%2 else CEDAR)
            for x in (-.324, .324):
                box((x, sign*.298, .232), (.077, .043, .457), SEA)
            for z in (.048, .433):
                box((sign*.408, 0, z), (.042, .58, .084), SEA)
            beam((.257*sign, .312*sign, .054), (-.257*sign, .312*sign, .43), .032, CEDAR, .067, Y)
    with block("Shipping straps"):
        for sign in (-1, 1):
            x = .27*sign
            pipe([(x, y, z) for y, z in [(-.305, .025), (-.305, .437), (-.28, .49), (.28, .49),
                                         (.305, .437), (.305, .025)]], .013, TWINE)
            for z in [.065, .405]:
                for side in (-1, 1):
                    rivet((.324*side, sign*.32, z), Y*sign, .015, GOLD)
            disk((.408*sign, 0, .263), X, .056, .056, OXIDE)
            ring((.435*sign, 0, .21), .065, .012, DARK_GOLD, X, 14)
        pipe([(-.26, -.069, .489), (-.095, -.074, .499), (.11, -.067, .504), (.28, -.07, .49)],
             .011, HEMP)
    emblem((0, -.338, .259), .099)


def bollard() -> None:
    with block("Spliced quay post", .008):
        box((0, 0, .039), (.56, .52, .078), CEDAR)
        box((0, 0, .09), (.504, .466, .053), OAK)
    with block("Capstan drum"):
        turned((0, 0, 0), [(.091, .202), (.152, .2), (.187, .161), (.48, .161), (.54, .203),
                            (.583, .212), (.611, .177)], SEA, 12, smooth=False)
        turned((0, 0, 0), [(.166, .188), (.195, .18), (.195, .163)], BRASS, 12)
        disk(UP*.551, UP, .215, .019, GOLD, 12)
        disk(UP*.611, UP, .168, .02, INK, 12)
        for j in range(7):
            a = j*tau/7
            rivet((.131*cos(a), .131*sin(a), .625), UP, .014, GOLD)
        turned((0, 0, .443), [(-.339, .051), (-.309, .071), (-.285, .05), (.285, .05),
                              (.309, .071), (.339, .051)], OXIDE, 10, X)
        for sign in (-1, 1):
            rivet((sign*.343, 0, .443), X*sign, .043, BRASS)
            for x in (-.197, .197):
                disk((x, sign*.168, .128), UP, .027, .026, BRASS, 6)
        wrap(UP*.302, UP, .187, 3.38, .171, .025, HEMP)
        pipe([(.058, .175, .23), (.202, .137, .169), (.201, -.03, .154),
              (.147, -.19, .265), (.166, -.154, .415), (.238, -.015, .51),
              (.222, .115, .431), (.061, .181, .339)], .022, TWINE, 7)
    geo.locator("Hitch", (.0, -.19, .363))
