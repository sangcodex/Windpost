"""Low-cost shipyard joinery and masonry in the Windpost architectural workshop."""
from __future__ import annotations

from math import cos

from geo import FRONT, V, Y, colors, outline, prism, rod, sweep
from palette import BRASS, BRONZE, GOLD

WOOD = colors("Wood","804930 a4582b 985028 b56433 a85e34 a76639 b77441")
OAK = colors("Wood","ae6938 b7703c ba7545 b96e3d a36438 9a592f")
SHALE = colors("Stone","555e67 596571 535b64 56616d 536372 67717a 716f71")
TAN = colors("Stone","beaa8c a29682 c1b199 b0a490 a1978c ab9d88")
FLAG = colors("Stone","757778 777978 696e73 6e7379 847e79 736e6c 727274")
SHAKES = colors("Roof","296372 26707b 2c6874 345c70 317b86 1e5468 387789")
PINE = "Wood_ca8750"
CORK = "Wood_c6925c"
BEAM = "Wood_593125"
TAR = "Wood_321f1f"
DARK = "Stone_353d4d"
SALT = "Stone_d6c2a3"
BLUE = "Paint_155269"
LAGOON = "Paint_227b7a"
JADE = "Metal_3b8277"
RED = "Paint_b13c2e"
BLACK = "Metal_262b35"
IRON = "Metal_354557"
OLD = "Brass_9a5527"
SUN = "Brass_e1a24c"
BONE = "Paint_f4d28c"
LANTERN = "Glow_fabe58"
MOSS = "Stone_507470"
SIDES = (-1,1)


def dot(p, r, color=BRASS, axis=FRONT, depth=.008):
    p = V(p)
    rod(p, p+axis*depth, r, color, 6, tip=r*.814)


def rhombus(x, y, z, w, h, color, depth=.011):
    outline([(x-w,z),(x,z+h),(x+w,z),(x,z-h)],y,depth,color)


def stripe(a,b,h,d,mat):
    # A longitudinal timber in the XZ plane with vertical end cuts.
    x,y,z = a
    u,_,v = b
    outline([(x,z-h/2),(u,v-h/2),(u,v+h/2),(x,z+h/2)],y,d,mat)


def worn(x1,x2,z1,z2,y,depth,mat,chip=.028,bevel=.008):
    """Hewn rectangular block with narrow front and back bevels."""
    def loop(d, at):
        a,b,c,e = x1+d,x2-d,z1+d,z2-d
        cut = min(chip,(b-a)*.25,(e-c)*.25)
        return [(x,at,z) for x,z in ((a+cut,c),(b-cut,c),(b,c+cut),(b,e-cut),
                                       (b-cut,e),(a+cut,e),(a,e-cut),(a,c+cut))]
    half = depth*.5
    sweep([loop(bevel,y+half),loop(0,y+half-bevel),
           loop(0,y-half+bevel),loop(bevel,y-half)],mat,smooth=False)


def plank(x1,x2,z1,z2,y,depth,color,bevel=.009):
    # Horizontal chamfers catch grazing light without a subdivision modifier.
    a,b = y-depth/2,y+depth/2
    shape = ((a+bevel,z1),(b-bevel,z1),(b,z1+bevel),(b,z2-bevel),
             (b-bevel,z2),(a+bevel,z2),(a,z2-bevel),(a,z1+bevel))
    prism([(x1,q,z) for q,z in shape],(x2-x1,0,0),color)


def lights(x,y,z,r,face_sign=-1):
    for j in range(-3,4):
        xx = x+j*r*3.417
        d = r*(1.24 if j==0 else .89)
        h = z+.7*r*cos(j*1.423)
        rhombus(xx,y,h,d*1.04,d*1.39,OLD)
        rhombus(xx,y+face_sign*.0059,h,d*.676,d, LANTERN if j==0 else BONE,.01)


def crest(x,y,z,r,side=-1):
    """A broken lozenge echoes the two halves of the whale lock."""
    axis = side*Y
    c = V((x,y,z))
    rod(c,c+axis*.012,r,BLACK,8)
    rod(c+axis*.012,c+axis*.018,r*.867,SUN,8)
    rod(c+axis*.018,c+axis*.022,r*.743,BLUE,8)
    for s in SIDES:
        poly = [(.075,.659),(.606,.057),(.315,-.274),(.173,-.113),(.387,.064),(-.062,.526)]
        outline([(x+r*s*a,z+r*s*b) for a,b in poly],y+side*.025,.009,GOLD)
    rhombus(x,y+side*.025,z,r*.096,r*.127,LANTERN)


def tides(x,y,z,span,h,mat):
    for s in SIDES:
        outer = ((.024,.08),(.33,.76),(.56,1),(.769,.815),(.877,.423),(.94,.35),(1,.475),
                 (.916,.072),(.744,.444),(.571,.514),(.355,.376),(.024,-.17))
        outline([(x+s*t*span,z+v*h) for t,v in outer],y,.012,mat)


def peg_strip(x,y,z0,z1,side):
    for z in (z0,z1):
        dot((x,y,z),.024,BRONZE,Y*side)
        dot((x,y+.008*side,z),.013,BRASS,Y*side,.006)
