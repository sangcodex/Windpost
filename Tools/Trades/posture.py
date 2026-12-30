"""Sample rigid actors in Unity metres with the rotation order of Pose.Turn."""

from __future__ import annotations

from math import cos, radians, sin

from mathutils import Matrix as M
from mathutils import Vector as V

GRIP = V((0.014, -0.075, 0.020))
SIDE = V((-0.234, 0.587, 0.076))


def rotation(x: float, y: float, z: float) -> M:
    return M.Rotation(radians(y), 4, "Y") @ M.Rotation(radians(x), 4, "X") @ M.Rotation(radians(z), 4, "Z")


def spin(q, attitude) -> M:
    point = V(q)
    m = attitude if isinstance(attitude, M) else rotation(*attitude)
    return M.Translation(point) @ m @ M.Translation(-point)


def skeleton(actor: dict, position, pose: dict) -> dict:
    origin = M.Translation(position)
    turns = {"": origin}

    def solve(key):
        if key not in turns:
            joint = actor[key]
            upstream = solve(joint.owner)
            turns[key] = upstream @ spin(joint.pos, pose[key]) if key in pose else upstream
        return turns[key]

    for k in actor:
        solve(k)
    return turns


def mount(rig: dict) -> M:
    return rig["HandR"] @ M.Translation(SIDE + GRIP)


# Work sites relative to each stall's Frame. At rest use the stall's Owner or Call socket.
SITES = (
    (-0.037, -0.433),
    (-0.751, -0.377),
    (0.206, -0.364),
    (-0.275, -0.250),
    (0.029, -0.406),
    (-0.541, -0.265),
)


def site(i: int) -> V:
    x, z = SITES[i - 1]
    return V((x, 0, z))


def worker(i: int, q: float) -> dict:
    """Sample the contact motion. q spans [-1, 1] in phase with the appropriate instrument."""
    pitch = (
        -82 - 7 * q,
        -84 - 5 * q,
        -96.3 - 8.05 * q - 0.4 * q * q,
        -85 - 4 * q,
        -68.35 - 7.3 * abs(q),
        -71 + 6.2 * q,
    )[i - 1]
    return {
        "Head": (11, -9, -4),
        "ArmR": (pitch, 0, 0),
        "ElbowR": (-14, 0, 0),
        "HandR": (32, 0, 0),
        "ArmL": (-56, 0, 3) if i != 6 else (-8, 0, 17),
        "ElbowL": (-29 if i != 6 else -2, 0, 0),
        "HandL": (0, 6, 0),
    }


def device(i: int, q: float, forward: bool = True) -> tuple[float, dict]:
    """The first element is the lifted pestle, in metres, and the others are local angles."""
    pivot = (
        (-36 * (1 + q), 0, 0),
        (0, 180 * q, 0),
        (0, 0, 0),
        (0, 0, 180 * q),
        (0, 0, 13.77 * q),
        (0, 0, 9.36 * q),
    )[i - 1]
    keys = {"Device": pivot}
    if i == 5:
        # The tongue trails the yoke by 107 ms. Check both directions of travel.
        shift = 0.107 * 4.676
        tangent = max(0, 1 - q * q) ** 0.5 * (1 if forward else -1)
        keys["Clapper"] = (0, 0, -1.205 * 13.77 * (q * cos(shift) - tangent * sin(shift)))
    if i == 6:
        keys["PanL"] = keys["PanR"] = (0, 0, -pivot[2])
    return (0.062 * (1 + q) if i == 3 else 0), keys


def greeting(q: float) -> dict:
    return {
        "Spine": (2, 0, 0),
        "Head": (2 * q, 4 * q, 2 * q),
        "ArmL": (-24, 0, 88),
        "ElbowL": (-20, 15, 45 + 14 * q),
        "ArmR": (-25, 0, -8),
        "ElbowR": (-22, 0, 0),
    }


def gait(phase: float, amount: float) -> tuple[dict, V]:
    """Unarmoured walking branch of Pose.Person at a speed up to 1.08 m/s."""
    left = amount * sin(phase)
    cos_step = amount * cos(phase)
    breath = sin(4.09 * phase)
    turns = {
        "Body": (0, 6 * left, -2.6 * left),
        "Spine": (2, -13 * left, 3 * left),
        "Head": (2 * breath, 4 * left + 4 * cos(phase), 2 * sin(2.314 * phase)),
        "Scarf": (6 * breath + 18 * amount, 10 * cos(phase) + 7 * left, 5 * cos(phase)),
        "Bag": (7 * cos_step, -6 * left, -4 * left),
    }
    for side, sign in zip("LR", (1, -1), strict=True):
        turns["Arm" + side] = (-21 * left * sign, 0, (2 + 3 * amount) * sign)
        turns["Elbow" + side] = (-5, 0, 0)
        thigh = 25 * sign * left - 5 * amount
        knee = max(0, -sign * cos_step) * 26
        for group, x in (
            ("Leg", thigh),
            ("Knee", knee),
            ("Foot", -0.56 * (knee + thigh)),
            ("Coat", thigh * 0.82),
        ):
            turns[group + side] = (x, 0, 0)
    return turns, V((0.024 * left, 0.008 * abs(left) + 0.008 * breath, 0))


def _smooth(a: float, b: float, x: float) -> float:
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _fade(a, b, alpha: float) -> M:
    p = rotation(*a).to_quaternion()
    q = rotation(*b).to_quaternion()
    return p.slerp(q, alpha).to_matrix().to_4x4()


# Sample the key times in the outbound half of ShopRounds. Inbound reverses the trajectory.
BEATS = (
    0,
    0.29,
    0.311,
    0.321,
    0.38,
    0.45,
    0.53,
    0.6,
    0.655,
    0.711,
    0.762,
    0.821,
    0.893,
    0.977,
    1.04,
    1.23,
    1.4,
    1.62,
    1.84,
    1.98,
    2.093,
    2.159,
    2.29,
    2.432,
    2.515,
)


def recess(i: int, call, q: float, phase: float, age: float, held=False) -> tuple[V, dict]:
    """Recreate ShopRounds interpolation with independently sampled gait and instrument phases."""
    back = _smooth(0.29, 1.03, age)
    across = _smooth(1.04, 2.093, age)
    rest = _smooth(0.42, 0.976, back)
    pace = 0 if held else max(1.19 * back * (1 - back), 3.89 * across * (1 - across))
    walk, offset = gait(phase, pace / 1.08)
    at_bench = worker(i, q)
    wave = greeting(q)
    point = site(i)
    point.z += (-0.55 - point.z) * back
    origin = point.lerp(V(call), across) + offset * rest
    for key in ("Body", "Spine", "ArmL", "ElbowL", "HandL", "ArmR", "ElbowR", "HandR"):
        angle = walk.get(key, (0, 0, 0))
        if rest < 1:
            walk[key] = _fade(at_bench.get(key, (0, 0, 0)), angle, rest)
        elif key in ("ArmR", "ElbowR") and across > 0.97:
            walk[key] = _fade(angle, wave[key], _smooth(1.956, 2.186, age))
        elif key in ("ArmL", "ElbowL") and age > 2.094:
            walk[key] = _fade(angle, wave[key], _smooth(2.094, 2.49, age))
    walk["Head"] = (11, -9, -4) if age < 0.32 else (-3, 25 * sin(phase), -1)
    return origin, walk
