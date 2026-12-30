"""A salvage arbalest with linked windlass, swing arms and a detachable grapnel."""
from math import cos, sin, tau

from bench import (BEAM, BLUE, BONE, BRASS, BRONZE, GOLD, IRON, JADE, OAK, OLD, PINE, RED, SHALE,
                   SIDES, TAR, dot, lights)
from fittings import ROPE, coiled, gear, rim
from geo import (FRONT, UP, V, X, Y, beam, block, box, locator, pick, pipe, pivot, place, prism, ring,
                 rod, sweep, turned)
from motion import BOW, HEIGHT, HINGE, NOCK, RAKE, REACH, SPAN


def _projectile():
    # Same vertices and bind frame in the loaded and detached versions.
    with block("Blue steel grapnel"):
        rod((0,0,0),(0,-1.031,0),.034,PINE,10,tip=.038)
        for v in (0,.152,.27,.91,.972):
            rod((0,-v,0),(0,-v-.031,0),.041,OLD if v!=.27 else RED,10)
        turned((0,-1,0),[(0,.051),(.081,.073),(.113,.076),(REACH-1,.002)],IRON,
               8,FRONT,smooth=False)
        turned((0,-1,0),[(0,.054),(.032,.069),(.044,.065)],GOLD,10,FRONT)
        for s in SIDES:
            with place(rot=(0,s*.386,0)):
                blade = ((.036,-1.22),(.187,-.904),(.111,-.973),(.122,-.917),(.064,-.998),(.036,-1.018))
                prism([(-.011,y,z) for z,y in blade],(.022,0,0),JADE)
                beam((0,-1.208,.036),(0,-.932,.171),.017,GOLD,.027,X)
        for i in range(3):
            with place(rot=(0,(0.,1.49,-1.49)[i],0)):
                prism([(-.008,y,z) for y,z in ((-.053,.022),(-.077,.081),(-.148,.078),
                                                 (-.126,.061),(-.157,.061),(-.248,.026))],
                      (.016,0,0),BONE if i else RED)
        ring((0,-.064,-.059),.032,.011,BRASS,X,10,5)
    locator("Tether",(0,-.064,-.075))
    locator("Tip",(0,-REACH,0))


def bolt():
    _projectile()
    return {}


def _foundation():
    with block("Swivel chair"):
        turned((0,0,0),[(0,.509),(.059,.509),(.112,.473),(.139,.408)],SHALE[0],12,smooth=False)
        turned((0,0,0),[(.12,.393),(.168,.365),(.213,.266),(.654,.221),(.734,.344)],BLUE,12)
        for z,r,w,col in ((.118,.422,.036,OLD),(.181,.334,.038,BRASS),(.593,.248,.045,OLD),
                          (.712,.369,.064,IRON),(.756,.372,.016,GOLD)):
            rod((0,0,z),(0,0,z+w),r,col,16)
        for i in range(6):
            with place(rot=tau*i/6):
                beam((0,-.391,.14),(0,-.239,.59),.092,BEAM,.11,X)
                dot((0,-.384,.19),.027,OLD,FRONT,.047)
                box((0,-.261,.426),(.117,.042,.201),JADE)
                dot((0,-.327,.461),.021,GOLD)
                dot((0,-.451,.086),.022,BRONZE,UP,.029)
        for i in range(24):
            a = tau*i/24
            p = V((.363*cos(a),.363*sin(a),.734))
            rod(p,p*1.026-UP*.019,.018,BRASS,5)
    with pivot("Yaw",(0,0,.776)):
        with block("Cradle cheeks",.009):
            for s in SIDES:
                beam((s*.197,-.195,.782),(s*.197,-.031,1.117),.084,pick(OAK),.143,X)
                beam((s*.197,.195,.782),(s*.197,.031,1.117),.084,pick(OAK),.143,X)
                box((s*.197,0,1.091),(.093,.193,.174),JADE)
        with block("Swivel table"):
            rod((0,0,.776),(0,0,.842),.337,BRONZE,16)
            rim((0,0,.791),.348,.046,.023,JADE,UP,16)
            for s in SIDES:
                rod((s*.088,0,1.12),(s*.254,0,1.12),.053,IRON,12)
                rim((s*.24,0,1.12),.107,.031,.021,BRASS,s*X,12)


def _stock():
    with block("Divided rail",.007):
        for s in SIDES:
            box((s*.097,.023,1.14),(.079,1.765,.145),pick(OAK))
            box((s*.106,.034,1.21),(.067,1.693,.028),IRON)
            box((s*.11,.032,1.227),(.031,1.667,.012),GOLD)
            box((s*.126,-.573,1.106),(.185,.189,.122),BLUE)
            box((s*.115,.792,1.147),(.108,.147,.176),BLUE)
            box((s*.176,.759,1.101),(.06,.179,.067),BRASS)
        box((0,.766,1.147),(.142,.264,.125),BEAM)
        box((0,.89,1.185),(.338,.068,.18),OLD)
        box((0,.953,1.159),(.46,.064,.106),BEAM)
    with block("Hand rests and sight"):
        for s in SIDES:
            rod((s*.181,.95,1.163),(s*.322,.95,1.163),.039,BRONZE)
            rod((s*.288,.95,1.054),(s*.288,.95,1.267),.038,TAR)
            for z in (1.052,1.251):
                rod((s*.288,.95,z),(s*.288,.95,z+.021),.044,GOLD)
            ring((s*.264,0,1.12),.078,.015,BLUE,X,14,5)
            rod((s*.237,0,1.12),(s*.283,0,1.12),.053,BRONZE)
            dot((s*.282,0,1.12),.036,GOLD,X*s)
            for k in range(6):
                dot((s*.136,.644-k*.187,1.151),.017,OLD,s*X)
            rod((s*.076,.802,1.205),(s*.038,.802,1.371),.017,BRASS)
        ring((0,.802,1.394),.052,.013,BRASS,Y,16,5)
        rod((0,.802,1.339),(0,.802,1.384),.006,RED)
        lights(0,.93,1.197,.013,1)
        pipe([(0,.858,1.117),(0,.879,1.051),(0,.926,1.014)],.019,BLUE)
    with block("Grapnel guide"):
        for s in SIDES:
            beam((s*.107,-.687,1.14),(s*.156,-.687,.929),.062,JADE,.113,X)
            beam((s*.108,-.813,1.166),(s*.057,-.862,1.058),.045,OLD)
            dot((s*.185,-.701,1.003),.031,BRASS,s*X)
        ring((0,-.862,1.059),.055,.015,BRASS,FRONT,14,5)
        pipe([(0,-.688,.999),(0,-.776,.992),(0,-.862,1.059)],.014,ROPE)
        for s in SIDES:
            rod((s*.127,-.541,1.109),(s*.127,-.792,1.109),.034,BLUE)


def _winch():
    with pivot("Winch",(0,-.687,.904)), block("Braided drum"):
        coiled((0,-.687,.904),.09,.221,X,6)
        rod((-.252,-.687,.904),(.22,-.687,.904),.031,IRON)
        for s in SIDES:
            rod((s*.111,-.687,.904),(s*.134,-.687,.904),.133,BRONZE,12)
            rim((s*.137,-.687,.904),.132,.019,.015,GOLD,X,12)
        gear((-.225,-.687,.904),.156,-X,teeth=10)
        beam((-.259,-.687,.904),(-.259,-.522,.904),.029,BRASS)
        rod((-.259,-.522,.904),(-.368,-.522,.904),.026,BEAM)
        rod((-.366,-.522,.904),(-.379,-.522,.904),.031,GOLD)


def _arc(s):
    # A backwards curling tip keeps the cord clear of the engraved upper edge.
    with block("Curved bow stave"):
        stations = ((.17,.58,.084,.083),(.382,.626,.082,.079),(.63,.581,.071,.07),
                    (.876,.483,.053,.053),(1.046,.356,.043,.037),(1.124,.317,.039,.033),
                    (1.21,.37,.024,.029))
        profile = ((-.85,-1),(.85,-1),(1,-.85),(1,.85),(.85,1),(-.85,1),(-1,.85),(-1,-.85))
        for k,(p,q) in enumerate(zip(stations,stations[1:])):
            rings = [[(s*x,-z+r*u,HEIGHT+h*v) for u,v in profile] for x,z,r,h in (p,q)]
            sweep(rings,BEAM if k==5 else BLUE,reverse=s<0,smooth=False)
            for g in SIDES:
                rod((s*p[0],-p[1]+g*p[2]*.689,HEIGHT+p[3]),(s*q[0],-q[1]+g*q[2]*.689,HEIGHT+q[3]),
                    .012,BRASS,6)
            if k in (1,2,4):
                box((s*p[0],-p[1],HEIGHT),(.041,p[2]*2.14,p[3]*2.15),JADE if k==2 else OLD)
        x = s*HINGE
        rod((x,-BOW,1.142),(x,-BOW,1.361),.074,BRONZE,10)
        rod((x,-BOW,1.353),(x,-BOW,1.377),.089,GOLD,12)
        dot((x,-BOW,1.378),.059,BLUE,UP,.017)
        dot((x,-BOW,1.396),.029,BRASS,UP,.012)
        rod((s*SPAN,-NOCK-RAKE,1.214),(s*SPAN,-NOCK-RAKE,1.306),.045,RED,10)
        for z in (1.201,1.301):
            rod((s*SPAN,-NOCK-RAKE,z),(s*SPAN,-NOCK-RAKE,z+.017),.051,GOLD,8)


def _line(s):
    with block("Waxed bowstring"):
        a = V((0,-NOCK,HEIGHT))
        d = V((s*SPAN,-RAKE,0))
        rod(a,a+d,.011,BONE,6)
        for start,end in ((.005,.075),(.911,.982)):
            rod(a+d*start,a+d*end,.015,RED,7)


def arbalest():
    _foundation()
    with pivot("Pitch",(0,0,1.12)):
        _stock()
    _winch()
    locator("Guide",(0,-.862,1.059))
    locator("Muzzle",(0,-.862,HEIGHT))
    with pivot("Latch",(0,-NOCK,HEIGHT)), block("Release slide"):
        for s in SIDES:
            box((s*.106,-NOCK+.032,1.249),(.082,.088,.032),OLD)
            box((s*.108,-NOCK+.069,1.268),(.061,.031,.068),BRASS)
        box((0,-NOCK+.067,1.26),(.151,.023,.044),BLUE)
    with pivot("Bolt",(0,-NOCK,HEIGHT)), place((0,-NOCK,HEIGHT)):
        _projectile()
    parents = {"Pitch":"Yaw","Latch":"Pitch","Bolt":"Latch","Tether":"Bolt","Tip":"Bolt",
               "Guide":"Pitch","Muzzle":"Pitch","Winch":"Pitch"}
    for side,s in (("L",1),("R",-1)):
        with pivot("Limb"+side,(s*HINGE,-BOW,HEIGHT)):
            _arc(s)
        with pivot("String"+side,(0,-NOCK,HEIGHT)):
            _line(s)
        locator("Notch"+side,(s*SPAN,-NOCK-RAKE,HEIGHT))
        parents["Limb"+side] = "Pitch"
        parents["Notch"+side] = "Limb"+side
        parents["String"+side] = "Latch"
    return parents
