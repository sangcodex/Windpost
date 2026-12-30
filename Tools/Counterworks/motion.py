"""Game-space pose samples in metres and degrees, also used by the packing checks."""
from math import acos, atan2, cos, degrees, hypot, sin

HEIGHT = 1.26
NOCK = .235
PULL = .805
SPAN = 1.21
RAKE = .135
BOW = .58
HINGE = .17
REACH = 1.29
LENGTH = hypot(SPAN,RAKE)


def bow_angles(draw):
    """For a draw in [0,1], return signed local yaw for the right arm and string."""
    a,b = HINGE,BOW-NOCK+PULL*draw
    c,d = SPAN-HINGE,RAKE+NOCK-BOW
    dot = (LENGTH**2-a*a-b*b-c*c-d*d)*.5
    u,v = a*c+b*d,a*d-b*c
    arm = atan2(v,u)+acos(dot/hypot(u,v))
    x,z = a+c*cos(arm)+d*sin(arm),b-c*sin(arm)+d*cos(arm)
    return degrees(arm),degrees(atan2(x,z)-atan2(SPAN,RAKE))


def rubble(index):
    """Landing targets in Unity root space, with fanned columns either side of the path."""
    row,col = divmod(index,4)
    side = -1 if col>=2 else 1
    outer = col in (0,3)
    x = side*((2.593 if outer else 1.249)+.083*(row-1)+.051*((index*3)%5-2))
    z = (1-row)*1.444+.078*side+.039*((index*5)%7-3)
    return x,z,-90.,(3,18,-9,-21,13,-22,7,14,-17,11,24,-4)[index],0.
