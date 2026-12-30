"""Quayside ballast cradle with an exposed, red-lashed break point."""
from math import cos, pi, sin, tau

import geo

from bench import (BEAM, BLUE, BONE, BRASS, DARK, FLAG, GOLD, IRON, JADE, OAK, OLD, PINE, RED, SHALE,
                   SIDES, SUN, WOOD, crest, dot, lights, plank, tides, worn)
from fittings import HEMP, ROPE, coiled, gear, rim
from geo import (FRONT, UP, X, Y, U, beam, block, box, locator, outline, pick, pipe, pivot, place,
                 ring, rod, turned)

DROP = 1.92
CUT = 3.41
SHEAVE = 3.924
TRAVEL = .206


def _truss():
    with block("Footings"):
        for s in SIDES:
            x = 1.79*s
            worn(x-.263,x+.263,0,.186,0,.84,pick(SHALE))
            worn(x-.201,x+.201,.186,.4,0,.604,pick(FLAG))
            box((x,0,.438),(.33,.373,.083),BLUE)
            box((x,0,.486),(.351,.385,.032),OLD)
    with block("Derrick posts",.012):
        for s in SIDES:
            x = 1.79*s
            box((x,0,2.468),(.225,.254,3.973),pick(WOOD))
            beam((x,0,3.031),(s*.756,0,4.244),.145,BEAM,.148,Y)
            box((x,0,4.459),(.246,.268,.082),BLUE)
            for q in SIDES:
                beam((x,q*.32,.139),(x,0,1.123),.093,pick(OAK),.109,X)
    with block("Tide-branded crosshead"):
        plank(-2.114,2.114,4.15,4.413,0,.282,BEAM,.021)
        plank(-2.149,2.149,4.413,4.477,0,.326,PINE,.013)
        for s in SIDES:
            for q in SIDES:
                y = q*.145
                box((s*1.79,y,4.28),(.25,.037,.276),BLUE)
                crest(s*1.79,y*1.114,4.28,.113,q)
                box((s*1.788,y*.88,3.073),(.203,.028,.197),BLUE)
                dot((s*1.79,y,3.073),.049,BRASS,Y*q,.017)
                tides(s*.952,y,4.243,.378,.08,OLD)
            for z in (.885,1.707,2.82,3.846):
                box((1.79*s,0,z),(.253,.284,.072),IRON)
                box((1.79*s,0,z+.036),(.259,.293,.02),BRASS)
                dot((1.79*s,-.141,z),.021,SUN)
            box((s*2.007,0,4.32),(.108,.341,.317),JADE)
            for k in range(5):
                x = s*(1.736+.028*k)
                z = U(1.008,3.91)
                outline([(x-.006,z),(x,z+U(.18,.41)),(x+.01,z+.053)],-.128,.003,pick(OAK))
        lights(0,-.162,4.342,.031)
    with block("Fairlead"):
        for s in SIDES:
            box((.178,s*.177,4.078),(.154,.054,.446),IRON)
            dot((.178,s*.206,SHEAVE),.061,GOLD,s*Y,.018)
        rod((.178,-.227,SHEAVE),(.178,.227,SHEAVE),.036,OLD,8)

    with pivot("Sheave",(.178,0,SHEAVE)), block("Running block"):
        turned((.178,0,SHEAVE),[(-.14,.153),(-.114,.211),(-.051,.211),(-.046,.143),
                               (.046,.143),(.051,.211),(.114,.211),(.14,.153)],OLD,16,FRONT)
        for s in SIDES:
            rim((.178,.136*s,SHEAVE),.165,.029,.021,BRASS,Y*s,16)
            for i in range(6):
                a = tau*i/6
                dot((.178+.1*cos(a),.14*s,SHEAVE+.1*sin(a)),.013,BLUE,Y*s)
    with pivot("Drum",(1.79,-.246,1.343)), block("Brake drum"):
        coiled((1.79,-.231,1.343),.144,.205,Y,5)
        gear((1.79,-.367,1.343),.228,FRONT,teeth=10)
        rod((1.923,-.389,1.343),(1.923,-.509,1.343),.028,BRASS)
    with block("Return tackle"):
        # The hoisting side is inboard of the pillar and biased towards the operator.
        pipe([(.178-.178*cos(pi*k/12),0,SHEAVE+.178*sin(pi*k/12)) for k in range(7)],.036,ROPE)
        pipe([(.162,0,4.102),(.619,-.226,4.102),(1.462,-.232,4.102),(1.565,-.232,4.063),
              (1.631,-.232,3.932),(1.631,-.232,1.343)],.029,HEMP)
        box((1.461,-.099,4.084),(.117,.119,.426),IRON)
        box((1.461,-.297,4.063),(.098,.038,.311),OLD)
        box((1.461,-.192,4.233),(.131,.261,.061),OLD)
        rod((1.461,-.291,3.935),(1.461,-.123,3.935),.139,BLUE,12)
        rod((1.461,-.292,3.935),(1.461,-.331,3.935),.061,BRASS,8)


def _parting():
    for s in SIDES:
        z = SHEAVE if s>0 else 2.935
        with pivot("Rope" if s>0 else "Tail",(0,0,z)), block("Parting splice"):
            rod((0,0,z),(0,0,CUT+s*.021),.041,ROPE,9)
            for i in range(3):
                a = tau*i/3
                x,y = cos(a)*.023,sin(a)*.023
                rod((x,y,CUT+s*.039),(x*1.47,y*1.47,CUT),.019,HEMP,5,tip=.011)
            for i in range(4):
                a = CUT+s*(.023+.041*i)
                rod((0,0,a),(0,0,a+s*.038),.081-i*.004,RED if i!=2 else BONE,10)
            rod((0,0,CUT+.187*s),(0,0,CUT+.217*s),.073,OLD,10)
            # Each painted half separates with its line.
            pipe([(.134*cos(k*pi/10),0,CUT+s*.134*sin(k*pi/10)) for k in range(11)],.016,GOLD,6)
            # Trim the sloping end rings at the shear plane to keep the halves disjoint.
            geo.buf.vertices[:] = [(x,y,CUT if s*(z-CUT)<.004 else z) for x,y,z in geo.buf.vertices]
    locator("Cut",(0,0,CUT))
    locator("Hitch",(0,0,CUT))
    with pivot("Recovery",(0,0,CUT+TRAVEL)), block("Reeving line"):
        rod((0,0,CUT+TRAVEL),(0,0,CUT),.021,ROPE,7)


def _load():
    with block("Net fibres"):
        rows = ((1.965,.362),(2.106,.494),(2.302,.481),(2.411,.365),(2.606,.238),(2.825,.073))
        for i in range(8):
            for s in SIDES:
                vertices = []
                for k,(z,r) in enumerate(rows):
                    a = tau*(i+s*.5*k)/8
                    p = (r*cos(a),r*sin(a),z)
                    vertices.append(p)
                    if s==1 and 0<k<4:
                        rod((p[0],p[1],z-.027),(p[0],p[1],z+.027),.032,BEAM,5,tip=.027)
                pipe(vertices,.017,HEMP if s>0 else ROPE,5)
        for z,r in (rows[0],rows[2],rows[3]):
            ring((0,0,z),r,.024,HEMP,UP,16,5)
        coiled((0,0,2.815),.083,.109,UP,4)
        ring((0,0,2.926),.085,.026,OLD,FRONT,16,6)
        rod((0,0,2.938),(0,0,3.053),.055,IRON,10)
        rim((0,0,3.035),.069,.017,.026,BRASS,UP,10)
    with block("Breakwater ballast"):
        turned((0,0,0),[(DROP,.319),(1.974,.353),(2.108,.446),(2.255,.439),(2.396,.356)],
               DARK,12,smooth=False)
        for i in range(10):
            a = tau*i/10
            with place((.306*cos(a),.306*sin(a),2.18),a):
                turned((0,0,0),[(-.164,.052),(-.061,.157),(.116,.146),(.222,.068)],
                       pick(SHALE),6,smooth=False)
        for i in range(5):
            a = tau*i/5
            turned((.146*cos(a),.146*sin(a),2.42),[(-.11,.12),(.042,.119),(U(.111,.172),.051)],
                   pick(FLAG),6,smooth=False)
        turned((0,0,0),[(1.943,.355),(2.001,.415),(2.023,.423)],IRON,12,smooth=False)
        rim((0,0,1.97),.409,.018,.043,BRASS,UP,12)
        rim((0,0,2.27),.473,.066,.102,RED,UP,16)
        for s in SIDES:
            crest(0,s*.48,2.242,.124,s)
            box((0,s*.469,2.24),(.147,.026,.143),IRON)


def derrick():
    _truss()
    _parting()
    with pivot("Load",(0,0,2.216)):
        _load()
    locator("Impact",(0,0,DROP))
    return {"Tail":"Load", "Cut":"Rope", "Hitch":"Tail", "Recovery":"Rope", "Impact":"Load"}
