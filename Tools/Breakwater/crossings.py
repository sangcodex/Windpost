"""Water-permeable crossings. The bascule lifts from the upstream end."""
from __future__ import annotations

from math import pi, tau

from bench import (BEAM, BLACK, BLUE, BONE, BRASS, BRONZE, IRON, JADE, LAGOON, LANTERN, OLD, PINE,
                   RED, SIDES, SUN, WOOD, crest, dot, lights)
from decks import oak_rail
from fittings import deck, gear, rim, signal_post
from geo import UP, X, beam, block, box, pick, pivot, place, prism, rod, turned


def _keel_mark():
    # Inlaid pilot's star. Long rays point along the walk, short rays to the ship channel.
    turned((0,0,0),[(-.018,.414),(.002,.414)],BLUE,16)
    rim((0,0,.0026),.386,.031,.002,BRASS,UP,16)
    for j in range(8):
        with place(rot=tau*j/8):
            d = .666 if j%4==0 else .469 if j%2==0 else .332
            for s in SIDES:
                prism([(0,.089,.004),(.092*s,.162,.004),(0,d,.004)],
                      (0,0,-.011),BONE if s<0 else OLD)
    dot((0,0,-.012),.096,LANTERN,UP,.017)


def _underframe():
    for j in range(14):
        box(((j-6.5)*.22,0,-.122),(.215,3.981,.027),pick(WOOD))
    for s in SIDES:
        x = 1.372*s
        box((x,0,-.155),(.187,4,.091),BEAM)
        box((x,0,-.204),(.091,4,.017),LAGOON)
        for j in range(5):
            dot((x,(j-2)*.933,-.212),.037,BRASS,-UP)
        beam((-s*1.268,1.77,-.156),(s*1.27,-1.77,-.156),.06,BLUE,.173,UP)
        beam((-s*1.268,1.77,-.19),(s*1.27,-1.77,-.19),.016,OLD,.047,UP)
    for y in (-1.81,1.81):
        box((0,y,-.157),(2.62,.128,.077),BLUE)
    with place((0,0,-.192),(pi/2,0,0)):
        box((0,.017,.585),(1.51,.073,.193),BLUE)
        for s in SIDES:
            box((0,-.022,.585+s*.091),(1.515,.015,.015),OLD)
        crest(0,0,0,.472)
        lights(0,-.025,.587,.059)


def _rail(side):
    x = side*1.479
    box((x,0,.032),(.137,3.981,.082),BLUE)
    for y in (-1.661,-.482,.704,1.79):
        box((x,y,.198),(.117,.117,.386),BEAM)
        box((x,y,.099),(.175,.184,.072),OLD)
        box((x,y,.361),(.142,.142,.095),JADE)
        dot((x,y,.406),.076,BRASS,UP,.027)
        dot((x+side*.068,y,.361),.027,BRONZE,X*side)
    for y in (-1.661,-.482,.704):
        box((x,y,.506),(.089,.087,.266),PINE)
        box((x,y,.604),(.11,.134,.063),RED)
    box((x,.086,.301),(.101,3.53,.089),LAGOON)
    box((x,-.45,.653),(.123,2.656,.079),BEAM)
    box((x,-.455,.689),(.085,2.657,.021),PINE)
    beam((x,.704,.643),(x,1.79,.356),.122,BEAM,.081,X)
    beam((x,-1.662,.24),(x,-1.866,.048),.113,IRON,.073,X)


def drawbridge():
    with pivot("Lift",(0,2,0)):
        with block("Copper framed moving deck"):
            deck(3.166,1.31)
            _keel_mark()
        with block("Pilot seal under the leaf"):
            _underframe()
        with block("Sloping guardrails"):
            for side in SIDES:
                _rail(side)
                rod((side*1.542,1.93,-.041),(side*1.754,1.93,-.041),.067,BRASS)
    with block("Fixed trunnions and gearbox feet"):
        for s in SIDES:
            x = 1.81*s
            box((x,1.544,-.139),(.38,.912,.167),IRON)
            box((x,1.647,.076),(.238,.699,.432),BLUE)
            box((x,1.534,.013),(.324,.79,.124),OLD)
            beam((x,1.168,-.043),(x,1.516,.392),.23,BEAM,.078,X)
            box((x,1.677,.327),(.226,.547,.114),JADE)
            signal_post((x,1.456,.351),.666)
            rod((x-s*.17,1.717,.284),(x+s*.092,1.717,.284),.168,BLACK,12)
            gear((1.925*s,1.717,.284),.236,X*s)
    with block("Tarred hatch beneath the lock"):
        for s in SIDES:
            box((1.641*s,1.731,.124),(.044,.504,.321),BEAM)


def causeway():
    with block("Drained promenade"):
        deck(4,1.773)
        for s in SIDES:
            box((s*1.654,0,-.008),(.016,4,.019),LAGOON)
            for j in range(7):
                y = (j-3)*.553
                x = s*1.446
                for t in SIDES:
                    prism([(x,y+t*.091,.002),(x+.076*s,y,.002),(x-.068*s,y,.002)],(0,0,-.018),SUN if t>0 else OLD)
            box((s*.671,0,-.152),(.145,4,.084),BEAM)
    for s in SIDES:
        with place((s*1.914,0,0),rot=pi/2):
            oak_rail()
