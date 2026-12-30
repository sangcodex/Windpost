"""Portable stamp-setting jig with travelling jaws and a removable wax tray."""
from math import cos, sin, tau

from bench import BEAM, OAK, SIDES, TAR, dot, plank, rhombus
from fittings import rim
from geo import pick, FRONT, UP, X, Y, block, box, locator, outline, pipe, pivot, rod, turned
from pigment import BRASS, BRONZE, CORD, ENAMEL, GILT, HEART, INK, OXIDE, PITCH, SILVER

MOUNT = (0,-.085,.311)


def _bed():
    with block("Portable work board"):
        for j in range(5):
            plank(-.366,.366,.021,.081,(j-2)*.091,.09,pick(OAK),.005)
        for s in SIDES:
            x = .306*s
            box((x,0,.018),(.062,.454,.036),BEAM)
            box((x,0,.082),(.054,.457,.009),OXIDE)
            for q in SIDES:
                dot((x,q*.199,.087),.009,GILT,UP,.004)
            box((0,.22*s,.056),(.729,.019,.044),TAR)
            for k in range(7):
                dot(((k-3)*.095,.228*s,.056),.006,BRASS,Y*s,.004)
    with block("Bearing blocks",.004):
        for s in SIDES:
            x = .264*s
            box((x,-.034,.116),(.093,.292,.054),INK)
            box((x,-.084,.179),(.053,.137,.094),ENAMEL)
            box((x,-.084,.228),(.081,.148,.019),BRONZE)
            box((x,.061,.194),(.046,.063,.144),OXIDE)
        box((0,.053,.243),(.548,.049,.032),INK)
        box((0,-.154,.122),(.472,.042,.035),BRONZE)
    with block("Forcing arch"):
        for s in SIDES:
            x = s*.167
            pipe([(x,.156,.082),(x,.153,.354),(x,.102,.467),(x,.002,.497),
                  (s*.048,-.016,.494)],(.038,.029,.026,.023,.025),ENAMEL,8)
            for z in (.134,.367):
                rod((x,.153,z),(x,.153,z+.032),.042,BRONZE)
        rod((0,.153,.329),(0,-.06,.329),.026,OXIDE)
        rod((-.161,.153,.329),(.161,.153,.329),.029,BRONZE)
        rod((0,-.027,.311),(0,-.065,.311),.071,INK,16)
        rim((0,-.053,.311),.073,.011,.018,GILT,FRONT,16)
        for k in range(7):
            a = k*tau/7
            dot((.065*sin(a),-.063,.311+.065*cos(a)),.0048,BRASS)
        box((0,-.038,.494),(.116,.152,.046),BRONZE)
        rod((0,-.084,.455),(0,-.084,.534),.037,OXIDE,10)
        rim((0,-.084,.47),.042,.012,.023,BRASS,UP,12)
        dot((0,-.127,.493),.018,ENAMEL)
        rhombus(0,-.135,.493,.009,.014,GILT,.006)


def _jaw(s):
    x = s*.141
    with pivot("JawL" if s>0 else "JawR",(x,-.084,.171)),block("Moving nut"):
        turned((x,-.084,.171),[(-.042,.044),(.042,.044)],OXIDE,10,X,smooth=False)
        for q in SIDES:
            rim((x+.039*q,-.084,.171),.048,.019,.012,BRASS,X,10)
        outline([(s*u,z) for u,z in ((.116,.169),(.18,.177),(.175,.285),(.146,.353),
                                     (.101,.342),(.099,.295),(.136,.268))],-.084,.078,INK)
        box((x,-.022,.218),(.051,.132,.018),OXIDE)
        box((x,.057,.222),(.062,.065,.009),HEART)
        for j in range(3):
            h = .279+.014*j
            outline([(s*.132,h),(s*.132,h+.009),(s*.168,h+.012),(s*.161,h+.007)],
                    -.124,.004,GILT if j==0 else OXIDE)
        for z in (.212,.25):
            dot((s*.154,-.124,z),.011,BRASS)
        box((s*.104,-.095,.311),(.032,.047,.067),BRONZE)
        box((s*.082,-.093,.311),(.012,.041,.062),PITCH)
        for j in range(5):
            h = .288+j*.0115
            dot((s*.087,-.114,h),.003,BRASS,FRONT,.005)


def _screw():
    with pivot("Drive",(0,-.084,.171)),block("Opposed threads and handle"):
        rod((-.35,-.084,.171),(.412,-.084,.171),.017,INK,12)
        for s in SIDES:
            pipe([(s*(.017+j*.002),-.084+.019*cos(j*tau/9),.171+.019*sin(j*tau/9))
                  for j in range(108)],.0032,SILVER,5)
            turned((s*.291,-.084,.171),[(0,.03),(.017,.033),(.032,.026)],BRASS,10,s*X)
        turned((-.326,-.084,.171),[(0,.024),(.018,.037),(.027,.03)],HEART,8,-X)
        rim((.389,-.084,.171),.118,.018,.021,BRONZE,X,20)
        rim((.402,-.084,.171),.113,.009,.006,GILT,X,20)
        for k in range(5):
            a = k*tau/5
            rod((.389,-.084,.171),(.389,-.084+.106*sin(a),.171+.106*cos(a)),.009,BRASS,6)
        rod((.351,-.084,.171),(.417,-.084,.171),.032,OXIDE,9)
        dot((.417,-.084,.171),.022,GILT,X,.013)
        turned((.40,-.084,.277),[(0,.013),(.018,.022),(.083,.018),(.094,.021)],CORD,8,X)
        dot((.494,-.084,.277),.013,BRASS,X)
    locator("Handle",(.451,-.084,.277))


def _press():
    with pivot("Press",(0,-.084,.415)),block("Stamp punch"):
        for k in range(3):
            rod((0,-.084,.437+k*.006),(0,-.084,.441+k*.006),.018,GILT,10)
        turned((0,-.084,.415),[(0,.009),(.014,.019),(.031,.017),(.048,.014),(.195,.014)],
               SILVER,12)
        rod((0,-.084,.598),(0,-.084,.626),.032,BRASS)
        rod((-.105,-.084,.612),(.105,-.084,.612),.014,PITCH)
        for s in SIDES:
            rod((s*.091,-.084,.612),(s*.117,-.084,.612),.017,BRASS)
        dot((0,-.112,.612),.012,ENAMEL)


def _tray():
    with block("Burnishers"):
        for s in SIDES:
            for j in range(4):
                u = .255*s
                h = .151+j*.017
                box((u,-.154,h),(.016+j*.004,.005,.005),GILT if j==3 else BRASS)
            box((.264*s,-.084,.238),(.064,.017,.006),ENAMEL)
            for q in SIDES:
                dot((.264*s,-.086+q*.043,.24),.012,HEART,UP,.005)
            x = .275*s
            box((x,.155,.092),(.134,.105,.017),TAR)
            for i in range(3):
                a = x+(i-1)*.035
                rod((a,.155,.101),(a,.155,.13),.014,BRASS,10)
                rod((a,.155,.13),(a,.155,.172+.012*i),.011,SILVER,8)
                dot((a,.155,.172+.012*i),.008,ENAMEL if i==1 else BRONZE,UP,.006)
            box((x,.132,.118),(.134,.012,.045),BEAM)
            box((x,.182,.118),(.134,.012,.045),BEAM)
        for x in (-.119,0,.119):
            rod((x,-.162,.082),(x,-.162,.11),.047,BRONZE,10)
            rod((x,-.162,.11),(x,-.162,.118),.035,HEART if x==0 else PITCH,10)


def vise():
    _bed()
    for s in SIDES:
        _jaw(s)
    _screw()
    _press()
    _tray()
    locator("Mount",MOUNT)
    return {"Handle":"Drive"}
