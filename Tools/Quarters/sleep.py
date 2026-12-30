"""Closed eyelids and soft crowns on the five existing expedition portraits."""
import sys
from math import cos, pi, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "Hunters"))
from build import FACES
import atelier
import headdress
import portrait
from atelier import Part, X, Z


def closed(face):
    lids = Part("Drowsing - lash line", "Head")
    for side in (-1, 1):
        stroke = []
        sizes = []
        for step in range(17):
            t = step / 16
            x = side * (.046 + .091 * t)
            z = 1.224 - .0122 * sin(pi * t) + .005 * t
            stroke.append(face.point(x, z, .0018))
            sizes.append(.00072 + .00252 * sin(pi * t) ** .46)
        lids.sweep(stroke, sizes, portrait.INK, 7, 1, Z)
        for dx in (.003, .008):
            start = .133 - dx
            lids.sweep([face.point(side * x, z, .0023) for x, z in
                        ((start, 1.226 - .5 * dx), (start + .006, 1.226), (start + .011, 1.228))],
                       [.0016, .00125, .00022], portrait.INK, 5, 2, Z)


def crown(face, style):
    # Draw each lock over the ellipsoidal crown, easing off at the temples.
    layer = Part("Under the hat - night locks", "Head")
    for j in range(11):
        start = (j - 5) * .0365
        path = []
        sizes = []
        for step in range(17):
            t = step / 16
            x = start + .022 * sin(t * pi + style * .74)
            phi = 1.35 - 2.27 * t + .06 * sin(style * .81 + j)
            arc = sqrt(max(.01, 1 - (x / .23) ** 2))
            y = .03 - .19 * sin(phi) * arc
            z = 1.309 + .198 * cos(phi) * arc
            path.append((x, y, z))
            taper = .04 + .96 * sin(pi * t) ** .52
            sizes.append((.029 * taper, (.019 + .007 * sin(j + style) ** 2) * taper))
        layer.sweep(path, sizes, face.hair if j % 3 else face.shade, 10, 2, X)
        layer.sweep([(x - .006, y, z + .019 * sin(pi * i / 16)) for i, (x, y, z) in enumerate(path)],
                    [.00041 + .0034 * sin(pi * i / 16) for i in range(17)], face.glint, 6, 1, X)
    if style == 1:
        for side in (-1, 1):
            headdress.braid(face, side)


def build():
    atelier.reset()
    atelier.SOURCE = HERE.parents[1] / "ArtSource" / "Quarters"
    for style, (look, colors) in enumerate(FACES.items()):
        first = len(atelier.PARTS)
        # Use the original face proportions, freckles, fringe, ears and nape.
        portrait.FACE["Resting"] = tuple(colors.split())
        face = portrait.Portrait("Resting")
        closed(face)
        crown(face, style)
        group = look + "Asleep"
        pin = atelier.pivot(group, (0, -.009, 1.049))
        pin.location.x = (style - 2) * .56
        for part in atelier.PARTS[first:]:
            if part.bone == "Blink":
                part.faces.clear()
            else:
                part.bone = group
                part.name = look + " - " + part.name
    atelier.finish("Dreams", True)


if __name__ == "__main__":
    build()
