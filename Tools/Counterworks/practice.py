"""A salvaged belaying post wrapped in grass and cut lashed boards."""
from math import cos, pi, sin, sqrt, tau

from bench import (BEAM, BLACK, BLUE, BONE, BRASS, BRONZE, GOLD, IRON, JADE, OAK, OLD, PINE, RED,
                   SIDES, TAR, WOOD, dot, rhombus)
from fittings import HEMP, ROPE, coiled, rim
from geo import (FRONT, UP, X, Y, U, beam, block, box, locator, outline, pick, pipe, pivot, place, rod,
                 turned)


def _bindings():
    with block("Crossed sleepers",.012):
        for s in SIDES:
            with place(rot=pi*.25*s):
                box((0,0,.073),(1.016,.141,.104),pick(WOOD))
                for end in SIDES:
                    box((.461*end,0,.073),(.081,.16,.146),IRON)
                    box((.366*end,0,.077),(.038,.151,.119),OLD)
                    beam((.32*end,0,.126),(.09*end,0,.321),.093,BEAM)
    with block("Sprung spindle"):
        turned((0,0,0),[(0,.185),(.179,.167),(.204,.133),(.388,.127)],BLUE,10)
        for z,r in ((.124,.176),(.214,.144),(.342,.153),(.393,.142)):
            rod((0,0,z-.025),(0,0,z),r,BRONZE if z==.342 else BRASS,12)
        pipe([(.129*cos(k*pi/8),.129*sin(k*pi/8),.197+k*.00355) for k in range(37)],.016,OLD,6)
        rod((0,0,.379),(0,0,.438),.087,BLACK)
        rod((-.149,0,.408),(.149,0,.408),.047,GOLD)


def _helm():
    with block("Saltwood face"):
        turned((0,0,1.227),[(0,.112),(.053,.166),(.288,.176),(.342,.12)],PINE,12,smooth=False)
        turned((0,0,1.502),[(0,.208),(.034,.226),(.054,.183),(.13,.154),(.157,.067)],BLUE,12)
        turned((0,0,1.456),[(0,.183),(.083,.184),(.103,.221)],RED,12)
        rim((0,0,1.542),.226,.048,.018,GOLD,UP,16)
        for z,r,h in ((1.282,.172,.025),(1.655,.077,.022),(1.677,.036,.039)):
            rod((0,0,z),(0,0,z+h),r,BRASS,10)
        for s in SIDES:
            rod((s*.16,0,1.441),(s*.207,0,1.441),.056,OLD,8)
            rod((s*.206,0,1.441),(s*.219,0,1.441),.038,GOLD,6)
            beam((s*.024,-.179,1.443),(s*.132,-.134,1.471),.029,BEAM,.023,UP)
            dot((s*.067,-.154,1.398),.032,TAR,FRONT,.012)
            dot((s*.06,-.17,1.401),.012,BONE)
        for i in range(12):
            a = i*tau/12
            rod((.175*cos(a),.175*sin(a),1.48),(.186*cos(a),.186*sin(a),1.48),.012,GOLD,5)
        for s in SIDES:
            pipe([(0,.14,1.49),(s*.116,.205,1.466),(s*.244,.207,1.401),(s*.305,.189,1.3+s*.051)],
                 (.034,.038,.029,.017),RED,5)


def _pad():
    with block("Scrap spar and gloves"):
        rod((0,0,.391),(0,0,1.345),.099,BEAM)
        rod((-.615,0,1.115),(.615,0,1.115),.068,pick(OAK),12)
        for s in SIDES:
            coiled((s*.474,0,1.115),.091,.226,X,5)
            rod((s*.346,0,1.115),(s*.385,0,1.115),.106,RED,12)
            rod((s*.562,0,1.115),(s*.614,0,1.115),.107,BLUE,10)
            rod((s*.614,0,1.115),(s*.633,0,1.115),.088,BRASS,10)
            rod((s*.633,0,1.115),(s*.643,0,1.115),.042,OLD,6)
    with block("Straw heart"):
        coiled((0,0,.837),.207,.691,UP,12)
        for i in range(14):
            a = tau*i/14
            with place(rot=a):
                pipe([(0,-.182,.496),(.025,-.223,.575),(0,-.221,1.153),(-.045,-.165,1.246)],
                     .017,HEMP if i%2 else PINE,5)
                for k in range(3):
                    x = .033*(k-1)
                    rod((x,-.155,1.119),(x+U(-.03,.03),U(-.218,-.115),U(1.233,1.296)),
                        .019,pick((ROPE,PINE,HEMP)),4,tip=.004)
        for z,r,h,col in ((.484,.233,.071,BLUE),(.544,.237,.017,OLD),(.601,.241,.033,RED),
                          (1.155,.238,.056,RED),(1.205,.221,.023,OLD)):
            rod((0,0,z),(0,0,z+h),r,col,16)
        for j in range(-3,4):
            with place(rot=.19635*j):
                rhombus(0,-.231,.519,.014,.021,OLD,.014)
                rhombus(0,-.241,.519,.009,.015,GOLD,.008)
        # The practice target on the back remains readable from the spawn lane.
        rod((0,.19,.876),(0,.258,.876),.209,BEAM,16)
        rod((0,.258,.876),(0,.266,.876),.185,RED,16)
        rim((0,.268,.876),.147,.025,.01,BONE,Y,18)
        dot((0,.263,.876),.052,GOLD,Y,.014)
        rod((0,-.17,.953),(0,-.294,.953),.087,IRON)


def _buckler():
    with block("Split oak face"):
        # Three parallel strikes expose the pale edge of the planking.
        rod((0,-.263,0),(0,-.287,0),.329,TAR,24)
        with place(rot=(0,-.35,0)):
            for i in range(-3,4):
                lo,hi = i*.093-.044,i*.093+.044
                pts = [(x,s*sqrt(.332**2-x*x)) for s in SIDES
                       for x in (lo if s<0 else hi, i*.093, hi if s<0 else lo)]
                outline(pts,-.305,.035,pick(OAK))
        for s in SIDES:
            for i in range(3):
                with place((s*(.156+i*.035),-.324,s*(.14-i*.034)),(0,-.71,0)):
                    outline([(-.104,0),(-.012,.013),(.107,.003),(-.016,-.006)],0,.016,TAR)
                    outline([(-.088,.004),(-.012,.016),(.054,.009),(-.014,.009)],-.008,.008,BONE)
                    outline([(-.081,-.005),(-.028,-.005),(-.046,-.029)],.001,.026,PINE)
    with block("Hammered trim"):
        rim((0,-.295,0),.348,.041,.079,BRONZE,FRONT,24)
        rim((0,-.336,0),.344,.018,.014,BRASS,FRONT,24)
        rim((0,-.328,0),.292,.019,.017,RED,FRONT,24)
        for i in range(12):
            x,z = .323*cos(i*tau/12),.323*sin(i*tau/12)
            dot((x,-.334,z),.015,GOLD)
        turned((0,-.321,0),[(0,.172),(.024,.156),(.046,.109),(.062,.077)],BLUE,16,FRONT)
        rim((0,-.342,0),.162,.019,.018,GOLD,FRONT,16)
        rod((0,-.366,0),(0,-.385,0),.087,RED,12)
        rhombus(0,-.391,0,.057,.072,GOLD,.014)
        rhombus(0,-.399,0,.023,.034,JADE,.012)


def post():
    _bindings()
    with pivot("Body",(0,0,.408)):
        _pad()
        _helm()
    with pivot("Shield",(0,-.26,.953)):
        with place((0,0,.953)):
            _buckler()
    locator("Hit",(0,-.405,.953))
    return {"Shield":"Body", "Hit":"Shield"}
