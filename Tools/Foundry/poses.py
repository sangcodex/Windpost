"""Unity-space animation samples for the workshop and the five shrines."""
from __future__ import annotations

from math import pi, sin

from mathutils import Matrix, Vector

from fitting import rotation


def pose(name,u):
    """Return per-joint local bases and offsets from the rest pose for u in [0,1]."""
    changes = {}
    offsets = {}
    if name=="TideAnchor":
        changes["Drive"] = rotation(z=195*u)
        offsets["Gate"] = Vector((0,.126*u,0))
    elif name=="EmberAnchor":
        changes["Drive"] = rotation(x=29*u)
        changes["Bellows"] = Matrix.Diagonal((1.,1.-.085*u,1.))
        changes["ShardL"] = rotation(z=21*u)
        changes["ShardR"] = rotation(z=-21*u)
    elif name=="GaleAnchor":
        changes["Drive"] = rotation(y=360*u)
        for i in range(5):
            changes[f"Reed{i}"] = rotation(x=7*sin(pi*2*u+i*1.22)*sin(pi*u))
    elif name=="GlimmerAnchor":
        changes["Drive"] = rotation(z=90*u)
        changes["Meridian"] = rotation(y=18*sin(pi*2*u))
        changes["Orbit"] = rotation(z=-180*u)
    elif name=="GroveAnchor":
        changes["LeafL"] = rotation(z=17*u)
        changes["LeafR"] = rotation(z=-17*u)
        offsets["Drive"] = Vector((0,.099*u,0))
    elif name=="MarkVise":
        pull = min(1,u*1.5625)
        changes["Drive"] = rotation(x=400*pull)
        offsets["JawL"] = Vector((.02*pull,0,0))
        offsets["JawR"] = Vector((-.02*pull,0,0))
        offsets["Press"] = Vector((0,-.049*max(0,(u-.64)/.36),0))
    else:
        changes["Rim"] = rotation(z=90*u)
        changes["Core"] = rotation(z=-270*u)
    return changes,offsets


# Uniform scale and local +Z offset from the existing Tidearms Socket.
SADDLES = {"Gauge":(1.,.016),"Egret":(.716,.034),"Ephemeris":(.755,.0),"Undertow":(.768,.012),
           "Keel":(1.,.016),"Breaker":(.715,.031),"SevenLamps":(.914,.026)}


def present(offsets):
    """Open the right glove, supporting a raised seal just past the fingers."""
    from fitting import sleeve
    palm,gesture = sleeve(offsets,(-.204,.985,.418))
    for i in range(4):
        gesture["DigitR"+str(i)] = rotation((1.5-i)*6,0,2*i-26)
        gesture["TipR"+str(i)] = rotation(z=5*i-78)
    gesture["ThumbR"] = rotation(17,0,21)
    return palm+Vector((0,.061,.106)),gesture
