"""End-closed, joinable roof with staggered, individually cut fish-scale tiles."""
from __future__ import annotations

from math import pi

from geo import Y, beam, block, box, outline, pick, place, prism, rod
from palette import BRASS, BRONZE

from bench import (BEAM, BLUE, BONE, JADE, OAK, OLD, PINE, SHAKES, SIDES, TAR, crest, dot, lights,
                   stripe, tides)


def _shingle(row,y1,y2):
    a,b = row*.25,min(1.981,(row+1)*.25+.049)
    h = lambda x: 1.579-.702*x
    def p(x,y,offset=0):
        return (x,y,h(x)+offset)
    clipped = min((y2-y1)*.233,.052)
    # Downturned nose, laid over the high edge of the previous course.
    rim = (p(a,y1),p(b-clipped,y1,.031),p(b,y1+clipped,.038),
           p(b,y2-clipped,.038),p(b-clipped,y2,.031),p(a,y2))
    prism(rim,(0,0,-.037),pick(SHAKES))


def _end():
    with block("Closed pediment"):
        outline([(-1.99,0),(1.99,0),(0,1.506)],-1.921,.07,TAR)
        for j in range(-7,8):
            a,b = .243*(j-.493),.243*(j+.493)
            poly = [(a,.053),(b,.053),(b,1.412-.739*abs(b)),(a,1.412-.739*abs(a))]
            outline(poly,-1.951,.037,pick(OAK))
        box((0,-1.954,.125),(3.925,.091,.25),BEAM)
        box((0,-1.975,.056),(3.901,.049,.043),OLD)
        box((0,-1.979,.211),(3.831,.038,.036),PINE)
        for s in SIDES:
            stripe((0,-1.972,1.368),(s*1.86,-1.972,.089),.163,.053,BEAM)
            stripe((0,-1.979,1.461),(s*1.941,-1.979,.126),.045,.04,OLD)
            stripe((.451*s,-1.969,.561),(s*.796,-1.969,.781),.103,.052,BEAM)
            stripe((s*.477,-1.985,.494),(s*.779,-1.985,.691),.023,.024,PINE)
            for x,z in ((.825,.818),(1.671,.22),(.659,.673)):
                dot((s*x,-1.994,z),.032,BRASS,depth=.005)
    with block("Whale lock and seven lights"):
        outline([(-.481,.232),(-.481,.999),(0,1.341),(.481,.999),(.481,.232)],-1.959,.026,BLUE)
        crest(0,-1.969,.857,.252)
        lights(0,-1.98,.385,.039)
        tides(0,-1.979,.524,.421,.104,BONE)


def gable():
    with block("Continuous soffit and purlins"):
        for s in SIDES:
            outline([(0,1.415),(s*2,.015),(s*2,.151),(0,1.551)],0,4,TAR)
            box((s*1.934,0,.076),(.132,4,.152),BEAM)
            box((s*1.988,0,.091),(.024,4,.032),JADE)
            for x in (.476,1.001,1.512):
                box((s*x,0,1.376-.701*x),(.121,3.802,.133),BEAM)
            for j in range(-3,4):
                y = j*.5
                beam((s*1.921,y,.062),(0,y,1.386),.097,BEAM,.111,Y)
        box((0,0,1.352),(.166,3.928,.183),BEAM)
    with block("Hand-split blue slate"):
        for angle in (0,pi):
            with place(rot=angle):
                for row in range(8):
                    cuts = [-2]+[-2+(j-(row%2)*.5)*.4 for j in range(1,10+row%2)]+[2]
                    for a,b in zip(cuts,cuts[1:]):
                        _shingle(row,a+.003,b-.003)
                for y in (-1.937,1.936):
                    beam((0,y,1.639),(1.983,y,.246),.085,JADE,.048,Y)
    with block("Capped ridge"):
        for j in range(8):
            y = .5*j-2
            profile = [(-.122,1.509),(-.118,1.625),(-.064,1.698),(0,1.716),
                       (.064,1.698),(.118,1.625),(.122,1.509),(0,1.576)]
            outline(profile,y+.25,.497,JADE if j%2 else BLUE)
            if j in (0,3,4,7):
                outline([(x*1.042,z+.013) for x,z in profile],y+.25,.057,BRONZE)
        for s in SIDES:
            rod((0,s*1.986,1.622),(0,s*1.999,1.622),.08,BRASS,8)
    _end()
    with place(rot=pi):
        _end()
