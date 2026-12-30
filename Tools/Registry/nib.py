"""Metre offsets in the same local axes as HandR. The pen model is parented unrotated."""

from __future__ import annotations

from mathutils import Vector as V

GRIP = V((0.005, -0.074, 0.014))
TIP = V((0.019, -0.035, -0.100))
UP = -TIP.normalized()
ACROSS = V((1, 0, 0.19)).normalized()
OUT = UP.cross(ACROSS).normalized()
CLERK = V((0, 0, -0.706))
PAGE = 0.81716
TOP = 0.78316


def blender(q) -> V:
    x, y, z = q
    return V((-x, -z, y))


def writing(yaw: float = 9, lift: float = 0) -> dict[str, tuple[float, float, float]]:
    return {
        "ArmL": (-65, -8, 0),
        "ElbowL": (-6, 0, 0),
        "HandL": (0, 90, 0),
        "ArmR": (-52 - lift, yaw, 0),
        "ElbowR": (-38 + lift, 0, 0),
        "HandR": (0, 0, 0),
        "Head": (13, -11, -4),
    }
