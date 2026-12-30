"""Landing stage. Fishing gear sits opposite the mooring capstan."""
from __future__ import annotations

from math import cos, pi, sin, tau

from bench import (BEAM, BLUE, BONE, BRASS, BRONZE, GOLD, IRON, JADE, LAGOON, OLD, PINE, RED, SIDES,
                   SUN, TAR, WOOD, dot, lights)
from fittings import HEMP, ROPE, coiled, deck, rim, signal_post
from geo import UP, V, X, block, box, face, pick, pipe, pivot, place, ring, rod, turned

BOLLARD = (-1.426,-1.397,0)


def _capstan():
    with place(BOLLARD):
        with block("Capstan stool"):
            turned((0,0,0),[(0,.439),(.066,.439),(.109,.311)],IRON,12)
            for j in range(8):
                angle = tau*j/8
                dot((.381*cos(angle),.381*sin(angle),.082),.028,BRASS,UP,.031)
        with pivot("Winch",(0,0,0)), block("Rope drum and turning bars"):
            coiled((0,0,.367),.241,.363,count=6)
            for z in (.132,.556):
                turned((0,0,z),[(-.027,.293),(.026,.326),(.067,.293)],LAGOON,12)
                rod((0,0,z-.013),(0,0,z+.012),.324,BRASS,12)
            turned((0,0,0),[(.602,.23),(.792,.229),(.841,.183)],BEAM,8)
            for k in range(6):
                with place(rot=tau*k/6):
                    rod((0,.146,.705),(0,.489,.707),.037,PINE)
                    rod((0,.41,.707),(0,.463,.707),.046,OLD)
            rod((0,0,.831),(0,0,.859),.197,BRONZE,8)
            dot((0,0,.857),.093,SUN,UP,.036)


def _fishing_post():
    with place((1.736,-1.239,0)):
        with block("Fishing crutch and split band"):
            box((0,0,.497),(.16,.174,.995),BEAM)
            for z in (.112,.315,.753,.945):
                box((0,0,z),(.181,.193,.068),BLUE)
                dot((0,-.096,z),.024,SUN)
            rod((-.21,0,.96),(.111,0,.96),.044,JADE)
            box((-.195,0,1.019),(.044,.041,.136),BRASS)
            box((-.142,.203,.074),(.167,.143,.148),IRON)
            box((-.14,.203,.144),(.198,.169,.048),OLD)
        with block("Bamboo and cork float"):
            pts = [(-.14,.203,.093),(-.14,.045,.891),(-.14,-.115,1.687),
                   (-.14,-.27,2.07),(-.14,-.46,2.309),(-.14,-.651,2.476)]
            pipe(pts,[.036,.028,.019,.016,.013,.011],PINE)
            rod(pts[0],(-.14,.163,.31),.045,TAR)
            for a,b in zip(pts,pts[1:]):
                rod(V(b).lerp(V(a),.067),b,.023,RED,6)
            rod((-.14,.106,.603),(-.274,.106,.603),.118,IRON,10)
            dot((-.273,.106,.603),.088,BRASS,-X)
            dot((-.28,.106,.662),.031,BEAM,-X,.043)
            pipe([(-.14,.106,.603),(-.14,-.175,1.696),pts[-1],(-.14,-.651,.877)],.005,BONE,4)
            turned((-.14,-.651,.933),[(-.17,.009),(-.018,.056),(.059,.047)],BONE,7)
            turned((-.14,-.651,.933),[(.029,.053),(.099,.044),(.171,.013)],RED,7)
            rod((-.14,-.651,1.061),(-.14,-.651,1.174),.012,BRASS,6)
    with block("Coil beside the gaff"):
        for j in range(3):
            ring((1.591,-.473,.033),.13+j*.065,.033,ROPE,UP,15,5)
        pipe([(1.73,-.613,.051),(1.619,-.824,.049),(1.711,-.98,.053),(1.74,-1.131,.124)],.027,HEMP)
    with place((1.561,.117,0)), block("Bait pail with a bent iron bail"):
        turned((0,0,0),[(0,.168),(.322,.207)],BEAM,10,smooth=False,caps=False)
        for i in range(10):
            with place(rot=tau*i/10):
                face([(-.05,-.161,.015),(.05,-.161,.015),(.06,-.199,.315),(-.06,-.199,.315)],
                     pick(WOOD))
        for z,r in ((.056,.186),(.252,.213),(.315,.221)):
            rim((0,0,z),r,.027,.035,IRON if z<.3 else OLD,UP,10)
        rod((0,0,.168),(0,0,.185),.183,BLUE,10)
        pipe([(.212*sin(t),-.107*cos(t),.276+.206*cos(t)) for t in
              (pi*i/8 for i in range(-4,5))],.012,BRONZE,5)
        rod((-.068,-.106,.481),(.068,-.106,.481),.022,PINE)


def pier():
    with block("Fendered landing"):
        deck(4,1.84,fascia=.029)
        box((0,-1.919,-.131),(4,.136,.131),BLUE)
        for s in SIDES:
            box((1.967*s,0,-.141),(.066,4,.124),BLUE)
            box((.859*s,0,-.156),(.141,4,.097),BEAM)
            signal_post((1.766*s,1.771,0),1.126)
            for y in (.688,1.209):
                box((s*1.781,y,.063),(.177,.162,.125),BEAM)
                box((s*1.781,y,.157),(.142,.132,.081),JADE)
            box((s*1.781,.947,.192),(.17,.814,.072),PINE)
    with block("Fenders on the seaward face"):
        for x in (-1.677,-.927,.927,1.677):
            turned((x,-1.909,0),[(-.617,.062),(-.539,.089),(-.347,.084),(-.19,.061)],HEMP,8)
            for z in (-.519,-.294):
                rod((x,-1.909,z),(x,-1.909,z+.052),.089,LAGOON)
            box((x,-1.96,-.195),(.103,.07,.124),OLD)
            dot((x,-1.991,-.145),.025,GOLD)
        lights(0,-1.989,-.135,.036)
    _capstan()
    _fishing_post()
