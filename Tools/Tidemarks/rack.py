"""A cutwater-shaped oak arcade with eight physical rests and a lit tide clock."""
from math import cos, sin, tau

from bench import BEAM, OAK, PINE, SIDES, TAR, WOOD, dot, plank, rhombus, tides
from fittings import rim
from geo import FRONT, beam, block, box, locator, outline, pick, pipe, pivot, place, prism, rod, turned
from layout import SLOTS
from pigment import (AMBER, BIOLUM, BRASS, BRONZE, CORAL, ENAMEL, GILT, INK, OXIDE, PITCH, SEA,
                     SHALLOW)


def _case():
    with block("Sea chest feet",.009):
        for s in SIDES:
            x = 1.181*s
            box((x,0,.057),(.128,.532,.114),BEAM)
            box((x,-.259,.056),(.137,.071,.112),OXIDE)
            box((x,.251,.056),(.137,.087,.112),BRONZE)
            for q in SIDES:
                beam((x,.133,.497),(x,-.003+q*.234,.089),.077,pick(WOOD),.087)
            box((x,.138,.796),(.102,.121,1.454),PINE)
            box((x,.126,1.524),(.126,.164,.079),SEA)
    with block("Tongue and groove"):
        box((0,.177,.777),(2.307,.033,1.256),TAR)
        for j in range(23):
            x = (j-11)*.1
            wood = pick(OAK) if abs(x)>.396 else pick(WOOD)
            profile = [(-.049,.102),(-.043,.096),(.043,.096),(.049,.102),
                       (.049,.159),(-.049,.159)]
            prism([(x+u,v,.201) for u,v in profile],(0,0,1.195),wood)
            # Nicks and grain are embedded on the panel face.
            for k in range(3):
                h = .246+.366*k+.013*(j%5)
                u = x+.024*cos(k+j)
                outline([(u-.002,h),(u+.006,h+.072),(u,h+.226),(u-.001,h+.076)],
                        .096,.0019,BEAM if j%3 else PINE)
        plank(-1.247,1.247,.121,.217,.076,.258,BEAM,.014)
        plank(-1.25,1.25,.202,.238,.03,.347,PINE,.008)
        plank(-1.218,1.218,1.374,1.456,.095,.204,BEAM,.01)
        plank(-1.249,1.249,1.448,1.487,.094,.257,PINE,.007)
        box((0,.068,.506),(2.313,.066,.133),BEAM)
        box((0,.068,1.148),(2.313,.071,.128),BEAM)
        for s in SIDES:
            for z in (.218,.499,1.146,1.424):
                box((1.176*s,.108,z),(.134,.182,.081),ENAMEL)
                dot((1.176*s,.014,z),.018,GILT,FRONT,.011)
                box((1.177*s,.109,z+.036),(.133,.188,.012),BRASS)
            x = s*.43
            box((x,.019,.821),(.038,.047,1.179),OXIDE)
            box((x,-.004,.823),(.008,.004,1.133),GILT)
            for z in (.282,1.349):
                rhombus(x,-.006,z,.035,.045,BRONZE,.018)
                rhombus(x,-.017,z,.018,.031,GILT,.017)
        for j in range(-3,4):
            x = j*.327
            rhombus(x,-.054,.168,.029,.029,CORAL,.012)
            dot((x,-.064,.168),.009,GILT)
        box((0,-.058,.217),(2.414,.183,.031),OXIDE)


def _crown():
    with block("Whale arch"):
        outline([(-.473,1.391),(-.287,1.515),(0,1.605),(.287,1.515),(.473,1.391)],
                .016,.102,ENAMEL)
        for s in SIDES:
            pipe([(0,-.031,1.599),(s*.277,-.031,1.511),(s*.464,-.031,1.393)],.017,BRASS,6)
            tides(.811*s,-.01,1.401,.273,.052,BRASS)
            # A pair of swept flukes recalls the bronze lock on the Bellback.
            outline([(s*x,z) for x,z in ((.036,1.469),(.061,1.504),(.128,1.501),(.186,1.463),
                                         (.145,1.468),(.089,1.46),(.06,1.445))],-.038,.017,BRASS)
            outline([(s*x,z) for x,z in ((.049,1.471),(.081,1.494),(.147,1.472),(.097,1.478))],
                    -.049,.012,GILT)
            for h in (.361,1.336):
                dot((s*1.18,.065,h),.014,BRASS,FRONT,.015)
        rhombus(0,-.04,1.49,.056,.074,BRONZE,.019)
        rhombus(0,-.055,1.49,.041,.058,GILT,.016)
        rhombus(0,-.066,1.49,.027,.039,SEA,.013)
        # Shaded satin behind the spinning blade and the small keepsakes.
        turned((0,.048,1.002),[(-.035,.395),(.023,.395),(.039,.37)],SEA,36,FRONT,smooth=False)
        rim((0,.004,1.002),.386,.013,.022,BRONZE,FRONT,36)
        rim((0,.005,1.002),.347,.005,.02,GILT,FRONT,36)
        for i in range(7):
            a = i*tau/7
            x,h = .364*sin(a),1.002+.364*cos(a)
            with place((x,0,h),(0,a,0)):
                rhombus(0,-.006,0,.018,.023,BRASS,.014)
                rhombus(0,-.018,0,.01,.014,INK,.012)
        for side in SIDES:
            x = .64*side
            outline([(x-.119,1.322),(x+.119,1.322),(x+.119,.349),
                     (x,.273),(x-.119,.349)],.087,.015,ENAMEL)
            outline([(x-.013,.302),(x+.013,.302),(x+.013,1.313),(x-.013,1.313)],.079,.006,SHALLOW)
        for k in range(-1,2):
            x = .183*k
            rod((x,.087,.411),(x,.019,.411),.081,BRONZE,10)
            rod((x,.019,.411),(x,.01,.411),.074,ENAMEL,10)
            rod((x,.112,.302),(x,.007,.302),.025,BRONZE,8)
            rod((x,.011,.302),(x,.005,.302),.017,GILT,8)
    with pivot("Light",(0,-.021,1.002)), block("Lantern corona"):
        for i in range(7):
            a = i*tau/7
            with place((.364*sin(a),0,1.002+.364*cos(a)),(0,a,0)):
                rhombus(0,-.025,0,.007,.011,AMBER if i==0 else BIOLUM,.008)
        rhombus(0,-.078,1.49,.016,.025,AMBER,.012)
        for k in range(-1,2):
            dot((.183*k,.008,.302),.011,AMBER,FRONT,.012)


def _pin(x,h,tip,r,back=.128):
    rod((x,back,h),(x,-tip,h),r,PITCH,10)
    turned((x,-tip,h),[(-.006,r),(-.003,r*1.33),(.008,r*1.26),(.015,r*.69)],BRASS,8,FRONT)
    dot((x,-tip-.014,h),r*.57,GILT,FRONT,.004)
    rod((x,.077,h),(x,-.016,h),r*1.46,OXIDE,8)


def stand():
    _case()
    _crown()
    with block("Tined rests"):
        for point,(model,(x,h,z),_) in SLOTS.items():
            x = -x
            locator(point,(x,-z,h))
            if point=="Wheel":
                for s in SIDES:
                    _pin(s*.081,h+.109,.212,.016)
            elif point=="Shield":
                for s in SIDES:
                    _pin(x+s*.123,h-.249,.207,.019)
            elif point in ("Sword","Blade","Bow"):
                y = h+(.082 if point=="Bow" else .096)
                for s in SIDES:
                    _pin(x+s*.043,y,.201,.014)
            else:
                rod((x,.067,h+.002),(x,-.153,h+.002),.0055,BRASS,8)
                dot((x,-.153,h+.002),.009,GILT,FRONT,.008)
    return {}
