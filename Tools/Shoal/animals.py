"""Assets and the named poses shared by the Blender preview and the WPM checks."""

FISH = {"SilverDart": .32, "Copperspot": .53, "SeventhLight": .75}
GULL = "RoseGull"
PUP = "ButtonSeal"
NAMES = (*FISH, GULL, PUP)

Turn = tuple[float, float, float]


def fish_pose(hook: bool = False) -> dict[str, Turn]:
    if hook:
        return {"Body": (-84, 0, 0), "Tail": (-4, -23, 0)}
    return {"Body": (-5, 0, 9), "Tail": (0, 31, 0)}


def gull_pose(land: bool) -> dict[str, Turn]:
    pose = {"Head": (-13, -29, 6)} if land else {"Head": (6, 5, 0)}
    for suffix, sign in [("L", -1), ("R", 1)]:
        pose["Wing"+suffix] = (-77, -9*sign, -75*sign) if land else (0, 0, -7*sign)
        pose["Tip"+suffix] = (0, 0, -23*sign) if land else (0, 0, 21*sign)
        pose["Foot"+suffix] = (0, 0, 0) if land else (118, 0, 0)
    return pose


def seal_pose(look: bool) -> dict[str, Turn]:
    if look:
        return {"Spine": (-11, 2, 0), "Head": (-12, -26, 12), "Tail": (-11, -25, 0),
                "ForeL": (0, 16, 0), "ForeR": (0, -16, 0), "HindL": (11, 5, 0), "HindR": (16, -7, 9)}
    return {"Spine": (8, -4, 0), "Head": (17, 9, 0), "Tail": (9, 18, 0),
            "ForeL": (0, 11, 0), "ForeR": (0, -13, 0), "HindL": (6, 11, 0), "HindR": (0, -4, 0)}
