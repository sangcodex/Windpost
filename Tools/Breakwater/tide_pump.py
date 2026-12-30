"""Foot-mounted bronze tide lift. The forward bucket wheel turns about its own axle."""
from __future__ import annotations

from math import cos, pi, sin, tau

from bench import (BEAM, BLACK, BLUE, BONE, BRASS, BRONZE, DARK, GOLD, IRON, JADE, LAGOON, LANTERN,
                   OLD, RED, SHALE, SIDES, SUN, crest, dot, lights)
from fittings import rim
from geo import FRONT, UP, V, X, Y, beam, block, box, pick, pipe, pivot, place, rod, turned
from palette import PATINA

CENTRE = (-.142,-.463,1.033)


def _wheel():
    with pivot("Wheel",CENTRE), place(CENTRE), block("Nine riveted cups"):
        for s in SIDES:
            y = s*.14
            rim((0,y,0),.731,.087,.065,LAGOON,FRONT,27)
            rim((0,s*.18,0),.708,.044,.017,SUN,FRONT,27)
        for i in range(9):
            with place(rot=(0,i*tau/9,0)):
                beam((0,0,.113),(.11,0,.677),.166,BEAM,.112,Y)
                beam((0,-.088,.113),(.11,-.088,.677),.019,BRASS,.037,Y)
                box((.132,0,.744),(.21,.363,.047),pick(PATINA),(0,.197,0))
                box((.051,0,.776),(.038,.36,.102),JADE,(0,-.177,0))
                box((.042,0,.819),(.048,.389,.032),OLD,(0,-.177,0))
                for s in SIDES:
                    box((.115,s*.165,.765),(.158,.034,.101),BRONZE,(0,.197,0))
                dot((.12,-.19,.672),.027,GOLD)
        turned((0,0,0),[(-.243,.196),(-.184,.223),(.19,.223),(.227,.184)],OLD,12,FRONT)
        crest(0,-.228,0,.167)


def _waterworks():
    with block("Flanged inlet and discharge"):
        pipe([(-.751,.33,.169),(-.751,.33,1.087),(-.716,.33,1.272),
              (-.657,.33,1.342),(-.495,.33,1.371),(-.28,.33,1.371)],.148,JADE,12)
        for z in (.36,.628,1.067):
            rod((-.751,.33,z),(-.751,.33,z+.075),.192,BRASS,10)
        pipe([(.21,.331,.682),(.617,.331,.682),(.719,.284,.682),
              (.804,.19,.682),(.804,-.437,.682),(.804,-.561,.614),
              (.804,-.639,.472),(.804,-.664,.223)],.123,JADE,12)
        for y in (.064,-.172):
            rod((.804,y,.682),(.804,y-.051,.682),.16,BRASS,10)
        turned((.804,-.664,0),[(.154,.19),(.237,.19),(.302,.142)],OLD,12)
        turned((-.103,.332,0),[(.256,.341),(.527,.445),(1.44,.443),(1.761,.303),(1.78,.213)],LAGOON,12)
        for z,r in ((.53,.471),(1.151,.463),(1.418,.463),(1.725,.324)):
            rod((-.103,.332,z),(-.103,.332,z+.074),r,OLD,12)
        rod((-.103,.332,1.792),(-.103,.332,1.924),.14,IRON)
        turned((-.103,.332,0),[(1.917,.208),(1.958,.186),(2.018,.123)],BRASS,8)
        rod((-.142,.33,1.033),(-.142,-.444,1.033),.153,IRON,12)
        rod((-.142,-.212,1.033),(-.142,-.037,1.033),.236,BRONZE,12)
    with block("Pressure dial and warning quadrant"):
        x,y,z = .633,.171,1.382
        pipe([(.18,.303,1.152),(x-.127,.303,1.153),(x,.303,1.217),(x,.303,z)],.081,BRASS,8)
        turned((x,y,z),[(-.223,.191),(-.064,.241),(.045,.249),(.049,.228)],IRON,16,FRONT)
        rim((x,y-.046,z),.245,.035,.045,BRASS)
        dot((x,y-.046,z),.209,BONE,FRONT,.009)
        for i in range(-3,4):
            with place((x,y-.058,z),(0,i*pi/5,0)):
                box((0,0,.164),(.021,.009,.045),RED if i>=2 else BLUE)
        beam((x-.022,y-.064,z-.047),(x+.093,y-.064,z+.122),.018,RED,.021,Y)
        dot((x,y-.07,z),.033,BLACK)
    with block("Brass service panel and sight glass"):
        with place((-.103,.751,.875),pi):
            box((0,0,0),(.328,.113,.521),IRON)
            box((0,-.062,0),(.284,.033,.472),OLD)
            box((-.044,-.079,0),(.103,.027,.391),BLUE)
            box((-.044,-.087,-.071),(.059,.024,.219),LANTERN)
            for j in range(-3,4):
                box((.066,-.081,j*.051),(.092 if j%2 else .054,.01,.012),BONE)
            for s in SIDES:
                dot((0,-.078,.216*s),.026,GOLD)
            for z in (-.308,.313):
                for i in (-2,-1,0,1,2):
                    a = i*.384
                    p = X*sin(a)+FRONT*cos(a)
                    dot(p*.437+V((0,.419,z)),.021,BRASS,p,.051)


def tide_pump():
    with block("Low stone pump pad"):
        box((0,.006,.049),(2,1.988,.098),DARK)
        for i in range(6):
            box(((i-2.5)*.324,0,.122),(.313,1.92,.078),pick(SHALE))
        box((-.15,.341,.215),(1.053,.968,.163),BEAM)
        for s in SIDES:
            box((s*.494,.366,.225),(.12,1.037,.18),IRON)
            box((s*.494,-.116,.243),(.154,.079,.195),BRASS)
            dot((s*.494,.795,.311),.049,SUN,UP,.035)
        lights(0,-.989,.063,.031)
    _wheel()
    _waterworks()
