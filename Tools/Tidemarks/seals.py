"""Three belt-sized silhouettes, each hanging from the centre of a brass bail."""
from math import cos, sin, tau

from bench import SIDES, dot, rhombus
from fittings import rim
from geo import FRONT, block, locator, outline, pipe, place, ring, rod, turned
from pigment import (AMBER, BIOLUM, BRASS, BRONZE, CORAL, ENAMEL, GILT, HEART, INK, ORANGE, OXIDE, SEA,
                     SHALLOW, SHELL, SILVER)


def _bail(height):
    with block("Belt ring"):
        ring((0,0,0),.0115,.0031,GILT,FRONT,14,6)
        rod((0,0,.0111),(0,.013,.0111),.003,BRASS,8)
        rod((0,0,-.009),(0,0,-.023),.0063,BRONZE)
        rod((0,0,-.014),(0,0,-.019),.0076,GILT)
    locator("Heart",(0,-.011,-height))


def mark():
    _bail(.067)
    with place((0,0,-.067)):
        with block("North point"):
            for i in range(4):
                with place(rot=(0,tau*i/4,0)):
                    outline([(-.016,.028),(-.007,.041),(0,.052),(.009,.04),(.014,.028)],0,.011,BRASS)
                    outline([(-.007,.033),(0,.046),(.007,.033)],-.006,.004,CORAL if i==0 else SHELL)
            turned((0,0,0),[(-.007,.034),(-.003,.04),(.005,.04),(.008,.033)],BRONZE,16,FRONT)
            rim((0,-.007,0),.038,.004,.006,GILT,FRONT,16)
            rod((0,-.007,0),(0,-.01,0),.032,ENAMEL,16)
            with place(rot=(0,-.538,0)):
                for s in SIDES:
                    outline([(0,s*.033),(-.011,0),(.011,0)],-.011,.005,CORAL if s>0 else SILVER)
                    outline([(0,s*.03),(-.008,0),(0,0)],-.014,.002,ORANGE if s>0 else SHELL)
            for k in range(8):
                a = k*tau/8
                dot((.027*sin(a),-.01,.027*cos(a)),.0024,GILT,FRONT,.002)
            dot((0,-.014,0),.007,BRASS,FRONT,.003)
            dot((0,-.017,0),.0043,AMBER,FRONT,.003)
            rhombus(0,.007,0,.019,.026,OXIDE,.005)
    return {}


def chime():
    _bail(.064)
    with place((0,0,-.064),scale=(1,.495,1)), block("Echo bell"):
        for s in SIDES:
            pipe([(s*x,0,z) for x,z in ((.018,.03),(.038,.024),(.047,.009),
                                         (.046,-.009),(.033,-.025),(.025,-.027))],
                 (.002,.004,.005,.004,.002,.001),SHALLOW,6)
            pipe([(s*.023,0,.021),(s*.035,0,.008),(s*.035,0,-.006),(s*.027,0,-.015)],
                 .0024,GILT,5)
        turned((0,0,0),[(-.027,.033),(-.018,.029),(-.011,.021),(.012,.019),
                         (.025,.016),(.036,.009),(.042,.007)],BRASS,12,smooth=False)
        rim((0,0,-.023),.035,.005,.009,GILT,axis=(0,0,1),n=12)
        for h,r in ((-.011,.022),(.015,.019)):
            rod((0,0,h),(0,0,h+.005),r,OXIDE,12)
        rhombus(0,-.02,.004,.01,.014,INK,.004)
        rhombus(0,-.023,.004,.006,.008,BIOLUM,.004)
        rod((0,0,-.027),(0,0,-.04),.004,BRONZE)
        turned((0,0,-.04),[(-.009,.003),(0,.01),(.006,.008)],BIOLUM,8)
    return {}


def home():
    _bail(.06)
    with place((0,0,-.06)), block("Harbour cottage"):
        outline([(-.034,-.023),(-.034,.012),(0,.039),(.034,.012),(.034,-.023),(0,-.047)],
                0,.014,BRONZE)
        outline([(-.029,-.02),(-.029,.012),(0,.032),(.029,.012),(.029,-.02),(0,-.041)],
                -.007,.006,SEA)
        for s in SIDES:
            outline([(s*.049,.006),(s*.04,-.001),(0,.028),(0,.043)],-.01,.009,CORAL)
            outline([(s*.049,.006),(s*.043,.002),(0,.035),(0,.041)],-.016,.004,GILT)
            outline([(s*.014,-.018),(s*.022,-.012),(s*.022,.009),(s*.014,.013)],-.011,.003,SHELL)
            outline([(s*.036,-.025),(s*.023,-.025),(0,-.035),(0,-.04)],-.013,.004,GILT)
        outline([(-.012,-.02),(-.012,.005),(0,.018),(.012,.005),(.012,-.02)],-.012,.006,AMBER)
        outline([(-.0018,-.02),(-.0018,.018),(.0018,.018),(.0018,-.02)],-.015,.003,HEART)
        outline([(-.013,-.006),(-.013,-.002),(.013,-.002),(.013,-.006)],-.015,.003,HEART)
        dot((0,-.013,-.032),.004,SHELL,FRONT,.003)
        rhombus(0,.008,0,.014,.025,ENAMEL,.005)
    return {}
