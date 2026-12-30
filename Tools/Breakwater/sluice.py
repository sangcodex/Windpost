"""Lift gate with an open crown, twin winding drums and bottom-attached falls."""
from __future__ import annotations

from math import pi

from bench import (BEAM, BLACK, BLUE, BONE, BRASS, BRONZE, IRON, JADE, LAGOON, LANTERN, OLD, RED,
                   SIDES, SUN, TAR, WOOD, crest, dot, lights, rhombus, tides)
from fittings import HEMP, coiled, gear
from geo import FRONT, X, Y, beam, block, box, outline, pick, pivot, place, rod, turned

SUPPORTS = ((1,"L"),(-1,"R"))


def _leaf():
    with pivot("Gate",(0,0,0)):
        with block("Caulked tongue and groove"):
            box((0,0,-.91),(3.38,.099,4.18),TAR)
            for i in range(14):
                x = (i-6.5)*.24
                box((x,0,-.91),(.235,.159,4.135),pick(WOOD))
                for s in SIDES:
                    box((x-.088,s*.079,-.91),(.014,.006,3.88),BEAM)
            for z in (-2.923,1.103):
                box((0,0,z),(3.394,.205,.154),IRON)
                box((0,0,z),(3.396,.221,.052),OLD)
            for s in SIDES:
                box((1.619*s,0,-.91),(.158,.208,4.159),BLUE)
                box((1.663*s,0,-.91),(.028,.216,4.176),BRONZE)
        with block("Twin whale seals and tide marks"):
            for side in SIDES:
                with place(rot=pi if side>0 else 0):
                    for s in SIDES:
                        beam((0,-.099,-.54),(s*1.563,-.099,.975),.052,JADE,.145,Y)
                        beam((0,-.097,-.568),(s*1.557,-.097,-2.788),.05,BEAM,.142,Y)
                    for z in (-2.50,-1.104,.141,.935):
                        box((0,-.123,z),(3.22,.057,.14),LAGOON)
                        box((0,-.154,z-.052),(3.19,.01,.018),BRASS)
                        for i in (-4,-2,0,2,4):
                            dot((i*.353,-.153,z+.009),.032,BRASS)
                    for z in (.426,.628):
                        tides(0,-.09,z,.774,.111,BONE)
                    crest(0,-.142,-.476,.499)
                    lights(0,-.169,.143,.063)
            for s in SIDES:
                box((s*1.47,-.193,-2.534),(.154,.177,.155),IRON)
                rod((s*1.47,-.268,-2.59),(s*1.47,-.268,-2.435),.059,BRASS)


def _piles():
    for s,label in SUPPORTS:
        x = s*1.839
        with pivot("Pile"+label,(x,0,0)), block("Scaled submerged jamb "+label):
            box((x,0,-1.5),(.259,.751,3),BEAM)
            for z in (-2.86,-1.711,-.49):
                box((x,0,z),(.268,.788,.144),JADE)
            for side in SIDES:
                box((x-.071*s,side*.325,-1.5),(.102,.128,3),BLACK)
        with block("Water gauges and split head "+label):
            box((x,0,2.217),(.265,.746,4.434),BEAM)
            for j in SIDES:
                box((x,.345*j,2.175),(.244,.126,4.35),WOOD[5])
                box((x-.094*s,.416*j,2.123),(.037,.029,4.23),JADE)
            for z in (.115,.612,1.87,3.739,4.241):
                box((x,0,z),(.271,.897,.135),BLUE)
                box((x,0,z+.056),(.276,.899,.022),BRASS)
                for t in SIDES:
                    dot((x,t*.446,z),.039,OLD,Y*t,.024)
            for i in range(10):
                box((x+.043*s,-.412,.756+.111*i),(.123 if i%4==0 else .068,.013,.019),BONE)
            for side in SIDES:
                box((x,side*.46,4.43),(.25,.266,.497),IRON)
                box((x,side*.451,4.692),(.272,.315,.071),BRONZE)
            box((x,0,4.497),(.254,.412,.289),BLUE)
            turned((x,0,4.583),[(0,.146),(.339,.116),(.365,.148)],LAGOON,8,phase=pi/8)
            rod((x,0,4.929),(x,0,5.133),.095,LANTERN)
            turned((x,0,5.113),[(0,.137),(.038,.137),(.12,.047)],BRASS,8)
            rod((s*1.731,-.524,4.395),(s*1.731,-.652,4.395),.072,IRON)
            with place((x,0,0),rot=pi if s>0 else 0):
                box((0,-.451,1.456),(.228,.107,.431),BLUE)
                box((0,-.506,1.458),(.201,.033,.362),OLD)
                dot((0,-.518,1.463),.084,BLACK,FRONT,.045)
                beam((0,-.569,1.463),(.027,-.611,1.611),.04,BRASS)
                rod((.027,-.611,1.573),(.027,-.611,1.674),.034,RED)
        with pivot("Line"+label,(s*1.47,-.268,4.4)), block("Hoist fall "+label):
            rod((s*1.47,-.268,-2.5),(s*1.47,-.268,4.4),.028,HEMP,7)
        with pivot("Gear"+label,(s*1.731,-.638,4.395)), block("Spur wheel "+label):
            gear((s*1.731,-.638,4.395),.263)


def _head():
    with block("Open top travelling slot"):
        # The guide slot continues above the frame. Only the jambs span its depth.
        for q in SIDES:
            box((0,.495*q,4.158),(4,.241,.233),BLUE)
            box((0,.498*q,4.071),(4,.253,.044),BRASS)
            for x in (-1.188,-.846,-.562,.562,.846,1.188):
                dot((x,.612*q,4.187),.028,SUN,Y*q,.018)
        box((0,.464,4.398),(3.674,.362,.254),BEAM)
        box((0,.45,4.565),(3.938,.428,.121),JADE)
        for q in SIDES:
            beam((q*1.769,.453,4.63),(0,.453,4.978),.161,LAGOON,.127,Y)
            beam((q*1.765,.453,4.701),(0,.453,5.05),.184,BRASS,.045,Y)
        outline([(-.253,4.151),(-.247,4.44),(0,4.596),(.247,4.44),(.253,4.151)],-.631,.094,BLUE)
        for s in SIDES:
            beam((0,-.682,4.59),(.251*s,-.682,4.433),.023,BRASS,.037,Y)
        rhombus(0,-.686,4.37,.097,.143,OLD)
        rhombus(0,-.694,4.37,.063,.108,LANTERN)
        lights(0,.647,4.422,.071,1)
    with pivot("Winch",(0,-.423,4.4)), block("Live drum and shaft"):
        rod((-1.871,-.423,4.4),(1.871,-.423,4.4),.066,IRON,10)
        for s in SIDES:
            coiled((s*1.47,-.423,4.4),.144,.336,X)
            for q in SIDES:
                x = 1.47*s+.182*q
                rod((x-.022,-.423,4.4),(x+.022,-.423,4.4),.198,OLD,12)
            for x in (.52,.993):
                rod((s*x,-.423,4.4),(s*(x+.082),-.423,4.4),.095,BRASS)
                box((s*(x+.036),-.423,4.488),(.059,.036,.091),RED)


def chain_gate():
    _leaf()
    _piles()
    _head()
