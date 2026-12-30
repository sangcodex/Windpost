"""Interlocking walk surfaces, built-up posts and one full story of stairs."""
from __future__ import annotations

from math import cos, pi, sin

from geo import UP, X, Y, beam, block, box, face, outline, pick, place, prism, turned
from palette import BRASS, BRONZE, GOLD

from bench import (BEAM, BLUE, DARK, FLAG, IRON, JADE, LAGOON, OAK, OLD, PINE, SALT, SIDES, SUN,
                   TAN, TAR, WOOD, dot, plank, rhombus)


def _course(x1,x2,y1,y2,mat):
    # Four inset top edges around the wearing face, no bevel on the bearing surface.
    from geo import sweep
    rings = []
    for z,d in ((-.069,0),(-.009,0),(0,.009)):
        rings.append([(x1+d,y1+d,z), (x2-d,y1+d,z), (x2-d,y2-d,z), (x1+d,y2-d,z)])
    sweep(rings,mat,smooth=False)


def oak_floor():
    with place((0,0,-.0018)), block("Port sole and exposed joists"):
        box((0,0,-.093),(4,4,.068),TAR)
        for j in range(5):
            box((0,(j-2)*.942,-.1371),(3.982,.121,.0422),BEAM)
        for side in SIDES:
            box((1.941*side,0,-.1371),(.118,4,.0422),OAK[4])
        for j in range(16):
            x = j*.25-2
            y = .583*((j*2)%5-2)
            for a,b in ((-2,y),(y,2)):
                _course(x+.001,x+.249,a+.001,b-.001,pick(OAK))
                for k in (a+.068,b-.068):
                    dot((x+.119,k,-.006),.014,BRONZE,UP,.0063)
                v = 1.372 if b==2 else -1.372
                face([(x+.043,v-.141,.0002),(x+.047,v-.117,.0002),(x+.062,v+.021,.0002),
                      (x+.071,v+.035,.0002),(x+.088,v+.18,.0002)],pick(WOOD))
        for s in SIDES:
            box((1.916*s,0,-.037),(.013,3.831,.0748),OLD)
            box((0,1.916*s,-.037),(3.854,.013,.0748),OLD)
            for t in SIDES:
                x,y = 1.857*s,1.857*t
                prism([(x-.117*s,y+.119*t,.0009),(x+.119*s,y+.119*t,.0009),
                       (x+.119*s,y-.117*t,.0009)],(0,0,-.009),IRON)
                dot((x+.064*s,y+.064*t,-.004),.023,GOLD,UP,.0058)


def stone_floor():
    with place((0,0,-.004)), block("Coursed paving and recessed joints"):
        box((0,0,-.11),(4,4,.092),DARK)
        for j in range(7):
            y = 4*j/7-2
            cuts = [-2,-1.2,-.4,.4,1.2,2] if j%2==0 else [-2,-1.6,-.8,0,.8,1.6,2]
            for a,b in zip(cuts,cuts[1:]):
                _course(a+.004,b-.004,y+.004,y+4/7-.004,pick(FLAG))
        for s in SIDES:
            for j in range(4):
                q = .985*(j-1.5)
                box((1.818*s,q,-.013),(.034,.97,.0268),TAN[j])
                box((q,1.818*s,-.013),(.97,.034,.0268),TAN[j])
            for t in SIDES:
                x,y = s*1.815,t*1.815
                ring = [(x+a,y+b,.0011) for a,b in ((0,.152),(.159,0),(.002,-.152),(-.15,0))]
                prism(ring,(0,0,-.017),DARK)
                dot((x,y,-.004),.068,OLD,UP,.0056)
    with place((0,0,-.004)), block("Low relief pilot's rose"):
        turned((0,0,0),[(-.017,.431),(.001,.431)],DARK,24)
        for j in range(8):
            a = j*pi/4
            u = X*cos(a)+Y*sin(a)
            v = Y*cos(a)-X*sin(a)
            length = .578 if j%2==0 else .323
            for s in SIDES:
                face([pt+UP*.002 for pt in (u*.089,u*.15+v*(s*.087),u*length)],
                     OLD if s<0 else SALT)
        dot((0,0,-.006),.14,JADE,UP,.009)
        dot((0,0,-.006),.091,BRASS,UP,.01)


def oak_pillar():
    with block("Scarf joint and square footing",.006):
        box((0,0,1.5),(.199,.199,2.86),BEAM)
        for z,w,h,mat in ((.094,.25,.188,DARK),(.204,.237,.036,OLD),
                          (.301,.218,.16,BLUE),(.401,.237,.049,IRON),
                          (2.628,.227,.063,BLUE),(2.717,.219,.12,OAK[1]),
                          (2.792,.226,.045,OLD),(2.871,.243,.117,BLUE),
                          (2.96,.25,.08,BEAM)):
            box((0,0,z),(w,w,h),mat)
    with block("Inset stave and brass tide marks"):
        for j in range(4):
            with place(rot=pi*j/2):
                outline([(-.072,.467),(0,.433),(.072,.467),(.072,2.532),(0,2.594),(-.072,2.532)],
                        -.101,.009,OAK[j])
                for s in SIDES:
                    box((s*.047,-.105,1.513),(.008,.008,1.759),BEAM)
                for h in (.596,2.419):
                    rhombus(0,-.109,h,.046,.136,OLD)
                    rhombus(0,-.112,h,.033,.072,GOLD)
                for h in (.304,2.869):
                    dot((0,-.11,h),.026,BRASS,depth=.013)


def stairs():
    rise = 3/16
    with block("Sixteen water-shedding treads"):
        for j in range(16):
            h = (j+1)*rise
            y = 2-j*.25
            mat = pick(OAK)
            with place((0,y-.125,h-.042)):
                plank(-.96,.96,-.042,.042,0,.25,mat)
                box((0,.066,.0309),(1.77,.021,.0222),BLUE if j%4 else OLD)
                if j in (0,3,7,11,15):
                    for side in SIDES:
                        dot((side*.731,.033,.032),.016,BRONZE,UP,.0098)
            box((0,y-.068,h-.127),(1.758,.061,.121),BEAM)
    with block("Twin cheek boards"):
        for s in SIDES:
            x = .847*s
            cheek = [(x,-1.994,2.72),(x,-1.994,2.935),(x,1.827,.088),
                     (x,1.827,0),(x,1.638,0)]
            prism(cheek,(s*.1,0,0),BEAM)
            box((s*.89,1.856,.064),(.115,.214,.128),BEAM)
            for j in (4,8,12):
                h = j*rise
                box((s*.847,2-j*.25,h*.5-.088),(.142,.144,h-.176),BEAM)
                box((s*.847,2-j*.25,.084),(.158,.152,.168),BLUE)
                box((s*.847,2-j*.25,.188),(.153,.15,.041),OLD)
    with block("Guard posts and hand-turned caps"):
        for s in SIDES:
            x = .883*s
            for k,j in enumerate((0,3,6,9,12,15)):
                y = 1.875-.25*j
                h = (j+1)*rise
                box((x,y,h+.412),(.107,.111,.856),BEAM)
                box((x,y,h+.083),(.128,.128,.166),BLUE)
                box((x,y,h+.177),(.128,.128,.024),OLD)
                box((x,y,h+.721),(.125,.126,.113),PINE)
                dot((x+s*.059,y,h+.74),.023,BRASS,X*s)
                if k in (0,5):
                    box((x,y,h+.871),(.143,.143,.174),BLUE)
                    box((x,y,h+.958),(.148,.148,.026),OLD)
                    turned((x,y,h+.967),[(0,.099),(.048,.081),(.091,.01)],
                           JADE,4,phase=pi*.25,smooth=False)
            for z,h,w,c in ((.835,.09,.108,BEAM),(.876,.029,.122,PINE),(.38,.059,.058,BEAM)):
                beam((x,1.9,z+rise-.019),(x,-1.9,z+3+.019),w,c,h,X)
            for j in (0,3,6,9,12):
                y = 1.875-.25*j
                h = (j+1)*rise+.333
                beam((x,y,h),(x,y-.75,h+1.046),.041,LAGOON,.051,X)
                beam((x+.014*s,y,h+.485),(x+.014*s,y-.75,h+.56),.041,LAGOON,.051,X)


def oak_rail():
    with block("Coping and post caps"):
        for i in range(5):
            x = .959*(i-2)
            box((x,0,.451),(.107,.111,.902),BEAM)
            box((x,0,.086),(.151,.158,.172),BLUE)
            box((x,0,.189),(.142,.144,.038),OLD)
            box((x,0,.789),(.141,.137,.109),PINE)
            box((x,0,.927),(.149,.149,.092),BLUE)
            box((x,0,.978),(.16,.16,.019),BRONZE)
            turned((x,0,.986),[(0,.097),(.014,.04)],JADE,4,phase=pi*.25,smooth=False)
            for s in SIDES:
                dot((x,s*.068,.791),.026,BRASS,Y*s)
        box((0,0,.879),(3.84,.111,.078),BEAM)
        box((0,0,.936),(3.84,.125,.043),PINE)
        box((0,0,.224),(3.836,.056,.065),BEAM)
        for j in range(4):
            x = .959*(j-1.5)
            for s in SIDES:
                beam((x-s*.45,.012*s,.233),(x+s*.452,.012*s,.862),.037,LAGOON,.061,Y)
                rhombus(x,s*.039,.548,.137,.102,BLUE,.027)
                rhombus(x,s*.056,.548,.058,.051,SUN)
