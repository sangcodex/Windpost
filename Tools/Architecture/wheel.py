"""Working breastshot waterwheel in two river piers. Local Z=0 is water."""
from geo import *
from palette import *
from details import ivy, lantern


HEIGHT = 1.76
RADIUS = 2.095


def supports(side):
    with place(rot=0 if side<0 else pi):
        with block('Pier core'):
            for k in [-1,0,1]:
                box((k*1.459,-.822,-.406),(.562,.427,1.575),MORTAR)
        with block('Masonry pier',.014):
            for k in [-1,0,1]:
                xp=k*1.459
                for i in range(7):
                    z=-1.116+i*.211
                    if i%2:
                        box((xp,-.821,z),(.65,.533,.202),pick(RUBBLE))
                    else:
                        for sign in [-1,1]:
                            box((xp+sign*.166,-.838,z),(.32,.568,.202),pick(SLATE))
                box((xp,-.823,.284),(.746,.604,.143),pick(SLATE))
        with block('Oak trestle',.011):
            box((0,-.833,.439),(3.625,.254,.168),CEDAR)
            box((0,-.833,1.007),(.247,.247,1.194),OAK)
            box((0,-.833,1.504),(.936,.292,.163),CEDAR)
            for sign in [-1,1]:
                beam((sign*1.42,-.833,.454),(sign*.236,-.833,1.492),.163,pick(GRAIN),.136,Y)
                beam((sign*.082,-.833,.684),(sign*.868,-.833,.965),.121,GRAIN[1],.106,Y)
                box((sign*1.513,-.831,.612),(.157,.224,.461),OAK)
                box((sign*1.513,-.831,.842),(.178,.231,.063),OXIDE)
                box((sign*.388,-.843,1.645),(.141,.206,.337),OAK)
        with block('Trestle straps',.006):
            for sign in [-1,1]:
                box((sign*1.516,-.948,.598),(.167,.039,.38),OXIDE)
                beam((sign*.461,-.932,1.263),(sign*.904,-.932,.877),.037,OXIDE,.119,Y)
                for p in [(1.514,.486),(1.514,.702),(.57,1.185),(.803,.962),(.376,1.527),(.394,1.713)]:
                    rod((sign*p[0],-.966,p[1]),(sign*p[0],-.999,p[1]),.024,BRASS,7)
            for z in [.628,1.267]:
                box((0,-.832,z),(.283,.289,.087),OXIDE)
        with block('Cast journal'):
            turned((0,-.691,HEIGHT),[(0,.226),(.283,.261),(.295,.272),(.337,.252),(.369,.181)],OXIDE,16,FRONT)
            ring((0,-1.026,HEIGHT),.239,.017,BRONZE,FRONT,16,6)
            for j in range(8):
                a=j*tau/8
                p=V((cos(a)*.209,-1.049,HEIGHT+sin(a)*.209))
                rod(p,p+FRONT*.036,.023,BRASS,7)
        ivy((1.486,-1.07,.856),.61,.38,3)


def mill_ring(y,inner,outer,count,width,tones):
    with block('Felloe segments',.006):
        for i in range(count):
            a=i*tau/count+.002
            b=(i+1)*tau/count-.002
            front=y-width*.5
            points=[]
            for r,t in [(outer,a),(outer,(a+b)*.5),(outer,b),(inner,b),(inner,(a+b)*.5),(inner,a)]:
                points.append(V((sin(t)*r,front,cos(t)*r)))
            prism(points,(0,width,0),pick(tones))


def wheel_face():
    mill_ring(-.474,1.649,1.872,22,.144,GRAIN)
    mill_ring(-.443,.601,.711,12,.113,HONEY)
    with block('Wheel rims'):
        for radius,c in [(1.675,DARK_GOLD),(1.845,IRON),(.615,OXIDE)]:
            ring((0,-.54 if radius>1. else -.509,0),radius,.019,c,FRONT,64,6)
        for i in range(22):
            with place(rot=(0,i*tau/22,0)):
                for dx in [-.051,.051]:
                    rod((dx,-.532,1.757),(dx,-.571,1.757),.028,BRASS,6)
                box((0,-.555,1.757),(.178,.019,.082),OXIDE)
    with block('Mill spokes',.011):
        for i in range(10):
            with place(rot=(0,i*tau/10,0)):
                outline([(-.104,.194),(.104,.194),(.061,.588),(.066,1.69),(-.066,1.69),(-.061,.588)],-.402,.151,pick(HONEY))
                for sign in [-1,1]:
                    beam((sign*.01,-.404,1.302),(sign*.249,-.404,1.67),.106,OAK,.082,Y)
    with block('Boss flanges'):
        turned((0,-.188,0),[(0,.345),(.221,.311),(.274,.335),(.303,.344),(.322,.286),(.361,.228)],IRON,16,FRONT)
        ring((0,-.486,0),.321,.027,DARK_GOLD,FRONT,20,6)
        for i in range(10):
            with place(rot=(0,i*tau/10,0)):
                for r in [.263,.668]:
                    rod((0,-.509,r),(0,-.551,r),.031,BRASS,7)


def rotor():
    with block('Broad paddle buckets',.009):
        for i in range(22):
            with place(rot=(0,(i+.5)*tau/22,0)):
                profile=[(-.074,-.544,1.564),(-.01,-.544,1.564),(.074,-.544,RADIUS-.027),(.013,-.544,RADIUS-.027)]
                prism(profile,(0,1.088,0),pick(HONEY))
                box((.036,0,RADIUS-.037),(.086,1.123,.066),pick(GRAIN))
                box((-.151,0,1.821),(.354,.91,.056),pick(GRAIN))
                for sign in [-1,1]:
                    beam((-.262,sign*.389,1.839),(.052,sign*.389,2.041),.062,OXIDE,.055,Y)
    with block('Bucket rivets'):
        for i in range(22):
            with place(rot=(0,(i+.5)*tau/22,0)):
                for sign in [-1,1]:
                    rod((.034,sign*.403,RADIUS-.035),(.034,sign*.403,RADIUS),.019,BRASS,6)
    for side in [-1,1]:
        with place(rot=0 if side==-1 else pi):
            wheel_face()
    with block('Clover axle seal'):
        rod((0,-1.097,0),(0,1.097,0),.148,BRONZE,14)
        for sign in [-1,1]:
            with place(rot=0 if sign==-1 else pi):
                turned((0,-1.073,0),[(0,.173),(.041,.164),(.053,.12)],BRASS,14,FRONT)
                ring((0,-1.128,0),.098,.017,OXIDE,FRONT,14,5)
                for i in range(6):
                    a=i*tau/6
                    d=V((cos(a),0,sin(a)))
                    ball(V((0,-1.131,0))+d*.051,(.017,.033),GOLD,5,3,d)


def wheel():
    for sign in [-1,1]:
        supports(sign)
    with place((0,0,HEIGHT)):
        with pivot('Wheel',(0,0,0)):
            rotor()
