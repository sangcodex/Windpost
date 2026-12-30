"""Castellan workstation measurements in Unity local metres and ZXY Euler angles."""
from __future__ import annotations

BOARD = (0, .839, .55)
KNIFE = (.010675, -.082067, .004)
BLADE = (-155, -90, 0)
SERVICE = (0, .0325, .161)


def cooking(lift: float) -> dict[str, tuple[float, float, float]]:
    """Arm at the fish for cooking(0), knife raised for cooking(1)."""
    if not 0 <= lift <= 1:
        raise ValueError("Lift must be normalized")
    return {
        "ArmL": (-72.6, 0, 0), "ElbowL": (-17.4, 0, 0), "HandL": (0, -90, 0),
        "ArmR": (-69 - 11 * lift, 12, 0), "ElbowR": (-39, 0, 0), "HandR": (54.969, 119.419, 9.553),
    }
