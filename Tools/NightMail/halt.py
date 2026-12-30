"""A six-pile lakeside halt, with an open canopy and a sheltered ticket bench."""
from math import sin, cos, pi, tau

import details
from geo import (X, Y, UP, FRONT, V, ring, rod, turned, box, pipe, beam, ball, block,
                 place, outline, bezier, path_xz, pick, locator, pivot)
from palette import (BRASS, GOLD, BRONZE, DARK_GOLD, GLOW, OXBLOOD, SIGN, CEDAR, OAK, PINE, HONEY,
                     GRAIN, CLAY, PATINA, LACE)
from roof import roof
from ornaments import (TEAL, JUNIPER, DEEP, SEAFOAM, CREAM, CARMINE, VARNISH, CUIR, TOBACCO, TAR,
                       CLEAN, COPPER, rounded, trim, stud, star, wings, route_plate, letter, dial)

SIDES = (-1,1)


def piles():
    with block('Six pitch sealed piling rounds'):
        for x in (-1.9,0,1.9):
            for s in SIDES:
                p = V((x,s*.94,0))
                turned(p,[(-3.1,.11),(-.21,.11)],pick(GRAIN),12,smooth=False)
                for z in (-3.03,-.636,-.428):
                    turned(p,[(z-.031,.107),(z-.022,.119),(z+.024,.119),(z+.031,.106)],
                           BRONZE if z==-.636 else TAR,12)
                for z in (-.633,-.424,-2.018):
                    stud(p+UP*z+Y*s*.124,Y*s,.024,BRASS)
    with block('Joists cross braces and bolts',.009):
        for s in SIDES:
            box((0,.935*s,-.213),(4.345,.173,.205),CEDAR)
            for t in SIDES:
                for u in SIDES:
                    y = s*(.94+u*.128)
                    beam((1.9*t,y,-1.262-u*.833),(0,y,-1.262+u*.833),.078,
                         GRAIN[1 if u==1 else 2],.128,Y)
                beam((t*1.902,0,-.337),(t*1.902,.94*s,-1.206),.107,CEDAR,.136)
        for x in (-1.848,-.91,0,.91,1.848):
            box((x,0,-.161),(.149,2.42,.128),CEDAR)
    with block('Forged piling tie plates'):
        for s in SIDES:
            for x in (-1.882,0,1.882):
                for z in (-.452,-2.066):
                    box((x,s*1.117,z),(.178,.029,.183),TAR,(0,pi*.25,0))
                    stud((x,s*1.138,z),Y*s,.041,BRASS)
                    for t in SIDES:
                        stud((x+.072*t,s*1.138,z),Y*s,.012,CLEAN)
            for x in (-.952,.952):
                rod((x,s*.731,-1.262),(x,s*1.148,-1.262),.026,BRONZE,8)
                stud((x,s*1.149,-1.262),Y*s,.042,CLEAN)


def platform():
    with block('Plank platform',.004,2):
        for i in range(22):
            x = (i-10.5)*.2
            box((x,.037,-.056),(.196,2.31,.112),pick(HONEY))
        box((0,-1.184,-.059),(4.4,.132,.118),PINE)
        box((0,1.213,-.059),(4.4,.074,.118),CEDAR)
        for s in SIDES:
            box((0,1.168*s,-.162),(4.338,.103,.11),JUNIPER)
            box((0,1.214*s,-.135),(4.36,.035,.033),BRASS)
    with block('Station edge line and deck nails'):
        for i in range(22):
            x = (i-10.5)*.2
            for y in (-.941,.939):
                stud((x,y,0),UP,.009,BRONZE)
            box((x,-1.109,.001),(.169,.046,.004),SIGN)
            stud((x,-1.197,.001),UP,.013,CLEAN)
        for x in (-1.697,-1.057,.94,1.754):
            stud((x,-1.224,-.164),FRONT,.019,GOLD)


def posts():
    with block('Chamfered canopy columns',.009,2):
        for s in SIDES:
            for t in SIDES:
                p = V((1.784*s,.79*t,0))
                box(p+UP*1.219,(.159,.159,2.459),GRAIN[1])
                box(p+UP*.191,(.194,.193,.38),JUNIPER)
                box(p+UP*.087,(.22,.22,.171),DEEP)
                box(p+UP*2.346,(.186,.19,.208),TEAL)
                for z in (.182,.364,2.224,2.398):
                    box(p+UP*z,(.213,.21,.042),DARK_GOLD)
                box(p+UP*2.437,(.259,.242,.066),BRASS)
                box(p+UP*2.476,(.302,.29,.051),CEDAR)
            box((0,s*.79,2.5),(3.945,.147,.175),GRAIN[1])
            box((1.784*s,0,2.508),(.17,2.091,.145),CEDAR)
            box((1.786*s,0,2.435),(.164,2.057,.046),BRONZE)
    with block('Column pin lines and foot plates'):
        for s in SIDES:
            for t in SIDES:
                c = V((1.784*s,.79*t,0))
                for d in (X*s,Y*t):
                    for z in (.098,.277,.352,2.199,2.268,2.421):
                        stud(c+d*(.112 if z<.19 or z>2.4 else .094)+UP*z,d,.019,GOLD)
                    rod(c+d*.08+UP*.373,c+d*.08+UP*2.226,.009,PINE,6)
            box((0,s*.872,2.472),(3.935,.027,.028),PINE)


def brackets():
    """Pair long and short curved castings without mirroring normals."""
    for s in SIDES:
        for t in SIDES:
            with place((1.784*s,.79*t,2.434)):
                for r,sign,width in ((0,-s,1.),(pi*.5,-t,.782)):
                    with place(rot=r,scale=(width,1.,.86)):
                        with block('Open web canopy braces'):
                            a = bezier((.093*sign,0,-.692),(.161*sign,0,-.365),
                                       (.334*sign,0,-.096),(.851*sign,0,-.038),12)
                            path_xz(a,.065,.094,JUNIPER)
                            beam((.084*sign,0,-.434),(.51*sign,0,-.036),.055,BRONZE,.056,Y)
                            rod((.09*sign,0,-.589),(.09*sign,0,-.041),.026,TEAL)
                            ring((.212*sign,0,-.173),.103,.017,DARK_GOLD,FRONT,16,5)
                            star(sign*.211,0,-.172,.092,BRASS,.037)
                            rod((.213*sign,0,-.16),(.213*sign,0,-.06),.008,BRONZE,5)
                            for d in SIDES:
                                pipe([p+d*.047*Y for p in a],.008,BRASS,5)
                                stud(a[1]+d*.05*Y,Y*d,.023,CLEAN)
                                stud(a[10]+d*.05*Y,Y*d,.023,CLEAN)


def screens():
    with block('Wainscot and baluster rails',.007):
        for n in range(20):
            box(((n-9.5)*.173,.814,.451),(.169,.076,.738),pick(GRAIN))
        for z,mat in ((.108,CEDAR),(.774,TEAL),(.867,GRAIN[0])):
            box((0,.821,z),(3.552,.127,.094),mat)
        for s in SIDES:
            for z,c in ((.169,BRONZE),(.788,JUNIPER),(.856,OAK)):
                box((1.784*s,0,z),(.12,1.557,.079),c)
            box((s*1.741,0,.892),(.028,1.477,.025),BRASS)
            box((s*.884,.817,1.567),(.073,.097,1.838),CEDAR)
            beam((.88*s,.821,1.781),(1.54*s,.821,2.452),.08,CEDAR,.077,Y)
        box((0,.829,2.09),(1.856,.083,.073),GRAIN[1])
        box((0,0,3.173),(4.01,.09,.115),GRAIN[0])
        for s in SIDES:
            for t in SIDES:
                beam((s*1.771,t*.886,2.52),(s*1.771,0,3.227),.094,GRAIN[1])
    with block('Turned guardrail spindles'):
        for s in SIDES:
            for j in range(7):
                p = V((s*1.783,(j-3)*.213,0))
                turned(p,[(.196,.042),(.268,.049),(.283,.034),(.435,.022),(.513,.035),
                          (.558,.035),(.584,.027),(.68,.025),(.707,.042),(.761,.041)],
                       GRAIN[2],8)
                ring(p+UP*.519,.036,.008,BRASS,UP,8,4)
        for j in range(12):
            p = V(((j-5.5)*.142,.83,2.092))
            turned(p,[(0,.031),(.069,.023),(.15,.018),(.20,.039),(.28,.021),
                      (.344,.033)],TEAL,8)
    for s in SIDES:
        with place((s*1.739,.009,.625),rot=s*pi*.5,scale=.906):
            details.flowerbox(0,0,0,1.216,1 if s==-1 else 2)
        with place((s*1.893,0,2.523),rot=s*pi*.5):
            with block('Fan truss and oculus'):
                for t in SIDES:
                    beam((0,0,.62),(t*.956,0,.016),.081,GRAIN[0],.092,Y)
                    pipe(bezier((t*.089,0,.092),(t*.21,0,.21),(t*.401,0,.073),
                                (t*.667,0,.073),8),.023,BRONZE)
                    beam((t*.381,0,0),(t*.381,0,.384),.048,TEAL)
                rod((0,0,-.02),(0,0,.683),.037,CEDAR)
                ring((0,-.048,.255),.21,.033,JUNIPER,FRONT,22,7)
                ring((0,-.071,.255),.201,.015,BRASS,FRONT,22,6)
                star(0,-.074,.255,.199,TEAL,.04,8,.38)
                star(0,-.099,.255,.143,GOLD,.02,4,.29)
                stud((0,-.11,.255),FRONT,.038,CARMINE)


def watch():
    """The second hand is poised four seconds before departure."""
    with place((0,-.993,2.867)):
        with block('Recessed clock hood',.007):
            outline([(-.49,-.437),(-.49,.111),(-.354,.31),(0,.494),
                     (.354,.31),(.49,.111),(.49,-.437)],.113,.472,DEEP)
            outline([(-.45,-.402),(-.45,.098),(-.31,.266),(0,.446),
                     (.31,.266),(.45,.098),(.45,-.402)],-.132,.029,JUNIPER)
            box((0,-.059,-.45),(1.063,.315,.078),CEDAR)
            box((0,-.14,-.407),(1.053,.092,.031),BRASS)
        with block('Curled dormer roof'):
            for s in SIDES:
                arc = bezier((s*.61,-.178,.087),(s*.414,-.178,.102),
                             (s*.288,-.178,.448),(0,-.178,.526),11)
                path_xz(arc,.071,.113,COPPER)
                pipe([p-Y*.055 for p in arc],.013,GOLD,6)
                for i in range(3):
                    points = [p+Y*(.075+i*.182)+UP*.023 for p in arc]
                    path_xz(points,.042,.212,PATINA[(i+2)%len(PATINA)])
                    pipe([p-Y*.088+UP*.026 for p in points],.017,TEAL,6)
                ball(arc[0],.051,DARK_GOLD,9,5)
                stud((s*.397,-.157,-.333),FRONT,.024,GOLD)
                pipe([(s*.452,-.166,-.406),(s*.452,-.166,.019),
                      (s*.341,-.166,.206),(0,-.166,.424)],.011,DARK_GOLD,6)
            turned((0,-.073,.496),[(0,.056),(.071,.07),(.091,.049),(.141,.024)],
                   BRASS,10)
            star(0,-.073,.166+.496,.13,GOLD,.044)
            star(0,-.098,.166+.496,.072,CARMINE,.009)
        dial((0,-.16,-.012),.373,-4*tau/43200,-4*tau/3600)
        with pivot('Seconds',(0,-.222,-.012)):
            with block('Four seconds to midnight'),place((0,-.222,-.012),rot=(0,-4*tau/60,0)):
                rod((0,0,-.079),(0,0,.303),.0092,CARMINE)
                ring((0,0,-.079),.022,.007,CARMINE,FRONT,10,5)
                outline([(-.02,.242),(0,.322),(.02,.242)],0,.013,CARMINE)
                stud((0,-.002,0),FRONT,.023,BRASS)
        with block('Four second notches'):
            for i in range(1,5):
                with place((0,-.183,-.012),rot=(0,-i*tau/60,0)):
                    box((0,0,.327),(.011,.006,.022),CARMINE)


def pendants():
    for s in SIDES:
        p = V((s*1.177,-.81,2.013))
        if s==-1:
            locator('Lens',p)
        with block('Hanging station lanterns'):
            ring(p+UP*.279,.043,.012,BRONZE,FRONT,12,6)
            rod(p+UP*.307,p+UP*.466,.018,TAR,8)
            turned(p,[(.346,.024),(.389,.066),(.421,.082)],BRASS,9)
            turned(p,[(-.166,.111),(.143,.162)],GLOW,8,smooth=False)
            for i in range(8):
                d = X*cos(tau*i/8)+Y*sin(tau*i/8)
                rod(p+d*.113-UP*.166,p+d*.167+UP*.145,.009,BRONZE,5)
            turned(p,[(-.261,.012),(-.222,.035),(-.195,.096),(-.17,.132),(-.146,.124)],
                   JUNIPER,8,smooth=False)
            turned(p,[(.119,.163),(.152,.202),(.184,.169),(.226,.068),(.254,.046)],
                   TEAL,8,smooth=False)
            for z,r in ((-.163,.132),(.151,.195)):
                ring(p+UP*z,r,.012,BRASS,UP,8,5)
            for d in SIDES:
                star(p.x,p.y+.146*d,p.z,.065,GOLD,.021)


def bench():
    with place((-.084,.462,0)):
        with block('Honeysuckle bench slats',.008,2):
            for i in range(4):
                box((0,(i-1.5)*.111,.428),(1.832,.105,.057),HONEY[i])
            for i in range(4):
                box((0,.189+.021*i,.544+.112*i),(1.819,.043,.106),HONEY[4-i],(-.184,0,0))
            for s in SIDES:
                x = s*.776
                box((x,0,.367),(.084,.484,.082),TEAL)
                beam((x,.161,.229),(x,.312,.939),.059,DEEP,.067)
                box((x,-.039,.672),(.086,.595,.054),GRAIN[1])
                for t in SIDES:
                    box((x,.211*t,.044),(.129,.129,.076),BRONZE)
        with block('Slatted bench castings'):
            for s in SIDES:
                x = s*.775
                for t in SIDES:
                    pipe(bezier((x,t*.218,.04),(x,t*.058,.239),(x,t*.226,.247),
                                (x,t*.207,.351),8),.031,DEEP)
                pipe(bezier((x,-.15,.403),(x,-.139,.589),(x,-.31,.491),
                            (x,-.297,.662),9),.024,TEAL)
                ring((x,-.194,.566),.069,.014,BRASS,X,13,5)
                for i in range(4):
                    stud((x,.163+.021*i,.549+.112*i),FRONT,.012,BRASS)
                    stud((x,(i-1.5)*.111,.459),UP,.009,TAR)
                stud((x,-.321,.697),UP,.021,GOLD)
            pipe([(-.771,.279,.93),(0,.279,.93),(.771,.279,.93)],.014,BRASS)
        with place((.559,.077,.481),rot=(-pi*.5,0,.16)):
            letter((0,0,0),.693,LACE,True)


def luggage():
    with place((-1.414,.49,0),rot=-.224):
        with block('Travelling trunk',.021,2):
            box((0,0,.216),(.608,.46,.402),CUIR)
            box((0,0,.422),(.62,.478,.133),TOBACCO)
        with block('Case straps and hasps'):
            for s in SIDES:
                box((s*.184,0,.263),(.049,.489,.477),CUIR)
                for x in (-.256,.256):
                    stud((x,s*.233,.077),s*Y,.018,BRASS)
                box((s*.184,-.242,.304),(.076,.026,.136),BRASS)
                box((s*.184,-.261,.291),(.032,.023,.046),BRONZE)
                stud((s*.184,-.26,.353),FRONT,.012,CLEAN)
                ring((s*.082,-.24,.312),.027,.008,BRASS,FRONT,12,5)
                box((s*.084,-.24,.344),(.043,.026,.049),DARK_GOLD)
            pipe([(-.081,-.246,.302),(-.066,-.292,.237),(-.036,-.298,.224),
                  (.036,-.298,.224),(.066,-.292,.237),(.081,-.246,.302)],.013,DEEP)
            for z in (.041,.366,.482):
                box((0,0,z),(.625,.478,.019),BRONZE)
        details.parcel(.002,.008,.505,.399,.36,.214,.127)
        details.parcel(-.074,-.023,.724,.262,.254,.132,-.142)


def ticket_box():
    with place((1.306,.489,0)):
        with block('Ticket deposit box',.012,2):
            box((0,0,.143),(.551,.474,.286),DEEP)
            box((0,0,.714),(.503,.427,.882),CARMINE)
            box((0,0,.312),(.588,.49,.064),BRASS)
            box((0,0,1.116),(.559,.519,.082),VARNISH)
            outline([(x,z+.711) for x,z in rounded(.421,.61,.047)],-.219,.031,VARNISH)
            outline([(x,z+.711) for x,z in rounded(.384,.586,.047)],-.231,.027,OXBLOOD)
        with block('Cast mail collection time panel'):
            arc = [(.283*cos(t),-.176,1.133+.184*sin(t)) for t in (i*pi/16 for i in range(17))]
            path_xz(arc,.043,.166,BRASS)
            outline([(x,z) for x,_,z in arc],.018,.438,CARMINE)
            trim(.442,.632,.049,-.246,.009,BRASS,.711)
            box((0,-.257,.949),(.33,.021,.073),DEEP)
            box((0,-.281,.991),(.366,.064,.024),BRASS,(.18,0,0))
            for s in SIDES:
                for z in (.452,.866):
                    stud((s*.168,-.253,z),FRONT,.012,GOLD)
                for z in (.568,.859):
                    rod((s*.215,-.246,z-.054),(s*.215,-.246,z+.055),.017,DARK_GOLD,8)
            stud((.124,-.257,.528),FRONT,.028,BRASS)
            stud((.124,-.269,.528),FRONT,.013,TAR)
            star(0,-.208,1.219,.081,GOLD,.026)
        letter((0,-.259,.731),.78)
        with place((-.044,-.292,.966),rot=(.532,.067,.047)):
            letter((0,0,0),.422,LACE,True)


def timetable():
    with place((0,.707,1.546)):
        with block('Window timetable frame',.008):
            outline(rounded(1.739,.897,.081),0,.116,GRAIN[1])
            outline(rounded(1.689,.842,.069),-.059,.041,TEAL)
            outline(rounded(1.563,.721,.033),-.089,.028,CREAM)
        with block('Four stop line inlaid in the board'):
            trim(1.639,.782,.059,-.082,.009,BRASS)
            for s in SIDES:
                for t in SIDES:
                    stud((s*.802,-.086,t*.333),FRONT,.018,GOLD)
            stations = [(-.262,-.106,-.062),(.029,-.106,.028),(.311,-.106,-.033),(.59,-.106,.103)]
            for i,(a,b) in enumerate(zip(stations,stations[1:])):
                path = bezier(a,V(a)+X*.163,V(b)-X*.127,b,10)
                pipe(path,.019,TEAL,7)
                pipe([v-UP*.047 for v in path],.006,SEAFOAM,6)
                for j in (1,4,7):
                    stud(path[j]-UP*.046,FRONT,.009,DARK_GOLD)
            for i,(x,y,z) in enumerate(stations):
                center = V((x,y,z))
                rod(center-Y*.024,center+Y*.01,.047,DEEP,14)
                stud(center-Y*.023,FRONT,.034,CARMINE if i in (0,3) else GLOW)
            star(.594,-.114,.232,.075,CARMINE,.012)
            for s in SIDES:
                with place((.289+.056*s,-.112,.039),scale=1.0 if s==-1 else .81):
                    outline([(-.081,0),(-.041,.055),(-.07,.055),(-.031,.108),
                             (-.05,.108),(0,.196),(.05,.108),(.031,.108),(.07,.055),
                             (.041,.055),(.081,0)],0,.008,JUNIPER if s==1 else TEAL)
            for i in range(3):
                pts = [(-.073+j*.023,-.11,.117+.035*i+.008*sin(j*pi/2)) for j in range(10)]
                pipe(pts,.007,SEAFOAM,6)
            for i in range(4):
                x = -.611+i*.389
                box((x,-.114,-.289),(.321,.017,.041),TEAL)
                for j in range(i+1):
                    box((x-.034*i+.068*j,-.126,-.289),(.021,.009,.021),GOLD,(0,pi*.25,0))
        route_plate((-.561,-.124,.046),.791)
        letter((-.271,-.114,.107),.503)
        with place((0,.072,0),rot=pi):
            with block('Reverse lake post panel'):
                outline(rounded(1.633,.792,.069),0,.041,JUNIPER)
                outline(rounded(1.563,.716,.061),-.021,.02,DEEP)
                trim(1.548,.7,.053,-.034,.011,BRASS)
                trim(1.476,.633,.05,-.033,.006,SEAFOAM)
                for s in SIDES:
                    for t in SIDES:
                        stud((s*.692,-.035,t*.261),FRONT,.015,GOLD)
                        star(s*.385,-.034,t*.218,.034,DARK_GOLD,.007)
                    pipe(bezier((s*.057,-.037,-.191),(s*.233,-.037,-.218),
                                (s*.433,-.037,-.133),(s*.61,-.037,-.189),11),.007,TEAL,5)
                star(0,-.036,.209,.066,GOLD,.009)
                for i in range(4):
                    star((i-1.5)*.062,-.036,-.238,.022,CREAM,.007)
            wings((0,-.046,0),1.283,.409,.237,.023)
            letter((0,-.036,0),1.261,LACE,True)


def halt():
    piles()
    platform()
    posts()
    brackets()
    screens()
    roof(4.146,2.262,2.571,.735,CLAY,.173,False,.096)
    watch()
    pendants()
    bench()
    luggage()
    ticket_box()
    timetable()
