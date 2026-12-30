"""Open tram no. 04. Rail contact and articulated parts use absolute coordinates."""
from math import cos, sin, pi, tau

import geo as g
import details
from geo import (X, Y, UP, FRONT, V, ring, rod, turned, box, pipe, beam, block, place, outline,
                 prism, bezier, pivot, locator, sweep)
from palette import BRASS, GOLD, BRONZE, DARK_GOLD, CEDAR, IRON, HONEY, LACE, GRAIN
from ornaments import (TEAL, JUNIPER, DEEP, SEAFOAM, CREAM, CARMINE, VARNISH, RUBBER,
                       CUIR, TOBACCO, TAR, STEEL, CLEAN, COPPER, FIRE, TAIL, rounded,
                       cap, trim, stud, star, wings, route_plate, letter, lens, bell, dial)

AXLES = (-.775,.775)
SIDES = (-1,1)
RADIUS = .278


def wheelset(name, y):
    with pivot(name,(0,y,RADIUS)), place((0,y,RADIUS)):
        with block('Turned axle and flanged rims'):
            rod(-X*.861,X*.861,.038,IRON,12)
            for s in SIDES:
                p = X*(.6*s)
                axis = X*s
                profile = [(-.074,.218),(-.074,.294),(-.07,.301),(-.061,.301),(-.055,.296),
                           (-.045,RADIUS),(.054,RADIUS),(.063,.27),(.063,.222),(.052,.214)]
                sweep([[p + axis*d + Y*(r*cos(a)) + UP*(s*r*sin(a)) for a in
                        (i*tau/36 for i in range(36))] for d,r in profile],STEEL,closed=True)
                ring(p+axis*.066,.238,.012,CARMINE,X,32,6)
                ring(p+axis*.067,.263,.004,CLEAN,X,36,4)
                ring(p-axis*.071,.223,.01,VARNISH,X,32,5)
                turned(p,[(-.099,.057),(-.071,.08),(-.026,.079),(.024,.089),(.055,.077),(.087,.064)],
                       VARNISH,16,axis)
                turned(p,[(.063,.075),(.074,.077),(.098,.06),(.115,.059)],DARK_GOLD,14,axis)
                for t in SIDES:
                    turned(p,[(.111,.046),(.129,.048),(.139,.045)],COPPER,12,axis*t)
                for i in range(8):
                    with place(p,(i*tau/8,0,0)):
                        stud((s*.065,0,.244),axis,.009,BRASS)
                        rod((s*.025,0,.095),(s*.022,0,.214),.008,DARK_GOLD,5)
        with block('Flared wheel spokes',.005):
            for s in SIDES:
                for i in range(8):
                    with place((s*.6,0,0),(i*tau/8,0,0)):
                        prism([(-.026,u,v) for u,v in [(-.029,.057),(-.017,.161),(-.031,.222),
                               (.031,.222),(.017,.161),(.029,.057)]], (.052,0,0),CARMINE)


def underframe():
    for y,name in zip(AXLES,('FrontAxle','BackAxle')):
        wheelset(name,y)
    with block('Fishbelly beams and headstocks',.009,2):
        for s in SIDES:
            box((.414*s,0,.424),(.102,2.225,.146),JUNIPER)
            for i in SIDES:
                box((.807*s,i*.743,.462),(.128,.83,.151),DEEP)
                box((.807*s,i*.743,.38),(.138,.832,.028),BRONZE)
            for y in (-.405,.405):
                box((.639*s,y,.453),(.435,.082,.093),IRON)
            box((0,1.131*s,.425),(1.755,.128,.183),VARNISH)
            box((0,1.171*s,.432),(1.795,.091,.089),CARMINE)
            box((0,1.166*s,.51),(1.775,.089,.025),BRASS)
        for y in (-.33,.33):
            box((0,y,.427),(.769,.102,.113),CEDAR)
    with block('Oil boxes and spring clips',.004):
        for s in SIDES:
            for y in AXLES:
                box((s*.807,y,.283),(.116,.184,.173),JUNIPER)
                box((s*.881,y,.268),(.044,.135,.135),BRONZE)
                box((s*.886,y,.339),(.062,.149,.021),BRASS)
                for t in SIDES:
                    box((s*.867,y+.056*t,.401),(.046,.021,.14),BRONZE)
                    box((s*.869,y+.207*t,.459),(.054,.046,.084),DARK_GOLD)
    with block('Laminated leaf springs and bearing studs'):
        for s in SIDES:
            for y in AXLES:
                for i in range(4):
                    w = .232-i*.034
                    sweep([[(s*.897+dx,y+t*w,.426+.044*t*t-.014*i+dz)
                            for dx,dz in [(-.027,-.0055),(-.027,.0055),(.027,.0055),(.027,-.0055)]]
                           for t in (j/4 for j in range(-4,5))],CLEAN if i==0 else STEEL)
                turned((s*.896,y,.269),[(0,.053),(.014,.056),(.022,.052),(.028,.034)],TAR,10,s*X)
                stud((s*.927,y,.269),s*X,.027,BRASS)
                for t in SIDES:
                    stud((s*.908,y+.205*t,.461),s*X,.02,CLEAN)
                    stud((s*.926,y+.056*t,.402),s*X,.018,BRASS)
            for t in SIDES:
                turned((s*.528,t*1.18,.401),[(0,.071),(.055,.06),(.086,.056),(.097,.099),
                       (.128,.101),(.139,.091)],RUBBER,16,t*Y)
                turned((s*.528,t*1.18,.401),[(.024,.078),(.045,.078),(.058,.066)],BRASS,14,t*Y)
                for x in (.18,.746,.849):
                    stud((s*x,t*1.217,.43),t*Y,.018,CLEAN)
        for t in SIDES:
            ring((0,t*1.247,.38),.066,.014,BRONZE,UP,14,6)
            rod((0,t*1.149,.38),(0,t*1.205,.38),.048,STEEL,12)


def footboard():
    locator('Stand',(0,0,.54))
    with block('Oiled narrow deck boards',.004,2):
        for i in range(8):
            box(((i-3.5)*.116,0,.518),(.114,2.16,.044),HONEY[i%5])
        for s in SIDES:
            for i in range(3):
                box((s*(.523+.113*i),0,.516),(.111,.786,.048),GRAIN[(i+2)%5])
            for t in SIDES:
                beam((s*.891,.278*t,.261),(s*.69,.295*t,.484),.049,BRONZE,.048)
                box((s*.654,t*.42,.562),(.42,.069,.154),JUNIPER)
    with block('Drop steps and non-slip treads'):
        for s in SIDES:
            cap((s*.902,0,.26),(.208,.679,.05),.055,DEEP)
            cap((s*.902,0,.287),(.195,.668,.012),.048,BRASS)
            cap((s*.902,0,.296),(.17,.633,.012),.039,RUBBER)
            for i in range(-6,7):
                rod((s*.831,i*.046,.303),(s*.974,i*.046,.303),.006,CLEAN,5)
            cap((s*.807,0,.545),(.097,.754,.018),.018,DARK_GOLD)
            for t in SIDES:
                stud((s*.807,t*.306,.556),UP,.012,GOLD)
            for i in range(8):
                stud(((i-3.5)*.116,s*.342,.54),UP,.0059,TAR)
            for y in AXLES:
                cap((s*.634,y,.607),(.441,.813,.067),.057,JUNIPER)
                cap((s*.634,y,.593),(.453,.822,.024),.062,BRASS)
                cap((s*.637,y,.636),(.428,.801,.033),.051,TEAL)


def quarters():
    """Cast side skirts. The centre remains open for the boarding step."""
    for s in SIDES:
        for end in SIDES:
            with place((s*.849,end*.793,.765),rot=s*pi*.5):
                face = end*s
                path = [(-.378,-.14),(.376,-.14),(.39,-.09),(.39,.15),(.342,.199),
                        (.271,.199),(.119,.153),(-.114,.14),(-.319,.116),(-.371,.073)]
                with block('Swan neck side casting',.009,2):
                    outline([(a*face,b) for a,b in path],0,.067,TEAL)
                with block('Hand lined enamel'):
                    trim(.704,.216,.064,-.035,.008,BRASS,-.009)
                    trim(.669,.179,.05,-.035,.0049,JUNIPER,-.009)
                    for i in (-1,1):
                        stud((i*.298,-.04,-.01),FRONT,.014,BRASS)
                        p = bezier((.058*i,-.037,.036),(.155*i,-.037,.122),
                                   (.185*i,-.037,-.071),(.261*i,-.037,-.012),10)
                        pipe(p,[.006*(1-j*.056) for j in range(11)],SEAFOAM,5)
                        pipe([(a,b,-c-.012) for a,b,c in p],.004,JUNIPER,5)
                    star(0,-.036,-.006,.089,JUNIPER,.009)
                    star(0,-.043,-.006,.07,GOLD,.007)
                    stud((0,-.049,-.006),FRONT,.017,CARMINE)
                    pipe([(a*face,-.031,b) for a,b in path[3:]],.012,DARK_GOLD,7)
            with block('Sloped boarding grips'):
                u = .785*s
                v = .454*end
                pipe([(u,v,.766),(u,v,.925),(u,.461*end,.997),(u,.485*end,1.028),
                      (u,.531*end,1.045),(u,.633*end,1.064),(u,.666*end,1.058),
                      (u,.686*end,1.034),(u,.687*end,.854)],.019,BRASS,9)
                for d in (.457,.684):
                    turned((u,d*end,.887),[(-.061,.041),(.018,.047),(.034,.044),(.042,.029)],DARK_GOLD,10)
                rod((u,.517*end,1.042),(u,.634*end,1.064),.024,CUIR,9)


def controls():
    origin = V((0,-.56,1.17))
    with block('Pump bracket and quadrant',.014,2):
        for s in SIDES:
            with place((s*.107,-.56,0),rot=pi*.5):
                outline([(-.115,.984),(.127,.984),(.063,1.173),(.049,1.209),
                         (0,1.238),(-.049,1.209),(-.063,1.173)],0,.044,BRONZE)
    with block('Bearing bosses'):
        for s in SIDES:
            turned(origin,[(.116,.07),(.136,.07),(.15,.049),(.152,.021)],BRASS,14,X*s)
            stud(origin+s*X*.155,X*s,.029,TAR)
    with pivot('Lever',origin):
        with block('Cast pump handle'):
            rod(origin-X*.136,origin+X*.136,.044,TAR,14)
            end = V((0,-.41,1.45))
            d = (end-origin).normalized()
            turned(origin,[(.026,.063),(.064,.072),(.094,.055),(.257,.032),(.303,.047)],
                   JUNIPER,12,d)
            turned(origin,[(.076,.068),(.099,.06),(.109,.052)],BRASS,14,d)
            turned(origin,[(.231,.04),(.247,.047),(.268,.043)],GOLD,14,d)
            rod(end-X*.333,end+X*.333,.026,BRONZE,12)
            turned(end,[(-.077,.032),(-.068,.044),(-.039,.051),(.039,.051),
                        (.068,.044),(.077,.032)],BRASS,14,X)
            for s,joint in zip((1,-1),('GripL','GripR')):
                marker = locator(joint,end+X*.245*s)
                marker.parent = g.parent
                marker.location -= origin
                turned(end,[(.149,.03),(.16,.038),(.193,.039),(.287,.036),(.328,.041),
                             (.338,.034)],RUBBER,12,X*s)
                for i in range(7):
                    ring(end+X*s*(.18+.021*i),.037,.0038,CUIR,X,12,4)
                for h in (.154,.337):
                    turned(end,[(h-.006,.036),(h,.043),(h+.013,.043),(h+.017,.034)],GOLD,12,X*s)
    for s in SIDES:
        x = s*.392
        with block('Brass dash mounts'):
            rod((x,-.572,.982),(x,-.572,1.164),.03,BRONZE,10)
            turned((x,-.572,1.022),[(-.035,.066),(0,.063),(.013,.051),(.046,.043)],DARK_GOLD,10)
            pipe([(x,-.561,1.115),(x,-.686,1.115),(x,-.708,1.101),
                  (x,-.715,1.073),(x,-.715,1.009)],.012,COPPER)
        with place((x,-.537,1.164),rot=(.265,0,pi)):
            dial((0,0,0),.108,.89*s,1.79*s)
    with block('Release valve and capillary lines'):
        for s in SIDES:
            pipe([(.143*s,-.613,1.022),(.143*s,-.865,1.076),(.152*s,-.95,1.069),
                  (.192*s,-.984,1.055),(.34*s,-.984,1.034),(.368*s,-.983,1.004)],.013,BRASS)
            for x,y,z in ((.143,-.613,1.045),(.143,-.823,1.054),(.363,-.983,1.021)):
                turned((s*x,y,z),[(-.049,.021),(-.003,.027),(.004,.026),(.018,.019)],COPPER,9)
            turned((.392*s,-.562,1.14),[(0,.063),(.031,.049),(.049,.044)],DARK_GOLD,12,FRONT)
            for i in range(3):
                stud((.392*s+(i-1)*.029,-.614,1.14),FRONT,.009,GOLD)
        hub = V((-.614,-.589,1.171))
        turned(hub,[(-.2,.048),(-.061,.052),(-.035,.03),(.014,.026)],COPPER,12)
        for i in range(5):
            a = i*tau/5
            rod(hub,hub+V((cos(a)*.083,sin(a)*.083,0)),.008,CARMINE,6)
        ring(hub,.085,.013,CARMINE,UP,18,7)
        stud(hub+UP*.009,UP,.023,BRASS)


def bonnet():
    with block('Rolled teal boiler hood'):
        body = [(1.62,.732,.11,.543),(1.638,.756,.106,.602),(1.635,.759,.114,.873),
                (1.58,.752,.14,.924),(1.429,.719,.173,.99),(1.23,.662,.205,1.017),
                (.781,.599,.216,1.035)]
        sweep([[(a,b-.81,h) for a,b in rounded(w,d,r,6)] for w,d,r,h in body],TEAL)
        for h,w,d,r,c in [(.553,1.652,.772,.098,TAR),(.578,1.674,.795,.114,BRASS),
                          (.604,1.645,.789,.109,JUNIPER),(.931,1.564,.746,.149,DARK_GOLD)]:
            cap((0,-.81,h),(w,d,.025),r,c)
        for i in range(7):
            cap((0,-.966+i*.044,1.037),(.172,.027,.024),.011,JUNIPER)
        for s in SIDES:
            for i in range(3):
                cap((s*.266,-.87+i*.047,1.033),(.103,.029,.021),.011,DEEP)
        pipe([(-.651,-.774,.991),(-.49,-.772,1.018),(0,-.772,1.046),
              (.496,-.772,1.018),(.654,-.774,.991)],.014,COPPER)


def headboard():
    with block('Headboard and firebox',.005):
        outline(rounded(1.58,.38,.108),-1.162,.086,JUNIPER)
        outline(rounded(1.551,.354,.098),-1.207,.022,TEAL)
        outline(rounded(.822,.218,.066),-.436,.061,DEEP)
    with block('Headboard lining'):
        trim(1.509,.308,.077,-1.22,.0093,BRASS)
        for s in SIDES:
            for t in SIDES:
                stud((s*.689,-1.221,t*.097),FRONT,.015,CLEAN)
            for i in range(5):
                box((s*(.084+.052*i),-.397,-.023),(.022,.021,.109),DARK_GOLD)
    wings((0,-1.238,-.011),1.329,.317,.242,.021)
    lens((0,-1.264,.009),.173,FIRE,COPPER,28)
    with block('Visor and rain lip'):
        angles = [pi*(.13+.74*i/16) for i in range(17)]
        sweep([[(r*cos(a),y,.009+r*sin(a)) for y,r in
                [(-1.235,.179),(-1.272,.186),(-1.311,.184),(-1.312,.177),(-1.273,.179),(-1.235,.172)]]
               for a in angles],TEAL,reverse=True)
        pipe([(.185*cos(a),-1.312,.009+.185*sin(a)) for a in angles],.0048,BRASS)
    locator('Lens',(0,-1.312,.009))


def steam():
    p = V((.532,-.869,1.0))
    with block('Steam whistle and flared vent'):
        turned(p,[(-.062,.128),(.004,.133),(.037,.111),(.066,.08),(.09,.071),
                  (.277,.079),(.334,.109),(.36,.12),(.386,.12)],JUNIPER,20)
        for z,r in ((.014,.136),(.079,.084),(.245,.087),(.356,.128)):
            turned(p,[(z-.012,r*.9),(z,r),(z+.019,r),(z+.026,r*.94)],BRASS,18)
        turned(p,[(.377,.114),(.389,.113),(.39,.101)],TAR,18)
        ring(p+UP*.389,.109,.012,COPPER,UP,18,6)
        pipe([(p.x-.06,p.y,1.214),(p.x-.14,p.y,1.214),(p.x-.164,p.y,1.204),
              (p.x-.18,p.y,1.176),(p.x-.18,p.y,1.003)],.022,COPPER,8)
        turned(p-X*.18,[(.076,.037),(.083,.045),(.11,.041),(.181,.039),(.205,.022)],BRASS,12)
        for i in range(6):
            d = V((cos(i*tau/6),sin(i*tau/6),0))
            stud(p+d*.118+UP*.036,UP,.011,GOLD)
        q = V((-.489,-.898,1.24))
        pipe([q+V((-.138,0,-.271)),q+V((-.138,0,.073)),q+V((-.131,0,.102)),
              q+V((-.095,0,.118)),q+V((.092,0,.118)),q+V((.123,0,.104)),
              q+V((.135,0,.077)),q+V((.135,0,-.255))],.018,BRONZE,8)
        for s in SIDES:
            turned(q+X*.137*s,[(-.274,.045),(-.219,.047),(-.185,.033)],COPPER,10)
    bell(q,.793)
    locator('Smoke',p+UP*.404)


def tailboard():
    """Facing the chase camera. Local positive X reads left to right."""
    with place((0,1.184,.799),rot=pi):
        with block('Rolled rear panel',.006,2):
            outline(rounded(1.717,.474,.091),.016,.088,DEEP)
            outline(rounded(1.681,.439,.071),-.028,.031,TEAL)
            outline(rounded(1.636,.375,.065),-.043,.019,JUNIPER)
        with block('Gilt borders and tail lamp feet'):
            trim(1.666,.429,.078,-.048,.008,BRASS)
            trim(1.596,.354,.06,-.051,.0055,SEAFOAM)
            for s in SIDES:
                for t in SIDES:
                    stud((s*.729,-.054,t*.133),FRONT,.012,BRASS)
                stud((s*.268,-.055,.111),FRONT,.009,BRASS)
                pipe(bezier((s*.271,-.054,-.119), (s*.369,-.055,-.132),
                                (s*.479,-.055,-.111), (s*.535,-.055,-.086),9),.006,TEAL,5)
                lens((s*.673,-.113,.015),.101,TAIL,VARNISH)
        wings((0,-.074,-.001),1.139,.411,.234,.022)
        route_plate((0,-.081,0))
    with block('Low luggage well',.009,2):
        for i in range(5):
            box((0,.513+i*.139,.665),(1.613,.136,.053),GRAIN[i])
        for s in SIDES:
            box((s*.808,.795,.791),(.059,.73,.201),CEDAR)
            box((s*.786,.814,.907),(.091,.644,.048),BRONZE)
        box((0,.468,.745),(1.593,.064,.214),CEDAR)
        box((0,.47,.853),(1.625,.072,.034),BRASS)
        box((0,.826,.609),(.878,.698,.141),GRAIN[0])
        box((0,1.157,1.028),(1.545,.084,.034),DARK_GOLD)
    with block('Corner lashing rings'):
        for s in SIDES:
            ring((s*.724,1.154,1.069),.044,.009,BRASS,Y,14,5)
            stud((s*.724,1.151,1.045),UP,.032,BRONZE)


def satchel():
    with place((-.416,.82,.69),rot=-.065):
        with block('Mail bag folds and flap'):
            outer = [(.509,.398,.073,0),(.567,.452,.083,.051),(.563,.457,.079,.233),
                     (.526,.416,.061,.361),(.531,.404,.059,.393)]
            sweep([[(a,b,h) for a,b in rounded(w,d,r)] for w,d,r,h in outer],CUIR)
            cap((0,0,.394),(.545,.421,.032),.062,TOBACCO)
            cap((0,0,.414),(.509,.388,.019),.051,RUBBER)
            cap((0,0,.421),(.477,.365,.013),.044,DEEP)
            for s in SIDES:
                box((.19*s,.226,.243),(.054,.024,.343),RUBBER)
                box((.19*s,.241,.35),(.066,.022,.043),BRASS)
                stud((.19*s,.257,.351),Y,.013,CUIR)
                for i in range(8):
                    box((s*(.133-.017*i),.214,.39),(.011,.006,.0056),LACE)
            for s in SIDES:
                for i in range(4):
                    x = s*(.116+.024*i)
                    pipe([(x,.191,.412),(x-.006*s,.197,.431),(x-.019*s,.166,.463),
                          (x-.012*s,.129,.447),(x,.115,.412)],.016,CUIR if i%2 else TOBACCO,6)
                pipe([(.204*s,.153,.421),(.235*s,.115,.439),(.234*s,-.103,.447),
                      (.185*s,-.17,.449),(.121*s,-.17,.412)],.015,TOBACCO,7)
            cap((0,.141,.429),(.422,.057,.041),.023,CUIR)
            cap((0,.148,.448),(.394,.036,.021),.016,TOBACCO)
            for i in range(11):
                box(((i-5)*.03,.148,.46),(.018,.009,.0028),LACE)
            ring((0,.215,.409),.038,.007,BRASS,Y,15,6)
            box((0,.22,.389),(.052,.032,.049),CUIR)
            stud((0,.239,.397),Y,.015,BRASS)
        for i, (rx, rz, dx, dy, dz) in enumerate(((.14,-.2,-.008,-.101,.491),
                (-.05,.24,-.006,-.016,.49),(-.19,-.11,.021,.077,.507))):
            with place((dx,dy,dz),rot=(rx,rz,pi+rz*.29)):
                letter((0,0,0),.896,[CREAM,'Fabric_e0ae79',LACE][i],i!=1)


def luggage():
    satchel()
    details.parcel(.331,.811,.696,.708,.452,.298,.058)
    with place((.259,.801,1.001),rot=-.168):
        details.parcel(0,0,0,.423,.337,.228)
        with place((0,0,.248),rot=(-pi*.5,0,pi+.142)):
            letter((0,0,0),.816,CREAM,True)
    with block('Thermos and mail strap'):
        p = V((.606,.818,1.0))
        turned(p,[(-.015,.063),(.024,.081),(.151,.083),(.174,.068),(.193,.049)],VARNISH,14)
        turned(p,[(.162,.079),(.178,.079),(.189,.065),(.223,.066),(.232,.057)],BRASS,14)
        for t in (.04,.136):
            ring(p+UP*t,.082,.006,CREAM,UP,14,5)
        for d in (-1,1):
            pipe([(.069,d*.222+.809,.733),(.068,d*.237+.809,.899),(.074,d*.224+.809,1.001),
                  (.083,d*.153+.809,1.014),(.091,d*.136+.809,1.176),(.097,d*.114+.809,1.224),
                  (.112,.809,1.238)],.012,CUIR,6)


def mailcar():
    underframe()
    footboard()
    quarters()
    bonnet()
    with place((0,0,.789)):
        headboard()
    steam()
    controls()
    tailboard()
    luggage()
