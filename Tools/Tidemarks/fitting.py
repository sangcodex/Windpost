"""Right-hand contact and mounting transforms in Unity space."""
from __future__ import annotations

from math import radians

from mathutils import Matrix, Vector

from layout import SLOTS

STYLES = ("Aegis","Kestrel","Solstice","Reef","Rivet")
ZERO = Vector((0.,0.,0.))
IDENTITY = Matrix.Identity(3)
U2B = Matrix(((-1,0,0),(0,0,-1),(0,1,0)))
B2U = U2B.transposed()
PALM = Vector((.014,-.075,.02))
LEFT_PALM = Vector((-.014,-.075,.02))
UP = Vector((0.,1.,0.))
FORWARD = Vector((0.,0.,1.))
HOLDS = ((-.315,.855,.383),(-.204,.985,.418),(-.409,.882,.366))
BELT = Vector((.094,.006,.15))
LEAN = -20.


def rotation(x=0,y=0,z=0):
    return Matrix.Rotation(radians(y),3,"Y") @ Matrix.Rotation(radians(x),3,"X") @ Matrix.Rotation(radians(z),3,"Z")


def sleeve(joints,goal,right=True):
    """Match HuntArm.Reach and HuntGrip.Wrist for a closed hand on +Y."""
    side = "R" if right else "L"
    shoulder = joints["Body"]+joints["Spine"]+joints["Arm"+side]
    elbow = joints["Elbow"+side]
    hand = joints["Hand"+side]
    offset = PALM if right else LEFT_PALM
    a,b = elbow.length,hand.length
    wrist = FORWARD.rotation_difference(UP).to_matrix()
    diff = Vector(goal)-wrist@offset-shoulder
    length = max(abs(a-b)+.003,min(a+b-.002,diff.length))
    axis = diff.normalized()
    along = (a*a-b*b+length*length)/(2*length)
    pole = Vector((-1 if right else 1,-.83,-.43))
    pole -= axis*pole.dot(axis)
    socket = axis*along+pole.normalized()*(max(0,a*a-along*along)**.5)
    upper = elbow.rotation_difference(socket).to_matrix()
    lower = (upper@hand).rotation_difference(axis*length-socket).to_matrix()@upper
    palm = shoulder+axis*length+wrist@offset
    return palm,{"Arm"+side:upper,"Elbow"+side:upper.transposed()@lower,
                 "Hand"+side:lower.transposed()@wrist}


def rack_mount(slot):
    _,point,yaw = SLOTS[slot]
    return Vector(point),rotation(y=yaw)
