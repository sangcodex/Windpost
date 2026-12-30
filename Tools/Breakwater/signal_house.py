"""A copper-clad lantern and half-shell mirror over a banded watch tower."""
from __future__ import annotations

from math import cos, pi, sin, tau

from bench import (BEAM, BLACK, BLUE, BONE, BRASS, BRONZE, DARK, FLAG, GOLD, IRON, JADE, LANTERN, OLD,
                   PINE, RED, SHALE, SIDES, SUN, WOOD, crest, dot, lights, rhombus)
from fittings import rim
from geo import (FRONT, UP, V, X, Y, beam, block, box, face, outline, pick, pipe, pivot, place, prism,
                 rod, turned)
from palette import CLAY, TRIM

PHASE = pi/12
SIDE_COUNT = 12


def _tower():
    with block("Slip-resistant footing"):
        box((0,0,.033),(4,4,.066),DARK)
        for i in range(5):
            for j in range(5):
                box(((i-2)*.796,(j-2)*.796,.085),(.787,.787,.051),pick(FLAG))
        for s in SIDES:
            box((s*1.907,0,.107),(.089,3.895,.014),OLD)
            box((0,s*1.907,.107),(3.717,.089,.014),OLD)
            for t in SIDES:
                turned((1.761*s,1.761*t,.109),[(0,.199),(.113,.174),(.147,.127)],IRON,8)
                dot((1.761*s,1.761*t,.255),.078,BRASS,UP,.021)
    with block("Salt-streaked batter and signal bands"):
        turned((0,0,0),[(.11,1.32),(.216,1.32),(.292,1.219),(3.519,.849)],DARK,12,
               phase=PHASE,smooth=False)
        base = .294
        for row in range(13):
            z = base+.245*row
            r = 1.241-.028*row
            textures = SHALE if row<3 else CLAY if 6<=row<9 else TRIM
            for i in range(SIDE_COUNT):
                # Paired courses with staggered joints stay flush on all twelve faces.
                angle = tau*i/SIDE_COUNT
                w = r*sin(PHASE)
                k = (.296 if (row+i)%2 else -.296)*w
                with place(rot=angle):
                    for start,end in ((-w,k),(k,w)):
                        a,b = start+.005,end-.005
                        f = (r-.028)/r
                        y = -r*cos(PHASE)
                        # The backing drum closes the wall. Only the top lip and the
                        # exposed return at each corner need geometry beyond the face.
                        lower = [V((p,y,z+.002)) for p in (a,b)]
                        upper = [V((p*f,y*f,z+.241)) for p in (a,b)]
                        mat = pick(textures)
                        face([*lower,*upper[::-1]],mat)
                        face([*upper,upper[1]+Y*.045,upper[0]+Y*.045],mat)
                        lo,hi = (lower[0],upper[0]) if start<0 and start==-w else (upper[1],lower[1])
                        face([lo,hi,hi+Y*.045,lo+Y*.045],mat)
        for z,r,mat in ((.819,1.196,IRON),(.915,1.193,JADE),(1.751,1.084,RED),
                        (2.494,.986,OLD),(3.296,.948,BLUE)):
            turned((0,0,z),[(0,r),(.084,r)],mat,12,phase=PHASE,smooth=False)
    with block("Small watch windows"):
        for j in (0,3,6,9):
            with place(rot=j*tau/SIDE_COUNT):
                z = 2.913
                dot((0,-.878,z),.197,BLUE,FRONT,.099)
                dot((0,-.978,z),.172,BRASS,FRONT,.014)
                dot((0,-.99,z),.139,BLACK,FRONT,.018)
                dot((0,-1.006,z),.113,LANTERN,FRONT,.015)
                for s in SIDES:
                    box((s*.037,-1.022,z),(.012,.017,.198),BEAM)
                box((0,-1.088,2.69),(.415,.235,.063),JADE)


def _entry():
    with block("Keeper's hatch and signal crank"):
        outline([(-.581,.11),(-.581,1.629),(-.468,1.847),(-.218,1.981),(.218,1.981),
                 (.468,1.847),(.581,1.629),(.581,.11)],-1.136,.267,BLUE)
        for s in SIDES:
            box((s*.51,-1.272,.878),(.125,.143,1.536),BEAM)
            box((s*.51,-1.293,.29),(.194,.151,.298),SHALE[2])
            box((s*.51,-1.291,1.521),(.172,.164,.133),OLD)
            beam((s*.51,-1.294,1.588),(s*.263,-1.294,1.882),.115,PINE,.117,Y)
            beam((s*.263,-1.294,1.882),(0,-1.294,1.944),.115,PINE,.117,Y)
        for j in range(8):
            x = (j-3.5)*.107
            h = 1.762-.292*(abs(x)/.428)**2
            box((x,-1.273,.116+h/2),(.103,.056,h),pick(WOOD))
        for z in (.361,1.201):
            box((0,-1.312,z),(.87,.042,.088),IRON)
            for i in range(-2,3):
                dot((i*.166,-1.336,z),.021,BRASS)
        crest(0,-1.316,1.553,.179)
        dot((-.33,-1.308,.807),.052,SUN,FRONT,.076)
        for i in range(2):
            box((0,-1.487+.151*i,.144+.062*i),(1.469-.248*i,.477-.107*i,.071),FLAG[1+i])
        with place(rot=.752):
            box((0,-1.129,.996),(.414,.248,.591),BLUE)
            box((0,-1.204,.996),(.341,.156,.443),OLD)
            dot((0,-1.279,.991),.16,BLACK,FRONT,.072)
            beam((0,-1.352,.997),(.121,-1.352,1.124),.048,BRASS,.042,Y)
            dot((.121,-1.349,1.124),.049,RED,FRONT,.146)
            rhombus(0,-1.259,1.244,.053,.049,LANTERN)


def _gallery():
    with block("Corbelled gallery"):
        turned((0,0,0),[(3.36,.929),(3.49,1.215),(3.598,1.284),(3.689,1.284)],
               BLUE,12,phase=PHASE,smooth=False)
        for z,r in ((3.58,1.312),(3.689,1.295),(3.948,.938),(5.013,1.021)):
            turned((0,0,z),[(0,r),(.058,r)],BRASS,12,phase=PHASE,smooth=False)
        turned((0,0,0),[(3.747,1.047),(3.852,1.045),(4.008,.867)],JADE,12,phase=PHASE)
        rim((0,0,4.142),1.223,.047,.052,IRON,UP,12)
        rim((0,0,4.172),1.239,.059,.034,BRASS,UP,12)
        for i in range(12):
            with place(rot=i*pi/6):
                beam((0,-.872,3.091),(0,-1.139,3.527),.126,BEAM,.089,X)
                box((0,-1.194,3.935),(.055,.054,.412),BLACK)
                if i%2==1:
                    rod((0,-.937,3.777),(0,-.937,5.086),.044,BLUE)
                    for z in (4.013,4.971):
                        rod((0,-.937,z),(0,-.937,z+.082),.065,BRASS)
        lights(0,-1.252,3.652,.031)
        for z in (3.977,4.911):
            rod((0,0,z),(0,0,z+.177),.098,BRONZE,12)
    with block("Verdigris roof and pelagic vane"):
        turned((0,0,0),[(5.056,1.147),(5.129,1.162),(5.215,.948),
                         (5.353,.684),(5.583,.212)],JADE,12,phase=PHASE,smooth=False)
        for i in range(12):
            with place(rot=i*tau/12+PHASE):
                pipe([(0,-1.151,5.136),(0,-.698,5.353),(0,-.211,5.583)],.023,BRONZE,5)
        turned((0,0,0),[(5.563,.249),(5.648,.15),(5.681,.067)],BRASS,12)
        rod((0,0,5.65),(0,0,6),.031,IRON)
        outline([(-.51,5.789),(-.297,5.935),(-.344,5.841),(.279,5.841),(.429,5.961),
                 (.389,5.805),(.44,5.691),(.274,5.757),(-.35,5.757),(-.298,5.682)],0,.044,GOLD)
        dot((0,0,5.954),.046,SUN,UP,.046)


def _lamp():
    center = (0,0,4.502)
    with pivot("Lantern",center), place(center), block("Revolving double-shell reflector and seven lamps"):
        # Seven gold lenses share one broad sector, leaving the keeper a shaded landward side.
        radius = .742
        for i in range(13):
            a,b = (i-6.5)*pi/13,(i-5.5)*pi/13
            def edge(scale,z):
                return [(radius*scale*sin(t),radius*scale*cos(t),z) for t in (a,b)]
            for r0,r1,z0,z1 in ((.793,1,-.369,-.211),(1,1,-.211,.207),(1,.793,.207,.372)):
                v,w = edge(r0,z0)
                q,p = edge(r1,z1)
                n = V((sin((a+b)/2),cos((a+b)/2),0))
                prism([v,w,p,q],n*.024,SUN if i%2 else GOLD)
                face([V(c)+n*.025 for c in (v,q,p,w)],JADE if i%2 else BLUE)
        for z in (-.39,.39):
            rod((0,0,z-.047),(0,0,z+.047),.615,OLD,16)
        turned((0,0,0),[(-.351,.163),(-.194,.277),(.18,.277),(.358,.169)],LANTERN,12)
        for j in range(-3,4):
            with place(rot=j*.377):
                rod((0,-.501,-.326),(0,-.501,.327),.023,BRASS)
                height = .237 if j==0 else .177 if abs(j)==1 else .129
                outline([(-.087,0),(0,height),(.087,0),(0,-height)],-.511,.046,BONE)
                rhombus(0,-.542,0,.062,height*.814,LANTERN)
        for z in (-.27,.274):
            rim((0,0,z),.539,.042,.047,BRASS,UP,16)


def beacon():
    _tower()
    _entry()
    _gallery()
    _lamp()
