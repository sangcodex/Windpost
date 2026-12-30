"""Identity-specific facial geometry in the common Head and Blink coordinate frames."""

from __future__ import annotations

from math import exp

import atelier
import portrait
from atelier import Part, X, Y, Z
from dress import compass
from portrait import LIGHT


class CrewFace(portrait.Portrait):
    def __init__(self, identity: str) -> None:
        self.knight = identity == "knight"
        self.mage = identity == "mage"
        super().__init__("Courier")

    def section(self, z):
        rx, ry, y = super().section(z)
        # A fuller lower jaw and wider temples, or a fine, pointed chin.
        w = exp(-(((z - 1.102) / 0.087) ** 2))
        if self.knight:
            return rx * (1 + 0.089 * w), ry * (1 + 0.061 * w), y - 0.003 * w
        if self.mage:
            return rx * (1 - 0.089 * w), ry * (1 - 0.041 * w), y
        return rx, ry, y

    def sculpt(self, x, z):
        shape = super().sculpt(x, z)
        if self.knight:
            shape -= 0.011 * portrait.gauss(abs(x), z, 0.075, 1.27, 0.073, 0.031)
            shape -= 0.008 * portrait.gauss(x, z, 0, 1.192, 0.033, 0.033)
        if self.mage:
            shape += 0.005 * portrait.gauss(x, z, 0, 1.186, 0.034, 0.033)
        return shape

    def face(self):
        super().face()
        if not (self.knight or self.mage):
            return
        detail = atelier.PARTS[-1]
        # Move the existing lip and smile together along the local skin surface.
        for j, (x, y, z) in enumerate(detail.verts):
            if z >= 1.148 or abs(x) > 0.062:
                continue
            if self.knight:
                a = x * 1.12
                b = 1.128 + (z - 1.128) * 0.64 - 0.127 * x + 0.003
            else:
                a = x * 0.725
                b = 1.126 + (z - 1.128) * 0.41 + 0.003
            detail.verts[j] = (a, y + self.y(a, b) - self.y(x, z), b)
        detail.slots = {self.skin if k == self.rose else k: v for k, v in detail.slots.items()}
        touch = Part("Portrait - personal mark", "Head")
        if self.knight:
            # A pale, curved nick below the left eyebrow survives every change of costume.
            line = [
                self.point(x, z, 0.0017) for x, z in ((0.149, 1.211), (0.14, 1.191), (0.116, 1.161), (0.102, 1.151))
            ]
            touch.sweep(line, [0.0003, 0.0046, 0.0039, 0.0005], "Skin_OldScar_FFD7AE", 7, 3)
            touch.sweep([v + X * 0.003 for v in line], [0.0003, 0.0012, 0.001, 0.0004], "Skin_ScarEdge_974536", 6, 3)
        else:
            touch.oval(self.point(-0.106, 1.165, 0.002), (0.0046, 0.003, 0.0046), self.shade, 8, 6)
            compass(touch, self.point(0.125, 1.168, 0.004), 0.014, LIGHT, "Eye_Star_BB86F9")

    def portrait(self):
        super().portrait()
        eyes = atelier.PARTS[-2]
        if not (self.knight or self.mage):
            return
        atelier.PARTS.pop()  # Replace only the brows. The moving lashes still belong to Blink.
        for j, (x, y, z) in enumerate(eyes.verts):
            s = -1 if x < 0 else 1
            u = abs(x) - 0.087
            a = s * ((0.083 + 1.071 * u) if self.knight else (0.092 + 1.103 * u))
            b = 1.222 + (z - 1.222) * (0.781 if self.knight else 0.896) + (0.118 if self.knight else 0.213) * u
            eyes.verts[j] = (a, y + self.y(a, b) - self.y(x, z), b)
        brow = Part("Eyes - arched brows", "Head")
        for s in (-1, 1):
            if self.knight:
                ridge = [(0.033, 1.259), (0.059, 1.267), (0.099, 1.281), (0.127, 1.281), (0.151, 1.271)]
                thickness = [0.0028, 0.0115, 0.012, 0.0071, 0.001]
            else:
                ridge = [(0.049, 1.274), (0.071, 1.289), (0.105, 1.294), (0.126, 1.284), (0.144, 1.277)]
                thickness = [0.001, 0.005, 0.0052, 0.0039, 0.0008]
            points = [self.point(s * x, z + (0.004 if s < 0 else 0), 0.0045) for x, z in ridge]
            brow.sweep(points, thickness, self.shade, 9, 3, Z)
            if self.mage:
                for j in range(3):
                    end = self.point(s * (0.16 + j * 0.003), 1.25 + j * 0.008, 0.006)
                    start = self.point(s * (0.142 - 0.005 * j), 1.242 + 0.006 * j, 0.009)
                    mid = (start + end) * 0.5 - Y * 0.002
                    eyes.sweep([start, mid, end], [0.0044, 0.0035, 0.0002], portrait.INK, 7, 3)
