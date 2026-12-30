"""Saltware for the east mess. The trays enter at the north end."""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / name) for name in ("Hearth", "Characters")]
import atelier
from atelier import Part, V, X, Y, Z, pivot
from joinery import (
    AMBER, BRONZE, CHERRY, CLAY, CREAM, GLAZE, GOLD,
    SAGE, SEA, SIDES, SILVER, TAR, TRIM, WINE,
    hoop, plank, spindle, stud,
)


def place(mat, side, row):
    x, y = side * .457, row * 1.61
    glaze = [GLAZE, SEA, TINT][row + 1]
    spindle(mat, x, y, [(0, .112), (.012, .14), (.029, .181), (.046, .188),
                        (.051, .186), (.043, .163), (.021, .131)], CLAY, 20)
    hoop(mat, (x, y, .05), .184, .0051, glaze, 22, X, Y)
    hoop(mat, (x, y, .041), .157, .0022, GOLD, 22, X, Y)
    # Each dock stamps a different sum of gold dots onto its side of the table.
    count = 3 + row * 2 + (side > 0)
    for j in range(count):
        phi = (j - .5 * (count - 1)) * .217
        point = (x + side * .171 * cos(phi), y + .171 * sin(phi), .047)
        stud(mat, point, .0077, GOLD, Z)
    y -= side * .343
    x = side * .366
    spindle(mat, x, y, [(0, .048), (.015, .057), (.063, .078), (.128, .073),
                        (.148, .079), (.151, .073), (.118, .064)], glaze, 15)
    hoop(mat, (x, y, .145), .078, .0043, TRIM, 15, X, Y)
    mat.disk((x, y, .122), Z, .066, .004, "Ceramic_SpicedTea_672F20", 15)
    a = [(x + side * (.056 + .063 * sin(pi * j / 8)), y, .079 + .048 * cos(pi * j / 8)) for j in range(9)]
    mat.sweep(a, [.014, .014, .011, .01, .009, .009, .011, .014, .016], CLAY, 6, 1, Y)
    x, y = side * .461, y + side * .665
    plank(mat, (x, y, .006), (.403, .144, .011), SAGE if side < 0 else WINE, .004)
    for j in (-1, 1):
        plank(mat, (x + side * (j * .179), y, .012), (.008, .144, .002), CREAM, .001)
    mat.sweep([(x - side * .074, y, .029), (x + side * .029, y, .022), (x + side * .143, y, .022)],
              [.007, .008, .013], BRONZE, 7, 3, Y)
    mat.oval((x - side * .109, y, .025), (.051, .038, .012), SILVER, 10, 5)
    stud(mat, (x + side * .148, y, .022), .016, GOLD, Z)


TINT = "Ceramic_RustRed_C5623F"


def candle(holder, row):
    y = row * 1.61
    spindle(holder, 0, y, [(.027, .127), (.043, .141), (.052, .138), (.066, .102),
                            (.076, .071), (.191, .032), (.235, .064), (.251, .065),
                            (.268, .114), (.29, .118), (.301, .108), (.282, .079)], BRONZE, 14)
    for z, radius in [(.071, .082), (.143, .049), (.238, .064), (.296, .116)]:
        hoop(holder, (0, y, z), radius, .0063, GOLD, 14, X, Y)
    top = .484 + .034 * row
    spindle(holder, 0, y, [(.279, .058), (.307, .061), (top - .027, .057),
                            (top, .054), (top - .017, .033)], CLAY, 14)
    for i in range(5):
        a = i * tau / 5 + .143 * row
        direction = V((cos(a), sin(a), 0))
        c = direction * .056 + Y * y + Z * (top - .016)
        end = c - Z * (.046 + .037 * sin(5 * i + row))
        holder.sweep([c - direction * .008, c, end], [.011, .009, .006], CREAM, 7, 1)
        holder.oval(end, (.008, .008, .013), CREAM, 7, 4)
    holder.disk((0, y, top + .004), Z, .0046, .052, TAR, 6)
    name = "Flame" + str(row + 1)
    p = V((0, y, top + .011))
    pivot(name, p, "Table")
    wick = Part("Salt flame", name)
    wick.sweep([p, p + Z * .022, p + Z * .061 + X * .003, p + Z * .101 - X * .013],
               [.002, .022, .014, .00092], AMBER, 8, 3, X)


def main():
    atelier.reset()
    atelier.SOURCE = HERE.parents[1] / "ArtSource" / "Quarters"
    pivot("Table", (0, 0, 0))
    mat = Part("Six port marks and cups", "Table")
    holder = Part("Taper holders and melted wax", "Table")
    for row in (-1, 0, 1):
        candle(holder, row)
        for side in SIDES:
            place(mat, side, row)
    for side in SIDES:
        c = V((side * .353, -2.209, .004))
        holder.disk(c, Z, .161, .008, "Wood_Cork_B47448", 18)
        hoop(holder, c + Z * .004, .145, .004, CHERRY, 18, X, Y)
        for j in range(7):
            stud(holder, c + X * (.027 * (j - 3)) + Z * .004, .006, GOLD if j < 6 else WINE, Z)
    atelier.finish("WatchSupper", True)


if __name__ == "__main__":
    main()
